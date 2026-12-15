# Dataset Quality Report (vs COCO ground truth)

- IoU threshold: 0.5
- Overall precision 0.7134 | recall 0.7637 | F1 0.7377
- TP=2569 FP=1032 FN=795
- Mean IoU of matched boxes: 0.8115

| Class | TP | FP | FN | Precision | Recall | F1 | Mean IoU (matched) |
|---|---:|---:|---:|---:|---:|---:|---:|
| bicycle | 147 | 74 | 81 | 0.6652 | 0.6447 | 0.6548 | 0.7826 |
| bus | 199 | 27 | 29 | 0.8805 | 0.8728 | 0.8767 | 0.8895 |
| car | 602 | 238 | 245 | 0.7167 | 0.7107 | 0.7137 | 0.8190 |
| motorcycle | 191 | 60 | 38 | 0.7610 | 0.8341 | 0.7958 | 0.7787 |
| person | 1237 | 590 | 334 | 0.6771 | 0.7874 | 0.7281 | 0.7994 |
| truck | 193 | 43 | 68 | 0.8178 | 0.7395 | 0.7767 | 0.8398 |

FP/FN detail: `qa_errors.csv` (1827 rows). Chart: `qa_precision_recall.png`.
