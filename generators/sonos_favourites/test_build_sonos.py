"""Offline generator tests. Optional Jinja tests use a small HA-like simulation."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
import yaml
import build_sonos as b

CFG = b.read_mapping(b.HERE / "settings.yaml")
STATE = json.loads((b.HERE / "favourites_snapshot.json").read_text())


class GeneratorTests(unittest.TestCase):
    def test_original_object_ids(self):
        rows = b.get_favourites(STATE, CFG)
        self.assertEqual(len(rows), 31)
        self.assertEqual(sum(r[1].startswith("SQ:") for r in rows), 1)
        for name, _, key in rows:
            self.assertEqual(key, b.slug(name))
        self.assertIn(("92.9", "FV:2/134", "92_9"), rows)
        self.assertIn(("Tamworth's 88.9FM", "FV:2/61", "tamworth_s_88_9fm"), rows)

    def test_reject_invalid(self):
        for state in (
            {"state": "unavailable", "attributes": STATE["attributes"]},
            {"state": "0", "attributes": {"items": {}}},
            {"state": "2", "attributes": {"items": {"FV:1": "A", "FV:2": "A"}}},
            {"state": "2", "attributes": {"items": {"FV:1": "A B", "FV:2": "A-B"}}},
            {"state": "1", "attributes": {"items": {"FV:1": "{{ foo }}"}}},
            {"state": "1", "attributes": {"items": {"OTHER:1": "Radio"}}},
        ):
            with self.subTest(state=state), self.assertRaises(ValueError):
                b.get_favourites(state, CFG)

    def test_yaml_and_legacy_logo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / b.LOGOS
            path.parent.mkdir(parents=True)
            path.write_text("92.9: /local/radioicons/custom_92_9.png\nCustom old station: /local/radioicons/custom.png\n")
            files, _, checked = b.generate(CFG, b.get_favourites(STATE, CFG), root)
            self.assertFalse(checked)
            self.assertEqual(len(files), 64)
            parsed = {p: yaml.safe_load(v) for p, v in files.items()}
            self.assertEqual(parsed[b.LOGOS]["92.9"], "/local/radioicons/custom_92_9.png")
            self.assertIn("Custom old station", parsed[b.LOGOS])
            self.assertEqual(parsed[b.LOGOS]["Radio Hauraki"], "/local/radioicons/radio_hauraki_99_0_rock_music.png")
            for filename, obj in parsed.items():
                if filename.parent == b.AUTOMATION_DIR:
                    self.assertTrue(obj["triggers"][0]["local_only"])
                    self.assertEqual(obj["actions"][0]["action"], "script.sonos_play_favourite")
                if filename.parent == b.SCRIPT_DIR:
                    self.assertEqual(obj["sequence"][0]["action"], "script.sonos_play_favourite")

    def test_cli_dry_run_install_repeat_backup_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "config"
            root.mkdir()
            backup = Path(tmp) / "backups"
            command = [sys.executable, str(b.HERE / "build_sonos.py"), "--config-root", str(root),
                       "--snapshot", str(b.HERE / "favourites_snapshot.json"), "--backup-dir", str(backup)]
            def run(*args):
                return subprocess.check_output(command + list(args), text=True)
            self.assertIn("Dry run only", run())
            self.assertEqual(list(root.iterdir()), [])
            self.assertIn("Installed", run("--install"))
            self.assertEqual(len(list(root.rglob("*.yaml"))), 64)
            self.assertIn("changed: 0", run())
            changed = root / b.CORE
            changed.write_text("old: true\n")
            stale = root / b.SCRIPT_DIR / "stale.yaml"
            stale.write_text("alias: Stale\n")
            output = run("--install")
            self.assertIn("REVIEW stale/unmanaged", output)
            self.assertTrue(stale.exists())
            self.assertEqual(next(backup.rglob(b.CORE.name)).read_text(), "old: true\n")
            self.assertIn("changed: 0", run())

    def test_optional_wrappers(self):
        cfg = dict(CFG, generate_scripts=False, generate_webhooks=False)
        with tempfile.TemporaryDirectory() as tmp:
            files, _, _ = b.generate(cfg, b.get_favourites(STATE, cfg), Path(tmp))
            self.assertEqual(set(files), {b.CORE,b.LOGOS})


try:
    from jinja2.nativetypes import NativeEnvironment
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    class NativeSandbox(ImmutableSandboxedEnvironment, NativeEnvironment):
        pass
except ImportError:
    NativeSandbox = None


@unittest.skipIf(NativeSandbox is None, "Jinja2 is optional for local template checks")
class PlaybackTemplateTests(unittest.TestCase):
    def simulate(self, inputs=None, items=None, unavailable=()):
        env = NativeSandbox()
        env.globals["has_value"] = lambda entity: entity not in unavailable
        env.globals["state_attr"] = lambda entity, key: (
            (STATE["attributes"]["items"] if items is None else items) if key == "items" else 255)
        def ha_float(value, default=None):
            try:
                return float(value)
            except (ValueError, TypeError):
                return default
        env.filters["float"] = ha_float
        context = dict(inputs or {})
        actions = []
        def render(value):
            return env.from_string(value).render(context) if isinstance(value, str) and ("{{" in value or "{%" in value) else value
        def run(seq):
            for step in seq:
                if "variables" in step:
                    context.update({k:render(v) for k,v in step["variables"].items()})
                elif "if" in step:
                    if all(render(c["value_template"]) for c in step["if"]):
                        if not run(step["then"]):
                            return False
                elif "stop" in step:
                    return False
                elif "action" in step:
                    actions.append((step["action"], {k:render(v) for k,v in step["data"].items()},
                                    render(step["target"]["entity_id"])))
            return True
        return run(b.core_script(CFG)["sequence"]), actions

    def test_play_and_playlist(self):
        ok, actions = self.simulate({"favourite": "92.9"})
        self.assertTrue(ok)
        self.assertEqual(actions[0], ("media_player.play_media",
                                     {"media_content_type": "favorite_item_id","media_content_id": "FV:2/134"},
                                     "media_player.office_sonos"))
        self.assertEqual(actions[1][0], "input_text.set_value")
        ok, actions = self.simulate({"favourite": "Test","player": "media_player.bedroom_symfonisk", "volume": 0.12})
        self.assertTrue(ok)
        self.assertEqual([a[0] for a in actions], ["media_player.volume_set", "media_player.play_media"])
        self.assertEqual(actions[1][1], {"media_content_type":"playlist","media_content_id":"Test"})

    def test_reject_inputs_before_actions(self):
        for inputs, items, unavailable in (
            ({},None,()),
            ({"favourite":"Missing"},None,()),
            ({"favourite":"92.9","volume":5},None,()),
            ({"favourite":"92.9","volume":"bad"},None,()),
            ({"favourite":"92.9","player":"media_player.not_sonos"},None,()),
            ({"favourite":"92.9"},None,("sensor.sonos_favorites",)),
            ({"favourite":"92.9"}, {"FV:1":"92.9","FV:2":"92.9"}, ()),
        ):
            with self.subTest(inputs=inputs,items=items,unavailable=unavailable):
                self.assertEqual(self.simulate(inputs,items,unavailable),(False,[]))

    def test_id_change(self):
        ok, actions = self.simulate({"favourite":"ABC News"}, {"FV:2/999":"ABC News"})
        self.assertTrue(ok)
        self.assertEqual(actions[0][1]["media_content_id"],"FV:2/999")


if __name__ == "__main__":
    unittest.main()
