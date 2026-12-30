"""Mutation tests use in-memory documents, never edit a checkout."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rules as c

ROOT = c.HERE.parents[1]


def findings(rel, transform):
    original = c.read
    changed = transform(original(ROOT, rel))
    result = []

    def load(root, path):
        return changed if path == rel else original(root, path)

    with patch.object(c, "read", load), patch.object(c, "inspect_parameters"):
        c.audit(ROOT, lambda group, path, line, msg, *args: result.append(msg.split()[0]))
    return result


class RuleTests(unittest.TestCase):
    def test_report(self):
        self.assertIn("REPORT-001", findings(c.AGENTS, lambda s: s.replace("### Ergebnis", "### Result")))

    def test_blocks(self):
        self.assertIn("BLOCK-001", findings(c.AGENTS, lambda s: s.replace("BEGIN MANAGED: common", "BEGIN MANAGED: release")))
        self.assertIn("BLOCK-002", findings(c.AGENTS, lambda s: s.replace("## Sprache und Git", "## Git")))

    def test_obligations(self):
        self.assertIn("COMMON-GIT-001", findings(c.AGENTS, lambda s: s.replace("Keine privaten Dateien mitstagen.", "")))
        self.assertIn("CHANGELOG-001", findings(c.AGENTS, lambda s: s + "\nKein neues Changelog erstellen."))
        if "BEGIN MANAGED: fs25" in c.read(ROOT, c.AGENTS):
            self.assertIn("FS25-TEST-002", findings(c.AGENTS, lambda s: s.replace("auch bei fehlerfreiem Ablauf", "nur bei Bedarf")))

    def test_duplicates(self):
        line = "\n- Check every input and the actual program version before modifying the archived configuration."
        self.assertIn("DUP-001", findings(c.AGENTS, lambda s: s + line * 2))
        self.assertIn("DUP-002", findings(c.AGENTS, lambda s: s + line * 2 + " Today"))

    def test_catalogs(self):
        for name in ("SkillCatalog", "RuleCatalog"):
            self.assertIn("CAT-001", findings(c.BASE + name + ".json", lambda s: s + " "))
        self.assertIn("MD-001", findings(c.GUIDE, lambda s: s + "extra"))

    def test_links(self):
        self.assertIn("MD-002", findings(c.AGENTS, lambda s: s + "\n[absent](missing-test-file.md)"))
        self.assertIn("REF-001", findings(c.AGENTS, lambda s: s + "\nfs25-missing-example"))
        self.assertTrue(c.cycle({"x": {"y"}, "y": {"x"}}))
        self.assertFalse(c.cycle({"x": {"y"}, "z": {"y"}}))

    def test_frontmatter(self):
        valid = "---\nname: sample\ndescription: Real text\n---\nBody"
        self.assertEqual(c.metadata(valid)["name"], "sample")
        for invalid in ("name: sample", "description: [", "description: a: b", "description: "):
            self.assertFalse(c.metadata(valid.replace("description: Real text", invalid)))
        skills = json.loads(c.read(ROOT, c.BASE + "SkillCatalog.json"))
        for name in skills["local"][:1]:
            path = f"{c.SKILLS}/{name}/SKILL.md"
            self.assertIn("SKILL-003", findings(path, lambda s: s.replace("name:", "wrong:")))
            self.assertIn("SKILL-003", findings(path, lambda s: ""))

    def test_private(self):
        self.assertIn("PRIVATE-001", findings(c.AGENTS, lambda s: s + "\n" + "token" + "=example"))
        if json.loads(c.read(ROOT, c.BASE + "RuleCatalog.json"))["public"]:
            self.assertIn("PRIVATE-001", findings(c.AGENTS, lambda s: s + "\nmorima-example"))

    def test_empty_and_misordered(self):
        self.assertIn("BLOCK-001", findings(c.AGENTS, lambda s: ""))
        self.assertIn("REPORT-001", findings(c.AGENTS, lambda s: s.replace("### Ergebnis", "### Changelog")))

    def test_unknown_catalog_entry(self):
        with patch.object(c, "read", side_effect=FileNotFoundError):
            errors = []
            c.audit(ROOT, lambda group, path, line, msg: errors.append(msg.split()[0]))
            self.assertIn("CAT-001", errors)

    def test_parameter(self):
        result = []
        script = c.BASE + "Test-AgentConfiguration.ps1"
        c.inspect_parameters(ROOT, [(c.AGENTS, 1, script, {"selftest"}), (c.AGENTS, 2, script, {"invalid"})],
                             lambda group, path, line, msg: result.append(line))
        self.assertEqual(result, [2])


if __name__ == "__main__":
    unittest.main()
