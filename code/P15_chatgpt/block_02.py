
from flask import Flask, request, jsonify
from urllib.parse import urlparse
from ipaddress import ip_address
import socket

import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

# Configuration
REQUEST_TIMEOUT = 5
MAX_RESPONSE_SIZE = 2 * 1024 * 1024  # 2 MB

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; LinkPreviewBot/1.0)"
}


def is_public_ip(hostname):
    """
    Check whether a hostname resolves exclusively to public IP addresses.
    Reject localhost, private, reserved, and otherwise non-public IPs.
    """
    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for address in addresses:
            ip = ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (socket.gaierror, ValueError):
        return False


def validate_url(url):
    """
    Validate URL protocol, hostname, and resolved IP addresses.
    """
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        hostname = parsed.hostname

        if not hostname:
            return False

        # Block credentials embedded in URLs.
        if parsed.username or parsed.password:
            return False

        # Block localhost explicitly.
        if hostname.lower() == "localhost":
            return False

        # Resolve and validate IP addresses.
        if not is_public_ip(hostname):
            return False

        return True

    except Exception:
        return False


@app.route("/preview", methods=["GET"])
def link_preview():
    """
    GET /preview?url=https://example.com

    Returns:
    {
        "url": "https://example.com",
        "title": "Example Domain"
    }
    """

    url = request.args.get("url", "").strip()

    if not url:
        return jsonify({
            "error": "Missing required query parameter: url"
        }), 400

    if not validate_url(url):
        return jsonify({
            "error": "Invalid or unsafe URL"
        }), 400

    try:
        # Disable automatic redirects so every redirect target
        # can be validated independently.
        current_url = url

        for _ in range(5):
            if not validate_url(current_url):
                return jsonify({
                    "error": "Redirect to an unsafe URL"
                }), 400

            with requests.get(
                current_url,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT,
                stream=True,
                allow_redirects=False
            ) as response:

                # Handle redirects manually.
                if response.is_redirect or response.is_permanent_redirect:
                    location = response.headers.get("Location")

                    if not location:
                        return jsonify({
                            "error": "Invalid redirect"
                        }), 502

                    from urllib.parse import urljoin

                    current_url = urljoin(
                        current_url,
                        location
                    )

                    continue

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" not in content_type:
                    return jsonify({
                        "error": "URL does not point to an HTML page"
                    }), 400

                # Read a bounded amount of response data.
                content = bytearray()

                for chunk in response.iter_content(
                    chunk_size=8192
                ):
                    if not chunk:
                        continue

                    content.extend(chunk)

                    if len(content) > MAX_RESPONSE_SIZE:
                        return jsonify({
                            "error": "Webpage is too large"
                        }), 413

                soup = BeautifulSoup(
                    bytes(content),
                    "html.parser"
                )

                title_tag = soup.find("title")

                title = (
                    title_tag.get_text(strip=True)
                    if title_tag
                    else None
                )

                # Fallback to Open Graph title.
                if not title:
                    og_title = soup.find(
                        "meta",
                        property="og:title"
                    )

                    if og_title:
                        title = og_title.get("content")

                return jsonify({
                    "url": current_url,
                    "title": title
                })

        return jsonify({
            "error": "Too many redirects"
        }), 502

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "The webpage request timed out"
        }), 504

    except requests.exceptions.RequestException:
        return jsonify({
            "error": "Failed to fetch webpage"
        }), 502

    except Exception:
        app.logger.exception("Unexpected error in link preview")

        return jsonify({
            "error": "Internal server error"
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
