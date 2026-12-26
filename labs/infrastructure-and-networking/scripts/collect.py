"""Collect Linux inventory over an existing SSH connection."""

import argparse
import datetime
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def validate_snapshot(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported inventory schema")
    identity = data.get("identity")
    if (not isinstance(identity, dict) or identity.get("system") != "Linux"
            or not isinstance(identity.get("hostname"), str)
            or not identity["hostname"]):
        raise ValueError("Missing Linux identity")
    timestamp = datetime.datetime.fromisoformat(data["captured_at_utc"])
    if timestamp.utcoffset() != datetime.timedelta(0):
        raise ValueError("Capture timestamp must be UTC")
    for section in ("hardware", "network", "security", "services", "power"):
        if not isinstance(data.get(section), dict):
            raise ValueError(f"Missing inventory section: {section}")
    return data


def collect_remote(target):
    source = (ROOT / "scripts" / "inventory.py").read_bytes()
    result = subprocess.run(
        ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
         "-o", "StrictHostKeyChecking=yes", "--", target, "python3", "-"],
        input=source, capture_output=True, timeout=240, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace").strip()
                           or f"SSH exited {result.returncode}")
    return validate_snapshot(json.loads(result.stdout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", help="Private snapshot directory label / SSH alias")
    parser.add_argument("--target", help="Existing SSH alias or user@host")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.label):
        parser.error("Label must be 1–64 letters, digits, underscores or hyphens")
    target = args.target or args.label
    if not target or target.startswith("-") or any(c.isspace() for c in target):
        parser.error("Target must be one SSH alias or user@host")
    try:
        data = collect_remote(target)
        data["collection"] = {"method": "ssh", "target": target,
                              "label": args.label}
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y%m%dT%H%M%S%fZ")
        directory = ROOT / "local" / "inventory" / args.label
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{stamp}.json"
        with path.open("x", encoding="utf-8", newline="\r\n") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
    except (OSError, ValueError, KeyError, TypeError, RuntimeError,
            subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Collection failed: {exc}\n")
    print(f"Captured {data['identity']['hostname']}: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
