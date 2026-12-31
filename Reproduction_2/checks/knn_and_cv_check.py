"""Why does KNN not match the ISPCC 2025 paper, and why did two cross-validation runs differ?

Run in Colab:  !pip -q install imbalanced-learn xgboost  then  !python knn_and_cv_check.py
Outputs: knn_and_cv_check_log.txt, knn_k_sweep.csv, knn_k_sweep.png
"""
import platform, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, sklearn, imblearn, xgboost
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from xgboost import XGBClassifier

URL = ("https://raw.githubusercontent.com/srinivasan2003/Android-Malware-Detection-using-ML/"
       "0c7e5e3/Android_Malware_Benign.csv")
PAPER = (418, 162, 28, 732)          # TN, FP, FN, TP printed in Fig. 3 of the paper

out = open("knn_and_cv_check_log.txt", "w")
def log(s=""):
    print(s); out.write(str(s) + "\n"); out.flush()

log(f"Python {platform.python_version()} | sklearn {sklearn.__version__} | imblearn {imblearn.__version__} "
    f"| xgboost {xgboost.__version__} | pandas {pd.__version__}")

# Same steps as the authors' script
data = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else URL)
X, y = data.drop(columns="Label"), (data["Label"] == "Malware").astype(int).to_numpy()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
X_bal, y_bal = SMOTE(random_state=42).fit_resample(X_tr, y_tr)
log(f"Rows {len(X)} | train {len(X_tr)} | after SMOTE {len(X_bal)} | test {len(X_te)}")

# 1. Change only k
log("\n1. KNN test result as k changes (paper: 85.82% accuracy, TN/FP/FN/TP = 418/162/28/732)")
rows = []
for k in sorted({1, 3, 5, 7, 9, 11, 15, 21, 31, 51, 75, 101} | set(range(125, 401, 25)) | set(range(405, 601, 5))):
    p = KNeighborsClassifier(n_neighbors=k).fit(X_bal, y_bal).predict_proba(X_te)[:, 1]
    tn, fp, fn, tp = confusion_matrix(y_te, (p > 0.5).astype(int)).ravel()
    rows.append(dict(k=k, accuracy=100 * (tn + tp) / len(y_te), precision=100 * tp / (tp + fp),
                     recall=100 * tp / (tp + fn), roc_auc=roc_auc_score(y_te, p),
                     roc_points=len(roc_curve(y_te, p, drop_intermediate=False)[0]),
                     TN=tn, FP=fp, FN=fn, TP=tp,
                     cells_off=sum(abs(a - b) for a, b in zip((tn, fp, fn, tp), PAPER))))
sweep = pd.DataFrame(rows); sweep.to_csv("knn_k_sweep.csv", index=False)
log(sweep[sweep.k.isin([1, 5, 11, 51, 101, 200, 300, 400, 450, 500, 520, 550, 600])].round(3).to_string(index=False))
log("\nClosest to the paper's confusion matrix:")
log(sweep.sort_values("cells_off").head(8).round(3).to_string(index=False))
band = sweep[(sweep.accuracy - 85.82).abs() <= 0.5]
log(f"\nk values tested within 0.5 points of the paper's accuracy: {band.k.min()} to {band.k.max()} ({len(band)} values)")
small = sweep[sweep.k <= 101]
log(f"Lowest accuracy for any tested k up to 101: {small.accuracy.min():.2f}%")

fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(sweep.k, sweep.accuracy, color="#1f5fa8", lw=2)
ax.axhline(85.82, color="#b3261e", lw=1.2, ls="--")
ax.text(8, 86.0, "Paper: 85.82%", color="#b3261e", fontsize=10)
v5 = sweep.loc[sweep.k == 5, "accuracy"].iloc[0]
ax.plot([5], [v5], "o", color="#1f5fa8"); ax.annotate(f"k = 5 in the released code: {v5:.2f}%", (5, v5), (45, v5 + 0.35), fontsize=10)
ax.set(xlabel="Number of neighbours (k)", ylabel="Test accuracy (%)", xlim=(0, 600), ylim=(84.5, 94.5))
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=0.25)
fig.tight_layout(); fig.savefig("knn_k_sweep.png", dpi=160)

# 2. Cross-validation: SMOTE before the folds (authors) or inside each fold (our notebook)
log("\n2. Cross-validation accuracy (%), mean and std")
models = {"Naive Bayes": GaussianNB(), "KNN (k=5)": KNeighborsClassifier(5),
          "XGBoost": XGBClassifier(eval_metric="logloss", random_state=42)}
cv_rows = []
for name, m in models.items():
    row = {"Model": name}
    for folds in (5, 10):
        cv = StratifiedKFold(folds, shuffle=True, random_state=42)
        a = 100 * cross_val_score(m, X_bal, y_bal, cv=cv)
        b = 100 * cross_val_score(Pipeline([("smote", SMOTE(random_state=42)), ("model", m)]), X_tr, y_tr, cv=cv)
        row[f"SMOTE before, {folds} folds"] = f"{a.mean():.2f} ± {a.std():.2f}"
        row[f"SMOTE inside, {folds} folds"] = f"{b.mean():.2f} ± {b.std():.2f}"
    cv_rows.append(row)
log(pd.DataFrame(cv_rows).to_string(index=False))
out.close()
