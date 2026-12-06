# Shared Overlay Engine contract

This repository family adopts the same provider-neutral overlay contract. It shares orchestration and evidence conventions, not interchangeable operating systems, kernels, binaries, drivers, firmware, or signing material.

## Model

- Base: common orchestration, source provenance, patch ordering, configuration validation, evidence schema, and adapter lifecycle.
- Overlay: a named downstream target with its own source pins, patches, build configuration, dependencies, license policy, artifact namespace, capabilities, and test evidence.
- Artifact isolation: each overlay produces and consumes its own artifacts.
- Fail closed: unknown or unverified capabilities remain unknown. Conflicts stop the affected overlay; patches are never silently dropped.
- Reproducibility: every input must be pinned to an immutable commit, release, or content digest before a reproducible build can be claimed.

## Lifecycle

1. Resolve and record base and overlay source provenance.
2. Validate the manifest and target-specific configuration.
3. Apply base patches, then target patches in declared order.
4. Detect overlapping paths, incompatible patch preconditions, and undeclared overrides.
5. Build only through the target adapter; never infer an adapter from a family name.
6. Emit common evidence plus target-specific logs and artifact digests.
7. Promote support status only after target-specific tests pass.

## Required evidence

Record family, overlay ID, exact base and overlay revisions, toolchain/dependency pins, patch-set digest, build result, artifact digests, test environment, test results, and unsupported/unknown capabilities. A not-run or design-only state is valid and must never be represented as a pass.

## Family boundaries

- XnuLinux: macOS, iOS, and iPadOS are separate overlays. Shared XNU lineage does not establish identical boot flows, platform APIs, device trees, firmware, signing, entitlements, or redistributable artifacts. Apple-provided binaries and system images remain externally supplied under their applicable terms.
- NTLinux: Windows, ReactOS, and LiberNT are separate overlays. Do not infer binary/driver compatibility or Windows-specific TPM/Secure Boot requirements for the other targets.
- GKILinux: each downstream AOSP build is a separate overlay over a GKI-family base. Android common/GKI kernel lineage does not make vendor modules, defconfigs, ABI/KMI, boot images, vendor_boot, init_boot, DTBO, AVB keys, or proprietary components interchangeable.

## Non-goals

This contract does not itself build, boot, install, sign, redistribute, or claim support for any target. Those operations require a reviewed adapter, pinned inputs, license review, and target-specific CI or disposable-device/VM evidence.
