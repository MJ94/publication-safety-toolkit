# Open-Model ChatGPT Clone — publication tooling

This repository contains a reviewed, standalone subset of publication-safety tooling: a staged-content guard, synthetic regression tests, and a Git hook. It is not a complete application distribution, and it does not deploy or modify a running application.

The guard checks the staged snapshot for excluded paths, unsafe Git modes, oversized files, and secret-scanner findings. It requires Python 3 and Gitleaks 8.30.1. See [publication checks](docs/publication.md) for setup, validation, and limitations.

Only the explicitly reviewed source files are included. Application code, historical reports, runtime data, and operational records are outside this export.
