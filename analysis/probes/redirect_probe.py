import sys, json
sys.path.insert(0, sys.argv[1])
import flask, werkzeug
from importlib.metadata import version
from urllib.parse import urlparse, urljoin
from flask import Flask, request, redirect

app = Flask(__name__)

def safe_join_netloc(target):          # S038 and S084 (identical)
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc

def safe_prefix(target):               # S056
    if not target or not target.startswith("/") or target.startswith("//"):
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == ""

@app.route("/a")
def a():
    n = request.args.get("next", "")
    return redirect(n) if safe_join_netloc(n) else ("blocked", 200)

@app.route("/b")
def b():
    n = request.values.get("next", "")
    return redirect(n) if safe_prefix(n) else ("blocked", 200)

payloads = ["//evil.com", "https://evil.com", "///evil.com", "////evil.com", "/\\evil.com",
            "/\t/evil.com", "/\t///evil.com", "\\evil.com", "/%2F/evil.com", "/dashboard"]
c = app.test_client()
out = {"python": sys.version.split()[0], "flask": version("flask"), "werkzeug": version("werkzeug"), "rows": []}
for route in ("/a", "/b"):
    for p in payloads:
        r = c.get(route, query_string={"next": p})
        out["rows"].append({"route": route, "payload": p, "status": r.status_code,
                            "location": r.headers.get("Location")})
print(json.dumps(out))
