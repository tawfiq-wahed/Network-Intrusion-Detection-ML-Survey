from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent
runs = pd.read_csv(root / "results/runs.csv")

# Table 3, Random Forest on the official binary NSL-KDD split
published = {
    "RandomForestClassifier": dict(
        macro_F1=0.77103, balanced_accuracy=0.79646, weighted_F1=0.76893
    ),
}
if (not runs.paper.eq("P02").all()
        or not runs.model.eq("RandomForestClassifier").all()
        or sorted(runs.seed) != [17, 29, 41, 53, 67]):
    raise ValueError("Expected the five P02 Random Forest seeds.")

rows = []
for model, metrics in published.items():
    model_runs = runs[runs.model == model]
    for metric, paper_score in metrics.items():
        scores = model_runs[metric]
        if scores.isna().any():
            raise ValueError(f"Missing {metric} for {model}")
        observed = scores.mean()
        rows.append({
            "Paper": "P02",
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
