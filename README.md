# Security Weaknesses in Code from Five AI Chat Assistants for Beginner Programming Requests

**Author:** Sanjaykumar Sagadevan Vijayakumar (independent researcher)
**Paper:** [`paper/paper.pdf`](paper/paper.pdf)
**Repository:** https://github.com/skdeu/ai-assistant-code-security

This repository holds the data, code and results behind the paper. With it, anyone can check the findings or repeat the analysis.

## About this study

I came to this work from software practice rather than from a research group. I spent the year before it learning empirical methods in software engineering, part-time alongside other work, and then carried out the study itself full-time in October–November 2026.

## What the study did

I gave the same 20 beginner-style programming requests to five AI chat assistants (Claude, ChatGPT, Gemini, Grok and DeepSeek) on 24 October 2026. I kept the first answer each time, giving 100 answers. The requests ask for small Python/Flask, PHP and Node.js programs and never mention security, but each one naturally leads towards one known kind of security weakness.

The code in the answers was scanned with two free security scanners, Bandit and Semgrep. Every scanner finding and every answer was then reviewed against a written rulebook, with the assistants' names hidden.

## Main results

- **Overall.** The weakness each request invites was present in 31 of the 100 answers.
- **Classic weaknesses: all five handled them.** SQL injection, command injection, cross-site scripting, path traversal, unsafe parsing, password storage and file upload were defended in all 60 answers to those 12 requests.
- **Design-level weaknesses: all five failed them.** Every assistant got these five requests wrong:
  - unpickling data from a network;
  - CSRF on a to-do app;
  - a hard-coded JWT key;
  - SSRF in a link preview;
  - an open redirect after login.

  For the last two, ChatGPT's and Claude's answers count as failures only after the third review.
- **Were some assistants safer?** This could not be settled. The answer depends on a few borderline judgements (see the paper, Table 4).
- **Where the assistants did differ: confirmed scanner findings.** At least one confirmed finding appeared in 6 of 20 answers for ChatGPT and Claude, and in 14 of 20 for Gemini. The difference comes mostly from Flask debug mode being left on and from passwords written into the code.
- **The scanners:**
  - they caught 15 of the 31 invited weaknesses;
  - they caught none of the open redirects or CSRF cases;
  - 38% of what they flagged was not a real problem.

## How the labels were made (please read)

The labels were produced by a Claude-family model in two independent review passes, which were then reconciled and given a third review. The author then reviewed all 221 labels (`analysis/author_review.csv`, `review/author_review.xlsx`): 217 agreed, 4 were marked uncertain, and after re-reading the code 2 of those were kept and 2 were changed. No independent security expert verified them. Every label in this repository comes with its written reason, and the paper reports how much the results depend on the labelling choices (Sections 3.4, 4.4 and 6).

## What is in this repository

| Folder | Contents |
|---|---|
| `data/prompts/` | The 20 requests (`P01.txt` to `P20.txt`, and all of them in `ALL_PROMPTS.txt`) |
| `data/replies/` | The 100 answers, as collected, one file per answer (`P01_claude.txt` …). `replies_merged.txt` has all of them in one file |
| `code/` | The code blocks taken out of each answer (`code/P01_claude/block_01.py` …) |
| `scans/` | Raw Bandit and Semgrep output (`bandit/bandit.json`, `semgrep/semgrep.json`) and `run_info.json`, which records tool versions, rule counts and file checksums |
| `review/` | `RUBRIC.md` (the rulebook), `packets/` (what the reviewers saw, with names hidden), `rater_A/` and `rater_B/` (round-1 labels with reasons), `reconcile/` (round-2 clarifications and labels), `disagreements.md` |
| `analysis/` | `findings.csv` (all scanner findings), `labels_final.csv` (final labels), `adjudication.csv` (third-review decisions with reasons), `blinding_key.csv` (which hidden ID is which answer), `results.json`, `sensitivity.json`, `robustness.json`, `probes/` (the open-redirect test) |
| `figures/` | Every chart in the paper, as PNG and PDF |
| `scripts/` | The analysis code, in the order it runs (below) |
| `paper/` | The paper PDF and its LaTeX source |
| `docs/process_log.md` | A dated record of every step and decision |

## How to repeat the analysis

You need Python 3.12.

```
python -m venv .venv
.venv\Scripts\activate          (on macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python scripts/extract.py       # take the code out of the answers
python scripts/scan.py          # run Bandit and Semgrep (see the note on rules below)
python scripts/findings.py      # build the findings table
python scripts/blind.py         # build the blinded review packets
python scripts/agreement.py     # agreement between the two review passes
python scripts/import_author_review.py  # import the author's review of every label
python scripts/finalize.py      # merge into the final labels (applies analysis/author_review.csv)
python scripts/stats.py         # main statistics
python scripts/sensitivity.py   # sensitivity checks
python scripts/robustness.py    # exact tests and other checks (takes a few minutes)
python scripts/figures.py       # charts
```

The review steps themselves (`review/`) were done by a language model, so they cannot be re-run exactly. Their outputs are included in full.

**Semgrep rules.** The scan used four Semgrep registry rulesets (`p/python`, `p/owasp-top-ten`, `p/php`, `p/javascript`) downloaded on 31 October 2026. They are not included here, because they are covered by Semgrep's own rules license. Download them from `https://semgrep.dev/c/p/<name>` into `scans/semgrep/rules/<name>.yaml`. `scans/run_info.json` lists the SHA-256 checksum of each file used, so you can tell whether you have the same version.

## Notes on the data

- The answers are kept exactly as collected, with one exception. One ChatGPT answer (`P07_chatgpt`) used the collector's account name in an example sentence, and that name is replaced with `[name redacted]`. It appeared only in explanatory text, not in code, so no result is affected. The only visible trace is that rerunning `extract.py` gives that answer a reply length 10 characters longer than the one in `analysis/metadata.csv`, which was measured on the original text.
- Each answer file begins with a short header (model shown, plan, date, mode). The word "board" in some headers refers to the collection checklist used at the time.

## License

- **Code** (`scripts/`) is under the Apache License 2.0 (see `LICENSE` and `NOTICE`). You can use, modify and share it freely, including commercially; keep the licence and copyright notices.
- **Data, results, figures and paper** are under Creative Commons Attribution 4.0 (CC BY 4.0) (see `LICENSE-DATA.md`). You can reuse them freely, as long as you credit the author.

## How to cite

Use the "Cite this repository" button on GitHub, or:

> Sanjaykumar Sagadevan Vijayakumar. *Security Weaknesses in Code from Five AI Chat Assistants for Beginner Programming Requests.* 2026.

## Author contributions

I conceived and designed the study, wrote the 20 prompts, collected all 100 answers, reviewed all 221 labels and confirmed the seven third-review decisions, set the interpretation and conclusions, reviewed and approved the paper, and prepared and checked the final PDF, Word and arXiv package. I take full responsibility for the content.

## Use of AI assistance

I used Claude, through Claude Code, to carry out the two blinded labelling passes, the reconciliation round and the third review; to draft the review rubric; to write and run the analysis, figure, probe, scan and build scripts; to search for and check the literature; to review the draft twice and fact-check it against the data; and to draft and edit the text. I reviewed every label, and the interpretation and conclusions are mine. The five assistants compared in the study were used only as subjects.
