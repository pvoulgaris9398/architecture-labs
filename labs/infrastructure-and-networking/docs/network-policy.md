# Proposed network security policy

**Status:** Proposed; not applied.

## Intent

Use the Azure NSG model as a design analogy: explicit source, destination,
protocol, port, direction and action, with stateful handling of replies.
Unlike Azure's default intra-virtual-network allow rule, this lab targets
default-deny unsolicited inbound traffic even between LAN peers.

| Flow | Direction | Source | Destination | Port/protocol | Target |
| --- | --- | --- | --- | --- | --- |
| SSH administration | Inbound | Approved management addresses | Linux hosts | TCP 22 | Allow |
| Established/related replies | Both | Existing authorized flows | Peer | Stateful | Allow |
| Local discovery | Inbound | Local link only | Approved physical interfaces | UDP 5353 | Conditional |
| Database | Inbound | Approved application clients only | Database endpoint | TCP 5432 | Deny until required |
| Database admin UI | Inbound | Approved administrators only | Admin endpoint | Deployment-specific | Prefer loopback/SSH tunnel |
| Remote desktop | Inbound | Approved administrators only | Designated nodes | Deployment-specific | Deferred |
| SMB/NFS/printing | Inbound | None by default | All hosts | Service-specific | Deny until approved |
| Telemetry scrape | Inbound | Approved collector | Designated exporter | Deployment-specific | Deferred |
| Other new inbound | Inbound | Any | All hosts | All | Deny |
| Updates, DNS, time and required clients | Outbound | Lab hosts | Required destinations | As needed | Allow initially |

Retain required loopback, DHCP, IPv6 neighbor discovery and essential ICMP
control traffic; do not indiscriminately block these protocols. Finalize IPv4
and IPv6 policy together. Source IP allowlists are not cryptographic identity;
retain SSH key authentication and evaluate network segmentation later.

## Name resolution

Use stable DHCP reservations or verified static addressing. Keep actual
mapping in the private inventory. Start with hosts files and consider local
DNS for `home.arpa` when maintaining mappings becomes burdensome.
Keep mDNS `.local` separate from unicast `home.arpa`; limit advertisements
to intended interfaces. Host aliases do not enforce network access.

## Implementation sequence

1. Capture listeners, routes, effective SSH settings, firewall backend and
   Docker port publishing. Identify the management source and console access.
2. Record required flows, including legitimate dependencies and recovery
   paths. Choose a firewall backend per host; avoid stacking conflicting tools.
3. Back up the effective rules and service configurations, record a tested
   rollback method, and retain an existing SSH session and local recovery path.
4. Explicitly allow management, verify a second SSH session, then impose
   default-deny on a pilot host after approval. Recheck both address families.
5. Review unnecessary services for dependencies before disabling them.
   Do not remove packages, volumes or databases as part of ingress hardening.
6. Restrict container ports: prefer internal-only services, loopback bindings
   or deliberately scoped host publication, with appropriate forwarding policy.
   Test off-host connectivity even when the host firewall reports deny.
7. Verify allowed/denied connections from authorized test clients, persist rules,
   and repeat after an approved reboot. Roll back if critical access is lost.

Docker bridge publishing can bypass UFW input filtering. The correct forwarding
control depends on the installed Docker firewall backend; inspect it before
selecting a rule chain or nftables policy. Do not disable Docker's firewall
management as a shortcut.

## Acceptance evidence

Record source, target, address family, protocol, port, expected/actual outcome,
UTC timestamp, firewall/backend versions and any relevant rule counters.
Separate service-disabled results from firewall-denied results.
Test direct LAN, container-published and any routed paths separately.

## References

- [Azure NSG overview](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)
- [Azure network segmentation](https://learn.microsoft.com/en-us/azure/well-architected/security/networking)
- [Docker packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/)
