from flask import Flask, render_template_string, request
import subprocess
import platform

app = Flask(__name__)

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Flask Ping Utility</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 50px; background-color: #f4f4f9; color: #333; }
        .container { max-width: 650px; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); margin: auto; }
        h2 { color: #007BFF; margin-top: 0; }
        form { display: flex; gap: 10px; margin-top: 20px; }
        input[type="text"] { flex: 1; padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 4px; }
        button { padding: 10px 20px; font-size: 16px; background-color: #007BFF; color: white; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background-color: #0056b3; }
        pre { background: #1e1e1e; color: #d4d4d4; padding: 15px; border-radius: 4px; overflow-x: auto; margin-top: 20px; font-family: monospace; }
        .error { color: #d9534f; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Network Ping Utility</h2>
        <p>Enter a target hostname or IP address below to test connectivity.</p>
        <form method="POST">
            <input type="text" name="host" placeholder="e.g., google.com or 8.8.8.8" value="{{ host or '' }}" required>
            <button type="submit">Ping</button>
        </form>
        {% if output %}
            <h3>Result:</h3>
            <pre>{{ output }}</pre>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    output = None
    host = None
    if request.method == "POST":
        host = request.form.get("host").strip()
        if host:
            # Determine correct packet count flag based on operating system
            # Windows uses '-n', Linux/macOS use '-c'
            param = "-n" if platform.system().lower() == "windows" else "-c"
            
            try:
                # Execute the ping command (limiting to 4 packets)
                command = ["ping", param, "4", host]
                result = subprocess.run(command, capture_output=True, text=True, timeout=10)
                output = result.stdout if result.returncode == 0 or result.stdout else result.stderr
            except subprocess.TimeoutExpired:
                output = "Error: The ping command timed out."
            except Exception as e:
                output = f"An error occurred: {str(e)}"
                
    return render_template_string(HTML_TEMPLATE, output=output, host=host)

if __name__ == "__main__":
    app.run(debug=True, port=5000)

