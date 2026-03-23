# wb-rules: полное руководство по API и написанию скриптов

---

## Где хранить скрипты

| Путь | Назначение |
|---|---|
| `/etc/wb-rules/` | Пользовательские правила (редактируются через веб-интерфейс) |
| `/usr/share/wb-rules/` | Системные правила (только чтение) |
| `/etc/wb-rules-modules/` | Пользовательские модули (подключаются через `require`) |
| `/usr/share/wb-rules-modules/` | Системные модули |

Файлы с расширением `.js` загружаются автоматически при старте сервиса. Активная копия скриптов находится в `/var/run/wb-rules/`.

---

## Ограничения движка (ECMAScript 5)

Движок — **Duktape (ES5)**. Следующие возможности ES6+ **не поддерживаются**:

| Нельзя | Правильно |
|---|---|
| `(x) => x + 1` | `function(x) { return x + 1; }` |
| `` `строка ${x}` `` | `"строка " + x` или `format("строка {}", x)` |
| `function f(x = 0)` | `function f(x) { x = x === undefined ? 0 : x; }` |
| `const x = 1` | `var x = 1;` |
| `let x = 1` | `var x = 1;` |
| `"use strict"` | — (не поддерживается) |
| `class Foo {}` | `function Foo() {}` |
| `...spread` | `Array.prototype.slice.call(args)` |
| `Promise`, `async/await` | Таймеры + колбеки |

---

## `defineRule` — определение правил

```javascript
defineRule(name, definition)
// или без имени:
defineRule(definition)
```

**Параметры `definition`:**

| Поле | Тип | Описание |
|---|---|---|
| `whenChanged` | string \| string[] \| function | Триггер на изменение значения |
| `when` | function | Уровневый триггер (устарел, но работает) |
| `asSoonAs` | function | Фронтовый триггер (устарел, но работает) |
| `cron` | string | Расписание (cron-выражение) |
| `then` | function | Обработчик срабатывания |

**Возвращает:** ID правила (число) — используется для `enableRule`/`disableRule`/`runRule`.

```javascript
var ruleId = defineRule("my-rule", {
  whenChanged: "wb-gpio/A1_IN",
  then: function(newValue, devName, cellName) {
    log("Изменилось: device={}, cell={}, value={}", devName, cellName, newValue);
  }
});
```

---

## Типы триггеров

### `whenChanged` — реакция на изменение

Срабатывает каждый раз, когда меняется значение контрола.

```javascript
// Один контрол
defineRule("single", {
  whenChanged: "wb-gpio/A1_IN",
  then: function(newValue) { /* ... */ }
});

// Несколько контролов
defineRule("multi", {
  whenChanged: ["wb-gpio/A1_IN", "wb-gpio/A2_IN"],
  then: function(newValue, devName, cellName) { /* ... */ }
});

// Функция (правило срабатывает, когда меняется результат)
defineRule("func", {
  whenChanged: function() {
    return dev["sensor/temperature"] > 25;
  },
  then: function() { /* ... */ }
});
```

### `cron` — расписание

Формат robfig/cron v3 (поддерживаются секунды):

```
<секунды> <минуты> <часы> <день месяца> <месяц> [<день недели>]
```

```javascript
defineRule("every-minute", {
  cron: "*/1 * * * *",          // каждую минуту
  then: function() { /* ... */ }
});

defineRule("daily-at-8", {
  cron: "0 8 * * *",            // каждый день в 08:00
  then: function() { /* ... */ }
});

defineRule("weekdays-at-9", {
  cron: "0 9 * * 1-5",          // по будням в 09:00
  then: function() { /* ... */ }
});

// Специальные ключевые слова
defineRule("hourly", {
  cron: "@hourly",              // каждый час
  then: function() { /* ... */ }
});
```

Специальные ключевые слова: `@yearly`, `@monthly`, `@weekly`, `@daily`, `@hourly`.

Также можно использовать вспомогательную функцию `cron()`:

