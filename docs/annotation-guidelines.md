# Annotation Guidelines — Image Annotation CV

## 1. Scope

- Task: bounding-box object detection annotation on a curated COCO val2017 subset
- Classes exactly: `person`, `bicycle`, `car`, `motorcycle`, `bus`, `truck`
- Annotate **blind to ground truth**. The official COCO annotations are reserved for the QA audit; never import them into the annotation task.

## 2. Class definitions (operational)

| Class | Annotate | Do not annotate |
|---|---|---|
| `person` | Every visible person, including partially occluded | Person reflections in windows/mirrors; people depicted on posters/screens |
| `bicycle` | Bicycles visible in the scene, ridden or parked | Bicycle icons/logos on signs |
| `car` | Passenger cars, taxis, vans/SUVs used as cars | Toy cars; cars printed on billboards |
| `motorcycle` | Motorcycles/scooters with a rider or parked | Bicycles with motors added by poster art |
| `bus` | Buses and large passenger coaches | — |
| `truck` | Trucks, pickups, cargo vans | Cars misjudged at distance (use review pass) |

When two classes are genuinely plausible, pick the most specific visible evidence and flag the image for the review pass; never leave two boxes with different classes on the same object.

## 3. Bounding-box rules

1. **Tight box:** the box edges touch the outermost visible pixels of the object. Include mirrors/handlebars that are part of the object; exclude shadows and reflections.
2. **Visible extent:** box the *visible* part only. If an object is half-way out of frame, the box ends at the image edge and `truncated=true`.
3. **Occlusion:** box the visible part across the occluder (edges at the extreme visible pixels) and set `occluded=true` if any part is hidden behind another object/person.
4. **Minimum size:** skip objects whose visible height is under ~20 px — too unreliable to box consistently; note recurring misses in the QA report instead of guessing.
5. **Crowds/ambiguity:** if individuals cannot be separated reliably, skip the group and record it in the review notes. Never draw one box around multiple people and label it `person`.
6. **One object, one box; one box, one class.** No duplicates — the validation script rejects same-class boxes with IoU > 0.9 on one image.

## 4. Attributes (per box)

- `occluded` — true if any part of the object is hidden
- `truncated` — true if the object extends beyond the image border

## 5. Workflow in CVAT

1. Create the project with the 6 labels and the 2 attributes above; split into jobs of ~50 images.
2. Annotate job by job. Use keyboard shortcuts; do not zoom below the point where box edges are guesswork.
3. Pilot first: annotate 20 images, run the validation script, measure time per image, then lock the final subset size.
4. Review pass: on a different day, re-open every job in review mode and fix drift (loose boxes, missed obvious objects, wrong class).
5. Export COCO JSON to `data/exports/` (keep the CVAT XML export locally as the raw archive).
6. Run `scripts/validate_annotations.py`, `scripts/annotation_statistics.py`, `scripts/visualize_annotations.py`, then `scripts/dataset_quality_report.py` against the official ground truth. Fix the largest error class, re-export, and re-run.

## 6. Quality bar

- Validation script must pass with zero schema/bounds errors before QA numbers are trusted.
- Target for the first audit: precision and recall ≥ 0.85 at IoU 0.5 overall. Whatever the first audit actually measures is what gets published — including when it falls short, with the error analysis explaining why.
