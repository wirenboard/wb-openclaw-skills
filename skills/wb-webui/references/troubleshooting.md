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
Проверить, что UI подключается к `/mqtt` того же хоста, а не напрямую к `:18883`.

## Симптом: кнопка нажимается, но устройство не меняется

Проверить, что публикация идет в `.../on`, а не в state-топик.

Параллельно подписаться:

```bash
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>/on' -v
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>' -v
mosquitto_sub -h 127.0.0.1 -t '/devices/<device>/controls/<control>/meta/error' -v
```

Если есть `meta/error`, проблема обычно на стороне драйвера/устройства, а не UI.

## Симптом: UI теряет соединение

Добавить авто-reconnect с backoff (например, 3-5 секунд), и индикатор online/offline в интерфейсе.

## Симптом: после правки UI видны "старые" значения

Проверить retained и время последнего апдейта устройства. Старые retained-сообщения могут маскировать проблему.

## Симптом: writable control в UI, но писать нельзя

Проверить:
- `meta/readonly`;
- ACL mosquitto;
- правильность target topic (`/on`).
