# Сервисы и логи на контроллере (systemctl / journalctl / dmesg)

Главная практическая причина читать этот reference: RS-485 порт на контроллере почти всегда занят `wb-mqtt-serial`. Для прямого доступа (например, `modbus_client`, `wb-modbus-scanner`, `wb-mcu-fw-flasher`) порт нужно освободить.

## Управление `wb-mqtt-serial`

Статус:

```bash
systemctl status wb-mqtt-serial
```

Остановить (освободить RS-485 порт):

```bash
systemctl stop wb-mqtt-serial
```

Запустить обратно:

```bash
systemctl start wb-mqtt-serial
```

Перезапуск:

```bash
systemctl restart wb-mqtt-serial
```

Важно: после любой “ручной” работы с `/dev/ttyRS485-*` возвращай `wb-mqtt-serial` в рабочее состояние (start/restart + проверка логов).

## Логи сервиса (journalctl)

Хвост логов:

```bash
journalctl -u wb-mqtt-serial -n 200 --no-pager
```

Следить в реальном времени:

```bash
journalctl -u wb-mqtt-serial -f
```

Логи за последний час:

```bash
journalctl -u wb-mqtt-serial --since "1 hour ago" --no-pager
```

## Системные логи (dmesg)

Полезно при проблемах с UART/драйверами/usb-serial:

```bash
dmesg -T | tail -n 200
```

## Command / Expect / If not

- `Command`: `systemctl status wb-mqtt-serial --no-pager`
- `Expect`: `Active: active (running)`.
- `If not`: `systemctl start wb-mqtt-serial`, затем проверить `journalctl`.

- `Command`: `systemctl stop wb-mqtt-serial && fuser /dev/ttyRS485-1 || true`
- `Expect`: порт свободен (нет PID в выводе).
- `If not`: остановить/завершить процесс, который держит порт.

- `Command`: `journalctl -u wb-mqtt-serial -n 200 --no-pager`
- `Expect`: нет повторяющихся `request timed out`/`invalid crc`.
- `If not`: проверить физику линии, параметры порта и корректность `slave_id -> path`.
