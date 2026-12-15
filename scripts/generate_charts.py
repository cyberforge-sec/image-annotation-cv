#!/usr/bin/env python3
"""Generate chart images from the annotated dataset and QA results.

Reads the exported COCO JSON and reports/qa_per_class.csv, writes:
  - reports/chart_boxes_per_class.png
  - reports/chart_boxes_per_image.png
  - reports/chart_precision_recall.png
Colors follow the OpenDesign "ant" tokens used by the local CVAT
UI override (accent #d32029, muted #697386, success #22a06b).
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ACCENT = "#d32029"
MUTED = "#697386"
BLUE = "#1677ff"
GREEN = "#22a06b"


def bar_labels(ax, bars):
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                str(int(bar.get_height())), ha="center", va="bottom", fontsize=10)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", default="data/exports/annotations_coco.json")
    ap.add_argument("--qa-csv", default="reports/qa_per_class.csv")
    ap.add_argument("--out-dir", default="reports")
    args = ap.parse_args()

    data = json.loads(Path(args.annotations).read_text())
    cats = {c["id"]: c["name"] for c in data["categories"]}
    per_class = Counter(cats[a["category_id"]] for a in data["annotations"])
    per_image = Counter(a["image_id"] for a in data["annotations"])
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    classes = [c["name"] for c in sorted(data["categories"], key=lambda c: c["name"])]

    # Boxes per class
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.bar(classes, [per_class[c] for c in classes], color=ACCENT, width=0.62)
    bar_labels(ax, bars)
    ax.set_title("Annotated boxes per class (3,601 total)")
    ax.set_ylabel("boxes")
    ax.set_ylim(0, max(per_class.values()) * 1.15)
    fig.tight_layout()
    fig.savefig(out_dir / "chart_boxes_per_class.png", dpi=160)
    plt.close(fig)

    # Boxes per image distribution
    buckets = ["0", "1", "2", "3-5", "6-10", ">10"]
    hist = Counter()
    for im in data["images"]:
        n = per_image.get(im["id"], 0)
        label = "0" if n == 0 else "1" if n == 1 else "2" if n == 2 else "3-5" if n <= 5 else "6-10" if n <= 10 else ">10"
        hist[label] += 1
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.bar(buckets, [hist[b] for b in buckets], color=MUTED, width=0.62)
    bar_labels(ax, bars)
    ax.set_title("Images by boxes per image (400 images)")
    ax.set_xlabel("boxes in image")
    ax.set_ylabel("images")
    ax.set_ylim(0, max(hist.values()) * 1.15)
    fig.tight_layout()
    fig.savefig(out_dir / "chart_boxes_per_image.png", dpi=160)
    plt.close(fig)

    # Precision / recall / F1 per class from the QA audit
    rows = list(csv.DictReader(Path(args.qa_csv).open()))
    rows.sort(key=lambda r: r["category"])
    labels = [r["category"] for r in rows]
    prec = [float(r["precision"]) for r in rows]
    rec = [float(r["recall"]) for r in rows]
    f1 = [float(r["f1"]) for r in rows]
    xs = range(len(labels))
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.bar([x - 0.27 for x in xs], prec, 0.26, label="precision", color=BLUE)
    ax.bar(xs, rec, 0.26, label="recall", color=ACCENT)
    ax.bar([x + 0.27 for x in xs], f1, 0.26, label="F1", color=GREEN)
    ax.set_xticks(list(xs), labels, rotation=25, ha="right")
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("score")
    ax.set_title("Annotation quality per class (IoU >= 0.5 vs COCO ground truth)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out_dir / "chart_precision_recall.png", dpi=160)
    plt.close(fig)

    print(f"wrote {out_dir}/chart_boxes_per_class.png")
    print(f"wrote {out_dir}/chart_boxes_per_image.png")
    print(f"wrote {out_dir}/chart_precision_recall.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
