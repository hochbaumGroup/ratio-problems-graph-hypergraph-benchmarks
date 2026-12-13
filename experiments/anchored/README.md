# Graph specialization of Huang et al.'s Problems 5 (ADSH) and 6 (ADSH-F)

## What was actually run

An experimental **C-based reconstruction** of the Huang et al. ordinary density-improvement framework with a **compact** flow network, **Boost push-relabel**, **no nestedness/contraction**, and **no parametric continuation**, compared to the original Berkeley IPC C program using `--weightedEdges --weightedNodes --valuedNodes`.

**Not** the original Julia implementation, not a test of the strongly local Algorithm 2, and **not** a general hypergraph experiment. All cases in this package are graphs (two-vertex hyperedges).

## Formulation and relationship of paper's Problems 5 and 6

For a graph with weighted degree d_i, nonnegative edge weights u_ij, anchor set R, and epsilon >= 0, the objective is

  max_{nonempty S} (C(S,S) - (epsilon/2) d(S \\ R)) / sum_{i in S} q_i.

The originally published cases have q_i = 1. For graphs the paper's Problem 5 ordinary-volume penalty `epsilon * Vol(S outside R)/2` and Problem 6 fractional-volume penalty `epsilon * FracVol(S outside R)` are **identical with the same epsilon**, since each graph edge has size two and fractional degree = degree/2. The two are NOT identical for general hypergraphs.

One arbitrary orientation of each edge (u,v) gives outdegree d_i^+ and constant arc u->v with capacity u_uv. The terminal coefficient is

  a_i(lambda) = d_i^+ - (epsilon/2)*d_i*(i not in R) - lambda*q_i.

Construct source arc max(a_i,0) and sink arc max(-a_i,0). This is the same super-compact parametric network as IPC's signed-node-reward weighted DSP and needs no IPC source change.

## Integral encoding of rational epsilon

Write epsilon=a/b in lowest terms and let scale=2*b. The input to both programs contains scaled edge weights scale*u_ij, scaled denominator node weights scale*q_i, and node rewards r_i = -a*d_i for i outside R and 0 otherwise. This scaling exactly preserves the objective value and optimum. The single file format is `n m`, followed by `n` lines of `q_i r_i`, then `m` lines of `u v w` with 1-based indices and one edge per pair, u<v.

## Results

`results/summary.csv`: 15 graph benchmark cases at n=80 to n=10000, comparing medians of 4-5 measured end-to-end subprocess wall times after per-input warm-ups. Both implementations agree on all final objectives within 2.5e-5, consistent with IPC printing five decimals. IPC is faster in all 15. Median baseline/IPC ratio 8.30x (individual ratios vary). These graphs are deterministic synthetics, not the original published WWW datasets.

`results/exhaustive_validation.csv`: 230 independent random small graphs (3-11 vertices), 460 solver tests, each also checked against exhaustive subset enumeration. Worst observed error 9.1e-6.

`results/raw_trials.csv`: all repeated timing observations. The 15 input graphs are in `instances/` and their SHA256 checksums are recorded in the summary. `results/*__INC-NO-NEST-COMPACT.log` includes traced density-improvement breakpoints.

## Reproduce

Requires a Linux system with `gcc`, `g++`, and Boost graph headers (`libboost-graph-dev` as supplied by many distributions). No Julia is needed.

```bash
./build.sh
python3 validate_small.py
python3 run_benchmark.py
```

`run_benchmark.py` deterministically regenerates the same input files and overwrites the timing records. Its times will vary by CPU/load. Run from any working directory. Code license for the IPC source is included at `src/original_ipc/LICENSE.md` (UC Regents); benchmark harness is independently written. Both software approaches are different in several features: continuation, contraction, graph size, and implementation language, so speedup cannot be causally assigned to any one feature in isolation.

## Source references

Y. Huang, D. F. Gleich, N. Veldt, *Densest Subhypergraph: Negative Supermodular Functions and Strongly Localized Methods*, WWW 2024, Problems 5 and 6; D. Hochbaum, *Flow Is Best, Fast and Scalable: The Incremental Parametric Cut for Maximum Density and Other Ratio Subgraph Problems*, KDIR 2024. User-provided anchored-network derivation forms the basis of the adaptation.
