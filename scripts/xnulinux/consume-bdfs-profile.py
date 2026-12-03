#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Consume the BDFS-owned xnulinux profile before inventory or build operations."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

GIB = 1024 ** 3
QUALIFIED_STATES = {"buildable", "boot-tested", "runtime-qualified"}


def validate_profile(schema: dict, profile: dict, source_revision: str, purpose: str) -> list[str]:
    errors = []
    if not re.fullmatch(r"[0-9a-f]{40}", source_revision):
        errors.append("requested source revision must be a full lowercase 40-character Git SHA")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors.extend(error.message for error in validator.iter_errors(profile))
    if errors:
        return errors
    if profile["xnulinux"]["source_revision"] != source_revision:
        errors.append("BDFS profile source revision does not match this xnulinux checkout")
    try:
        observed = datetime.fromisoformat(profile["qualification"]["observed_at"].replace("Z", "+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None:
            errors.append("BDFS profile observed_at must include a timezone")
    except (ValueError, TypeError, AttributeError):
        errors.append("BDFS profile observed_at must be a valid timezone-aware RFC3339 timestamp")
    if purpose == "build":
        if profile["qualification"]["state"] not in QUALIFIED_STATES:
            errors.append("build is blocked until BDFS independently qualifies this profile")
        if profile["cpu"]["architecture"] not in {"aarch64", "arm64"}:
            errors.append("xnulinux reference build support is ARM64 only")
        if profile["host"].get("page_size_bytes") != 4096:
            errors.append("xnulinux reference build requires 4096-byte host pages")
        if "FEAT_PAuth" not in profile["cpu"]["features"]:
            errors.append("xnulinux reference build requires FEAT_PAuth")
        if profile["memory"]["total_bytes"] < 16 * GIB:
            errors.append("xnulinux reference build requires at least 16 GiB total host memory")
        if profile["memory"]["xnu_reserved_bytes"] < 8 * GIB:
            errors.append("xnulinux reference build requires at least 8 GiB reserved for XNU")
        if not profile["host"].get("kernel_headers"):
            errors.append("xnulinux reference build requires matching Linux kernel headers")
    elif purpose != "inventory":
        errors.append(f"unknown purpose: {purpose}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--purpose", choices=("inventory", "build"), default="inventory")
    args = parser.parse_args()
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        if not isinstance(schema, dict) or not isinstance(profile, dict):
            raise ValueError("schema and profile must both be JSON objects")
        errors = validate_profile(schema, profile, args.source_revision, args.purpose)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"[xnulinux-profile][blocked] {exc}\n")
    if errors:
        for error in errors:
            print(f"[xnulinux-profile][blocked] {error}", file=sys.stderr)
        return 1
    print(json.dumps({
        "result": "validated",
        "purpose": args.purpose,
        "source_revision": args.source_revision,
        "qualification_state": profile["qualification"]["state"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
