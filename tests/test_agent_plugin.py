# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""The Agent Plugins package built by tools/package.py follows the Agent Plugins 1.0.0 specification
(https://agent-plugins.org/specification) and carries the reference skill unchanged."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "verify-dependency"
spec = importlib.util.spec_from_file_location("package", ROOT / "tools" / "package.py")
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)

MANIFEST_FIELDS = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license",
                   "keywords", "extensions"}  # spec 5.2: the manifest schema is closed


class AgentPlugin(unittest.TestCase):
    def setUp(self):
        self.entries = dict(package.plugin_entries())
        self.manifest = json.loads(self.entries["verify-dependency/plugin.json"])

    def test_manifest_is_closed_and_has_the_required_fields(self):  # spec 5.2, 5.3
        self.assertLessEqual(set(self.manifest), MANIFEST_FIELDS)
        self.assertEqual(self.manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertTrue(self.manifest["name"])

    def test_name_constraints(self):  # spec 5.5
        name = self.manifest["name"]
        self.assertRegex(name, r"^[a-z0-9](?:[a-z0-9.-]{0,62}[a-z0-9])?$")
        self.assertNotIn("--", name)
        self.assertNotIn("..", name)

    def test_metadata_types(self):  # spec 5.4
        for key in ("version", "description", "homepage", "repository", "license"):
            with self.subTest(field=key):
                self.assertIsInstance(self.manifest[key], str)
        self.assertLessEqual(set(self.manifest["author"]), {"name", "email", "url"})
        self.assertTrue(all(isinstance(v, str) for v in self.manifest["author"].values()))
        self.assertTrue(all(isinstance(k, str) for k in self.manifest["keywords"]))

    def test_version_and_license_follow_the_skill(self):
        meta = package.skill_metadata()
        self.assertEqual(self.manifest["version"], meta["version"])
        self.assertEqual(self.manifest["license"], "Apache-2.0 OR MIT")

    def test_skill_is_an_immediate_child_of_skills_and_unchanged(self):  # spec 6.1, 7.1
        prefix = "verify-dependency/skills/verify-dependency/"
        for p in package.files_in(SKILL):
            rel = p.relative_to(SKILL).as_posix()
            with self.subTest(file=rel):
                self.assertEqual(self.entries[prefix + rel], p.read_bytes())
        skill_dirs = {e.split("/")[2] for e in self.entries if e.startswith("verify-dependency/skills/")}
        self.assertEqual(skill_dirs, {"verify-dependency"})

    def test_everything_stays_inside_one_plugin_root(self):  # spec 4.1
        for name in self.entries:
            with self.subTest(entry=name):
                self.assertTrue(name.startswith("verify-dependency/"))
                self.assertNotIn("..", name.split("/"))

    def test_licenses_at_the_plugin_root(self):
        for lf in ("LICENSE-APACHE", "LICENSE-MIT"):
            with self.subTest(file=lf):
                self.assertEqual(self.entries[f"verify-dependency/{lf}"], (ROOT / lf).read_bytes())


if __name__ == "__main__":
    unittest.main()
