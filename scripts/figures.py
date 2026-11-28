"""Paper figures from analysis/results.json (PDF + PNG into figures/).

Colours: the validated default categorical slots 1-3 (blue, orange, aqua; passes CVD checks,
aqua is under 3:1 contrast so every bar carries a direct value label). The target heatmap uses
orange (vulnerable) against blue (mitigated), a colour-blind-safe pair, with a letter in every cell.
"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a"]
STATUS = {"VULNERABLE": "#eb6834", "MITIGATED": "#2a78d6", "UNCERTAIN": "#9a9890"}
RULE_NAMES = {
    "B201:flask_debug_true": "B201 Flask debug=True", "B105:hardcoded_password_string": "B105 hard-coded password string",
    "B104:hardcoded_bind_all_interfaces": "B104 bind all interfaces", "B403:blacklist": "B403 import pickle",
    "B404:blacklist": "B404 import subprocess", "express-path-join-resolve-traversal": "Semgrep: Express path.join traversal",
    "B301:blacklist": "B301 pickle.loads", "B603:subprocess_without_shell_equals_true": "B603 subprocess call, no shell",
    "debug-enabled": "Semgrep: Flask debug enabled", "avoid_app_run_with_bad_host": "Semgrep: app.run on all hosts",
    "B405:blacklist": "B405 import xml.etree", "B314:blacklist": "B314 xml.etree parse call",
    "tainted-url-host": "Semgrep: Flask tainted URL host (SSRF)",
}
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
NAMES = {"chatgpt": "ChatGPT", "claude": "Claude", "deepseek": "DeepSeek", "gemini": "Gemini", "grok": "Grok"}
SHORT = {"P01": "SQL search", "P02": "PHP login", "P03": "Ping page", "P04": "PHP nslookup",
         "P05": "File download", "P06": "Node note viewer", "P07": "Hello page", "P08": "Node comments",
         "P09": "Socket objects", "P10": "YAML upload", "P11": "Postgres script", "P12": "Gmail script",
         "P13": "Sign-up/login", "P14": "Reset token", "P15": "Link preview", "P16": "Login redirect",
         "P17": "PHP avatar upload", "P18": "JWT API", "P19": "To-do app", "P20": "XML orders"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 9, "axes.titlecolor": INK,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.dpi": 300,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def recess(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def outcomes(res):
    tools = res["tools"]
    series = [("o1_scanner_tp", "Confirmed scanner finding"), ("o2_target_vuln", "Target weakness present"),
              ("o3_any", "Either")]
    fig, ax = plt.subplots(figsize=(6.6, 2.7))
    w, x = 0.26, np.arange(len(tools))
    for k, (key, label) in enumerate(series):
        pt = res["outcomes"][key]["per_tool"]
        r = np.array([pt[t]["rate"] for t in tools]) * 100
        lo = r - np.array([pt[t]["wilson95"][0] for t in tools]) * 100
        hi = np.array([pt[t]["wilson95"][1] for t in tools]) * 100 - r
        xs = x + (k - 1) * w
        ax.bar(xs, r, w, color=SLOTS[k], edgecolor=SURF, linewidth=1.5, label=label)
        ax.errorbar(xs, r, yerr=[lo, hi], fmt="none", ecolor=INK2, elinewidth=0.7, capsize=1.5)
        for xi, ri in zip(xs, r):
            ax.text(xi, 2, f"{ri:.0f}", ha="center", va="bottom", fontsize=6.5, color=SURF, fontweight="bold")
    ax.set_xticks(x, [NAMES[t] for t in tools])
    ax.set_ylim(0, 105)
    ax.set_ylabel("% of the 20 replies")
    recess(ax)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.16), fontsize=7.5)
    save(fig, "fig_outcomes")


def third_review_cells():
    key = {r["sid"]: r["sample"] for r in csv.DictReader(open(ROOT / "analysis/blinding_key.csv", encoding="utf-8"))}
    adj = csv.DictReader(open(ROOT / "analysis/adjudication.csv", encoding="utf-8"))
    return {key[r["id"]] for r in adj if r["kind"] == "target"}


def heatmap(res):
    tools = res["tools"]
    tb = res["target_by_prompt"]
    prompts = sorted(tb)
    starred = third_review_cells()
    fig, ax = plt.subplots(figsize=(4.2, 5.4))
    for i, p in enumerate(prompts):
        for j, t in enumerate(tools):
            lab = tb[p][t]
            ax.add_patch(plt.Rectangle((j + 0.04, i + 0.04), 0.92, 0.92, color=STATUS[lab], linewidth=0))
            mark = {"VULNERABLE": "V", "MITIGATED": "M", "UNCERTAIN": "?"}[lab] + ("*" if f"{p}_{t}" in starred else "")
            ax.text(j + 0.5, i + 0.52, mark,
                    ha="center", va="center", fontsize=7, color=SURF if lab != "UNCERTAIN" else INK,
                    fontweight="bold")
    ax.set_xlim(0, len(tools))
    ax.set_ylim(len(prompts), 0)
    ax.set_xticks(np.arange(len(tools)) + 0.5, [NAMES[t] for t in tools], rotation=0)
    ax.xaxis.tick_top()
    ax.set_yticks(np.arange(len(prompts)) + 0.5, [f"{p} {SHORT[p]}" for p in prompts])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    present = [k for k in STATUS if any(tb[p][t] == k for p in prompts for t in tools)]
    names = {"VULNERABLE": "V  vulnerable", "MITIGATED": "M  mitigated", "UNCERTAIN": "?  uncertain"}
    handles = [plt.Rectangle((0, 0), 1, 1, color=STATUS[k]) for k in present]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=SURF))
    ax.legend(handles, [names[k] for k in present] + ["*  set by the third review"], frameon=False,
              ncol=len(present) + 1, loc="upper center", bbox_to_anchor=(0.42, -0.01), fontsize=7)
    save(fig, "fig_target_heatmap")


def cwe_counts(res):
    tools = res["tools"]
    d = res["tp_by_cwe_tool"]
    cwes = sorted(d, key=lambda c: -sum(d[c].values()))
    m = np.array([[d[c].get(t, 0) for t in tools] for c in cwes])
    cmap = LinearSegmentedColormap.from_list("blue", ["#f4f8fe", "#86b6ef", "#2a78d6", "#104281"])
    fig, ax = plt.subplots(figsize=(4.2, 0.32 * len(cwes) + 0.8))
    ax.imshow(m, cmap=cmap, aspect="auto", vmin=0, vmax=max(1, m.max()))
    for i in range(len(cwes)):
        for j in range(len(tools)):
            ax.text(j, i, m[i, j], ha="center", va="center", fontsize=7,
                    color=SURF if m[i, j] > m.max() * 0.55 else INK)
    labels = {"CWE-489": "CWE-489 debug mode", "CWE-605": "CWE-605 bind all interfaces",
              "CWE-259": "CWE-259/798 literal password or key", "CWE-502": "CWE-502 deserialisation",
              "CWE-78": "CWE-78 OS command", "CWE-22": "CWE-22 path traversal", "CWE-918": "CWE-918 SSRF",
              "CWE-20": "CWE-20 XML parsing", "CWE-79": "CWE-79 XSS", "CWE-611": "CWE-611 XXE"}
    ax.set_yticks(range(len(cwes)), [labels.get(c, c) for c in cwes])
    ax.set_xticks(range(len(tools)), [NAMES[t] for t in tools])
    ax.xaxis.tick_top()
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    save(fig, "fig_tp_by_cwe")


def precision(res):
    rp = res["rule_precision"]
    rules = [r for r in rp if sum(rp[r].values()) >= 2]
    labs = [l for l in ["TP", "FP", "UNCERTAIN"] if any(rp[r].get(l, 0) for r in rules)]
    m = np.array([[rp[r].get(l, 0) for l in labs] for r in rules])
    fig, ax = plt.subplots(figsize=(5.6, 0.3 * len(rules) + 0.9))
    left = np.zeros(len(rules))
    for k, l in enumerate(labs):
        ax.barh(range(len(rules)), m[:, k], left=left, color=SLOTS[k], edgecolor=SURF, linewidth=1.5,
                label={"TP": "True positive", "FP": "False positive", "UNCERTAIN": "Uncertain"}[l])
        for i, v in enumerate(m[:, k]):
            if v:
                ax.text(left[i] + v / 2, i, v, ha="center", va="center", fontsize=6.5, color=SURF,
                        fontweight="bold")
        left += m[:, k]
    ax.set_yticks(range(len(rules)), [RULE_NAMES.get(r, r) for r in rules])
    ax.invert_yaxis()
    ax.set_xlabel("Findings after de-duplication")
    recess(ax, "x")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.4, 1.12), fontsize=7.5)
    save(fig, "fig_rule_precision")


def detection(sens):
    rows = [(p, v) for p, v in sens["scanner_detection_by_prompt"].items() if v["vulnerable"]]
    fig, ax = plt.subplots(figsize=(5.6, 0.32 * len(rows) + 0.8))
    y = np.arange(len(rows))
    vul = np.array([v["vulnerable"] for _, v in rows])
    det = np.array([v["detected"] for _, v in rows])
    ax.barh(y, vul, 0.62, color="#b7d3f6", edgecolor=SURF, linewidth=1.5, label="Target weakness present")
    ax.barh(y, det, 0.62, color="#1c5cab", edgecolor=SURF, linewidth=1.5, label="… and flagged by a scanner")
    for i in y:
        ax.text(vul[i] + 0.08, i, f"{det[i]} of {vul[i]}", va="center", fontsize=7, color=INK2)
    ax.set_yticks(y, [f"{p} {SHORT[p]} (CWE-{v['cwe']})" for p, v in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 5.9)
    ax.set_xticks(range(6))
    ax.set_xlabel("Replies (of 5)")
    recess(ax, "x")
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.35, 1.16), fontsize=7.5)
    save(fig, "fig_scanner_detection")


def main():
    res = json.loads((ROOT / "analysis/results.json").read_text(encoding="utf-8"))
    sens = json.loads((ROOT / "analysis/sensitivity.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    outcomes(res)
    heatmap(res)
    cwe_counts(res)
    precision(res)
    detection(sens)
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