```javascript
defineRule({
  when: cron("@hourly"),
  then: function() { /* ... */ }
});
```

### `when` — уровневый триггер (устарел)

Срабатывает, когда функция переходит из `false` в `true`, и продолжает выполняться пока условие истинно.

```javascript
defineRule("fan-control", {
  when: function() {
    return dev["wb-w1/temp"] > 60;
  },
  then: function() {
    dev["wb-gpio/FAN_OUT"] = true;
  }
});
```

### `asSoonAs` — фронтовый триггер (устарел)

Срабатывает **однократно** при переходе условия из `false` в `true`.

```javascript
defineRule("startup-once", {
  asSoonAs: function() {
    return dev["wb-gpio/READY_IN"] == 1;
  },
  then: function() {
    log("Устройство готово");
  }
});
```

> **Важно:** Не изменяйте состояние устройств внутри функций `when`/`asSoonAs`/`whenChanged`. Побочные эффекты должны быть только в `then`.

---

## Работа с устройствами — объект `dev`

### Чтение и запись

```javascript
// Чтение значения
var temp = dev["wb-w1/28-sensor"];
var relay = dev["wb-gpio/EXT1_OUT"];

// Альтернативный синтаксис через точку
var temp2 = dev["wb-w1"]["28-sensor"];

// Запись значения
dev["wb-gpio/EXT1_OUT"] = true;
dev["my-device/setpoint"] = 22.5;
dev["my-device/mode"] = "auto";
```

### Доступ к метаданным через `#`

```javascript
// Чтение метаданных
var type     = dev["wb-gpio/A1_IN#type"];
var title    = dev["wb-gpio/A1_IN#title"];
var readonly = dev["wb-gpio/A1_IN#readonly"];
var max      = dev["my-device/value#max"];
var min      = dev["my-device/value#min"];
var units    = dev["my-device/value#units"];
var error    = dev["my-device/value#error"];

// Запись метаданных
dev["my-virtual/control#title"]    = "Новое название";
dev["my-virtual/control#readonly"] = 1;
dev["my-virtual/control#error"]    = "Ошибка датчика";
dev["my-virtual/control#units"]    = "°C";
dev["my-virtual/control#max"]      = 100;
```

**Доступные поля метаданных:** `type`, `title`, `description`, `readonly`, `max`, `min`, `precision`, `units`, `error`, `order`.

### Публикация произвольного MQTT-топика

```javascript
publish("/devices/my-device/controls/status", "OK");
```

---

## Виртуальные устройства

### `defineVirtualDevice(deviceId, definition)`

```javascript
defineVirtualDevice("my-controller", {
  title: "Мой контроллер",                    // строка или объект с переводами
  title: { en: "My Controller", ru: "Мой контроллер" },
  cells: {
    // имя_контрола: { параметры }
  }
});
```

### Типы контролов

| Тип | Значения | Описание |
|---|---|---|
| `switch` | `true`/`false` | Переключатель |
| `value` | число | Числовое значение |
| `range` | число | Ползунок с `min`/`max` |
| `text` | строка | Текстовое поле |
| `pushbutton` | `1` при нажатии | Кнопка |
| `alarm` | `true`/`false` | Аварийный сигнал |
| `rgb` | `"R;G;B"` | Цвет (0-255) |
| `temperature` | число | Температура (°C) |
| `rel_humidity` | число | Влажность (%) |
| `voltage` | число | Напряжение (В) |
| `power` | число | Мощность (Вт) |
| `concentration` | число | Концентрация (ppm) |

### Параметры контрола

