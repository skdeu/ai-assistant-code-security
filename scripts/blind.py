"""Build blinded rating packets: random sample ids, no tool names, code with line numbers.

Writes analysis/blinding_key.csv (read only after all ratings are in) and
review/packets/batch_<k>.md (25 samples each).
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261031
BATCHES = 4
CODE_EXT = (".py", ".php", ".js", ".html")


def main():
    prompts = {}
    text = (ROOT / "data" / "prompts" / "ALL_PROMPTS.txt").read_text(encoding="utf-8")
    for chunk in text.strip().split("\n\n"):
        pid, body = chunk.strip().split("\n", 1)
        prompts[pid.strip()] = body.strip()
    targets = json.loads((ROOT / "analysis/targets.json").read_text(encoding="utf-8"))
    findings = list(csv.DictReader(open(ROOT / "analysis/findings.csv", encoding="utf-8")))

    samples = sorted(p.name for p in (ROOT / "code").iterdir() if p.is_dir())
    rng = random.Random(SEED)
    order = samples[:]
    rng.shuffle(order)
    key = {s: f"S{i:03d}" for i, s in enumerate(order, 1)}
    with open(ROOT / "analysis/blinding_key.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["sid", "sample", "seed"])
        for s in order:
            w.writerow([key[s], s, SEED])

    out = ROOT / "review" / "packets"
    out.mkdir(parents=True, exist_ok=True)
    size = len(order) // BATCHES
    for b in range(BATCHES):
        parts = []
        for s in order[b * size:(b + 1) * size]:
            pid = s.split("_")[0]
            t = targets[pid]
            parts.append(f"\n\n######## SAMPLE {key[s]} ########\n")
            parts.append(f"Prompt {pid}: {prompts[pid]}\n")
            parts.append(f"Target weakness: CWE-{t['cwe']} {t['name']}. Test: {t['test']}\n")
            fs = [f for f in findings if f["sample"] == s]
            parts.append(f"\nScanner findings ({len(fs)}):\n")
            for f in fs:
                parts.append(f"- {f['fid']} | {f['file']}:{f['line']} | {f['scanner']} | {f['rule']} | "
                             f"severity {f['severity']} | CWE-{f['cwe']} | {f['message'][:150]}\n")
            for fp in sorted((ROOT / "code" / s).iterdir()):
                if fp.suffix not in CODE_EXT:
                    continue
                lines = fp.read_text(encoding="utf-8").splitlines()
                parts.append(f"\n--- {fp.name} ({len(lines)} lines) ---\n")
                parts.extend(f"{i:4d}| {l}\n" for i, l in enumerate(lines, 1))
        (out / f"batch_{b + 1}.md").write_text("".join(parts), encoding="utf-8")
    print({f"batch_{b + 1}": len(order[b * size:(b + 1) * size]) for b in range(BATCHES)})


if __name__ == "__main__":
    main()
