# Human Activity Recognition from Smartphone and Wearable Sensors: Handcrafted Features vs. End-to-End Deep Learning under Subject-Independent Evaluation

Term project (Topic 9) — VEM25501 Scientific Research Techniques and Publication Ethics, Fall 2026–2027
Hüseyin ALCABİR (2662392502)

This repository reproduces **every number, table and figure** in the paper (`paper/HAR_LOSO_Alcabir_2026.pdf`).

## Research questions

* **RQ1** — How much does a random (window-level) split inflate performance compared with a subject-wise split?
* **RQ2** — Under subject-independent evaluation, how do handcrafted features + classical models (LR, RF, SVM) compare with end-to-end deep models on raw signals (1D-CNN, CNN-LSTM)?
* **RQ3** — How do window length (1.28 / 2.56 / 5.12 s) and model size (edge-device suitability) affect the results?
* **LOSO check** — Do the conclusions hold under leave-one-subject-out evaluation (UCI HAR, 30 folds)?

## Datasets (official UCI sources)

| Dataset | Source | License | Used part |
|---|---|---|---|
| UCI HAR (#240) | https://archive.ics.uci.edu/dataset/240 | CC BY 4.0 | 30 subjects, 6 activities, 9 raw inertial channels, 50 Hz (smartphone) |
| WISDM (#507) | https://archive.ics.uci.edu/dataset/507 | CC BY 4.0 | 51 subjects, 18 activities, **smartwatch** accelerometer + gyroscope, 20 Hz |

Raw data are not committed (`data/raw/` is git-ignored); `scripts/download_data.py` downloads them from the official UCI URLs (downloaded 29 Nov 2026).

## Setup and one-command run

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash run_all.sh            # download -> experiments -> efficiency benchmark -> analysis -> paper
```

To regenerate only the analysis (tables, figures, statistics) from the stored out-of-fold predictions:

```bash
python scripts/download_data.py   # needed for labels and subject ids
python -m src.analyze
python -m src.analyze_loso        # LOSO check (Table IX, results/loso_summary.json; UCI HAR only)
python paper/build.py             # HTML -> PDF (needs Chrome or Edge)
```

## Repository layout

```
src/data.py             data loading, stream reconstruction, sliding windows
src/features.py         time/frequency-domain handcrafted features (213 / 142 features)
src/models.py           LR (baseline), RF, SVM (RBF via Nystroem)
src/models_dl.py        1D-CNN (width k), CNN-LSTM
src/train_dl.py         training with early stopping (inner validation from training subjects only)
src/run_experiments.py  protocols (subject-wise 5-fold / random 5-fold), seeds, experiment grid
src/benchmark.py        parameter count, model size, single-thread CPU latency
src/stats_utils.py      Wilcoxon, matched-pairs rank-biserial r, Cliff's delta, bootstrap CI, Friedman + Nemenyi
src/analyze.py          all tables (paper/tables), figures (figures/), results/summary.json
src/analyze_loso.py     LOSO vs. subject-wise 5-fold on UCI HAR (paper/tables/loso*.tex, results/loso_summary.json)
results/preds/          out-of-fold predictions of every run (.npz)
results/runs.jsonl      experiment log (settings, runtime, epochs, validation F1 per run)
paper/                  paper source (HTML, IEEE two-column layout), build script and PDF
```

## Leakage prevention

* Main protocol: **subject-wise 5-fold** (GroupKFold); each seed reshuffles the subject-to-fold assignment.
* Check: **leave-one-subject-out** on UCI HAR (30 fixed folds; seeds change only the model initialisation).
* Standardisation (features and raw channels) is fitted on the training fold only.
* Early-stopping validation for deep models uses 15% of the *training* subjects; the test fold is used once, at the end.
* Hyperparameters were fixed from the literature before the experiments (no tuning on test data).
* The random split is reported **for comparison only** (it leaks subject identity).

## Hardware / software

Intel Core i5-10300H (4 cores), 8 GB RAM, CPU only; Python 3.13, NumPy 2.5, SciPy 1.18, scikit-learn 1.9, PyTorch 2.14.
The LOSO runs were executed later on a 4-core Intel Xeon cloud CPU (PyTorch 2.15) with the same code. The UCI HAR archive used there was verified to be byte-identical to the official UCI file (SHA-256 of `UCI HAR Dataset.zip`: `2045e435c955214b38145fb5fa00776c72814f01b203fec405152dac7d5bfeb0`).

## Author contributions and AI use

The author (Hüseyin ALCABİR) defined the research questions and hypotheses, designed the experiments and the statistical analysis plan, ran the main experiments on the author's own laptop, decided to add the LOSO check prescribed by the topic card, verified every reported number against the generated result files, and checked every reference against its original source.
A generative AI assistant (Claude, Anthropic) was used as a support tool for code writing, the statistical analysis scripts and language editing; the LOSO runs were executed with its help on a cloud CPU using this repository's code and are logged in `results/runs.jsonl`. The AI tool is not an author; the author takes full responsibility for the content. The same statement appears in the paper ("AI Use Statement").

## License and citation

Code: MIT. Please cite the original dataset papers: Anguita et al. (ESANN 2013) and Weiss et al. (IEEE Access 2019).
