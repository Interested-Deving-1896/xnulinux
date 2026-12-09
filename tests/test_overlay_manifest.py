# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("overlay_validate", ROOT / "overlay_engine" / "validate.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class OverlayManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "overlays" / "manifest.json").read_text())

    def test_manifest_is_valid(self):
        self.assertEqual(MODULE.validate(self.manifest), [])

    def test_duplicate_ids_fail(self):
        self.manifest["overlays"].append(dict(self.manifest["overlays"][0]))
        self.assertTrue(any("duplicate overlay id" in e for e in MODULE.validate(self.manifest)))

    def test_artifacts_must_be_isolated(self):
        self.manifest["overlays"][0]["isolated_artifacts"] = False
        self.assertTrue(any("isolated_artifacts must be true" in e for e in MODULE.validate(self.manifest)))

    def test_kernel_sharing_is_rejected(self):
        self.manifest["overlay_policy"]["kernel_and_binary_sharing"] = True
        self.assertTrue(any("kernel_and_binary_sharing must be false" in e for e in MODULE.validate(self.manifest)))

if __name__ == "__main__":
    unittest.main()
