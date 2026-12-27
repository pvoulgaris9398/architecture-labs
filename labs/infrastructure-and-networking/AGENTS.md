---
title: "Infrastructure and Networking Agent Guidance"
description: "Canonical coding-agent instructions for Infrastructure and Networking."
type: "agent-guidance"
scope: "labs/infrastructure-and-networking"
tags: ["architecture-labs", "infrastructure", "networking", "security", "linux", "windows", "ssh", "docker", "agent-guidance"]
---

# Infrastructure and networking lab guidance

- Keep actual hostnames, addresses, MACs, service inventories, SSH details and raw
  snapshots under ignored `local/`. Track only sanitized examples and conclusions.
- Never collect private keys, credentials, full process command lines or environment dumps.
- Discovery is read-only. Do not install packages, change network settings, restart
  services, change BIOS or apply firewall rules without separate approval.
- Preserve SSH access: require a verified management source, console/recovery access,
  rollback plan and a second successful connection before closing the first session.
- Keep host and container ingress controls separate until both are validated.
- Read `STATE.md`, `local/STATE.md` and `docs/network-policy.md` before resuming.
- Update `STATE.md` and `local/STATE.md` when evidence or decisions change. Keep the
  public and private handoff status consistent without exposing machine-specific evidence.
