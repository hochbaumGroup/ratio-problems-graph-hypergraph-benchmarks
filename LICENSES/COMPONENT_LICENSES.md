# Component licenses and scope (working review, December 2026)

This is a **mixed-license** research reproduction repository. The MIT License adopted
by Dorit S. Hochbaum for her original 2026 contributions is not a repository-wide
relicensing of code or data created by other parties. The exact scope of new
contributions remains subject to confirming copyright ownership.

| Files/components | Rights and intended treatment |
| --- | --- |
| `experiments/**/src/IPC*.c` and original IPC C source within `experiments/qkp/` | Original IPC/HPF code and adapted derivatives; **2024 UC Regents license**; preserve the complete existing notices and do not replace with MIT. |
| `experiments/real/src/REFERENCE_*.jl` | Upstream Julia reference excerpts; **2023 Yufan Huang MIT**; preserve upstream source attribution and `experiments/real/src/JULIA_LICENSE.txt`. Verify exact upstream source provenance. |
| The seven `INC-*.cpp` comparison sources that explicitly say `CC0 1.0` | **Existing CC0 1.0 notices**; retain their declared terms; do not silently relabel as MIT. See `manifests/license_audit_310_files.csv` for paths. |
| Three independent `INC-*.cpp` real-data comparison implementations without explicit CC0 notices | **MIT 2026 candidate** only after verifying authorship/derivation; not automatically covered merely because they are in the repository. |
| New Python drivers, build scripts, generators, validation scripts, and reports | **MIT 2026 candidates** to the extent originally authored and copyrighted by Dorit S. Hochbaum. Preserve attribution to independent contributors if any. |
| **76 identified original synthetic files** in `manifests/cc_by_4_0_synthetic_data.csv` (15 anchored, 18 hypergraphs including fixtures, 28 seed-sweep inputs, 13 QKP inputs (five generated and eight fixed), and two seed-sweep supporting files) | **CC BY 4.0**, copyright © 2026 Dorit S. Hochbaum. See `LICENSES/CC_BY_4_0_SYNTHETIC_DATA.md`. Only the exact whitelist is covered. |
| Eight older pre-existing QKP inputs in `experiments/qkp/instances/` | Fixed synthetic inputs from the October 2026 study; **CC BY 4.0** authorization received December 14, 2026, to the extent of the licensor’s rights. Original generator and seeds unavailable. |
| `experiments/real/real/` seed lists and metadata | Derived in relation to Cornell Walmart Trips / Trivago Clicks datasets. Keep original raw input archives external. Review upstream providers' terms before licensing or redistributing derived records. |
| Archived logs, metrics, charts and supporting manuscript | Confirm provenance and rights separately, especially references or publisher-protected material. Software MIT alone does not settle data/publication permissions. |

New contributions may cite `LICENSES/MIT_2026_Benchmark_LICENSE.txt`, and original
source notices must be left intact. In a mixed-license repository, GitHub may
not display one license badge that captures these distinctions. `NOTICE.md`
should link here.

## Before switching to Public

1. Identify authorship and permitted licensing for the original 2026 source files.
2. Keep the UC Regents and third-party MIT notices in place, and leave CC0-marked
   comparison sources under their declared terms unless specifically reviewed.
3. CC BY 4.0 has been selected for the 76 original synthetic files on the explicit whitelist; evaluate results and other inputs separately.
4. The eight fixed QKP inputs are now included in the authorized CC BY 4.0 whitelist.
5. Check Cornell source-dataset conditions; the raw ZIPs are not bundled.
6. The downloaded 342-file snapshot was inspected; verify the final commit after installing this update. The 310-file audit remains a historical snapshot.

This is a technical/provenance audit, not legal clearance or a determination of
institutional ownership.
