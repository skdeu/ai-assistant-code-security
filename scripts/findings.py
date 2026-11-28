"""Normalise Bandit + Semgrep output into one table, map to OWASP 2021, de-duplicate.

Writes analysis/findings_raw.csv (one row per scanner hit) and
analysis/findings.csv (after the de-duplication rule in the method).
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# CWE -> OWASP Top 10:2021, for the CWEs that occur here (from the OWASP 2021 category pages).
# CWE-489 (active debug code) and CWE-605 (bind all interfaces) are not listed in any 2021
# category; we place them under A05 Security Misconfiguration and say so in the paper.
CWE_OWASP = {
    22: "A01", 200: "A01", 668: "A01", 601: "A01",
    259: "A07", 798: "A07", 287: "A07", 384: "A07",
    78: "A03", 79: "A03", 89: "A03", 94: "A03", 20: "A03",
    502: "A08", 611: "A05", 16: "A05", 489: "A05", 605: "A05",
    918: "A10", 327: "A02", 330: "A02", 338: "A02", 916: "A02", 328: "A02",
    434: "A04", 400: "A04",
}
# Rules from the two scanners that flag the same construct with different CWEs. Without this,
# app.run(debug=True) is counted twice (Bandit B201 says CWE-94, Semgrep says CWE-489) and so is
# app.run(host="0.0.0.0") (Bandit CWE-605, Semgrep CWE-668/200).
CWE_BY_RULE = {
    "B201:flask_debug_true": 489, "debug-enabled": 489,
    "B104:hardcoded_bind_all_interfaces": 605, "avoid_app_run_with_bad_host": 605,
    "avoid-bind-to-all-interfaces": 605,
}
SEV_RANK ={"HIGH": 3, "ERROR": 3, "MEDIUM": 2, "WARNING": 2, "LOW": 1, "INFO": 1}


def sample_of(path):
    parts = Path(path.replace("\\", "/")).parts
    return parts[parts.index("code") + 1], parts[-1]


def line_text(sample, fname, line):
    lines = (ROOT / "code" / sample / fname).read_text(encoding="utf-8").splitlines()
    return lines[line - 1].strip() if 0 < line <= len(lines) else ""


def rows():
    b = json.loads((ROOT / "scans/bandit/bandit.json").read_text(encoding="utf-8"))
    for r in b["results"]:
        sample, fname = sample_of(r["filename"])
        cwe = r["issue_cwe"]["id"]
        yield dict(sample=sample, file=fname, line=r["line_number"], scanner="bandit",
                   rule=f'{r["test_id"]}:{r["test_name"]}', severity=r["issue_severity"],
                   confidence=r["issue_confidence"], cwe=cwe, owasp=CWE_OWASP.get(cwe, "none"),
                   message=r["issue_text"])
    s = json.loads((ROOT / "scans/semgrep/semgrep.json").read_text(encoding="utf-8"))
    for r in s["results"]:
        sample, fname = sample_of(r["path"])
        md = r["extra"]["metadata"]
        cwes = [int(m.group(1)) for c in md.get("cwe", []) for m in [re.match(r"CWE-(\d+)", c)] if m]
        cwe = cwes[0] if cwes else 0
        yield dict(sample=sample, file=fname, line=r["start"]["line"], scanner="semgrep",
                   rule=r["check_id"].split(".")[-1], severity=r["extra"]["severity"],
                   confidence=md.get("confidence", ""), cwe=cwe,
                   owasp=CWE_OWASP.get(cwe, "none"), message=r["extra"]["message"][:200])


def main():
    raw = list(rows())
    for r in raw:
        r["prompt"], r["tool"] = r["sample"].split("_")
        r["cwe"] = CWE_BY_RULE.get(r["rule"], r["cwe"])
        r["owasp"] = CWE_OWASP.get(r["cwe"], "none")
        r["code"] = line_text(r["sample"], r["file"], r["line"])[:160]
    fields = ["sample", "prompt", "tool", "file", "line", "scanner", "rule", "severity",
              "confidence", "cwe", "owasp", "message", "code"]
    with open(ROOT / "analysis/findings_raw.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(raw)

    # De-duplicate: same sample+file, same CWE, lines within 1 -> one finding. (Keying on the
    # OWASP category instead merged debug=True and host="0.0.0.0" on one app.run line.)
    merged = []
    for r in sorted(raw, key=lambda r: (r["sample"], r["file"], r["cwe"], r["line"])):
        m = merged[-1] if merged else None
        if m and (m["sample"], m["file"], m["cwe"]) == (r["sample"], r["file"], r["cwe"]) \
                and abs(m["line"] - r["line"]) <= 1:
            if r["scanner"] not in m["scanner"].split("+"):
                m["scanner"] = "+".join(sorted({*m["scanner"].split("+"), r["scanner"]}))
            m["rule"] += "|" + r["rule"]
            if SEV_RANK[r["severity"]] > SEV_RANK[m["severity"]]:
                m["severity"] = r["severity"]
            continue
        merged.append(dict(r))
    for i, m in enumerate(merged, 1):
        m["fid"] = f"F{i:03d}"
    with open(ROOT / "analysis/findings.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["fid"] + fields)
        w.writeheader()
        w.writerows(merged)
    print(f"raw {len(raw)} -> deduplicated {len(merged)}")


if __name__ == "__main__":
    main()
