"""Plot the first Atlas evidence audit from its questions and API responses."""

import json
from collections import Counter
from importlib import import_module
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "benchmark" / "atlas-corpus-177"
RESULTS = ROOT / "results" / "atlas-deepseek"
BASE = RESULTS / "atlas-evidence-figure"
SUPPORTED = "#186e78"
OTHER = "#e5e8eb"
CONTRADICTED = "#ad462d"
INK = "#19272e"
QUALIFICATION_LABELS = (
    "Scientific state", "Response operator", "Discovery object",
    "Model-guided operation", "Evidence-driven update", "Separated validation",
)


def title(axis, letter, label):
    axis.set_title(label, loc="left", pad=8, x=0.085)
    axis.text(0, 1, letter, transform=axis.transAxes, va="baseline", fontweight="bold",
              transform_rotates_text=False).set_transform(
        axis.transAxes + mpl.transforms.ScaledTranslation(0, 8 / 72, axis.figure.dpi_scale_trans)
    )


def main():
    shared = import_module("run-atlas-hpc")
    atlas = shared.atlas
    rubric = json.loads((DATA / "rubric.json").read_text(encoding="utf-8"))
    items = atlas.index(atlas.read_jsonl(DATA / "items.jsonl"))
    responses = atlas.index(atlas.read_jsonl(RESULTS / "responses.jsonl"))
    if items.keys() != responses.keys():
        raise ValueError("Every question must have one response.")
    n = len(items)
    criteria = {key: Counter() for key in rubric["qualification"]}
    supported_per_item = Counter()
    operations = Counter()
    for item_id, item in items.items():
        checks = atlas.index(shared.validate_checks(
            item, json.dumps({"checks": responses[item_id]["checks"]})
        ))
        for key, counts in criteria.items():
            counts[checks[key]["status"]] += 1
        supported_per_item[sum(checks[key]["status"] == "supported" for key in criteria)] += 1
        for label, gate in rubric["operations"].items():
            if gate not in item["gates"]:
                raise ValueError(f"{gate} was not evaluated for {item_id}.")
            operations[label] += atlas.gate([checks[key] for key in rubric["gates"][gate]]) == "supported"

    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 8, "axes.titlesize": 9, "axes.spines.top": False,
        "axes.spines.right": False, "axes.linewidth": 0.7, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "pdf.fonttype": 42, "svg.fonttype": "none", "legend.frameon": False,
    })
    fig = plt.figure(figsize=(180 / 25.4, 110 / 25.4))
    grid = fig.add_gridspec(2, 2, left=0.235, right=0.97, bottom=0.20, top=0.90,
                           wspace=0.53, hspace=0.88)
    a = fig.add_subplot(grid[:, 0])
    b = fig.add_subplot(grid[0, 1])
    c = fig.add_subplot(grid[1, 1])
    title(a, "a", "Evidence by requirement")
    title(b, "b", "Joint coverage")
    title(c, "c", "Additional capabilities")

    left = [0] * len(criteria)
    for status, label, color in (
        ("supported", "Supported", SUPPORTED), ("insufficient", "Insufficient", OTHER),
        ("contradicted", "Contradicted", CONTRADICTED),
    ):
        values = [counts[status] for counts in criteria.values()]
        a.barh(QUALIFICATION_LABELS, values, left=left, height=0.62, color=color, label=label)
        left = [offset + value for offset, value in zip(left, values, strict=True)]
    a.invert_yaxis()
    a.set(xlim=(0, n), xticks=(0, 50, 100, 150, n), xlabel="Questions")
    a.legend(loc="upper left", bbox_to_anchor=(-0.04, -0.20), ncol=3, fontsize=7,
             handlelength=1.0, columnspacing=0.8, borderaxespad=0)

    scores = range(len(criteria) + 1)
    b.bar(scores, [supported_per_item[score] for score in scores], width=0.66,
          color=[OTHER] * len(criteria) + [SUPPORTED])
    b.set(xticks=list(scores), ylim=(0, 72), yticks=(0, 30, 60),
          xlabel="Requirements supported", ylabel="Questions")
    b.annotate(str(supported_per_item[len(criteria)]), (len(criteria), 0),
               xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
               color=SUPPORTED, fontweight="bold")

    op_labels = ("F  Prediction", "I  Intervention", "M  Mechanism", "D  Utility")
    c.barh(op_labels, [operations[key] for key in ("F", "I", "M", "D")],
           height=0.60, color=SUPPORTED)
    c.invert_yaxis()
    c.set(xlim=(0, 30), xticks=(0, 10, 20, 30), xlabel="Questions with support")
    for axis in (a, c):
        axis.spines["left"].set_visible(False)
        axis.tick_params(axis="y", length=0)

    fig.canvas.draw()
    from audit_panel_alignment import require_matplotlib_panel_alignment
    require_matplotlib_panel_alignment(fig, json_out=BASE.with_suffix(".alignment.json"),
                                       strict=True, require_panel_labels=True)
    fig.savefig(BASE.with_suffix(".pdf"))
    fig.savefig(BASE.with_suffix(".svg"))
    fig.savefig(BASE.with_suffix(".png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
