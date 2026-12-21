# IES backend integration — XnuLinux

## Decision
XnuLinux consumes the Incus Engine Subsystem (IES) through a family-owned adapter. IES/AIE supplies the common Incus-facing target, image/test and runtime contract; XnuLinux retains ownership of XNU source selection, Darwin build inputs, SDK/toolchain identity, kernel configuration, platform ABI, boot chain, signing, entitlements, firmware/device-tree constraints, artifact provenance and support claims.

The shared architecture is proposed in [IES PR #26](https://github.com/Interested-Deving-1896/Incus-Engine-Subsystem/pull/26). That PR and IES Runtime v1/AIE work are draft and unmerged. This file is a consumer contract, not a working Incus backend.

## Target adapters
- **macOS:** map a fully declared macOS target to the IES macOS toolkit and AIE image/test provider only when the exact Incus VM/image capability is declared and qualified. Record host/guest architecture, macOS release, boot/image format, required firmware and signing state.
- **iOS:** keep as a distinct target. No iOS Incus guest boot, simulator, device or signing capability is inferred from macOS support. Adapter remains blocked pending a dedicated supported execution backend and real target evidence.
- **iPadOS:** same isolation as iOS; no boot, simulator, device, firmware, signing or artifact compatibility is inferred from macOS or iOS.

## Required pipeline
1. XnuLinux build pipeline resolves immutable source/toolchain/SDK/configuration revisions.
2. BDFS provides the declared build environment and filesystem namespace where applicable.
3. XnuLinux backend emits a target descriptor and immutable build artifact with digest and provenance.
4. IES/AIE performs side-effect-free capability resolution and, only when qualified, disposable image/VM staging and boot/test.
5. Evidence binds source, toolchain, configuration, artifact digest, target, IES provider version, image/instance/operation IDs, execution mode, test results and cleanup state.
6. Promotion is a separate reviewed action. FSA owns Git synchronization; an IES production artifact/guest backend remains disabled until independently qualified and explicitly authorized.

## Safety and status
Unknown capabilities fail closed. No production fallback, host mutation, arbitrary command forwarding, force-push, auto-merge, cross-target artifact reuse or signing/entitlement bypass. macOS, iOS and iPadOS have independent status records. Current status for every target is contract-only; validation is not-run; production is disabled. A passing XnuLinux contract CI run is not an OS build/boot result.