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

## What's here

|Experiment|Input files|Generator|Source|Benchmark baseline|
|-|-:|-|-|-|
|`anchored/`|15|`run\\\_benchmark.py`|graph ADS/ADS-bar|independent C++ Boost repeated cut|
|`qkp/`|13|`run\\\_comparison.py` regenerates 5; 8 preexisting inputs supplied unchanged|ratio QKP|independent C++ Boost repeated cut|
|`hypergraphs/`|14 benchmark + 4 tiny fixtures|`bench.py`|synthetic anchored hypergraphs|independent C++ Boost repeated cut|
|`seed\\\_sweep/`|28|`seed\\\_sweep.py`; all derived from one fixed 6,000-vertex hypergraph|global versus local|independently reconstructed local/global|
|`real/`|original data external|`preprocess\\\_real.py`; fixed seed IDs and manifests|Cornell Walmart/Trivago|C++ reconstructed baseline|

The repeated-cut and locally expanding comparator code is a **reconstruction**, not the
published authors' original Julia executable. These are complete-implementation
comparisons and do not identify the causal contribution of HPF continuation alone.

## Verify the exact benchmark inputs (no compilation necessary)

```bash
python3 tools/check\\\_inputs.py
python3 tools/verify\\\_generators.py
```

The second command recreates the 15 anchored, five newly generated QKP,
14 hypergraph, and 28 seed-sweep instances, comparing each byte-for-byte to
its archived SHA-256. It does not run computational benchmarks. Eight earlier
QKP files have no generator in the inspected package, so the first command
verifies their archived bytes; do not claim regeneration from a missing script.

## Re-run solvers on Ubuntu / WSL2

Install prerequisites: `sudo apt update \\\&\\\& sudo apt install -y build-essential python3 libboost-graph-dev`.

```bash
cd experiments/anchored
bash build.sh
python3 validate\\\_small.py
python3 run\\\_benchmark.py

cd ../qkp
bash build.sh
python3 validate.py
python3 run\\\_comparison.py

cd ../hypergraphs
bash build.sh
python3 validate.py
python3 bench.py 3

cd ../seed\\\_sweep
bash build.sh
python3 seed\\\_sweep.py --validate
python3 seed\\\_sweep.py 3
```

The seed sweep contains 252 timed subprocess executions at 3 repetitions and may
require a substantial local run. Times will vary with hardware and system load.
The generators overwrite `instances/` and create `results/`; original archived
summary, raw trials, logs and metadata are retained in `reference\\\_results/`.
Reference data must never be silently overwritten by a rerun.

For real data download source ZIPs from Cornell (see `docs/papers\\\_and\\\_sources.md`).
Use `experiments/real/preprocess\\\_real.py` with `--dataset`, `--source`,
`--out`, `--seed-size 200`, and `--random-seed 20261019`; use the
recorded seed sets/manifests to verify the processed inputs. The upstream
archives are not shipped here because redistributability has not been
verified. The original real-data README was preserved in the experiment folder.

## Files and release policy

* `manifests/input\\\_sha256.csv`: hashes of all synthetic inputs.
* `manifests/generation\\\_audit.csv`: verified generator parameters and checksums.
* `manifests/source\\\_archive\\\_sha256.csv`: checksums of the input experiment packages.
* `docs/Graph\\\_Generation\\\_and\\\_Reproducibility.tex/.pdf`: explanatory manuscript.
* `LICENSES/`: UC Regents source notice and licensing guidance.

**Before publishing:** review licensing and contributor permissions; add approved
coauthor credits, `CITATION.cff`, a repository-wide license only where rights
permit, and a GitHub Release linked to a Zenodo DOI. Do not publish this
prototype package unchanged without checking third-party source and data terms.

\## Copyright and licensing



\## Copyright and licensing



This is a mixed-license reproducibility repository. Original IPC/HPF code

remains under the 2024 UC Regents research/nonprofit license; third-party

Julia reference excerpts retain Yufan Huang's 2023 MIT attribution; specified

independent C++ benchmarks retain their existing CC0 1.0 declarations.

Original 2026 benchmark programs and documentation owned by Dorit S. Hochbaum

are licensed under MIT to the extent identified in `NOTICE.md`. The 68 specifically listed original synthetic dataset files are licensed

under \*\*CC BY 4.0\*\* (see `LICENSES/CC\_BY\_4\_0\_SYNTHETIC\_DATA.md` and

`manifests/cc\_by\_4\_0\_synthetic\_data.csv`). Eight older QKP inputs and

real-data-derived material are excluded pending provenance review. See

`NOTICE.md` and `LICENSES/COMPONENT\_LICENSES.md` for details.


### Additional reproducibility material

- `experiments/trivago_hy_hgv/`: exact archived Hy/HGV four-way experiment corresponding to Tables 5–6, including IPC and IMC sources, timing records and input checksums. Obtain the Cornell data externally; instructions are in that folder.
- `docs/IPC_SOURCE_PROVENANCE.md`: IPC Version 1.0 and adaptation provenance, with source checksums.
- `docs/QKP_FIXED_INPUTS_PROVENANCE.md`: provenance of the eight fixed synthetic QKP benchmarks.
- All inherited license terms remain in effect. The existing CC BY 4.0 whitelist is unchanged. The newly added IPC C sources are covered by their accompanying UC Regents license; other new source contributions are subject to the existing component-specific rights policy.
