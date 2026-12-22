import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from mkga.__main__ import manage, files

class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for change in (patch.dict(os.environ, XDG_DATA_HOME=temp.name),
                       patch("shutil.which", return_value=None)):
            change.start()
            self.addCleanup(change.stop)

    def test_roundtrip(self):
        self.assertEqual(manage("status"), 1)
        for action in ("enable", "enable", "status", "disable", "disable"):
            self.assertEqual(manage(action), 0)
        self.assertFalse(any(p.exists() for p in files()))

    def test_custom_shortcut(self):
        path = list(files())[-1]
        path.parent.mkdir()
        path.write_text("custom")
        with self.assertRaises(ValueError):
            manage("enable")
        self.assertEqual(path.read_text(), "custom")
        self.assertFalse(next(iter(files())).exists())

    def test_modified_after_install(self):
        manage("enable")
        path = list(files())[-1]
        path.write_text("changed")
        with self.assertRaises(ValueError):
            manage("disable")
        self.assertTrue(all(p.exists() for p in files()))
