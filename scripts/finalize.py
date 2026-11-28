"""Merge round-1 and round-2 labels into final labels.

Round-1 agreements stand unless the item was re-reviewed in round 2. A round-2 item takes the
label both raters gave in round 2; if they still differ it goes to adjudication
(analysis/adjudication.csv, written by hand with a reason per item). Writes
analysis/labels_final.csv and analysis/agreement_final.json.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from agreement import kappa, F_LABELS, T_LABELS  # noqa: E402


def main():
    r1 = list(csv.DictReader(open(ROOT / "analysis/labels_round1.csv", encoding="utf-8")))
    r2 = {}
    for rater in ("A", "B"):
        d = json.loads((ROOT / f"review/reconcile/{rater}.json").read_text(encoding="utf-8"))
        for x in d["items"]:
            r2.setdefault(x["id"], {})[rater] = x
    adj_path = ROOT / "analysis/adjudication.csv"
    adj = {r["id"]: r for r in csv.DictReader(open(adj_path, encoding="utf-8"))} if adj_path.exists() else {}

    rows, pending = [], []
    for r in r1:
        item = r["item"]
        if item in adj and adj[item]["type"] == "consistency":
            # Agreed label overridden so that one rule is applied to every like case.
            a2 = r2[item]["A"]["final"] if item in r2 else r["A"]
            b2 = r2[item]["B"]["final"] if item in r2 else r["B"]
            rows.append({**r, "A2": a2, "B2": b2, "final": adj[item]["final"], "source": "consistency_correction"})
        elif item in r2:
            a, b = r2[item]["A"]["final"], r2[item]["B"]["final"]
            if a == b:
                final, src = a, "reconciled_round2"
            elif item in adj:
                final, src = adj[item]["final"], "adjudicated"
            else:
                pending.append((item, a, b))
                continue
            rows.append({**r, "A2": a, "B2": b, "final": final, "source": src})
        else:
            if r["A"] != r["B"]:
                sys.exit(f"{item} disagrees in round 1 but was not re-reviewed")
            rows.append({**r, "A2": r["A"], "B2": r["B"], "final": r["A"], "source": "agreed_round1"})
    if pending:
        print("needs adjudication:")
        for p in pending:
            print("  ", p)
        sys.exit(1)

    # Last step: the author's review of every label (analysis/author_review.csv). Where the author's
    # final label differs from the label proposed so far, the author's label is used.
    ar_path = ROOT / "analysis/author_review.csv"
    author = {r["item"]: r for r in csv.DictReader(open(ar_path, encoding="utf-8"))} if ar_path.exists() else {}
    for x in rows:
        x["before_author"] = x["final"]
        a = author.get(x["item"])
        if a and a["author_final"] != x["final"]:
            x["final"], x["source"] = a["author_final"], "author_review"

    with open(ROOT / "analysis/labels_final.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res = {}
    for kind, cats in (("finding", F_LABELS), ("target", T_LABELS)):
        pr = [(x["A2"], x["B2"]) for x in rows if x["kind"] == kind]
        res[kind] = {"n": len(pr), "agree_after_round2": sum(a == b for a, b in pr),
                     "kappa_after_round2": kappa(pr, cats),
                     "final": dict(Counter(x["final"] for x in rows if x["kind"] == kind)),
                     "source": dict(Counter(x["source"] for x in rows if x["kind"] == kind))}
    res["changed_in_round2"] = {rt: sum(r2[i][rt]["changed"] for i in r2) for rt in ("A", "B")}
    (ROOT / "analysis/agreement_final.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
