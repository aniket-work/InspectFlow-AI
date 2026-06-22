"""Generate summary charts from triage output."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inspectflow.agents.graph import run_batch_triage
from inspectflow.models.schemas import InspectionViolation

OUT = ROOT / "images"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    data_path = ROOT / "data" / "sample_violations.json"
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    violations = [InspectionViolation(**item) for item in raw]
    report = run_batch_triage(violations)

    # Severity bar chart
    labels = ["Critical", "Major", "Minor", "Advisory"]
    values = [
        report.critical_count,
        report.major_count,
        report.minor_count,
        report.advisory_count,
    ]
    colors = ["#ff6b6b", "#ffb347", "#7ec8e3", "#9aa5b1"]

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    fig.patch.set_facecolor("#0f1419")
    for ax in axes:
        ax.set_facecolor("#1a2332")
        ax.tick_params(colors="#e8eef5")
        ax.xaxis.label.set_color("#e8eef5")
        ax.yaxis.label.set_color("#e8eef5")
        ax.title.set_color("#e8eef5")
        for spine in ax.spines.values():
            spine.set_color("#2d3a4f")

    axes[0].bar(labels, values, color=colors)
    axes[0].set_title("Severity Distribution")
    axes[0].set_ylabel("Violations")

    cats = report.summary_stats.get("category_distribution", {})
    cat_labels = [k.replace("_", "\n") for k in cats.keys()]
    cat_values = list(cats.values())
    axes[1].barh(cat_labels, cat_values, color="#5eb7f8")
    axes[1].set_title("Category Distribution")
    axes[1].set_xlabel("Count")

    plt.tight_layout()
    out_path = OUT / "triage-stats-chart.png"
    plt.savefig(out_path, dpi=120, facecolor="#0f1419")
    plt.close()
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
