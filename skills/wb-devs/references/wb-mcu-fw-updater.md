# `wb-mcu-fw-updater` (авто-обновление прошивок на контроллере)

`wb-mcu-fw-updater` предназначен для автоматического обновления/восстановления прошивок Wiren Board Modbus устройств непосредственно с контроллера.

Официальные источники:

- https://wiki.wirenboard.com/wiki/Wb-mcu-fw-updater
- https://wiki.wirenboard.com/wiki/WB_Modbus_Devices_Firmware_Update

## Где работает и когда выбирать

- Работает на контроллерах Wiren Board. На “обычном” Linux вне контроллера этот инструмент обычно не поддерживается: там использовать `wb-mcu-fw-flasher` (см. `references/wb-mcu-fw-flasher.md`).
- Часто требует интернет (чтобы скачать актуальные прошивки), если не используется режим с локальным файлом.

## Режимы (что делают)

Основные режимы:

- `update-fw`: обновить firmware у устройства по порту и Modbus адресу.
- `update-bl`: обновить bootloader (обычно затем прошивает и firmware).
- `recover`: восстановить устройство, которое “застряло” в bootloader после неудачного обновления.
- `flash-file`: прошить конкретный `.wbfw` файл (когда нужно прошить “точно этот файл”).

Режимы для массовых операций на контроллере:

- `update-all`: обновить все устройства из конфигурации `wb-mqtt-serial`.
- `recover-all`: восстановить все устройства из конфигурации `wb-mqtt-serial`, которые в bootloader.

Дополнительно (встречается в новых версиях):

- `update-cmp`: обновление внутренних компонентов (режим для тестирования; по документации доступен начиная с `wb-mcu-fw-updater >= 1.14.2`).

## Быстрые примеры

Обновить firmware:

```bash
wb-mcu-fw-updater update-fw /dev/ttyRS485-1 -a 70
```

Прошить конкретный файл:

```bash
wb-mcu-fw-updater flash-file /dev/ttyRS485-1 -a 70 /tmp/device.wbfw
```

Обновить bootloader:

```bash
wb-mcu-fw-updater update-bl /dev/ttyRS485-1 -a 153
```

Восстановление (если устройство в bootloader):

```bash
wb-mcu-fw-updater recover /dev/ttyRS485-1 -a 10
```

## Command / Expect / If not

### Pre-check (обязательно)

- `Command`: `modbus_client -mrtu -pnone -s2 -b9600 /dev/ttyRS485-<N> -a<ID> -t3 -r330 -c8`
- `Expect`: `SUCCESS ... Data: ... 0x00XX` (последний регистр = `337`)
- `If not`: проверить правильный порт/адрес и что порт свободен.

Решение по pre-check:

- если в `337` установлен бит `0x0080`, устройство считать тестовым и не запускать автообновление без отдельного подтверждения.

### Update

- `Command`: `wb-mcu-fw-updater update-fw --debug -f /dev/ttyRS485-<N> -a <ID> [--version X.Y.Z]`
- `Expect`:
  - `FW version for ...`
  - `Update: <old> -> <new>` (если есть апдейт) или `Is actual: <old> -> <old>`
  - `Done` при успешном завершении
- `If not`:
  - `Device or resource busy` / интерактивный prompt про paused clients: освободить порт, убрать параллельные процессы;
  - `Error while sending info block` или `Slave reported device failure`: ограничить дальнейшие удаленные попытки и перейти к recovery/onsite.

Выбор версии updater (очень важно):

- `wb-mcu-fw-updater` без `--version` читает `fw/by-signature/release-versions.yaml` и берёт путь по текущему релизу контроллера/каналу.
- Поэтому файл в `main/latest.wbfw` может быть новее, но updater выберет pinned-версию из `release-versions.yaml`.

Быстрая проверка, что именно выберется:

```bash
python3 - <<'PY'
import yaml, urllib.request
sig='device_signature'         # заменить
release='wb-2507-cb8ea449'     # заменить на ваш release key
u='https://fw-releases.wirenboard.com/fw/by-signature/release-versions.yaml'
d=yaml.safe_load(urllib.request.urlopen(u,timeout=20).read().decode())['releases'][sig]
print('stable :', d.get('stable'))
print(release+':', d.get(release))
PY
```

- `Expect`: путь вида `fw/by-signature/<sig>/main/<version>.wbfw`.
- `If not`: если ключа релиза нет, ориентироваться на `stable/testing/unstable` и лог updater (`FW version for ...`).

### Post-check

- `Command`: `wb-mcu-fw-flasher -d /dev/ttyRS485-<N> -a<ID> --get-device-info`
- `Expect`: целевая версия firmware видна в ответе.
- `If not`: зафиксировать инцидент и проверить `journalctl -u wb-mqtt-serial`.

## Полезные флаги и безопасность

- `--debug`: включить подробный лог (почти всегда стоит добавлять при разборе проблем).
- `--force`: принудительные действия (использовать осознанно).
- `--restore-defaults`: опасно, сбрасывает настройки/калибровки (использовать только если это действительно цель, и после явного подтверждения).
- Перед `update-fw` делать pre-check служебного маркера загрузчика:
  - прочитать `330..337`;
  - если в регистре `337` установлен бит `0x0080`, устройство считать тестовым и не запускать автоматическое обновление без отдельного подтверждения.

Если задача про массовое обновление (`update-all`/`recover-all`), сначала убедись, что конфигурация `wb-mqtt-serial` описывает правильные порты и адреса. Иначе легко “попасть” не в то устройство.

## Типовые проблемы

- `Device or resource busy`: порт занят `wb-mqtt-serial`. В зависимости от сценария останови сервис (`references/system-and-logs.md`) и повтори.
- Нет связи/таймауты: неверные UART параметры/адрес, проблемы линии, конфликт адресов.
