"""Synthetic success, failure, and staged-content security checks."""
import os
from pathlib import Path
import secrets
import shutil
import string
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1]


class Publication(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='publication-test-')
        self.root = Path(self.tmp.name)
        (self.root / 'scripts').mkdir()
        for name in ('check-publication.py', 'gitleaks.toml'):
            shutil.copyfile(SOURCE / 'scripts' / name, self.root / 'scripts' / name)
        (self.root / '.gitignore').write_text('.env\n*.db\n')
        self.git('init', '--quiet')
        self.git('add', '--all')

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.root, capture_output=True, check=True)

    def guard(self, expected, env=None):
        result = subprocess.run(['python3', 'scripts/check-publication.py'], cwd=self.root,
                                env=env, capture_output=True)
        self.assertEqual(result.returncode, expected, 'Guard returned unexpected status (output withheld).')

    @staticmethod
    def fake_secret():
        return 'ghp_' + ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36))

    def test_clean_index_passes(self):
        self.guard(0)

    def test_secret_blocks(self):
        (self.root / 'sample.txt').write_text(self.fake_secret())
        self.git('add', 'sample.txt')
        self.guard(1)

    def test_force_added_private_path_blocks(self):
        (self.root / '.env').write_text('SYNTHETIC=not-private\n')
        self.git('add', '-f', '.env')
        self.guard(1)

    def test_symlink_blocks(self):
        (self.root / 'linked').symlink_to('scripts/gitleaks.toml')
        self.git('add', 'linked')
        self.guard(1)

    def test_missing_scanner_blocks(self):
        env = dict(os.environ, GITLEAKS_BIN=str(self.root / 'not-installed'))
        self.guard(1, env)

    def test_oversize_blocks(self):
        (self.root / 'large.txt').write_bytes(b'x' * (5 * 1024 * 1024 + 1))
        self.git('add', 'large.txt')
        self.guard(1)

    def test_scans_staged_secret_even_if_working_copy_is_clean(self):
        p = self.root / 'sample.txt'
        p.write_text(self.fake_secret())
        self.git('add', 'sample.txt')
        p.write_text('safe working copy')
        self.guard(1)

    def test_ignores_unstaged_secret_when_staged_copy_is_clean(self):
        p = self.root / 'sample.txt'
        p.write_text('safe staged content')
        self.git('add', 'sample.txt')
        p.write_text(self.fake_secret())
        self.guard(0)


if __name__ == '__main__':
    unittest.main()
