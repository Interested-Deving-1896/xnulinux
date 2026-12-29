# Architecture and hardware portability proposal

## Objective

Make xnulinux's framework architecture- and hardware-agnostic without misrepresenting the supported execution envelope. Discovery, capability schemas, configuration, build orchestration, validation, logging, and device-backend selection should be portable. The XNU machine layer and actual hosted-XNU runtime remain architecture- and platform-specific until separately implemented and verified.

## Current baseline

The current upstream README documents working arm64 Linux hosts with pointer authentication (PAC), a 4 KiB Linux host page size, and at least 16 GiB RAM with 8 GiB reserved for hosted XNU. It describes Apple Silicon Linux VMs and NVIDIA DGX Spark as tested environments. This is evidence for those reported configurations only; it is not evidence for all arm64 boards, all kernels, or other CPU architectures.

## Layering model

1. **Portable control plane:** CLI, configuration parsing, capability schema, diagnostics, artifact/provenance metadata, test orchestration, logs, and lifecycle state machine.
2. **Linux host adapter:** kernel release/build identity, module ABI, page size, CPU topology/features, memory map, CMA, IRQ/IPI/timer information, lockdown/signing state, and device discovery. Read-only by default.
3. **Architecture adapter:** XNU machine-dependent entry/exception handling, MMU and page-table model, atomics, cache maintenance/coherency, CPU bring-up, interrupt routing, timers, IPI semantics, address-space layout, and calling convention. Start with the existing arm64/LINUX64 implementation; other architectures require independent engineering.
4. **Device backend layer:** storage, network, display/framebuffer, input, and graphics backends behind explicit contracts. Device discovery must not imply that a usable backend exists. Software rendering is a fallback only where the interface and workload support it.
5. **Platform profile:** declarative combination of architecture adapter, CPU features, kernel ABI/configuration, memory constraints, page granule, device backends, firmware/virtualization context, and security policy.

## Capability model

A versioned, machine-readable profile should distinguish at least:

- CPU architecture and sub-architecture;
- required and optional CPU features (including PAC where required);
- kernel release, build identity, configuration, headers, and module ABI;
- host page granule and XNU guest/page translation support;
- physical/virtual address layout, reserved regions, CMA and contiguous-memory limits;
- CPU topology, affinity, interrupt, timer, IPI, atomic, and cache-coherency properties;
- DMA/IOMMU and device backend availability;
- Secure Boot, lockdown, module-signing, and kernel-taint implications;
- storage topology, user-provided system image provenance, and recovery path.

Unknown values remain unknown. No support decision may be based on architecture name, board name, or successful compilation alone.

## Evidence states

Use explicit monotonic evidence states, for example: `detected` → `buildable` → `module-build-verified` → `host-preflight-passed` → `hosted-xnu-boot-verified` → `workload-validated`. Failure or missing evidence must remain visible as `unsupported`, `unknown`, or `blocked`. A build-only result must never be shown as runtime support.

## Hardware agnosticism boundaries

- Prefer capability discovery and backend contracts over hard-coded vendor/model allowlists.
- Keep hardware-specific quirks in named, reviewable profiles or backend adapters, not scattered conditionals.
- Permit optional devices and explicit CPU/software fallbacks; do not require a GPU for a CPU-rendered configuration if upstream supports that mode.
- Keep architecture-specific XNU code isolated. Do not pretend a generic Linux module wrapper makes the XNU machine layer portable.
- Treat host page size, physical memory map, cache coherency, DMA, and interrupt semantics as hard compatibility inputs, not tunable cosmetic settings.

## Staged implementation

1. Inventory current source/build assumptions and classify each as control-plane generic, Linux-host-specific, arm64/XNU-specific, or device-specific.
2. Define and validate the versioned capability/profile schema.
3. Extract portable discovery, validation, configuration, reporting, and orchestration without changing host state.
4. Add mock architecture and device adapters for deterministic unit/contract tests.
5. Keep arm64 as the only runtime-supported architecture until a separate architecture adapter passes build, preflight, disposable-host boot, and workload evidence.
6. Run a feasibility spike for x86_64 (and other requested architectures) that first checks XNU machine-layer feasibility, not just Linux module compilation.
7. Expand device backends independently and publish per-device evidence.
8. Publish a compatibility matrix keyed by exact kernel build, architecture/CPU features, platform profile, and backend versions.

## CI and host safety

CI should validate schemas, static assumptions, license/provenance inventories, mocked discovery/preflight, and build-only paths where toolchains exist. CI must not insert/remove modules, change IRQ affinity, reserve CMA, alter boot arguments, enable services, write firmware/device state, reboot, or boot hosted XNU. Real hardware tests require separately authorized disposable hosts and explicit recovery plans.

## Licensing and system-image boundary

Preserve upstream per-file SPDX and provenance boundaries. Do not bundle or redistribute Apple binaries, macOS system images, trust caches, signing keys, or user trust material. Architecture portability does not change these obligations.

## Support statement

Architecture/hardware-agnostic framework design is a goal; universal hosted-XNU runtime support is not an assumption. Each architecture and hardware profile must earn its own support state through reproducible evidence.

## Host operating-system boundary

The current project is specifically an XNU-on-Linux design. Its FKI and XNU modules, Linux host calls, module ABI, memory/CMA services, CPU-thread model, and boot/lifecycle tooling depend on a Linux host. Making the control plane and capability schema portable does **not** make these kernel modules portable to FreeBSD or ravynOS.

- **Linux host:** the existing xnulinux execution lane; qualify each Linux kernel/hardware profile independently.
- **FreeBSD host:** unsupported by this architecture. A native FreeBSD host adapter would require a separately designed host-services interface and kernel integration; it is not achieved by renaming or forking the Linux modules.
- **ravynOS:** a distinct native Darwin/XNU operating-system target with its own kernel, kernel extensions, SDK/build graph, root layout, and EFI boot flow. xnulinux's Linux-hosted XNU module is not a ravynOS component.
- **Portable reuse:** schemas, source/provenance metadata, static analysis, and unprivileged tools may be shared only after their OS assumptions and licenses are audited.

Do not create freebsd-xnu or RavynOS-xnu forks of xnulinux as a substitute for those distinct architectures. A future FreeBSD-native XNU effort would need its own scoped technical proposal; ravynOS should integrate through its native upstream project and build system.
