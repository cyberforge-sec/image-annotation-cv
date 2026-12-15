# Image Annotation & Dataset Quality Assessment

> Status: completed. I annotated 400/400 images in CVAT across 8 jobs (3,601 boxes) and audited the result against official COCO ground truth. The Quality Assessment section has the numbers.

## Project Overview

I curated a 400-image COCO subset, drew bounding boxes without looking at the ground truth, and then measured the result against it. The repo contains the labels, the exporter scripts, and the audit. A reader can rerun the audit and check every number in the Quality Assessment section.

## Problem Statement

Labels drive model quality. A loose box teaches the model the wrong extent. A missed person teaches it that people in crowds do not count. Most annotation portfolios show finished labels and stop there. I kept going: written guidelines, a blind annotation pass, a review pass, automated validation, and a per-class error breakdown against ground truth.

## Dataset Information

- Source: Microsoft COCO val2017 (see `data/DATASET_SOURCE.md` for license and download instructions)
- Curated subset: 400 images, stratified across 6 classes: person, bicycle, car, motorcycle, bus, truck (1,827 person / 840 car / 251 motorcycle / 236 truck / 226 bus / 221 bicycle boxes in the final annotation)
- Raw images are not redistributed in this repository

## Annotation Methodology

- Tight bounding boxes around the visible extent of each object
- Attributes recorded per box: occluded, truncated
- I skipped objects under ~20 px tall. I skipped crowd figures I could not separate instead of guessing a box around the group
- I worked blind to ground truth. Ground truth entered only at the audit step
- A separate review pass on a different day, plus a 50-image cross-tool consistency batch in Label Studio

## Tools and Technologies

- CVAT (self-hosted, Docker): bounding-box annotation and COCO JSON export
- Label Studio (pip, Python 3.12 venv): classification review and cross-tool consistency check
- Python 3.12: curation, validation, statistics, visualization, QA reporting (`Pillow`, `matplotlib`, `numpy`)

## Annotation Examples

Rendered samples are in `figures/annotated_samples/` for the first 8 curated images. Green boxes are this annotation; red boxes are COCO ground truth.

![First curated image: green boxes are this annotation, red boxes are COCO ground truth](figures/annotated_samples/000000001532.png)

![Second curated image, bus scene with crowd annotations](figures/annotated_samples/000000001584.png)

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

I finished all 400 curated images: 3,601 boxes in `data/exports/annotations_coco.json`. Bus, motorcycle, and truck scored strongest (F1 0.88, 0.80, 0.78). Bicycle scored weakest (F1 0.655) because I missed 81 distant bikes. Person precision (0.677) suffered in dense crowds. I boxed crowd-edge figures that the ground truth does not separate.

## Limitations

- I curated 400 images to fit a low-resource laptop (8 GB RAM). Curation balanced the six classes; the subset does not represent COCO as a whole
- One annotator worked on this set, so no inter-annotator agreement score exists yet. A 50-image cross-tool batch is the planned substitute
- Person precision stops at 0.677 in dense-crowd images. One truck box also extends 5 px past the right edge in `000000007386.jpg` (`reports/validation_errors.csv`)

## Screenshots

![Task list: 8 done / 8 total](screenshots/tasks-list-8-done.jpg)

![Task detail, jobs 8 to 6 completed](screenshots/task-detail-jobs-top.jpg)

![Task detail, jobs 5 to 1 completed](screenshots/task-detail-jobs-bottom.jpg)

![Job 1 editor on the first image, seven car boxes visible](screenshots/job1-frame0-annotated.jpg)

![Job 2 editor on frame 50, ten boxes visible](screenshots/job2-frame50-annotated.jpg)

![Job 3 editor on frame 100, bus on a city street with car and person boxes](screenshots/job3-frame100-annotated.jpg)

![Job 4 editor on frame 150, person and motorcycle boxes on a motocross rider](screenshots/job4-frame150-annotated.jpg)

![Job 5 editor on frame 200, person boxes on a baseball field scene](screenshots/job5-frame200-annotated.jpg)

![Job 6 editor on frame 250, bus and car boxes in front of a church](screenshots/job6-frame250-annotated.jpg)

![Job 7 editor on frame 300, bus and truck boxes on parked buses](screenshots/job7-frame300-annotated.jpg)

![Job 8 editor on frame 350, person boxes on a man with a horse](screenshots/job8-frame350-annotated.jpg)

One annotated frame from each job is in `screenshots/` (`job1-frame0-annotated.jpg` through `job8-frame350-annotated.jpg`). `annotation-editor-rectangle.jpg` shows the editor at the start of work, with the rectangle tool popover open.

Screenshots are unedited captures from the local CVAT instance used for this project.

## Reproducibility Instructions

1. Download COCO val2017 + annotations from https://cocodataset.org/#download (see `data/DATASET_SOURCE.md`)
2. Extract the subset listed in `data/subset_manifest.csv`
3. Annotate in CVAT following `docs/annotation-guidelines.md`; export COCO JSON to `data/exports/`
4. Create the environment: `python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`
5. Run the QA pipeline in `scripts/` and compare outputs under `reports/`

## License

Code and documentation in this repository: MIT. Dataset images/annotations belong to their respective rights holders (see `data/DATASET_SOURCE.md`) and are not redistributed here.
