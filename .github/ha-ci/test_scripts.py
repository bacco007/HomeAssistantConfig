import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent

class ScriptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "bin").mkdir()
        (self.root / "esphome").mkdir()
        (self.root / "esphome/secrets_fake.yaml").write_text("wifi: dummy\n")
        self.env = dict(os.environ, PATH=str(self.root / "bin") + os.pathsep + os.environ["PATH"],
                        GITHUB_STEP_SUMMARY=str(self.root / "summary.md"))
        self.stub("esphome", 'printf "%s\\n" "$2" >> calls.txt\n[[ "$2" != *bad.yaml ]]\n')
        self.stub("docker", 'printf "%s\\n" "$*" >> docker.txt\n')

    def stub(self, name, body):
        p = self.root / "bin" / name
        p.write_text("#!/usr/bin/env bash\n" + body)
        p.chmod(0o755)

    def run_script(self, name, *args):
        return subprocess.run(["bash", str(SCRIPTS / name), *args], cwd=self.root,
                              env=self.env, capture_output=True, text=True)

    def test_esphome_checks_all_and_reports_failures(self):
        for filename in ("good.yaml", "bad.yaml", "other device.yaml"):
            (self.root / "esphome" / filename).write_text("test: 1")
        p = self.run_script("check-esphome.sh")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(set((self.root / "calls.txt").read_text().splitlines()),
                         {"esphome/good.yaml", "esphome/bad.yaml", "esphome/other device.yaml"})
        self.assertIn("| Passed | 2 |", (self.root / "summary.md").read_text())

    def test_empty_esphome_fails(self):
        p = self.run_script("check-esphome.sh")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("No ESPHome configurations validated", p.stdout)

    def test_existing_secrets_preserved(self):
        target = self.root / "esphome/secrets.yaml"
        target.write_text("private: placeholder")
        self.assertNotEqual(self.run_script("check-esphome.sh").returncode, 0)
        self.assertEqual(target.read_text(), "private: placeholder")

    def test_ha_version_and_config_mount(self):
        (self.root / ".HA_VERSION").write_text("2026.12.3\n")
        (self.root / "configuration.yaml").write_text("default_config:")
        (self.root / "fake_secrets.yaml").write_text("fake: dummy")
        result = self.run_script("check-ha.sh", "installed")
        self.assertEqual(result.returncode, 0, result.stderr)
        commands = (self.root / "docker.txt").read_text()
        self.assertIn("home-assistant:2026.12.3", commands)
        self.assertIn(f"{self.root}:/config", commands)
        self.assertIn("--script check_config", commands)
        self.assertNotEqual(self.run_script("check-ha.sh", "stable").returncode, 0)

if __name__ == "__main__":
    unittest.main()
