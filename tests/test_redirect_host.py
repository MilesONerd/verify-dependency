# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""A redirect never changes host, so credentials cannot travel to another one."""
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "verify-dependency" / "scripts"))
import check_dep as c  # noqa: E402


def redirect(to):
    req = urllib.request.Request("https://api.github.com/repos/a/b", headers={"Authorization": "Bearer FAKE"})
    return c._SafeRedirect().redirect_request(req, None, 302, "Found", {}, to)


class RedirectHost(unittest.TestCase):
    def test_another_allowed_host_is_refused(self):
        with self.assertRaises(urllib.error.URLError):
            redirect("https://pypi.org/x")

    def test_same_host_is_followed(self):
        self.assertEqual(redirect("https://api.github.com/repositories/1").full_url, "https://api.github.com/repositories/1")


if __name__ == "__main__":
    unittest.main()
