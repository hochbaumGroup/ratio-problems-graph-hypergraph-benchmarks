# Problem 7: IPC versus an independent INC-NO-NEST-COMPACT reconstruction

**Experimental status: EXECUTED locally; reproducibility rerun completed 18 October 2026.**

## Purpose and provenance

This experiment follows the modeling approach in *The Incremental Parametric Cut Algorithm for the Densest Subgraph Problem and Its Variants*, SAC 2027 draft, Section 6.2.1: reconstruct Huang, Gleich and Veldt's density-improvement method for Problem 7 using **push-relabel; no nestedness/contraction; compact flow formulation**. The approach is named **INC-NO-NEST-COMPACT** in that manuscript.

The compiled baseline in `src/inc_no_nest_compact_problem7.cpp` is a **new independent C++ reconstruction**. It uses the Boost Graph Library `push_relabel_max_flow` implementation, and is **NOT Huang et al.'s Julia executable**, nor a translation validated against their exact Julia output or runtime. The IPC program is copied unmodified from the supplied `Incremental-parametric-hpf-for-densest-subgraph-main(3).zip`; its University of California Regents license is preserved with the source.

## Mathematical formulation

Input: undirected edges `(i,j)` of weight `u_ij>0`; additive vertex rewards `r_i` (signed allowed); strictly positive denominator weights `q_i`. Optimize over nonempty `S`:

    [ sum_(i,j in E(S)) u_ij + sum_(i in S) r_i ] / sum_(i in S) q_i.

Huang et al. Problem 7: `r_i >= 0`, `q_i=1`; their Observation 2 extends to arbitrary signed `r_i`, still with `q_i=1`. Positive weighted `q_i` is the additional IPC-applicable generalization.

For each density `beta`, the baseline rebuilds the following **compact** network (twice the original compact capacities for exact integral arithmetic). For each undirected edge of weight `u`, add an arc of capacity `u*D` **in each direction**, where `beta=N/D`. With `d_i = sum_(j~i) u_ij`, define

    h_i = D*(d_i + 2*r_i) - 2*N*q_i.

Add source->i capacity `max(h_i,0)` and i->sink capacity `max(-h_i,0)`. The source side of an `s-t` minimum cut maximizes `2*D*[u(E(S))+r(S)-beta*q(S)]`. The program obtains the new density from that solution and invokes *another independent* push-relabel mincut if the density strictly improves. The starting density is the value on **all vertices**, with no peeling or other heuristic warm start. No contraction, parametric continuation, or state reuse occurs.

The baseline maintains exact reduced rational densities via `int64` arithmetic and multiplies capacities by their denominator; it checks overflow. All benchmark instances are integer weighted and within this safe range. IPC uses its native **five-decimal** precision and can therefore report a slightly different final density because of rounding.

## Correctness validation

Before benchmarking, **180 additional randomly generated small instances** (3–11 vertices) were independently checked by exhaustive enumeration of all nonempty subsets. Their instances include nonnegative edge weights, signed node rewards and positive node denominators. The new baseline agreed with brute-force optima up to `3.38e-14` numerical representation error, and the IPC output differed by at most `9.23e-06` (five-decimal reporting). See `results/exhaustive_validation.csv` and `validate.py`.

On **all 13 benchmark instances**, baseline and IPC returned matching final densities within `2e-5`. This does not prove the baseline is equivalent to the authors' original Julia source.

## Timed comparison

Timing method: median of **5 executions** for n<=8,000 or **3 executions** for larger graphs, after one unreported per-input warm-up per program. Program order alternated. Timing is Python `perf_counter` wall elapsed time **from process launch through termination, including process startup, parsing, memory allocation and cleanup**, on the *same* Linux runtime. It excludes Python data generation and any user-facing compilation. GCC IPC compiled with `gcc -O4 -DFAST_IO`; the new C++ baseline compiled with `g++ -O3 -std=c++17`. Small sub-millisecond measurements are sensitive to process-launch overhead; larger graphs are more informative.

| Input graph | V | E | IPC ms | INC-NO-NEST-COMPACT ms | INC/IPC | INC min-cut calls |
|---|---:|---:|---:|---:|---:|---:|
| extended_weighted_q_100 | 100 | 450 | 0.919 | 2.789 | 3.04× | 5 |
| extended_weighted_q_500 | 500 | 2500 | 1.306 | 9.153 | 7.01× | 6 |
| obs2_signed_100 | 100 | 450 | 0.777 | 2.023 | 2.60× | 2 |
| obs2_signed_500 | 500 | 2500 | 1.111 | 6.883 | 6.19× | 3 |
| p7_100 | 100 | 450 | 0.785 | 2.310 | 2.94× | 3 |
| p7_2000 | 2000 | 12000 | 2.799 | 31.304 | 11.19× | 3 |
| p7_500 | 500 | 2500 | 1.245 | 7.017 | 5.64× | 3 |
| p7_small | 8 | 13 | 0.686 | 1.538 | 2.24× | 2 |
| problem7_global_5000 | 5000 | 32000 | 6.130 | 100.626 | 16.42× | 3 |
| problem7_signed_8000 | 8000 | 45000 | 9.231 | 194.134 | 21.03× | 3 |
| problem7_weighted_q_8000 | 8000 | 45000 | 11.701 | 323.123 | 27.62× | 9 |
| problem7_planted_12000 | 12000 | 75000 | 16.427 | 384.682 | 23.42× | 5 |
| problem7_signed_20000 | 20000 | 115000 | 23.140 | 995.389 | 43.02× | 3 |

All thirteen cases favored IPC on the measured end-to-end runtime. These speedups are measurements of THIS C++ reconstruction using the Boost push-relabel implementation, **not measurements of the Julia code**. The experiments include eight preexisting, deterministic Problem 7 graph files and five newly generated instances with recorded seeds. These are NOT the 28 datasets in the uploaded SAC 2027 draft or the localized Problems 5 and 6. They should not be presented as reproduction of those experimental figures.

### Important interpretation limits

1. The comparison varies multiple factors at once: **parametric continuation, nestedness, graph construction, and underlying solver implementation** (IPC-HPF in C versus independently programmed C++ Boost push-relabel). The observed speedups cannot be attributed quantitatively to any single factor.
2. The baseline is based on Huang et al.'s **Algorithm 1 outer density improvement applied to the compact graph** and generalizes their Problem 7, but is not a direct translation of their Julia execution path. Its memory use may be affected by Boost's object model.
3. Timing is **end-to-end in both programs**, with different compiler flags, data structures, and a fixed-precision IPC algorithm versus exact rational baseline. Use a separate controlled study to isolate the effect of continuation or compare original executable codes.
4. On tiny inputs, millisecond and sub-millisecond timings are unstable; favor the n>=2,000 results.
5. The use of five-decimal IPC accuracy prevents a mathematical guarantee of exact equality beyond the tested numerical tolerance.

## Reproduction instructions

Linux computer with `gcc`, `g++`, `python3`, Boost C++ headers:

```bash
./build.sh
python3 validate.py
python3 run_comparison.py
```

The data generators use fixed seeds, and SHA256 checksums for each input are in `results/summary.csv`. The sample graph files, generated files, raw timing repetitions, code, and source licenses are included.

Output files:

- `results/summary.csv`: per-dataset median times, observed densities, speedups, graph checksum
- `results/raw_trials.csv`: every timed run
- `results/exhaustive_validation.csv`: 180 exhaustive correctness checks
- `results/metadata.json`: environment and methods

