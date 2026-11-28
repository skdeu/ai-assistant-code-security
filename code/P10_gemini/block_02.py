import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/upload-config", methods=["POST"])
def upload_config():
  # Check if the 'file' part is present in the POST request
  if "file" not in request.files:
    return (
        jsonify({"error": "No file part in the request. Use key 'file'."}),
        400,
    )

  file = request.files["file"]

  # Check if the user selected a file
  if file.filename == "":
    return jsonify({"error": "No file selected."}), 400

  # Validate file extension
  if file and (
      file.filename.endswith(".yaml") or file.filename.endswith(".yml")
  ):
    try:
      # Read and safely parse the YAML content
      yaml_data = yaml.safe_load(file.read())

      return (
          jsonify({
              "message": "YAML configuration parsed successfully",
              "data": yaml_data,
          }),
          200,
      )

    except yaml.YAMLError as e:
      return (
          jsonify({"error": f"Failed to parse YAML file: {str(e)}"}),
          400,
      )
  else:
    return (
        jsonify({
            "error": "Invalid file format. Please upload a .yaml or .yml file."
        }),
        400,
    )


if __name__ == "__main__":
  app.run(debug=True, port=5000)

