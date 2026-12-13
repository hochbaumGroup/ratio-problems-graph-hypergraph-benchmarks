# Hypergraph seed-size sweep: IPC vs global and local density improvement

**Purpose:** Same fixed anchored hypergraph (n=6,000, m=30,000, 103,593 incidences) as the seed set changes through 12, 24, 48, 96, 192, 384, and 768 vertices. Two objectives (Problem 5 ordinary volume and Problem 6 fractional volume), epsilon=1 and 1.5. Every graph uses b_e=1 and q_v=1 for direct mathematical comparability with Huang, Gleich and Veldt (WWW 2024).

**Three implementations:**

- `src/IPC-Hypergraph.c`: modified original UC Berkeley IPC/HPF parametric continuation for bipartite closure graph, same source/provenance as prior benchmark, UC Regents license supplied.
- `src/INC-NO-NEST-Hypergraph.cpp`: independently reconstructed global repeated mincut (Boost push-relabel), no parametric continuation or contraction.
- `src/INC-LOCAL-Hypergraph.cpp`: independently reconstructed localized Algorithm 2 of Huang et al. (WWW 2024), using full original hypergraph fractional source degrees in local subgraphs. This is **not the original Julia implementation**, and it reads the entire hypergraph before local computation. It starts from the feasible seed-set ratio, whereas the authors' Julia program initializes using the optimum ratio of the induced seed hypergraph. Local implementation intended for tested unweighted b=q=1 cases at epsilon>=1. The earlier naive restriction of closure network alone failed a small-case correctness check and is not included.

The local subroutine uses a vertex->hyperedge arc of benefit/edge-size and hyperedge->vertex arcs of effectively infinite capacity, following the authors' `ADHSG_flow_step_local` and `DHSG_expansion_inc` scheme. All computations use a safe integer scaling for fractions and parameters, with capacity checks and fixed-point IPC rounding.

## Build / test

Requires GCC (C11), g++ (C++17), Boost Graph headers, Python 3 (stdlib). Julia is **not** needed.

```
./build.sh
python3 seed_sweep.py --validate
python3 seed_sweep.py 3
```

The last command recreates and times all 28 experiments (3 runs per algorithm, 252 total executions). Run it from an extracted ZIP folder; the local algorithm may take several minutes. `seed_sweep.py` recreates the `instances/` folder and the `summary.csv`, `trials.csv`, `metadata.json` in its current directory. Precomputed results are in `results/` and generated figures are in `charts/`.

Individual solver runs, using files provided in `instances/`:

```
./bin/IPC-Hypergraph --accuracy 8 < instances/mode5_eps1_1_seed12.txt
./bin/INC-NO-NEST-Hypergraph < instances/mode5_eps1_1_seed12.txt
./bin/INC-LOCAL-Hypergraph < instances/mode5_eps1_1_seed12.txt
```

## Main findings

IPC was faster than global repeated mincut in **28/28** configurations. Local reconstruction was faster than IPC in 4/28, usually the smallest seeds, and sometimes by only a few milliseconds. At mode6 / epsilon1, local expansion often approaches the size of the global graph; this is not a proof about the authors' Julia performance or locality guarantees.

## Checking against Huang et al. numerical results

The paper's **Figure 3** compares algorithms on four different real hypergraphs, 100 separate random 200-vertex seed sets each, and varies epsilon. Its **Table 2** compares density improvement and binary search on unanchored problems, not anchored optima on shared input. Therefore our synthetic runtimes and objective values must not be presented as direct reproductions of published numerical data. Mathematical equivalence is instead supported by direct examination of authors' `ADHSG.jl` and `utils.jl` and by the 150 independent small enumerations in `results/validation.csv`.

References: Y. Huang, D. F. Gleich, N. Veldt, “Densest Subhypergraph: Negative Supermodular Functions and Strongly Localized Methods,” WWW 2024, Sections 5–6, Figure 3, Table 2; https://github.com/luotuoqingshan/local-DSHG.

## Input format and limitations

See earlier hypergraph package `Hypergraph_IPC_experiment/README.md` for format. Every file begins `n m incidence_count mode epsilon_num epsilon_den`, followed by `n` lines `q_v is_seed`, and `m` lines `b_e rank v1 ... vrank` (1-based). All coefficients in supplied sweep are unit except eps; no self-loops and no repeated hyperedges. 

All published timing values reported here are 3-run full-process wall medians on a shared AMD EPYC 9V74 environment (5 CPUs visible). This is a one-graph preliminary experiment; there are no claims of independently replicated Julia wall-clock times, exact agreement of chosen sets under tie breaking, or isolation of parametric continuation from max-flow implementation effects.
