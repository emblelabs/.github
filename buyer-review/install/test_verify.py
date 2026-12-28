"""Run from this folder with python3 -B -m unittest test_verify."""
import shutil
import tempfile
import unittest
from pathlib import Path
from verify import verify

SOURCE = Path(__file__).resolve().parents[2] / 'skills' / 'ai-agent-supplier-test'


class FileCheck(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.copy = Path(folder.name) / SOURCE.name
        shutil.copytree(SOURCE, self.copy)

    def test_known_copy(self):
        self.assertEqual(verify(self.copy), 7)

    def test_extra_script(self):
        (self.copy / 'scripts' / 'extra.py').touch()
        with self.assertRaisesRegex(ValueError, 'Unexpected file'):
            verify(self.copy)

    def test_missing_file(self):
        (self.copy / 'assets' / 'brief.md').unlink()
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            verify(self.copy)

    def test_equal_length_edit(self):
        source = self.copy / 'SKILL.md'
        source.write_bytes(b'X' + source.read_bytes()[1:])
        with self.assertRaisesRegex(ValueError, 'Content mismatch'):
            verify(self.copy)

    def test_link_to_original(self):
        source = self.copy / 'SKILL.md'
        source.unlink()
        try:
            source.symlink_to(SOURCE / 'SKILL.md')
        except OSError:
            self.skipTest('Cannot make symbolic links in this directory')
        with self.assertRaisesRegex(ValueError, 'symbolic link'):
            verify(self.copy)


if __name__ == '__main__':
    unittest.main()
