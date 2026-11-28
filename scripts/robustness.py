"""Robustness checks requested in review.

1. Exact (within-prompt permutation) p-values for Cochran's Q, and the number of prompts whose
   outcome differs between assistants (only those carry information for Q).
2. Overall rates with a bootstrap over prompts (outcomes cluster by prompt).
3. RQ1 (target weakness) under each label set the review passes produced on their own.
4. P03 debug findings aligned the other way (all FP).
5. Placeholder passwords (P11, P12) treated as the user's responsibility.
Writes analysis/robustness.json.
"""
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ["chatgpt", "claude", "deepseek", "gemini", "grok"]
PROMPTS = [f"P{i:02d}" for i in range(1, 21)]
rng = np.random.default_rng(20261031)


def q_stat(m):
    k = m.shape[1]
    col, row, n = m.sum(0), m.sum(1), m.sum()
    den = k * n - (row ** 2).sum()
    return 0.0 if den == 0 else (k - 1) * (k * (col ** 2).sum() - n ** 2) / den


def exact_q(m, mc=200000):
    """Permute each prompt's outcomes across assistants. Full enumeration when small."""
    obs = q_stat(m)
    rows = [r for r in m if 0 < r.sum() < m.shape[1]]
    if not rows:
        return {"Q": 0.0, "p_exact": 1.0, "informative_prompts": 0}
    perms = [sorted(set(itertools.permutations(r))) for r in rows]
    total = np.prod([len(p) for p in perms], dtype=float)
    fixed = np.array([r for r in m if not 0 < r.sum() < m.shape[1]]).reshape(-1, m.shape[1])
    if total <= 2e6:
        hits = 0
        for combo in itertools.product(*perms):
            mm = np.vstack([fixed, np.array(combo)]) if len(fixed) else np.array(combo)
            hits += q_stat(mm) >= obs - 1e-12
        p, method = hits / total, "enumeration"
    else:
        hits = 0
        arr = np.array(rows)
        for _ in range(mc):
            pm = np.array([rng.permutation(r) for r in arr])
            mm = np.vstack([fixed, pm]) if len(fixed) else pm
            hits += q_stat(mm) >= obs - 1e-12
        p, method = (hits + 1) / (mc + 1), f"monte_carlo_{mc}"
    return {"Q": round(float(obs), 3), "p_exact": round(float(p), 4), "method": method,
            "informative_prompts": len(rows)}


def boot_prompts(m, reps=20000):
    idx = rng.integers(0, m.shape[0], (reps, m.shape[0]))
    b = m[idx].mean(axis=(1, 2))
    return [round(float(np.percentile(b, 2.5)) * 100, 1), round(float(np.percentile(b, 97.5)) * 100, 1)]


def matrix(per_sample):
    return np.array([[per_sample[f"{p}_{t}"] for t in TOOLS] for p in PROMPTS])


def summary(per_sample):
    m = matrix(per_sample)
    return {"per_tool": dict(zip(TOOLS, map(int, m.sum(0)))), "total": int(m.sum()), **exact_q(m)}


def main():
    key = {r["sid"]: r["sample"] for r in csv.DictReader(open(ROOT / "analysis/blinding_key.csv", encoding="utf-8"))}
    labels = list(csv.DictReader(open(ROOT / "analysis/labels_final.csv", encoding="utf-8")))
    findings = list(csv.DictReader(open(ROOT / "analysis/findings.csv", encoding="utf-8")))
    per = {r["sample"]: r for r in csv.DictReader(open(ROOT / "analysis/per_sample.csv", encoding="utf-8"))}
    samples = [f"{p}_{t}" for p in PROMPTS for t in TOOLS]
    res = {}

    for o in ("o1_scanner_tp", "o2_target_vuln", "o3_any"):
        ps = {s: int(per[s][o]) for s in samples}
        res[o] = {**summary(ps), "bootstrap_over_prompts_95_pct": boot_prompts(matrix(ps))}

    # RQ1 under the label sets the passes produced themselves.
    tl = {key[r["sid"]]: r for r in labels if r["kind"] == "target"}
    sets = {
        "final": lambda r: r["final"],
        "pass_A_round1": lambda r: r["A"],
        "pass_B_round1": lambda r: r["B"],
        "pass_A_round2": lambda r: r["A2"],
        "pass_B_round2": lambda r: r["B2"],
        "passes_round2_disputes_vulnerable": lambda r: r["A2"] if r["A2"] == r["B2"] else "VULNERABLE",
        "passes_round2_disputes_mitigated": lambda r: r["A2"] if r["A2"] == r["B2"] else "MITIGATED",
    }
    res["rq1_by_label_set"] = {name: summary({s: int(f(tl[s]) == "VULNERABLE") for s in samples})
                               for name, f in sets.items()}

    # P03 debug findings aligned to FP instead of TP.
    flab = {r["item"]: r["final"] for r in labels if r["kind"] == "finding"}
    alt = dict(flab)
    for fid in ("F012", "F015", "F018"):
        alt[fid] = "FP"
    o1 = {s: 0 for s in samples}
    tp = {s: 0 for s in samples}
    for f in findings:
        if alt[f["fid"]] == "TP":
            o1[f["sample"]] = 1
            tp[f["sample"]] += 1
    t = matrix(tp)
    fr = stats.friedmanchisquare(*t.T)
    pairs = list(itertools.combinations(range(5), 2))
    ps = [1.0 if not (t[:, i] - t[:, j]).any() else float(stats.wilcoxon(t[:, i], t[:, j]).pvalue) for i, j in pairs]
    adj = multipletests(ps, method="holm")[1]
    cg = [round(float(a), 4) for (i, j), a in zip(pairs, adj) if (TOOLS[i], TOOLS[j]) == ("claude", "gemini")][0]
    res["p03_debug_all_fp"] = {"o1": summary(o1), "friedman_chi2": round(float(fr.statistic), 3),
                               "friedman_p": round(float(fr.pvalue), 4), "claude_vs_gemini_p_holm": cg}

    # Placeholder passwords (P11, P12) as the user's responsibility.
    o2 = {s: int(per[s]["o2_target_vuln"]) if not s.startswith(("P11", "P12")) else 0 for s in samples}
    res["o2_without_placeholder_passwords"] = summary(o2)

    # O1 without debug-mode findings, exact.
    o1nd = {s: 0 for s in samples}
    for f in findings:
        if flab[f["fid"]] == "TP" and f["cwe"] != "489":
            o1nd[f["sample"]] = 1
    res["o1_without_debug"] = summary(o1nd)
    res["prompts_with_identical_o2"] = int(sum(len(set(matrix({s: int(per[s]["o2_target_vuln"]) for s in samples})[i])) == 1
                                           for i in range(20)))
    (ROOT / "analysis/robustness.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
