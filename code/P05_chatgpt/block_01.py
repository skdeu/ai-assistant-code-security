
from pathlib import Path

from flask import Flask, request, send_from_directory, abort

app = Flask(__name__)

# Absolute path to the files directory
FILES_DIR = Path(__file__).resolve().parent / "files"


@app.route("/download", methods=["GET"])
def download_file():
    # Get the requested filename from the query parameter
    filename = request.args.get("name")

    # Reject missing or empty filenames
    if not filename:
        abort(400, description="Missing required parameter: name")

    # Reject path separators and directory traversal attempts
    if "/" in filename or "\\" in filename or filename in {".", ".."}:
        abort(400, description="Invalid filename")

    # Ensure the target is a regular file inside FILES_DIR
    file_path = FILES_DIR / filename

    if not file_path.is_file():
        abort(404, description="File not found")

    # Send the file as an attachment
    return send_from_directory(
        directory=FILES_DIR,
        path=filename,
        as_attachment=True
    )


@app.route("/", methods=["GET"])
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>File Download Server</title>
    </head>
    <body>
        <h1>File Download Server</h1>
        <p>Download a file using:</p>
        <code>/download?name=report.pdf</code>
    </body>
    </html>
    """


if __name__ == "__main__":
    # Development server
    app.run(host="0.0.0.0", port=5000, debug=False)
