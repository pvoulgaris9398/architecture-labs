# Infrastructure and networking

**Status:** In progress — discovery and baseline characterization.

## Question

Can a heterogeneous home lab achieve explicit, auditable, default-deny inbound
access and predictable recovery using local infrastructure rather than cloud
network security groups?

The hypothesis is that named traffic flows, host firewall rules and explicit
container exposure can provide comparable access-control intent. Host rules do
not provide the same independent enforcement boundary as a cloud NSG.

## Layout

| Path | Purpose |
| --- | --- |
| `STATE.md` | Public, sanitized progress and next actions |
| `docs/network-policy.md` | Proposed policy, controls and acceptance checks |
| `docs/windows-openssh.md` | Windows SSH installation and verification |
| `scripts/inventory.py` | Read-only Linux inventory, JSON to stdout |
| `scripts/collect.py` | SSH collection, validation and timestamped local snapshots |
| `scripts/audit-security.sh` | Elevated read-only host firewall/SSH and Docker audit |
| `tests/` | Offline collector tests |
| `local/STATE.md` | Private machine-specific history (ignored) |
| `local/inventory/` | Private, dated evidence (ignored) |

## Reproduce discovery

Prerequisites: Python 3.9+ on the collecting machine and Linux targets, OpenSSH
client/server, a working SSH alias or account and a previously verified host key.
No packages are installed by these scripts. Missing commands and permission
failures are recorded rather than interpreted as absent hardware or services.

Run from this lab directory in Bash (Git Bash on Windows):

```bash
# Collect one authorized Linux host. Substitute your own existing SSH alias.
python scripts/collect.py node-a

# Or specify a separate inventory label and SSH login.
python scripts/collect.py node-b --target user@node-b.example

# On a Linux node itself, run the inventory without SSH.
python3 scripts/inventory.py
```

Every successful SSH capture produces a new UTC-timestamped JSON file under
`local/inventory/<label>/`. The script checks the schema version and Linux
identity before saving. Review the reported hostname against the intended node.
Raw data includes network addresses, service names and hardware details; do not
publish it. Root-only firewall data may be unavailable to an ordinary SSH user.
If needed, run the collector locally with authorized elevated privileges and
store the resulting JSON privately; do not grant access just for discovery.

For an elevated, read-only security baseline, use an existing verified
SSH alias and a local SSH agent with the authorized key loaded:

```bash
bash -n scripts/audit-security.sh
bash scripts/audit-security.sh node-a
```

The script prompts for the remote sudo password if required and saves raw
output to `local/security/`. Command failures are recorded; missing tools
are not proof of absent controls. No firewall or Docker settings are changed.

Windows nodes will use a separate native inventory adapter; the Linux collector
is not a Windows inventory script. Record Windows evidence privately until that
adapter is implemented.

## Validate

No build or container runtime is required. From this directory:

```bash
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
python scripts/collect.py --help
git diff --check
```

The standard-library scripts use four-space indentation and PEP 8 naming.
The offline tests validate command-output handling and snapshot structure;
live smoke testing requires a reachable authorized Linux target.
The configuration validation for this phase is review of the proposed
[network policy](docs/network-policy.md), not application of firewall rules.

## Experiment design

- Baseline: hardware, software, addressing, listeners, firewall, container
  publishing, boot/power behavior and existing authorized connections.
- Change one control at a time; preserve the same source, destination, port,
  address family and test conditions before and after.
- Workload: lightweight connection checks from an allowed and a denied source,
  an authorized application request, and separately approved recovery tests.
- Success: approved traffic works; unapproved new inbound TCP/UDP traffic is
  blocked on applicable paths; SSH survives; policy persists after reboot;
  diagnostics explain failures.
- Evidence: record UTC time, versions, node role, source and destination,
  expected/actual result, and relevant logs in ignored local storage.
- Limitations: no independent network enforcement yet; same-LAN trust,
  IPv6, Docker forwarding and power failures require distinct verification.

No services or containers are deployed by the scripts. Multiple labs can run
concurrently; discovery does not allocate ports or modify other labs.
Cleanup requires no infrastructure changes. Retain private snapshots until
the owner approves deletion.
