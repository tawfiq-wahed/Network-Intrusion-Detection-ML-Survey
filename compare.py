from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent / "results"
df = pd.read_csv(root / "runs.csv")
assert len(df) == 7
out = []
for model, values in [
    (
        "LogisticRegression",
        dict(
            accuracy=0.7443,
            precision=0.9142,
            recall=0.6079,
            F1=0.7302,
            FAR=0.0754,
            AUC=0.8276,
        ),
    ),
    (
        "GaussianNB",
        dict(
            accuracy=0.5649,
            precision=0.98,
            recall=0.2406,
            F1=0.3864,
            FAR=0.0065,
            AUC=0.7987,
        ),
    ),
    (
        "RandomForestClassifier",
        dict(macro_F1=0.77103, balanced_accuracy=0.79646, weighted_F1=0.76893),
    ),
]:
    part = df[df.model == model]
    for m, v in values.items():
        s = part[m]
        out.append(
            [
                part.paper.iloc[0],
                model,
                m,
                v,
                s.mean(),
                100 * (s.mean() - v),
                len(s),
                s.std(),
            ]
        )
out = pd.DataFrame(
    out,
    columns=[
        "Paper",
        "Model",
        "Metric",
        "Published",
        "Observed",
        "Delta (pp)",
        "Runs",
        "Sample SD",
    ],
)
out.to_csv(root / "comparison.csv", index=False)
print(out.round(5).to_string(index=False))
