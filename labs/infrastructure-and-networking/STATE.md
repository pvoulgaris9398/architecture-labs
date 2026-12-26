# Current state

**As of:** 2026-12-26  
**Status:** In progress

## Known baseline

- A Raspberry Pi 5 serves as the initial ARM64 Linux node. Wi-Fi networking,
  SSH and physical-interface mDNS were previously verified; Docker and several
  additional service listeners were observed.
- Two older headless Linux Mint laptops are available. Both have failed
  batteries; their reported power-restoration behavior differs.
- Two Windows development machines are available for AI workloads.
- Machine-specific details and provenance are retained in ignored
  `local/STATE.md` rather than published in this public repository.
- Read-only Linux discovery is implemented and offline tests pass.
- The management workstation's hosts file contains the expected laptop
  aliases. SSH attempts from the managed execution environment failed
  (name resolution and direct TCP permission errors); no live snapshots yet.

## Decisions

- Start with SSH-driven inventory and timestamped JSON, not configuration management.
- Default-deny unsolicited inbound traffic, with explicit source-scoped exceptions.
- Evaluate Docker forwarding independently of host firewall rules.
- Keep printing disabled as a target; defer file sharing and virtualization
  until their requirements are established.
- Retain existing SSH access and defer remote desktop removal until reviewed.
- No assumptions about exact RAM, storage, GPU/NPU, or current firewall state.
- No service, power or network changes made during initial repository setup.

## Next actions

1. Capture current inventory of the Pi and both Linux laptops.
2. Confirm actual hostnames, DNS/hosts aliases, stable addresses and SSH source(s).
3. Review the full listener and container exposure matrix, including IPv6.
4. Approve explicit ingress requirements and recovery plan per node.
5. Apply and verify one control at a time on the chosen pilot node.
6. Evaluate CPU/GPU/NPU suitability, UPS monitoring and telemetry exporters.
7. Add Windows inventory and explore virtualization/dual boot only after baseline.

No security or recovery measurement has yet established the hypothesis.
