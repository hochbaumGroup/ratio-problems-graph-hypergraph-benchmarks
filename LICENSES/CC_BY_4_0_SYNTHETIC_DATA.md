# License for original synthetic benchmark datasets (CC BY 4.0)

Copyright © 2026 Dorit S. Hochbaum.

The **76 files explicitly listed** in
[`../manifests/cc_by_4_0_synthetic_data.csv`](../manifests/cc_by_4_0_synthetic_data.csv)
are offered by their copyright holder under the **Creative Commons Attribution 4.0 International License (CC BY 4.0)**.

- Canonical license: https://creativecommons.org/licenses/by/4.0/
- Complete legal code: https://creativecommons.org/licenses/by/4.0/legalcode
- SPDX identifier: `CC-BY-4.0`

This file states the license and its scope; the **complete legal terms** are those at the
canonical legal-code URL, not a paraphrase in this file.

## Scope (explicit per-file whitelist)

- 15 synthetic anchored graph benchmark inputs in `experiments/anchored/instances/`;
- 18 synthetic hypergraph files in `experiments/hypergraphs/instances/` (including four small fixtures);
- 28 generated seed-sweep inputs in `experiments/seed_sweep/instances/`;
- five deterministically generated QKP synthetic inputs in `experiments/qkp/instances/`:
  `problem7_global_5000.txt`, `problem7_planted_12000.txt`,
  `problem7_signed_20000.txt`, `problem7_signed_8000.txt`,
  `problem7_weighted_q_8000.txt`;
- eight fixed synthetic QKP inputs identified in `manifests/qkp_fixed_inputs_provenance.csv` (original generation scripts and seeds not preserved);
- two seed-sweep supporting generated files:
  `experiments/seed_sweep/hypergraph_edges.tsv` and
  `experiments/seed_sweep/seed_order.txt`.

The inventory CSV is the **controlling list**. A directory name alone does not
make another file CC BY-licensed. The listed SHA-256 hashes identify the
archived input bytes used to prepare this notice. Later changes should be
assessed for provenance and reflected in a new manifest/release.

## Exclusions

This license grant does **not** extend to:

- UC Regents' original IPC source, related UC source-package examples,
  or code derived from those sources;
- independently authored Julia files, other third-party code, or the seven
  comparison programs bearing pre-existing CC0 notices;
- seed lists, selected-vertex lists, and other metadata derived from the
  real Walmart Trips and Trivago Clicks datasets;
- any original Cornell data archives, which are **not** bundled; or
- performance logs, figures, publications and other artifacts that are
  **not expressly named** in the manifest.

No third-party rights or patents are granted beyond rights held by the
licensor. Rights in individual files outside the stated whitelist remain
subject to their respective copyright notices and licenses.

## Recommended attribution for these data

> Dorit S. Hochbaum (2026). *Synthetic graph and hypergraph benchmark inputs
> for Faster Algorithms for Ratio Problems on Graphs and Hypergraphs*.
> `hochbaumGroup/ratio-problems-graph-hypergraph-benchmarks`, version/tag
> used. Licensed under CC BY 4.0:
> https://creativecommons.org/licenses/by/4.0/ .

When redistributing or adapting the data, retain the author and source credit,
provide the license link, and indicate any changes. Cite the tagged release or
DOI when one becomes available. The repository's software, data and paper
may require **different citations or licenses**.

## Rights confirmation

On December 14, 2026, Dorit S. Hochbaum explicitly authorized extending the existing CC BY 4.0 grant to the eight fixed QKP inputs, to the extent of her applicable rights. The 76-file manifest supersedes the earlier 68-file manifest.

The licensor's CC BY grant covers the identified original 2026 datasets **only
to the extent that the identified files are original and within her rights to
license**. Before switching the mixed-license repository to Public, independently
confirm that the current GitHub files, ownership and third-party exclusions match
this preliminary audit. This is a provenance aid, not a legal opinion.
