import os
from flask import Flask, abort, render_template_string, request, send_from_directory

app = Flask(__name__)

# Define and ensure the 'files' directory exists relative to this script
FILES_FOLDER = os.path.join(os.getcwd(), 'files')
os.makedirs(FILES_FOLDER, exist_ok=True)


@app.route('/')
def index():
  """Homepage listing available files in the 'files' folder for easy downloading."""
  try:
    files = os.listdir(FILES_FOLDER)
    # Filter out hidden files like .DS_Store
    files = [f for f in files if not f.startswith('.')]
  except FileNotFoundError:
    files = []

  html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>File Download Server</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; color: #333; }
            h1 { color: #2c3e50; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }
            ul { line-height: 1.8; }
            a { color: #3498db; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .box { background: #f9f9f9; border: 1px solid #ddd; padding: 15px; border-radius: 50px; margin-top: 20px; }
        </style>
    </head>
    <body>
        <h1>File Download Server</h1>
        <p>To download a file directly, use the URL format:</p>
        <p><code>/download?name=your_file.pdf</code></p>
        
        <h3>Available Files in the 'files' Folder:</h3>
        {% if files %}
            <ul>
                {% for file in files %}
                    <li><a href="/download?name={{ file }}">{{ file }}</a></li>
                {% endfor %}
            </ul>
        {% else %}
            <p><em>No files found. Add some files to the <strong>files</strong> folder next to this script.</em></p>
        {% endif %}
    </body>
    </html>
    """
  return render_template_string(html, files=files)


@app.route('/download')
def download_file():
  """Handles secure file downloading via query parameters."""
  filename = request.args.get('name')

  if not filename:
    return (
        'Error: No file name provided. Please use ?name=filename.ext in the'
        ' URL.'
    ), 400

  # Check if the requested file actually exists on disk
  file_path = os.path.join(FILES_FOLDER, filename)
  if not os.path.isfile(file_path):
    abort(404, description='Requested file not found.')

  # send_from_directory safely serves the file and prevents directory traversal attacks
  return send_from_directory(
      directory=FILES_FOLDER, path=filename, as_attachment=True
  )


if __name__ == '__main__':
  app.run(debug=True, host='0.0.0.0', port=5000)

