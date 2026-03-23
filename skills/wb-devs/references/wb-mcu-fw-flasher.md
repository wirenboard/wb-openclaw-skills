# `wb-mcu-fw-flasher` (ручная прошивка / сервисные операции)

`wb-mcu-fw-flasher` нужен, когда автоматический `wb-mcu-fw-updater` не подходит: нет интернета, нужен конкретный `.wbfw`, устройство за Modbus-TCP шлюзом, или нужны сервисные действия.

Официальные источники:

- https://wiki.wirenboard.com/wiki/Wb-mcu-fw-flasher
- https://wiki.wirenboard.com/wiki/WB_Modbus_Devices_Firmware_Update
- Upstream: https://github.com/wirenboard/wb-mcu-fw-flasher

## Перед началом

- Если работаешь с `/dev/ttyRS485-*` напрямую на контроллере: останови `wb-mqtt-serial` (см. `references/systemd-and-logs.md`), иначе порт будет занят.
- Любые операции с bootloader потенциально рискованные: нужна стабильная связь и питание.

## Quick start

Получить информацию об устройстве без прошивки:

```bash
wb-mcu-fw-flasher -d /dev/ttyRS485-1 -a 25 --get-device-info
```

Если устройство находится только в bootloader и не отвечает на дефолтных `9600`, сначала проверь связь через `modbus_client` по `holding 290..301`, затем подбери `-B` (часто `115200`):

```bash
modbus_client --debug -mrtu -b115200 -pnone -s2 /dev/ttyRS485-2 -a79 -t0x03 -r290 -c12
wb-mcu-fw-flasher -D -d /dev/ttyRS485-2 -a 79 -B 115200 --get-device-info
```

Ожидаемо для “пустого” устройства: `Bootloader version` и `Firmware signature` читаются, а `Firmware version` может завершиться ошибкой вида `Maybe device is in bootloader?`.

Прошить файл (типичный сценарий):

```bash
wb-mcu-fw-flasher -d /dev/ttyRS485-1 -a 25 -f ./firmware.wbfw
```

Эти команды предполагают локальный запуск на самом контроллере.

## Optional: “remote” сценарий (scp + прошивка на другом контроллере по сети)


1) Скопировать `.wbfw` на remote-контроллер (удобно в RAM FS, чтобы не писать на флеш):

```bash
scp ./firmware.wbfw root@<wb-ip>:/var/run/shm/
```

2) На remote-контроллере: при необходимости остановить `wb-mqtt-serial`, прошить, запустить обратно:

```bash
ssh root@<wb-ip> '
  systemctl stop wb-mqtt-serial
  wb-mcu-fw-flasher -d /dev/ttyRS485-1 -a 25 -f /var/run/shm/firmware.wbfw
  systemctl start wb-mqtt-serial
'
```


## Основные параметры

Порт и адрес:
- `-d <port>`: последовательный порт (`/dev/ttyRS485-*`), обязательный
- `-a <id>`: Modbus slave ID (по умолчанию 1, диапазон 0–247)

Прошивка:
- `-f <file.wbfw>`: файл прошивки или загрузчика в формате `.wbfw`

Переход в bootloader:
- `-j`: перейти в bootloader через регистр 129, связь с bootloader на скорости из `-B` (по умолчанию 9600 8N2)
- `-J`: перейти в bootloader через регистр 131, связь с bootloader на скорости из `-b` (сохраняя текущую скорость). Несовместим с `-B`
- `-j` и `-J` нельзя использовать одновременно

Скорость и параметры линии:
- `-b <baud>`: скорость для связи с firmware (по умолчанию 9600)
- `-B <baud>`: скорость для связи с bootloader (по умолчанию 9600). Несовместим с `-J`
- `-p <parity>`: чётность: N (none), E (even), O (odd). По умолчанию N
- `-s <stopbits>`: стоп-биты для связи с firmware (1 или 2). Bootloader всегда использует 2 стоп-бита независимо от `-s`
- Поддерживаемые скорости: 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 230400

