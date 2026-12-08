# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""CHANGELOG.md follows Keep a Changelog, and its latest release is the version in SKILL.md."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(p):
    return Path(p).read_text(encoding="utf-8")


class Changelog(unittest.TestCase):
    def setUp(self):
        self.text = read(ROOT / "CHANGELOG.md")

    def test_has_an_unreleased_section(self):
        self.assertRegex(self.text, r"(?m)^## \[Unreleased\]$")

    def test_latest_release_is_metadata_version(self):
        releases = re.findall(r"(?m)^## \[(\d+\.\d+\.\d+)\] - \d{4}-\d{2}-\d{2}$", self.text)
        version = re.search(r'^  version: "?([^"\n]+)"?$', read(ROOT / "skills" / "verify-dependency" / "SKILL.md"), re.M)
        self.assertTrue(releases and version)
        self.assertEqual(releases[0], version.group(1))

    def test_every_version_heading_has_a_link(self):
        for v in re.findall(r"(?m)^## \[([^\]]+)\]", self.text):
            with self.subTest(version=v):
                self.assertRegex(self.text, rf"(?m)^\[{re.escape(v)}\]: https://")


if __name__ == "__main__":
    unittest.main()
