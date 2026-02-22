# Интеграция OpenClaw и wb-rules

## Цель

Собрать минимальную и надежную двустороннюю интеграцию без жесткой привязки к одному формату событий или фиксированной схеме MQTT-топиков.

## Базовая архитектура

1. `OpenClaw -> MQTT`: OpenClaw публикует команды/сигналы в MQTT, `wb-rules` реагирует на изменения control.
2. `wb-rules -> OpenClaw`: `wb-rules` вызывает HTTP hook `POST /hooks/wake` (обычно через `curl`).

Этого достаточно для большинства сценариев автоматизации.

## Настройка hooks в OpenClaw

Включить hooks в `openclaw.json` и задать токен, использовать loopback (`127.0.0.1`).

Пример:

```json5
{
  hooks: {
    enabled: true,
    token: "replace-with-strong-token",
    path: "/hooks",
    defaultSessionKey: "hook:ingress",
    allowRequestSessionKey: false,
    allowedSessionKeyPrefixes: ["hook:"]
  }
}
```

После изменения конфигурации перезапустить OpenClaw gateway.

## Вызов hooks из wb-rules

Пример запроса:

```bash
curl -sS -X POST http://127.0.0.1:18789/hooks/wake \
  -H "Authorization: Bearer $OPENCLAW_HOOKS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text":"Door opened","mode":"now"}'
```

`mode`:
- `now`: реакция сразу.
- `next-heartbeat`: обработка на ближайшем heartbeat.

## Пример helper для wb-rules

```javascript
var HOOK_TOKEN = "REPLACE_ME";

function wakeOpenClaw(text, mode) {
  var payload = JSON.stringify({
    text: text,
    mode: mode || "next-heartbeat"
  }).replace(/'/g, "'\\''");

  var cmd =
    "curl -sS --max-time 2 -X POST http://127.0.0.1:18789/hooks/wake " +
    "-H 'Authorization: Bearer " + HOOK_TOKEN + "' " +
    "-H 'Content-Type: application/json' " +
    "--data '" + payload + "' >/dev/null 2>&1";

  runShellCommand(cmd);
}
```

Пример использования:

```javascript
defineRule("notify_openclaw_example", {
  whenChanged: "some/device/control",
  then: function (newValue) {
    if (newValue) {
      wakeOpenClaw("Event from wb-rules: some/device/control=1", "next-heartbeat");
    }
  }
});
```

## Ограничение частоты вызовов

Чтобы не перегружать OpenClaw, можно добавить throttling:

```javascript
var lastCallByKey = {};

function wakeThrottled(key, text, minIntervalMs) {
  var now = Date.now();
  var last = lastCallByKey[key] || 0;
  if (now - last < minIntervalMs) return false;
  lastCallByKey[key] = now;
  wakeOpenClaw(text, "next-heartbeat");
  return true;
}
```

Если события нельзя терять, использовать очередь и отправку батчем вместо strict-throttle.

## Публикация из OpenClaw в MQTT

Использовать любой доступный путь публикации:
- локальный вызов `mosquitto_pub`;
- python script;
- другой доступный.

## Практические правила
- OpenClaw публикует событие/команду, `wb-rules` принимает решение и выполняет локальную автоматику.
- `wb-rules` может извещать OpenClaw о событиях или о результате обработки запроса.
- Не переусложнять топики заранее, выбирать структуру под конкретный сценарий.
- Передавать в событии минимум полезного контекста: что произошло, где, когда.

## Telegram без agent turn

`wb-rules` может отправлять Telegram напрямую через `POST /tools/invoke` (`tool=message`, `action=send`) и не запускать agent turn.

Детали, примеры helper-функций и диагностика: `references/wb-rules-telegram-notify.md`.
