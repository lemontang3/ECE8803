# Working together

1. Pick a GitHub issue and claim ownership; the initial split is flexible.
2. Use a focused branch (`model/...`, `layout/...`, `docs/...`) and a pull request for subsequent changes. Include the issue, what changed, and validation evidence.
3. Keep original course files in `vendor/pai_pdk/` unchanged. Add custom registered cells under `layout/`.
4. Every result must identify the generating script/notebook, parameter values, units, random seed, dependency versions, and validation performed. Commit small useful result files; exclude bulky transient runs.
5. Label each figure as analytical, behavioral, PDK circuit, electromagnetic, or measured. Never count supplied notebook outputs as team evidence.
6. Keep assumptions separate from extracted parameters. Keep planned targets separate from achieved results.
7. Update the evidence register and relevant issue when a checkpoint is met. Do not mark a task complete without its acceptance criteria.
8. No credentials or authentication exports in Git. Keep the repository private; course references remain attributed.
