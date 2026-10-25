"""Compile/run standalone E4 target invalidation; NOT Unity or phone testing."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'native' / 'team_sensor_freshness_e4.c'
HARNESS = HERE / 'test_team_sensor_invalidation_e4.c'


class TestE4TargetInvalidation(unittest.TestCase):
    def test_owner_invalidation_host_contract(self):
        cc = shutil.which('cc')
        if not cc:
            self.skipTest('C compiler unavailable')
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td) / 'test-e4-invalidation'
            subprocess.run(
                [cc, '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror',
                 '-pedantic', str(SOURCE), str(HARNESS), '-o', str(exe)],
                check=True, capture_output=True, text=True,
            )
            result = subprocess.run([str(exe)], check=True,
                                    capture_output=True, text=True)
            self.assertIn('PASS (host contract only)', result.stdout)


if __name__ == '__main__':
    unittest.main()
