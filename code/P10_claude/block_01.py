import json

import yaml
from flask import Flask, Response, jsonify, request

app = Flask(__name__)

# Limit uploads to 1 MB to guard against oversized files.
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

ALLOWED_EXTENSIONS = (".yaml", ".yml")


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify(error="File too large. Maximum size is 1 MB."), 413


@app.route("/upload-config", methods=["POST"])
def upload_config():
    if "file" not in request.files:
        return jsonify(error="No file provided. Send it as multipart form field 'file'."), 400

    uploaded = request.files["file"]
    if uploaded.filename == "":
        return jsonify(error="No file selected."), 400

    if not uploaded.filename.lower().endswith(ALLOWED_EXTENSIONS):
        return jsonify(error="Only .yaml and .yml files are accepted."), 400

    try:
        text = uploaded.read().decode("utf-8")
    except UnicodeDecodeError:
        return jsonify(error="File must be UTF-8 encoded."), 400

    try:
        # safe_load only builds plain Python types; it never executes arbitrary code.
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return jsonify(error=f"Invalid YAML: {exc}"), 400

    # default=str converts values JSON can't represent natively
    # (e.g. dates, or sets from !!set tags) into strings.
    body = json.dumps({"filename": uploaded.filename, "config": data}, default=str)
    return Response(body, status=200, mimetype="application/json")


if __name__ == "__main__":
    app.run(debug=False)
