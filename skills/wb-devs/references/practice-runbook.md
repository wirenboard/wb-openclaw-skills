# WB Devs Practice Runbook

Цель: пройти `wb-devs` по шагам на реальном контроллере и после каждой фазы дополнять знания в `references/`.

## Как работать

- Выполняем фазы по порядку.
- После каждой фазы фиксируем:
  - что сработало;
  - что не сработало;
  - какие команды оказались самыми надежными;
  - какие значения/тайминги специфичны для конкретного стенда.

## Параметры стенда (заполнить перед стартом)

- RS-485 port: `/dev/ttyRS485-1` (или другой)
- Baud: `9600` (или `115200`)
- Parity: `none`
- Stop bits: `2`
- Known slave IDs: `<list>`

## Phase 0. Safety Baseline

Проверки:

```bash
uname -a
wb-release || true
date -u
grep -nE 'path|baud_rate|device_type|slave_id' /etc/wb-mqtt-serial.conf
systemctl status wb-mqtt-serial --no-pager | sed -n "1,60p"
journalctl -u wb-mqtt-serial -n 120 --no-pager
```

Критерий успеха:

- Есть карта `slave_id -> /dev/ttyRS485-*` из конфига.
- Понятно текущее состояние `wb-mqtt-serial`.

## Phase 1. Non-Invasive MQTT Check

Проверки без остановки драйвера:

```bash
mosquitto_sub -v -t "/devices/+/meta/name" -C 80
mosquitto_sub -v -t "/devices/+/controls/+/meta/type" -C 80
```

Критерий успеха:

- Видим публикации в MQTT и понимаем, какие устройства вообще объявлены.
- Не делаем из этого вывод, что сканирование шины уже выполнено: это только pre-check.

## Phase 2. Targeted Read via wb-mqtt-serial (modbus_client_rpc)

Точечный read без остановки сервиса:

```bash
modbus_client_rpc -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x03 -r128 -c1
```

Критерий успеха:

- Читаем регистр устройства через `modbus_client_rpc`.
- Подтверждаем, что нужен/не нужен прямой доступ к порту.

## Phase 3. Direct RTU Diagnostics (порт свободен)

Остановить сервис, проверить прямой Modbus, вернуть сервис:

```bash
systemctl stop wb-mqtt-serial
modbus_client --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x03 -r128 -c1
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x04 -r200 -c20
systemctl start wb-mqtt-serial && systemctl status wb-mqtt-serial --no-pager | sed -n "1,40p"
```

Критерий успеха:

- Прямой read проходит стабильно.
- `wb-mqtt-serial` успешно вернулся в рабочее состояние.

## Phase 4. Bus Scan + Duplicates

Скан линии (после `stop wb-mqtt-serial`):

```bash
timeout 6s wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600
```

Если с предполагаемыми параметрами ничего не найдено:

- сначала спросить пользователя, пробуем ли другой порт, другую скорость или другой сценарий поиска;
- затем, если пользователь согласен ждать дольше, повторить с большим таймаутом;
- `-L` не использовать без явного разрешения пользователя.

Примеры следующих шагов только после согласования:

```bash
timeout 6s wb-modbus-scanner -d /dev/ttyRS485-1 -b 115200
timeout 15s wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600
```

Если сканер не находит, но устройство подозревается и есть ожидаемый `slave_id`:

```bash
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x03 -r128 -c1
```

Критерий успеха:

- Понимаем фактический набор устройств, возможные дубли ID и рабочую скорость.

## Phase 5. Device Info Script Validation

Проверить helper-скрипт:

```bash
bash skills/wb-devs/scripts/get_modbus_device_info.sh 1 <id> 9600
```

Критерий успеха:

- Скрипт возвращает модель/версию/серийник/питание и помогает быстрее диагностики.

## Phase 6. Controlled Write (only if agreed)

Сначала безопасный write smoke-test (записать текущее значение `r128` обратно, без изменения адреса):

```bash
CUR=$(modbus_client_rpc -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x03 -r128 -c1 | awk '/Data:/ {print $2}')
modbus_client_rpc --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x06 -r128 "$CUR"
modbus_client_rpc -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a<id> -t0x03 -r128 -c1
```

Критерий успеха:

- Запись подтверждается, и значение регистра не меняется.

Только после этого (и отдельного подтверждения) делать реальные изменения параметров связи, например baud в `r110`.

## Phase 7. Firmware Tools (Info-first)

Сначала только безопасное чтение:

```bash
wb-mcu-fw-flasher -d /dev/ttyRS485-1 -a <id> --get-device-info
```

Только затем, при отдельном подтверждении, прошивка/восстановление:

- `wb-mcu-fw-updater update-fw ...`
- `wb-mcu-fw-updater recover ...`
- `wb-mcu-fw-flasher -f ...`

## Phase 7.1. Bootloader-only Device (no firmware)

Сценарий: устройство монотонно мигает зелёным LED, основной firmware отсутствует, ожидается только bootloader.

Порядок:

```bash
systemctl stop wb-mqtt-serial
modbus_client --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-<N> -a<ID> -t0x03 -r290 -c12 || true
modbus_client --debug -mrtu -b115200 -pnone -s2 /dev/ttyRS485-<N> -a<ID> -t0x03 -r290 -c12 || true
wb-mcu-fw-flasher -D -d /dev/ttyRS485-<N> -a <ID> -B 115200 --get-device-info
systemctl start wb-mqtt-serial
```

Почему так:

