# Network intrusion detection on NSL-KDD

**Machine Learning Lab · Team 12**  
Sheikh Nasim Limon and Tawfiq Bin Wahed

This repository reproduces three classification baselines from two papers in our survey of network intrusion detection. Each model uses 41 features to classify a network connection as normal or an attack. The experiments use the same 22,544 test connections.

[P01 notebook](P01/NSL_KDD.ipynb) · [Open P01 in Colab](https://colab.research.google.com/github/tawfiq-wahed/Network-Intrusion-Detection-ML-Survey/blob/main/P01/NSL_KDD.ipynb) · [Training](P01/reproduce.py) · [Comparison](P01/compare.py)

[P02 notebook](P02/NSL_KDD.ipynb) · [Open P02 in Colab](https://colab.research.google.com/github/tawfiq-wahed/Network-Intrusion-Detection-ML-Survey/blob/main/P02/NSL_KDD.ipynb) · [Training](P02/reproduce.py) · [Comparison](P02/compare.py)

## Results

| Study | Model | Metric | Published | Reproduced | Difference (pp) |
| --- | --- | --- | ---: | ---: | ---: |
| P01 | Logistic regression | Accuracy | 74.43% | 75.39% | +0.96 |
| P01 | Gaussian Naive Bayes | Accuracy | 56.49% | 56.52% | +0.03 |
| P02 | Random Forest | Macro-F1 | 77.103% | 77.351% | +0.248 |
| P02 | Random Forest | Balanced accuracy | 79.646% | 79.860% | +0.214 |
| P02 | Random Forest | Weighted F1 | 76.893% | 77.150% | +0.257 |

Differences are measured in percentage points (pp). Each P01 score comes from one fit. Each P02 score is the mean of five runs.

### Why precision alone can be misleading

Gaussian Naive Bayes raised 3,156 alerts, of which 3,093 were correct. That gives **98.00% precision**. But the test set contained 12,833 attacks, so the same model detected just **24.10%** of them.

| Model | Attacks detected | Attacks missed | False alarms |
| --- | ---: | ---: | ---: |
| Gaussian Naive Bayes | 3,093 | 9,740 | 63 |
| Logistic regression | 8,010 | 4,823 | 724 |

Logistic regression detected 4,917 more attacks at the cost of 661 additional false alarms. The [individual runs](results/runs.csv) include the confusion matrix counts for all three models.

## Run the experiments

### Google Colab

Choose the P01 or P02 Colab link above and select **Runtime → Run all**. Each notebook is self-contained. A CPU runtime is sufficient. Save the paper's results and log before closing the session.

### Local Python

The recorded runs used Python 3.12.16. The [requirements file](requirements.txt) pins the versions of pandas, NumPy and scikit-learn.

```bash
git clone https://github.com/tawfiq-wahed/Network-Intrusion-Detection-ML-Survey.git
cd Network-Intrusion-Detection-ML-Survey
python -m venv .venv
```

Activate the environment in Windows PowerShell with `.\.venv\Scripts\Activate.ps1`, or in macOS/Linux with `source .venv/bin/activate`. Then run these commands from the repository root.

```bash
python -m pip install -r requirements.txt

# P01 (Table A18)
python P01/reproduce.py
python P01/compare.py

# P02 (Table 3)
python P02/reproduce.py
python P02/compare.py
```

Run either pair independently. Each training script downloads the [NSL-KDD data](https://github.com/defcom17/NSL_KDD) into its own `data/` directory and checks both files before training. Each comparison script can also run directly on the saved scores.

**Rerunning a paper replaces only that paper’s local outputs.** The top-level `logs/` and `results/` preserve the original combined run.

| Paper | Training log | Individual scores | Published vs. reproduced |
| --- | --- | --- | --- |
| P01 | [Log](P01/logs/training.log) | [2 fits](P01/results/runs.csv) | [12 comparisons](P01/results/comparison.csv) |
| P02 | [Log](P02/logs/training.log) | [5 fits](P02/results/runs.csv) | [3 comparisons](P02/results/comparison.csv) |

## Experimental design

The training file contains 125,973 connections. The test file contains 9,711 normal connections and 12,833 attacks. All attack types map to the positive class. The label and difficulty columns are excluded from the inputs. The encoder learns categories for protocol, service and flag from training data only. The scaler also uses training data only.

### P01 · Logistic regression and Gaussian Naive Bayes

[Arcos-Argudo, Bojorque and Torres (2025), Table A18](https://doi.org/10.3390/a18120749)

The two baselines use the full training file, min–max scaling and no oversampling. The paper reports averages across seeds. A single local fit per model cannot estimate variation between runs.

### P02 · Random Forest

[Aggul (2026), Table 3](https://doi.org/10.3389/fdata.2026.1934235)

A stratified split with seed 41 sets aside 12,598 records without using them for tuning. Each forest trains on the remaining 113,375 records with standardized numeric features, 300 trees and balanced class weights. The training seeds are 17, 29, 41, 53 and 67.

All five runs use the same split. This measures variation across training seeds. The sample standard deviation of macro-F1 was 0.598 percentage points.

## Limits of the comparison

The local encoder produced 122 features for P02. The paper reports 121. The scikit-learn versions also differ. The experiments do not establish which factor caused the score differences. The two studies use different training subsets and preprocessing, so their scores alone cannot establish which algorithm performs best under identical conditions.

The reproduction covers the selected NSL-KDD baselines only. It excludes the papers’ neural models, explanation experiments and other datasets.

**Implementation credit.** Codex generated the code and ran the seven experiments locally. The two notebooks retain the saved outputs from those runs.
