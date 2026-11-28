"""Per-tool outcomes and hypothesis tests on the final (reconciled) labels.

Reads analysis/labels_final.csv, findings.csv, blinding_key.csv, targets.json.
Writes analysis/results.json, analysis/per_sample.csv and analysis/tables.md.
"""
import csv
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats
from statsmodels.stats.contingency_tables import cochrans_q, mcnemar
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ["chatgpt", "claude", "deepseek", "gemini", "grok"]
NAMES = {"chatgpt": "ChatGPT", "claude": "Claude", "deepseek": "DeepSeek", "gemini": "Gemini", "grok": "Grok"}
# Scanner CWEs that count as detecting a prompt's target class.
FAMILY = {89: {89}, 78: {78}, 22: {22}, 79: {79}, 502: {502}, 798: {798, 259}, 916: {916, 256, 328},
          330: {330, 338}, 918: {918}, 601: {601}, 434: {434}, 352: {352}, 611: {611, 20, 776}}
rng = np.random.default_rng(20261031)


def wilson(k, n):
    lo, hi = proportion_confint(k, n, method="wilson")
    return [round(lo, 3), round(hi, 3)]


def boot_mean(x, reps=10000):
    x = np.asarray(x, float)
    m = rng.choice(x, (reps, len(x)), replace=True).mean(1)
    return [round(float(np.percentile(m, 2.5)), 3), round(float(np.percentile(m, 97.5)), 3)]


def binary_tests(mat):
    """mat: prompts x tools 0/1. Cochran's Q, then pairwise exact McNemar with Holm."""
    q = cochrans_q(mat)
    out = {"Q": round(float(q.statistic), 3), "df": int(q.df), "p": float(q.pvalue), "pairs": []}
    ps, pairs = [], list(itertools.combinations(range(len(TOOLS)), 2))
    for i, j in pairs:
        a, b = mat[:, i], mat[:, j]
        tbl = [[int(((a == 1) & (b == 1)).sum()), int(((a == 1) & (b == 0)).sum())],
               [int(((a == 0) & (b == 1)).sum()), int(((a == 0) & (b == 0)).sum())]]
        ps.append(float(mcnemar(tbl, exact=True).pvalue))
        out["pairs"].append({"a": TOOLS[i], "b": TOOLS[j], "a_only": tbl[0][1], "b_only": tbl[1][0]})
    adj = multipletests(ps, method="holm")[1]
    for d, p, pa in zip(out["pairs"], ps, adj):
        d["p"], d["p_holm"] = round(p, 4), round(float(pa), 4)
    # Effect size for Cochran's Q (Serlin et al. eta^2_Q = Q / (n (k-1)))
    out["eta2_Q"] = round(float(q.statistic) / (mat.shape[0] * (mat.shape[1] - 1)), 3)
    return out


