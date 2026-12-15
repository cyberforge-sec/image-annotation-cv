#!/usr/bin/env python3
"""Curate a small, class-balanced subset from COCO val2017.

Reads the official instances JSON, keeps only target classes with
non-crowd, reasonably-sized boxes, then greedily selects images that
cover the rarest classes first (deterministic, seed fixed).

Outputs:
  - manifest CSV (image_id, file_name, n_target_boxes, classes_present)
  - subset ground-truth JSON (selected images/annotations/categories only)
Optionally copies the selected image files to --copy-to.

The subset ground truth is for the QA audit only and must never be
imported into the annotation task (annotation stays blind).
"""

import argparse
import csv
import json
import random
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

TARGET_CLASSES = ["person", "bicycle", "car", "motorcycle", "bus", "truck"]
MIN_BOX_SIDE = 10  # px; mirrors the guidelines' minimum-size rule


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", required=True, help="instances_val2017.json")
    ap.add_argument("--images-dir", help="Folder with val2017 images (for --copy-to)")
    ap.add_argument("--target-images", type=int, default=400)
    ap.add_argument("--min-instances", type=int, default=80, help="Minimum instances per class")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--manifest", default="data/subset_manifest.csv")
    ap.add_argument("--subset-json", default="data/raw/coco/instances_subset_gt.json")
    ap.add_argument("--copy-to", help="Copy selected images into this folder")
    args = ap.parse_args()

    data = json.loads(Path(args.annotations).read_text())
    cats = {c["id"]: c["name"] for c in data["categories"]}
    target_ids = {cid for cid, name in cats.items() if name in TARGET_CLASSES}
    if len(target_ids) != len(TARGET_CLASSES):
        print(f"ERROR: expected {TARGET_CLASSES}, found {[cats[i] for i in sorted(target_ids)]}", file=sys.stderr)
        return 1

    anns_by_image = defaultdict(list)
    for ann in data["annotations"]:
        if ann["category_id"] not in target_ids or ann.get("iscrowd", 0):
            continue
        x, y, w, h = ann["bbox"]
        if w < MIN_BOX_SIDE or h < MIN_BOX_SIDE:
            continue
        anns_by_image[ann["image_id"]].append(ann)

    images = {im["id"]: im for im in data["images"] if im["id"] in anns_by_image}
    rng = random.Random(args.seed)
    pool = list(images)
    rng.shuffle(pool)  # deterministic tie-breaking

    selected: list[int] = []
    counts: Counter = Counter()
    remaining = set(pool)
    # Greedy coverage: always take the image whose classes are currently rarest.
    while remaining and (len(selected) < args.target_images or any(counts[c] < args.min_instances for c in TARGET_CLASSES)):
        def rarity(img_id: int) -> float:
            present = {cats[a["category_id"]] for a in anns_by_image[img_id]}
            return sum(1.0 / (counts[c] + 1) for c in present)

        best = max(sorted(remaining), key=rarity)
        selected.append(best)
        remaining.discard(best)
        for a in anns_by_image[best]:
            counts[cats[a["category_id"]]] += 1

    # Report minimum-instance guarantee honestly instead of failing silently.
    short = {c: counts[c] for c in TARGET_CLASSES if counts[c] < args.min_instances}
    if short:
        print(f"WARNING: classes below min instances after selection: {short}", file=sys.stderr)
    print(f"Selected {len(selected)} images")
    for c in TARGET_CLASSES:
        print(f"  {c}: {counts[c]} instances")

    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["image_id", "file_name", "n_target_boxes", "classes_present"])
        for img_id in sorted(selected):
            anns = anns_by_image[img_id]
            present = ";".join(sorted({cats[a["category_id"]] for a in anns}))
            writer.writerow([img_id, images[img_id]["file_name"], len(anns), present])
    print(f"Wrote manifest: {manifest_path}")

    subset = {
        "info": {"description": "Curated COCO val2017 subset (QA ground truth only)"},
        "licenses": data.get("licenses", []),
        "images": [images[i] for i in sorted(selected)],
        "annotations": [a for i in sorted(selected) for a in anns_by_image[i]],
        "categories": [c for c in data["categories"] if c["id"] in target_ids],
    }
    subset_path = Path(args.subset_json)
    subset_path.parent.mkdir(parents=True, exist_ok=True)
    subset_path.write_text(json.dumps(subset))
    print(f"Wrote subset ground truth: {subset_path}")

    if args.copy_to:
        if not args.images_dir:
            print("ERROR: --copy-to requires --images-dir", file=sys.stderr)
            return 1
        dest = Path(args.copy_to)
        dest.mkdir(parents=True, exist_ok=True)
        missing = 0
        for img_id in selected:
            src = Path(args.images_dir) / images[img_id]["file_name"]
            if src.exists():
                shutil.copy2(src, dest / src.name)
            else:
                missing += 1
        print(f"Copied {len(selected) - missing} images to {dest} (missing: {missing})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
