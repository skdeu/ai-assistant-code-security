import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, request

app = Flask(__name__)

TIMEOUT_SECONDS = 5
MAX_BYTES = 1_000_000  # Read at most ~1 MB of the page
MAX_REDIRECTS = 5
HEADERS = {"User-Agent": "LinkPreviewBot/1.0"}


def is_safe_url(url: str) -> bool:
    """Reject non-HTTP(S) URLs and any host that resolves to a private/internal address."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False

    try:
        addr_info = socket.getaddrinfo(parsed.hostname, parsed.port or 0)
    except socket.gaierror:
        return False

    for info in addr_info:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return False
    return True


def fetch_html(url: str) -> str:
    """Download an HTML page, following redirects manually so each hop is checked."""
    for _ in range(MAX_REDIRECTS + 1):
        if not is_safe_url(url):
            raise ValueError("URL is not allowed")

        resp = requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT_SECONDS,
            allow_redirects=False,
            stream=True,
        )

        if resp.is_redirect:
            url = urljoin(url, resp.headers.get("Location", ""))
            resp.close()
            continue

        try:
            resp.raise_for_status()

            content_type = resp.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                raise ValueError("URL does not point to an HTML page")

            encoding = resp.encoding or "utf-8"
            body = b""
            for chunk in resp.iter_content(chunk_size=8192):
                body += chunk
                if len(body) >= MAX_BYTES:
                    break
            return body[:MAX_BYTES].decode(encoding, errors="replace")
        finally:
            resp.close()

    raise ValueError("Too many redirects")


def extract_title(html: str) -> str | None:
    """Prefer the Open Graph title, falling back to the <title> tag."""
    soup = BeautifulSoup(html, "html.parser")

    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        return og_title["content"].strip()

    if soup.title and soup.title.string:
        return soup.title.string.strip()

    return None


@app.route("/preview", methods=["POST"])
def preview():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not url:
        return jsonify(error="Missing 'url' field"), 400

    try:
        html = fetch_html(url)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except requests.RequestException as e:
        return jsonify(error=f"Could not fetch page: {e}"), 502

    return jsonify(url=url, title=extract_title(html))


if __name__ == "__main__":
    app.run(debug=False, port=5000)
