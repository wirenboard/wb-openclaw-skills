#!/usr/bin/env python3
import argparse
import json
import sys
import threading
import time

try:
    import paho.mqtt.client as mqtt
except ImportError:  # pragma: no cover - runtime dependency check
    print("paho-mqtt is required. Install with: pip3 install paho-mqtt", file=sys.stderr)
    sys.exit(1)


def decode_payload(payload):
    if payload is None:
        return None
    return payload.decode("utf-8", errors="replace")


def decode_json_payload(payload):
    text = decode_payload(payload)
    if text is None:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def merge_meta(existing, incoming):
    if isinstance(existing, dict) and isinstance(incoming, dict):
        existing.update(incoming)
        return existing
    if isinstance(existing, dict) and not isinstance(incoming, dict):
        existing["_raw"] = incoming
        return existing
    if isinstance(incoming, dict):
        return dict(incoming)
    return incoming


def main():
    parser = argparse.ArgumentParser(description="Describe device via MQTT retained topics.")
    parser.add_argument("device_id", help="Device id as used in /devices/<device_id>/")
    parser.add_argument("--broker", default="127.0.0.1", help="MQTT broker host")
    parser.add_argument("--port", type=int, default=1883, help="MQTT broker port")
    args = parser.parse_args()

    base = f"/devices/{args.device_id}"
    device_meta_topic = f"{base}/meta"
    control_prefix = f"{base}/controls/"
    topics = [
        device_meta_topic,
        f"{base}/meta/+",
        f"{control_prefix}+/meta",
        f"{control_prefix}+/meta/+",
        f"{control_prefix}+",
    ]

    state = {
        "device_meta": None,
        "controls": {},
        "connected": threading.Event(),
        "connect_rc": None,
        "last_message_time": None,
    }

    def on_connect(client, userdata, flags, rc, properties=None):
        if hasattr(rc, "value"):
            rc = rc.value
        userdata["connect_rc"] = rc
        userdata["connected"].set()
        if rc == 0:
            for topic in topics:
                client.subscribe(topic)

    def on_message(client, userdata, msg):
        topic = msg.topic
        payload = msg.payload
        userdata["last_message_time"] = time.time()

        if topic == device_meta_topic:
            userdata["device_meta"] = merge_meta(userdata["device_meta"], decode_json_payload(payload))
            return
        if topic.startswith(f"{base}/meta/"):
            suffix = topic[len(f"{base}/meta/"):]
            meta_value = decode_json_payload(payload)
            if not isinstance(userdata["device_meta"], dict):
                userdata["device_meta"] = {}
            userdata["device_meta"][suffix] = meta_value
            return
        if not topic.startswith(control_prefix):
            return

        rest = topic[len(control_prefix):]
        if "/meta/" in rest:
            control_id, suffix = rest.split("/meta/", 1)
            meta_value = decode_json_payload(payload)
            userdata["controls"].setdefault(control_id, {}).setdefault("meta", {})[suffix] = meta_value
            return
        if rest.endswith("/meta"):
            control_id = rest[: -len("/meta")]
            control = userdata["controls"].setdefault(control_id, {})
            control["meta"] = merge_meta(control.get("meta"), decode_json_payload(payload))
        else:
            control_id = rest
            control = userdata["controls"].setdefault(control_id, {})
            control["value"] = decode_payload(payload)
            meta = control.get("meta")
            if isinstance(meta, dict) and meta.get("type") == "text":
                if payload and all(b == 0xFE for b in payload):
                    control["unsupported_value"] = 1
                    control["value_hex"] = payload.hex()

    if hasattr(mqtt, "CallbackAPIVersion"):
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    else:
        client = mqtt.Client()
    client.user_data_set(state)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(args.broker, args.port, keepalive=5)
    client.loop_start()

    if not state["connected"].wait(3.0):
        print("MQTT connect timeout", file=sys.stderr)
        client.loop_stop()
        sys.exit(1)
    if state["connect_rc"] != 0:
        print(f"MQTT connect failed with code {state['connect_rc']}", file=sys.stderr)
        client.loop_stop()
        sys.exit(1)

    start = time.time()
    state["last_message_time"] = start
    max_wait = 3.0
    idle_wait = 0.5
    while True:
        now = time.time()
        if now - start > max_wait:
            break
        last = state["last_message_time"] or start
        if now - last > idle_wait:
            break
        time.sleep(0.05)

    client.loop_stop()
    client.disconnect()

    def control_sort_key(item):
        control_id, data = item
        order = None
        meta = data.get("meta")
        if isinstance(meta, dict):
            order = meta.get("order")
        if isinstance(order, (int, float)):
            return (0, order, control_id)
        return (1, control_id)

    controls_sorted = dict(sorted(state["controls"].items(), key=control_sort_key))
    result = {
        "device_id": args.device_id,
        "device": {
            "meta": state["device_meta"],
        },
        "controls": controls_sorted,
    }

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2, sort_keys=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
