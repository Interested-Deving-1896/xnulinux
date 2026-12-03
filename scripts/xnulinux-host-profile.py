#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Emit a read-only xnulinux host capability candidate profile.

This inventories the Linux host only. It does not load modules, reserve memory,
change kernel settings, probe devices with privileged access, or qualify support.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

GIB = 1024 ** 3
DEFAULT_XNU_RESERVATION = 8 * GIB
DEFAULT_PAGE_SIZE = 4096


def read_os_release() -> tuple[str, str]:
    values: dict[str, str] = {}
    try:
        for line in Path("/etc/os-release").read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key] = value.strip().strip('"').strip("'")
    except OSError:
        pass
    return values.get("PRETTY_NAME", platform.system()), values.get("ID", "")


def cpu_features() -> list[str]:
    features: set[str] = set()
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if re.match(r"^(Features|flags)\s*:", line):
                features.update(line.split(":", 1)[1].strip().split())
    except OSError:
        pass
    normalized = set(features)
    if {"pauth", "paca", "pacg"} & features:
        normalized.add("FEAT_PAuth")
    return sorted(normalized)


def kernel_headers(release: str) -> str:
    candidates = (
        Path("/lib/modules") / release / "build",
        Path("/usr/src") / f"linux-headers-{release}",
    )
    for candidate in candidates:
        if candidate.exists():
            return str(candidate.resolve())
    return "unavailable"


def source_revision(explicit: str | None) -> str:
    if explicit:
        if not re.fullmatch(r"[0-9a-f]{40}", explicit):
            raise SystemExit("--source-revision must be a full lowercase 40-character Git SHA")
        return explicit
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        raise SystemExit("cannot determine xnulinux source revision; pass --source-revision")


def build_profile(revision: str) -> dict:
    release = platform.release()
    page_size = os.sysconf("SC_PAGE_SIZE")
    total_bytes = os.sysconf("SC_PHYS_PAGES") * page_size
    available_bytes = os.sysconf("SC_AVPHYS_PAGES") * page_size
    distribution, distro_id = read_os_release()
    machine = platform.machine().lower()
    arch_map = {"aarch64": "aarch64", "arm64": "aarch64", "x86_64": "x86_64"}
    architecture = arch_map.get(machine, machine or "unknown")
    headers = kernel_headers(release)
    features = cpu_features()
    evidence = [
        {
            "test": "read-only-host-inventory",
            "result": "pass",
            "source_commit": revision,
            "notes": "Inventory completed; this is detection evidence, not build or runtime qualification.",
        }
    ]
    if headers == "unavailable":
        evidence.append({
            "test": "matching-kernel-headers-present",
            "result": "fail",
            "source_commit": revision,
            "notes": f"No matching kernel build headers found for {release}.",
        })
    else:
        evidence.append({
            "test": "matching-kernel-headers-present",
            "result": "pass",
            "source_commit": revision,
            "notes": f"Header build directory detected at {headers}; buildability is not established.",
        })
    if page_size != DEFAULT_PAGE_SIZE:
        evidence.append({
            "test": "xnulinux-reference-page-size",
            "result": "fail",
            "source_commit": revision,
            "notes": f"Host page size is {page_size}; current reference requires {DEFAULT_PAGE_SIZE}.",
        })
    return {
        "schema_version": "1.0.0",
        "profile_id": f"{architecture}-{release}-{revision[:12]}",
        "host": {
            "os": platform.system(),
            "distribution": distribution,
            "kernel_release": release,
            "kernel_headers": headers,
            "page_size_bytes": page_size,
        },
        "cpu": {
            "architecture": architecture,
            "model": platform.processor() or platform.machine(),
            "endianness": sys.byteorder,
            "abi": platform.machine(),
            "features": features,
        },
        "memory": {
            "total_bytes": total_bytes,
            "available_bytes": available_bytes,
            "xnu_reserved_bytes": DEFAULT_XNU_RESERVATION,
        },
        "xnulinux": {
            "source_revision": revision,
            "required_cpu_features": ["FEAT_PAuth"],
            "required_page_size_bytes": DEFAULT_PAGE_SIZE,
        },
        "qualification": {
            "state": "candidate",
            "observed_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "evidence": evidence,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-revision", help="exact xnulinux Git commit; defaults to HEAD")
    parser.add_argument("--output", type=Path, help="write JSON to this path instead of stdout")
    args = parser.parse_args()
    profile = build_profile(source_revision(args.source_revision))
    rendered = json.dumps(profile, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
