# `modbus_client` / `modbus_client_rpc`

Два инструмента с одинаковым синтаксисом:

- `modbus_client`: прямой Modbus RTU/TCP CLI (работает “в лоб” с портом/хостом).
- `modbus_client_rpc`: прокси-версия, выполняет те же операции через `wb-mqtt-serial`, поэтому часто не требует останавливать драйвер.

Официальный источник: https://wiki.wirenboard.com/wiki/Modbus-client

## Основы Modbus (минимум)

- Адреса устройств: обычно `1..247` (0 = broadcast).
- На многих WB-устройствах “заводские” UART параметры: `9600`, `8N2` (no parity + 2 stop bits).
- Практическое правило для Modbus RTU: если parity выключена, часто используют 2 stop bits; если parity включена, обычно 1 stop bit.
- Частые function codes:
  - `0x03`: Read Holding Registers
  - `0x04`: Read Input Registers
  - `0x06`: Write Single Register
  - `0x10`: Write Multiple Registers

## Синтаксис (в общем виде)

```
modbus_client [--debug] [-m {rtu|tcp}] [-a<slave-addr=1>] [-c<read-no>=1]
        [-r<start-addr>=100] [-t<f-type>] [-o<timeout-ms>=1000]
        [{rtu-params|tcp-params}] serialport|host [<write-data>]
NOTE: if first reference address starts at 0, set -0
```

Примечания:

- `-m...` должно быть первым аргументом (или вторым после `--debug`).
- Значения можно задавать десятичными или `0x...`.
- Если документация устройства использует адресацию “с нуля”, добавь `-0`.

### RTU параметры

- `-b <baud>` по умолчанию 9600, иногда надо явно задать 115200 (реже)
- `-d <data-bits>` всегда 8 (можно не указывать)
- `-s <stop-bits>` всегда явно задавать -s2
- `-p{none|even|odd}` всегда явно задавать -pnone

### TCP параметры

- `-p <port>` (по умолчанию 502)

## Когда что использовать (client vs rpc)

- Нужно быстро прочитать регистр и драйвер `wb-mqtt-serial` работает: начинай с `modbus_client_rpc`.
- Нужно проверить “чистую” линию, есть подозрение на конфликт, нужно много экспериментов: останови `wb-mqtt-serial` и используй `modbus_client`.

Если `modbus_client` падает с `Device or resource busy`: см. `references/systemd-and-logs.md`.

## RTU: типовые примеры

Чтение holding register (пример: регистр 128, 1 штука):

```bash
modbus_client --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a178 -t0x03 -r128 -c1
```

Если читать “коротко” без `--debug`:

```bash
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a178 -t0x03 -r128 -c1
```

## Проверка связи с устройством только в bootloader

Если на устройстве нет основной прошивки (например, монотонно мигает зелёный LED), обычные “рабочие” регистры (`128`, `200`, `250`) могут не отвечать. Для bootloader-проверки используй чтение подписи:

```bash
modbus_client --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-N -a<ID> -t0x03 -r290 -c12
```

Это запрос `holding 290..301` (строка firmware signature), который поддерживается bootloader.

Практический кейс: устройство c `id=79`, на шине `/dev/ttyRS485-2` не отвечало на `9600`, но стабильно отвечало на `115200 8N2`:

```bash
modbus_client --debug -mrtu -b115200 -pnone -s2 /dev/ttyRS485-2 -a79 -t0x03 -r290 -c12
```

## TCP: типовые примеры

Чтение через Modbus-TCP шлюз:

```bash
modbus_client --debug -mtcp -a113 -c1 -r128 -t0x03 -o300 -p502 10.0.0.71
```

## “Строковые” регистры: модель и версия прошивки

### Модель устройства (часто начинается с регистра 200)

См. также общий reference по регистрам: `references/common-modbus-registers.md`.

В актуальной таблице общих регистров модель/версия описаны как Input Registers (чтение `-t0x04`).

Старые прошивки/документация: иногда встречается чтение этих полей как Holding (`-t0x03`).

Вариант 1 (Input): обычно достаточно `200..205` (6 регистров).

```bash
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a1 -t0x04 -r200 -c6
```

Вариант 2 (Input): Fast Modbus прошивки могут иметь больше полей: иногда читают `200..219` (20 регистров).

```bash
modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a1 -t0x04 -r200 -c20
```

### Версия прошивки (пример: строка с регистра 250, 16 регистров)

Один из практичных способов декодирования (пример из документации):

```bash
echo -e $(modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a189 -t0x04 -r250 -c16 | grep Data | sed -e 's/.*Data://' -e 's/ 0x00/\\x/g')
```

## UART/RS-485 настройки через регистры (часто: 110..112)

На многих современных WB-устройствах:

- `110`: baud / 100 (например, 115200 -> 1152)
- `111`: parity (0 none, 1 odd, 2 even)
- `112`: stop bits (1 или 2)

Пример: установить 115200, оставаясь на текущей связи 9600 (RTU):

```bash
modbus_client --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-1 -a1 -t0x06 -r110 1152
```

## Частые проблемы

- Таймауты: неверные UART параметры (baud/parity/stop), неверный slave ID, физика линии.
- Таймауты на “живом” устройстве часто оказываются банально неверным портом (`/dev/ttyRS485-1` vs `/dev/ttyRS485-2`).
  Перед диагностикой всегда сверяй `slave_id -> path` в `/etc/wb-mqtt-serial.conf`.
- Для устройства в bootloader таймаут на `-r128` не означает “устройство мёртвое”: сначала проверь `-r290 -c12` и перебери минимум `9600` и `115200` (всегда `8N2`).
- `modbus_client_rpc` выводит только `ERROR occurred`: перезапусти с `--debug`, чтобы увидеть `Error code` и `Error data`.
- Для `modbus_client_rpc` сервис `wb-mqtt-serial` должен быть запущен. Если он `inactive (dead)`, сначала:

```bash
systemctl start wb-mqtt-serial
```

- Типичный `rpc` сбой:
  - `Error code: -32000`
  - `Error data: Port IO error: Serial protocol error: request timed out`
  - Это обычно означает, что конкретный slave сейчас не отвечает (хотя другие устройства на той же шине могут отвечать).

## Command / Expect / If not

- `Command`: `modbus_client -mrtu -b9600 -pnone -s2 /dev/ttyRS485-<N> -a<ID> -t0x03 -r128 -c1`
- `Expect`: `SUCCESS ... Data: 0x....`
- `If not`: проверить порт/адрес/скорость, остановить `wb-mqtt-serial`.

- `Command`: `modbus_client_rpc --debug -mrtu -b9600 -pnone -s2 /dev/ttyRS485-<N> -a<ID> -t0x03 -r128 -c1`
- `Expect`: `RPC Client <- ...` и `SUCCESS`.
- `If not`: `Error code -32000`/`Port IO error` — устройство не отвечает или неверный порт.
