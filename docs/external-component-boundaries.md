# External macOS and XNU component boundaries

## Purpose

This document records how external macOS/XNU/Linux compatibility projects may be evaluated for xnulinux. It is intentionally a boundary document, not a dependency-import list. The companion toolkit catalog is maintained at [Incus-MacOS-Toolkit: external component assimilation](https://github.com/Interested-Deving-1896/Incus-MacOS-Toolkit/blob/main/docs/external-component-assimilation.md).

## xnulinux is not a macOS KEXT host

xnulinux runs XNU as a hosted kernel module inside ARM64 Linux and uses FKI to obtain host services. It is not an Apple macOS kernel booted on Apple hardware. Therefore, a project that targets Apple's native KEXT/KPI, KDK, entitlements, IOKit, SIP/AMFI or macOS kernel collection is not automatically compatible with xnulinux.

Do not add native macOS KEXT projects to xnulinux build, load, service, or runtime paths merely because they mention XNU or kernel extensions. A port requires an explicit architecture, ABI, host-call, memory-ownership, licensing and test plan.

## Candidate groups

| Candidate repositories | Relationship to xnulinux | Current disposition |
|---|---|---|
| macos-linux-compat-headers | User-space portability headers, not hosted-kernel interfaces | Reference only; no kernel ABI assumption. |
| MachDump, macOSdb | Mach-O and release/component metadata diagnostics | Potential offline developer tooling; not runtime dependencies. |
| AppleALC-Scrub, UFSonMacOS | macOS audio and filesystem experiments | Not applicable to xnulinux without a concrete hosted-kext/device/filesystem design. |
| apple_internal_sdk, MacKernelSDK | Native macOS SDK/KDK header material | Not drop-in headers for the Linux-hosted XNU build. Compare individual definitions only after license and ABI review. |
| libbsdmalloc, libsbuf, libkext | Third-party macOS KEXT support libraries | Not assumed compatible with xnulinux. Require a demonstrated consumer and a separate hosted-XNU/FKI port. |
| libcpuft | CPU feature/identification helpers | May inform raw host inventory, but BDFS remains the canonical capability-profile and qualification contract. Do not create a competing schema. |
| llvm-project | Swift/Clang toolchain fork | Toolchain research only; xnulinux's pinned compiler/build requirements remain authoritative until a reproducible matrix proves otherwise. |
| libkrun | Embedded VMM for Linux/macOS hosts | Separate VM provider concept; it does not host or replace xnulinux's XNU/FKI kernel module. |
| procfs-ext, fhs, native_abi | macOS-native Linux compatibility subsystem | Distinct execution model; not a component of Linux-hosted xnulinux. |
| hyfervisor | Apple Silicon macOS live-kernel debugging/VM tool | Separate host research tool; no automated host security changes. |
| MacRootKit, KextRW, macOS-rootkit, IOKernelRW, inspector | Kernel read/write, call, hook, stealth or injection research | Quarantined/excluded from xnulinux executable integration. |
| tinyhook | macOS/iOS hooking/instrumentation | Not part of the hosted XNU kernel path; any use must remain isolated and explicitly authorized. |

## Adoption requirements

Any future component proposal must include:

1. Exact upstream repository and immutable commit/tag, with fork/upstream relationship.
2. Per-file or per-component license, attribution and NOTICE analysis.
3. Target host/guest OS, architecture, kernel version and ABI assumptions.
4. Required privileges, entitlements, device access, host mounts and security-policy changes.
5. A porting map showing whether the code calls native XNU KPI, Linux kernel APIs, FKI, or user-space APIs.
6. Build/test evidence tied to the exact source revision and host profile.
7. Explicit status: not-evaluated, reference-only, candidate, qualified or rejected.

BDFS owns canonical host/device capability profiles and qualification evidence. xnulinux may consume that contract but must not invent a parallel capability schema. Candidate inventory is not qualification; build and runtime gates must fail closed when evidence is absent or stale.

## Security boundaries

- Do not build, load, package or expose rootkit, stealth, process-hiding, log-cleaning, privilege-escalation, arbitrary kernel read/write/call, physical-memory write or injection functionality in normal xnulinux paths.
- Do not automatically weaken SIP/AMFI, alter boot arguments, modify recovery settings, load native macOS KEXTs, or change host security policy.
- Do not add privileged Incus profiles, host device passthrough or debugger listeners as side effects of xnulinux integration.
- Keep untrusted file parsing offline and non-privileged; require malformed-input tests and resource limits.
- Do not fetch or redistribute Apple firmware, IPSWs, system disks, trust caches, credentials or proprietary SDK artifacts.

## Validation status

This document changes no build, module, service, host configuration or runtime behavior. No external candidate is added as a dependency. No external candidate was built, loaded, fuzzed or runtime-qualified by this documentation change.
