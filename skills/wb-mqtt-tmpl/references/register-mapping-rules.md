# Register Mapping Rules

## 1) Scope

- Extract registers from all Modbus tables: `holding`, `input`, `coil`, `discrete`.
- Ignore non-register sections: marketing, dimensions, wiring, installation, certifications.
- If multiple register tables exist, merge all of them.

## 2) Address Normalization

- Convert legacy five-digit addresses to zero-based:
- `4xxxx` -> holding, address `xxxx - 1`
- `3xxxx` -> input, address `xxxx - 1`
- `0xxxx` -> coil, address `xxxx - 1`
- `1xxxx` -> discrete, address `xxxx - 1`
- Apply `-1` only to legacy five-digit format. For regular numeric addresses use as-is.
- Convert hex addresses (`0x...`) to decimal.
- For bit fields use string address: `"register:bit_offset:bit_width"`.

## 3) Register Field Mapping

- `reg_type`: `holding` | `input` | `coil` | `discrete`
- `format`: `u16` | `s16` | `u32` | `s32` | `u64` | `float` | `string`
- `scale` and `offset`: final value = `raw * scale + offset`
- `access`: `read` | `write` | `readwrite`
- `word_order`: `big_endian` | `little_endian` | `null`
- `readonly`: `true` when explicitly read-only, else `null`
- `min`/`max` and `error_value`: from documentation, else `null`

## 4) Units Policy

Use only these units:

- `V`, `A`, `mA`, `W`, `kWh`, `mAh`, `deg C`, `%`, `RH`, `Ohm`, `bar`, `ppm`, `ppb`, `lx`, `s`, `day`, `m^3`

If units are absent but meaning is obvious, infer from this list.  
If no suitable unit exists, set `null`.

## 5) Channel vs Parameter

- `is_parameter: false` for operational values and controls (daily use in dashboards/automation).
- `is_parameter: true` for commissioning/setup settings (communication, calibration, thresholds, mode configuration).

## 6) Channel Type Rules

Allowed values:

- `value`, `switch`, `wo-switch`, `pushbutton`, `range`, `text`, `rgb`

Critical constraints:

- `coil` and `discrete` channels must always be `switch`.
- Do not use enum for `switch`.
- `wo-switch` only for strictly write-only register/coil (`access: write`).
- For readable state registers with named values, use `value` + enum.
- For `range`, provide `min` and `max`.
- For `text`, set `string_data_size`.
- Never use deprecated channel types: `temperature`, `voltage`, `current`, `power`, `humidity`, `lux`.
- Always use `channel_type: "value"` for numeric measurements and encode semantics via `units`.

## 7) Enum Rules

- If doc lists named numeric states (`0=Off`, `1=On`), add enum.
- Use either:
- `enum` + `enum_titles` (parallel arrays), or
- `enum_entries` with translations.
- If `enum_entries` is used, set `enum` and `enum_titles` to `null`.
- For parameters (`is_parameter: true`) with enum, set `default_value` from factory defaults documented in the datasheet/register map.
- If factory default is not documented, keep `default_value: null` and do not invent values.

## 8) Bit Fields and Status Flags

- If a `holding` or `input` register contains bit flags, split it into separate entries using `"reg:bit:width"`.
- For single-bit fields extracted from `holding`/`input`, use:
- `channel_type: "value"`
- `enum: [0, 1]`
- `enum_titles` with clear meaning, for example `["No Error", "Error"]`.
- For `discrete` registers always use `channel_type: "switch"` and do not add enum.
- Never keep a multi-flag status register as one combined entry when bit meanings are documented.

## 9) Conditions and Grouping

- `group` must be snake_case.
- `group_title` is a readable English label.
- `condition` format: `"parameter_snake_case_id==value"` or `null`.

## 10) Naming and Translations

- `name` and `description` in English.
- `translations` includes requested non-English languages (default `ru`).
- Translate both `name` and `description` when description exists.

## 11) Device Info

- `device_info.name`: full human-readable model.
- `device_info.id`: slug, lowercase, hyphen-separated.
- `device_info.device_group`: `power_meters` | `climate_sensors` | `io_modules` | `inverters` | `meters` | `null`.
