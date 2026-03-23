# MQTT topics для WB WebUI

## Базовые правила

- State (чтение): `/devices/<device>/controls/<control>`
- Command (запись): `/devices/<device>/controls/<control>/on`
- Не писать в state-топики напрямую.
- Подтверждать запись по изменению state-топика или через `meta/error`.

## Device-level topics

- `/devices/<device>/meta/name` - человекочитаемое имя устройства.
- `/devices/<device>/meta/driver` - драйвер/источник (если публикуется).
- `/devices/+/meta/name` - discovery устройств (шумно на больших стендах).

## Control-level topics

- `/devices/<device>/controls/<control>` - текущее значение.
- `/devices/<device>/controls/<control>/on` - команда.
- `/devices/<device>/controls/<control>/meta/type` - тип контрола.
- `/devices/<device>/controls/<control>/meta/title` - заголовок.
- `/devices/<device>/controls/<control>/meta/readonly` - запрет записи.
- `/devices/<device>/controls/<control>/meta/units` - единицы измерения.
- `/devices/<device>/controls/<control>/meta/min` и `/meta/max` - границы.
- `/devices/<device>/controls/<control>/meta/order` - порядок в UI.
- `/devices/<device>/controls/<control>/meta/error` - ошибка чтения/записи.

## Рекомендуемые подписки

Для одного устройства:
- `/devices/<device>/controls/+`
- `/devices/<device>/controls/+/meta/+`

Для discovery:
- `/devices/+/meta/name`
- `/devices/+/controls/+/meta/type`

Для диагностики ошибок:
- `/devices/<device>/controls/+/meta/error`

## Практика работы с metadata

Правила UI-поведения на основе metadata (readonly, order, min/max, fallback) — см. `ui-patterns.md`.
