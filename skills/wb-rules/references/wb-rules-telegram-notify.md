# Telegram уведомления из wb-rules (direct и hybrid)

## Задача

Отправлять Telegram уведомления из `wb-rules` максимально быстро:
- напрямую, без запуска agent turn;
- в гибридном режиме, совмещая прямую отправку и wake-сигнал для OpenClaw.

## Режимы интеграции

1. `Direct`: `wb-rules -> POST /tools/invoke -> tool=message/send -> Telegram`
2. `Hybrid`: `wb-rules -> direct Telegram` и дополнительно `POST /hooks/wake` для агентной логики (контекст, анализ, follow-up).

Direct режим минимизирует задержку и не зависит от обработки агентом. Hybrid сохраняет мгновенное уведомление и добавляет интеллектуальную обработку.

## Аутентификация

Для `POST /tools/invoke` использовать **gateway token** (`gateway.auth.token` / `OPENCLAW_GATEWAY_TOKEN`).

`hooks.token` для `/hooks/wake` не подходит к `/tools/invoke`.

## Базовый direct-запрос

```bash
curl -sS http://127.0.0.1:18789/tools/invoke \
  -H "Authorization: Bearer $OPENCLAW_GATEWAY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "message",
    "action": "send",
    "args": {
      "channel": "telegram",
      "target": "123456789",
      "message": "Простое уведомление без запуска агента"
    }
  }'
```

## Рабочий пример на js

```bash
function shellEscapeSingleQuotes(s) {
  return String(s).replace(/'/g, "'\\''");
}

function sendTelegram(text) {
  var msg = shellEscapeSingleQuotes(text);
  var target = shellEscapeSingleQuotes(TELEGRAM_TARGET);

  // Token is taken from OpenClaw user service file to avoid hardcoding secrets in wb-rules.
  var cmd =
    "TOKEN=$(grep -m1 'OPENCLAW_GATEWAY_TOKEN=' /root/.config/systemd/user/openclaw-gateway.service | sed 's/.*=//'); " +
    "[ -n \"$TOKEN\" ] || exit 1; " +
    "curl -sS --max-time 3 http://127.0.0.1:18789/tools/invoke " +
    "-H 'Authorization: Bearer '" +
    '"$TOKEN" ' +
    "-H 'Content-Type: application/json' " +
    "--data '{\"tool\":\"message\",\"action\":\"send\",\"args\":{\"channel\":\"telegram\",\"target\":\"" + target + "\",\"message\":\"" + msg + "\"}}' " +
    ">/dev/null 2>&1";

  runShellCommand(cmd);
}
```


Для forum topic использовать `target` в формате `-1001234567890:topic:123`.

## Helper для wb-rules

```javascript
var GATEWAY_TOKEN = "REPLACE_ME";

function sendTelegramDirect(target, text) {
  var payload = JSON.stringify({
    tool: "message",
    action: "send",
    args: {
      channel: "telegram",
      target: target,
      message: text
    }
  }).replace(/'/g, "'\\''");

  var cmd =
    "curl -sS --max-time 3 http://127.0.0.1:18789/tools/invoke " +
    "-H 'Authorization: Bearer " + GATEWAY_TOKEN + "' " +
    "-H 'Content-Type: application/json' " +
    "--data '" + payload + "' >/dev/null 2>&1";

  runShellCommand(cmd);
}
```

## Пример правила (direct)

```javascript
defineRule("notify_telegram_direct", {
  whenChanged: "some/device/alarm",
  then: function (newValue) {
    if (newValue) {
      sendTelegramDirect("123456789", "Alarm: some/device/alarm=1");
    }
  }
});
```

## Пример правила (hybrid)

```javascript
defineRule("notify_telegram_hybrid", {
  whenChanged: "some/device/alarm",
  then: function (newValue) {
    if (!newValue) return;
    sendTelegramDirect("123456789", "Alarm: some/device/alarm=1");
    wakeOpenClaw("Telegram already sent, enrich context for incident", "next-heartbeat");
  }
});
```

`wakeOpenClaw(...)` брать из `references/openclaw-wb-rules-integration.md`.

## Диагностика

- `200` + `ok: true`: сообщение принято в обработку.
- `401`: неверный gateway token.
- `404`: tool недоступен (policy/allowlist).
- `400`: ошибка аргументов `channel/target/message`.
