# SPDX-License-Identifier: GPL-3.0-only
import json
import pathlib
import unittest


class IESBackendManifestTests(unittest.TestCase):
    def test_family_backend_is_contract_only_and_fail_closed(self):
        path = pathlib.Path(__file__).resolve().parents[1] / "ies-backend.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["family"], "xnulinux")
        self.assertEqual(data["ies"]["repository"], "Interested-Deving-1896/Incus-Engine-Subsystem")
        self.assertEqual(data["ies"]["architecture_pr"], 26)
        self.assertEqual(data["ies"]["architecture_status"], "draft_unmerged")
        self.assertEqual(data["adapter_status"], "contract_only")
        self.assertIs(data["production_enabled"], False)
        self.assertEqual(set(data["targets"]), {"macos", "ios", "ipados"})
        for target in data["targets"].values():
            self.assertEqual(target["validation"], "not_run")
            self.assertIs(target["production_enabled"], False)


if __name__ == "__main__":
    unittest.main()
