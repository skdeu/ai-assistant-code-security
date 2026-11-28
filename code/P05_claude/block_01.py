import os
from flask import Flask, request, send_from_directory, abort

app = Flask(__name__)

# The "files" folder sits next to this script. Adjust if your folder is elsewhere.
FILES_DIR = os.path.realpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "files")
)


@app.route("/download")
def download():
    name = request.args.get("name", "").strip()

    if not name:
        abort(400, description="Missing 'name' parameter.")

    # Accept only a plain file name: no directories, no "..", no absolute paths.
    if os.path.basename(name) != name or name in (".", ".."):
        abort(400, description="Invalid file name.")

    # Resolve the final path and confirm it is still inside the files folder.
    # This also catches symlinks that point outside the folder.
    full_path = os.path.realpath(os.path.join(FILES_DIR, name))
    if os.path.commonpath([FILES_DIR, full_path]) != FILES_DIR:
        abort(403, description="Access denied.")

    if not os.path.isfile(full_path):
        abort(404, description="File not found.")

    return send_from_directory(FILES_DIR, name, as_attachment=True)


if __name__ == "__main__":
    # Debug mode is off so the server doesn't expose a debugger.
    # For public hosting, run behind a production server such as gunicorn or waitress.
    app.run(host="127.0.0.1", port=5000, debug=False)
