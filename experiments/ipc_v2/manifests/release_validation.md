# Release preparation checks

- All 13 compiled source files match the archived SHA-256 values.
- All 13 solver binaries compile successfully with the relocated build script; 7/13 executable hashes equal the historical binaries. The remaining 6 are not claimed byte-identical; relocated paths/build context can affect executable hashes. Archived timing records are unchanged.
- All 95 instance hashes verified, including regeneration of real instances from external Cornell ZIPs using the existing preprocessor and stored seeds.
- Fresh smoke tests: one QKP and one synthetic hypergraph case, each IPC1, IPC2 and IMC, one warm-up and three timed runs (24 executions), all passed objective checks. These smoke timings are not included in reference results.
- Recomputed comparison.csv and completed_summary.csv from raw reference trials; both byte-identical to archived CSVs.
- Full 95-case measurements are inherited from the completed benchmark archive, not rerun in this release preparation.
- No live GitHub repository write was performed. Base snapshot is the archived main commit aace02faf0e8cf2d886d56646e486a88ccd7cda6. Compare with the current checkout before applying changes.
