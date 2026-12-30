# Reproduction report

**Paper:** Sarvesvaraan, Srinivasan, Kiruthika Devi, "Machine Learning-Driven Android Malware Detection: A Robust Approach", ISPCC 2025, DOI 10.1109/ISPCC66872.2025.11039576
**Code and data:** https://github.com/srinivasan2003/Android-Malware-Detection-using-ML (commit 0c7e5e3, MIT licence in `LICENSE`)


Data split, SMOTE, models, parameters and seeds are unchanged.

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

The supplied script takes its 10 folds from SMOTE-balanced training data. Another run of it gave 61.42, 93.34 and 96.16% CV accuracy. The reason for the difference from the values above has not been determined.

## Observations
- Naive Bayes matches the paper's test results.
- XGBoost is within 0.7 points on every metric.
- **KNN does not reproduce:** accuracy is 92.91% against the paper's 85.82%. The cause is unknown.
- XGBoost performs best, followed by KNN and Naive Bayes, the same order as in the paper.
- The paper states 8,704 samples and 63 columns. The released file has 4,464 rows and 328 columns. The paper's confusion matrices total 1,340, which is 30% of 4,464.
