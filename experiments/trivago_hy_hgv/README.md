# Trivago: Hy versus HGV (ICAART 2027, Tables 5–6)

This is the four-way experiment archived in `Trivago_Hybrid_vs_HuangGadget_2x2_IPC_and_Iterative.zip` (October 2026), not the earlier Hy versus Sel/Closure experiment. The original source and timing scripts are retained. `Hybrid` means Hy, `Gadget` means HGV, and `INC` means IMC in the manuscript. `INC-Compare.cpp` implements both IMC variants; `INC-Gadget.cpp` is its earlier reference source, not the executable used in these tables. IPC-Hybrid-P6-Approx handles the fractional-volume Hy case; IPC-Gadget-Approx is used for both HGV objectives. `prepare.py` from the historical archive is intentionally not supplied: the final transformed source is already present, and running that historical patch again could change it.

## Reproduce on Linux/WSL

Obtain the original Trivago Clicks archive from https://www.cs.cornell.edu/~arb/data/trivago-clicks/ subject to its terms. Raw data, processed incidence lists, vertex maps, and derived complete benchmark inputs are not redistributed here. The seed list is the existing repository copy at `../real/real/trivago-clicks/R_seed200.txt` (identical to the original archive). From this directory:

```sh
bash build.sh
python3 recreate_inputs.py /path/to/trivago-clicks.zip
python3 run_benchmark.py
python3 run_p6.py
```

The input generator uses the existing preprocessing implementation and checks all four SHA-256 values against the original archive before copying each input to `instances/`. On a fresh clone, these commands need GCC/G++, Python 3 and Boost Graph headers. New results go to this directory, not `reference_results/`. Local timings will differ with hardware and load. The original scripts write logs and selected vertex lists under `logs/`, which is excluded from Git. The archived raw CSVs retain original log paths for historical provenance, but the logs themselves are not bundled. `evaluate_solution.py` checks the original objective on a local output set.

## Recorded results and interpretation

The preserved raw CSVs contain 36 ADS and 12 fractional-volume trials. The medians in the archived summary files were checked against all corresponding raw rows and match the rounded manuscript tables. Three repetitions per configuration. The stored `flow_cpu_s`/`median_flow_cpu_s` labels are historical: for IPC these are user CPU seconds (getrusage), and for INC/IMC these are elapsed seconds (steady_clock). `wall_s`/`median_wall_s` is complete-program elapsed time for both. `independent_objective_checks.json` records evaluation of the common returned sets against the original unrounded objective, not a proof of exact global optimality for rounded-capacity runs. IPC–HGV uses fixed-point capacity approximation, and both IPC fractional-volume variants use approximate capacities. The same selection hashes occur across all four combinations for each configuration.

## Source and licenses

The C IPC derivatives retain the full 2024 UC Regents permission notice in `src/LICENSE_IPC.md`; they use the Version 1.0 continuation engine (see `../../docs/IPC_SOURCE_PROVENANCE.md`). The C++ baseline is an independent reconstruction using Boost push–relabel, not the original Julia executable. The existing MIT 2026 grant applies only to original contributions for which Dorit S. Hochbaum owns the copyright; see the root NOTICE and LICENSES. No license grant over the Cornell dataset is made here. The source and aggregate timing records are provided for review, subject to the repository's final rights review.
