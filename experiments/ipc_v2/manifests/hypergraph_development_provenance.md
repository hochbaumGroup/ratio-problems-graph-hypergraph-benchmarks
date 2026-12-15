# ICAART 2027 — IPC 2.0 Phase 3: shared hypergraph engine

Development package; do not replace the public v1.0.0 reproducibility release with it. The Version 2.0 ordinary-graph engine is supplied separately in Phase 1. This is the next iteration of the Phase 2 Sel port, and supersedes that prototype for hypergraph studies.

## Implementation

The shared C program uses the archived official IPC 2.0 index-based HPF structures, live-node compaction and two-pass capacity update. It includes a buffered signed-integer reader; Sel, Hy and HGV builders; Hy's monotone decreasing sink-capacity updates; exact-integer wide-LCM Sel scaling; the legacy HGV fixed scale and rounding conventions; and the legacy Hy fractional-volume approximation. The solver reports main continuation user CPU time using getrusage. The initial seed-induced bound is retained. All original UC Regents license terms are preserved in LICENSE.md, copied unmodified from the archived Version 2.0 distribution. The adaptation is not separately released under MIT.

## Build and use

Linux/WSL, GCC, Python 3. Build with `bash build.sh`. The input format is the original whitespace-delimited hypergraph format. Options and precision settings for archived experiments:

| Experiment | Options |
|---|---|
| Synthetic Sel and seed sweep | `--network sel --accuracy 8` |
| Real Sel ADS | `--network sel --accuracy 8` |
| Walmart fractional volume | `--network sel --wide-lcm --accuracy 0` |
| Trivago Hy ADS | `--network hybrid --accuracy 6` |
| Trivago HGV ADS | `--network gadget --accuracy 2` |
| Trivago Hy fractional volume | `--network hybrid --approx --accuracy 2` |
| Trivago HGV fractional volume | `--network gadget --accuracy 2` |

Use `--dumpVertices selected.txt` to save original one-based vertex IDs. Supply the instance on stdin. `--help` lists available options. In the HGV mode the inherited 1e6 capacity scale can approximate incidence weights and penalties; in the Hy fractional approximation mode penalties are rounded at that scale. The reported solver objective for these cases is the scaled objective, not necessarily the unrounded ratio. Reevaluate selected sets using original input, as the validation script does. Wide-LCM does not provide arbitrary-precision arithmetic: overflow guards and LCM limits remain; it is not an exact rational optimality certificate. In particular exact scaling for Trivago fractional volume is not asserted. Hy/HGV accept rank >= 2. The parser assumes the benchmark format (distinct vertices per edge). No general robustness or correctness proof follows from these tests.

## Validation performed

The normal optimized build passed the following distinct solver/configuration checks:

- 42 archived Sel synthetic/seed-sweep instances; independent rational evaluation and agreement with archived objective (max absolute discrepancy 4.77e-11).
- 17 archived real Sel configurations (11 ADS and six Walmart fractional-volume wide-LCM); independent rational evaluation and agreement with archived objective (max discrepancy below 1e-15).
- 8 original Trivago Hy/HGV configurations (4 per network); independently evaluated original objectives agree with archived objectives within 3.6e-11. All eight selected-set SHA-256 hashes match all three corresponding original IPC trials. The graph counts at ADS epsilon 1/4 match the archive: 277447 nodes, Hy 917256 arcs, HGV 1516852 arcs.
- 180 deterministic small weighted random instances, with weighted denominators, both objectives, and varied seed sets, tested on all three networks (540 solver cases); all returned original-objective optima by exhaustive enumeration. The first 120 use ranks 2,4,5 with exactly representable HGV coefficients; the remaining 60 admit mixed ranks with approximate HGV coefficients. These are tests, not general guarantees.

Total 607 solver/configuration checks passed, then repeated with undefined-behavior sanitization (607/607). This is not an address-sanitizer or full memory-safety test. Earlier Phase 1 and 2 tests are separate and overlap some cases. No publication timing or peak-memory comparison was conducted; no speedup is claimed. Real inputs were recovered from original private archives, not regenerated with new seeds. The two original preprocessed TSV checksums match their stored manifests. Raw Cornell data and complete incidence lists are NOT included in this package.

### Repeat checks

`python3 check_sel.py /path/to/benchmark-repository ./IPC-Hypergraph-v2 validation/sel_regression.csv`

`python3 validate_phase3.py ./IPC-Hypergraph-v2 /path/to/Huang_Walmart_Trivago_Real_Replication /path/to/Trivago_2x2_extracted validation`

The second script requires the original real-data archive (preprocessed TSVs, seed files, manifests, summary, and preprocess_real.py) and original Trivago 2x2 archive (instances and summary). It writes generated instances into the real archive's working directory; use a disposable copy. These were previously archived as `Huang_Walmart_Trivago_Real_Data_Reproducibility.zip` and `Trivago_Hybrid_vs_HuangGadget_2x2_IPC_and_Iterative.zip`. The CSVs under validation/ and validation_ubsan/ are actual results; they contain hashes, not the real inputs. To build the UBSan variant: `gcc -O1 -g -std=gnu11 -Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all IPC-Hypergraph-v2.c -lm -o IPC-Hypergraph-v2-ubsan`.

## Next phase

Integrate Phase 1 and Phase 3 with the original build and measurement scripts in a separate development tree. Preserve the original tagged release. Measure IPC 1.0, IPC 2.0 and unchanged comparator binaries on the same machine, with the same input and flags, repeated timings and peak RSS. Only after validating these new records should the experimental tables/figures or paper claims change.
