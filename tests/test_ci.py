# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""The CI workflow pins every Action by commit SHA, uses only approved Actions, and defaults to read-only."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
# Every Action here went through the skill's own verification and was approved. Adding one means doing that again.
APPROVED_ACTIONS = {"actions/checkout"}


class Workflows(unittest.TestCase):
    def test_there_is_a_workflow(self):
        self.assertTrue(WORKFLOWS)

    def test_actions_are_approved_and_pinned_by_sha(self):
        for wf in WORKFLOWS:
            for ref in re.findall(r"^\s*-?\s*uses:\s*(\S+)", wf.read_text(encoding="utf-8"), re.M):
                with self.subTest(workflow=wf.name, uses=ref):
                    name, _, rev = ref.partition("@")
                    self.assertIn(name, APPROVED_ACTIONS, "not an approved Action")
                    self.assertRegex(rev, r"^[0-9a-f]{40}$", "pin by full commit SHA, not by tag or branch")

    def test_checkout_does_not_persist_credentials(self):
        for wf in WORKFLOWS:
            text = wf.read_text(encoding="utf-8")
            with self.subTest(workflow=wf.name):
                self.assertEqual(text.count("uses: actions/checkout@"), text.count("persist-credentials: false"))

    def test_default_permissions_are_read_only(self):
        for wf in WORKFLOWS:
            with self.subTest(workflow=wf.name):
                self.assertRegex(wf.read_text(encoding="utf-8"), r"(?m)^permissions:\n  contents: read$")


if __name__ == "__main__":
    unittest.main()
