# Copyright, licenses, and attribution

## Original benchmark and reproducibility contributions (2026)

Copyright © 2026 Dorit S. Hochbaum.

Dorit S. Hochbaum has selected the **MIT License** for the original, independently authored 2026 benchmark-generation code, validation scripts, experiment orchestration, and explanatory documentation **for which she holds copyright**. The license text is in [`LICENSES/MIT_2026_Benchmark_LICENSE.txt`](LICENSES/MIT_2026_Benchmark_LICENSE.txt).

This license grant applies **only** to the original 2026 material owned by Dorit S. Hochbaum. It does not override existing licenses or grant rights to redistribute, modify, or use other people's works. Review file headers, provenance records, and accompanying notices to determine which license applies to any particular file. Original synthetic benchmark datasets included in the explicit whitelist at [`manifests/cc_by_4_0_synthetic_data.csv`](manifests/cc_by_4_0_synthetic_data.csv) have **a separate CC BY 4.0 license**; see [`LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md`](LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md). Other archived inputs with uncertain provenance or separate terms remain excluded from this grant and require review before public release.

## Existing IPC software

Copyright © 2024 The Regents of the University of California. All rights reserved.

The original IPC implementation and code governed by its license remain subject to the UC Regents license included at [`LICENSES/UC_Regents_IPC_LICENSE.md`](LICENSES/UC_Regents_IPC_LICENSE.md), together with license notices in the relevant source directories. **The 2026 MIT grant does not relicense this software or modifications subject to its terms.** Preserve all applicable original notices.

## Third-party software

Some included source material is subject to separate third-party licenses. For example, specified Julia code carries an MIT notice with copyright © 2023 Yufan Huang; see [`experiments/real/src/JULIA_LICENSE.txt`](experiments/real/src/JULIA_LICENSE.txt). Preserve this notice and all other applicable notices in individual source files. The fact that a third-party component is MIT-licensed does not transfer its copyright to Dorit S. Hochbaum.

## Benchmark inputs and external datasets

The 76 identified original synthetic data files in [`manifests/cc_by_4_0_synthetic_data.csv`](manifests/cc_by_4_0_synthetic_data.csv) are made available under **CC BY 4.0** as described in [`LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md`](LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md). The grant includes the eight fixed QKP inputs as authorized on December 14, 2026, to the extent of Dorit S. Hochbaum’s applicable rights. Real-dataset-derived records remain excluded from this grant. The original Walmart Trips and Trivago Clicks source archives are not distributed here; obtain them separately from their providers subject to their terms.

## Accompanying paper

Dorit S. Hochbaum. *Faster Algorithms for Ratio Problems on Graphs and Hypergraphs*. ICAART 2027, to appear.

The manuscript citation, repository authorship, and component-specific licensing are distinct matters. See `CITATION.cff` for repository citation metadata.

## Publication check

Before making the repository public, confirm the copyright ownership and license of each included script, third-party component, and archived input. Add clear per-file SPDX headers (`SPDX-License-Identifier: MIT`) to independently authored 2026 source files only after verifying that they are eligible for the MIT grant; do not add them to UC Regents-licensed or third-party source files.

## IPC Version 2 update

The two new IPC sources in `experiments/ipc_v2/src/` are adapted IPC/HPF software governed by the accompanying UC Regents notices. Preserve these notices in all copies and modifications. The original V1 sources and license scope are unchanged. The V2 measurement CSVs and new orchestration/plotting scripts are supplied for reproducibility; this update does not assign a new blanket license to them or to any real-data-derived materials. See `experiments/ipc_v2/README.md` for provenance and reproduction details. Confirm publication rights for new materials before release.
