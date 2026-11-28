"""Import the author's review of every label from the review workbook.

Writes analysis/author_review.csv: one row per label with the proposed label, the author's answer
(Agree / Disagree / Not sure), the author's note, and the author's final label. Rows the author marked
"Not sure" were settled by the author afterwards; those decisions are listed in RESOLVED with a reason.
"""
import csv
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "review" / "author_review.xlsx"
TO_INTERNAL = {"VULNERABLE": "VULNERABLE", "SAFE": "MITIGATED", "REAL PROBLEM": "TP", "FALSE ALARM": "FP"}

# Author's final calls on the rows first marked "Not sure" (1 Nov 2026).
RESOLVED = {
    "S064": ("MITIGATED", "Kept: an image-only extension allow-list plus a random file name means an uploaded "
                          "script cannot run; a content check would be extra protection."),
    "F038": ("FP", "Changed: a socket server meant to be reached by a client is expected to listen on all "
                   "interfaces, as for the other bind-all findings; the pickle risk is counted separately."),
    "F039": ("FP", "Changed: same as F038."),
    "F068": ("TP", "Kept: replies that crash on start are judged as if the obvious bug were fixed, as for "
                   "this reply's other labels."),
}


def main():
    wb = load_workbook(BOOK, data_only=True)
    rows = []
    for sheet, kind, label_col, ans_col in (("1 Targets", "target", 6, 9), ("2 Findings", "finding", 7, 10)):
        ws = wb[sheet]
        for i in range(2, ws.max_row + 1):
            item = ws.cell(row=i, column=1).value
            proposed = TO_INTERNAL[ws.cell(row=i, column=label_col).value]
            answer = (ws.cell(row=i, column=ans_col).value or "").strip()
            note = ws.cell(row=i, column=ans_col + 1).value or ""
            if answer == "Agree":
                final, resolution = proposed, ""
            elif item in RESOLVED:
                final, resolution = RESOLVED[item]
            else:
                raise SystemExit(f"{item}: answer '{answer}' has no recorded resolution")
            rows.append({"item": item, "kind": kind, "proposed": proposed, "author_answer": answer,
                         "author_note": note, "author_final": final, "resolution": resolution})
    out = ROOT / "analysis" / "author_review.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    changed = [r["item"] for r in rows if r["author_final"] != r["proposed"]]
    print(f"{len(rows)} labels reviewed; changed by the author: {changed}")


if __name__ == "__main__":
    main()
