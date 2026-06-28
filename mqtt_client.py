"""
MQTT client template for GeoAgro IoT integration.

Install:
    pip install paho-mqtt

Usage:
    Configure broker, topic and callback to store readings in database.

Expected payload:
{
  "field_id": "EGY_FIELD_001",
  "sensor_id": "SM_01",
  "timestamp": "2026-06-28T10:00:00Z",
  "soil_moisture_percent": 18.7,
  "soil_temperature_c": 24.5,
  "ec_ds_m": 2.8
}
"""

import json
import paho.mqtt.client as mqtt


def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected:", reason_code)
    client.subscribe(userdata["topic"])


def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode("utf-8"))
    print("Received sensor payload:", payload)
    # TODO: write payload to PostgreSQL/PostGIS or GeoAgro IoT database.


def start_mqtt_listener(broker: str, port: int, topic: str):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, userdata={"topic": topic})
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(broker, port, keepalive=60)
    client.loop_forever()
