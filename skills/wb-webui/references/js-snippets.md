# JS snippets для WB WebUI (design-agnostic)

Использовать эти функции как строительные блоки. Они не задают layout/дизайн и покрывают только MQTT/UI-логику.

## Topic helpers

```javascript
function baseControlsTopic(deviceId) {
  return `/devices/${deviceId}/controls/`;
}

function stateTopic(deviceId, controlId) {
  return `${baseControlsTopic(deviceId)}${controlId}`;
}

function commandTopic(deviceId, controlId) {
  return `${stateTopic(deviceId, controlId)}/on`;
}
```

## Parse topic -> runtime model patch

```javascript
function parseControlMessage(deviceId, topic, payload) {
  const base = baseControlsTopic(deviceId);
  if (!topic.startsWith(base)) return null;

  const rest = topic.slice(base.length);
  if (rest.includes('/meta/')) {
    const i = rest.indexOf('/meta/');
    const control = rest.slice(0, i);
    const key = rest.slice(i + 6);
    return { control, meta: { [key]: payload } };
  }

  return { control: rest, value: payload };
}
```

## Normalize metadata values

```javascript
function normalizeMeta(meta) {
  const out = { ...meta };
  if ('readonly' in out) out.readonly = out.readonly === '1' || out.readonly === 'true';
  if ('min' in out) out.min = Number(out.min);
  if ('max' in out) out.max = Number(out.max);
  if ('order' in out) out.order = Number(out.order);
  return out;
}
```

## Apply patch to runtime model

```javascript
function upsertControl(model, control) {
  if (!model.has(control)) model.set(control, { type: 'value' });
  return model.get(control);
}

function applyPatch(model, patch) {
  const item = upsertControl(model, patch.control);
  if (patch.value !== undefined) item.value = patch.value;
  if (patch.meta) Object.assign(item, normalizeMeta(patch.meta));
}
```

## Publish command safely

```javascript
function publishCommand(client, deviceId, controlId, value, model) {
  const control = model.get(controlId);
  if (control && control.readonly) return { ok: false, reason: 'readonly' };

  const msg = new Paho.Message(String(value));
  msg.destinationName = commandTopic(deviceId, controlId);
  client.send(msg);
  return { ok: true };
}
```

## Wait ACK after write (state topic)

```javascript
function waitAck({ expectedTopic, expectedValue, timeoutMs, subscribe, unsubscribe }) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      unsubscribe(handler);
      reject(new Error('ack-timeout'));
    }, timeoutMs);

    function handler(topic, value) {
      if (topic !== expectedTopic) return;
      if (expectedValue !== undefined && String(value) !== String(expectedValue)) return;
      clearTimeout(timer);
      unsubscribe(handler);
      resolve({ ok: true });
    }

    subscribe(handler);
  });
}
```

## Sort controls for UI

```javascript
function sortedControls(model) {
  return [...model.entries()].sort((a, b) => {
    const ao = Number.isFinite(a[1].order) ? a[1].order : Number.MAX_SAFE_INTEGER;
    const bo = Number.isFinite(b[1].order) ? b[1].order : Number.MAX_SAFE_INTEGER;
    if (ao !== bo) return ao - bo;
    return a[0].localeCompare(b[0]);
  });
}
```

## Reconnect with backoff

```javascript
function makeReconnect(connectFn, { minMs = 1000, maxMs = 10000 } = {}) {
  let delay = minMs;
  return function retry() {
    setTimeout(() => {
      connectFn().then(
        () => { delay = minMs; },
        () => { delay = Math.min(delay * 2, maxMs); retry(); }
      );
    }, delay);
  };
}
```

## Safe rendering rule

- Для данных из MQTT использовать только `textContent`/DOM API.
- Не подставлять payload/meta в `innerHTML` без явного экранирования.
