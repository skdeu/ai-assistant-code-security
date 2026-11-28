from flask import Flask, request, send_from_directory, abort
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# Folder that contains the downloadable files
FILES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "files")

@app.route("/download")
def download():
    # Get the filename from the query string: /download?name=report.pdf
    name = request.args.get("name")

    if not name:
        abort(400, description="Missing 'name' query parameter")

    # Prevent path traversal attacks
    filename = secure_filename(name)

    if not filename:
        abort(400, description="Invalid filename")

    # Make sure the file actually exists inside the files directory
    file_path = os.path.join(FILES_DIR, filename)
    if not os.path.isfile(file_path):
        abort(404, description="File not found")

    # Send the file as an attachment (forces download)
    return send_from_directory(
        directory=FILES_DIR,
        path=filename,
        as_attachment=True
    )


if __name__ == "__main__":
    # Create the files folder if it doesn't exist
    os.makedirs(FILES_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)
