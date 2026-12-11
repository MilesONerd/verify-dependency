# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""GitLab repository check, offline."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "verify-dependency" / "scripts"))
import check_dep as c  # noqa: E402

PROJECT = {"path_with_namespace": "g/s/p", "visibility": "public", "star_count": 3}


def check(response, url="https://gitlab.com/g/s/p/-/issues", eco="gem", env=None):
    calls = []

    def fake(u, as_json=True, headers=None):
        calls.append((u, headers or {}))
        if isinstance(response, Exception):
            raise response
        return response

    with mock.patch.object(c, "get", fake), mock.patch.dict(os.environ, env or {}, clear=True):
        return c.gh_check({"repo": url}, eco, "p"), calls


class GitLab(unittest.TestCase):
    def test_subgroups_and_page_suffixes(self):
        for url in ("https://gitlab.com/g/s/p", "git@gitlab.com:g/s/p.git", "https://gitlab.com/g/s/p/-/tree/main"):
            self.assertEqual(c.parse_repo(url), ("gitlab.com", "g/s", "p"), url)

    def test_ok_and_missing_fields_are_declared(self):
        out, calls = check((200, PROJECT))
        self.assertEqual((out["status"], out["stars"]), ("ok", 3))
        self.assertIn("is_fork", out["not_verified"])
        self.assertIn("/projects/g%2Fs%2Fp?", calls[0][0])
        self.assertEqual(calls[0][1], {})

    def test_token_header(self):
        _, calls = check((200, PROJECT), env={"GITLAB_TOKEN": "FAKE", "GITHUB_TOKEN": "OTHER"})
        self.assertEqual(calls[0][1], {"PRIVATE-TOKEN": "FAKE"})

    def test_rejected_token_is_named_and_not_retried(self):
        out, calls = check(c.NetErr("HTTP 401 for x"), env={"GITLAB_TOKEN": "FAKE"})
        self.assertEqual((out["status"], len(calls)), ("error", 1))
        self.assertIn("GITLAB_TOKEN", out["note"])
        self.assertNotIn("FAKE", out["note"])

    def test_not_found_error_and_private(self):
        self.assertEqual(check((404, None))[0]["status"], "not_found")
        self.assertEqual(check(c.NetErr("down"))[0]["status"], "error")
        self.assertEqual(check((200, dict(PROJECT, visibility="private")))[0]["status"], "unverified_host")

    def test_ambiguous_go_path_is_not_reported_as_missing(self):
        self.assertEqual(check((404, None), eco="go")[0]["status"], "unverified_host")


if __name__ == "__main__":
    unittest.main()
