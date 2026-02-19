# `wb-mcu-fw-flasher` (ручная прошивка / сервисные операции)

`wb-mcu-fw-flasher` нужен, когда автоматический `wb-mcu-fw-updater` не подходит: нет интернета, нужен конкретный `.wbfw`, устройство за Modbus-TCP шлюзом, или нужны сервисные действия (info/reset/bootloader).

Официальные источники:

- https://wiki.wirenboard.com/wiki/Wb-mcu-fw-flasher
- https://wiki.wirenboard.com/wiki/WB_Modbus_Devices_Firmware_Update
- Upstream: https://github.com/wirenboard/wb-mcu-fw-flasher

## Перед началом

- Если работаешь с `/dev/ttyRS485-*` напрямую на контроллере: останови `wb-mqtt-serial` (см. `references/system-and-logs.md`), иначе порт будет занят.
- Любые операции с bootloader потенциально рискованные: нужна стабильная связь и питание.

## Quick start

Получить информацию об устройстве без прошивки:

```bash
wb-mcu-fw-flasher -d /dev/ttyRS485-1 -a 25 --get-device-info
```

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


## Основные параметры (по wiki)

- `-d <port>`: последовательный порт (`/dev/ttyRS485-*`)
- `-a <id>`: Modbus slave ID
- `-f <file.wbfw>`: файл прошивки
- `--get-device-info`: прочитать версии bootloader/firmware и сигнатуры без прошивки
- `--reset-uart-settings`: сброс настроек UART
- `--reset-settings`: сброс настроек
- `--reset-calibrations`: сброс калибровок (опасно, делай только если это цель)
- `--update-bootloader`: обновить bootloader (опасно при потере питания)
- `--flash-bootloader <file>`: прошить bootloader из файла

## Bootloader и скорость (что важно понимать)

- Bootloader на многих устройствах работает на фиксированных параметрах `9600 8N2` (независимо от настроек EEPROM).
- Переход в bootloader возможен в нескольких режимах (в зависимости от прошивки/версии bootloader):
  - “обычный” переход в bootloader (часто влечёт `9600 8N2`);
  - “any-speed” (переход в bootloader, сохранив текущие UART параметры) возможен только при определённых версиях bootloader/firmware.

В CLI это обычно выражается флагами вида “перевести в bootloader и прошить” (например, `-j`, `-J`), но конкретные флаги и поддержка зависят от версии `wb-mcu-fw-flasher`. Если задача про any-speed, сверяйся с wiki и выводом `--help` на целевой системе.

### Ручной переход в bootloader через регистры (для понимания)

В документации встречаются следующие “управляющие” регистры main firmware:

- Holding register `129` (`0x81`): записать `1`, чтобы перейти в bootloader (обычно bootloader будет ждать на `9600 8N2`).
- Holding register `131` (`0x83`): записать `1`, чтобы перейти в bootloader, сохранив текущие UART настройки (нужно, чтобы bootloader был достаточно новый, и прошивка поддерживала этот режим).

Если задача про переход в bootloader, в первую очередь ориентируйся на `wb-mcu-fw-flasher` и его режимы, а регистры используй как “модель”, почему связь/скорость могла внезапно поменяться.

## Сервисные сбросы через bootloader (важно и опасно)

По документации bootloader поддерживает некоторые операции сброса. На практике они обычно оформлены флагами `wb-mcu-fw-flasher` (см. `--reset-*`), но полезно понимать смысл:

- `1000` (`0x03E8`): сбросить UART настройки и Modbus адрес к дефолтам (обычно адрес `1`, `9600N2`).
- `1001` (`0x03E9`): сброс калибровок (опасно; без поддержки лучше не делать).
- `1002` (`0x03EA`): сброс настроек, хранимых во FlashFS (обычно безопаснее, чем калибровки; зависит от версии bootloader/firmware).

Всегда явно проговаривай риск и проси подтверждение перед сбросами.

## Полезные readouts из main firmware (диагностика)

В документации встречаются регистры для чтения служебной информации:

- “Firmware signature”: holding registers `290..301`.
- “Bootloader version”: holding registers `330..337`.

Эти вещи полезны, чтобы проверить совместимость прошивки/подписи перед прошивкой и понять, какая версия bootloader установлена.


## Частые проблемы и риски

- Несколько устройств с одинаковым Modbus адресом это уже проблема.
  Сначала устранить конфликт адресов или обеспечить, что в bootloader находится только одно устройство.
- Потеря питания во время `--update-bootloader`/`--flash-bootloader` может “окирпичить” устройство: всегда предупреждай и проси подтверждение.

## Command / Expect / If not

- `Command`: `wb-mcu-fw-flasher -d /dev/ttyRS485-<N> -a <ID> --get-device-info`
- `Expect`: `Bootloader version`, `Firmware version`, `Firmware signature`.
- `If not`: `Failed to connect...` — проверить порт/адрес/скорость и занятость порта.

- `Command`: `wb-mcu-fw-flasher -D -d /dev/ttyRS485-<N> -a<ID> -j -f <file.wbfw>`
- `Expect`: успешная отправка info block и завершение без ошибок.
- `If not`: `Error while sending info block`/`Illegal data address` — ограничить повторные попытки, переходить к recovery/onsite.
