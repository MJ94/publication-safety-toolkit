# Publication checks

Use Python 3 and [Gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1). Download the appropriate official executable, verify its published archive checksum, and place it on PATH or set GITLEAKS_BIN to its local executable path. Do not put that path or scanner binaries into Git.

Enable the local hook and run checks from this repository:

```sh
git config --local core.hooksPath .githooks
python3 -B scripts/test_publication.py
python3 scripts/check-publication.py
git diff --cached --check
```

The guard checks the complete index using staged bytes, including staged exclusion rules. It rejects excluded paths, symlinks, submodules, unresolved conflicts, files above 5 MiB, missing or wrong scanner versions, and scan errors. The scan uses upstream default rules, full redaction, disabled inline allow comments, archive depth 2, and an internal 60-second scan timeout. Diagnostics intentionally withhold raw scanner output.

Tests use disposable local Git repositories and randomly generated nonfunctional token-shaped strings. No real credentials are required. No dependency installation or application service is involved in the test suite.

Review code accuracy, staged contents, metadata, and privacy separately from test results. Scan all candidate history before pushing, with redacted output:

```sh
gitleaks git . --config scripts/gitleaks.toml --ignore-gitleaks-allow --redact=100 --no-banner --log-opts=--all
```

Use a focused branch and a draft PR. Public descriptions must contain only technical scope and sanitized evidence. Explicit user approval is required before merging. To undo a published change, propose a reviewed revert; do not rewrite published history.

Local hooks are bypassable and secret scanners do not detect every form of private information. Hosted CI and server-side branch protection are not configured by this export. Recommended follow-up: add stable PR checks and configure a branch rule requiring those checks and review, without force pushes or branch deletion. Verify the rule is actually active before describing it as enforced. Nothing here authorizes deployment or a merge.
