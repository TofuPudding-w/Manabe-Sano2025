#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1
mkdir -p results
run=$(mktemp -d results/reconstruction-XXXXXX)
echo "Run directory: $run"
export MPLCONFIGDIR="$PWD/$run/.mpl"
cp third_party/TTNOpt/sample/reconstruction/* "$run/"
(
    cd "$run"
    # Keep all numerical routines intact. Avoid optional plotting and progress dependencies.
    sed -i 's/nx.nx_agraph.graphviz_layout(G, prog="neato")/nx.spring_layout(G, seed=0, weight=None, iterations=500)/;s/Times New Roman/DejaVu Serif/' create_cov.py visualize_edges.py
    sed -i '/^import tqdm$/d;s/tqdm.trange(max_iter, disable=not progress_bar)/range(max_iter)/' create_MPS.py
    bash -ex run_reconstruction.sh
) 2>&1 | tee "$run/run.log"
python scripts/check_reconstruction.py "$run" | tee -a "$run/run.log"
