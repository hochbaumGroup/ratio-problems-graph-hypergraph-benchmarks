# Pre-publication licensing audit — ratio problems graph/hypergraph benchmarks

Date: 2026-12-13. Basis: original `hochbaumGroup_ratio_benchmarks_repo_starter.zip`
(310 files) and the subsequent MIT/NOTICE update. The private GitHub working
copy has not been independently accessed. Do not treat this as a final legal opinion.

## File counts by preliminary provenance category

- `QKP_generated_input`: 5 files
- `QKP_legacy_input`: 8 files
- `UC_IPC_example_inputs`: 8 files
- `UC_IPC_source`: 8 files
- `benchmark_results_artifacts`: 143 files
- `benchmark_scripts_review`: 20 files
- `documentation_and_manifests`: 23 files
- `existing_CC0_cpp`: 7 files
- `existing_license_or_provenance`: 10 files
- `independent_CPP_review`: 3 files
- `real_dataset_derived_metadata`: 6 files
- `repository_configuration`: 3 files
- `seed_sweep_generated_source_data`: 2 files
- `synthetic_generated_input`: 61 files
- `third_party_Julia`: 3 files

## Findings

- 7 C source files belong to the original/adapted UC IPC family. Preserve the
  original 2024 notices and restrictive permission grant; a new MIT license
  cannot override those terms.
- 3 Julia reference snippets are identified as third-party code, with a
  separate upstream Yufan Huang 2023 MIT license.
- 7 C++ benchmark implementations explicitly label themselves `CC0 1.0`.
  This **conflicts with blanket statements** that every new 2026 program uses
  MIT. Honor their existing explicit status unless separately authorized.
- 3 other C++ real-data baseline implementations lack a clear per-file license
  in the inspected starter. Their ownership/derivation needs review.
- 15 Python scripts and 5 shell scripts are candidates for the 2026 MIT grant,
  but lack uniform per-file ownership declarations. New 2026 original work only.
- 74 synthetic input files are present: 15 anchored, 13 QKP (5 regenerated;
  8 preexisting), 18 hypergraph (14 benchmarks + 4 fixtures), and 28 seed-sweep.
  **Copyright/license of the dataset files is a separate decision** from the
  software license. Reproduction checks do not establish redistribution rights.
- The README in the original starter still says “Proposed destination (not yet
  uploaded)”; update if it remains in the current private repository.
- `experiments/real/README_REAL_RESULTS.md` refers to original Cornell ZIPs
  in `input/`, but those archives are **not** in the distributed starter;
  clarify this README and direct readers to source download links.
- The three Julia reference source files carry a separate MIT notice in
  `experiments/real/src/JULIA_LICENSE.txt`; upstream `local-DSHG` repository
  also advertises MIT, but actual source-file provenance still needs checking.
- Neither a paper acceptance statement nor GitHub source availability by
  itself grants redistribution permission over third-party datasets.

## Minimal action plan

1. Upload `LICENSES/COMPONENT_LICENSES.md` to the repository, retaining
   `NOTICE.md`, existing UC/third-party notices, and `LICENSES/MIT_2026_Benchmark_LICENSE.txt`.
2. Make the limited README corrections described above.
3. Decide data licensing for the 66 regenerated inputs (62 + four fixtures),
   and separately verify the eight older QKP inputs. The present audit lists
   each exact path in `manifests/license_audit_310_files.csv`.
4. Confirm ownership of the 2026 drivers and the current CC0 declarations.
5. Only after these checks, switch visibility to Public, release `v1.0.0`,
   and create the permanent citation/DOI.