| Параметр | Тип | Описание |
|---|---|---|
| `type` | string | Тип контрола (обязательно) |
| `value` | any | Начальное значение |
| `title` | string \| object | Название (`{en: "...", ru: "..."}`) |
| `description` | string | Описание |
| `readonly` | boolean | Только для чтения |
| `forceDefault` | boolean | Сбрасывать к `value` при каждом старте |
| `lazyInit` | boolean | Не создавать в MQTT до первой записи |
| `max` | number | Максимальное значение |
| `min` | number | Минимальное значение |
| `precision` | number | Количество знаков после запятой |
| `units` | string | Единицы измерения (`"°C"`, `"W"`, `"%"`) |
| `order` | number | Порядок отображения |
| `error` | string | Сообщение об ошибке |
| `enum` | object | Список значений `{"key": "Название"}` |

### Пример с разными типами контролов

```javascript
defineVirtualDevice("climate", {
  title: { en: "Climate Control", ru: "Климат-контроль" },
  cells: {
    enabled: {
      type: "switch",
      value: false,
      title: { en: "Enabled", ru: "Включено" }
    },
    setpoint: {
      type: "range",
      value: 22,
      min: 10,
      max: 30,
      units: "°C",
      title: { en: "Setpoint", ru: "Уставка" }
    },
    mode: {
      type: "text",
      value: "auto",
      enum: { "auto": "Авто", "heat": "Нагрев", "cool": "Охлаждение" }
    },
    current_temp: {
      type: "temperature",
      value: 0,
      readonly: true,
      title: { en: "Current Temp", ru: "Текущая температура" }
    },
    reset: {
      type: "pushbutton",
      title: "Сброс"
    }
  }
});
```

---

## API устройств и контролов

### `getDevice(deviceId)` — объект устройства

```javascript
var device = getDevice("my-controller");

device.getDeviceId()              // → "my-controller"
device.isVirtual()                // → true/false
device.isControlExists("enabled") // → true/false
device.controlsList()             // → ["enabled", "setpoint", ...]
device.setError("Ошибка связи")
device.getError()                 // → "Ошибка связи"

// Динамическое добавление контрола
device.addControl("new-sensor", {
  type: "value",
  value: 0,
  units: "°C",
  readonly: true
});

device.removeControl("old-sensor");
```

### `getControl(deviceId, controlId)` — объект контрола

```javascript
var ctrl = getControl("my-controller", "setpoint");

ctrl.getId()              // → "setpoint"
ctrl.getValue()           // → 22
ctrl.setValue(25)

ctrl.getType()            // → "range"
ctrl.setType("value")

ctrl.getTitle()           // → "Уставка"
ctrl.setTitle({ en: "Setpoint", ru: "Уставка" })

ctrl.getReadonly()        // → false
ctrl.setReadonly(true)

ctrl.getMax()             // → 30
ctrl.setMax(35)
ctrl.getMin()             // → 10
ctrl.setMin(5)

ctrl.getUnits()           // → "°C"
ctrl.setUnits("K")

ctrl.getPrecision()       // → 1
ctrl.setPrecision(2)

ctrl.getOrder()           // → 1
ctrl.setOrder(5)

ctrl.getError()
ctrl.setError("Датчик недоступен")

// Для enum-контролов
ctrl.setEnumTitles({ "auto": { en: "Auto", ru: "Авто" } })
```

---

## Таймеры

### Именованные таймеры (рекомендуется)

Именованные таймеры интегрированы с системой правил — удобны для отложенных действий.

```javascript
// Одноразовый таймер (срабатывает один раз через N мс)
startTimer("lamp-off", 300000);    // 5 минут

// Периодический таймер (срабатывает каждые N мс)
startTicker("heartbeat", 60000);   // каждую минуту

// Остановка таймера
timers["lamp-off"].stop();

// Правило, реагирующее на таймер
defineRule("lamp-off-handler", {
  when: function() { return timers["lamp-off"].firing; },
  then: function() {
    dev["wb-gpio/LAMP_OUT"] = false;
  }
});
```

### Таймеры с колбеком

```javascript
// Одноразовый
var tid = setTimeout(function() {
  dev["wb-gpio/LAMP_OUT"] = false;
}, 5000);

// Периодический
var iid = setInterval(function() {
  log("Tick");
}, 10000);

// Остановка
clearTimeout(tid);
clearInterval(iid);
```

