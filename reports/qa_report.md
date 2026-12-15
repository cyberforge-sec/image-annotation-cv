# Dataset Quality Report (vs COCO ground truth)

- IoU threshold: 0.5
- Overall precision 0.7141 | recall 0.7649 | F1 0.7386
- TP=2573 FP=1030 FN=791
- Mean IoU of matched boxes: 0.8113

| Class | TP | FP | FN | Precision | Recall | F1 | Mean IoU (matched) |
|---|---:|---:|---:|---:|---:|---:|---:|
| bicycle | 147 | 74 | 81 | 0.6652 | 0.6447 | 0.6548 | 0.7837 |
| bus | 199 | 27 | 29 | 0.8805 | 0.8728 | 0.8767 | 0.8895 |
| car | 602 | 237 | 245 | 0.7175 | 0.7107 | 0.7141 | 0.8190 |
| motorcycle | 191 | 60 | 38 | 0.7610 | 0.8341 | 0.7958 | 0.7787 |
| person | 1241 | 589 | 330 | 0.6781 | 0.7899 | 0.7298 | 0.7989 |
| truck | 193 | 43 | 68 | 0.8178 | 0.7395 | 0.7767 | 0.8398 |

FP/FN detail: `qa_errors.csv` (1821 rows). Chart: `qa_precision_recall.png`.
