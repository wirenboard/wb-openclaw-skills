# wb-rules: краткий справочник API

## Движок — Duktape (ES5)

| Нельзя | Замена |
|---|---|
| `=>`, `const`, `let`, `class`, `` `template` ``, `...spread`, `Promise`/`async`/`await`, `"use strict"` | `function(){}`, `var`, `function F(){}`, конкатенация / `format()`, `Array.prototype.slice.call()`, таймеры + колбеки |

## defineRule

```javascript
var ruleId = defineRule("name", {
  whenChanged: "dev/ctrl" | ["dev/ctrl", ...] | function(){},
  // или: when: function(){},       // уровневый (устарел)
  // или: asSoonAs: function(){},   // фронтовый (устарел)
  // или: cron: "0 8 * * *",       // @hourly @daily @weekly @monthly @yearly
  then: function(newValue, devName, cellName) {}
});
```

Управление: `enableRule(id)`, `disableRule(id)`, `runRule(id)`, `runRules()`, `runRules(dev, cell)`.

## dev[] — чтение/запись

```javascript
var v = dev["device/control"];         // чтение
dev["device/control"] = value;         // запись
var t = dev["device/control#type"];    // метаданные: type|title|description|readonly|max|min|precision|units|error|order
dev["device/control#error"] = "msg";   // запись метаданных
```

`publish("/topic", "payload")` — произвольный MQTT.

## defineVirtualDevice

```javascript
defineVirtualDevice("id", {
  title: "T" | { en: "T", ru: "Т" },
  cells: {
    name: { type: "switch", value: false, readonly: false,
            title: "T", min: 0, max: 100, units: "°C", precision: 1,
            forceDefault: false, lazyInit: false, order: 1, error: "",
            enum: { "k": "Label" }, description: "..." }
  }
});
```

Типы: `switch`, `value`, `range`, `text`, `pushbutton`, `alarm`, `rgb`, `temperature`, `rel_humidity`, `voltage`, `power`, `concentration`.

## Device / Control API

```javascript
var d = getDevice("id");
d.isVirtual(); d.isControlExists("c"); d.controlsList();
d.addControl("c", {type,value,...}); d.removeControl("c");
d.setError("msg"); d.getError();

var c = getControl("dev", "ctrl");
c.getValue(); c.setValue(v);
c.getType(); c.setType(t);
c.getTitle(); c.setTitle({en:"",ru:""});
c.getReadonly(); c.setReadonly(b);
c.getMax(); c.setMax(n); c.getMin(); c.setMin(n);
c.getUnits(); c.setUnits(s);
c.getPrecision(); c.setPrecision(n);
c.getOrder(); c.setOrder(n);
c.getError(); c.setError(s);
c.setEnumTitles({ "key": { en: "", ru: "" } });
```

## Таймеры

```javascript
startTimer("name", ms);               // одноразовый
startTicker("name", ms);              // периодический
timers["name"].stop();
timers["name"].firing;                 // boolean, для when:

setTimeout(fn, ms); clearTimeout(id);
setInterval(fn, ms); clearInterval(id);
```

## Внешние команды

```javascript
runShellCommand("cmd", { exitCallback: function(code){} });

spawn("/usr/bin/prog", ["-a", "b"], {
  captureOutput: true, captureErrorOutput: true, input: "stdin",
  exitCallback: function(code, stdout, stderr) {}
});
```

## MQTT-трекинг

```javascript
trackMqtt("/devices/+/controls/+", function(obj) {
  // obj.topic, obj.value
});
```

## PersistentStorage

```javascript
var s = new PersistentStorage("key");                    // локальное
var g = new PersistentStorage("key", { global: true });  // глобальное
s["k"] = value;
s["obj"] = new StorableObject({ a: 1 });
```

## Модули

```javascript
// /etc/wb-rules-modules/mod.js
exports.fn = function() {};

// /etc/wb-rules/script.js
var mod = require("mod");
```

## Логирование

```javascript
log("msg {} {}", a, b);
log.debug(); log.info(); log.warning(); log.error();
var s = format("x={}", x);
var s2 = "x={}".format(x);
```

## Уведомления

```javascript
Notify.sendEmail("to@x.com", "subj" | {en:"",ru:""}, "body");
Notify.sendSMS("+7...", "text");
Notify.sendTelegramMessage("bot-token", "chat-id", "text");
```

## Алармы

```javascript
Alarms.load({
  deviceName: "id", deviceTitle: "T",
  recipients: [{ type: "email"|"sms"|"telegram", to:"", token:"", chatId:"" }],
  alarms: [{
    name: "id", cell: "dev/ctrl",
    minValue: n, maxValue: n, expectedValue: v,
    alarmMessage: "{}°C", noAlarmMessage: "{}°C",
    alarmDelayMs: ms, noAlarmDelayMs: ms,
    interval: sec, maxCount: n
  }]
});
Alarms.load("/path/to/config.json");
```

## Конфиг и утилиты

```javascript
var cfg = readConfig("/path.json", { logErrorOnNoFile: false });
defineAlias("short", "device/control");   // short = true; var v = short;
```

## Пути

| Путь | Назначение |
|---|---|
| `/etc/wb-rules/` | Пользовательские скрипты |
| `/usr/share/wb-rules/` | Системные скрипты (RO) |
| `/etc/wb-rules-modules/` | Пользовательские модули |
| `/var/run/wb-rules/` | Активные копии |

Диагностика: `journalctl -u wb-rules -f`, `systemctl restart wb-rules`.
