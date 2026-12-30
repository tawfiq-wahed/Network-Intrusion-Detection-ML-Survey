# Machine Learning for Network Intrusion Detection

**ML Lab Final · Team 12**  
Sheikh Nasim Limon and Tawfiq Bin Wahed

This project examines how machine learning models distinguish normal network traffic from attacks. It covers 30 papers and reproduces selected results from two of them on NSL-KDD.

[Open in Google Colab](https://colab.research.google.com/github/tawfiq-wahed/Network-Intrusion-Detection-ML-Survey/blob/main/NSL_KDD.ipynb) · [View the notebook](NSL_KDD.ipynb)

[Survey and references](survey/Team12_Survey.xlsx) · [Presentation](Team12_NIDS.pptx) · [Results](results/comparison.csv) · [Training log](logs/training.log)

## What the scores mean

Gaussian Naive Bayes raised 3,156 alerts. Of those, 3,093 were correct, giving **98.00% precision**. The same 3,093 detections accounted for only **24.10% recall** because the test set contained 12,833 attacks.

| Model | Attacks detected | Attacks missed | False alarms |
| --- | ---: | ---: | ---: |
| Gaussian Naive Bayes | 3,093 | 9,740 | 63 |
| Logistic regression | 8,010 | 4,823 | 724 |

On the same test set, logistic regression caught 4,917 more attacks and raised 661 more false alarms. The choice depends on the cost of a missed attack and the time available to review alerts.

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

**P02.** The experiment set aside 10% of the training file without using it for tuning. It fit a 300-tree Random Forest on the remaining 113,375 rows for each of five seeds. The standard deviation of macro-F1 was 0.598 percentage points. The local encoder produced 122 features, while the paper reports 121. Differences in the encoded features and software versions could affect the scores. The runs do not isolate the cause.

The [seven individual runs](results/runs.csv) cover the three baselines above. The neural models and explanation experiments in the original papers fall outside this comparison.

## Running the experiments

**Google Colab.** Open the notebook above and select **Runtime → Run all**. A CPU runtime is sufficient. The cells download the data, encode the features, train the models and compare the results with the published tables.

| Output | What to check |
| --- | --- |
| [Training log](logs/training.log) | Software versions, dataset sizes, model settings and seeds |
| [Individual runs](results/runs.csv) | Two P01 fits and five P02 fits, including counts of correct and incorrect predictions |
| [Comparison](results/comparison.csv) | Published and observed scores. For example, 75.39% minus 74.43% gives a difference of 0.96 percentage points. |

A Colab run writes these files to the runtime. Download them before the session ends if you want to keep your run.

**Local Python.**

Run these commands from the repository root in a Python 3.12 environment. The first run downloads both data files and checks their SHA-256 hashes.

```bash
python -m pip install -r requirements.txt
python reproduce.py
python compare.py
```

The first script writes the training log and individual results. The second calculates the differences from the published scores. Running them again replaces the local log and CSV files.

**Reproducibility note.** Codex generated the implementation and ran the seven experiments reported here.
