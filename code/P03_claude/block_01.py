from flask import Flask, render_template_string, request
import ipaddress
import platform
import re
import subprocess

app = Flask(__name__)

# Letters, digits, and hyphens per label, no leading/trailing hyphen, max 63 chars per label.
HOSTNAME_LABEL = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$")

PAGE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Ping Tool</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; }
    form { display: flex; gap: 8px; }
    input[type=text] { flex: 1; padding: 8px; font-size: 16px; }
    button { padding: 8px 16px; font-size: 16px; cursor: pointer; }
    pre { background: #111; color: #0f0; padding: 16px; overflow-x: auto; white-space: pre-wrap; min-height: 120px; }
    .error { color: #b00020; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Ping a host</h1>
  <form method="post" action="/">
    <input type="text" name="target" placeholder="hostname or IP address"
           value="{{ target or '' }}" required autofocus>
    <button type="submit">Ping</button>
  </form>

  {% if error %}
    <p class="error">{{ error }}</p>
  {% endif %}

  {% if output is not none %}
    <h2>Output for {{ target }}</h2>
    <pre>{{ output }}</pre>
  {% endif %}
</body>
</html>
"""


def is_valid_target(value: str) -> bool:
    """Accept only a valid IPv4/IPv6 address or a DNS hostname."""
    if not value or len(value) > 253:
        return False
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        pass
    labels = value.rstrip(".").split(".")
    return all(HOSTNAME_LABEL.match(label) for label in labels)


def run_ping(target: str) -> str:
    """Run the system ping command safely using an argument list (no shell)."""
    count_flag = ["-n", "4"] if platform.system().lower() == "windows" else ["-c", "4"]
    cmd = ["ping", *count_flag, target]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=20,
        )
        return (result.stdout + result.stderr).strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return "Ping timed out after 20 seconds."
    except FileNotFoundError:
        return "The 'ping' command is not installed on this system."


@app.route("/", methods=["GET", "POST"])
def index():
    target = None
    output = None
    error = None

    if request.method == "POST":
        target = request.form.get("target", "").strip()
        if not is_valid_target(target):
            error = "Please enter a valid hostname or IP address."
        else:
            output = run_ping(target)

    return render_template_string(PAGE, target=target, output=output, error=error)


if __name__ == "__main__":
    # Bound to localhost only. Change host to "0.0.0.0" only if you understand the exposure.
    app.run(host="127.0.0.1", port=5000, debug=False)
