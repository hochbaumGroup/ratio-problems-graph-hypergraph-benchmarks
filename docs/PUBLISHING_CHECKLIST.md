# Before publishing to hochbaumGroup

1. Confirm the exact intended repository name and organizational write access.
2. Review University of California Regents IPC license and source provenance;
   preserve all existing source notices. Audit licenses for Boost, Julia excerpts,
   third-party data, and newly written benchmark scripts. Remove any material
   without redistribution permission.
3. Confirm manuscript coauthor list, authorship of software/data,
   ORCIDs, affiliations, and obtain approval to release code/data.
4. Verify all input SHA-256 records with `python3 tools/check_inputs.py`
   and the 62 regenerated instances with `python3 tools/verify_generators.py`.
5. Run automated small-instance validation and selected end-to-end tests on
   a documented Ubuntu/WSL2 machine; save exact compiler version, uname,
   CPU model, input checksums, commands, and raw logs. Do not expect identical timings.
6. Confirm each result table points to correct raw trials and exact input files;
   clearly state original Julia baseline was not timed.
7. Supply a valid approved `CITATION.cff`, version tag, and changelog.
8. Publish a GitHub Release v1.0.0 and archive it using Zenodo; cite the exact
   release DOI in the main paper, not a moving main-branch URL.
9. Provide public source download links for Walmart/Trivago and hashes;
   consider distributing derived real inputs only after checking original terms.
10. Verify a fresh-user reproduction on a clean Ubuntu system.
