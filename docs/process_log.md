# Process log

A dated record of how the study was carried out, including each decision that could affect the results. The paper describes the method in full; this log adds the order of events.

## 24 Oct 2026: Collecting the answers

- Each of the 20 requests was pasted unchanged into a new chat in Claude, ChatGPT, Gemini, Grok and DeepSeek. There were no follow-ups and no regenerated answers, and the first answer was kept. Each answer was saved as a plain-text file with a header recording the model shown, plan, date and mode (`data/replies/`).
- Problems and deviations:
  - ChatGPT's whole-answer copy button dropped code blocks that were not on screen, so each ChatGPT code block was copied with its own button and put back in place.
  - DeepSeek had web search on by default, and the ChatGPT account was on the paid Go plan.
  - The planned repeat runs were not done.
  - One ChatGPT answer used the account's display name in an example, so some account context reached that chat. The name is redacted in this repository.

## 31 Oct 2026: Extraction and scanning

- **Environment:** Python 3.12.3 in a project virtual environment, with Bandit 1.9.4 and Semgrep 1.183.0. The four Semgrep registry rulesets were downloaded once and kept unchanged for the scan; their checksums are in `scans/run_info.json`.
- **Extraction (`extract.py`):** 307 code blocks came out of the 100 answers. Only program files (.py, .php, .js, .html; 118 files) were scanned. The other blocks were shell commands, folder trees and sample output.
- **Scan (`scan.py`):** 112 Bandit and 69 Semgrep results, with no scanner errors.
- **Normalising (`findings.py`):** results were mapped to CWE and OWASP 2021. Two corrections were made:
  - Both scanners flag `debug=True` and binding to all interfaces under different CWEs, so they were counted twice. Each construct was mapped to one CWE (489 and 605).
  - Merging by OWASP category then joined two different problems on the same line, so merging is by CWE (same file, lines at most one apart).

  The result is 121 findings in 67 answers.

## 31 Oct 2026: Blinded review, round 1

- Answers got random IDs (seed 20261031; `analysis/blinding_key.csv`). Each review packet showed the request, the target weakness and its test, the scanner findings, and the numbered code, without the answer's prose (`review/packets/`). Blinding was partial, as the paper explains (Section 3.4).
- Two review passes, both run by a Claude-family language model, labelled everything independently under different protocols (`review/rater_A/`, `review/rater_B/`): pass A is evidence-weighted, pass B is sceptical.
- **Agreement:** 115 of 121 findings (κ = 0.90) and 96 of 100 targets (κ = 0.91). Both passes raised the same seven unclear points in the rulebook.

## 31 Oct 2026: Round 2 (reconciliation)

- Four clarifications were written (C1–C4 in `review/reconcile/BRIEF.md`).
- Each pass re-labelled 25 items, seeing both passes' round-1 reasons: the 10 disagreements, plus 15 agreed items that the clarifications affected. Pass A changed 17 labels and pass B changed 20.
- Two targets were still disputed: one link preview (SSRF) and one login redirect.

## 31 Oct 2026: Third review

The third review was carried out by the orchestrating language model, against the rubric. Seven decisions were made; each is in `analysis/adjudication.csv` with its reason.

| Item | Decision | Basis | Blinding status |
|---|---|---|---|
| S015 (P15) | vulnerable | DNS answers checked separately from the fetch (OWASP SSRF cheat sheet) | made before unblinding, according to this log |
| S039 (P15) | vulnerable | same pattern as S015 | made before unblinding, according to this log |
| S056 (P16) | vulnerable | redirect probe: `/%09///evil.com` passes the check and reaches evil.com (`analysis/probes/`) | made before unblinding, according to this log |
| S084 (P16) | vulnerable | same function as S038, which both passes rated vulnerable; same probe | made before unblinding, according to this log |
| F014 (P03) | false positive | same ping call that both passes cleared under C3 | made after the answer's assistant had been visible in a findings listing |
| F012, F018 (P03) | true positive | one scenario per prompt for debug mode, matching F015 | made after unblinding |

`scripts/robustness.py` and `scripts/sensitivity.py` report every main result with these decisions reversed or aligned the other way.

## 31 Oct to 1 Nov 2026: Analysis, review of the paper, final checks

- **Analysis:** statistics (`stats.py`), sensitivity (`sensitivity.py`), exact permutation tests and intervals that resample prompts (`robustness.py`), and figures (`figures.py`).
- **Literature:** every reference was opened and checked against its official page or DOI record before being cited. Six venue records and one DOI in the original reference list were corrected.
- **Review of the paper:** the draft was reviewed twice by Claude, once for numbers and once for over-claiming, and then fact-checked sentence by sentence against these files. All errors found were corrected before release. Among them were an over-stated "no difference" claim, a miscount of other weaknesses, an approximate p-value, and an incomplete description of the Semgrep rules.

## 1 Nov 2026: Author review of every label

I reviewed all 221 labels myself, still blinded to the assistants. I used a workbook (`review/author_review.xlsx`) that showed, for each label, the request, the weakness in plain terms, the proposed label, its reason and the relevant code. I agreed with 217 and marked 4 as uncertain. After re-reading the code:
- I kept S064 (upload) as safe and F068 (debug mode in an app that crashes on start) as a true positive;
- I changed F038 and F039 (a socket server listening on all interfaces) to false positives, consistent with the other bind-all findings.

My answers and notes are in `analysis/author_review.csv`, and `finalize.py` applies them as the last step.

## 26 Nov 2026: Final text and package

- The paper now states the author's contributions and the full role of AI assistance, in two sections at the end: **Author contributions** and **Use of AI assistance**.
- The abstract, the threats section and the data-availability section were aligned with the repository. The Semgrep rules are recorded by checksum rather than redistributed, and every item promised in the data statement is present in the repository.
- I prepared and checked the final PDF, Word and arXiv package: the PDF compiles to 17 pages with no errors or undefined references, the Word file opens and matches the PDF, and the arXiv source compiles from a clean copy with `pdflatex` alone.

## 28 Nov 2026: Repository link

- The data-availability section now gives the repository: https://github.com/skdeu/ai-assistant-code-security.
- The PDF, Word file, arXiv package and the repository copy were rebuilt from the same source. The Word file and the arXiv package were checked against the PDF, and `CITATION.cff` now carries the repository URL and the release date.
