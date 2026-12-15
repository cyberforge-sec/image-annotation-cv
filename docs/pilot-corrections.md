# Pilot Corrections: Frames 0-3 (Job #1)

Audit method: annotations exported blind from CVAT job 1, compared
against official COCO val2017 ground truth (subset GT) at IoU >= 0.5
with the repo QA scripts. Validator: 0 schema/bounds/duplicate errors.
Aggregate (4 frames): Precision 0.677 · Recall 0.590 · F1 0.630.
`car`, `bus`, `bicycle` are perfect; `person` is the weak class
(P=0.50, R=0.42). Mean IoU of matched boxes: 0.80 (person).

Coordinates below are COCO `[x, y, w, h]` in the original image size.

## Frame 0: 000000001532.jpg (highway)

- Essentially perfect: all 7 boxes matched at IoU >= 0.75.
- Only miss: a 20x16 px truck under the bridge `[226, 391, 20, 16]`.
  Below the 20 px guideline threshold. Leave it unannotated
  (recorded as a known, policy-consistent FN).

## Frame 1: 000000001584.jpg (red double-decker bus)

Problems: people visible through bus windows were mostly missed,
and one wide box was drawn around the sidewalk group.

- Delete the wide group box `[75, 372, 54, 57]` (FP, best IoU 0.32).
- Add, one box per person:
  - Driver (largest, clearest): `[190, 305, 59, 66]`
  - Front lower-right passenger: `[299, 335, 35, 33]`
  - Side-window passenger: `[436, 338, 16, 25]`
  - Upper-deck passengers: `[297, 161, 25, 21]`, `[212, 169, 18, 21]`, `[174, 170, 29, 23]`
  - Sidewalk group, one narrow box each: `[78, 378, 19, 53]`,
    `[91, 389, 13, 35]`, `[102, 398, 13, 32]`, `[114, 392, 13, 39]`
- Rule going forward: real people seen through glass are `person`;
  only people depicted on posters/ads are excluded.

## Frame 2: 000000002006.jpg

- Add the missed person at the top-left edge: `[9, 52, 24, 24]`.
- Everything else matched cleanly.

## Frame 3: 000000005001.jpg (ribbon-cutting crowd)

This is a dense overlapping crowd; several boxes merge two people
into one or duplicate the same person.

- Tighten the bicycle box: `[490, 159, 60, 106]` -> width ~45
  (GT `[500, 159, 45, 99]`, currently IoU 0.71).
- Shorten the tall person box `[130, 82, 66, 261]` (IoU 0.58):
  its bottom extends ~70 px past the person (GT height 188).
- Split merged boxes into one box per separable person, notably:
  - `[38, 92, 180, 261]` covers the suited man at left
    (GT `[41, 96, 107, 378]`) merged with the woman behind him
  - `[214, 86, 156, 374]` is roughly double-height vs GT
    `[211, 88, 124, 193]`
- Remove boxes on partial edge/background figures that duplicate
  or float over other people (e.g. the two overlapping boxes
  around `[526, 48]` / `[527, 50]`, and `[563, 136, 76, 340]`,
  `[608, 63, 32, 29]` with no matching GT person).
- Add missed GT persons: `[171, 31, 80, 154]` and
  `[208, 61, 89, 149]` (women behind the front row).
- For inseparable overlapping crowd members, skip rather than
  guess. Per the guidelines, a missed inseparable person costs
  recall once; a merged/wrong box costs precision too.

## Going forward (frames 4+)

1. Always scan windows/glass and the far background for people
   before moving to the next frame. That habit caused the pilot's main recall loss.
2. One box per person; never one box around a group.
3. Keep boxes tight; shorten boxes that run past the subject
   into neighbours (the frame-3 person errors).
4. Objects < ~20 px tall: skip consistently (policy FN).
