#!/usr/bin/env python3
"""Export WB catalog pages into skills/wb-catalog/references/*.md."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CATALOG: list[tuple[str, str]] = [
    ("Power_Meter_WB-MAP12H.md", "https://wiki.wirenboard.com/wiki/Power_Meter_WB-MAP12H"),
    ("WB-LED_v.1_Modbus_LED_Dimmer.md", "https://wiki.wirenboard.com/wiki/WB-LED_v.1_Modbus_LED_Dimmer"),
    ("WB-M1W2_1-Wire_to_Modbus_Temperature_Measurement_Module.md", "https://wiki.wirenboard.com/wiki/WB-M1W2_1-Wire_to_Modbus_Temperature_Measurement_Module"),
    ("WB-M1W2_v.3_1-Wire_to_Modbus_Temperature_Measurement_Module.md", "https://wiki.wirenboard.com/wiki/WB-M1W2_v.3_1-Wire_to_Modbus_Temperature_Measurement_Module"),
    ("WB-MAI11_Modbus_Analog_Inputs.md", "https://wiki.wirenboard.com/wiki/WB-MAI11_Modbus_Analog_Inputs"),
    ("WB-MAI2-mini_CC_4-20mA_Modbus_Analog_Inputs.md", "https://wiki.wirenboard.com/wiki/WB-MAI2-mini/CC_4-20mA_Modbus_Analog_Inputs"),
    ("WB-MAI2-mini_CC_v.3_4-20mA_Modbus_Analog_Inputs.md", "https://wiki.wirenboard.com/wiki/WB-MAI2-mini/CC_v.3_4-20mA_Modbus_Analog_Inputs"),
    ("WB-MAI6_Modbus_Analog_Inputs.md", "https://wiki.wirenboard.com/wiki/WB-MAI6_Modbus_Analog_Inputs"),
    ("WB-MAO4_0-10V_Modbus_Analog_Outputs.md", "https://wiki.wirenboard.com/wiki/WB-MAO4_0-10V_Modbus_Analog_Outputs"),
    ("WB-MAO4-20mA_Modbus_Analog_Outputs_0-20mA.md", "https://wiki.wirenboard.com/wiki/WB-MAO4-20mA_Modbus_Analog_Outputs_0-20mA"),
    ("WB-MAP12E_Multi-channel_Modbus_Power_Meter.md", "https://wiki.wirenboard.com/wiki/WB-MAP12E_Multi-channel_Modbus_Power_Meter"),
    ("WB-MAP3E_Modbus_Power_Meter.md", "https://wiki.wirenboard.com/wiki/WB-MAP3E_Modbus_Power_Meter"),
    ("WB-MAP3ET_Modbus_Power_Meter_With_Transformers.md", "https://wiki.wirenboard.com/wiki/WB-MAP3ET_Modbus_Power_Meter_With_Transformers"),
    ("WB-MAP3EV_Modbus_Three_Phase_Voltmeter.md", "https://wiki.wirenboard.com/wiki/WB-MAP3EV_Modbus_Three_Phase_Voltmeter"),
    ("WB-MAP3H_Power_Meter.md", "https://wiki.wirenboard.com/wiki/WB-MAP3H_Power_Meter"),
    ("WB-MAP6S_Modbus_Power_Meter.md", "https://wiki.wirenboard.com/wiki/WB-MAP6S_Modbus_Power_Meter"),
    ("WB-MCM8_Modbus_Count_Inputs.md", "https://wiki.wirenboard.com/wiki/WB-MCM8_Modbus_Count_Inputs"),
    ("WB-MDM3_230V_Modbus_Dimmer.md", "https://wiki.wirenboard.com/wiki/WB-MDM3_230V_Modbus_Dimmer"),
    ("WB-MGE_v.1_Modbus-Ethernet_Interface_Converter.md", "https://wiki.wirenboard.com/wiki/WB-MGE_v.1_Modbus-Ethernet_Interface_Converter"),
    ("WB-MGE_v.2_Modbus-Ethernet_Interface_Converter.md", "https://wiki.wirenboard.com/wiki/WB-MGE_v.2_Modbus-Ethernet_Interface_Converter"),
    ("WB-MGE_v.3_Modbus_Ethernet_Gateway.md", "https://wiki.wirenboard.com/wiki/WB-MGE_v.3_Modbus_Ethernet_Gateway"),
    ("WB-MIO_Modbus_Interface_Converter.md", "https://wiki.wirenboard.com/wiki/WB-MIO_Modbus_Interface_Converter"),
    ("WB-MIO-E_v.1_Modbus_Interface_Converter.md", "https://wiki.wirenboard.com/wiki/WB-MIO-E_v.1_Modbus_Interface_Converter"),
    ("WB-MIO-E_v.2_Modbus_Interface_Converter.md", "https://wiki.wirenboard.com/wiki/WB-MIO-E_v.2_Modbus_Interface_Converter"),
    ("WB-MIR_v1_-_Modbus_IR_Remote_Control.md", "https://wiki.wirenboard.com/wiki/WB-MIR_v1_-_Modbus_IR_Remote_Control"),
    ("WB-MIR_v2_-_Modbus_IR_Remote_Control.md", "https://wiki.wirenboard.com/wiki/WB-MIR_v2_-_Modbus_IR_Remote_Control"),
    ("WB-MIR_v3_-_Modbus_IR_Remote_Control.md", "https://wiki.wirenboard.com/wiki/WB-MIR_v3_-_Modbus_IR_Remote_Control"),
    ("WB-MR11_Modbus_Relay_11_Channel_Module.md", "https://wiki.wirenboard.com/wiki/WB-MR11_Modbus_Relay_11_Channel_Module"),
    ("WB-MR14_Modbus_14_Channel_Relay_Module.md", "https://wiki.wirenboard.com/wiki/WB-MR14_Modbus_14_Channel_Relay_Module"),
    ("WB-MR3HV_and_WB-MR6HV_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR3HV_and_WB-MR6HV_Modbus_Relay_Modules"),
    ("WB-MR3LV_I_K__and_WB-MR6LV_I_K__Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR3LV/I(K)_and_WB-MR6LV/I(K)_Modbus_Relay_Modules"),
    ("WB-MR3LV_S_and_WB-MR6LV_S_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR3LV/S_and_WB-MR6LV/S_Modbus_Relay_Modules"),
    ("WB-MR6C_v.1_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR6C_v.1_Modbus_Relay_Modules"),
    ("WB-MR6C_v.2_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR6C_v.2_Modbus_Relay_Modules"),
    ("WB-MR6C_v.3_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR6C_v.3_Modbus_Relay_Modules"),
    ("WB-MR6C_NC_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR6C/NC_Modbus_Relay_Modules"),
    ("WB-MR6CU_v.2_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MR6CU_v.2_Modbus_Relay_Modules"),
    ("WB-MR6F_Modbus_Relay_Module.md", "https://wiki.wirenboard.com/wiki/WB-MR6F_Modbus_Relay_Module"),
    ("WB-MRGBW-D_Modbus_LED_Dimmer.md", "https://wiki.wirenboard.com/wiki/WB-MRGBW-D_Modbus_LED_Dimmer"),
    ("WB-MRM2-mini_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MRM2-mini_Modbus_Relay_Modules"),
    ("WB-MRPS6_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MRPS6_Modbus_Relay_Modules"),
    ("WB-MRWL3_Modbus_Relay_Module.md", "https://wiki.wirenboard.com/wiki/WB-MRWL3_Modbus_Relay_Module"),
    ("WB-MRWM2_Modbus_Relay_Modules.md", "https://wiki.wirenboard.com/wiki/WB-MRWM2_Modbus_Relay_Modules"),
    ("WB-MS_v.2_Modbus_Sensor.md", "https://wiki.wirenboard.com/wiki/WB-MS_v.2_Modbus_Sensor"),
    ("WB-MSW_v.3_Modbus_Sensor.md", "https://wiki.wirenboard.com/wiki/WB-MSW_v.3_Modbus_Sensor"),
    ("WB-MSW_v.4_Modbus_Sensor.md", "https://wiki.wirenboard.com/wiki/WB-MSW_v.4_Modbus_Sensor"),
    ("WB-MSW2_Modbus_Sensor.md", "https://wiki.wirenboard.com/wiki/WB-MSW2_Modbus_Sensor"),
    ("WB-MWAC_v.1_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md", "https://wiki.wirenboard.com/wiki/WB-MWAC_v.1_Modbus_Water_Consumption_Metering_and_Leak_Monitoring"),
    ("WB-MWAC_v.2_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md", "https://wiki.wirenboard.com/wiki/WB-MWAC_v.2_Modbus_Water_Consumption_Metering_and_Leak_Monitoring"),
    ("WB-REF-DF-178A_Danfoss_EKC_202_Modbus_Module.md", "https://wiki.wirenboard.com/wiki/WB-REF-DF-178A_Danfoss_EKC_202_Modbus_Module"),
    ("WB-REF-DF-ERC21_Danfoss_ERC_21x_Modbus_Module.md", "https://wiki.wirenboard.com/wiki/WB-REF-DF-ERC21_Danfoss_ERC_21x_Modbus_Module"),
    ("WB-REF-U_Carel_and_Eliwell_Modbus_Module.md", "https://wiki.wirenboard.com/wiki/WB-REF-U_Carel_and_Eliwell_Modbus_Module"),
    ("WB-REF-U-CR_Carel_PYEZ_PJEZ_Modbus_Module.md", "https://wiki.wirenboard.com/wiki/WB-REF-U-CR_Carel_PYEZ/PJEZ_Modbus_Module"),
    ("WB-UPS_v.3_Backup_power_supply.md", "https://wiki.wirenboard.com/wiki/WB-UPS_v.3_Backup_power_supply"),
]

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export WB wiki pages into skills/wb-catalog/references/*.md."
    )
    parser.add_argument(
        "--match",
        help="Export only files where filename or URL contains this substring.",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    converter = root / "tools" / "wiki_to_flat_md.py"
    refs_dir = root / "skills" / "wb-catalog" / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    targets = CATALOG
    if args.match:
        q = args.match.casefold()
        targets = [
            (filename, url)
            for filename, url in CATALOG
            if q in filename.casefold() or q in url.casefold()
        ]

    if not targets:
        print("No matching targets.", file=sys.stderr)
        return 2

    export_failures: list[tuple[str, str]] = []
    missing_files: list[str] = []

    for idx, (filename, url) in enumerate(targets, start=1):
        out_file = refs_dir / filename
        print(f"[{idx}/{len(targets)}] Exporting {filename}: {url}")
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
            msg = proc.stderr.strip() or proc.stdout.strip() or "unknown converter error"
            export_failures.append((filename, msg))
            print(f"[{idx}/{len(targets)}] FAILED export: {filename}")
            continue
        if not out_file.exists():
            missing_files.append(filename)
            print(f"[{idx}/{len(targets)}] FAILED missing output: {filename}")
            continue
        print(f"[{idx}/{len(targets)}] OK: {filename}")

    ok_count = len(targets) - len(export_failures) - len(missing_files)
    print(f"Done: {ok_count}/{len(targets)} files exported.")

    if export_failures:
        print("\nExport failures:", file=sys.stderr)
        for filename, err in export_failures:
            print(f"- {filename}: {err}", file=sys.stderr)
    if missing_files:
        print("\nMissing output files:", file=sys.stderr)
        for filename in missing_files:
            print(f"- {filename}", file=sys.stderr)

    return 1 if (export_failures or missing_files) else 0


if __name__ == "__main__":
    raise SystemExit(main())
