# SPDX-License-Identifier: GPL-2.0-or-later
"""Tests for the non-privileged xnulinux host inventory helper."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/xnulinux-host-profile.py"
SPEC = importlib.util.spec_from_file_location("xnulinux_host_profile", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class HostProfileTests(unittest.TestCase):
    def test_profile_is_always_candidate(self) -> None:
        profile = MODULE.build_profile("0123456789abcdef0123456789abcdef0123456789abcdef01abcdef01234567")
        self.assertEqual(profile["qualification"]["state"], "candidate")
        self.assertEqual(profile["xnulinux"]["required_page_size_bytes"], 4096)

    def test_profile_binds_exact_source_revision(self) -> None:
        revision = "abcdef0123456789"
        profile = MODULE.build_profile(revision)
        self.assertEqual(profile["xnulinux"]["source_revision"], revision)
        self.assertTrue(profile["profile_id"].endswith(revision[:12]))


    def test_short_source_revision_is_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            MODULE.source_revision("0123456789abcdef")

    def test_profile_reports_inventory_not_runtime_qualification(self) -> None:
        profile = MODULE.build_profile("0123456789abcdef0123456789abcdef01234567")
        names = {item["test"] for item in profile["qualification"]["evidence"]}
        self.assertIn("read-only-host-inventory", names)
        self.assertNotIn("runtime-boot", names)


if __name__ == "__main__":
    unittest.main()
