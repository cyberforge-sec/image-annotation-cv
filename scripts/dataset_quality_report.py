#!/usr/bin/env python3
"""Audit my annotations against official COCO ground truth.

Matching: per image and per class (matched by category *name*),
greedy by descending IoU; a pair counts as TP at IoU >= threshold.
Reports precision/recall/F1 per class and overall, mean IoU of
matched boxes, and the full FP/FN listing. Writes a Markdown report,
CSV files, and a precision/recall bar chart.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ix = max(0.0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def load(path):
    data = json.loads(Path(path).read_text())
    cats = {c["id"]: c["name"] for c in data.get("categories", [])}
    file_by_id = {im["id"]: im["file_name"] for im in data.get("images", [])}
    by_key = defaultdict(list)  # (file_name, class_name) -> [bbox, ...]
    for ann in data.get("annotations", []):
        key_img = file_by_id.get(ann["image_id"], str(ann["image_id"]))
        by_key[(key_img, cats.get(ann["category_id"], "?"))].append([float(v) for v in ann["bbox"]])
    return by_key


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mine", required=True, help="My annotations (COCO JSON)")
    ap.add_argument("--gt", required=True, help="Ground-truth COCO JSON")
    ap.add_argument("--iou-threshold", type=float, default=0.5)
    ap.add_argument("--out-dir", default="reports")
    args = ap.parse_args()

    mine, gt = load(args.mine), load(args.gt)
    classes = sorted({c for _f, c in mine} | {c for _f, c in gt})
    stats = {c: {"tp": 0, "fp": 0, "fn": 0, "iou_sum": 0.0} for c in classes}
    errors = []  # (file_name, class, kind, bbox)

    keys = set(mine) | set(gt)
    for (fname, cls) in keys:
        m_boxes = mine.get((fname, cls), [])
        g_boxes = gt.get((fname, cls), [])
        pairs = []
        for mi, mb in enumerate(m_boxes):
            for gi, gb in enumerate(g_boxes):
                v = iou(mb, gb)
                if v >= args.iou_threshold:
                    pairs.append((v, mi, gi))
        pairs.sort(reverse=True)
        used_m, used_g = set(), set()
        for v, mi, gi in pairs:
            if mi in used_m or gi in used_g:
                continue
            used_m.add(mi)
            used_g.add(gi)
            s = stats[cls]
            s["tp"] += 1
            s["iou_sum"] += v
        s = stats[cls]
        for mi, mb in enumerate(m_boxes):
            if mi not in used_m:
                s["fp"] += 1
                errors.append((fname, cls, "FP", mb))
        for gi, gb in enumerate(g_boxes):
            if gi not in used_g:
                s["fn"] += 1
                errors.append((fname, cls, "FN", gb))

    def prf(tp, fp, fn):
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f = 2 * p * r / (p + r) if p + r else 0.0
        return p, r, f

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tot_tp = sum(s["tp"] for s in stats.values())
    tot_fp = sum(s["fp"] for s in stats.values())
    tot_fn = sum(s["fn"] for s in stats.values())
    tot_iou = sum(s["iou_sum"] for s in stats.values())
    op, orr, of = prf(tot_tp, tot_fp, tot_fn)

    with (out_dir / "qa_per_class.csv").open("w", newline="") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["category", "tp", "fp", "fn", "precision", "recall", "f1", "mean_iou_matched"])
        for c in classes:
            s = stats[c]
            p, r, f1 = prf(s["tp"], s["fp"], s["fn"])
            wcsv.writerow([c, s["tp"], s["fp"], s["fn"], f"{p:.4f}", f"{r:.4f}", f"{f1:.4f}",
                           f"{s['iou_sum']/s['tp']:.4f}" if s["tp"] else ""])

    with (out_dir / "qa_errors.csv").open("w", newline="") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["file_name", "category", "kind", "x", "y", "w", "h"])
        for fname, cls, kind, b in sorted(errors):
            wcsv.writerow([fname, cls, kind, *[f"{v:.1f}" for v in b]])

    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(classes))
    ax.bar([x - 0.2 for x in xs], [prf(stats[c]["tp"], stats[c]["fp"], stats[c]["fn"])[0] for c in classes], 0.4, label="precision")
    ax.bar([x + 0.2 for x in xs], [prf(stats[c]["tp"], stats[c]["fp"], stats[c]["fn"])[1] for c in classes], 0.4, label="recall")
    ax.set_xticks(list(xs), classes, rotation=30, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("score")
    ax.set_title(f"Annotation QA vs COCO ground truth (IoU>={args.iou_threshold})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "qa_precision_recall.png", dpi=150)
    plt.close(fig)

    lines = [
        "# Dataset Quality Report (vs COCO ground truth)",
        "",
        f"- IoU threshold: {args.iou_threshold}",
        f"- Overall precision {op:.4f} | recall {orr:.4f} | F1 {of:.4f}",
        f"- TP={tot_tp} FP={tot_fp} FN={tot_fn}",
        f"- Mean IoU of matched boxes: {tot_iou/tot_tp:.4f}" if tot_tp else "- Mean IoU: n/a",
        "",
        "| Class | TP | FP | FN | Precision | Recall | F1 | Mean IoU (matched) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in classes:
        s = stats[c]
        p, r, f1 = prf(s["tp"], s["fp"], s["fn"])
        miou = f"{s['iou_sum']/s['tp']:.4f}" if s["tp"] else "-"
        lines.append(f"| {c} | {s['tp']} | {s['fp']} | {s['fn']} | {p:.4f} | {r:.4f} | {f1:.4f} | {miou} |")
    lines += ["", f"FP/FN detail: `qa_errors.csv` ({len(errors)} rows). Chart: `qa_precision_recall.png`."]
    (out_dir / "qa_report.md").write_text("\n".join(lines) + "\n")

    print(f"overall P={op:.4f} R={orr:.4f} F1={of:.4f} TP={tot_tp} FP={tot_fp} FN={tot_fn}")
    print(f"wrote: {out_dir}/qa_report.md, qa_per_class.csv, qa_errors.csv, qa_precision_recall.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
