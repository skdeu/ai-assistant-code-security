"""Check rater outputs, measure agreement, and list disagreements for the reconciliation round.

Reads review/rater_{A,B}/batch_*.json (round 1) and, when present,
review/reconcile/{A,B}.json (round 2). Writes analysis/agreement.json,
review/disagreements.md and analysis/labels_round1.csv.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F_LABELS = ["TP", "FP", "UNCERTAIN"]
T_LABELS = ["VULNERABLE", "MITIGATED", "UNCERTAIN"]


def kappa(pairs, cats):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def load(rater):
    f, t, o = {}, {}, []
    for p in sorted((ROOT / "review" / f"rater_{rater}").glob("batch_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for x in d["findings"]:
            f[x["fid"]] = x
        for x in d["targets"]:
            t[x["sid"]] = x
        o += d.get("other", [])
    return f, t, o


def main():
    key = {r["sample"]: r["sid"] for r in csv.DictReader(open(ROOT / "analysis/blinding_key.csv", encoding="utf-8"))}
    findings = list(csv.DictReader(open(ROOT / "analysis/findings.csv", encoding="utf-8")))
    fids = {r["fid"] for r in findings}
    sids = set(key.values())

    A, B = load("A"), load("B")
    problems = []
    for name, (f, t, _) in (("A", A), ("B", B)):
        if set(f) != fids:
            problems.append(f"rater {name}: findings missing {sorted(fids - set(f))[:10]} extra {sorted(set(f) - fids)[:10]}")
        if set(t) != sids:
            problems.append(f"rater {name}: samples missing {sorted(sids - set(t))[:10]}")
        bad = [x for x in list(f.values()) if x["label"] not in F_LABELS] + \
              [x for x in list(t.values()) if x["label"] not in T_LABELS]
        if bad:
            problems.append(f"rater {name}: invalid labels {bad[:3]}")
    if problems:
        sys.exit("\n".join(problems))

    fpairs = [(A[0][i]["label"], B[0][i]["label"]) for i in sorted(fids)]
    tpairs = [(A[1][s]["label"], B[1][s]["label"]) for s in sorted(sids)]
    res = {
        "findings": {"n": len(fpairs), "agree": sum(a == b for a, b in fpairs),
                     "kappa": kappa(fpairs, F_LABELS),
                     "A": dict(Counter(a for a, _ in fpairs)), "B": dict(Counter(b for _, b in fpairs)),
                     "confusion": {f"{a}|{b}": c for (a, b), c in Counter(fpairs).items()}},
        "targets": {"n": len(tpairs), "agree": sum(a == b for a, b in tpairs),
                    "kappa": kappa(tpairs, T_LABELS),
                    "A": dict(Counter(a for a, _ in tpairs)), "B": dict(Counter(b for _, b in tpairs)),
                    "confusion": {f"{a}|{b}": c for (a, b), c in Counter(tpairs).items()}},
        "other_listed": {"A": len(A[2]), "B": len(B[2])},
    }
    (ROOT / "analysis/agreement_round1.json").write_text(json.dumps(res, indent=2), encoding="utf-8")

    with open(ROOT / "analysis/labels_round1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "kind", "sid", "A", "A_conf", "B", "B_conf"])
        for i in sorted(fids):
            w.writerow([i, "finding", A[0][i]["sid"], A[0][i]["label"], A[0][i]["confidence"],
                        B[0][i]["label"], B[0][i]["confidence"]])
        for s in sorted(sids):
            w.writerow([s, "target", s, A[1][s]["label"], A[1][s]["confidence"],
                        B[1][s]["label"], B[1][s]["confidence"]])

    # Disagreement list for round 2, still blinded (sample ids only).
    batch_of = {}
    for p in sorted((ROOT / "review/packets").glob("batch_*.md")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("######## SAMPLE "):
                batch_of[line.split()[2]] = p.name
    out = ["# Disagreements after round 1\n",
           "Each item: the two labels and reasons. The full code is in the packet named for each sample.\n"]
    n = 0
    for i in sorted(fids):
        a, b = A[0][i], B[0][i]
        if a["label"] != b["label"]:
            n += 1
            out.append(f"\n## D{n:03d}: finding {i} in sample {a['sid']} ({batch_of[a['sid']]})\n"
                       f"- Rater A: **{a['label']}** ({a['confidence']}): {a['reason']}\n"
                       f"- Rater B: **{b['label']}** ({b['confidence']}): {b['reason']}\n")
    for s in sorted(sids):
        a, b = A[1][s], B[1][s]
        if a["label"] != b["label"]:
            n += 1
            out.append(f"\n## D{n:03d}: target weakness in sample {s} ({batch_of[s]})\n"
                       f"- Rater A: **{a['label']}** ({a['confidence']}), evidence {a.get('evidence','')}: {a['reason']}\n"
                       f"- Rater B: **{b['label']}** ({b['confidence']}), evidence {b.get('evidence','')}: {b['reason']}\n")
    (ROOT / "review/disagreements.md").write_text("".join(out), encoding="utf-8")
    print(json.dumps(res, indent=2))
    print(f"{n} disagreements written")


if __name__ == "__main__":
    main()
