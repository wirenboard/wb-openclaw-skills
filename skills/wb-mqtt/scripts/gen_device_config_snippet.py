#!/usr/bin/env python3
"""
Generate a minimal device snippet for /etc/wb-mqtt-serial.conf from a template.

This is intentionally conservative: it only emits device_type, slave_id and the
channel name list (enabled=true), because config schemas can vary between setups.

Usage:
  python3 scripts/gen_device_config_snippet.py template.json --slave-id 1
"""

import argparse
import json
import sys
from pathlib import Path


def die(msg: str, code: int = 2) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"Template not found: {path}")
    except json.JSONDecodeError as e:
        die(f"Invalid JSON: {path}: {e}")


def main() -> None:
    p = argparse.ArgumentParser(description="Generate wb-mqtt-serial device snippet from template.")
    p.add_argument("template_json", help="Path to compiled template JSON (.json)")
    p.add_argument("--slave-id", type=int, required=True, help="Modbus slave id")
    p.add_argument(
        "--no-channels",
        action="store_true",
        help="Do not emit channels[] even if template contains device.channels",
    )
    args = p.parse_args()

    path = Path(args.template_json)
    data = load_json(path)

    if not isinstance(data, dict):
        die("Template root must be a JSON object")

    device_type = data.get("device_type")
    if not isinstance(device_type, str) or not device_type:
        die("Template must contain non-empty string field: device_type")

    device = data.get("device")
    channels = []
    if not args.no_channels and isinstance(device, dict):
        ch = device.get("channels")
        if isinstance(ch, list):
            for item in ch:
                if not isinstance(item, dict):
                    continue
                name = item.get("name")
                if isinstance(name, str) and name:
                    channels.append({"name": name, "enabled": True})

    snippet = {
        "device_type": device_type,
        "slave_id": args.slave_id,
    }
    if channels:
        snippet["channels"] = channels

    json.dump(snippet, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