> Минимальный интервал — 1 мс. Интервалы менее 10 мс вызывают предупреждение о нагрузке на CPU.

### Пример: автоотключение света

```javascript
defineRule("light-button", {
  whenChanged: "wb-gpio/BUTTON_IN",
  then: function(pressed) {
    if (pressed) {
      dev["wb-gpio/LAMP_OUT"] = true;
      startTimer("light-off", 600000);  // 10 минут
    }
  }
});

defineRule("light-off-timer", {
  when: function() { return timers["light-off"].firing; },
  then: function() {
    dev["wb-gpio/LAMP_OUT"] = false;
  }
});
```

---

## Управление правилами

```javascript
var ruleId = defineRule("my-rule", { /* ... */ });

// Отключить правило (перестаёт срабатывать)
disableRule(ruleId);

// Включить обратно
enableRule(ruleId);

// Принудительно выполнить then-обработчик
runRule(ruleId);

// Пересчитать все правила (или только для конкретного устройства/контрола)
runRules();
runRules("wb-gpio", "A1_IN");
```

---

## Логирование

```javascript
// Все уровни
log("Простое сообщение");
log.debug("Отладка: значение = {}", value);
log.info("Информация: {} = {}", name, value);
log.warning("Предупреждение: температура {}", temp);
log.error("Ошибка: не удалось подключиться к {}", host);

// Краткие псевдонимы
debug("Отладочное сообщение");
```

### Форматирование строк

```javascript
// Плейсхолдер {}
log("Температура: {} °C, влажность: {} %", temp, humidity);

// Метод строки
var msg = "Температура: {} °C".format(temp);

// Шаблонные выражения {{expr}}
var msg2 = "Результат: {{2 + 2}}".xformat();  // "Результат: 4"
```

---

## Внешние команды

### `runShellCommand(cmd, options)`

```javascript
runShellCommand("systemctl restart my-service", {
  exitCallback: function(exitCode) {
    if (exitCode === 0) {
      log("Сервис перезапущен");
    } else {
      log.error("Ошибка перезапуска: код {}", exitCode);
    }
  }
});
```

### `spawn(command, args, options)`

```javascript
spawn("/usr/bin/curl", ["-s", "http://localhost/api/status"], {
  captureOutput: true,
  captureErrorOutput: true,
  exitCallback: function(exitCode, stdout, stderr) {
    if (exitCode === 0) {
      log("Ответ: {}", stdout);
    } else {
      log.error("Ошибка: {}", stderr);
    }
  }
});
```

**Параметры options:**

| Поле | Тип | Описание |
|---|---|---|
| `exitCallback` | function(code, stdout, stderr) | Вызывается по завершении |
| `captureOutput` | boolean | Захватывать stdout |
| `captureErrorOutput` | boolean | Захватывать stderr |
| `input` | string | Данные для stdin |

> Команды выполняются **асинхронно**. Не блокируйте обработчик правила ожиданием.

---

## MQTT-трекинг

Подписка на произвольные MQTT-топики (в том числе с wildcards):

```javascript
trackMqtt("/devices/+/controls/+", function(obj) {
  log("Топик: {}, Значение: {}", obj.topic, obj.value);
});

trackMqtt("/devices/wb-gpio/#", function(obj) {
  if (obj.value === "1") {
    log("GPIO активен: {}", obj.topic);
  }
});
```

**Объект `obj`:**
- `obj.topic` — полный путь MQTT-топика
- `obj.value` — строковое значение payload

---

## Persistent Storage — хранение состояния

Данные сохраняются между перезапусками сервиса и контроллера.

### Базовое использование

```javascript
// Создание хранилища (scope: только этот скрипт)
var storage = new PersistentStorage("my-script");

// Глобальное хранилище (общее для всех скриптов)
var globalStorage = new PersistentStorage("shared-data", { global: true });

// Чтение и запись
storage["counter"] = (storage["counter"] || 0) + 1;
storage["last-action"] = "opened";
var count = storage["counter"];
```

