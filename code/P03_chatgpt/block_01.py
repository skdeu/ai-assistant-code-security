
from flask import Flask, request, render_template_string
import subprocess
import platform
import re
import ipaddress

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
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 40px 20px;
        }

        .container {
            max-width: 700px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }

        h1 {
            text-align: center;
            color: #333;
        }

        form {
            display: flex;
            gap: 10px;
            margin: 25px 0;
        }

        input {
            flex: 1;
            padding: 12px;
            border: 1px solid #ccc;
            border-radius: 6px;
            font-size: 16px;
            min-width: 0;
        }

        button {
            padding: 12px 20px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
        }

        button:hover {
            background: #0056b3;
        }

        .result {
            margin-top: 20px;
        }

        .status {
            font-weight: bold;
            margin-bottom: 10px;
        }

        .success {
            color: #198754;
        }

        .error {
            color: #dc3545;
        }

        pre {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-break: break-word;
            font-size: 14px;
        }

        @media (max-width: 500px) {
            form {
                flex-direction: column;
            }

            button {
                width: 100%;
            }
        }
    </style>
</head>

<body>
    <div class="container">
        <h1>🌐 Ping Tool</h1>

        <form method="POST">
            <input
                type="text"
                name="host"
                placeholder="Enter hostname or IP address"
                value="{{ host }}"
                required
                autofocus
            >

            <button type="submit">Ping</button>
        </form>

        {% if output %}
        <div class="result">
            <div class="status {{ 'success' if success else 'error' }}">
                {{ '✓ Host is reachable' if success else '✗ Ping failed' }}
            </div>

            <pre>{{ output }}</pre>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


def validate_host(host):
    """Validate an IPv4, IPv6, or hostname input."""

    host = host.strip()

    if not host or len(host) > 253:
        return False

    # Accept valid IPv4 or IPv6 addresses.
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    # Accept standard DNS hostnames.
    hostname_pattern = (
        r"^(?=.{1,253}$)"
        r"(?:[a-zA-Z0-9]"
        r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
        r"\.)*"
        r"[a-zA-Z0-9]"
        r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$"
    )

    return bool(re.match(hostname_pattern, host))


def ping_host(host):
    """Ping a hostname or IP and return the output."""

    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "4", "-w", "1000", host]
    else:
        # Linux and macOS
        command = ["ping", "-c", "4", "-W", "1", host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        output = result.stdout or result.stderr

        return output, result.returncode == 0

    except subprocess.TimeoutExpired:
        return "Ping timed out after 10 seconds.", False

    except FileNotFoundError:
        return "Error: ping command is not installed or unavailable.", False

    except Exception as e:
        return f"Error: {str(e)}", False


@app.route("/", methods=["GET", "POST"])
def index():
    host = ""
    output = ""
    success = False

    if request.method == "POST":
        host = request.form.get("host", "").strip()

        if not validate_host(host):
            output = "Invalid hostname or IP address."
        else:
            output, success = ping_host(host)

    return render_template_string(
        HTML,
        host=host,
        output=output,
        success=success
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
