"""Tests for the exact files installed by a skill ZIP."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('package_skill', ROOT / 'scripts/package_skill.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class Distribution(unittest.TestCase):
    def test_complete_zip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'page-for-page.zip'
            digest = package.build(path)
            self.assertEqual(package.build(path), digest)
            self.assertEqual(path.with_suffix('.zip.sha256').read_text().strip(),
                             digest + '  page-for-page.zip')
            with zipfile.ZipFile(path) as z:
                z.extractall(folder)
            skill = Path(folder) / 'page-for-page'
            self.assertEqual((skill / 'LICENSE').read_bytes(), (ROOT / 'LICENSE').read_bytes())
            self.assertEqual((skill / 'LICENSE').read_bytes(), (package.SOURCE / 'LICENSE').read_bytes())
            expected = set()
            for f in package.SOURCE.rglob('*'):
                if f.is_file() and f.suffix in {'.js', '.py', '.css', '.md'}:
                    rel = f.relative_to(package.SOURCE)
                    self.assertEqual((skill / rel).read_bytes(), f.read_bytes())
                    expected.add(rel)
            self.assertEqual({p.relative_to(skill) for p in skill.rglob('*') if p.is_file()},
                             expected | {Path('LICENSE')})
