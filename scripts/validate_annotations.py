#!/usr/bin/env python3
"""Validate a COCO-format annotations JSON.

Checks schema integrity, box geometry (positive size, inside image
bounds when dimensions are known), category/image referential
integrity, duplicate boxes (same image+class, IoU > 0.9), and missing
image files when --images-dir is given.

Exit code 1 if any error is found, 0 otherwise.
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path


def iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ix = max(0.0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", required=True, help="COCO JSON to validate")
    ap.add_argument("--images-dir", help="Folder with images; enables missing-file checks")
    ap.add_argument("--output", default="reports/validation_errors.csv")
    ap.add_argument("--dup-iou", type=float, default=0.9, help="IoU above which same-class boxes count as duplicates")
    args = ap.parse_args()

    data = json.loads(Path(args.annotations).read_text())
    errors = []  # (image_id, file_name, annotation_id, category, message)

    cats = {}
    for c in data.get("categories", []):
        if c["id"] in cats:
            errors.append(("", "", "", c.get("name", ""), f"duplicate category id {c['id']}"))
        cats[c["id"]] = c["name"]

    images = {}
    for im in data.get("images", []):
        if im["id"] in images:
            errors.append((im["id"], im.get("file_name", ""), "", "", f"duplicate image id {im['id']}"))
        images[im["id"]] = im
        if args.images_dir and not (Path(args.images_dir) / im["file_name"]).exists():
            errors.append((im["id"], im["file_name"], "", "", "image file missing on disk"))

    grouped = defaultdict(list)
    n_ann = 0
    for ann in data.get("annotations", []):
        n_ann += 1
        aid, iid, cid = ann.get("id", ""), ann.get("image_id"), ann.get("category_id")
        fname = images.get(iid, {}).get("file_name", "")
        catname = cats.get(cid, f"unknown-id:{cid}")
        if cid not in cats:
            errors.append((iid, fname, aid, catname, "unknown category_id"))
        if iid not in images:
            errors.append((iid, fname, aid, catname, "unknown image_id"))
            continue
        bbox = ann.get("bbox") or []
        if len(bbox) != 4:
            errors.append((iid, fname, aid, catname, f"bbox must have 4 values, got {bbox}"))
            continue
        x, y, w, h = (float(v) for v in bbox)
        if w <= 0 or h <= 0:
            errors.append((iid, fname, aid, catname, f"non-positive box size w={w} h={h}"))
        if x < 0 or y < 0:
            errors.append((iid, fname, aid, catname, f"negative origin x={x} y={y}"))
        im = images[iid]
        if "width" in im and "height" in im:
            if x + w > float(im["width"]) + 1 or y + h > float(im["height"]) + 1:
                errors.append((iid, fname, aid, catname,
                               f"box exceeds image bounds ({im['width']}x{im['height']}): x+w={x+w:.1f} y+h={y+h:.1f}"))
        if "area" in ann and w * h > 0:
            if abs(float(ann["area"]) - w * h) / (w * h) > 0.02:
                errors.append((iid, fname, aid, catname, f"area {ann['area']} disagrees with bbox area {w*h:.1f}"))
        grouped[(iid, cid)].append((aid, catname, [x, y, w, h]))

    n_dup = 0
    for (iid, _cid), boxes in grouped.items():
        fname = images.get(iid, {}).get("file_name", "")
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                if iou(boxes[i][2], boxes[j][2]) > args.dup_iou:
                    n_dup += 1
                    errors.append((iid, fname, boxes[j][0], boxes[j][1],
                                   f"duplicate of annotation {boxes[i][0]} (IoU>{args.dup_iou})"))

    annotated_ids = {a.get("image_id") for a in data.get("annotations", [])}
    n_empty = sum(1 for iid in images if iid not in annotated_ids)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["image_id", "file_name", "annotation_id", "category", "error"])
        wcsv.writerows(errors)

    print(f"images={len(images)} annotations={n_ann} categories={len(cats)}")
    print(f"duplicates={n_dup} images_without_boxes={n_empty}")
    print(f"errors={len(errors)} -> {out}")
    for e in errors[:20]:
        print("  ", e)
    if len(errors) > 20:
        print(f"   ... and {len(errors) - 20} more (see CSV)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
