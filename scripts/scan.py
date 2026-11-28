"""Run Bandit and Semgrep over the extracted program code.

Semgrep uses the local copies of the registry rulesets in scans/semgrep/rules/
(downloaded once and kept, so the scan can be repeated with the same rules).
Raw JSON output is written once and never edited.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "scans" / "semgrep" / "rules"
SEMGREP = shutil.which("semgrep") or str(Path(sys.executable).parent / "semgrep")
RULESETS = ["python", "owasp-top-ten", "php", "javascript"]


def run(cmd):
    env = dict(os.environ, PYTHONUTF8="1")
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", env=env)
    return p.returncode, p.stdout, p.stderr


def main():
    out_b = ROOT / "scans" / "bandit" / "bandit.json"
    rc, _, err = run([sys.executable, "-m", "bandit", "-r", "code", "-f", "json",
                      "-o", str(out_b), "-q"])
    # Bandit exits 1 when it finds issues; anything else is a failure.
    if rc not in (0, 1):
        sys.exit(f"bandit failed ({rc}): {err}")

    out_s = ROOT / "scans" / "semgrep" / "semgrep.json"
    cmd = [SEMGREP, "scan", "--metrics=off", "--json", "-o", str(out_s),
           "--no-git-ignore", "--timeout", "60"]
    for r in RULESETS:
        cmd += ["--config", str(RULES / f"{r}.yaml")]
    for pat in ("*.py", "*.php", "*.js", "*.html"):
        cmd += ["--include", pat]
    cmd.append("code")
    rc, _, err = run(cmd)
    if rc != 0:
        sys.exit(f"semgrep failed ({rc}): {err[-2000:]}")

    _, bv, _ = run([sys.executable, "-m", "bandit", "--version"])
    _, sv, _ = run([SEMGREP, "--version"])
    info = {
        "scanned_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bandit_version": bv.split("\n")[0].split()[-1],
        "semgrep_version": sv.strip(),
        "rulesets": {
            r: {
                "source": f"https://semgrep.dev/c/p/{r}",
                "rules": sum(1 for l in (RULES / f"{r}.yaml").read_text(encoding="utf-8").splitlines()
                             if l.startswith("- id:")),
                "sha256": hashlib.sha256((RULES / f"{r}.yaml").read_bytes()).hexdigest(),
            } for r in RULESETS
        },
    }
    s = json.loads(out_s.read_text(encoding="utf-8"))
    b = json.loads(out_b.read_text(encoding="utf-8"))
    info["semgrep_results"] = len(s["results"])
    info["semgrep_errors"] = len(s.get("errors", []))
    info["semgrep_files_scanned"] = len(s.get("paths", {}).get("scanned", []))
    info["bandit_results"] = len(b["results"])
    info["bandit_errors"] = len(b.get("errors", []))
    (ROOT / "scans" / "run_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
