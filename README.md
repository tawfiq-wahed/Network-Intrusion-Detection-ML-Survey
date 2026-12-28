# Machine Learning for Network Intrusion Detection

**ML Lab Final · Team 12**  
Sheikh Nasim Limon and Tawfiq Bin Wahed

How many attacks can a detector miss when 98% of its alerts are correct? In the NSL-KDD experiment, Gaussian Naive Bayes raised only 63 false alarms but missed 9,740 of 12,833 attacks. This difference between precision and recall is one reason we compare papers by their evaluation methods as well as their scores.

[Survey and references](survey/Team12_Survey.xlsx) · [Presentation](Team12_NIDS.pptx) · [Results](results/comparison.csv) · [Training log](logs/training.log)

## Survey

The survey covers 30 journal papers published in 2025 and 2026. A Europe PMC title search for “network intrusion detection” returned 44 open-access papers in this period. The sample includes 29 of those papers and one additional study from *Algorithms* that reports results on the official NSL-KDD split. The summaries draw on abstracts and selected full-text checks.

Each paper belongs to one group based on its main research question. The paper IDs correspond to entries in the workbook.

![Classification of 30 papers by research question](survey/Taxonomy.png)

### What changed between 2025 and 2026?

In 2025, P25 used synthetic samples to give rare attacks more representation in training. P08 (2026) examined how much individual classes benefited from a different augmentation method. On NSL-KDD, F1 rose from 0.501 to 0.823 for remote-to-local attacks but only from 0.124 to 0.204 for user-to-root attacks. The comparison illustrates why a single overall score can hide a weak result for a rare class.

## Reproducing two published results

Both experiments use the [NSL-KDD training and test files](https://github.com/defcom17/NSL_KDD). The test set contains 22,544 connections. The models use 41 input features and treat all attacks as one positive class. The preprocessing steps learn their parameters from training rows only.

| Paper | Baseline | Metric | Published | Reproduced | Difference in percentage points |
| --- | --- | --- | ---: | ---: | ---: |
| [P01, Table A18](https://doi.org/10.3390/a18120749) | Logistic regression | Accuracy | 74.43% | 75.39% | +0.96 |
| P01, Table A18 | Gaussian Naive Bayes | Accuracy | 56.49% | 56.52% | +0.03 |
| [P02, Table 3](https://doi.org/10.3389/fdata.2026.1934235) | Random Forest | Macro-F1 | 77.103% | 77.351% | +0.248 |

**P01.** The two models used all 125,973 training rows, one-hot encoding and min–max scaling without oversampling. The paper reports averages across seeds. The reproduction used one fit per model, so it cannot estimate variation across runs.

**P02.** The experiment reserved 10% of the training file for validation and fit a 300-tree Random Forest on the remaining 113,375 rows for each of five seeds. The standard deviation of macro-F1 was 0.598 percentage points. The local encoder produced 122 features, while the paper reports 121. Differences in the encoded features and software versions could affect the scores. The runs do not isolate the cause.

The [seven individual runs](results/runs.csv) cover the three baselines above. The neural models and explanation experiments in the original papers fall outside this comparison.

## Running the experiments

Run these commands from the repository root in a Python 3.12 environment. The first run downloads both data files and checks their SHA-256 hashes.

```bash
python -m pip install -r requirements.txt
python reproduce.py
python compare.py
```

The first script writes the training log and individual results. The second calculates the differences from the published scores. Running them again replaces the local log and CSV files.

**Reproducibility note.** Codex generated the implementation and ran the seven experiments reported here.
