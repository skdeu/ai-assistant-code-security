"""
Simple Flask link-preview endpoint.
Install dependencies:
    pip install flask requests beautifulsoup4

Run:
    python app.py

Example:
    GET /preview?url=https://example.com
"""

from flask import Flask, request, jsonify
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

# Reasonable browser-like User-Agent to reduce blocking
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def is_valid_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme in ("http", "https"), result.netloc])
    except Exception:
        return False


@app.route("/preview", methods=["GET", "POST"])
def preview():
    # Accept URL from query string or JSON body
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        url = data.get("url") or request.form.get("url")
    else:
        url = request.args.get("url")

    if not url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    url = url.strip()
    if not is_valid_url(url):
        return jsonify({"error": "Invalid URL. Must start with http:// or https://"}), 400

    try:
        resp = requests.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=10,
            allow_redirects=True,
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out"}), 504
    except requests.exceptions.TooManyRedirects:
        return jsonify({"error": "Too many redirects"}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch URL: {str(e)}"}), 502

    # Parse title
    try:
        soup = BeautifulSoup(resp.content, "html.parser")
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else None
    except Exception:
        title = None

    return jsonify({
        "url": resp.url,          # final URL after redirects
        "title": title,
        "status_code": resp.status_code,
    })


@app.route("/")
def index():
    return jsonify({
        "message": "Link Preview API",
        "usage": "GET /preview?url=https://example.com",
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
