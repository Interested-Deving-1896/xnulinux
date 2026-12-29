# SPDX-License-Identifier: GPL-3.0-only
import json
import pathlib
import unittest


class IESBackendManifestTests(unittest.TestCase):
    def test_family_backend_is_contract_only_and_fail_closed(self):
        path = pathlib.Path(__file__).resolve().parents[1] / "ies-backend.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        ies = data["ies"]
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["family"], "xnulinux")
        self.assertEqual(ies["repository"], "Interested-Deving-1896/Incus-Engine-Subsystem")
        self.assertEqual(ies["architecture_pr"], 29)
        self.assertEqual(ies["architecture_status"], "merged")
        self.assertEqual(
            ies["architecture_merge_commit"],
            "a2d473c24da79d1682b8e8b91c285980c0763773",
        )
        self.assertEqual(ies["superseded_architecture_pr"], 26)
        self.assertEqual(ies["superseded_architecture_status"], "closed_unmerged")
        self.assertEqual(ies["runtime_contract_status"], "draft_unmerged")
        self.assertEqual(ies["image_test_contract_status"], "draft_unmerged")
        self.assertEqual(data["adapter_status"], "contract_only")
        self.assertIs(data["production_enabled"], False)
        self.assertEqual(set(data["targets"]), {"macos", "ios", "ipados"})
        for target in data["targets"].values():
            self.assertEqual(target["validation"], "not_run")
            self.assertIs(target["production_enabled"], False)


if __name__ == "__main__":
    unittest.main()
