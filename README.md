# Image Annotation & Dataset Quality Assessment

> Status: in progress. Numbers in the Quality Assessment section are filled from real pipeline output as the project completes each milestone.

## Project Overview

A professional image-annotation workflow: curate a small COCO subset, annotate bounding boxes independently (blind to ground truth), then audit the result quantitatively against the official COCO ground truth. The deliverable is not only labels, but a measured quality report — the core skill of a Machine Learning Annotator.

## Problem Statement

Annotation quality determines downstream model quality, yet most portfolio projects stop at "I labeled some images". This project demonstrates the full loop: guidelines, annotation, independent review, automated validation, and error analysis (false positives/false negatives per class) with corrective iteration.

## Dataset Information

- Source: Microsoft COCO val2017 (see `data/DATASET_SOURCE.md` for license and download instructions)
- Curated subset: 300–500 images, stratified across 6 classes: person, bicycle, car, motorcycle, bus, truck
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

_Worked examples (annotated images) are added under `figures/` as annotation completes._

## Quality Assessment

Planned pipeline (`scripts/`):

- `validate_annotations.py` — schema/bounds/duplicate checks on exported COCO JSON
- `annotation_statistics.py` — per-class and per-image box distributions
- `visualize_annotations.py` — rendered boxes: mine vs. ground truth
- `dataset_quality_report.py` — precision/recall/F1 per class at IoU ≥ 0.5 against official ground truth, mean IoU of matched boxes, FP/FN breakdown

_Results are published here from pipeline output once annotation and the first audit pass complete._

## Results

_To be filled from the QA report._

## Limitations

- Small curated subset (by design, for a low-resource laptop); class balance is enforced by curation, not guaranteed representative of COCO overall
- Single annotator: inter-annotator agreement is approximated with a cross-tool consistency batch instead of a second human

## Screenshots

_CVAT / Label Studio screenshots are added under `screenshots/`._

## Reproducibility Instructions

1. Download COCO val2017 + annotations from https://cocodataset.org/#download (see `data/DATASET_SOURCE.md`)
2. Extract the subset listed in `data/subset_manifest.csv`
3. Annotate in CVAT following `docs/annotation-guidelines.md`; export COCO JSON to `data/exports/`
4. Create the environment: `python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`
5. Run the QA pipeline in `scripts/` and compare outputs under `reports/`

## License

Code and documentation in this repository: MIT. Dataset images/annotations belong to their respective rights holders (see `data/DATASET_SOURCE.md`) and are not redistributed here.
