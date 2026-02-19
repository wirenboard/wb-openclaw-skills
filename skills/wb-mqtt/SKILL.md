---
name: wb-mqtt
description: 'Тестировать шаблоны устройств wb-mqtt-serial на реальном контроллере Wiren Board: скомпилировать .json.jinja (если нужно), задеплоить .json в /etc/wb-mqtt-serial.conf.d/templates, подключить template через device_type в /etc/wb-mqtt-serial.conf, проверить результат по MQTT retained-топикам (в т.ч. через scripts/describe_device.py).'
---

# WB MQTT Template

 - TODO: описание шаблонов для wb-mqtt-serial

## Что нужно чтобы установить шаблон

- Локальный файл(ы) шаблона: `.json` или `.json.jinja` (и способ сборки/рендера для `.jinja`).
- Параметры устройства для `wb-mqtt-serial`: `ports[].path` (например `/dev/ttyRS485-1`), скорость/параметры линии, `slave_id`.
- Какой "тестовый" `device_type` будет использоваться (чтобы избежать коллизий с прод-шаблонами).

## Важно (безопасность и коллизии)

- Пользовательские шаблоны нужно класть в `/etc/wb-mqtt-serial.conf.d/templates`. Они имеют приоритет над встроенными из `/usr/share/wb-mqtt-serial/templates` (не правь встроенные). 
- Не перезаписывай существующие файлы в `/etc/wb-mqtt-serial.conf.d/templates` без явного подтверждения.
- Для тестов предпочитай уникальный `device_type` (например с префиксом `tpl1_...`). В upstream также рекомендуют подход с префиксом `tpl<N>_` для новых версий шаблонов и полем `deprecated` для старых.

## Workflow

Ниже даны шаги, которые дополняют (а не заменяют) `wb-devs`. Все команды про SSH/systemctl/journalctl/mosquitto_sub/mosquitto_pub бери оттуда.

### 0) Preflight: окружение и зависимости

- Проверь Python-зависимости для helper-скриптов:
  - `python3 -c "import jinja2"` для `scripts/render_jinja.py`
  - `python3 -c "import paho.mqtt.client"` для `scripts/describe_device.py`
- Если зависимость отсутствует, явно сообщи пользователю и предложи установить (через `pip3`)

### 1) Подготовь шаблон `.json`

- Если у тебя `.json.jinja`, срендери его в чистый `.json`:
  - `python3 scripts/render_jinja.py <template.json.jinja> -o <template.json>`
- Быстро посмотреть, что внутри получилось: `python3 scripts/template_summary.py <template.json>` (покажет `device_type`, базовый `device.id` и список `channels`).
- Если `template_summary.py` показывает `device_type: null`, считай шаблон "нестандартным/legacy" и не пытайся автоматически генерировать `devices[]` только по этому файлу.
  - В таком случае опирайся на уже рабочий пример устройства в текущем `/etc/wb-mqtt-serial.conf` и адаптируй его поля под тест.
  - Отдельно зафиксируй в отчете, что для этого шаблона автогенерация сниппета (`gen_device_config_snippet.py`) неприменима.

### 2) Задеплой шаблон на контроллер

- Проверь содержимое `/etc/wb-mqtt-serial.conf.d/templates` и заранее договорись, можно ли перезаписывать.
- Скопируй `.json` в `/etc/wb-mqtt-serial.conf.d/templates`.

### 3) Подключи устройство в `wb-mqtt-serial.conf`

Два рабочих пути:

1. Пользователем через веб-интерфейс "Serial devices": выбрать/добавить устройство и указать `device_type`, `slave_id`, параметры порта.
2. Правкой `/etc/wb-mqtt-serial.conf`: найти нужный элемент в `ports[]` и добавить в `devices[]` новый девайс, где:
   - `device_type` совпадает со строкой `device_type` из шаблона
   - `slave_id` это Modbus адрес
   - `name` опционально (если не задано, обычно формируется из имени в шаблоне + `slave_id`)
   - `channels`: включи нужные каналы по `name` (как они называются в шаблоне). Если нужно быстро включить все каналы, сгенерируй заготовку: `python3 scripts/gen_device_config_snippet.py <template.json> --slave-id <N>`
   - Если у шаблона нет `device_type`, используй ручной путь: копируй структуру рабочего устройства из того же конфига и меняй только необходимые поля для теста.

Если не уверен в формате `channels` в вашем конфиге (проекты/версии могли отличаться): скопируй структуру `devices[]/channels[]` из уже работающего устройства в этом же `/etc/wb-mqtt-serial.conf` и адаптируй только имена каналов.

### 4) Перезапусти драйвер и проверь ошибки

- Перезапусти `wb-mqtt-serial`.
- Проверь логи на ошибки уровня template/config/parse.

### 5) Проверь результат в MQTT (retained)

#### Как получить `device_id` в MQTT (частая путаница)

- В шаблоне есть `device.id` (базовая часть).
- По документации wb-mqtt-serial templates, при обычной работе `device_id` формируется как `<device.id>_<slave_id>` (если `device.id` не содержит `%`).
- Дальше проверяй `/devices/<device_id>/...` (meta, controls, ошибки).

#### describe_device (проверка "как видит HA/WB UI")

Используй `scripts/describe_device.py` чтобы собрать полный описывающий JSON со всех retained-топиков устройства:

```bash
python3 scripts/describe_device.py --broker <controller_ip> <device_id>
```

Если ругается на `paho-mqtt`: установи зависимость на хосте `pip3 install paho-mqtt`.

Сверь:
- список `controls` с ожидаемыми каналами в шаблоне
- `meta` (название, производитель/модель, и т.п., если шаблон их публикует)

#### Сверка регистров с официальной документацией (WB устройства)

Если шаблон описывает устройство Wiren Board (или совместимое устройство, где критичны адреса/типы регистров), сверяй:
- адреса регистров
- типы данных/масштабы/единицы измерения
- различия по версиям устройства/прошивки

Точка входа: `references/modbus-register-maps.md`.

### 6) Откат/очистка

- Удали тестовый шаблон из `/etc/wb-mqtt-serial.conf.d/templates` если он был только для проверки.
- Верни `/etc/wb-mqtt-serial.conf` к исходному состоянию (бэкап).
- Перезапусти `wb-mqtt-serial` и убедись, что основной стенд работает.

## Типовые причины, почему "не завелось"

- `device_type` в конфиге не совпадает с `device_type` в шаблоне.
- Коллизия имени: твой тестовый шаблон переопределил встроенный или другой пользовательский (поэтому нужен уникальный `device_type` и проверка содержимого `/etc/wb-mqtt-serial.conf.d/templates`).
- Тайминги линии RS-485 (в т.ч. `guard_interval_us`, `frame_timeout_ms`) и неверные параметры порта приводят к таймаутам/CRC в логах.

## Навигация

- Полезные upstream-материалы и конвенции: `references/upstream.md`
- Документация по Modbus-регистрам устройств WB (для сверки шаблонов): `references/modbus-register-maps.md`
- Работа с физическими устройствами: skill `wb-devs`
