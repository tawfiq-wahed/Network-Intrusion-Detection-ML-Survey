import hashlib
import logging
import platform
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    confusion_matrix,
    roc_auc_score,
)

root = Path(__file__).resolve().parent
for sub in ["results", "logs", "data"]:
    (root / sub).mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("P02")
logger.setLevel(logging.INFO)
logger.propagate = False
for handler in logger.handlers[:]:
    handler.close()
    logger.removeHandler(handler)
logger.addHandler(logging.FileHandler(root / "logs/training.log", mode="w"))
log = logger.info
log(
    "Python %s sklearn %s pandas %s numpy %s",
    platform.python_version(),
    sklearn.__version__,
    pd.__version__,
    np.__version__,
)
print((root / "logs/training.log").read_text().strip())


def read(name, digest):
    path = root / "data" / (name + ".txt")
    url = (
        "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDD" + name + "+.txt"
    )
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Data checksum mismatch. Check " + str(path))
    data = pd.read_csv(path, header=None)
    assert data.shape[1] == 43 and not data.isna().any().any()
    log("%s %s %s", url, data.shape, digest)
    # Only the first 41 columns are features. The last two are label and difficulty.
    return data.iloc[:, :41], (data[41] != "normal").astype(int)


X_train, y_train = read("Train", "1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95")
X_test, y_test = read("Test", "fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84")

assert X_train.shape == (125973, 41) and X_test.shape == (22544, 41)
print(pd.DataFrame({"Normal": [(y_train==0).sum(), (y_test==0).sum()],
                    "Attack": [y_train.sum(), y_test.sum()]}, index=["Train", "Test"]))


def prepare(x, scaler):
    # Fit the encoder and scaler only on the rows used for training.
    transform = ColumnTransformer(
        [
            ("num", scaler, [0, *range(4, 41)]),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                [1, 2, 3],
            ),
        ]
    )
    return transform.fit_transform(x), transform.transform(X_test)


def evaluate(paper, model, seed, train_features, target, test_features):
    start = time.perf_counter()
    log("%s seed=%s %s train=%s test=%s", paper, seed, model, train_features.shape, test_features.shape)
    model.fit(train_features, target)
    pred = model.predict(test_features)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    row = dict(
        paper=paper,
        model=type(model).__name__,
        seed=seed,
        accuracy=accuracy_score(y_test, pred),
        precision=precision_score(y_test, pred),
        recall=recall_score(y_test, pred),
        F1=f1_score(y_test, pred),
        macro_F1=f1_score(y_test, pred, average="macro"),
        weighted_F1=f1_score(y_test, pred, average="weighted"),
        balanced_accuracy=balanced_accuracy_score(y_test, pred),
        AUC=roc_auc_score(y_test, model.predict_proba(test_features)[:, 1]),
        FAR=fp / (fp + tn),
        TN=int(tn),
        FP=int(fp),
        FN=int(fn),
        TP=int(tp),
        seconds=round(time.perf_counter() - start, 3),
    )

    log("%s", row)
    return row


X_fit, _, target, _ = train_test_split(X_train, y_train, test_size=0.1, stratify=y_train, random_state=41)
train_features, test_features = prepare(X_fit, StandardScaler())
print("Training shape", train_features.shape, "Test shape", test_features.shape)
p02 = []
for seed in [17, 29, 41, 53, 67]:
    forest = RandomForestClassifier(n_estimators=300, class_weight="balanced",
                                    random_state=seed, n_jobs=4)
    result = evaluate("P02", forest, seed, train_features, target, test_features)
    p02.append(result)
    print(f"Seed {seed}   macro-F1 {result['macro_F1']:.5f}")

runs = pd.DataFrame(p02)
assert (runs[["TN", "FP", "FN", "TP"]].sum(axis=1) == len(y_test)).all()
runs.to_csv(root / "results/runs.csv", index=False)
