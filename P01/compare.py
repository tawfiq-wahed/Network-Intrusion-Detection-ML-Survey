from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent
runs = pd.read_csv(root / "results/runs.csv")

# Table A18, binary NSL-KDD without SMOTE
published = {
    "LogisticRegression": dict(
        accuracy=0.7443, precision=0.9142, recall=0.6079,
        F1=0.7302, FAR=0.0754, AUC=0.8276,
    ),
    "GaussianNB": dict(
        accuracy=0.5649, precision=0.9800, recall=0.2406,
        F1=0.3864, FAR=0.0065, AUC=0.7987,
    ),
}
if sorted(runs.model) != sorted(published) or not runs.paper.eq("P01").all():
    raise ValueError("Expected one P01 run for each classifier.")

rows = []
for model, metrics in published.items():
    model_runs = runs[runs.model == model]
    for metric, paper_score in metrics.items():
        scores = model_runs[metric]
        if scores.isna().any():
            raise ValueError(f"Missing {metric} for {model}")
        observed = scores.mean()
        rows.append({
            "Paper": "P01",
            "Model": model,
            "Metric": metric,
            "Published": paper_score,
            "Observed": observed,
            "Delta (pp)": 100 * (observed - paper_score),
            "Runs": len(scores),
            "Sample SD": scores.std(),
        })

comparison = pd.DataFrame(rows)
comparison.to_csv(root / "results/comparison.csv", index=False)
print(comparison.round(5).to_string(index=False, na_rep="—"))
