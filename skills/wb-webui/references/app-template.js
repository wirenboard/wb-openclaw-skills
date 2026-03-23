// WB WebUI — EXAMPLE app.js (relay + sensor setup)
// This file demonstrates three key reliability patterns:
//   1. Stable DOM for writable controls (no full rerender on MQTT messages)
//   2. Pending + ACK/meta-error/timeout for write operations
//   3. Batched render (requestAnimationFrame) for noisy telemetry
//
// This is NOT a universal template. Adapt structure, devices and controls
// to the actual user request — see references/ui-patterns.md for abstractions.

// ---- CONFIGURE for your devices ----
const DEVICES = {
  relay: 'wb-mr6cv3_17',    // replace with actual device_id
  sensor: 'wb-msw-v4_194',  // replace with actual device_id
};

const LIGHT_CONTROLS = ['K1', 'K2', 'K3', 'K4'];               // writable controls
const NOISY_SENSOR_CONTROLS = ['Current Motion', 'Sound Level']; // high-frequency read-only

const state = new Map();
const pendingAckTimers = new Map();
const switchEls = new Map();

let client;
let reconnectTimer;
let sensorRenderQueued = false;

const $ = (s) => document.querySelector(s);

function stateTopic(deviceId, controlId) {
  return `/devices/${deviceId}/controls/${controlId}`;
}

function cmdTopic(deviceId, controlId) {
  return `${stateTopic(deviceId, controlId)}/on`;
}

function setStatus(ok) {
  const el = $('#mqttStatus');
  if (!el) return;
  el.textContent = ok ? 'MQTT online' : 'MQTT offline';
  el.classList.toggle('online', ok);
  el.classList.toggle('offline', !ok);
}

function showToast(msg) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 1800);
}

function getVal(deviceId, controlId) {
  return state.get(stateTopic(deviceId, controlId));
}

function publish(deviceId, controlId, value, qos = 1) {
  const msg = new Paho.Message(String(value));
  msg.destinationName = cmdTopic(deviceId, controlId);
  msg.qos = qos;
  client.send(msg);
}

function parseControlTopic(topic) {
  const m = topic.match(/^\/devices\/([^/]+)\/controls\/(.+)$/);
  if (!m) return null;
  return { deviceId: m[1], controlId: m[2] };
}

// ---------- Stable writable controls ----------
function buildLightSwitches() {
  const root = $('#lights');
  if (!root) return;
  root.innerHTML = '';

  for (const control of LIGHT_CONTROLS) {
    const row = document.createElement('div');
    row.className = 'light-row';

    const title = document.createElement('span');
    title.textContent = control;

    const btn = document.createElement('button');
    btn.className = 'switch';
    btn.onclick = () => toggleSwitch(control);

    row.append(title, btn);
    root.append(row);

    switchEls.set(control, btn);
  }

  updateLightSwitches();
}

function setSwitchPending(controlId, pending) {
  const btn = switchEls.get(controlId);
  if (!btn) return;
  btn.disabled = !!pending;
  btn.classList.toggle('pending', !!pending);
}

function updateLightSwitches() {
  for (const control of LIGHT_CONTROLS) {
    const btn = switchEls.get(control);
    if (!btn) continue;
    const on = String(getVal(DEVICES.relay, control)) === '1';
    btn.classList.toggle('on', on);
  }
}

function toggleSwitch(controlId) {
  if (!client || !client.isConnected()) return showToast('MQTT disconnected');

  const current = String(getVal(DEVICES.relay, controlId)) === '1';
  const target = current ? '0' : '1';

  setSwitchPending(controlId, true);
  publish(DEVICES.relay, controlId, target, 1);

  clearTimeout(pendingAckTimers.get(controlId));
  const timer = setTimeout(() => {
    setSwitchPending(controlId, false);
    showToast(`${controlId}: ACK timeout`);
  }, 2500);
  pendingAckTimers.set(controlId, timer);
}

function clearAck(controlId) {
  const t = pendingAckTimers.get(controlId);
  if (t) {
    clearTimeout(t);
    pendingAckTimers.delete(controlId);
  }
  setSwitchPending(controlId, false);
}

// ---------- Noisy telemetry: batched render ----------
function queueSensorRender() {
  if (sensorRenderQueued) return;
  sensorRenderQueued = true;
  requestAnimationFrame(() => {
    sensorRenderQueued = false;
    renderSensors();
  });
}

function renderSensors() {
  const root = $('#sensorValues');
  if (!root) return;

  // Safe render: textContent only
  const motion = getVal(DEVICES.sensor, 'Current Motion');
  const sound = getVal(DEVICES.sensor, 'Sound Level');

  root.textContent = `Motion: ${motion ?? '—'} | Sound: ${sound ?? '—'}`;
}

// ---------- MQTT lifecycle ----------
function subscribeTopics() {
  client.subscribe(`/devices/${DEVICES.relay}/controls/+`);
  client.subscribe(`/devices/${DEVICES.relay}/controls/+/meta/error`);
  client.subscribe(`/devices/${DEVICES.sensor}/controls/+`);
}

function onMessage(msg) {
  const t = msg.destinationName;

  if (!t.startsWith('/devices/')) return;

  // meta/error processing
  if (t.includes('/meta/error')) {
    const parsedErr = parseControlTopic(t.replace('/meta/error', ''));
    if (parsedErr && parsedErr.deviceId === DEVICES.relay) {
      clearAck(parsedErr.controlId);
      showToast(`${parsedErr.controlId}: ${msg.payloadString || 'error'}`);
    }
    return;
  }

  // skip other meta
  if (t.includes('/meta/')) return;

  state.set(t, msg.payloadString);

  const parsed = parseControlTopic(t);
  if (!parsed) return;

  if (parsed.deviceId === DEVICES.relay) {
    updateLightSwitches();
    clearAck(parsed.controlId); // ACK via state topic
    return;
  }

  if (parsed.deviceId === DEVICES.sensor) {
    // noisy controls can flood; use batch render
    if (NOISY_SENSOR_CONTROLS.includes(parsed.controlId)) {
      queueSensorRender();
    } else {
      renderSensors();
    }
  }
}

function connect() {
  const host = window.location.hostname;
  const port = Number(window.location.port || (window.location.protocol === 'https:' ? 443 : 80));

  client = new Paho.Client(host, port, '/mqtt', `wb-ui-${Date.now()}`);
  client.onMessageArrived = onMessage;
  client.onConnectionLost = () => {
    setStatus(false);
    scheduleReconnect();
  };

  client.connect({
    reconnect: false,
    keepAliveInterval: 30,
    mqttVersion: 4,
    onSuccess: () => {
      setStatus(true);
      subscribeTopics();
      updateLightSwitches();
      renderSensors();
    },
    onFailure: () => {
      setStatus(false);
      scheduleReconnect();
    },
  });
}

function scheduleReconnect() {
  clearTimeout(reconnectTimer);
  reconnectTimer = setTimeout(connect, 2000);
}

// ---------- bootstrap ----------
buildLightSwitches();
renderSensors();
connect();
