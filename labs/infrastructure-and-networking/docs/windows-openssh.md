# Windows OpenSSH Server setup

**Status:** Installation, running service and wildcard TCP 22 listeners
observed on one Windows 11 workstation. All firewall profiles default
to block inbound and allow outbound. The SSH allow rule applies only to
Private networks with unrestricted addresses; the active Wi-Fi profile is
Public. The owner subsequently scoped the existing rule to the approved
IPv4 source and destination, with Public and Private profile applicability.
The effective rule and approved-source TCP 22 connectivity were verified.
SSH public-key authentication and a private SCP transfer were subsequently
successful. Destination file count matched the source; independent content
hash comparison was not performed. Denied-source/IPv6 tests and normal
reboot persistence remain pending.

## Install from the local console

Use an elevated PowerShell terminal. Check the optional Windows features:

```powershell
Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH*'
```

If OpenSSH Server is not installed, and installation is approved:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
```

Windows can automatically create and enable the inbound TCP 22 rule
`OpenSSH-Server-In-TCP` during installation. Inspect and restrict it to the
approved management sources before exposing the service; do not assume it
is source-scoped. Use a trusted local console and avoid exposure to untrusted
networks during setup.

## Verify service and firewall

Run the following read-only checks in elevated PowerShell:

```powershell
Get-Service sshd
Get-CimInstance Win32_Service -Filter "Name='sshd'" |
    Select-Object Name, State, StartMode
Get-NetTCPConnection -LocalPort 22 -State Listen
Get-NetConnectionProfile
Get-NetFirewallProfile -PolicyStore ActiveStore |
    Select-Object Name, Enabled, DefaultInboundAction, DefaultOutboundAction

$rule = Get-NetFirewallRule -PolicyStore ActiveStore -Name OpenSSH-Server-In-TCP
$rule | Select-Object Name, Enabled, Direction, Action, Profile
$rule | Get-NetFirewallAddressFilter
$rule | Get-NetFirewallPortFilter
```

If the service is stopped, start it only after reviewing the ingress rules
and approving the change:

```powershell
Start-Service sshd
```

After source restrictions and connectivity have been validated, automatic
startup may be enabled if persistent SSH access is desired:

```powershell
Set-Service -Name sshd -StartupType Automatic
```

Do not disable Windows Defender Firewall or change the network profile merely
to make SSH work. Review all applicable inbound allow/block rules, source
addresses, profiles and IPv4/IPv6 scope before applying a change.

## Test from an approved client

From Git Bash on the client (replace the documentation address and account):

```bash
powershell.exe -NoProfile -Command \
  'Test-NetConnection -ComputerName 192.0.2.10 -Port 22'
```

A ping timeout does not establish TCP failure. If diagnostic echo access
is approved, scope an independent ICMPv4 type 8 inbound allow rule to the
approved client and local destination. For example (documentation
addresses only):

```powershell
New-NetFirewallRule -Name Lab-ICMPv4-Echo-In-Management `
    -Direction Inbound -Action Allow -Protocol ICMPv4 -IcmpType 8 `
    -LocalAddress 192.0.2.10 -RemoteAddress 192.0.2.20 -Profile Public,Private
```

Test allowed and denied sources separately; disable that named rule to
roll back. The owner verified echo replies using the reserved address,
short hostname and home.arpa alias; effective ICMP rule scope and denied
sources remain pending.

Test TCP separately, then verify
the SSH host key using a trusted local-console fingerprint. Configure public
key authentication and test a fresh key-only connection before relying on
SSH for file transfers. Do not copy private keys between workstations.

Windows OpenSSH distinguishes standard users from administrator-group
members in its default configuration. Inspect sshd_config: standard users
normally use their profile's .ssh/authorized_keys, while the administrator
Match block uses the shared ProgramData/ssh/administrators_authorized_keys
file. Check actual membership with the native Windows whoami.exe /groups
(explicit System32 executable path if invoked from Git Bash). Verify the
effective key path and ACLs before installing a public key. The shared
administrator file is privileged; do not use it for routine non-admin
accounts. For a newly created administrator key file, use a local elevated
PowerShell terminal and authorize only the approved public key. Remove
inherited ACL entries and grant access to the built-in Administrators and
SYSTEM groups. For example, before writing the approved key to a new file:

```powershell
$file = "$env:ProgramData\ssh\administrators_authorized_keys"
# Only for a new file; inspect existing files instead of overwriting them.
New-Item -ItemType File -Path $file -ErrorAction Stop
icacls.exe $file /inheritance:r /grant:r "*S-1-5-32-544:F" "*S-1-5-18:F"
```

Verify ACL command success before adding the public key as a single ASCII
line. Compare its fingerprint with the client's public-key fingerprint.
Do not grant broad permissions or restart sshd merely to add a key.
See [Microsoft key authentication guidance](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement).

Actual addresses and observations belong in ignored local/STATE.md. Verify
allowed and denied source paths, both address families as applicable, and
startup persistence separately. No firewall change is prescribed until the
effective rule and recovery access have been reviewed.

## Reference

- [Microsoft: Get started with OpenSSH Server for Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse?pivots=windows-11&tabs=powershell)
