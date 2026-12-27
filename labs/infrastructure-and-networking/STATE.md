# Current state

**As of:** 2026-12-27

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
- Read-only Linux discovery is implemented; all three Linux nodes were
  inventoried successfully on 2026-12-26 from the management workstation.
- All three Linux host identities and reserved IPv4 addresses match the
  inventory snapshots. All have global IPv6 addresses and default routes.
- Two nodes publish PostgreSQL on IPv4 and IPv6 wildcard addresses; one
  additionally publishes its database administration UI. Reachability has
  not been tested. All three run SSH, Docker, and Samba.
- Elevated audit completed on the selected Linux pilot: UFW inactive,
  IPv4 and IPv6 host INPUT policies ACCEPT; Docker IPv4 forwarding DROP
  is distinct from host ingress filtering. SSH accepts public keys and
  passwords. Other nodes still need elevated audits.
- Pilot preflight confirmed a fresh public-key IPv4 connection from the
  desktop management workstation, no pending user rules, IPv6 enabled in
  UFW, input/forward defaults DROP and output ACCEPT. Owner confirmed
  physical console access. Two source-scoped IPv4 SSH allow rules are now
  staged and verified. Built-in rules include ICMP,
  DHCP, stateful replies, multicast mDNS and SSDP; review discovery
  exceptions separately from firewall activation.
- On 2026-12-27 the owner activated UFW on the pilot. Screenshot evidence
  confirms active status, persistent startup enablement, both scoped SSH
  rules, IPv4/IPv6 INPUT DROP and successful fresh desktop SSH. The local
  capture initially failed but was successfully repeated. Desktop IPv4
  TCP probe: SSH open; SMB/NetBIOS and WSD timed out while those services
  were still listening. This supports the intended host ingress policy.
  A non-management Linux peer also timed out connecting to SSH from its
  reserved IPv4 address. On IPv6 the same peer received an ICMP echo
  reply but TCP 22/139/445 timed out. Kernel logs corroborate IPv4 WSD
  and unauthorized IPv4/IPv6 SSH blocks. Both FORWARD policies DROP;
  Docker chains precede UFW forwarding and DOCKER-USER is empty. Native
  Docker Engine 29.3.1 is confirmed active; no running containers. The
  CLI context was corrected from an unavailable Docker Desktop socket
  to the native engine; plain Docker CLI access verified. A controlled
  reboot changed the boot ID; fresh desktop SSH succeeded, UFW active with
  both allow rules and IPv4/IPv6 INPUT DROP, native Docker active and CLI
  context retained. Post-reboot desktop TCP probe reproduced SSH open
  and SMB/NetBIOS/WSD timeouts. Owner reports the second management
  workstation is online; interactive passphrase-protected SSH succeeds.
  Debug shows server accepts the offered key but local agent has no loaded
  identities, so batch authentication could not unlock the key. Loading
  the existing key fixed batch login; screenshot verifies the second
  management source and successful key-only authentication. The pilot
  host firewall baseline is validated for the tested paths and reboot.

## Decisions

- Start with SSH-driven inventory and timestamped JSON, not configuration management.
- Default-deny unsolicited inbound traffic, with explicit source-scoped exceptions.
- Evaluate Docker forwarding independently of host firewall rules.
- Keep printing disabled as a target; defer file sharing and virtualization
  until their requirements are established.
- Retain SSH for management from the two reserved Windows workstations.
  Keep key-based authentication as the target; verify effective settings.
- No direct LAN or Internet PostgreSQL access: applications consume APIs;
  administrative SQL access uses authorized SSH tunnels as needed.
- Owner confirmed router DHCP reservations for all five machines.
- Defer remote desktop removal until reviewed.
- No service, power or network changes made during initial repository setup.

## Next actions

1. Run the reusable read-only elevated audit on the next Linux node;
   validate the helper in a normal Git Bash terminal. Both management
   sources now verified on the pilot. Keep container publishing separate.
2. Review the remaining nodes before applying approved host firewall
   changes, keeping Docker forwarding separate.
3. Validate database container persistence and dependencies before changing
   publishing; preserve data and test API/tunnel access.
4. Apply and verify one approved ingress control at a time, including IPv6.
5. Evaluate CPU/GPU/NPU suitability, UPS monitoring and telemetry exporters.
6. Add Windows inventory and explore virtualization/dual boot only after baseline.

Initial pilot IPv4 and IPv6 tests support the host ingress hypothesis;
full validation, including Docker forwarding and recovery, is incomplete.
