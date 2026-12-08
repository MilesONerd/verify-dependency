# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""Keeps CONTRACT.md structurally tied to the reference implementation. This checks structure, not meaning:
it cannot tell whether a rule says the same as its source section. Review and evals/scenarios.md cover that."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "CONTRACT.md"
SKILL_MD = ROOT / "skills" / "verify-dependency" / "SKILL.md"
NON_HEADING_SOURCES = {"frontmatter description"}


def read(p):
    return Path(p).read_text(encoding="utf-8")


def rules(text, prefix):
    """Returns {number: body} for every '- **PREFIX-n**' bullet, body running until the next bullet or heading."""
    out = {}
    for m in re.finditer(rf"^- \*\*{prefix}-(\d+)\*\* (.*?)(?=^- \*\*|^#|\Z)", text, re.M | re.S):
        n = int(m.group(1))
        if n in out:
            raise AssertionError(f"{prefix}-{n} is defined twice")
        out[n] = m.group(2)
    return out


class Contract(unittest.TestCase):
    def setUp(self):
        self.text = read(CONTRACT)
        self.skill = read(SKILL_MD)

    def test_version_matches_skill_metadata(self):
        c = re.search(r"^Contract version: (\S+)$", self.text, re.M)
        s = re.search(r'^  version: "?([^"\n]+)"?$', self.skill, re.M)
        self.assertTrue(c and s)
        self.assertEqual(c.group(1), s.group(1))

    def test_ids_are_contiguous(self):
        for prefix in ("VD", "AD"):
            ids = sorted(rules(self.text, prefix))
            with self.subTest(prefix=prefix):
                self.assertTrue(ids)
                self.assertEqual(ids, list(range(1, len(ids) + 1)), f"{prefix} ids must run from 1 without gaps")

    def test_every_vd_rule_names_an_existing_source(self):
        headings = [re.sub(r"[*`]", "", h).strip() for h in re.findall(r"^#+ (.+)$", self.skill, re.M)]
        for n, body in rules(self.text, "VD").items():
            with self.subTest(rule=f"VD-{n}"):
                if "Retired in" in body:
                    continue
                m = re.search(r"\*Source: (.+?)\.?\*", body, re.S)
                self.assertTrue(m, "missing *Source: ...*")
                for src in (s.strip().rstrip(".") for s in m.group(1).split(";")):
                    src = re.sub(r"\s+", " ", src)
                    if src in NON_HEADING_SOURCES:
                        continue
                    self.assertTrue(any(h.startswith(src) for h in headings), f"no SKILL.md heading starts with {src!r}")

    def test_agents_md_points_to_contract(self):
        self.assertIn("CONTRACT.md", read(ROOT / "AGENTS.md"))


if __name__ == "__main__":
    unittest.main()
