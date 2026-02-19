#!/usr/bin/env python3
"""
Quick introspection helper for wb-mqtt-serial templates.

Usage:
  python3 scripts/template_summary.py path/to/template.json

Prints a compact JSON summary to stdout:
- device_type
- device.id (base id)
- device.name
- channels: list of {name, id}
"""

import json
import sys
from pathlib import Path


def die(msg: str, code: int = 2) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        die("Usage: template_summary.py <template.json>", 0 if len(sys.argv) != 2 else 0)

    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"Template not found: {path}")
    except json.JSONDecodeError as e:
        die(f"Invalid JSON: {path}: {e}")

    device = data.get("device") if isinstance(data, dict) else None
    channels = []
    if isinstance(device, dict):
        ch = device.get("channels")
        if isinstance(ch, list):
            for item in ch:
                if not isinstance(item, dict):
                    continue
                channels.append(
                    {
                        "name": item.get("name"),
                        "id": item.get("id"),
                    }
                )

    out = {
        "template_file": str(path),
        "device_type": data.get("device_type") if isinstance(data, dict) else None,
        "device": {
            "id": device.get("id") if isinstance(device, dict) else None,
            "name": device.get("name") if isinstance(device, dict) else None,
        },
        "channels": channels,
    }
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

