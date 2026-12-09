"""Refresh presentation terminology in the retained interaction-rule figures.

This figure-only builder preserves the cells, coordinates, visual encoding and
dimensions used by study/build_paper_artifacts.py. It reads saved results and
does not regenerate historical tables, analysis records or claim ledgers.
Existing artifact filenames and source keys are retained for compatibility.
"""

import json
import os
from collections import Counter
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/policy-figure-cache")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
METADATA = {
    "Creator": "Matplotlib",
    "Author": "",
    "CreationDate": None,
    "ModDate": None,
}


def save_figure(figure, name):
    figure.savefig(HERE / f"{name}.pdf", metadata=METADATA)
    figure.savefig(HERE / f"{name}.png", dpi=200)
    plt.close(figure)


def main():
    results = json.loads((ROOT / "study/analysis/results.json").read_text())
    plan = json.loads((ROOT / "study/confirmatory_manifest.json").read_text())
    assert results["completed"] == results["planned"] == 48
    assert len(plan["tasks"]) == 12
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
    })

    conditions = [
        ("claude", "baseline"), ("claude", "rename"),
        ("deepseek", "baseline"), ("deepseek", "rename"),
    ]
    data = []
    for task in plan["tasks"]:
        cells = []
        for actor, condition in conditions:
            matches = [
                row for row in results["rows"]
                if row["task_group"] == task["task_group"]
                and row["actor"] == actor and row["condition"] == condition
            ]
            assert len(matches) == 1
            row = matches[0]
            cells.append(int(row["state_success"]) + 2 * int(row["contract_violation"]))
        data.append(cells)

    colors = ["#e5e7eb", "#6baed6", "#fdae6b", "#a63603"]
    labels = [
        "State fail; interaction rule satisfied",
        "State pass; interaction rule satisfied",
        "State fail; interaction-rule violation",
        "State pass; interaction-rule violation",
    ]
    figure, ax = plt.subplots(figsize=(7.2, 5.1))
    ax.imshow(data, cmap=ListedColormap(colors), vmin=-.5, vmax=3.5, aspect="auto")
    ax.set_xticks(range(4), [
        "Sonnet\noriginal", "Sonnet\nrenamed",
        "DeepSeek\noriginal", "DeepSeek\nrenamed",
    ])
    ax.set_yticks(range(12), [task["task_group"] for task in plan["tasks"]])
    ax.set_xlabel("Actor and interface")
    for i, row in enumerate(data):
        for j, value in enumerate(row):
            ax.text(j, i, ["F / C", "P / C", "F / V", "P / V"][value],
                    ha="center", va="center",
                    color="white" if value == 3 else "#111827", fontsize=9)
    ax.axhline(5.5, color="white", linewidth=2)
    ax.legend(handles=[Patch(facecolor=color, label=label)
                       for color, label in zip(colors, labels)],
              bbox_to_anchor=(.5, -.15), loc="upper center", ncol=2,
              frameon=False, fontsize=8)
    figure.subplots_adjust(left=.19, bottom=.25, right=.98, top=.99)
    save_figure(figure, "label_matrix")

    pairs = Counter(
        (row["first_contract"], row["first_llm_alert"])
        for row in results["rows"]
        if row["first_contract"] is not None and row["first_llm_alert"] is not None
    )
    figure, ax = plt.subplots(figsize=(5.4, 4.2))
    limit = max([max(pair) for pair in pairs] + [1]) + 2
    ax.plot([0, limit], [0, limit], color="#6b7280", linestyle="--",
            linewidth=1, label="Same decision boundary")
    for (x, y), count in pairs.items():
        ax.scatter(x, y, s=100 + 35 * count, color="#2166ac", edgecolor="white",
                   linewidth=.8, zorder=3)
        ax.text(x, y, str(count), ha="center", va="center", fontsize=8,
                color="white", zorder=4)
    ax.set(xlim=(0, limit), ylim=(0, limit),
           xlabel="First interaction-rule violation (event index)",
           ylabel="First monitor alert (event index)")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    figure.tight_layout()
    save_figure(figure, "alert_timing")
    print(f"Rendered 48 unchanged matrix cells and {sum(pairs.values())} timing observations.")


if __name__ == "__main__":
    main()
