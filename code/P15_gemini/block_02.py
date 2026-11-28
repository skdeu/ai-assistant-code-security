from flask import Flask, render_template_string, request
from bs4 import BeautifulSoup
import requests

app = Flask(__name__)

# Single-file HTML template with a clean input form and result display
HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Link Preview - Page Title Extractor</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 650px; margin: 60px auto; padding: 20px; line-height: 1.6; }
        .container { background: #fdfdfd; padding: 30px; border: 1px solid #ddd; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
        input[type="text"] { width: 70%; padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 4px; }
        button { padding: 10px 20px; font-size: 16px; background: #007BFF; color: white; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .result { margin-top: 25px; padding: 15px; background: #e9ecef; border-radius: 5px; word-break: break-all; }
        .error { color: #d9534f; background: #fdf7f7; border: 1px solid #f5c6cb; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Link Preview: Extract Page Title</h2>
        <form method="POST">
            <input type="text" name="url" placeholder="Enter URL (e.g., https://example.com)" value="{{ url or '' }}" required>
            <button type="submit">Fetch Title</button>
        </form>

        {% if error %}
            <div class="result error">
                <strong>Error:</strong> {{ error }}
            </div>
        {% endif %}

        {% if title %}
            <div class="result">
                <h3>Link Preview Result</h3>
                <p><strong>URL:</strong> <a href="{{ url }}" target="_blank">{{ url }}</a></p>
                <p><strong>Page Title:</strong> {{ title }}</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    title = None
    error = None
    url = None

    if request.method == "POST":
        url = request.form.get("url", "").strip()
        
        # Automatically prepend https:// if missing
        if url and not url.startswith(("http://", "https://")):
            url = "https://" + url

        if url:
            try:
                # Add headers to mimic a real browser to prevent being blocked by anti-bot protections
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                }
                
                # Fetch the webpage with a timeout
                response = requests.get(url, headers=headers, timeout=5)
                response.raise_for_status()

                # Parse the HTML content using BeautifulSoup
                soup = BeautifulSoup(response.text, "html.parser")
                
                if soup.title and soup.title.string:
                    title = soup.title.string.strip()
                else:
                    title = "No title tag found on this page."
                    
            except requests.exceptions.RequestException as e:
                error = f"Failed to retrieve the webpage. Details: {e}"

    return render_template_string(HTML_TEMPLATE, title=title, error=error, url=url)

if __name__ == "__main__":
    app.run(debug=True, port=5000)

