---
name: wb-devs
description: 'Работать локально на контроллере Wiren Board с Modbus RTU/TCP и RS-485: диагностика systemd/journalctl/MQTT, чтение/запись регистров, скан шины, поиск конфликтов slave ID, смена адресов и безопасные сценарии прошивки/восстановления через modbus_client/modbus_client_rpc, wb-modbus-scanner, wb-mcu-fw-updater, wb-mcu-fw-flasher. Использовать для задач: "остановить/запустить wb-mqtt-serial", "прочитать/записать Modbus регистр", "скан RS-485", "дубликаты Modbus ID", "прошить/восстановить устройство", а также для pre-check перед прошивкой (включая проверку регистров 330..337 и маркера 0x0080) и post-check по шаблону Command/Expect/If not.'
---

# WB Dev Access

Использовать этот skill как входную точку для работы с Wiren Board контроллером и Modbus-устройствами: подключение, диагностика, опрос по Modbus, сканирование шины, обновление прошивок.

Цель: быстро выбрать правильный инструмент, помнить про “владение” RS-485 портом, и открыть нужный reference с примерами и флагами.

По умолчанию команды выполняются локально на самом контроллере Wiren Board. SSH нужен только в отдельном сценарии, когда целевой контроллер удаленный по сети.

## Быстрый старт: выбор инструмента

- Прочитать/записать регистр без остановки драйвера: начать с `modbus_client_rpc` (через `wb-mqtt-serial`), см. `references/modbus_client.md`.
- Нужна “чистая” диагностика линии, конфликт/дубликаты адресов, нестабильная связь: остановить `wb-mqtt-serial` и использовать `modbus_client`, см. `references/modbus_client.md`.
- Быстро найти устройства, увидеть серийники, найти дубликаты Modbus ID, сменить ID по серийному: остановить `wb-mqtt-serial` и использовать `wb-modbus-scanner`, см. `references/wb-modbus-scanner.md`.
- Обновление прошивок штатно на контроллере (обычно нужен интернет): `wb-mcu-fw-updater`, см. `references/wb-mcu-fw-updater.md`.
- Нет интернета, прошивка из `.wbfw`, прошивка “за шлюзом”, сервисные операции: `wb-mcu-fw-flasher`, см. `references/wb-mcu-fw-flasher.md`.

## Основные утилиты (когда и зачем)

- `systemctl` / `journalctl` / `dmesg`: остановить/запустить `wb-mqtt-serial`, собрать диагностику. См. `references/systemd-and-logs.md`.
- `mosquitto_sub` / `mosquitto_pub`: проверить, что драйвер публикует данные и ошибки в MQTT (часто быстрее, чем лезть в RS-485). См. `references/mqtt.md`.
- `modbus_client`: прямой Modbus RTU/TCP (точечная проверка связи, чтение/запись регистров, “чистая” диагностика линии). Обычно требует освободить порт (остановить `wb-mqtt-serial`). См. `references/modbus_client.md`.
- `modbus_client_rpc`: тот же синтаксис, но через `wb-mqtt-serial` (когда нельзя останавливать `wb-mqtt-serial`). См. `references/modbus_client.md`.
- `wb-modbus-scanner`: быстрый Fast Modbus сканер (найти устройства, серийники, дубликаты ID, сменить ID по серийному). Требует свободный порт. См. `references/wb-modbus-scanner.md`.
- `wb-mcu-fw-updater`: авто-обновление/восстановление прошивок на контроллере (есть “опасные” флаги типа сброса настроек). См. `references/wb-mcu-fw-updater.md`.
- `wb-mcu-fw-flasher`: ручная прошивка/сервисные операции. Также полезен для запроса метаданных устройства/прошивки через `--get-device-info`. См. `references/wb-mcu-fw-flasher.md`.


## Что уточнить при работе с устройством

- Куда подключен: Modbus RTU (выяснить какой порт из `/dev/ttyRS485-*`) или Modbus TCP (endpoint/шлюз), или это не Modbus устройство.
- Modbus slave ID (если неизвестен: начать со скана/поиска, но помнить, что сканер не всегда надёжен).


## Важное правило: RS-485 порт и `wb-mqtt-serial`

- Не работай одновременно с одним и тем же RS-485 портом из нескольких процессов.
- Для работы с Modbus RTU устройствами выбирать драйвер один из `/dev/ttyRS485-*`, параметры соединения: всегда 8N2, скорость по умолчанию 9600, иногда 115200.
- Для прямой работы с Modbus RTU обычно нужно остановить `wb-mqtt-serial`, затем обязательно запустить обратно (см. `references/systemd-and-logs.md`).
- Если нельзя выключать `wb-mqtt-serial`: использовать `modbus_client_rpc` (см. `references/modbus_client.md`).

## Навигация (references и скрипты)

- Система контроллера, разделы, home-каталоги, размещение утилит: `references/controller-system.md`
- Сервисы и логи (включая `wb-mqtt-serial`): `references/systemd-and-logs.md`
- MQTT диагностика: `references/mqtt.md`
- `modbus_client` / `modbus_client_rpc`: `references/modbus_client.md`
- Общие регистры WB-устройств: `references/common-modbus-registers.md`
- `wb-modbus-scanner`: `references/wb-modbus-scanner.md`
- `wb-mcu-fw-updater`: `references/wb-mcu-fw-updater.md`
- `wb-mcu-fw-flasher`: `references/wb-mcu-fw-flasher.md`
- Практический пошаговый прогон: `references/practice-runbook.md`

## Скрипты (quick helpers)

- получить подробную инфу по устройству через Modbus Registers (модель/версия/серийник/boot/uptime/питание): `scripts/get_modbus_device_info.sh`
- найти устройства на шине “в лоб” перебором адресов (если `wb-modbus-scanner` не находит): `scripts/find_modbus_slave.sh`

## Частые ошибки

- “В MQTT устройство видно, значит оно подключено”: не всегда. Проверять физику лучше точечным запросом по Modbus (`modbus_client`) или сканом `wb-modbus-scanner` (но помнить, что сканер не всегда находит). См. `references/mqtt.md`, `references/modbus_client.md`, `references/wb-modbus-scanner.md`.
