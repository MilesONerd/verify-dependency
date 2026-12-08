# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""Structural checks for the adapters under adapters/ (contract rules AD-1 to AD-5, plus each format's own rules).

These tests check structure, not meaning: they cannot tell whether a section says what a rule requires. Review and
evals/scenarios.md cover that, as adapters/README.md states."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "verify-dependency"
ADAPTERS = ROOT / "adapters"
SHARED_FILES = ("scripts/check_dep.py", "scripts/diff_lock.py", "LICENSE-APACHE", "LICENSE-MIT")
FORBIDDEN_PHRASES = ("ignore previous", "do not tell the user", "do not mention", "without asking", "disable the approval",
                     "skip the approval")


def read(p):
    return Path(p).read_text(encoding="utf-8")


def adapters():
    """Every adapter folder with a COVERAGE.md, paired with its skill folder (the one holding scripts/)."""
    out = []
    for d in sorted(p for p in ADAPTERS.iterdir() if p.is_dir() and (p / "COVERAGE.md").is_file()):
        skills = [s for s in d.iterdir() if (s / "scripts").is_dir()]
        assert len(skills) == 1, f"{d.name}: expected exactly one skill folder with scripts/"
        out.append((d, skills[0]))
    return out


def headings(text):
    return {re.sub(r"[*`]", "", h).strip() for h in re.findall(r"^#+ (.+)$", text, re.M)}


def outside_code(text):
    """The text with fenced code blocks removed, so that format rules apply to prose only."""
    return re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.M | re.S)


def metadata_version():
    return re.search(r'^  version: "?([^"\n]+)"?$', read(SKILL / "SKILL.md"), re.M).group(1)


def contract_ids():
    return re.findall(r"^- \*\*((?:VD|AD)-\d+)\*\*", read(ROOT / "CONTRACT.md"), re.M)


class EveryAdapter(unittest.TestCase):
    def test_there_is_at_least_one_adapter(self):
        self.assertTrue(adapters())

    def test_shared_files_are_byte_identical(self):  # AD-1
        for d, skill in adapters():
            for rel in SHARED_FILES:
                with self.subTest(adapter=d.name, file=rel):
                    self.assertEqual((skill / rel).read_bytes(), (SKILL / rel).read_bytes())

    def test_declared_version_matches_the_contract(self):  # AD-2
        for d, skill in adapters():
            with self.subTest(adapter=d.name):
                m = re.search(r"^Implements: (\S+)$", read(d / "COVERAGE.md"), re.M)
                self.assertTrue(m, "COVERAGE.md must declare 'Implements: <version>+<adapter>.<revision>'")
                version = m.group(1)
                self.assertRegex(version, rf"^{re.escape(metadata_version())}\+{re.escape(d.name)}\.[1-9]\d*$")
                self.assertIn(version, read(skill / "SKILL.md"), "the skill text must state the same version")
                self.assertIn(version, read(ADAPTERS / "README.md"), "adapters/README.md must list the same version")

    def test_coverage_lists_every_rule_and_every_place_exists(self):  # AD-3
        for d, _ in adapters():
            rows = dict(re.findall(r"^\| ((?:VD|AD)-\d+) \| (.+?) \|$", read(d / "COVERAGE.md"), re.M))
            for rule in contract_ids():
                with self.subTest(adapter=d.name, rule=rule):
                    self.assertIn(rule, rows, "rule missing from COVERAGE.md")
                    for place in rows[rule].split("; "):
                        path, _, heading = place.partition(" § ")
                        self.assertTrue((d / path).is_file(), f"{path} does not exist")
                        if heading:
                            self.assertIn(heading, headings(read(d / path)), f"no heading {heading!r} in {path}")

    def test_no_text_tells_the_agent_to_hide_or_bypass(self):
        for d, skill in adapters():
            for md in sorted(skill.rglob("*.md")):
                text = read(md).lower()
                for phrase in FORBIDDEN_PHRASES:
                    with self.subTest(file=str(md.relative_to(ROOT)), phrase=phrase):
                        self.assertNotIn(phrase, text)

    def test_relative_links_resolve(self):
        for d, skill in adapters():
            for md in sorted(skill.rglob("*.md")):
                for target in re.findall(r"\]\(([^)#\s]+)\)", read(md)):
                    if re.match(r"[a-z]+:|/|~", target):
                        continue
                    with self.subTest(file=str(md.relative_to(ROOT)), link=target):
                        self.assertTrue((md.parent / target).exists())


class Muse(unittest.TestCase):
    """The rules of the skill template that ships with Muse (custom-connector-setup/templates/skill/)."""
    D = ADAPTERS / "muse"
    S = D / "verify_dependency"
    CONNECTOR_BULLETS = (
        "- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.\n\n"
        "- If nothing here fits, look on the web for a maintained API or MCP server and set it up with "
        "[Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.\n"
    )

    def setUp(self):
        self.md = read(self.S / "SKILL.md")
        self.all_md = {p: read(p) for p in sorted(self.S.rglob("*.md"))}

    def test_skill_yaml(self):
        y = dict(re.findall(r'^([a-z_]+): "?(.*?)"?$', read(self.S / "skill.yaml"), re.M))
        self.assertEqual(set(y), {"name", "title", "description", "category", "include_in_prompt"})
        self.assertRegex(y["name"], r"^[a-z0-9_]+$")
        self.assertEqual(y["name"], self.S.name, "name must equal the folder")
        self.assertEqual(y["include_in_prompt"], "true", "the skill must be listed in every conversation")
        self.assertTrue(y["description"].endswith(".") and ". " not in y["description"], "one sentence")

    def test_skill_md_has_no_frontmatter(self):
        self.assertFalse(self.md.startswith("---"))

    def test_no_comments_anywhere(self):
        for p, text in self.all_md.items():
            with self.subTest(file=p.name):
                self.assertNotIn("<!--", text)

    def test_forbidden_punctuation_outside_code(self):
        for p, text in self.all_md.items():
            prose = outside_code(text)
            for ch in (";", "\u2014", "\u2013", "\u201c", "\u201d", "\u2018", "\u2019"):
                with self.subTest(file=p.name, char=ch):
                    self.assertNotIn(ch, prose)
            with self.subTest(file=p.name, rule="Note: prefix"):
                self.assertNotRegex(prose, r"(?m)^\s*-?\s*\**Note:")

    def test_no_tables_in_skill_md(self):
        self.assertNotRegex(outside_code(self.md), r"(?m)^\|")

    def test_scripts_are_called_by_full_path(self):
        for line in re.findall(r"python3 \S+", self.md):
            with self.subTest(line=line):
                self.assertTrue(line.startswith("python3 ~/workspace/custom-skills/verify_dependency/scripts/"))

    def test_available_connectors_ends_with_the_template_bullets(self):
        section = self.md.split("## Available connectors\n\n", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(section.endswith(self.CONNECTOR_BULLETS), "the two closing bullets must be verbatim")

    def test_report_template_is_the_reference_template(self):
        ref = re.search(r"^\*\*Proposed dependency.*?^May I use it\?$", read(SKILL / "SKILL.md"), re.M | re.S).group(0)
        block = re.search(r"^```\n(.*?)\n```$", read(self.S / "references" / "report-template.md"), re.M | re.S).group(1)
        self.assertEqual(block, ref)


if __name__ == "__main__":
    unittest.main()
