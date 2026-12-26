import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml
import ha_yamlfix as f

class FixTests(unittest.TestCase):
    def test_whitespace(self):
        old = "hello :  world  \r\n\r\n\r\nlist: [ 1 ,2 ]"
        new = f.fix(old)
        self.assertEqual(new, "---\nhello: world\n\nlist: [1, 2]\n")
        self.assertEqual(f.fingerprint(old), f.fingerprint(new))
        self.assertEqual(f.fix(new), new)

    def test_ha_tags_and_code(self):
        old = "include: !include test.yaml\npassword: !secret token\ncontent: |+\n  {% set a = [ 1,2 ] %}  \n  [[[ return {a: 2} ]]]\n\n"
        new = f.fix(old)
        self.assertEqual(new, "---\n" + old)
        self.assertEqual(f.fingerprint(old), f.fingerprint(new))

    def test_unfixed_values(self):
        old = "---\non: 012\nkey: yes\nkey: no\n"
        self.assertEqual(f.fix(old), old)

    def test_invalid_syntax(self):
        with self.assertRaises(yaml.YAMLError):
            f.fix("broken: [\n")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".yamllint").write_text("extends: default\n")
            bad = root / "bad.yaml"
            original = b"key:  value  \n"
            bad.write_bytes(original)
            ignored = root / "secrets.yaml"
            ignored.write_bytes(original)
            disabled = root / "disabled.yaml"
            disabled.write_bytes(b"# yamllint disable\nkey:  value\n")
            listing = subprocess.CompletedProcess([], 0, "bad.yaml\nsecrets.yaml\ndisabled.yaml\n", "")
            with patch.object(f.subprocess, "run", return_value=listing):
                with patch.object(sys, "argv", ["ha_yamlfix", "--root", d]):
                    self.assertEqual(f.main(), 0)
                self.assertEqual(bad.read_bytes(), original)
                with patch.object(sys, "argv", ["ha_yamlfix", "--root", d, "--apply"]):
                    self.assertEqual(f.main(), 0)
            self.assertEqual(bad.read_bytes(), b"---\nkey: value\n")
            self.assertEqual(ignored.read_bytes(), original)
            self.assertEqual(disabled.read_bytes(), b"# yamllint disable\nkey:  value\n")
            backup = list(root.glob(".ha-yamlfix-backup/*/bad.yaml"))
            self.assertEqual(len(backup), 1)
            self.assertEqual(backup[0].read_bytes(), original)

if __name__ == "__main__":
    unittest.main()
