# `wb-modbus-scanner` (wb-modbus-ext-scanner)

Утилита для Fast Modbus (расширение Modbus RTU), которая умеет быстро находить устройства на шине, показывать серийные номера, обнаруживать дубликаты Modbus ID и менять адрес по серийному номеру.

Официальные источники:

- Wiki (Fast Modbus): https://wiki.wirenboard.com/wiki/Fast_Modbus
- Upstream README: https://github.com/wirenboard/wb-modbus-ext-scanner

## Установка (если не установлено)

На контроллере:

```bash
apt update && apt install wb-modbus-ext-scanner
```

## Важное перед стартом

- Перед сканированием освободи порт: останови `wb-mqtt-serial` (см. `references/system-and-logs.md`).
- Обычно имеет смысл попробовать `9600`, а если пусто, попробовать `115200` (в зависимости от устройства/прошивки/настроек линии).
- Чтобы команда не “висела” бесконечно на проблемной линии, удобно оборачивать в `timeout` (например, 10 секунд).
- Сканер не всегда работает надёжно: иногда физически подключенное устройство может не найтись (особенно при “пограничной” физике линии/параметрах). Если подозреваешь, что устройство на шине есть, лучше подтвердить это точечным запросом через `modbus_client` по ожидаемому slave ID (см. `references/modbus_client.md`).

## Быстрые команды

Скан на порту:

```bash
wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600
```

То же самое, но с таймаутом:

```bash
timeout 15s wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600
```

Если устройства с очень старой прошивкой не находятся, включить “deprecated” режим:

```bash
wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600 -L
```

Сменить Modbus ID по серийному номеру:

```bash
wb-modbus-scanner -d /dev/ttyRS485-1 -b 9600 -s <serial> -i <new_id>
```

## Полезные опции (из README)

- `-d <device>`: serial device (обязательно)
- `-b <baud>`: baud rate (default 9600)
- `-L`: использовать deprecated 0x60 scan command (не стоит использовать, это для старых прошивок)
- `-s <serial>`: серийный номер устройства
- `-i <id>`: новый Modbus slave ID
- `-D`: debug

Также есть опции, связанные с “events” (запросы событий/регистры управления), например `-e`, `-E`, `-r`, `-t`, `-c`, `-l`. Если задача про события, начинай с README и проверяй поддержку в конкретной прошивке.

## Частые проблемы

- `Device or resource busy`: порт занят `wb-mqtt-serial` (остановить сервис).
- “Ничего не найдено”: проверить скорость/параметры линии, попробовать другой baud, проверить физику линии.
- “Есть дубликаты адресов”: использовать вывод по серийникам и переназначить адреса через `-s ... -i ...`.

Если подозрение на “залипшую” линию/порт после экспериментов, иногда помогает “сбросить” tty перед повторным сканом (пример из практики):

```bash
stty -F /dev/ttyRS485-1 115200 -echo raw
timeout 15s wb-modbus-scanner -d /dev/ttyRS485-1 -b 115200
```

## Command / Expect / If not

- `Command`: `timeout 15s wb-modbus-scanner -d /dev/ttyRS485-<N> -b 9600`
- `Expect`: `Found device ... modbus id: ... model: ...`
- `If not`: попробовать `-b 115200`, затем точечный `modbus_client`.

- `Command`: `timeout 15s wb-modbus-scanner -d /dev/ttyRS485-<N> -b 9600 -s <serial> -i <new_id>`
- `Expect`: устройство с данным serial получает новый ID.
- `If not`: проверить, что на шине нет коллизий и порт точно свободен.
