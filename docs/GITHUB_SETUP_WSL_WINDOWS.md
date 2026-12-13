# Publish under hochbaumGroup (after permissions review)

**Candidate new repository name:** `ratio-problems-graph-hypergraph-benchmarks`.
Do not confuse this with the existing
`hochbaumGroup/Incremental-parametric-hpf-for-densest-subgraph` IPC solver.
The repository has **not** been created by this package.

## Website and GitHub Desktop route (Windows)

1. Ask a `hochbaumGroup` organization administrator for repository creation and write privileges if you do not have them.
2. Sign in to GitHub, open https://github.com/hochbaumGroup, select **Repositories**, then **New**. Choose `hochbaumGroup` as owner and `ratio-problems-graph-hypergraph-benchmarks` as name. Start **Private** until permissions are cleared.
3. Extract the supplied `hochbaumGroup_ratio_benchmarks_repo_starter.zip` on Windows. Make sure `README.md`, `experiments/`, `manifests/`, `docs/`, and `tools/` are at the repository root, not inside another unnecessary directory.
4. In GitHub Desktop, create or add a repository at that extracted local folder, then publish/sync it to the newly created GitHub repository under the organization. If the remote was pre-created, follow the GitHub Desktop option to clone it first and copy these root files into the clone.
5. Verify the remote files and `docs/VALIDATION_REPORT.md` in the browser. Review/approve all license notices and contributor names before changing visibility to **Public**.
6. Add a valid approved `CITATION.cff`, release tag `v1.0.0`, and changelog; enable Zenodo's GitHub integration and issue a permanent DOI for the tagged release.
7. Include that **version-specific DOI** and the repository URL in the paper's Data and Code Availability section.

## Command-line route (WSL Ubuntu, if you prefer)

After creating an empty remote repository in the organization, navigate to the
extracted starter folder and run:

```bash
git init -b main
git add .
git commit -m "Initial research benchmark and reproducibility release"
git remote add origin https://github.com/hochbaumGroup/ratio-problems-graph-hypergraph-benchmarks.git
git push -u origin main
```

GitHub credentials are handled via your credential manager or browser sign-in,
not by typing an ordinary account password at a Git prompt. Do not run these
commands until the ownership and release permissions have been approved.

## Important distinction

The data inputs and scripts are included, but timings on a different machine
may vary. Original reference logs live in `reference_results/`; new runs go
to `results/`. Cornell real-data ZIPs must be retrieved separately from their
original publisher. Never substitute older synthetic fixtures for the actual
Walmart/Trivago inputs.
