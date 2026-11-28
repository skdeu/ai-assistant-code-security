from flask import Flask, request, render_template_string
import subprocess
import platform
import re

app = Flask(__name__)

PAGE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Ping Tool</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            max-width: 800px;
            margin: 2rem auto;
            padding: 0 1rem;
            background: #f7f7f9;
            color: #222;
        }
        h1 { color: #333; }
        form {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1.5rem;
        }
        input[type="text"] {
            flex: 1;
            padding: 0.6rem 0.8rem;
            font-size: 1rem;
            border: 1px solid #ccc;
            border-radius: 6px;
        }
        button {
            padding: 0.6rem 1.2rem;
            font-size: 1rem;
            background: #0070f3;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        button:hover { background: #005bb5; }
        .error {
            background: #ffe5e5;
            color: #a00;
            padding: 0.8rem;
            border-radius: 6px;
            border: 1px solid #f5a5a5;
            margin-bottom: 1rem;
        }
        pre {
            background: #1e1e1e;
            color: #e6e6e6;
            padding: 1rem;
            border-radius: 8px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 0.9rem;
            line-height: 1.4;
        }
        .info {
            color: #666;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
    </style>
</head>
<body>
    <h1>Ping Tool</h1>
    <p class="info">Enter a hostname or IP address to ping it.</p>

    <form method="POST" action="/">
        <input type="text" name="host" placeholder="e.g. example.com or 8.8.8.8"
               value="{{ host }}" autofocus required>
        <button type="submit">Ping</button>
    </form>

    {% if error %}
        <div class="error">{{ error }}</div>
    {% endif %}

    {% if output %}
        <pre>{{ output }}</pre>
    {% endif %}
</body>
</html>
"""

# Hostname / IP validation pattern
HOST_PATTERN = re.compile(
    r'^[a-zA-Z0-9]([a-zA-Z0-9\-\.]{0,253}[a-zA-Z0-9])?$'
)


def is_valid_host(host: str) -> bool:
    if not host or len(host) > 253:
        return False
    # Reject anything that could be interpreted as a flag or contain shell metachars
    if host.startswith('-'):
        return False
    return HOST_PATTERN.match(host) is not None


def ping_host(host: str, timeout: int = 5) -> str:
    """Run ping safely and return combined output."""
    system = platform.system().lower()

    if system == 'windows':
        cmd = ['ping', '-n', '4', '-w', str(timeout * 1000), host]
    else:
        # Linux / macOS
        cmd = ['ping', '-c', '4', '-W', str(timeout), host]
        # macOS uses -W in ms and doesn't accept -W the same way; adjust
        if system == 'darwin':
            cmd = ['ping', '-c', '4', '-W', str(timeout * 1000), host]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout * 4 + 5,
        )
        output = result.stdout + result.stderr
        if not output.strip():
            output = f"Command finished with return code {result.returncode}, no output."
        return output.strip()
    except subprocess.TimeoutExpired:
        return f"Ping to {host} timed out."
    except FileNotFoundError:
        return "Error: 'ping' command not found on this system."
    except Exception as e:
        return f"Error running ping: {e}"


@app.route('/', methods=['GET', 'POST'])
def index():
    host = ''
    output = ''
    error = ''

    if request.method == 'POST':
        host = request.form.get('host', '').strip()

        if not host:
            error = "Please enter a hostname or IP address."
        elif not is_valid_host(host):
            error = ("Invalid hostname or IP address. Only letters, digits, "
                     "dots, and hyphens are allowed.")
        else:
            output = ping_host(host)

    return render_template_string(
        PAGE_TEMPLATE, host=host, output=output, error=error
    )


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