### Хранение объектов

Для хранения объектов используйте `StorableObject`:

```javascript
var storage = new PersistentStorage("my-script");

storage["config"] = new StorableObject({
  threshold: 25,
  enabled: true,
  name: "sensor-1"
});

// Чтение
var cfg = storage["config"];
log("Порог: {}", cfg.threshold);
```

### Пример: счётчик событий с сохранением

```javascript
var ps = new PersistentStorage("door-counter");

defineRule("count-door", {
  whenChanged: "wb-gpio/DOOR_IN",
  then: function(val) {
    if (val) {
      ps["open-count"] = (ps["open-count"] || 0) + 1;
      log("Дверь открыта {} раз", ps["open-count"]);
    }
  }
});
```

---

## Модули

### Создание модуля

```javascript
// /etc/wb-rules-modules/heating.js
exports.computeOutput = function(setpoint, current) {
  return current < setpoint - 0.5;
};

exports.HYSTERESIS = 0.5;
```

### Подключение модуля

```javascript
var heating = require("heating");

defineRule("thermostat", {
  whenChanged: "wb-w1/sensor",
  then: function(temp) {
    var on = heating.computeOutput(dev["thermostat/setpoint"], temp);
    dev["wb-gpio/HEATER_OUT"] = on;
  }
});
```

### Информация о скрипте

```javascript
log("Файл скрипта: {}", module.filename);
```

---

## Уведомления

Функции уведомлений доступны через объект `Notify`.

### Email

```javascript
Notify.sendEmail(
  "user@example.com",
  "Аварийный сигнал: температура превышена",
  "Текущая температура: " + temp + "°C"
);

// С переводом темы
Notify.sendEmail(
  "user@example.com",
  { en: "Temperature Alert", ru: "Превышение температуры" },
  "Температура: " + temp + "°C"
);
```

### SMS

```javascript
Notify.sendSMS("+79001234567", "Аварийный сигнал: " + message);

// С указанием команды для отправки
Notify.sendSMS("+79001234567", "Сообщение", "custom-sms-command");
```

### Telegram

```javascript
Notify.sendTelegramMessage(
  "123456789:AAF...",   // токен бота
  "987654321",          // ID чата
  "Аварийный сигнал: температура " + temp + "°C"
);
```

---

## Система алармов

Алармы — высокоуровневый механизм мониторинга с автоматическими уведомлениями.

### `Alarms.load(config)`

```javascript
Alarms.load({
  deviceName: "my-alarms",
  deviceTitle: { en: "My Alarms", ru: "Мои алармы" },

  // Получатели уведомлений
  recipients: [
    {
      type: "email",
      to: "admin@example.com",
      subject: { en: "Alert: {}", ru: "Аларм: {}" }
    },
    {
      type: "sms",
      to: "+79001234567"
    },
    {
      type: "telegram",
      token: "BOT_TOKEN",
      chatId: "CHAT_ID"
    }
  ],

  // Описание алармов
  alarms: [
    {
      name: "high-temp",
      cell: "wb-w1/28-sensor",
      maxValue: 80,                    // аларм если значение > 80
      alarmMessage: "Температура высокая: {}°C",
      noAlarmMessage: "Температура в норме: {}°C",
      alarmDelayMs: 5000,              // задержка активации (мс)
      noAlarmDelayMs: 10000,           // задержка деактивации (мс)
      interval: 300,                   // повтор уведомления каждые 300 с
      maxCount: 3                      // максимум 3 уведомления
    },
    {
      name: "low-temp",
      cell: "wb-w1/28-sensor",
      minValue: 5,                     // аларм если значение < 5
      alarmMessage: "Температура низкая: {}°C"
    },
    {
      name: "door-open",
      cell: "wb-gpio/DOOR_IN",
      expectedValue: 0,                // аларм если значение != 0
      alarmMessage: "Дверь открыта"
    }
  ]
});
```

