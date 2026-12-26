"""Read-only Linux inventory; emit one JSON document to stdout."""

import datetime
import json
import os
import platform
import socket
import subprocess
from pathlib import Path


def probe(*args, parse_json=False):
    """Preserve failures and command provenance instead of guessing."""
    result = {"command": list(args)}
    try:
        run = subprocess.run(
            args, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=8, check=False,
            env={**os.environ, "LC_ALL": "C",
                 "PATH": os.environ.get("PATH", os.defpath) + ":/usr/sbin:/sbin"},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {**result, "status": "unavailable", "error": str(exc)}
    result.update(
        status="ok" if run.returncode == 0 else "failed",
        returncode=run.returncode,
        stderr=run.stderr.strip(),
        stdout=run.stdout.strip(),
    )
    if parse_json and run.returncode == 0:
        try:
            result["data"] = json.loads(run.stdout)
        except ValueError:
            result["status"] = "invalid_json"
    return result


def read_file(path):
    try:
        return {"status": "ok", "value": Path(path).read_text(
            encoding="utf-8", errors="replace").strip("\x00\n")}
    except OSError as exc:
        return {"status": "unavailable", "error": str(exc)}


def collect():
    if platform.system() != "Linux":
        raise SystemExit("Linux inventory must run on Linux.")
    return {
        "schema_version": 1,
        "captured_at_utc": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        "identity": {
            "hostname": socket.gethostname(),
            "system": platform.system(),
            "architecture": platform.machine(),
            "kernel": platform.release(),
            "effective_uid": os.geteuid(),
        },
        "hardware": {
            "board_model": read_file("/proc/device-tree/model"),
            "product_model": read_file("/sys/class/dmi/id/product_name"),
            "vendor": read_file("/sys/class/dmi/id/sys_vendor"),
            "bios_version": read_file("/sys/class/dmi/id/bios_version"),
            "os_release": read_file("/etc/os-release"),
            "cpu": probe("lscpu", "-J", parse_json=True),
            "memory": read_file("/proc/meminfo"),
            "storage": probe("lsblk", "-b", "-J", "-o",
                             "NAME,SIZE,TYPE,FSTYPE,MODEL,TRAN,ROTA,MOUNTPOINT",
                             parse_json=True),
            "filesystem_usage": probe("df", "-hT", "-l"),
            "pci_devices": probe("lspci", "-nn"),
            "usb_devices": probe("lsusb"),
            "nvidia": probe("nvidia-smi",
                            "--query-gpu=name,memory.total,driver_version",
                            "--format=csv,noheader"),
            "virtualization": probe("systemd-detect-virt"),
        },
        "network": {
            "addresses": probe("ip", "-j", "address", parse_json=True),
            "routes_v4": probe("ip", "-j", "-4", "route", parse_json=True),
            "routes_v6": probe("ip", "-j", "-6", "route", parse_json=True),
            "listeners": probe("ss", "-H", "-lntup"),
            "hosts": read_file("/etc/hosts"),
        },
        "security": {
            "ufw": probe("ufw", "status", "verbose"),
            "nftables": probe("nft", "list", "ruleset"),
            "iptables": probe("iptables", "-S"),
            "iptables_nat": probe("iptables", "-t", "nat", "-S"),
            "ip6tables": probe("ip6tables", "-S"),
            "ip6tables_nat": probe("ip6tables", "-t", "nat", "-S"),
            "ipv4_forwarding": read_file("/proc/sys/net/ipv4/ip_forward"),
            "ipv6_forwarding": read_file("/proc/sys/net/ipv6/conf/all/forwarding"),
            "ssh_effective": probe("sshd", "-T"),
        },
        "services": {
            "running": probe("systemctl", "list-units", "--type=service",
                             "--state=running", "--no-pager", "--no-legend"),
            "unit_files": probe("systemctl", "list-unit-files",
                                "--type=service", "--no-pager", "--no-legend"),
            "docker": probe("docker", "--host", "unix:///var/run/docker.sock",
                            "ps", "-a", "--format",
                            "{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"),
            "docker_networks": probe("docker", "--host",
                                     "unix:///var/run/docker.sock", "network",
                                     "ls", "--format", "{{.Name}}\t{{.Driver}}"),
            "docker_version": probe("docker", "--host",
                                    "unix:///var/run/docker.sock", "version"),
        },
        "power": {
            "uptime": read_file("/proc/uptime"),
            "pi_throttled": probe("vcgencmd", "get_throttled"),
            "pi_temperature": probe("vcgencmd", "measure_temp"),
            "pi_cpu_clock": probe("vcgencmd", "measure_clock", "arm"),
            "power_devices": probe("upower", "-e"),
            "power_supply": {
                device.name: {
                    field: read_file(device / field)
                    for field in ("type", "status", "online", "capacity",
                                  "energy_full", "energy_full_design")
                    if (device / field).exists()
                }
                for device in Path("/sys/class/power_supply").glob("*")
            },
        },
    }


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2, ensure_ascii=True))
