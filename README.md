# Publication Safety Toolkit

Review what Git will publish—not just what is currently on disk.

This standalone tooling subset of Open-Model ChatGPT Clone checks the complete staged snapshot before a commit. It helps catch accidentally included runtime files, unsafe Git entries, oversized files, and supported secret patterns. It does not contain or deploy the full application.

## What it checks

| Boundary | Behavior |
| --- | --- |
| Staged contents | Scans the bytes in Git's index, even when the working copy differs |
| Excluded files | Rejects files excluded by the staged ignore rules |
| Git modes | Rejects symlinks, submodules, and unresolved conflicts |
| File size | Rejects individual files larger than 5 MiB |
| Secret scanning | Requires the reviewed Gitleaks 8.30.1 executable and fails closed on errors or findings |
| Hung scanners | Limits version lookup to 10 seconds and the scan process to 75 seconds |
| Diagnostics | Withholds raw scanner output to reduce accidental disclosure |

## Quick start

Prerequisites: Git, Python 3.13, and [Gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1). Obtain the executable for your platform from the official release and verify its published checksum. Put it on PATH, or set `GITLEAKS_BIN` locally to its executable path.

```sh
git clone https://github.com/MJ94/publication-safety-toolkit.git
cd publication-safety-toolkit
git config --local core.hooksPath .githooks
python3 -B scripts/test_publication.py
python3 scripts/check-publication.py
```

The test suite uses disposable repositories, fictional content, and nonfunctional token-shaped strings. It needs no application service or Python package installation. Local validation on macOS with Python 3.13 passed all 10 tests; the workflow also defines Linux validation on GitHub Actions. Consult the actual run result before assuming a revision passes CI.

## How it works

```text
Git index → temporary staged snapshot → exclusion and size checks
          → pinned scanner with deadlines → PASS or blocked commit
```

The hook invokes the same guard used by CI. Scanner failures and timeouts block publication; tests cover both differing staged/working-copy contents and actual subprocess timeouts.

```text
.githooks/pre-commit         Local commit entry point
.github/workflows/          Reproducible PR and branch checks
scripts/check-publication.py
scripts/test_publication.py
scripts/gitleaks.toml       Upstream default scanner rules
docs/publication.md         Validation, review, and recovery guide
```

## Scope and limitations

This is a reviewed tooling export, not a complete application distribution. Application code, historical reports, runtime data, and operational records are outside its scope.

Local hooks can be bypassed. Secret scanners do not identify every kind of sensitive information, and a passing scan is not a substitute for manual privacy and code review. Binary content may require separate inspection. Server-side branch protection must be configured and verified independently; this repository does not claim it is enforced. Every merge requires the owner's explicit approval.

See [publication checks](docs/publication.md) for exact commands and recovery guidance. Keep public contributions limited to technical details and synthetic reproducers; never include private task metadata, personal data, credentials, or raw operational logs.
