"""Three checks on Reproduction 1 (AMDDLmodel, Drebin-215).

1. How many test apps are identical to a training app, and how our saved predictions score on each group
2. The highest training accuracy this data allows (identical rows with different labels cannot all be right)
3. How much the authors' dense network varies between runs, and what longer training changes

Run in Colab from the Reproduction_1 folder:  !python checks/accuracy_check.py
Outputs (in checks/): accuracy_check_log.txt, accuracy_check_runs.csv
"""
import os, platform
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import numpy as np, pandas as pd, sklearn, tensorflow as tf
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from tensorflow import keras

HERE = os.path.dirname(os.path.abspath(__file__))
URL = ("https://raw.githubusercontent.com/Nageshwari152/Malicious-Application-Detection-using-Machine-Learning/"
       "main/drebin-215-dataset-5560malware-9476-benign.csv")
out = open(os.path.join(HERE, "accuracy_check_log.txt"), "w")
def log(s=""):
    print(s, flush=True); out.write(str(s) + "\n"); out.flush()

log(f"Python {platform.python_version()} | TensorFlow {tf.__version__} | sklearn {sklearn.__version__} | "
    f"GPUs {len(tf.config.list_physical_devices('GPU'))}")
data = pd.read_csv(URL, low_memory=False)
data["class"] = data["class"].map({"B": 0, "S": 1})
data = data.replace("?", np.nan).dropna().apply(pd.to_numeric)
X, y = data.drop(columns="class").to_numpy("float32"), data["class"].to_numpy(int)
keys = np.array([r.tobytes() for r in X.astype("int8")], dtype=object)
idx = np.arange(len(y))
tr, te = train_test_split(idx, test_size=0.2, shuffle=True, random_state=0)      # the notebook's split

log("\n1. Test apps identical to a training app")
seen = np.array([k in set_ for set_ in [set(keys[tr])] for k in keys[te]])
log(f"{seen.sum()} of {len(te)} test apps ({100 * seen.mean():.1f}%) | distinct rows in the data: {len(set(keys))} of {len(y)}")
for name in ["A_authors_code", "B_paper_cnn"]:
    p = pd.read_csv(os.path.join(HERE, "..", "results", f"{name}_predictions.csv"))
    assert (p["true"].to_numpy() == y[te]).all()
    ok = (p["pred"] == p["true"]).to_numpy()
    log(f"{name}: all {100 * ok.mean():.2f} | identical {100 * ok[seen].mean():.2f} ({(~ok[seen]).sum()} errors) | "
        f"new {100 * ok[~seen].mean():.2f} ({(~ok[~seen]).sum()} errors in {(~seen).sum()})")

log("\n2. Highest accuracy possible on the training part")
g = pd.DataFrame({"k": keys[tr], "y": y[tr]}).groupby("k").y.agg(["size", "sum"])
wrong = int(np.minimum(g["sum"], g["size"] - g["sum"]).sum())
log(f"{wrong} of {len(tr)} training apps must be wrong, so the maximum is {100 * (1 - wrong / len(tr)):.2f}%")
zero = X.sum(axis=1) == 0
log(f"Apps with none of the 215 features: {zero.sum()} ({(y[zero] == 0).sum()} benign, {(y[zero] == 1).sum()} malware)")

log("\n3. Authors' dense network, repeated")
rows = []
for split, seed in [(0, s) for s in range(5)] + [(s, s) for s in range(1, 6)]:
    a, b = train_test_split(idx, test_size=0.2, shuffle=True, random_state=split)
    keras.utils.set_random_seed(seed)
    m = keras.Sequential([keras.layers.Input((215,)), keras.layers.Dense(215, activation="relu"),
                          keras.layers.Dense(100, activation="relu"), keras.layers.Dense(1, activation="sigmoid")])
    m.compile(optimizer=keras.optimizers.RMSprop(0.001), loss="binary_crossentropy", metrics=["accuracy"])
    done = 0
    for epochs in (5, 30):
        h = m.fit(X[a], y[a], epochs=epochs - done, batch_size=32, verbose=0).history; done = epochs
        tn, fp, fn, tp = confusion_matrix(y[b], (m.predict(X[b], verbose=0).ravel() > 0.5).astype(int)).ravel()
        rows.append(dict(split=split, seed=seed, epochs=epochs, train_accuracy=100 * h["accuracy"][-1],
                         test_accuracy=100 * (tn + tp) / len(b), false_positives=fp, false_negatives=fn, errors=fp + fn))
        log("  ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in rows[-1].items()))
r = pd.DataFrame(rows); r.to_csv(os.path.join(HERE, "accuracy_check_runs.csv"), index=False)
log("\n" + r.groupby("epochs")[["train_accuracy", "test_accuracy", "errors"]].agg(["mean", "min", "max"]).round(2).to_string())
out.close()
