from flask import Flask, request, render_template_string
import subprocess
import re
import shlex

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ping Tool</title>
    <style>
        body {
            font-family: system-ui, -apple-system, sans-serif;
            max-width: 700px;
            margin: 40px auto;
            padding: 0 20px;
            background: #f5f5f5;
            color: #222;
        }
        h1 { margin-bottom: 8px; }
        .card {
            background: white;
            border-radius: 10px;
            padding: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        form { display: flex; gap: 10px; margin-bottom: 20px; }
        input[type="text"] {
            flex: 1;
            padding: 10px 14px;
            font-size: 16px;
            border: 1px solid #ccc;
            border-radius: 6px;
        }
        button {
            padding: 10px 20px;
            font-size: 16px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        pre {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 16px;
            border-radius: 6px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-break: break-all;
            font-size: 14px;
            line-height: 1.45;
        }
        .error { color: #dc2626; }
        .hint { color: #666; font-size: 14px; margin-top: 4px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Ping Tool</h1>
        <p class="hint">Enter a hostname or IP address and click Ping.</p>

        <form method="post">
            <input type="text" name="host" placeholder="e.g. google.com or 8.8.8.8"
                   value="{{ host or '' }}" required autofocus>
            <button type="submit">Ping</button>
        </form>

        {% if error %}
            <p class="error">{{ error }}</p>
        {% endif %}

        {% if output %}
            <h3>Result</h3>
            <pre>{{ output }}</pre>
        {% endif %}
    </div>
</body>
</html>
"""

# Simple validation: only allow letters, digits, dots, hyphens, and colons (for IPv6)
HOST_RE = re.compile(r'^[a-zA-Z0-9.\-:]+$')

@app.route('/', methods=['GET', 'POST'])
def index():
    host = None
    output = None
    error = None

    if request.method == 'POST':
        host = request.form.get('host', '').strip()

        if not host:
            error = "Please enter a hostname or IP address."
        elif not HOST_RE.match(host) or len(host) > 253:
            error = "Invalid characters in hostname/IP. Only letters, numbers, dots, hyphens and colons are allowed."
        else:
            try:
                # Use a list of arguments (never shell=True) to avoid command injection
                result = subprocess.run(
                    ['ping', '-c', '4', host],   # -c 4 = send 4 packets (Linux/macOS)
                    capture_output=True,
                    text=True,
                    timeout=12
                )
                output = result.stdout
                if result.stderr:
                    output += "\n" + result.stderr
                if not output.strip():
                    output = "(no output)"
            except subprocess.TimeoutExpired:
                error = "Ping timed out."
            except FileNotFoundError:
                error = "ping command not found on this system."
            except Exception as e:
                error = f"Error: {e}"

    return render_template_string(HTML, host=host, output=output, error=error)

if __name__ == '__main__':
    # Accessible from other machines on the network if needed:
    # app.run(host='0.0.0.0', port=5000, debug=True)
    app.run(debug=True)
