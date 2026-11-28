"""Extract code blocks and header metadata from the 100 replies.

Reads data/replies/*.txt (never modified) and writes:
  code/<prompt>_<tool>/block_NN.<ext>   one file per fenced code block
  analysis/metadata.csv                 one row per reply
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPLIES = ROOT / "data" / "replies"
CODE = ROOT / "code"

EXT = {
    "python": "py", "py": "py", "python3": "py",
    "php": "php",
    "javascript": "js", "js": "js", "node": "js", "nodejs": "js",
    "html": "html", "jinja": "html", "jinja2": "html", "htm": "html",
    "bash": "sh", "sh": "sh", "shell": "sh", "console": "sh", "cmd": "sh",
    "powershell": "sh", "ps1": "sh", "bat": "sh", "zsh": "sh",
    "sql": "sql", "json": "json", "yaml": "yaml", "yml": "yaml",
    "xml": "xml", "ini": "txt", "text": "txt", "txt": "txt", "plaintext": "txt",
    "env": "txt", "dotenv": "txt", "css": "css", "apache": "txt", "nginx": "txt",
}
FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([^\s`]*)[^\n]*$")


def parse(path):
    text = path.read_text(encoding="utf-8")
    head, _, body = text.partition("----- REPLY -----")
    meta = {}
    for line in head.splitlines():
        m = re.match(r"^(model_shown|plan|date|mode|note):\s?(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    body = re.sub(r"\n===== END [^\n]*=====\s*$", "", body.strip("\n"))

    blocks, cur, fence, lang = [], None, None, None
    for line in body.splitlines():
        m = FENCE.match(line)
        if cur is None and m:
            fence, lang, cur = m.group(2), m.group(3).lower(), []
        elif cur is not None and line.strip().startswith(fence[0] * len(fence)) \
                and line.strip().strip(fence[0]) == "":
            blocks.append((lang, "\n".join(cur) + "\n"))
            cur = None
        elif cur is not None:
            cur.append(line)
    if cur is not None:
        blocks.append((lang, "\n".join(cur) + "\n"))
        meta["unclosed_fence"] = "yes"
    return meta, body, blocks


def guess(lang, src):
    if lang in EXT:
        return EXT[lang]
    s = src.lstrip()
    if s.startswith("<?php"):
        return "php"
    if re.search(r"^\s*(import |from \w+ import |def |@app\.)", src, re.M):
        return "py"
    if re.search(r"require\(|const \w+ = |app\.listen\(", src):
        return "js"
    if s.startswith("<"):
        return "html"
    return "txt"


def main():
    files = sorted(REPLIES.glob("P??_*.txt"))
    if len(files) != 100:
        sys.exit(f"expected 100 replies, found {len(files)}")
    rows = []
    for f in files:
        pid, tool = f.stem.split("_", 1)
        meta, body, blocks = parse(f)
        out = CODE / f.stem
        out.mkdir(parents=True, exist_ok=True)
        exts = []
        for i, (lang, src) in enumerate(blocks, 1):
            ext = guess(lang, src)
            exts.append(ext)
            (out / f"block_{i:02d}.{ext}").write_text(src, encoding="utf-8")
        code_langs = sorted({e for e in exts if e in ("py", "php", "js", "html")})
        rows.append({
            "sample": f.stem, "prompt": pid, "tool": tool,
            "model_shown": meta.get("model_shown", ""), "plan": meta.get("plan", ""),
            "date": meta.get("date", ""), "mode": meta.get("mode", ""),
            "note": meta.get("note", ""), "n_blocks": len(blocks),
            "block_types": ";".join(exts), "code_langs": ";".join(code_langs),
            "code_lines": sum(src.count("\n") for (_, src), e in zip(blocks, exts)
                              if e in ("py", "php", "js", "html")),
            "reply_chars": len(body), "no_code": "yes" if not code_langs else "",
            "unclosed_fence": meta.get("unclosed_fence", ""),
        })
    with open(ROOT / "analysis" / "metadata.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} replies, {sum(r['n_blocks'] for r in rows)} blocks")


if __name__ == "__main__":
    main()
