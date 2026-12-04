# Maintaining a separate fictional demo

1. Keep this as an independent repository. Do not fork, merge, cherry-pick, mirror, or synchronize an internal project into it. Internal changes are never synced automatically.
2. Develop only against invented inputs. Do not use real records, transformed records, internal templates, private fixtures, configuration, or build artifacts.
3. Update `public-files.txt` deliberately. It is the exact publication inventory, including synthetic binaries. Stage those paths explicitly, then inspect the staged diff and Git history; `.gitignore` alone does not remove existing history.
4. When the invented model changes, update `expected.json` by independent arithmetic, then code, tests, UI, documentation, and the sample generator. Regenerate and inspect the XLSX ZIP contents and metadata.
5. Keep `VERSION`, `reporting_demo/__init__.py`, `package.json`, lockfile, UI, and README coherent. Pin dependencies; recheck their public registry provenance and upstream notices when upgrading.
6. Run the documented checks in a clean checkout. Manually exercise valid upload, invalid upload, grouping, warnings, and export. Inspect optional build output; do not commit it or runtime files.
7. Review every planned public file, image, archive, dependency URL, commit author, and commit message. Keep private comparison notes and search patterns outside the repository. An optional external private pattern file can be passed to the local audit without publishing its content.
8. If confidential material enters Git objects or artifacts, rebuild fresh history or remove it from every publishable ref/object/artifact before review. A later deletion commit is insufficient.
9. Confirm publication rights and review the exact final version before making it public. Do not automatically enable hosting, create releases, post to LinkedIn, or add an open-source license.

The local audit is a useful guardrail, not a guarantee or an audit of other repositories, previously shared material, package supply chains, or the user's computer.
