from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/demo.py'


class DemoContractTest(unittest.TestCase):
    def run_demo(self, root: Path, *args: str):
        return subprocess.run(
            [sys.executable, str(root / 'scripts/demo.py'), *args],
            cwd=root,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_verify_and_search(self):
        verified = self.run_demo(ROOT, 'verify')
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        searched = self.run_demo(ROOT, 'search', 'boundary')
        self.assertEqual(searched.returncode, 0)
        self.assertIn('[profile-boundaries]', searched.stdout)

    def test_digest_drift_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'demo'
            shutil.copytree(ROOT, copy)
            source = copy / 'evidence/sources/profile-boundaries.md'
            source.write_text(source.read_text() + '\nchanged\n')
            result = self.run_demo(copy, 'verify')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('digest drift', result.stdout)


if __name__ == '__main__':
    unittest.main()
