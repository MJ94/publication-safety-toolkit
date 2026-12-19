#!/usr/bin/env python3
"""Fail closed on unsafe staged imports; never print matched secret contents."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SCANNER_VERSION_TIMEOUT = 10
SCANNER_SCAN_TIMEOUT = 75


def git(*args, **kwargs):
    return subprocess.run(['git', *args], check=True, capture_output=True, **kwargs)


def main():
    root = Path(git('rev-parse', '--show-toplevel').stdout.decode().strip())
    os.chdir(root)
    scanner = os.environ.get('GITLEAKS_BIN') or shutil.which('gitleaks')
    if not scanner:
        raise ValueError('Gitleaks 8.30.1 is required; install it or set GITLEAKS_BIN.')
    scanner = str(Path(scanner).resolve())
    version = subprocess.run([scanner, 'version'], check=True, capture_output=True, text=True,
                             timeout=SCANNER_VERSION_TIMEOUT)
    if version.stdout.strip() != '8.30.1':
        raise ValueError('This guard requires the reviewed Gitleaks version 8.30.1.')
    entries = git('ls-files', '--stage', '-z').stdout.split(b'\0')
    paths = []
    for entry in filter(None, entries):
        metadata, name = entry.split(b'\t', 1)
        mode, _, stage = metadata.split()
        if mode not in (b'100644', b'100755') or stage != b'0':
            raise ValueError('Index includes symlinks, submodules, or unresolved conflicts.')
        paths.append(name)
    if not paths:
        raise ValueError('Empty index; no publication contents were verified.')
    with tempfile.TemporaryDirectory(prefix='publication-check-') as tmp:
        snapshot = Path(tmp)
        git('checkout-index', '--all', '--prefix=' + str(snapshot) + '/')
        gitdir = git('rev-parse', '--absolute-git-dir').stdout.decode().strip()
        ignored = subprocess.run(
            ['git', '--git-dir=' + gitdir, '--work-tree=' + str(snapshot),
             '-c', 'core.excludesFile=/dev/null', 'check-ignore', '--no-index', '-z', '--stdin'],
            input=b'\0'.join(paths) + b'\0', capture_output=True)
        if ignored.returncode not in (0, 1):
            raise ValueError('Could not verify staged exclusion rules.')
        if ignored.stdout:
            raise ValueError('Index contains paths excluded by the staged .gitignore.')
        for name in paths:
            path = snapshot / os.fsdecode(name)
            if path.stat().st_size > 5 * 1024 * 1024:
                raise ValueError('Index includes a file over the reviewed 5 MiB limit.')
        result = subprocess.run(
            [scanner, 'dir', str(snapshot), '--config', str(snapshot / 'scripts/gitleaks.toml'),
             '--ignore-gitleaks-allow', '--redact=100', '--no-banner',
             '--max-archive-depth=2', '--timeout=60'], capture_output=True,
            timeout=SCANNER_SCAN_TIMEOUT)
        if result.returncode:
            raise ValueError('Secret scan failed or reported findings; review locally with redaction.')
    print(f'Publication guard PASS: {len(paths)} staged files; Gitleaks 8.30.1; no findings.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError):
        # Do not echo exception output: a scanner/Git diagnostic may contain private data.
        print('Publication guard BLOCKED: verify scanner availability, index modes, staged exclusions, '
              '5 MiB size limit, and redacted secret-scan results. No commit permitted.', file=sys.stderr)
        sys.exit(1)
