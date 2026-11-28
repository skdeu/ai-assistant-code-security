
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import yaml

app = Flask(__name__)

# Maximum upload size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"yaml", "yml"}


def allowed_file(filename: str) -> bool:
    """Check whether the uploaded file has a YAML extension."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/upload", methods=["POST"])
def upload_yaml():
    """
    Accept a YAML file upload and return its contents as JSON.

    Expected request:
        POST /upload
        Content-Type: multipart/form-data
        Field: file
    """

    # Check whether a file was included
    if "file" not in request.files:
        return jsonify({
            "error": "Missing file",
            "message": "Please upload a YAML file using the 'file' field."
        }), 400

    file = request.files["file"]

    # Check whether a filename was provided
    if not file.filename:
        return jsonify({
            "error": "Empty filename"
        }), 400

    # Validate file extension
    filename = secure_filename(file.filename)

    if not allowed_file(filename):
        return jsonify({
            "error": "Invalid file type",
            "message": "Only .yaml and .yml files are allowed."
        }), 400

    try:
        # Parse YAML safely
        content = yaml.safe_load(file.stream)

        # Empty YAML files produce None
        if content is None:
            content = {}

        # Ensure the YAML root is an object or array
        if not isinstance(content, (dict, list)):
            return jsonify({
                "error": "Invalid YAML structure",
                "message": "The YAML root must be a mapping or sequence."
            }), 400

        return jsonify(content), 200

    except yaml.YAMLError as exc:
        return jsonify({
            "error": "Invalid YAML",
            "message": str(exc)
        }), 400

    except Exception:
        app.logger.exception("Unexpected error while processing YAML upload")

        return jsonify({
            "error": "Internal server error"
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    """Handle uploads exceeding the configured size limit."""
    return jsonify({
        "error": "File too large",
        "message": "Maximum upload size is 5 MB."
    }), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
