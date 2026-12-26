# Infrastructure and networking lab guidance

- Keep actual hostnames, addresses, MACs, service inventories, SSH details and raw
  snapshots under ignored `local/`. Track only sanitized examples and conclusions.
- Never collect private keys, credentials, full process command lines or environment dumps.
- Discovery is read-only. Do not install packages, change network settings, restart
  services, change BIOS or apply firewall rules without separate approval.
- Preserve SSH access: require a verified management source, console/recovery access,
  rollback plan and a second successful connection before closing the first session.
- Keep host and container ingress controls separate until both are validated.
- Update `STATE.md` and `local/STATE.md` when evidence or decisions change.
