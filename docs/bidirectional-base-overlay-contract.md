# Bidirectional Base–Overlay Contract

Status: proposed contract v1; enforcement is intentionally review-gated.

## Purpose

Keep a family base and its platform overlays mutually improving without turning distinct operating systems or downstream builds into interchangeable targets. Synchronization is bidirectional at the **change-proposal and contract level**. It is not an automatic bidirectional merge of source trees.

## Change flow

1. **Base → overlay (fan-out):** a base change is classified, checked against each overlay's declared capabilities and exclusions, then offered as an overlay-specific candidate change. Each overlay validates and accepts, adapts, or rejects it independently.
2. **Overlay → base (upstream contribution):** an overlay change is classified as shared/generalizable or target-specific. A shared fix may be proposed to the base with its evidence and provenance; target-specific changes remain in that overlay.
3. **Overlay → other overlays (cross-pollination):** never copy directly between sibling overlays. A candidate must first be reviewed and promoted into the base contract (or a versioned shared component); only then can it be fanned out independently to other eligible overlays.
4. **Base + overlay integration:** each consumer validates the combined base revision and overlay revision together. A passing base test alone does not establish that every overlay remains compatible.

## Classification and ownership

Every change proposal must carry:
- stable change ID and origin family/overlay;
- source repository, immutable commit, patch digest, and parent/base revision;
- classification: `base_shared`, `overlay_specific`, `candidate_shared`, `security_sensitive`, or `documentation_only`;
- affected paths, declared capabilities, required capabilities, exclusions, and license/provenance metadata;
- validation evidence, including tests not run and unknowns;
- intended direction and target overlays, with an explicit reason for each target.

Ownership rules:
- Base-owned interfaces, schemas, common orchestration, and family-wide fixes may be proposed to the base.
- Platform APIs, boot flows, firmware, signing, entitlements, drivers, kernel code, proprietary inputs, and target-only work remain overlay-owned unless an explicit compatibility review proves a safe abstraction.
- No change may broaden a target's support claim merely because it passed another target's tests.

## Safety and synchronization rules

- **PR-only promotion:** synchronization creates reviewable branches/PRs; it never force-pushes, auto-merges, or silently rewrites a consumer.
- **Fail closed:** missing provenance, floating source pins, unknown capabilities, license uncertainty, failed tests, or unresolved conflicts block propagation.
- **No silent patch loss:** conflicting or unappliable changes stop the affected proposal and produce a machine-readable report.
- **No feedback loops:** preserve the original change ID and lineage through every derived proposal; do not re-export a change to its origin or reapply an already-seen lineage.
- **Idempotency:** repeated processing of the same change ID, source revision, and target revision must not create duplicate proposals.
- **Selective fan-out:** target allowlists and deny-lists are evaluated per overlay; an excluded or incompatible target receives no proposal.
- **Security isolation:** security-sensitive changes use a restricted review path and are not generalized until the security owner approves the abstraction and disclosure timing.
- **Artifact isolation:** no cross-overlay artifact, binary, kernel, driver, firmware, key, or image reuse is implied or enabled by synchronization.

## Required state machine

`discovered → classified → evaluated → proposed → validated → accepted | rejected | blocked`

A proposal may be retried after its inputs change, but it must retain its original ID and record the new attempt. `accepted` means accepted by the target repository's normal review process; it does not mean merged or released.

## Required evidence

For each direction and target, record the source and destination revisions, change ID and lineage, classification, compatibility decision, policy version, patch digest, conflict report, CI/test environment and results, reviewer decision, and resulting commit/PR URL. Record `not_run`, `unknown`, and `blocked` explicitly; never convert them to success.

## Family-specific isolation

- **XnuLinux:** macOS, iOS, and iPadOS remain separate overlays. Shared XNU lineage does not establish identical APIs, boot paths, device trees, firmware, signing, entitlements, or artifacts.
- **NTLinux:** Windows, ReactOS, and LiberNT remain separate overlays. Do not infer kernel, binary, driver, or firmware compatibility.
- **GKILinux:** each downstream AOSP build remains an isolated overlay. GKI lineage does not make vendor modules, ABI/KMI, boot images, AVB keys, or proprietary components interchangeable.

## Implementation boundary

This document defines the synchronization contract; it does not claim that a cross-repository synchronization daemon or central canonical engine is deployed. Until that engine is implemented and version-pinned, repository adapters must treat this policy as a review specification and must not perform automatic propagation.
