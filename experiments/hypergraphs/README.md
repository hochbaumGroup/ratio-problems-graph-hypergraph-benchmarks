# IPC on general anchored hypergraphs — experimental implementation

## Purpose and provenance

This package extends the University of California Berkeley Incremental Parametric Cut / HPF implementation to the **weighted anchored densest subhypergraph** problems, and compares it with an **independent, nonparametric density-improvement solver using Boost push-relabel**. The two methods use equivalent hyperedge--vertex incidence/closure networks; the IPC implementation reverses the arc orientation internally to conform to its HPF continuation invariants. This is an apples-to-apples *mathematical problem* comparison on identical inputs, but **it is not a runtime comparison against Huang, Gleich and Veldt's original Julia code or their strongly localized algorithm**. The algorithms also differ in underlying flow implementation, so the timings do not isolate continuation alone.

The IPC implementation is derived from the original UC Berkeley HPF/IPC code by A. Irribarra and Dorit S. Hochbaum and retains the UC Regents permission notice in `LICENSE_IPC.md`. The original adapted `IPC-HNSN.c` from the earlier project is in `src/IPC-HNSN.c` as a provenance reference. The independent C++ baseline is licensed CC0 1.0 by its authoring agent.

## Objectives

For hypergraph H=(V,E), positive integer hyperedge benefits b_e, positive integer denominator vertex weights q_v, nonempty seed set R, and nonnegative epsilon:

    rho(S) = (sum_{e subseteq S} b_e - epsilon * sum_{v in S\R} d(v) / 2) / sum_{v in S} q_v

for Problem 5 (ADSH, ordinary hypergraph degree `d(v)=#{e:v in e}`), and

    rho(S) = (sum_{e subseteq S} b_e - epsilon * sum_{v in S\R} d_frac(v)) / sum_{v in S} q_v

for Problem 6 (ADSH-F, fractional degree `d_frac(v)=sum_{e contains v} 1/|e|`). Degrees are **unweighted incidence degrees**, as in the specified user formulation; benefits are independent positive hyperedge weights. A different 'weighted-volume' objective could be added but is not what was tested. For rank-2 hypergraphs both penalties coincide for the same epsilon. For larger ranks they generally differ.

The parametric closure network (before IPC reverses arc orientations) contains: `s->hyperedge(e)` capacity b_e; `hyperedge(e)->vertex(v)` capacity INF for v in e; `vertex(v)->t` capacity lambda*q_v+p_v, where p_v=0 in the seed and is the relevant anchor penalty outside. This is a monotone parametric network with `m+n+2` nodes, `L+m+n` forward arcs, where L is the total number of incidences.

## Exact input format

All tokens separated by whitespace:

    n m L mode epsilon_numerator epsilon_denominator
    q_1 seed_1
    q_2 seed_2
    ...
    q_n seed_n
    b_1 k_1 v_11 ... v_1k1
    ...
    b_m k_m v_m1 ... v_mkm

`mode=5` ordinary-volume ADSH, `mode=6` fractional-volume ADSH-F; `L=sum_e k_e`; `q_v >=1`, `seed_v` 0/1, at least one seed; `b_e>=1`; hyperedge vertex IDs are **1-based** and must be distinct within an edge. Epsilon is a nonnegative rational `epsilon_numerator / epsilon_denominator`; no empty hyperedges. Hyperedge benefits and denominator weights are positive integers. See `instances/tiny_mode5.txt`, `instances/rank3_difference_mode6.txt`.

A common integer scaling factor is computed as an LCM to represent penalty fractions exactly (capped at 1,000,000; inputs with larger required LCM are rejected). IPC then employs a fixed-point grid for lambda. Use `--accuracy 8` to request 8 fixed-point digits (0..9 supported). **Reported optimality is precision-limited unless a separate exact-grid argument applies**; small instances were certified independently by full enumeration.

## Build and run

Requires GCC/Clang C compiler, C++17 compiler, and installed Boost Graph headers (no Julia or Gurobi).

    ./build.sh
    ./bin/IPC-Hypergraph --accuracy 8 < instances/rank3_difference_mode6.txt
    ./bin/IPC-Hypergraph --accuracy 8 --dumpVertices vertices.txt --dumpHyperedges edges.txt < instances/tiny_mode5.txt
    ./bin/INC-NO-NEST-Hypergraph --trace < instances/rank3_difference_mode6.txt
    python3 validate.py
    python3 bench.py 3

The IPC output line begins `s ADSH_RATIO`; the baseline output begins `RESULT`. Trace/iteration counts may vary because different optimal min cuts or fixed-point rounding lead to different breakpoints.

`validate.py` performs 260 seeded small-instance checks for both modes, including integer/rational epsilons, signed net numerators, weighted benefits and positive denominator weights, against exhaustive enumeration. The benchmark generator in `bench.py` produces 14 deterministic instances (mode 5 and mode 6; up to 7,000 vertices, 28,000 hyperedges, and ~126k incidences). It runs each program **three times** on the same instance, alternating execution order and reporting median process wall-clock runtimes. Timings include input loading, graph construction, computation, and stdout, but no file redirection overhead. Data and logs are in `results/`.

## Reproduction and statistical cautions

- The baseline is **not** Huang et al.'s original Julia implementation. It reconstructs repeated min-cut/density improvement, no nestedness/contraction, using Boost push-relabel, on the same explicit global hypergraph closure network.
- Strongly local methods from Huang et al. are **not** implemented or benchmarked; they can be advantageous for small seed sets.
- The experiment measures **both a different max-flow solver and continuation** together. It does **not** isolate continuation, the HPF data structure, or programming-language effects.
- Three timing repetitions and deterministic generated instances are preliminary; more machines, multiple seeds, realistic datasets and variance reporting are advisable for publishable claims.
- Both methods assume a nonempty seed set, positive denominators, and nonnegative epsilon; one can select a seed-only set to obtain a feasible nonnegative density. This prevents negative parameter/sink capacities. Other generalizations require adjustments.
- IPC uses integer fixed-point lambda, and the release has not established an unconditional exactness theorem for all scales and weights. The small-instance validation demonstrates correctness on tested cases, not a formal proof for arbitrary input.
- Auxiliary-graph maximum sizes and int64 capacity limitations are checked conservatively; excessively large weighted instances may be rejected rather than computed incorrectly.

## Files

- `src/IPC-Hypergraph.c`: modified Berkeley IPC/HPF, with parametric continuation.
- `src/INC-NO-NEST-Hypergraph.cpp`: standalone Boost push-relabel incremental no-nesting method.
- `src/IPC-HNSN.c`: preceding adaptation used as the baseline for this modification.
- `LICENSE_IPC.md`: required original UC Regents permission statement.
- `build.sh`, `validate.py`, `bench.py`: reproducible build and testing.
- `instances/`: all benchmark graphs plus independent tiny examples.
- `results/exhaustive_validation.csv`: 260 direct comparisons with enumeration.
- `results/raw_trials.csv` and `results/summary.csv`: all recorded runtimes and medians.
- `results/logs/`: raw stdout and stderr for 84 benchmark executions.
- `docs/`: the previously compiled user's mathematical subsection and TikZ diagram.
