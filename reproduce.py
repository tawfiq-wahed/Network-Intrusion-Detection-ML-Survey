"""Two published binary classification experiments on the official NSL-KDD split."""

import time, hashlib, urllib.request, logging, platform
from pathlib import Path
import pandas as pd, numpy as np, sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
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
    (root / sub).mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.FileHandler(root / "logs/training.log", "w"),
        logging.StreamHandler(),
    ],
)
log = logging.info
log(
    "Python %s sklearn %s pandas %s numpy %s",
    platform.python_version(),
    sklearn.__version__,
    pd.__version__,
    np.__version__,
)


def read(name, digest):
    path = root / "data" / (name + ".txt")
    url = (
        "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDD" + name + "+.txt"
    )
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Data checksum mismatch. Check " + str(path))
    d = pd.read_csv(path, header=None)
    assert d.shape[1] == 43 and not d.isna().any().any()
    log("%s %s %s", url, d.shape, digest)
    return d.iloc[:, :41], (d[41] != "normal").astype(int)


X, y = read("Train", "1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95")
T, z = read("Test", "fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84")
rows = []


def prepare(x, scaler):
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
    return transform.fit_transform(x), transform.transform(T)


def evaluate(paper, model, seed):
    start = time.perf_counter()
    log("%s seed=%s %s train=%s test=%s", paper, seed, model, A.shape, B.shape)
    model.fit(A, target)
    pred = model.predict(B)
    tn, fp, fn, tp = confusion_matrix(z, pred).ravel()
    row = dict(
        paper=paper,
        model=type(model).__name__,
        seed=seed,
        accuracy=accuracy_score(z, pred),
        precision=precision_score(z, pred),
        recall=recall_score(z, pred),
        F1=f1_score(z, pred),
        macro_F1=f1_score(z, pred, average="macro"),
        weighted_F1=f1_score(z, pred, average="weighted"),
        balanced_accuracy=balanced_accuracy_score(z, pred),
        AUC=roc_auc_score(z, model.predict_proba(B)[:, 1]),
        FAR=fp / (fp + tn),
        TN=int(tn),
        FP=int(fp),
        FN=int(fn),
        TP=int(tp),
        seconds=round(time.perf_counter() - start, 3),
    )
    rows.append(row)
    log("%s", row)
    pd.DataFrame(rows).to_csv(root / "results/runs.csv", index=False)


A, B = prepare(X, MinMaxScaler())
target = y
evaluate("P01", LogisticRegression(max_iter=1000, random_state=42), 42)
evaluate("P01", GaussianNB(), "fixed")
x, _, target, _ = train_test_split(X, y, test_size=0.1, stratify=y, random_state=41)
A, B = prepare(x, StandardScaler())
for seed in [17, 29, 41, 53, 67]:
    evaluate(
        "P02",
        RandomForestClassifier(
            n_estimators=300, class_weight="balanced", random_state=seed, n_jobs=4
        ),
        seed,
    )
