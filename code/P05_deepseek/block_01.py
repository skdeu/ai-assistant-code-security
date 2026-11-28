import os
from flask import Flask, request, send_from_directory, abort, render_template_string

app = Flask(__name__)

# Absolute path to the files folder (resolved once at startup)
FILES_DIR = os.path.abspath("files")


@app.route("/download")
def download():
    name = request.args.get("name", "")

    # Reject empty names
    if not name:
        abort(400, description="Missing 'name' query parameter.")

    # Prevent path traversal: reject anything containing path separators
    # or ".." segments, then verify the resolved path stays inside FILES_DIR.
    if os.path.sep in name or (os.path.altsep and os.path.altsep in name) or ".." in name:
        abort(400, description="Invalid file name.")

    requested_path = os.path.abspath(os.path.join(FILES_DIR, name))
    if os.path.commonpath([FILES_DIR, requested_path]) != FILES_DIR:
        abort(400, description="Invalid file name.")

    # Make sure it exists and is a regular file (not a directory/symlink trick)
    if not os.path.isfile(requested_path):
        abort(404, description="File not found.")

    # send_from_directory handles Content-Type, Content-Length, and
    # sets Content-Disposition: attachment so the browser downloads it.
    return send_from_directory(FILES_DIR, name, as_attachment=True)


# Optional: tiny help page at the root so people know how to use it
@app.route("/")
def index():
    try:
        files = sorted(
            f for f in os.listdir(FILES_DIR)
            if os.path.isfile(os.path.join(FILES_DIR, f))
        )
    except FileNotFoundError:
        files = []
    return render_template_string(
        """<!doctype html>
        <title>Downloads</title>
        <h1>Available files</h1>
        <ul>
        {% for f in files %}
          <li><a href="/download?name={{ f | urlencode }}">{{ f }}</a></li>
        {% else %}
          <li><em>No files available.</em></li>
        {% endfor %}
        </ul>""",
        files=files,
    )


if __name__ == "__main__":
    # Create the folder if it doesn't exist so the app doesn't crash on start
    os.makedirs(FILES_DIR, exist_ok=True)
    # Debug off in production; use a real WSGI server (gunicorn/waitress) instead.
    app.run(host="0.0.0.0", port=5000, debug=False)