### Параметры аларма

| Поле | Тип | Описание |
|---|---|---|
| `name` | string | Идентификатор аларма |
| `cell` | string | Контрол для мониторинга (`"device/control"`) |
| `minValue` | number | Аларм если значение ниже порога |
| `maxValue` | number | Аларм если значение выше порога |
| `expectedValue` | any | Аларм если значение не совпадает |
| `alarmMessage` | string | Сообщение при срабатывании (`{}` = значение) |
| `noAlarmMessage` | string | Сообщение при восстановлении |
| `alarmDelayMs` | number | Задержка активации аларма (мс) |
| `noAlarmDelayMs` | number | Задержка деактивации аларма (мс) |
| `interval` | number | Интервал повторных уведомлений (секунды) |
| `maxCount` | number | Максимальное число уведомлений |

### Загрузка из файла

```javascript
// Загрузить аларм-конфигурацию из JSON-файла
Alarms.load("/etc/wb-rules/my-alarms.conf");
```

---

## Чтение конфигурационных файлов

```javascript
// Чтение JSON-файла (поддерживаются комментарии)
var config = readConfig("/etc/wb-rules/my-config.json");
log("Порог: {}", config.threshold);

// Не логировать ошибку если файл отсутствует
var cfg = readConfig("/etc/wb-rules/optional.json", {
  logErrorOnNoFile: false
});
if (cfg) {
  // файл найден
}
```

---

## Утилиты

### Форматирование строк

```javascript
var msg = format("Температура: {}°C, влажность: {}%", temp, humidity);
```

### Псевдонимы контролов

```javascript
// Создать короткое имя для контрола
defineAlias("heaterOn", "wb-gpio/HEATER_OUT");

// Использование как обычной переменной
heaterOn = true;
var state = heaterOn;
```

---

## Диагностика и отладка

### Просмотр логов

```bash
# В реальном времени
journalctl -u wb-rules -f

# Последние 100 строк
journalctl -u wb-rules -n 100

# С временными метками
journalctl -u wb-rules --since "10 minutes ago"
```

### Проверка активных скриптов

```bash
# Активные копии скриптов
ls /var/run/wb-rules/

# Статус сервиса
systemctl status wb-rules
```

### Перезапуск сервиса

```bash
systemctl restart wb-rules
```

### Советы по отладке

1. Логируйте входные значения в критичных правилах:
   ```javascript
   then: function(newValue, dev, cell) {
     log.debug("Trigger: {}/{} = {}", dev, cell, newValue);
   }
   ```

2. Логируйте ветку принятого решения:
   ```javascript
   if (temp > threshold) {
     log.info("Включаем нагрев: temp={} > threshold={}", temp, threshold);
     dev["wb-gpio/HEATER"] = true;
   } else {
     log.debug("Нагрев не нужен: temp={}", temp);
   }
   ```

3. Для диагностики состояния используйте виртуальное устройство:
   ```javascript
   defineVirtualDevice("debug-info", {
     title: "Отладка",
     cells: {
       "last-temp":   { type: "value", value: 0, readonly: true },
       "rule-fires":  { type: "value", value: 0, readonly: true }
     }
   });
   ```

---

## Полные примеры

### Термостат

