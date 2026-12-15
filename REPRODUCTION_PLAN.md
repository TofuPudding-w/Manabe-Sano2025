# Reproducing Manabe and Sano (2025)

## Code availability

The [paper](https://arxiv.org/abs/2412.12067v2) identifies Quimb as the Python library used in Section 4. The final paragraph of Section 5 points to reference [57] for open-source correlation structure detection. I found [TTNOpt](https://github.com/Ryo-wtnb11/TTNOpt) and its [reconstruction tutorial](https://ttnopt.readthedocs.io/en/latest/tutorials/reconstruction.html), but no public scripts or data for reproducing all of Figures 5–9 in the paper, on the [journal page](https://quantum-journal.org/papers/q-2025-05-28-1755/), or in searches by title, DOI and arXiv ID.

Use TTNOpt's `run_reconstruction.sh` to check tree recovery on its supplied inputs. This example belongs to the [follow-up study](https://arxiv.org/abs/2505.05908). It does not establish the success rates in Figure 7 or implement the full state preparation benchmark.

## First milestone — verify one small case

1. Pin Python, NumPy, SciPy, Quimb, a tensor cross interpolation (TCI) implementation and Matplotlib. Record the TTNOpt commit separately. Save all seeds, covariance matrices, variable orders and tolerances.
2. Start with two independent unit Gaussians, then repeat with correlation 0.5. Normalize the **square root** of the sampled density. Use the paper's box width a = 20, n = 8 bits per variable and m = 5 Fourier bits. Use a periodic grid starting at −10 and excluding +10.
3. Compare a unitary FFT of the samples with Eq. (19) on signed modes −16 through 15. Interpret the length in that equation as a, giving coefficients proportional to `(-1)^sum(k) exp(-(2π/a)^2 kᵀΣk)`. Check phase, frequency order and normalization separately. Measure the finite-box and omitted-mode errors before compressing.
4. Factor the retained tensor by exact SVD and by TCI into a matrix product state (MPS). For independent variables require numerical rank one across the variable cut. For correlated variables verify that the squared overlap after one truncation matches the retained squared singular values to 1e−10 in double precision. Check the inverse quantum Fourier transform (QFT) in Figure 4 against a zero-padded inverse FFT before truncation.
5. Move to D = 4. The retained tensor has 32⁴ entries, so it can still serve as a dense reference. Compare TCI at the paper's initial bond cap χ′ = 64 against it. For larger D use sampled entries and tensor contractions, avoiding dense grids.

## Experiments

Run a five-instance pilot before the paper's 100 random instances per point. Reuse instances across competing methods and bond caps for paired comparisons. Start with Figures 8–9 because the dense Fourier reference is available at D = 4.

| Figure | Inputs and procedure | What to compare |
| --- | --- | --- |
| 8 | D = 4, unit diagonal, mirror independent uniform off-diagonal draws in [−s,s] for s = 0.2 and 0.5. Sweep χ = 4, 8, 16, 32. Compare uncompressed Fourier series loading, a compressed tree tensor network (TTN) followed by inverse QFT, and a TTN incorporating inverse QFT via Eq. (72) and retruncation. | Plot infidelity against estimated depth and CNOT count. Check the reported 10–1000× resource savings and the accuracy loss at stronger correlation. |
| 9 | Reuse Figure 8 inputs. Compare default order, entropy optimization and exhaustive search over distinct labeled tree splits. Score each candidate with the same fidelity estimator. | Report paired infidelity gaps to the best candidate and to the default at each cap. Check that the heuristic approaches the best result. |
| 5 | Interleave independent chains with within-chain covariance ρ raised to the site distance, ρ uniform on [0,0.5], following Example 3.2 and Eq. (76). Use one chain for D = 4, 8, 12, 16 and one to three chains for D = 8. | Verify cross-block ranks at every cut. Plot χ against log(1/ε) and compare measured curves with Schmidt-spectrum predictions from Section 3.2. Check near-linear growth for one chain. |
| 6 | D = 16, draw σᵢ uniformly on [0,s] for s = 0.5 and 0.8. Set Σᵢⱼ = (√(σᵢσⱼ))^abs(i−j) off diagonal with unit diagonal. | Compute canonical correlations by SVD of the whitened cross-block at the 8–8 split. Plot their decay and χ against **1/ε**. |
| 7 | Generate random labeled binary trees for even D from 4 to 16. Use Eq. (52), Σᵢⱼ = exp(−distance(i,j)/σ). Start from an MPS unaware of the tree. Sweep χ = 2, 4, 8, 16. | Count exact matches of labeled internal edge splits, ignoring root placement and child order. Plot recovery fractions with binomial intervals. At D = 16 the paper shows roughly 85% for χ = 8 and nearly 100% for χ = 16. |

## Shared algorithms and checks

- **Tree optimization.** Move the canonical center along the tree. At each internal edge test the three pairings in Eqs. (66–71) by SVD, choose minimum entropy of the normalized squared singular values and truncate to the chosen cap. Preserve the current split on ties. Check that untruncated regrouping preserves the state.
- **Accuracy.** Renormalize after each truncation. Multiply the retained squared weights to estimate fidelity F, using log sums for stability. Report 1−F and ε = √(2(1−√F)) per Eqs. (73–75). Compare this estimate with direct squared overlaps on small cases. Report Fourier truncation, TCI and subsequent compression errors separately.
- **Cost.** Under all-to-all connectivity assign each p-input, q-output qubit isometry weight 2^(p+q). Sum weights for CNOT count and take the maximum root-to-leaf sum for depth. For a separate inverse QFT add n parallel-layer depth across variables and state the gate-count convention explicitly. Check the uncompressed state-loading scale against 2^(mD) = 1,048,576 at D = 4. These are analytical estimates, not hardware measurements.

## Decisions to record before scaling up

The following are proposed reproduction choices where the paper leaves details open.

- Reject and log non-positive-definite covariance draws using Cholesky factorization. Report rejection rates. For Figure 5 use round-robin chain assignment, allowing unequal lengths, and check sensitivity to random within-block assignment.
- For Figure 7 start with uniform insertion of each new leaf on an existing edge and unit edge lengths. Try σ = 0.5, 1, 2 because the tree sampler and decay scale are unspecified. Keep results separate.
- Start TCI at relative tolerance 1e−10 and stop tree sweeps after a full unchanged sweep or 20 sweeps. Record cap hits and repeat a subset with tighter tolerance and more sweeps. Document padding to whole qubits and inverse-QFT gate decomposition.
- Digitize reference points from the local PDF before comparing runs. Save per-instance records, environment lockfile, plotting scripts and figures with 95% bootstrap intervals for means. Flag points outside the intervals after allowing for digitization uncertainty. Report disagreements and sensitivity tests alongside trend comparisons. Original seeds and raw data were unavailable, so exact pointwise agreement is uncertain.
