#!/usr/bin/env python3
"""Generate local flat register maps and index markdown for wb-mqtt skill."""

from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

SECTIONS = [
    (
        "Модули аналоговых и дискретных входов",
        [
            ("WB-M1W2 (actual)", "https://wiki.wirenboard.com/wiki/M1W2_Registers", "m1w2_registers.flat.md"),
            ("WB-M1W2 (legacy)", "https://wiki.wirenboard.com/wiki/M1W2_Registers_fw_4.30", "m1w2_registers_fw_4_30.flat.md"),
            ("WB-MAI6", "https://wiki.wirenboard.com/wiki/WB-MAI6_Modbus_Registers", "wb-mai6_modbus_registers.flat.md"),
            ("WB-MAI2-mini/CC", "https://wiki.wirenboard.com/wiki/MAI2-mini/CC_Registers", "mai2-mini_cc_registers.flat.md"),
            ("WB-MCM8", "https://wiki.wirenboard.com/wiki/MCM8_Registers", "mcm8_registers.flat.md"),
        ],
    ),
    (
        "Модули аналоговых выходов и диммеры",
        [
            ("WB-MAO4", "https://wiki.wirenboard.com/wiki/WB-MAO4_Registers", "wb-mao4_registers.flat.md"),
            ("WB-MD / WB-MDM3", "https://wiki.wirenboard.com/wiki/WB-MDM3_Registers", "wb-mdm3_registers.flat.md"),
            ("WB-LED (ex WB-MRGBW-D)", "https://wiki.wirenboard.com/wiki/WB-LED_Modbus_Registers", "wb-led_modbus_registers.flat.md"),
            ("WB-MRGBW-D (legacy page)", "https://wiki.wirenboard.com/wiki/WB-MRGBW-D_Modbus_Registers_v.3", "wb-mrgbw-d_modbus_registers_v3.flat.md"),
        ],
    ),
    (
        "Модули реле",
        [
            ("WB-MR (WB-MR3/WB-MR6/WB-MR11/WB-MR14)", "https://wiki.wirenboard.com/wiki/Relay_Module_Modbus_Management", "relay_module_modbus_management.flat.md"),
            ("WB-MRWM2", "https://wiki.wirenboard.com/wiki/WB-MRWM2_Modbus_Management", "wb-mrwm2_modbus_management.flat.md"),
        ],
    ),
    (
        "Счетчики и измерители ([сводная таблица](https://wiki.wirenboard.com/wiki/Power_Meter_Measuring_Registers))",
        [
            ("WB-MAP12E", "https://wiki.wirenboard.com/wiki/WB-MAP12E_Data_Registers", "wb-map12e_data_registers.flat.md"),
            ("WB-MAP12H", "https://wiki.wirenboard.com/wiki/WB-MAP12H_Data_Registers", "wb-map12h_data_registers.flat.md"),
            ("WB-MAP6S", "https://wiki.wirenboard.com/wiki/WB-MAP6S_Data_Registers", "wb-map6s_data_registers.flat.md"),
            ("WB-MAP3H", "https://wiki.wirenboard.com/wiki/WB-MAP3H_Data_Registers", "wb-map3h_data_registers.flat.md"),
            ("WB-MAP3E (FW 2.x)", "https://wiki.wirenboard.com/wiki/WB-MAP3E_Data_Registers_v.2", "wb-map3e_data_registers_v2.flat.md"),
            ("WB-MWAC v.2", "https://wiki.wirenboard.com/wiki/MWAC_v.2_Registers", "mwac_v2_registers.flat.md"),
        ],
    ),
    (
        "Интерфейсы и конвертеры",
        [
            ("WB-MIO", "https://wiki.wirenboard.com/wiki/WB-MIO-Modbus-Registers", "wb-mio_modbus_registers.flat.md"),
        ],
    ),
    (
        "Специализированные модули",
        [
            ("WB-MS v.2", "https://wiki.wirenboard.com/wiki/WB-MS_v_2_registers", "wb-ms_v2_registers.flat.md"),
            ("WB-MIR v.2", "https://wiki.wirenboard.com/wiki/WB-MIR_v2_Registers", "wb-mir_v2_registers.flat.md"),
            ("WB-MSW v.4", "https://wiki.wirenboard.com/wiki/WB-MSWv_4_registers", "wb-mswv_4_registers.flat.md"),
        ],
    ),
    (
        "Холодильное оборудование (WB-REF)",
        [
            ("WB-REF-U", "https://wiki.wirenboard.com/wiki/WB-REF-U_Modbus_Registers", "wb-ref-u_modbus_registers.flat.md"),
            ("WB-REF-U-CR (Carel PYEZ/PJEZ)", "https://wiki.wirenboard.com/wiki/WB-REF-U-CR_Modbus_Registers", "wb-ref-u-cr_modbus_registers.flat.md"),
        ],
    ),
    (
        "Источники питания",
        [
            ("WB-UPS v.3", "https://wiki.wirenboard.com/wiki/WB-UPS_v.3_Registers", "wb-ups_v3_registers.flat.md"),
        ],
    ),
]


def render_index(today: dt.date) -> str:
    lines: list[str] = []
    lines.append("# Modbus Register Maps (Wiren Board devices)")
    lines.append("")
    lines.append("Полная информация о modbus регистрах устройств Wiren Board")
    lines.append("")
    lines.append(f"> Файл сгенерирован: {today.isoformat()}.")
    lines.append("")

    for section_name, items in SECTIONS:
        lines.append(f"## {section_name}")
        lines.append("")
        for label, url, fname in items:
            lines.append(f"- {label}: [registers/{fname}](registers/{fname})")
            #lines.append(f"  Source: {url}")
        lines.append("")

    lines.append("## Если устройства нет в списке")
    lines.append("")
    lines.append("1. Ищи на wiki.wirenboard.com страницу по модели устройства (например `WB-MAO4`, `WB-MRWM2`, `WB-MAP3E`).")
    lines.append("2. На странице смотри разделы вроде `Register map`, `Modbus registers`, `Карта регистров`, `Таблица Modbus-регистров`.")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate local register maps and index markdown.")
    parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    converter = root / "tools" / "wiki_to_flat_md.py"
    refs_dir = root / "skills" / "wb-mqtt" / "references"
    out_dir = refs_dir / "registers"
    index_path = refs_dir / "modbus-register-maps.md"

    print(f"Using converter: {converter}")
    print(f"Output directory: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    all_pages = [item for _, items in SECTIONS for item in items]
    total = len(all_pages)
    failures: list[tuple[str, str]] = []
    for idx, (label, url, fname) in enumerate(all_pages, start=1):
        out_file = out_dir / fname
        print(f"[{idx}/{total}] Exporting {label}: {url} -> {out_file}")
        cmd = [
            sys.executable,
            str(converter),
            "--insecure",
            "--url",
            url,
            "--out",
            str(out_file),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"[{idx}/{total}] FAILED: {label}")
            failures.append((url, proc.stderr.strip() or proc.stdout.strip()))
        else:
            print(f"[{idx}/{total}] OK: {label}")

    print(f"Writing index: {index_path}")
    index_path.write_text(render_index(dt.date.today()), encoding="utf-8")

    if failures:
        print(f"Done with errors: {len(failures)} failed, {total - len(failures)} succeeded.")
        print("Some pages failed to export:", file=sys.stderr)
        for url, err in failures:
            print(f"- {url}: {err}", file=sys.stderr)
        return 1

    print(f"Done: {total}/{total} pages exported.")
    print(index_path)
    print(out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
