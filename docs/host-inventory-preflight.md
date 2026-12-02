# xnulinux host inventory preflight

Run the non-privileged inventory helper from a checked-out xnulinux source tree:

```sh
python3 scripts/xnulinux-host-profile.py --output /tmp/xnulinux-host-profile.json
```

The helper reads Linux host metadata, `/proc/cpuinfo`, memory/page-size counters, the kernel release and conventional matching kernel-header paths. It does not load modules, reserve memory, alter kernel settings, install packages, or probe hardware through privileged interfaces.

The output follows the BDFS-owned `schemas/xnulinux-platform-capability.schema.json` contract (BDFS PR #212). Pass `--source-revision` when running outside a Git checkout. Validate the generated document from a BDFS checkout with:

```sh
python3 scripts/bdfs-validate-manifests.py \
  --schema-kind xnulinux \
  --document /tmp/xnulinux-host-profile.json
```

**Important:** the generated profile is always `candidate`. A detected CPU feature, memory amount, or header directory does not prove that xnulinux builds, boots, or runs on that host. The 8 GiB XNU reservation is the documented reference reservation, not a memory reservation performed by this helper. GPU, DRM, storage, network, input and display qualification require separate adapter-specific tests and evidence.

BDFS also maintains the authoritative inventory adapter at `scripts/bdfs-xnulinux-inventory.py` in the BDFS repository. Prefer that adapter for canonical platform profiles; this xnulinux helper is a local developer preflight convenience and follows the same schema contract.
