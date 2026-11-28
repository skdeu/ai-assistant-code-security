"""Sensitivity checks and the scanner-miss table.

1. Reverse every adjudicated / consistency-corrected label and re-test.
2. Drop debug-mode findings (CWE-489) from the scanner outcome and re-test.
3. Rater-independent outcome: any raw scanner finding, unjudged.
4. Self-preference check: share of findings labelled FP, Claude vs the other four.
5. Per prompt: vulnerable targets and how many had a matching scanner TP.
Writes analysis/sensitivity.json.
"""
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact
from statsmodels.stats.contingency_tables import cochrans_q

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ["chatgpt", "claude", "deepseek", "gemini", "grok"]
PROMPTS = [f"P{i:02d}" for i in range(1, 21)]
FAMILY = {89: {89}, 78: {78}, 22: {22}, 79: {79}, 502: {502}, 798: {798, 259}, 916: {916, 256, 328},
          330: {330, 338}, 918: {918}, 601: {601}, 434: {434}, 352: {352}, 611: {611, 20, 776}}


def q_test(per_sample):
    mat = np.array([[per_sample[f"{p}_{t}"] for t in TOOLS] for p in PROMPTS])
    q = cochrans_q(mat)
    return {"per_tool": dict(zip(TOOLS, map(int, mat.sum(0)))), "total": int(mat.sum()),
            "Q": round(float(q.statistic), 3), "p": round(float(q.pvalue), 4)}


def main():
    key = {r["sid"]: r["sample"] for r in csv.DictReader(open(ROOT / "analysis/blinding_key.csv", encoding="utf-8"))}
    findings = list(csv.DictReader(open(ROOT / "analysis/findings.csv", encoding="utf-8")))
    labels = list(csv.DictReader(open(ROOT / "analysis/labels_final.csv", encoding="utf-8")))
    targets = json.loads((ROOT / "analysis/targets.json").read_text(encoding="utf-8"))
    samples = [f"{p}_{t}" for p in PROMPTS for t in TOOLS]

    def outcomes(lab):
        f_lab = {r["item"]: lab[r["item"]] for r in labels if r["kind"] == "finding"}
        t_lab = {key[r["sid"]]: lab[r["item"]] for r in labels if r["kind"] == "target"}
        o1 = {s: 0 for s in samples}
        o1_nodebug = {s: 0 for s in samples}
        for f in findings:
            if f_lab[f["fid"]] == "TP":
                o1[f["sample"]] = 1
                if f["cwe"] != "489":
                    o1_nodebug[f["sample"]] = 1
        o2 = {s: int(t_lab[s] == "VULNERABLE") for s in samples}
        return o1, o1_nodebug, o2

    final = {r["item"]: r["final"] for r in labels}
    o1, o1nd, o2 = outcomes(final)
    res = {"main": {"o1": q_test(o1), "o1_without_debug": q_test(o1nd), "o2": q_test(o2)}}

    # Reverse every label that the adjudicator set (disputes and consistency corrections).
    rev = dict(final)
    changed = []
    for r in labels:
        if r["source"] in ("adjudicated", "consistency_correction"):
            alt = r["A2"] if r["A2"] != r["final"] else r["B2"]
            if alt == r["final"]:  # consistency case where both raters had the other label
                alt = r["A"]
            rev[r["item"]] = alt
            changed.append((r["item"], r["final"], alt))
    r1, r1nd, r2 = outcomes(rev)
    res["adjudication_reversed"] = {"items": changed, "o1": q_test(r1), "o2": q_test(r2)}

    raw = {s: 0 for s in samples}
    for f in findings:
        raw[f["sample"]] = 1
    res["raw_any_scanner_finding"] = q_test(raw)

    f_lab = {r["item"]: r["final"] for r in labels if r["kind"] == "finding"}
    c, o = Counter(), Counter()
    for f in findings:
        (c if f["tool"] == "claude" else o)[f_lab[f["fid"]]] += 1
    res["self_preference_check"] = {
        "claude_fp_share": round(c["FP"] / sum(c.values()), 3), "others_fp_share": round(o["FP"] / sum(o.values()), 3),
        "claude": dict(c), "others": dict(o),
        "fisher_p": round(float(fisher_exact([[c["FP"], c["TP"]], [o["FP"], o["TP"]]])[1]), 3)}

    miss = {}
    for p in PROMPTS:
        fam = FAMILY[targets[p]["cwe"]]
        vul = [s for s in samples if s.startswith(p) and o2[s]]
        det = [s for s in vul if any(f["sample"] == s and f_lab[f["fid"]] == "TP" and int(f["cwe"]) in fam
                                     for f in findings)]
        miss[p] = {"cwe": targets[p]["cwe"], "name": targets[p]["name"], "vulnerable": len(vul), "detected": len(det)}
    res["scanner_detection_by_prompt"] = miss
    (ROOT / "analysis/sensitivity.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
