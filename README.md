# Image Annotation & Dataset Quality Assessment

> Status: completed — 400/400 images annotated manually in CVAT across 8 jobs (3,601 boxes), audited against official COCO ground truth. See Quality Assessment for measured results.

## Project Overview

A professional image-annotation workflow: curate a small COCO subset, annotate bounding boxes independently (blind to ground truth), then audit the result quantitatively against the official COCO ground truth. The deliverable is not only labels, but a measured quality report — the core skill of a Machine Learning Annotator.

## Problem Statement

Annotation quality determines downstream model quality, yet most portfolio projects stop at "I labeled some images". This project demonstrates the full loop: guidelines, annotation, independent review, automated validation, and error analysis (false positives/false negatives per class) with corrective iteration.

## Dataset Information

- Source: Microsoft COCO val2017 (see `data/DATASET_SOURCE.md` for license and download instructions)
- Curated subset: 400 images, stratified across 6 classes: person, bicycle, car, motorcycle, bus, truck (1,827 person / 840 car / 251 motorcycle / 236 truck / 226 bus / 221 bicycle boxes in the final annotation)
- Raw images are not redistributed in this repository

## Annotation Methodology

- Tight bounding boxes around the visible extent of each object
- Attributes recorded per box: occluded, truncated
- Objects below ~20 px height and ambiguous/crowd instances flagged, never guessed
- Annotation performed blind to ground truth; ground truth is used only for the QA audit
- A separate review pass on a different day, plus a 50-image cross-tool consistency batch in Label Studio

## Tools and Technologies

- CVAT (self-hosted, Docker) — primary bounding-box annotation, export to COCO JSON
- Label Studio (pip, Python 3.12 venv) — independent classification review and cross-tool consistency check
- Python 3.12 — curation, validation, statistics, visualization, QA reporting (`Pillow`, `matplotlib`, `numpy`)

## Annotation Examples

Rendered samples are in `figures/annotated_samples/` (green = this annotation, red = COCO ground truth) for the first 8 curated images. The CVAT editor mid-annotation is shown in `screenshots/annotation-editor-rectangle.jpg`.

## Quality Assessment

Pipeline (`scripts/`) as run on the completed annotation:

- `validate_annotations.py` — schema/bounds/duplicate checks on exported COCO JSON
- `annotation_statistics.py` — per-class and per-image box distributions
- `visualize_annotations.py` — rendered boxes: mine vs. ground truth
- `dataset_quality_report.py` — precision/recall/F1 per class at IoU ≥ 0.5 against official ground truth, mean IoU of matched boxes, FP/FN breakdown

Final audit (400 images, IoU >= 0.5, greedy matching per image/class):

| Class | TP | FP | FN | Precision | Recall | F1 | Mean IoU |
|---|---:|---:|---:|---:|---:|---:|---:|
| bicycle | 147 | 74 | 81 | 0.665 | 0.645 | 0.655 | 0.783 |
| bus | 199 | 27 | 29 | 0.881 | 0.873 | 0.877 | 0.890 |
| car | 602 | 238 | 245 | 0.717 | 0.711 | 0.714 | 0.819 |
| motorcycle | 191 | 60 | 38 | 0.761 | 0.834 | 0.796 | 0.779 |
| person | 1,237 | 590 | 334 | 0.677 | 0.787 | 0.728 | 0.799 |
| truck | 193 | 43 | 68 | 0.818 | 0.740 | 0.777 | 0.840 |

**Overall: Precision 0.713 · Recall 0.764 · F1 0.738 · mean matched IoU 0.812** (TP=2,569, FP=1,032, FN=795).
Validation found exactly 1 remaining bounds error in 3,601 boxes (one truck box 5 px beyond the right edge in `000000007386.jpg`; see `reports/validation_errors.csv`), and zero duplicates. Full detail: `reports/qa_report.md`, `reports/qa_per_class.csv`, `reports/qa_errors.csv`, `reports/qa_precision_recall.png`, `reports/statistics_summary.md`.

## Results

Annotation completed for all 400 curated images (3,601 boxes). Exported COCO JSON: `data/exports/annotations_coco.json`. Measured quality is reported honestly above — strongest on bus/motorcycle/truck, weakest on bicycle (missed distant bikes) and on person precision in dense crowds, where partially visible figures were boxed more often than the ground truth separates them.

## Limitations

- Small curated subset (by design, for a low-resource laptop); class balance is enforced by curation, not guaranteed representative of COCO overall
- Single annotator: inter-annotator agreement is approximated with a cross-tool consistency batch instead of a second human
- Person precision is limited in dense-crowd images, where partially visible figures were annotated more often than the ground truth separates them; one truck box exceeds the image edge by 5 px (documented in `reports/validation_errors.csv`)

## Screenshots

- `screenshots/tasks-page.jpg` — CVAT task list with the completed task
- `screenshots/annotation-editor-rectangle.jpg` — annotation editor with the rectangle tool and label/shape chooser

## Reproducibility Instructions

1. Download COCO val2017 + annotations from https://cocodataset.org/#download (see `data/DATASET_SOURCE.md`)
2. Extract the subset listed in `data/subset_manifest.csv`
3. Annotate in CVAT following `docs/annotation-guidelines.md`; export COCO JSON to `data/exports/`
4. Create the environment: `python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`
5. Run the QA pipeline in `scripts/` and compare outputs under `reports/`

## License

Code and documentation in this repository: MIT. Dataset images/annotations belong to their respective rights holders (see `data/DATASET_SOURCE.md`) and are not redistributed here.
