# IPC Version 2 — ICAART 2027 reproduction

This is the experiment suite for the revised paper *Faster Algorithms for Ratio Problems on Graphs and Hypergraphs*, Dorit S. Hochbaum. The proposed repository release tag is `v2.0.0`. This is distinct from the upstream IPC solver release numbering. Legacy V1 sources, scripts and reference results remain available in the original experiment directories and in the original repository release. The new entry point for the revised paper is this directory.

## Build and reproduce

From the repository root in Linux or WSL/Ubuntu:

```bash
sudo apt update
sudo apt install -y build-essential python3 libboost-graph-dev time
bash experiments/ipc_v2/build.sh
python3 experiments/ipc_v2/run.py qkp --verify-only
python3 experiments/ipc_v2/run.py qkp --end 1
```

For all 70 synthetic cases, run each group (`qkp`, `anchored`, `hyper`, `seed`) without `--end 1`. For the remaining 25 configurations, download the original `walmart-trips.zip` and `trivago-clicks.zip` from the [Cornell dataset sources](../../docs/papers_and_sources.md) into a private directory, e.g. `~/cornell-data`. The runner uses the existing preprocessing program and recorded seed IDs, regenerates each instance and checks its SHA-256 before running any solver.

```bash
python3 experiments/ipc_v2/run.py all --verify-only --data-dir ~/cornell-data
python3 experiments/ipc_v2/run.py all --data-dir ~/cornell-data
python3 experiments/ipc_v2/summarize.py
```

Run one group at a time, or use `--start N --end M` (zero-based, end exclusive) to execute bounded ranges. The runner checkpoints each successful trial and resumes existing trials in `work/results/`; for a clean rerun move the old work directory or its results aside. Do not mix environments in one output directory. Only one run should write a group at a time. Generated inputs, compiled binaries and new results live in `work/` (gitignored). The reference CSVs are not overwritten. The synthetic cases do not need the Cornell archives. The historical build scripts in the original experiment folders intentionally remain V1 entry points.

## Source and arithmetic

`src/graph/IPC-DSP.c` is the graph V2 adaptation. `src/hypergraph/IPC-Hypergraph-v2.c` is the shared Sel/Hy/HGV implementation. They are the exact source bytes used in the published benchmark suite, verified against the archived source manifest. Both retain their UC Regents license (see adjacent LICENSE.md files). The V2 implementation uses index-based structures, live-node compaction and continuation. The archived commands retain graph `-O4 -DFAST_IO`, hypergraph `-O3`, and C++ comparator `-O3 -DNDEBUG`; original compiler settings were not homogenized. The real fractional Sel experiments use wide-LCM integer arithmetic, with finite capacity and LCM bounds. HGV and fractional Hy use the original scale/rounding choices; in particular fractional Hy uses `--approx`. Selected-set agreement on these cases does not establish general exactness of the approximation. The raw CSVs specify exact solver options. IMC and LMC are reconstructed C++ Boost baselines, not original Julia executables.

## Reference experiments

| Group | Configurations |
|---|---:|
| QKP ordinary graphs | 13 |
| Anchored ordinary graphs | 15 |
| Synthetic hypergraphs | 14 |
| Seed sweep (includes LMC) | 28 |
| Real Sel | 17 |
| Trivago Hy/HGV | 8 |
| Total | 95 |

313 solver/configuration pairs; 1,252 retained executions including 313 warm-ups and 939 timed executions. Three timed runs per pair, median total elapsed wall time and median GNU time peak RSS. Independent selected-set evaluation for real-data trials and additional untimed IPC warm-up checks on synthetic cases; other synthetic baseline trials are checked against the archived objective. See raw records for the precise check type. The original 75 completed configurations were retained, and the other 20 completed in separate sessions on the same reported environment. Timings may vary on shared virtual infrastructure. Internal IPC flow time is user CPU; comparator flow time is elapsed wall. Compare total elapsed wall times directly; do not confuse the kernel clocks.

`reference_results/` contains raw trial CSVs, `completed_summary.csv`, `comparison.csv`, `trivago_formulations_ipc2.csv`, the full input manifest, and the two environment records. On these measurements IPC2 is faster and uses less peak RSS than IMC in 95/95 cases. It is faster than LMC in 28/28 and uses less peak RSS in 22/28; small seed sets account for the six LMC memory wins. V2 is faster than V1 in 83/95 and reduces memory in 88/95, with seven memory ties. Real Sel is not a matched-formulation comparison against IMC; the Trivago Hy/HGV group provides the controlled formulation comparison. No fixed-cut/PR companion-study results are included in this suite.

`figures/` contains the time/memory seed-sweep figure and the separately labeled historical local-expansion figure. `plot_seed_sweep.py` regenerates both using the supplied `data/` CSVs (Python pandas and Matplotlib 3.8+). The historical expansion data are not new V2 timings.

`manifests/source_manifest.csv` and `archive_manifest.csv` record original private development provenance, **not** additional downloads needed by this release. `release_sources.csv` maps those exact source hashes and old build commands to the paths in this repository. Binary hashes from the old build are historical; different compiler versions or relocated source paths may change executable bytes. The original benchmark source licenses remain in force. No Cornell raw archives, full processed incidence data, or generated real inputs are added by this update. New scripts/results have not been assigned a new blanket license; review the existing component-specific rights policy before public release.
