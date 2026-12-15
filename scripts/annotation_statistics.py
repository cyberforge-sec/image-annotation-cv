#!/usr/bin/env python3
"""Dataset statistics for a COCO-format annotations JSON.

Writes per-class statistics (count, size buckets, mean box size),
per-image box-count distribution, and a Markdown summary.
Size buckets follow the COCO convention by box area:
small < 32^2, medium < 96^2, large >= 96^2.
"""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def bucket(area: float) -> str:
    if area < 32 * 32:
        return "small"
    if area < 96 * 96:
        return "medium"
    return "large"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", required=True)
    ap.add_argument("--out-dir", default="reports")
    args = ap.parse_args()

    data = json.loads(Path(args.annotations).read_text())
    cats = {c["id"]: c["name"] for c in data.get("categories", [])}
    per_class = defaultdict(lambda: {"n": 0, "w": 0.0, "h": 0.0, "small": 0, "medium": 0, "large": 0})
    per_image = Counter()
    for ann in data.get("annotations", []):
        name = cats.get(ann["category_id"], f"unknown:{ann['category_id']}")
        _x, _y, w, h = (float(v) for v in ann["bbox"])
        s = per_class[name]
        s["n"] += 1
        s["w"] += w
        s["h"] += h
        s[bucket(w * h)] += 1
        per_image[ann["image_id"]] += 1

    total = sum(s["n"] for s in per_class.values())
    n_images = len(data.get("images", []))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with (out_dir / "statistics_by_class.csv").open("w", newline="") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["category", "instances", "share_pct", "mean_w", "mean_h", "small", "medium", "large"])
        for name in sorted(per_class):
            s = per_class[name]
            wcsv.writerow([name, s["n"], f"{100*s['n']/total:.1f}" if total else "0.0",
                           f"{s['w']/s['n']:.1f}", f"{s['h']/s['n']:.1f}", s["small"], s["medium"], s["large"]])

    hist = Counter()
    for im in data.get("images", []):
        n = per_image.get(im["id"], 0)
        label = "0" if n == 0 else "1" if n == 1 else "2" if n == 2 else "3-5" if n <= 5 else "6-10" if n <= 10 else ">10"
        hist[label] += 1
    with (out_dir / "statistics_by_image.csv").open("w", newline="") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["boxes_per_image_bucket", "images"])
        for label in ["0", "1", "2", "3-5", "6-10", ">10"]:
            wcsv.writerow([label, hist.get(label, 0)])

    lines = [
        "# Annotation Statistics",
        "",
        f"- Images: {n_images}",
        f"- Total boxes: {total}",
        f"- Mean boxes/image: {total / n_images:.2f}" if n_images else "- Mean boxes/image: n/a",
        f"- Images without boxes: {hist.get('0', 0)}",
        "",
        "| Class | Instances | Share % | Mean W | Mean H | Small | Medium | Large |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in sorted(per_class):
        s = per_class[name]
        lines.append(f"| {name} | {s['n']} | {100*s['n']/total:.1f} | {s['w']/s['n']:.1f} | {s['h']/s['n']:.1f} | {s['small']} | {s['medium']} | {s['large']} |")
    (out_dir / "statistics_summary.md").write_text("\n".join(lines) + "\n")

    print(f"images={n_images} boxes={total}")
    for name in sorted(per_class):
        print(f"  {name}: {per_class[name]['n']}")
    print(f"wrote: {out_dir}/statistics_by_class.csv, statistics_by_image.csv, statistics_summary.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