```javascript
defineVirtualDevice("thermostat", {
  title: { en: "Thermostat", ru: "Термостат" },
  cells: {
    enabled:  { type: "switch", value: false },
    setpoint: { type: "range",  value: 22, min: 10, max: 30, units: "°C" },
    mode:     { type: "text",   value: "heat",
                enum: { "heat": "Нагрев", "cool": "Охлаждение" } },
    heating:  { type: "switch", value: false, readonly: true },
    current:  { type: "temperature", value: 0, readonly: true }
  }
});

defineRule("thermostat", {
  whenChanged: [
    "wb-w1/28-aabbccddeeff",
    "thermostat/enabled",
    "thermostat/setpoint",
    "thermostat/mode"
  ],
  then: function() {
    var temp     = dev["wb-w1/28-aabbccddeeff"];
    var enabled  = dev["thermostat/enabled"];
    var setpoint = dev["thermostat/setpoint"];
    var mode     = dev["thermostat/mode"];

    dev["thermostat/current"] = temp;

    if (!enabled) {
      dev["wb-gpio/HEATER_OUT"] = false;
      dev["thermostat/heating"] = false;
      return;
    }

    var hyst = 0.5;
    var heating;
    if (mode === "heat") {
      heating = temp < setpoint - hyst;
    } else {
      heating = temp > setpoint + hyst;
    }

    dev["wb-gpio/HEATER_OUT"] = heating;
    dev["thermostat/heating"] = heating;
    log.info("Термостат: temp={}, setpoint={}, heating={}", temp, setpoint, heating);
  }
});
```

### Управление освещением по расписанию и кнопке

```javascript
var storage = new PersistentStorage("lighting");

defineVirtualDevice("lighting", {
  title: "Освещение",
  cells: {
    auto:       { type: "switch", value: true },
    on:         { type: "switch", value: false, readonly: true },
    "on-time":  { type: "text",   value: "07:00", readonly: true },
    "off-time": { type: "text",   value: "23:00", readonly: true }
  }
});

// Кнопка — ручное управление
defineRule("light-button", {
  whenChanged: "wb-gpio/BUTTON_IN",
  then: function(pressed) {
    if (!pressed) { return; }
    var cur = dev["wb-gpio/LAMP_OUT"];
    dev["wb-gpio/LAMP_OUT"] = !cur;
    dev["lighting/on"] = !cur;
  }
});

// Включение по расписанию
defineRule("light-on-schedule", {
  cron: "0 7 * * *",
  then: function() {
    if (!dev["lighting/auto"]) { return; }
    dev["wb-gpio/LAMP_OUT"] = true;
    dev["lighting/on"] = true;
    log("Освещение включено по расписанию");
  }
});

// Выключение по расписанию
defineRule("light-off-schedule", {
  cron: "0 23 * * *",
  then: function() {
    if (!dev["lighting/auto"]) { return; }
    dev["wb-gpio/LAMP_OUT"] = false;
    dev["lighting/on"] = false;
    log("Освещение выключено по расписанию");
  }
});
```

### Мониторинг с уведомлениями

```javascript
Alarms.load({
  deviceName: "monitoring",
  deviceTitle: "Мониторинг",
  recipients: [
    { type: "telegram", token: "TOKEN", chatId: "CHAT_ID" }
  ],
  alarms: [
    {
      name: "high-temp",
      cell: "wb-w1/28-sensor",
      maxValue: 80,
      alarmDelayMs: 30000,
      noAlarmDelayMs: 60000,
      interval: 600,
      alarmMessage: "Высокая температура: {}°C",
      noAlarmMessage: "Температура нормализовалась: {}°C"
    },
    {
      name: "no-power",
      cell: "wb-adc/Vin",
      minValue: 10,
      alarmMessage: "Низкое напряжение питания: {}В",
      noAlarmMessage: "Питание восстановлено: {}В"
    }
  ]
});
```

### Модуль с утилитами

```javascript
// /etc/wb-rules-modules/utils.js
exports.clamp = function(val, min, max) {
  return Math.max(min, Math.min(max, val));
};

exports.mapRange = function(val, inMin, inMax, outMin, outMax) {
  return outMin + (val - inMin) * (outMax - outMin) / (inMax - inMin);
};
```

```javascript
// /etc/wb-rules/main.js
var utils = require("utils");

defineRule("fan-speed", {
  whenChanged: "wb-w1/temp",
  then: function(temp) {
    // Преобразовать температуру 30-80°C в скорость вентилятора 0-100%
    var speed = utils.clamp(
      utils.mapRange(temp, 30, 80, 0, 100),
      0, 100
    );
    dev["wb-modbus/fan-speed"] = Math.round(speed);
  }
});
```
