# Output JSON Contract

## Template Type Behavior

- `small`: keep only 10-30 most important channels; no parameters (`is_parameter=false`).
- `medium`: keep 10-30 main channels plus essential parameters.
- `full`: include all registers from source documentation.

## Required Top-Level Shape

```json
{
  "device_info": {
    "name": "Device Name",
    "id": "device-name",
    "device_group": "power_meters"
  },
  "registers": []
}
```

## Register Object Shape

Each register entry must contain:

- `address`: integer zero-based address, or string `"reg:bit:width"`
- `name`
- `reg_type`
- `format`
- `scale`
- `offset`
- `units`
- `access`
- `description`
- `channel_type`
- `group`
- `group_title`
- `is_parameter`
- `condition`
- `enum`
- `enum_titles`
- `enum_entries`
- `on_value`
- `off_value`
- `default_value`
- `string_data_size`
- `word_order`
- `error_value`
- `readonly`
- `min`
- `max`
- `translations`

## Defaults and Safety

- Return only JSON, no markdown and no additional text.
- For unknown optional fields use `null`.
- Do not skip registers present in documentation.
- Use `format="u16"` and `scale=1` for `coil`/`discrete`.
- For `switch` channels do not include enum.
- For `coil`/`discrete` channels always use `channel_type="switch"`.
- Use first register address for multi-word `float`, `u32`, `s32`.
- Do not use deprecated channel types (`temperature`, `voltage`, `current`, `power`, `humidity`, `lux`).
- Represent those semantics as `channel_type="value"` + appropriate `units`.

## Validation Checklist

- All source registers are present.
- Address conversion is applied only where required.
- `group` is snake_case.
- `enum` data is consistent with labels and channel type rules.
- `wo-switch` appears only for write-only cases.
- `translations` contains requested languages and does not duplicate `en`.
- No deprecated channel types appear; numeric metrics use `value` with units.
- Bit flags from `holding`/`input` are split into separate entries and use `value` + `enum [0,1]` with clear labels.
- `discrete` registers use `switch` without enum.
- Enum parameters have `default_value` set to documented factory default (or `null` if not documented).
