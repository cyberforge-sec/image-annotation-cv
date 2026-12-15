#!/usr/bin/env python3
"""Render bounding boxes over images for visual inspection.

Draws boxes from --annotations (green). With --gt, also draws the
ground-truth boxes (red) on the same images so disagreements are
visible at a glance. Output PNGs land in --out-dir.
"""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

PALETTE_MINE = (0, 200, 0)
PALETTE_GT = (255, 0, 0)


def load_by_image(path):
    data = json.loads(Path(path).read_text())
    cats = {c["id"]: c["name"] for c in data.get("categories", [])}
    by_image = {}
    for im in data.get("images", []):
        by_image[im["file_name"]] = []
    for ann in data.get("annotations", []):
        for im in data.get("images", []):
            if im["id"] == ann["image_id"]:
                by_image[im["file_name"]].append((cats.get(ann["category_id"], "?"), ann["bbox"]))
                break
    return by_image


def draw_boxes(draw, boxes, color, width):
    for name, (x, y, w, h) in boxes:
        draw.rectangle([x, y, x + w, y + h], outline=color, width=width)
        draw.text((x + 2, max(0, y - 12)), name, fill=color)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", required=True, help="My annotations (COCO JSON, green)")
    ap.add_argument("--gt", help="Optional ground-truth COCO JSON (red)")
    ap.add_argument("--images-dir", required=True)
    ap.add_argument("--out-dir", default="figures/annotated_samples")
    ap.add_argument("--limit", type=int, default=30, help="Max images to render (sorted by file name)")
    args = ap.parse_args()

    mine = load_by_image(args.annotations)
    gt = load_by_image(args.gt) if args.gt else {}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    names = sorted(mine)[: args.limit]
    rendered = missing = 0
    for name in names:
        path = Path(args.images_dir) / name
        if not path.exists():
            missing += 1
            continue
        with Image.open(path).convert("RGB") as img:
            draw = ImageDraw.Draw(img)
            lw = max(2, img.width // 400)
            draw_boxes(draw, mine.get(name, []), PALETTE_MINE, lw)
            if args.gt:
                draw_boxes(draw, gt.get(name, []), PALETTE_GT, lw)
            img.save(out_dir / Path(name).with_suffix(".png").name)
            rendered += 1
    print(f"rendered={rendered} missing={missing} out_dir={out_dir}")
    if args.gt:
        print("legend: green = mine, red = ground truth")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
