# Architecture and hardware portability model

## Objective

Evolve xnulinux from a demonstrated ARM64 Linux-hosted XNU implementation into a capability-driven platform that can describe and qualify additional Linux host architectures and hardware without claiming support before it is demonstrated.

This is an extension plan and integration contract. It does not change the current kernel-module implementation or imply that non-ARM64 hosts work today.

## Current baseline

The current validated lane remains:

- Linux host on AArch64/ARM64.
- Pointer Authentication (PAC / FEAT_PAuth) available to the host implementation.
- 4 KiB host pages.
- At least 16 GiB host RAM, with the documented 8 GiB XNU reservation.
- Supported Linux kernel, matching build headers, and the existing XNU/FKI build path.
- Operator-provided macOS installation/system disk and Apple-supplied components, prepared using the documented Mac/Xcode workflow.

The README's Apple Silicon Linux VM and NVIDIA DGX Spark examples are separate hardware profiles. Their GPU capabilities are not interchangeable: the documented Venus path is specific to supported virtio-gpu hosts, while DGX Spark currently uses CPU rendering.

## Four-layer architecture

1. **Portable control and contract layer** — architecture-neutral manifests, capability identifiers, compatibility decisions, evidence records, and build plans.
2. **Host architecture adapters** — Linux kernel/CPU ABI, exception and interrupt handling, memory layout, page size, atomics, and context-switch integration required by FKI and hosted XNU.
3. **Hardware/device adapters** — CPU features, contiguous-memory allocation, storage, networking, input, display/framebuffer, DRM/GPU, and optional acceleration.
4. **XNU execution layer** — the existing XNU patches, FKI and XNU modules, kexts, boot flow, and service lifecycle.

The contract layer may be portable before the execution layer is. A new architecture is not supported merely because it can emit a profile.

## Responsibility split

- **xnulinux** owns XNU/FKI implementation, Linux host adapters, device bridges, build and runtime tests.
- **BDFS** owns the shared, versioned host/device capability profile and hardware qualification evidence contract. xnulinux consumes that contract; it does not invent a second competing hardware inventory.
- **KPort** owns package/build recipes, dependency and artifact metadata, and distribution targets. It must package only buildable, legally redistributable components and must not package operator-provided macOS images or Apple binaries.
- **Fork-Sync-All (FSA)** owns repository orchestration, dependency/consumer reconciliation, CI dispatch, evidence freshness, bounded retries, and authorization. It must not bypass protected workflow gates or treat a successful dispatch as a successful build.

## Capability profile requirements

Every candidate host profile should record:

- Schema version and profile identifier.
- Host OS/distribution, kernel release, kernel configuration and headers identity.
- CPU architecture, endianness, ABI, CPU model, and required CPU features.
- Host page size, physical/available RAM, and the XNU memory reservation.
- Required architecture-specific features (including PAC on the current ARM64 lane).
- Available storage, network, input, display, framebuffer and DRM devices.
- GPU vendor/device identity, kernel driver, DRM render node, Vulkan/Mesa path, and selected backend where applicable.
- Build-toolchain versions and exact source revisions.
- Qualification state, test results, timestamps, and links/digests for supporting evidence.

Use explicit states such as `candidate`, `buildable`, `boot-tested`, `runtime-qualified`, `unsupported`, and `blocked`. A profile must distinguish detected hardware from tested functionality.

## Architecture expansion policy

- **AArch64/ARM64:** current reference implementation; preserve its existing prerequisites and tests.
- **x86_64:** research/porting target only. Requires a separate feasibility assessment of XNU machine-layer assumptions, FKI exception/context integration, memory model, kernel ABI, and hardware requirements. Do not advertise it as supported.
- **Other architectures:** candidate-only until the same evidence gate is met. Do not infer portability from compiler support.
- **FreeBSD and ravynOS:** retain their native OS/kernel lanes. Do not create synthetic FreeBSD-XNU or ravynOS-XNU forks; share schemas, provenance and conformance tests where useful.

## Hardware adapter boundaries

Device support is independently qualified. A working CPU/boot path does not imply working GPU, storage, networking or input. Each adapter must declare its host-side prerequisites, guest-visible interface, fallback behavior, and tests.

GPU selection must remain explicit and evidence-driven:

- A matching virtio-gpu/Venus path may select the existing DRM bridge where verified.
- Unsupported DRM devices must use the documented CPU-rendering fallback when available.
- A new vendor backend (for example, a DGX/GB10 path) requires its own implementation and hardware tests; never relabel lavapipe as hardware acceleration.

## Build, boot and qualification gates

1. Static contract validation and host inventory, without loading modules.
2. Toolchain and kernel-header validation.
3. Compile FKI, XNU and selected device adapters.
4. Module-load test on an explicitly authorized test host.
5. Boot to a defined macOS milestone using an operator-provided disk.
6. Independent storage, network, input, display/GPU, stress and shutdown tests.
7. Persist evidence against the exact source commit, host profile and kernel build.
8. Promote the profile only when all required tests for that capability have passed.

CI on generic runners may validate schemas, manifests, scripts and build metadata. It must not claim a hardware boot test it did not execute. Privileged module insertion, system-service installation, and use of a macOS disk require explicit host/operator authorization.

## Licensing and data boundaries

Keep upstream component licenses intact. Do not copy/relicense mixed-license source trees as a unit. Do not commit Apple binaries, trust caches, credentials, or operator macOS disk images. Build and package metadata must describe these as external operator prerequisites.

## Non-goals

- Replacing or weakening the ARM64 reference lane.
- Treating Incus/QEMU virtualization as equivalent to hosted XNU.
- Automatically loading kernel modules during ordinary CI.
- Claiming x86_64, GPU, or other device support from detection alone.
- Shipping macOS images or Apple proprietary components.

## Host capability inventory

The first executable integration is the non-privileged [`host inventory preflight`](host-inventory-preflight.md). It emits a BDFS-schema-compatible candidate profile bound to the exact source revision. It deliberately does not load modules, reserve memory, or claim build/boot/runtime support. Hardware-specific adapters and qualification tests remain separate implementation work.
