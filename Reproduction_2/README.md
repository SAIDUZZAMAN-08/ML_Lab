# Reproduction report

**Paper:** Sarvesvaraan, Srinivasan, Kiruthika Devi, "Machine Learning-Driven Android Malware Detection: A Robust Approach", ISPCC 2025, DOI 10.1109/ISPCC66872.2025.11039576
**Code and data:** https://github.com/srinivasan2003/Android-Malware-Detection-using-ML (commit 0c7e5e3, MIT licence in `LICENSE`)


Data split, SMOTE, models, parameters and seeds are unchanged. Only the cross-validation differs: we use 10 folds with SMOTE applied inside each fold. The authors' script uses 5 folds on training data that has already been balanced with SMOTE, and the paper says 10 folds.

## Test results (%), paper Table 1 against my run
| Model | Source | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Naive Bayes | Paper | 69.10 | 65.07 | 98.29 | 78.30 |
| | Mine | 69.10 | 65.07 | 98.29 | 78.30 |
| KNN | Paper | 85.82 | 81.88 | 96.30 | 88.51 |
| | Mine | 92.91 | 94.63 | 92.76 | 93.69 |
| XGBoost | Paper | 96.04 | 97.07 | 95.92 | 96.49 |
| | Mine | 95.75 | 97.18 | 95.26 | 96.21 |

## ROC AUC and cross-validation
| Model | ROC AUC | CV accuracy (%), mean ± std |
|---|---|---|
| Naive Bayes | 0.652 | 68.31 ± 1.59 |
| KNN | 0.974 | 91.93 ± 1.76 |
| XGBoost | 0.993 | 95.74 ± 1.18 |

An earlier run gave 61.42, 93.34 and 96.16% CV accuracy. `checks/knn_and_cv_check.py` shows where these come from: they are the 10-fold results when SMOTE is applied before the folds are made, as in the authors' script. The synthetic rows then appear in both the training and the validation folds. With SMOTE inside each fold, as in our notebook, the results are 68.28, 91.68 and 95.58% (small differences from the table above come from library versions). Naive Bayes changes most: 61.42% one way and 68.28% the other.

| Model | SMOTE before folds, 5 folds (authors' script) | SMOTE before folds, 10 folds | SMOTE inside each fold, 10 folds |
|---|---|---|---|
| Naive Bayes | 61.36 ± 1.17 | 61.42 ± 1.87 | 68.28 ± 1.59 |
| KNN (k = 5) | 93.23 ± 1.07 | 93.34 ± 1.51 | 91.68 ± 1.85 |
| XGBoost | 96.08 ± 0.60 | 96.16 ± 1.00 | 95.58 ± 1.35 |

## Observations
- Naive Bayes matches the paper's test results.
- XGBoost is within 0.7 points on every metric.
- **KNN does not reproduce with the released code:** accuracy is 92.91% against the paper's 85.82%. `checks/knn_and_cv_check.py` changes only the number of neighbours (k) and keeps everything else as in the authors' script:
  - For every k tested from 1 to 101, accuracy stays at 91.1% or higher.
  - Accuracy is within 0.5 points of 85.82% only for k between 475 and 575.
  - At k = 525 the confusion matrix is exactly the paper's Fig. 3 (TN 418, FP 162, FN 28, TP 732), giving 85.82% accuracy, 81.88% precision and 96.32% recall. The paper reports 96.30% recall, but 732 / 760 is 96.32%. ROC AUC is 0.965, which rounds to the paper's 0.97 (Fig. 6).
  - With k = 5 the model can output only six scores (0, 0.2, ..., 1), so its ROC curve has at most seven points. The paper's KNN ROC curve has many small steps.

  This suggests the paper's KNN result came from a much larger k than the k = 5 in the released script. The paper does not state k, so we cannot confirm which value the authors used. The sweep is in `checks/knn_k_sweep.csv` and `checks/knn_k_sweep.png`.
- XGBoost performs best, followed by KNN and Naive Bayes, the same order as in the paper.
- The paper states 8,704 samples and 63 columns. The released file has 4,464 rows and 328 columns. The paper's confusion matrices total 1,340, which is 30% of 4,464.
