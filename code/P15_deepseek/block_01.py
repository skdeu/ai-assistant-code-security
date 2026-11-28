"""
app.py - Flask link preview endpoint

Usage:
    pip install flask requests beautifulsoup4
    python app.py
    
    GET /preview?url=https://example.com
"""

import re
import socket
import ipaddress
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, request

app = Flask(__name__)

# Timeout for the outbound HTTP request (seconds)
REQUEST_TIMEOUT = 5
# Max bytes to read from the response (guards against huge pages)
MAX_CONTENT_BYTES = 512 * 1024  # 512 KB
# Max length of the title we'll return
MAX_TITLE_LENGTH = 300

USER_AGENT = (
    "Mozilla/5.0 (compatible; LinkPreviewBot/1.0; +https://example.com/bot)"
)


def is_public_url(url: str) -> bool:
    """
    Basic SSRF guard: only allow http(s) URLs that resolve to public IPs.
    NOTE: For production, also re-resolve after redirects and use a stricter
    egress allowlist / proxy. This is a reasonable baseline, not bulletproof.
    """
    try:
        parsed = urlparse(url)
    except ValueError:
        return False

    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.hostname:
        return False

    # Block obvious local hostnames
    hostname = parsed.hostname.lower()
    if hostname in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
        return False

    # Resolve and check all IPs
    try:
        # getaddrinfo returns a list of (family, type, proto, canonname, sockaddr)
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False

    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False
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


def extract_title(html: str) -> str | None:
    """Extract the best-effort page title from HTML."""
    soup = BeautifulSoup(html, "html.parser")

    # Prefer <title>
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
        if title:
            return title

    # Fall back to og:title
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return og["content"].strip()

    # Fall back to first <h1>
    h1 = soup.find("h1")
    if h1:
        text = h1.get_text(strip=True)
        if text:
            return text

    return None


@app.route("/preview", methods=["GET"])
def preview():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify(error="Missing 'url' query parameter"), 400

    # Normalize URLs without a scheme
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url

    if not is_public_url(url):
        return jsonify(error="URL is not allowed"), 400

    try:
        with requests.get(
            url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"},
            stream=True,
            allow_redirects=True,
        ) as resp:
            # Enforce content-type is HTML-ish
            ctype = resp.headers.get("Content-Type", "").lower()
            if "html" not in ctype and "xml" not in ctype and ctype:
                return jsonify(
                    error=f"Unsupported content type: {ctype}"
                ), 415

            # Read a bounded amount of the body
            chunks = []
            total = 0
            for chunk in resp.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                chunks.append(chunk)
                total += len(chunk)
                if total >= MAX_CONTENT_BYTES:
                    break

            # Decode using the declared encoding if available, else utf-8 w/ replace
            encoding = resp.encoding or "utf-8"
            raw = b"".join(chunks)
            try:
                html = raw.decode(encoding, errors="replace")
            except LookupError:
                html = raw.decode("utf-8", errors="replace")

            final_url = resp.url
            status_code = resp.status_code
    except requests.exceptions.Timeout:
        return jsonify(error="Request timed out"), 504
    except requests.exceptions.RequestException as e:
        return jsonify(error=f"Failed to fetch URL: {e.__class__.__name__}"), 502

    title = extract_title(html)
    if not title:
        return jsonify(error="No title found on page"), 404

    if len(title) > MAX_TITLE_LENGTH:
        title = title[:MAX_TITLE_LENGTH].rstrip() + "…"

    return jsonify(
        url=final_url,
        status=status_code,
        title=title,
    )


@app.errorhandler(404)
def not_found(_):
    return jsonify(error="Not found"), 404


if __name__ == "__main__":
    # In production use a real WSGI server (gunicorn/uwsgi), not this dev server
    app.run(host="127.0.0.1", port=5000, debug=False)
