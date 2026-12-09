#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Validate a Shared Overlay Engine manifest without building or executing targets."""
import argparse
import json
from pathlib import Path

REQUIRED = {"id", "display_name", "source", "status", "validation", "isolated_artifacts"}
STATUSES = {"existing_project_target", "existing_external_target", "planned", "experimental", "design_only"}
VALIDATION = {"not_run", "upstream_project_claims_only", "passed", "failed"}

def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    if data.get("contract_version") != 1:
        errors.append("contract_version must be 1")
    if data.get("engine") != "shared-overlay-engine":
        errors.append("engine must be shared-overlay-engine")
    if not isinstance(data.get("family"), str) or not data["family"]:
        errors.append("family must be a non-empty string")
    base = data.get("base")
    if not isinstance(base, dict) or not isinstance(base.get("id"), str):
        errors.append("base.id is required")
    policy = data.get("overlay_policy")
    if not isinstance(policy, dict):
        errors.append("overlay_policy is required")
    else:
        if policy.get("inheritance") != "base_contract_only":
            errors.append("inheritance must be base_contract_only")
        if policy.get("kernel_and_binary_sharing") is not False:
            errors.append("kernel_and_binary_sharing must be false")
        if policy.get("implicit_driver_compatibility") is not False:
            errors.append("implicit_driver_compatibility must be false")
        if policy.get("unknown_capabilities") != "fail_closed":
            errors.append("unknown_capabilities must be fail_closed")
    overlays = data.get("overlays")
    if not isinstance(overlays, list) or not overlays:
        errors.append("overlays must be a non-empty array")
        return errors
    seen = set()
    for i, item in enumerate(overlays):
        prefix = "overlays[%d]" % i
        if not isinstance(item, dict):
            errors.append(prefix + " must be an object")
            continue
        missing = REQUIRED - set(item)
        if missing:
            errors.append(prefix + " missing fields: " + ", ".join(sorted(missing)))
            continue
        oid = item["id"]
        if not isinstance(oid, str) or not oid:
            errors.append(prefix + ".id must be a non-empty string")
        elif oid in seen:
            errors.append("duplicate overlay id: " + oid)
        else:
            seen.add(oid)
        if item["status"] not in STATUSES:
            errors.append(prefix + ".status is invalid")
        if item["validation"] not in VALIDATION:
            errors.append(prefix + ".validation is invalid")
        if item["isolated_artifacts"] is not True:
            errors.append(prefix + ".isolated_artifacts must be true")
    return errors

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", default="overlays/manifest.json")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    errors = validate(data)
    if errors:
        for error in errors:
            print("ERROR: " + error)
        return 1
    print("OK: %s (%d overlays)" % (data["family"], len(data["overlays"])))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
