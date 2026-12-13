# Validation performed during package assembly

The package was checked on a Linux build environment using the original
`build.sh` files (GNU C/C++ compilers, Boost Graph Library) and each
source experiment's exhaustive-enumeration validation script.

| Family | Source validation | Outcome |
|---|---|---|
| Anchored graphs | `python3 validate_small.py` | PASS: 230 small instances, 460 solver comparisons; maximum reported error 9.090909090847532e-06 |
| QKP | `python3 validate.py` | PASS: 180 small instances; baseline max error 3.38e-14; IPC printed density max error 9.23e-06 |
| Synthetic hypergraphs | `python3 validate.py` | PASS: 260 small instances; IPC max error 3.33333360913457e-11; baseline max error 3.375077994860476e-14 |
| Input integrity | `python3 tools/check_inputs.py` | PASS: 74 of 74 SHA-256 values |
| Re-generation | `python3 tools/verify_generators.py` | PASS: 62 byte-identical reproductions |

These results do not imply the original Julia implementation was executed,
and do not replace per-instance numerical certificates on large cases.
Benchmark timing runs were **not** repeated during this packaging audit.
Compiler outputs/binaries are not included in the public-release starter.