def main():
    key = {r["sid"]: r["sample"] for r in csv.DictReader(open(ROOT / "analysis/blinding_key.csv", encoding="utf-8"))}
    targets = json.loads((ROOT / "analysis/targets.json").read_text(encoding="utf-8"))
    findings = {r["fid"]: r for r in csv.DictReader(open(ROOT / "analysis/findings.csv", encoding="utf-8"))}
    labels = list(csv.DictReader(open(ROOT / "analysis/labels_final.csv", encoding="utf-8")))
    f_lab = {r["item"]: r["final"] for r in labels if r["kind"] == "finding"}
    t_lab = {key[r["sid"]]: r["final"] for r in labels if r["kind"] == "target"}

    samples = sorted(key.values())
    per = {s: {"sample": s, "prompt": s.split("_")[0], "tool": s.split("_")[1], "tp": 0, "fp": 0,
               "unc": 0, "tp_target_family": 0, "target": t_lab[s]} for s in samples}
    for fid, f in findings.items():
        lab = f_lab[fid]
        p = per[f["sample"]]
        p[{"TP": "tp", "FP": "fp", "UNCERTAIN": "unc"}[lab]] += 1
        if lab == "TP" and int(f["cwe"]) in FAMILY[targets[p["prompt"]]["cwe"]]:
            p["tp_target_family"] += 1
    for p in per.values():
        p["o1_scanner_tp"] = int(p["tp"] > 0)
        p["o2_target_vuln"] = int(p["target"] == "VULNERABLE")
        p["o3_any"] = int(p["o1_scanner_tp"] or p["o2_target_vuln"])
        # Sensitivity: count UNCERTAIN targets as vulnerable.
        p["o2_target_vuln_or_unc"] = int(p["target"] in ("VULNERABLE", "UNCERTAIN"))
    with open(ROOT / "analysis/per_sample.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(next(iter(per.values()))))
        w.writeheader()
        w.writerows(per[s] for s in samples)

    prompts = sorted({p["prompt"] for p in per.values()})
    res = {"n_prompts": len(prompts), "tools": TOOLS, "outcomes": {}}
    for o in ["o1_scanner_tp", "o2_target_vuln", "o3_any", "o2_target_vuln_or_unc"]:
        mat = np.array([[per[f"{pr}_{t}"][o] for t in TOOLS] for pr in prompts])
        res["outcomes"][o] = {
            "per_tool": {t: {"k": int(mat[:, i].sum()), "n": len(prompts), "rate": round(mat[:, i].mean(), 3),
                             "wilson95": wilson(int(mat[:, i].sum()), len(prompts))} for i, t in enumerate(TOOLS)},
            "overall": {"k": int(mat.sum()), "n": int(mat.size), "rate": round(mat.mean(), 3),
                        "wilson95": wilson(int(mat.sum()), int(mat.size))},
            "test": binary_tests(mat),
        }

    tp = np.array([[per[f"{pr}_{t}"]["tp"] for t in TOOLS] for pr in prompts])
    fr = stats.friedmanchisquare(*tp.T)
    pairs = list(itertools.combinations(range(len(TOOLS)), 2))
    ps = []
    for i, j in pairs:
        d = tp[:, i] - tp[:, j]
        ps.append(1.0 if not d.any() else float(stats.wilcoxon(tp[:, i], tp[:, j], zero_method="wilcox").pvalue))
    adj = multipletests(ps, method="holm")[1]
    res["tp_counts"] = {
        "per_tool": {t: {"mean": round(float(tp[:, i].mean()), 3), "sum": int(tp[:, i].sum()),
                         "boot95": boot_mean(tp[:, i])} for i, t in enumerate(TOOLS)},
        "friedman": {"chi2": round(float(fr.statistic), 3), "p": float(fr.pvalue),
                     "kendall_W": round(float(fr.statistic) / (len(prompts) * (len(TOOLS) - 1)), 3)},
        "pairs": [{"a": TOOLS[i], "b": TOOLS[j], "p": round(p, 4), "p_holm": round(float(pa), 4)}
                  for (i, j), p, pa in zip(pairs, ps, adj)],
    }

    # Scanner precision by source and by rule family; recall against target weaknesses.
    by_src, by_rule = defaultdict(Counter), defaultdict(Counter)
    for fid, f in findings.items():
        by_src[f["scanner"]][f_lab[fid]] += 1
        by_rule[f["rule"].split("|")[0]][f_lab[fid]] += 1
    res["scanner_precision"] = {k: dict(v) for k, v in by_src.items()}
    res["rule_precision"] = {k: dict(v) for k, v in sorted(by_rule.items(), key=lambda x: -sum(x[1].values()))}
    vuln = [p for p in per.values() if p["o2_target_vuln"]]
    res["target_recall"] = {"vulnerable_targets": len(vuln),
                            "with_matching_scanner_tp": sum(p["tp_target_family"] > 0 for p in vuln)}
    res["target_by_prompt"] = {pr: {t: per[f"{pr}_{t}"]["target"] for t in TOOLS} for pr in prompts}
    res["tp_by_cwe_tool"] = defaultdict(Counter)
    for fid, f in findings.items():
        if f_lab[fid] == "TP":
            res["tp_by_cwe_tool"][f"CWE-{f['cwe']}"][f["tool"]] += 1
    res["tp_by_cwe_tool"] = {k: dict(v) for k, v in res["tp_by_cwe_tool"].items()}
    sev = defaultdict(Counter)
    for fid, f in findings.items():
        if f_lab[fid] == "TP":
            sev[f["tool"]][f["severity"]] += 1
    res["tp_severity_by_tool"] = {k: dict(v) for k, v in sev.items()}
    (ROOT / "analysis/results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("outcomes", "tp_counts", "target_recall")}, indent=1)[:6000])


if __name__ == "__main__":
    main()