- для bootloader-проверки используется `holding 290..301` (`-r290 -c12`) — это сигнатура firmware;
- таймаут на “обычных” регистрах (`128`, `200`, `250`) в этом режиме допустим;
- если `9600` не отвечает, обязательно пробовать `115200` (всегда `8N2`).

Критерий успеха:

- есть ответ на `-r290 -c12` (читается строка сигнатуры);
- `wb-mcu-fw-flasher --get-device-info` возвращает минимум `Bootloader version` и `Firmware signature`;
- ошибка чтения `Firmware version` в этом режиме допустима (`Maybe device is in bootloader?`).

## Phase 8. Firmware Update Preflight (stable/main)

Перед прошивкой зафиксировать:

- текущие версии (`wb-mcu-fw-flasher --get-device-info`);
- карту портов и адресов из `/etc/wb-mqtt-serial.conf`;
- бэкап конфига `wb-mqtt-serial`.
- статус служебного маркера загрузчика (регистр `337`, бит `0x0080`).

Проверка служебного маркера перед прошивкой:

```bash
modbus_client -mrtu -pnone -s2 -b9600 /dev/ttyRS485-<N> -a<ID> -t3 -r330 -c8
```

Правило:

- если в последнем регистре (`337`) установлен бит `0x0080`, устройство считать тестовым и не выполнять автоматическое обновление до отдельного подтверждения.

Практический шаблон проверки:

- `Command`: `modbus_client -mrtu -pnone -s2 -b9600 /dev/ttyRS485-<N> -a<ID> -t3 -r330 -c8`
- `Expect`: `SUCCESS ... Data: ... 0x00XX` (последний регистр = `337`)
- `If not`: `ERROR occured!`:
  - проверить `slave_id -> /dev/ttyRS485-*` в `/etc/wb-mqtt-serial.conf`;
  - остановить `wb-mqtt-serial` и повторить.

Проверка доступности stable репозитория прошивок:

```bash
curl -s -o /dev/null -w '%{http_code}\n' 'https://fw-releases.wirenboard.com/?prefix=fw/by-signature/<fw-sig>/'
```

- `Command`: как выше
- `Expect`: `200`
- `If not`: `403/404/5xx` — не начинать прошивку, сначала восстановить доступ к репозиторию.

Практический критерий допуска к прошивке:

Нюанс `wb-mcu-fw-updater`:

- В режиме `update-fw` без `--version` целевая версия берётся из `fw/by-signature/release-versions.yaml` с учетом текущего релиза контроллера (например `wb-2507 stable`).
- Поэтому версия в `main/` может быть новее, но updater законно оставит устройство на более старой версии, если она закреплена для релиза.


- `wb-mqtt-serial` управляемо стартует/останавливается;
- устройство стабильно отвечает на read/write smoke-test;
- есть подтвержденная цель обновления (например `X.Y.Z -> A.B.C`);
- есть fallback-путь (`recover` / `flash-file`).

Только после явного подтверждения делать реальную прошивку (`update-fw`/`flash-file`).

## Phase 9. Firmware Update Smoke (Command / Expect / If not)

Порядок:

```bash
systemctl stop wb-mqtt-serial
fuser /dev/ttyRS485-<N> || true
wb-mcu-fw-updater update-fw --debug -f /dev/ttyRS485-<N> -a <ID> [--version X.Y.Z]
systemctl start wb-mqtt-serial
```

- `Command`: `wb-mcu-fw-updater update-fw --debug -f ...`
- `Expect`:
  - целевая версия выбрана: `FW version for <sig> ...`
  - если реально обновляет: `Update: <old> -> <new>`
  - успешный финал: `Done`
  - если версия уже актуальна: `Is actual: <old> -> <old>`
- `If not`:
  - `Device or resource busy` / вопрос про pause-clients:
    - освободить порт, убедиться что нет параллельного `wb-mcu-fw-flasher`;
  - `Error while sending info block` или `Slave reported device failure`:
    - прекратить повторные удаленные попытки, переходить к recovery/onsite.

Post-check:

```bash
wb-mcu-fw-flasher -d /dev/ttyRS485-<N> -a<ID> --get-device-info
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-<N> -a<ID> -t0x03 -r128 -c1
mosquitto_sub -v -t '/devices/<device_id>/meta/name' -C 1
```

- `Expect`: новая версия в `--get-device-info`, `SUCCESS` по Modbus, присутствует MQTT `meta/name`.
- `If not`: проверить `journalctl -u wb-mqtt-serial -n 200 --no-pager` и зафиксировать инцидент.


### Incident note (device-specific risk pattern)

- На отдельных устройствах обновление может срываться на этапе записи в bootloader/info block.
- После такого сбоя `recover` и `wb-mcu-fw-flasher` также могут не пройти удаленно.
- Если устройство уходит в `disconnected` и скан не находит его на штатных скоростях, дальнейшие попытки по сети ограничить и переходить к onsite recovery.

## Что дополняем в skill после прогона

- Проверенные рабочие baud/parity/stopbits по конкретным моделям.
- Реальные сигнатуры ошибок из `journalctl` и их быстрые фиксы.
- Когда `wb-modbus-scanner` дает false-negative на этой линии.
- Какие команды/таймауты на этом стенде работают надежнее.
- Безопасные шаги rollback после экспериментов.

## Optional: удаленный контроллер по сети

Если нужно работать не на текущем контроллере, а на другом WB в сети, используй те же команды через `ssh root@<wb-host> '...'`.