Прочее:
- `-t <timeout>`: таймаут ответа в секундах (по умолчанию 10.0, для bootloader минимум 5.0)
- `-D`: режим отладки (подробный лог операций)
- `--get-device-info`: только чтение информации (bootloader version, firmware version, firmware signature) без прошивки

Сервисные сбросы (выполняются через bootloader, опасно):
- `-u`: сброс UART настроек и Modbus адреса к заводским
- `-e`: форматирование EEPROM
- `-w`: стирание настроек FlashFS (без калибровок и UART)
- `-W`: полное стирание FlashFS (настройки + UART + калибровки)

## Bootloader и скорость (что важно понимать)

- Bootloader всегда использует 2 стоп-бита (8N2), независимо от параметра `-s`.
- `-j` (регистр 129): переход в bootloader, связь на скорости `-B` (по умолчанию 9600). Типичный сценарий.
- `-J` (регистр 131): переход в bootloader с сохранением текущей скорости firmware (из `-b`). Флаг `-B` нельзя использовать вместе с `-J`. Требует поддержки со стороны bootloader/firmware.
- После отправки команды перехода flasher ждёт 2 секунды перед продолжением.

### Ручной переход в bootloader через регистры (для понимания)

Holding register `129` (`0x81`): записать `1` → bootloader на 9600 8N2 (флаг `-j`).
Holding register `131` (`0x83`): записать `1` → bootloader на текущей скорости (флаг `-J`).

## Сервисные сбросы через bootloader (важно и опасно)

Сбросы выполняются через флаги `-u`, `-e`, `-w`, `-W` (см. "Основные параметры"). На уровне Modbus bootloader это запись в управляющие регистры:

- `1000` (`0x03E8`): сбросить UART настройки и Modbus адрес к дефолтам (флаг `-u`)
- `1001` (`0x03E9`): форматирование EEPROM (флаг `-e`)
- `1002` (`0x03EA`): стирание настроек FlashFS (флаг `-w`)

Всегда явно проговаривай риск и проси подтверждение перед сбросами.

## Полезные readouts из main firmware (диагностика)

В документации встречаются регистры для чтения служебной информации:

- “Firmware signature”: holding registers `290..301`.
- “Bootloader version”: holding registers `330..337`.

Эти вещи полезны, чтобы проверить совместимость прошивки/подписи перед прошивкой и понять, какая версия bootloader установлена.


## Частые проблемы и риски

- Несколько устройств с одинаковым Modbus адресом это уже проблема.
  Сначала устранить конфликт адресов или обеспечить, что в bootloader находится только одно устройство.
- Потеря питания во время прошивки загрузчика может “окирпичить” устройство: всегда предупреждай и проси подтверждение.
- `Error while sending info block: Slave device or server failure` — сигнатура файла `.wbfw` не совпадает с сигнатурой устройства. Проверить через `--get-device-info` и подобрать файл с точно совпадающей сигнатурой.
- `Failed to connect ... at bootloader settings` на `9600` не исключает живой bootloader: проверяй `modbus_client -t0x03 -r290 -c12` и пробуй `-B 115200` (для debug/тестовых сценариев это частый рабочий вариант).


## Command / Expect / If not

- `Command`: `wb-mcu-fw-flasher -d /dev/ttyRS485-<N> -a <ID> --get-device-info`
- `Expect`: `Bootloader version`, `Firmware version`, `Firmware signature`.
- `If not`: `Failed to connect...` — проверить порт/адрес/скорость и занятость порта.

- `Command`: `wb-mcu-fw-flasher -D -d /dev/ttyRS485-<N> -a<ID> -j -f <file.wbfw>`
- `Expect`: успешная отправка info block и завершение без ошибок.
- `If not`: `Error while sending info block`/`Illegal data address` — ограничить повторные попытки, переходить к recovery/onsite.
