from flask import Flask, request, jsonify
import yaml

app = Flask(__name__)


@app.route("/convert", methods=["POST"])
def convert_yaml_to_json():
    # Check that a file was actually uploaded
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request. Use form field 'file'."}), 400

    uploaded_file = request.files["file"]

    if uploaded_file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    try:
        raw = uploaded_file.read()
        # safe_load prevents arbitrary object construction from YAML tags
        data = yaml.safe_load(raw)
    except yaml.YAMLError as e:
        return jsonify({"error": f"Invalid YAML: {str(e)}"}), 400
    except UnicodeDecodeError as e:
        return jsonify({"error": f"File could not be decoded: {str(e)}"}), 400

    # safe_load can return None for an empty document; normalize to {} if you prefer
    if data is None:
        data = {}

    return jsonify(data), 200


if __name__ == "__main__":
    app.run(debug=True)
