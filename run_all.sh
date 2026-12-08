#!/usr/bin/env bash
# Reproduces every number, table and figure in the paper (exact plan used).
# Deep models dominate the runtime (several hours on a 4-core laptop CPU).
set -e
python scripts/download_data.py                                       # UCI #240 and #507
# 1) Handcrafted features + classical models
python -m src.run_experiments --exp all    --models LR RF SVM --datasets uci   --seeds 0 1 2 3 4
python -m src.run_experiments --exp main   --models LR RF SVM --datasets wisdm --seeds 0 1 2
# 2) Deep models on UCI HAR: main (5 seeds), model size + window length (3 seeds)
python -m src.run_experiments --exp main   --models CNN CNNLSTM --datasets uci --seeds 0 1 2 3 4
python -m src.run_experiments --exp size   --models CNN         --datasets uci --seeds 0 1 2
python -m src.run_experiments --exp window --models CNN CNNLSTM --datasets uci --seeds 0 1 2
# 3) Deep models on WISDM (13x more windows): subject-wise 3 seeds, random split 1 seed
python -m src.run_experiments --exp main   --models CNN CNNLSTM --datasets wisdm --seeds 0 1 2 --random-seeds 0
# 4) Leave-one-subject-out check on UCI HAR (30 folds, 3 seeds)
python -m src.run_experiments --exp loso   --models LR RF SVM CNN CNNLSTM --datasets uci --seeds 0 1 2
# 5) Efficiency benchmark, analysis, paper
python -m src.benchmark
python -m src.analyze
python -m src.analyze_loso
python paper/build.py
