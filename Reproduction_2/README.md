# Reproduction report

**Paper:** Sarvesvaraan, Srinivasan, Kiruthika Devi, "Machine Learning-Driven Android Malware Detection: A Robust Approach", ISPCC 2025, DOI 10.1109/ISPCC66872.2025.11039576
**Code and data:** https://github.com/srinivasan2003/Android-Malware-Detection-using-ML (commit 0c7e5e3, MIT licence in `LICENSE`)

## Method
Data split, SMOTE, models, parameters and seeds are the same as in the authors' script. Only the cross-validation differs. The authors' script uses 5 folds on training data already balanced with SMOTE, while the paper says 10 folds. We use 10 folds with SMOTE applied inside each fold.

## Test results (%)
| Model | Source | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Naive Bayes | Paper | 69.10 | 65.07 | 98.29 | 78.30 |
| | Ours | 69.10 | 65.07 | 98.29 | 78.30 |
| KNN | Paper | 85.82 | 81.88 | 96.30 | 88.51 |
| | Ours | 92.91 | 94.63 | 92.76 | 93.69 |
| XGBoost | Paper | 96.04 | 97.07 | 95.92 | 96.49 |
| | Ours | 95.75 | 97.18 | 95.26 | 96.21 |

## ROC AUC and cross-validation
| Model | ROC AUC | CV accuracy (%), mean ± std |
|---|---|---|
| Naive Bayes | 0.652 | 68.31 ± 1.59 |
| KNN | 0.974 | 91.93 ± 1.76 |
| XGBoost | 0.993 | 95.74 ± 1.18 |

### Effect of where SMOTE is applied
Applying SMOTE before making the folds puts synthetic rows, and the rows they were generated from, on both sides of the training and validation split. The table compares the set-ups. Its values differ slightly from the table above, probably because of library versions.

| Model | SMOTE before folds, 5 folds (authors' script) | SMOTE before folds, 10 folds | SMOTE inside each fold, 10 folds |
|---|---|---|---|
| Naive Bayes | 61.36 ± 1.17 | 61.42 ± 1.87 | 68.28 ± 1.59 |
| KNN (k = 5) | 93.23 ± 1.07 | 93.34 ± 1.51 | 91.68 ± 1.85 |
| XGBoost | 96.08 ± 0.60 | 96.16 ± 1.00 | 95.58 ± 1.35 |

## Observations
- Naive Bayes matches the paper's test results.
- XGBoost is within 0.7 points on every metric.
- XGBoost performs best, followed by KNN and Naive Bayes, the same order as in the paper.
- The paper states 8,704 samples and 63 columns. The released file has 4,464 rows and 328 columns. The paper's confusion matrices total 1,340, which is 30% of 4,464.

## KNN
**KNN does not reproduce with the released code:** accuracy is 92.91% against the paper's 85.82%. We also varied only the number of neighbours (k), keeping everything else as in the authors' script.

- For every k from 1 to 101, accuracy stays at about 91% or higher.
- It first comes within 0.5 points of 85.82% at k = 475.
- At k = 525 the confusion matrix is exactly that of the paper's Fig. 3 (TN 418, FP 162, FN 28, TP 732): 85.82% accuracy, 81.88% precision and 96.32% recall. The paper reports 96.30% recall, but 732 / 760 is 96.32%. ROC AUC is 0.965, which rounds to the paper's 0.97 (Fig. 6).
- With k = 5 the model can output only six scores (0, 0.2, ..., 1), so its ROC curve has at most seven points. The paper's KNN ROC curve has many small steps.

This suggests the paper's KNN result came from a much larger k than the k = 5 in the released script. The paper does not state k, so we cannot confirm which value the authors used.