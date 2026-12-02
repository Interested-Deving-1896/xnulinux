# SPDX-License-Identifier: GPL-2.0-or-later
"""Tests for consuming the BDFS-owned xnulinux capability profile."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "xnulinux_consume_bdfs_profile", ROOT / "scripts/xnulinux/consume-bdfs-profile.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

REVISION = "1" * 40
SCHEMA = {
    "type": "object",
    "required": ["schema_version", "host", "cpu", "memory", "xnulinux", "qualification"],
    "properties": {
        "schema_version": {"const": "1.0.0"},
        "host": {"type": "object", "required": ["kernel_release", "kernel_headers", "page_size_bytes"],
                 "properties": {"kernel_release": {"type": "string"}, "kernel_headers": {"type": "string"},
                                "page_size_bytes": {"type": "integer"}}},
        "cpu": {"type": "object", "required": ["architecture", "features"],
                "properties": {"architecture": {"type": "string"}, "features": {"type": "array"}}},
        "memory": {"type": "object", "required": ["total_bytes", "xnu_reserved_bytes"],
                   "properties": {"total_bytes": {"type": "integer"}, "xnu_reserved_bytes": {"type": "integer"}}},
        "xnulinux": {"type": "object", "required": ["source_revision"],
                     "properties": {"source_revision": {"type": "string"}}},
        "qualification": {"type": "object", "required": ["state", "observed_at"],
                          "properties": {"state": {"type": "string"}, "observed_at": {"type": "string"}}},
    },
}


def profile():
    return {
        "schema_version": "1.0.0",
        "host": {"kernel_release": "test-kernel", "kernel_headers": "/headers",
                 "page_size_bytes": 4096},
        "cpu": {"architecture": "aarch64", "features": ["FEAT_PAuth"]},
        "memory": {"total_bytes": 16 * MODULE.GIB, "xnu_reserved_bytes": 8 * MODULE.GIB},
        "xnulinux": {"source_revision": REVISION},
        "qualification": {"state": "candidate", "observed_at": "2026-12-02T00:00:00Z"},
    }


class ConsumeBdfsProfileTests(unittest.TestCase):
    def test_inventory_accepts_candidate_profile_without_promoting_it(self):
        document = profile()
        self.assertEqual(MODULE.validate_profile(SCHEMA, document, REVISION, "inventory"), [])
        self.assertEqual(document["qualification"]["state"], "candidate")

    def test_build_rejects_candidate_profile(self):
        errors = MODULE.validate_profile(SCHEMA, profile(), REVISION, "build")
        self.assertTrue(any("independently qualifies" in error for error in errors))

    def test_build_accepts_only_qualified_arm64_reference_profile(self):
        document = profile()
        document["qualification"]["state"] = "buildable"
        self.assertEqual(MODULE.validate_profile(SCHEMA, document, REVISION, "build"), [])

    def test_build_rejects_non_arm64_and_insufficient_memory(self):
        document = profile()
        document["qualification"]["state"] = "buildable"
        document["cpu"]["architecture"] = "x86_64"
        document["memory"]["total_bytes"] = 8 * MODULE.GIB
        errors = MODULE.validate_profile(SCHEMA, document, REVISION, "build")
        self.assertTrue(any("ARM64 only" in error for error in errors))
        self.assertTrue(any("16 GiB" in error for error in errors))

    def test_stale_source_revision_is_rejected(self):
        document = profile()
        document["xnulinux"]["source_revision"] = "2" * 40
        self.assertTrue(any("does not match" in error for error in
                            MODULE.validate_profile(SCHEMA, document, REVISION, "inventory")))

    def test_timezone_naive_timestamp_is_rejected(self):
        document = profile()
        document["qualification"]["observed_at"] = "2026-12-02T00:00:00"
        self.assertTrue(any("timezone" in error for error in
                            MODULE.validate_profile(SCHEMA, document, REVISION, "inventory")))


if __name__ == "__main__":
    unittest.main()
