# Troubleshooting WB WebUI

## Симптом: страница открывается, но нет данных

Проверка топиков:

```bash
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/+' -v
```

Если пусто:
- неверный `device id`;
- устройство не публикует данные;
- смотришь не тот брокер/контроллер.
- подписка слишком узкая: на WB control-имена могут содержать пробелы и вложенные meta-топики, поэтому для первичной диагностики часто полезнее `'/devices/<device>/controls/#'`.

Проверить discovery:

```bash
mosquitto_sub -h 127.0.0.1 -t '/devices/+/meta/name' -v -C 100
```

## Симптом: UI не подключается к MQTT

Проверить:

```bash
nginx -t
ss -tlnp | grep 18883
```

В браузере смотреть Console/Network, особенно websocket ошибки.
Проверить, что UI подключается к `/mqtt` (см. `nginx-publish.md`).

Проверить в nginx access.log, есть ли handshake:

```bash
tail -n 200 /var/log/nginx/access.log | grep '/mqtt'
```

Ожидается `GET /mqtt ... 101` при открытии страницы.
Если `/mqtt` в логе нет вообще — JS падает до попытки connect (ошибка в клиентском коде/инициализации).

## Симптом: MQTT init error (или падение JS до connect)

Типовые причины:
- неверная сигнатура конструктора `Paho.Client`;
- перепутанный namespace (`Paho.MQTT.*` вместо `Paho.*` для текущего bundle);
- старый JS из кэша браузера.

Проверить в Console:

```javascript
typeof window.Paho
typeof window.Paho?.Client
typeof window.Paho?.Message
```

Ожидается: `object`, `function`, `function`.

Исправить создание клиента — валидные сигнатуры см. в `js-snippets.md` → «Create Paho client».

После правки добавить cache-busting (`app.js?v=<rev>`) и сделать hard refresh.

## Симптом: кнопка нажимается, но устройство не меняется

Проверить, что публикация идет в `.../on`, а не в state-топик.

Параллельно подписаться:

```bash
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>/on' -v
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>' -v
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>/meta/error' -v
```

Если есть `meta/error`, проблема обычно на стороне драйвера/устройства, а не UI.

## Симптом: кнопки/переключатели иногда не срабатывают или срабатывают с задержкой

Частая причина: полный rerender UI на каждый MQTT message. При шумной телеметрии (например, `Current Motion`, `Sound Level`) интерактивный элемент пересоздается прямо во время клика.

Что проверить и исправить:
- Не пересоздавать DOM-элементы writable-контролов при каждом апдейте.
- Обновлять switch/button точечно (только `class`, `disabled`, `text`).
- Read-only виджеты рендерить батчами (`requestAnimationFrame`/throttle).
- После publish в `/on` ставить pending и ждать ACK по state-топику; на таймауте показывать `ACK timeout`.
- Для команд на критичных линиях использовать `qos=1`.

Быстрый smoke-test:
- Включить лог отправки команды + ACK в UI.
- Параллельно подписаться:

```bash
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>/on' -v
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>' -v
```

Если `/on` приходит мгновенно, а state сильно позже — задержка не в клике UI, а дальше по цепочке (driver/device/bus).

## Симптом: UI теряет соединение

Добавить авто-reconnect с backoff (например, 3-5 секунд), и индикатор online/offline в интерфейсе.

## Симптом: после правки UI видны "старые" значения

Проверить retained и время последнего апдейта устройства. Старые retained-сообщения могут маскировать проблему.

## Симптом: writable control в UI, но писать нельзя

Проверить:
- `meta/readonly`;
- ACL mosquitto;
- правильность target topic (`/on`).
