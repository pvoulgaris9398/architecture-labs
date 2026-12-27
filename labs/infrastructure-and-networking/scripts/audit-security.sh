#!/usr/bin/env bash
# Read-only elevated audit of one authorized Linux host.
set -euo pipefail

if [[ $# -ne 1 || ! "$1" =~ ^[a-zA-Z0-9][a-zA-Z0-9_.@-]{0,127}$ ]]; then
    echo "Usage: bash scripts/audit-security.sh <ssh-alias-or-user@host>" >&2
    exit 2
fi

node=$1
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
umask 077
mkdir -p local/security
stamp=$(date -u +%Y%m%dT%H%M%SZ)
output="local/security/${node}-audit-${stamp}.txt"
# Never overwrite an earlier audit, even when two runs share a timestamp.
(set -o noclobber; : > "$output")

read -r -d '' remote <<'REMOTE' || true
export LC_ALL=C
printf "=== CONNECTION ===\n"
hostname
printf "%s\n" "$SSH_CONNECTION"
printf "=== BOOT ID ===\n"
cat /proc/sys/kernel/random/boot_id
sudo sh -c '
    export PATH=/usr/sbin:/usr/bin:/sbin:/bin:$PATH LC_ALL=C
    probe() {
        printf "\n=== %s ===\n" "$*"
        "$@"
        rc=$?
        printf "Exit status: %s\n" "$rc"
    }
    probe ufw status verbose
    probe ufw show added
    probe grep -E "^(IPV6|DEFAULT_(INPUT|OUTPUT|FORWARD)_POLICY)=" /etc/default/ufw
    probe cat /etc/ufw/before.rules /etc/ufw/after.rules /etc/ufw/before6.rules /etc/ufw/after6.rules
    probe nft list ruleset
    probe iptables-save
    probe ip6tables-save
    probe sshd -T
    probe ss -lntup
    probe systemctl is-enabled ufw docker
    probe systemctl is-active ufw docker
' || exit $?
printf "\n=== USER DOCKER CONTEXT ===\n"
docker context show
printf "\n=== NATIVE DOCKER ENGINE ===\n"
docker --host unix:///var/run/docker.sock version
printf "\n=== NATIVE CONTAINERS ===\n"
docker --host unix:///var/run/docker.sock ps -a --format '{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
REMOTE

# Allocate a remote TTY for sudo; SSH itself uses a verified key/host key.
# tee preserves the raw output; pipefail exposes SSH/tee failures.
ssh -4 -tt -o BatchMode=yes -o ControlPath=none \
    -o StrictHostKeyChecking=yes -o PreferredAuthentications=publickey \
    -- "$node" "$remote" | tee "$output"
printf '\nSaved audit: %s\n' "$output"
