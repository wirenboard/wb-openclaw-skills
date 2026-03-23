# MQTT диагностика на контроллере (mosquitto_sub / mosquitto_pub)

Использовать MQTT-диагностику, когда нужно быстро понять: “драйвер жив?”, “устройство публикует данные?”, “есть ли ошибки”, не вмешиваясь напрямую в Modbus/RS-485.

## Быстрые команды

Посмотреть список устройств (их meta):

```bash
mosquitto_sub -v -t "/devices/+/meta/name" -C 200
```

Подписаться на значения контролов (может быть много сообщений):

```bash
mosquitto_sub -v -t "/devices/+/controls/+/meta/type" -C 200
```

## Что смотреть, если “ничего не приходит”

- Убедиться, что MQTT брокер жив (обычно локально на контроллере).
- Проверить, что `wb-mqtt-serial` запущен: см. `references/systemd-and-logs.md`.
- Если недавно запускались `modbus_client`/`wb-modbus-scanner`/`wb-mcu-fw-flasher`: убедиться, что `wb-mqtt-serial` снова запущен и не упал.

## Важный нюанс: MQTT != “физически подключено”

То, что устройство “видно” в `/devices/+/meta/name`, не доказывает, что оно физически присутствует на RS-485 прямо сейчас:

- `wb-mqtt-serial` может публиковать meta/контролы для устройств из конфига, даже если линия оборвана или устройство выключено.
- В `/devices/*` всегда есть системные устройства контроллера (System/Network/Rules/etc.), которые не относятся к Modbus.

Если нужно доказать “физику”, проверять напрямую:

- Остановить `wb-mqtt-serial` и просканировать линию `wb-modbus-scanner` (см. `references/wb-modbus-scanner.md`), но помнить, что сканер иногда не находит.
- Или остановить `wb-mqtt-serial` и сделать точечный запрос (`modbus_client`, `wb-mcu-fw-flasher --get-device-info`).

## Частые проблемы

- Подписка на слишком широкий wildcard (`/devices/+/controls/+/#`) может “залить” терминал: начинай с `meta/name` или ограничивайся конкретным устройством.

## Command / Expect / If not

- `Command`: `mosquitto_sub -v -t "/devices/+/meta/name" -C 80`
- `Expect`: поток `.../meta/name` с именами устройств.
- `If not`: проверить, что запущены `mosquitto` и `wb-mqtt-serial`.

- `Command`: `mosquitto_sub -v -t "/devices/<device_id>/meta/name" -C 1`
- `Expect`: одна retained-строка для конкретного устройства.
- `If not`: проверить `device_id` и наличие устройства в конфиге.

- `Command`: `mosquitto_sub -v -t "/devices/<device_id>/controls/+/meta/type" -C 200`
- `Expect`: типы контролов устройства.
- `If not`: проверить логи `wb-mqtt-serial`; отдельные `(null)` в широком wildcard могут быть артефактом retained-очистки.
