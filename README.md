# Manabe-Sano2025
Reproduction of paper The State Preparation of Multivariate Normal Distributions using Tree Tensor Network by Manabe&amp;Sano 2025

[Reproduction plan and code availability](REPRODUCTION_PLAN.md)

## TTNOpt reconstruction check

With the submodule initialized and TTNOpt installed in `.venv`, run
`bash scripts/run_reconstruction.sh` from the project root on Linux.
Each run copies the upstream sample into a fresh directory under `results/`.
The copy uses a NetworkX spring layout and omits the progress bar.
The upstream TCI initialization uses unseeded Python random sampling, so runs may vary.

The check compares every leaf-pair distance with the distance implied by the
sample covariance (ρ = 0.2). The first run at TTNOpt commit `8ecbdf0` matched
14 of 120 pairs before optimization and all 120 afterward.
This tests one 16-variable TTNOpt example. Figure 7 requires a separate ensemble.
