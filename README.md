# Ratio problems on graphs and hypergraphs: reproducibility package

Companion reproducibility repository for:

Dorit S. Hochbaum.
"Faster Algorithms for Ratio Problems on Graphs and Hypergraphs."
ICAART 2027, to appear.

Repository:
https://github.com/hochbaumGroup/ratio-problems-graph-hypergraph-benchmarks

Includes **actual benchmark input files** and preserved raw result tables for four
synthetic experiment families, source code for their original generators and
comparators, and audit information for two real Cornell hypergraph datasets.

## IPC Version 2 — Revised ICAART manuscript

The revised manuscript uses IPC Version 2 (V2).

**[IPC V2 software and reproducibility instructions](experiments/ipc_v2/README.md)**

The V2 package includes:

- Ordinary graph and hypergraph IPC V2 source code.
- All 95 experimental configurations.
- All 1,252 solver executions, including 939 timed runs.
- Running time and peak memory measurements.
- Comparisons with IPC V1, IMC and LMC.
- Input and source-code verification hashes.
- Build scripts, benchmark scripts and figures.

### Main experimental results

- IPC V2 is faster and uses less memory than IMC in all 95 configurations.
- IPC V2 is faster than LMC in all 28 seed-sweep configurations and uses less memory in 22.
- IPC V2 never uses more measured peak memory than V1.

### Reproduction and results

- [Complete V2 instructions](experiments/ipc_v2/README.md)
- [Consolidated results](experiments/ipc_v2/reference_results/comparison.csv)
- [Detailed solver results](experiments/ipc_v2/reference_results/completed_summary.csv)
- [Trivago formulation comparison](experiments/ipc_v2/reference_results/trivago_formulations_ipc2.csv)
- [Seed-sweep figure](experiments/ipc_v2/figures/seed_sweep_four_panel.pdf)

The original V1 software, experiments and release v1.0.0 remain preserved.

## Historical Version 1 documentation

## What's here

|Experiment|Input files|Generator|Source|Benchmark baseline|
|-|-:|-|-|-|
|`anchored/`|15|`run_benchmark.py`|graph ADS/ADS-bar|independent C++ Boost repeated cut|
|`qkp/`|13|`run_comparison.py` regenerates 5; 8 fixed synthetic inputs supplied unchanged|ratio QKP|independent C++ Boost repeated cut|
|`hypergraphs/`|14 benchmark + 4 tiny fixtures|`bench.py`|synthetic anchored hypergraphs|independent C++ Boost repeated cut|
|`seed_sweep/`|28|`seed_sweep.py`; all derived from one fixed 6,000-vertex hypergraph|global versus local|independently reconstructed local/global|
|`real/`|original data external|`preprocess_real.py`; fixed seed IDs and manifests|Cornell Walmart/Trivago|C++ reconstructed baseline|

The repeated-cut and locally expanding comparator code is a **reconstruction**, not the
published authors' original Julia executable. These are complete-implementation
comparisons and do not identify the causal contribution of HPF continuation alone.

## Verify the exact benchmark inputs (no compilation necessary)

```bash
python3 tools/check_inputs.py
python3 tools/verify_generators.py
```

The second command recreates the 15 anchored, five newly generated QKP,
14 hypergraph, and 28 seed-sweep instances, comparing each byte-for-byte to
its archived SHA-256. It does not run computational benchmarks. Eight earlier
QKP files have no generator in the inspected package, so the first command
verifies their archived bytes; do not claim regeneration from a missing script.

## Re-run solvers on Ubuntu / WSL2

Install prerequisites: `sudo apt update && sudo apt install -y build-essential python3 libboost-graph-dev`.

```bash
cd experiments/anchored
bash build.sh
python3 validate_small.py
python3 run_benchmark.py

cd ../qkp
bash build.sh
python3 validate.py
python3 run_comparison.py

cd ../hypergraphs
bash build.sh
python3 validate.py
python3 bench.py 3

cd ../seed_sweep
bash build.sh
python3 seed_sweep.py --validate
python3 seed_sweep.py 3
```

The seed sweep contains 252 timed subprocess executions at 3 repetitions and may
require a substantial local run. Times will vary with hardware and system load.
The generators overwrite `instances/` and create `results/`; original archived
summary, raw trials, logs and metadata are retained in `reference_results/`.
Reference data must never be silently overwritten by a rerun.

For real data download source ZIPs from Cornell (see `docs/papers_and_sources.md`).
Use `experiments/real/preprocess_real.py` with `--dataset`, `--source`,
`--out`, `--seed-size 200`, and `--random-seed 20261019`; use the
recorded seed sets/manifests to verify the processed inputs. The upstream
archives are not shipped here because redistributability has not been
verified. See the updated real-data README in the experiment folder.

## Files and release policy

* `manifests/input_sha256.csv`: hashes of all synthetic inputs.
* `manifests/generation_audit.csv`: verified generator parameters and checksums.
* `manifests/source_archive_sha256.csv`: checksums of the input experiment packages.
* `docs/Graph_Generation_and_Reproducibility.tex/.pdf`: explanatory manuscript.
* `LICENSES/`: UC Regents source notice and licensing guidance.

## Copyright and licensing

This is a mixed-license reproducibility repository. Original IPC/HPF code retains the 2024 UC Regents license; Julia reference excerpts retain Yufan Huang's 2023 MIT notice; specified independent C++ programs retain CC0 1.0 notices. Original 2026 contributions owned by Dorit S. Hochbaum are licensed under MIT to the extent described in `NOTICE.md`.

The 76 explicitly listed synthetic data files (including all 13 QKP inputs) are licensed under CC BY 4.0 to the extent of the licensor's rights. See [dataset license](LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md), [manifest](manifests/cc_by_4_0_synthetic_data.csv), and [component licenses](LICENSES/COMPONENT_LICENSES.md). Real-data-derived records and original Cornell datasets are not included in this grant. The original Cornell archives are not bundled.

## Additional reproducibility material

- `experiments/trivago_hy_hgv/`: archived four-way Hy/HGV comparison corresponding to Tables 5–6, including IPC and IMC sources, timing records and input checksums. Obtain the Cornell data externally; see the experiment README.
- `docs/IPC_SOURCE_PROVENANCE.md`: IPC Version 1.0 and adaptation provenance, with source checksums.
- `docs/QKP_FIXED_INPUTS_PROVENANCE.md`: provenance of the eight fixed QKP inputs; original generators and random seeds were not recovered.
- `CITATION.cff`: repository citation metadata.

All inherited license terms remain in effect. Review third-party rights before public distribution; the historical audit is not legal clearance.
