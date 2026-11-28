from flask import Flask, request, jsonify
import yaml

app = Flask(__name__)

@app.route("/upload", methods=["POST"])
def upload_yaml():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        # Read and parse the uploaded YAML safely
        content = file.read()
        data = yaml.safe_load(content)

        if data is None:
            return jsonify({"error": "Empty or invalid YAML"}), 400

        return jsonify(data)

    except yaml.YAMLError as e:
        return jsonify({"error": f"Invalid YAML: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
