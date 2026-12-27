import json
import tempfile
import unittest
from pathlib import Path
from audit_config import Audit

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_graph_and_findings(self):
        self.put("configuration.yaml", """
lovelace:
  dashboards:
    test-ui:
      filename: ui/dashboard.yaml
automation: !include_dir_merge_list automations/
sensor: !include absent.yaml
password: !secret missing
""")
        self.put("fake_secrets.yaml", "present: TEST_SECRET_VALUE\n")
        self.put("ui/dashboard.yaml", "cards: !include /config/ui/cards/card.yaml\n")
        self.put("ui/cards/card.yaml", """
type: markdown
content: |
  {% for s in states %}{{ s.state }}{% endfor %}
  {% from 'helpers.jinja' import helper %}
""")
        self.put("ui/cards/orphan.yaml", "type: markdown\ncontent: Orphan\n")
        self.put("ui/other.yaml", "cards: !include cards/other.yaml\n")
        self.put("ui/cards/other.yaml", "type: markdown\ncontent: Other\n")
        self.put("custom_templates/helpers.jinja", "{% macro helper() %}OK{% endmacro %}")
        self.put("automations/a.yaml", "- id: same\n  triggers: []\n  actions: []\n")
        self.put("automations/sub/b.yaml", "- id: same\n  trigger: []\n  action: []\n")
        self.put("custom_components/vendor/bad.yaml", "broken: [")
        self.put("secrets.yaml", "real: SECRET_DO_NOT_PRINT")
        self.put("templates/bad.yaml", "content: '{{ bad( }}'\n")
        self.put("templates/ha.yaml", "content: '{{ states | selectattr(\"state\", \"eq\", \"on\") | list }}'\n")
        self.put("templates/alias.yaml", "root: &anchor {self: *anchor}\n")
        audit = Audit(self.root, ["ui/other.yaml"]).run()
        groups = {}
        for item in audit.findings:
            groups.setdefault(item.category, []).append(item)
        self.assertEqual([f.file for f in groups["UI reachability candidate"]], ["ui/cards/orphan.yaml"])
        self.assertEqual(len(groups["Duplicate automation ID"]), 2)
        self.assertEqual(len(groups["Missing include"]), 1)
        self.assertEqual(len(groups["Missing fake secret"]), 1)
        self.assertEqual(len(groups["Jinja syntax"]), 1)
        self.assertNotIn("Missing Jinja import", groups)
        self.assertNotIn("YAML parse", groups)
        self.assertEqual(audit.stats["reachable_ui_yaml"], 4)
        self.assertGreaterEqual(len(groups["Performance review"]), 2)
        out = self.root / "report"
        audit.report(out)
        report = (out / "report.json").read_text()
        self.assertNotIn("TEST_SECRET_VALUE", report)
        self.assertNotIn("SECRET_DO_NOT_PRINT", report)
        self.assertIn("findings", json.loads(report))

    def test_invalid_and_nested_paths(self):
        self.put("configuration.yaml", """
sensor: !include nested/top.yaml
other: !include /not-config/file.yaml
""")
        self.put("nested/top.yaml", "x: !include inner.yaml\ny: !include missing.yaml\n")
        self.put("nested/inner.yaml", "x: 1\n")
        self.put("custom_templates/bad.jinja", "{% include 'missing.jinja' %}")
        self.put("bad.yaml", "foo: [\n")
        audit = Audit(self.root, []).run()
        categories = {f.category for f in audit.findings}
        self.assertTrue({"YAML parse", "Missing include", "Unresolved reference",
                         "Missing Jinja import", "Fake secrets"} <= categories)
        self.assertIn(Path("nested/inner.yaml"), audit.edges[Path("nested/top.yaml")])

if __name__ == "__main__":
    unittest.main()
