#!/usr/bin/env python3
"""
Heizungs-Daten -> MQTT Publisher mit Home Assistant Discovery
Publisht Sensordaten und auto-registriert die Geräte
"""

import re
import json
import urllib.request
import paho.mqtt.client as mqtt
from datetime import datetime
import sys
import os

# Konfiguration laden (Datei oder Umgebungsvariablen)
try:
    from config import *
    CONFIG_SOURCE = "config.py"
except ImportError:
    # Fallback auf Umgebungsvariablen
    HEIZUNG_URL = os.environ.get('HEIZUNG_URL', 'https://heizung.lan.brunner-it.com/data.php')
    MQTT_HOST = os.environ.get('MQTT_HOST', 'localhost')
    MQTT_PORT = int(os.environ.get('MQTT_PORT', '1883'))
    MQTT_USER = os.environ.get('MQTT_USER', '')
    MQTT_PASS = os.environ.get('MQTT_PASS', '')
    CONFIG_SOURCE = "environment"

# Defaults
BASE_TOPIC = "heizung"
DEVICE_NAME = "Heizung Brunner"
DEVICE_ID = "heizung_brunner_01"

# Gewünschte Aktoren
ALLOWED_ACTORS = [
    "pumpe_holzkessel",
    "heizung_dachwohnung",
    "heizung_keller",
    "heizung_parterre"
]

# Gerät-Info für Home Assistant
DEVICE_INFO = {
    "identifiers": [DEVICE_ID],
    "name": DEVICE_NAME,
    "model": "Heizungssteuerung",
    "manufacturer": "Brunner IT"
}

# Sensor-Konfigurationen für Discovery
TEMP_SENSORS = {
    "boiler_unten": {"name": "Boiler Unten", "unit": "°C"},
    "boiler_mitte": {"name": "Boiler Mitte", "unit": "°C"},
    "holzkessel": {"name": "Holzkessel", "unit": "°C"},
    "vorlauf": {"name": "Vorlauf", "unit": "°C"},
    "ausen": {"name": "Außen", "unit": "°C"}
}

ACTOR_SENSORS = {
    "heizung_parterre": {"name": "Heizung Parterre"},
    "heizung_keller": {"name": "Heizung Keller"},
    "heizung_dachwohnung": {"name": "Heizung Dachwohnung"},
    "pumpe_holzkessel": {"name": "Pumpe Holzkessel"}
}

# === Parser-Funktionen ===
def fetch_data():
    with urllib.request.urlopen(HEIZUNG_URL, timeout=10) as response:
        return response.read().decode('utf-8')

def parse_temperatures(text):
    temps = {}
    pattern = r'Temp_(\S+)\s+([-\d,]+)'
    matches = re.findall(pattern, text)
    for name, value in matches:
        value_clean = value.replace(',', '.')
        try:
            temps[name.lower()] = float(value_clean)
        except ValueError:
            temps[name.lower()] = value
    return temps

def parse_actors(text):
    actors = {}
    pattern = r'([^#]+)@(-?\d+)@'
    matches = re.findall(pattern, text)
    for name, val_str in matches:
        name_key = name.strip().lower().replace(' ', '_').replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
        if name_key not in ALLOWED_ACTORS:
            continue
        if val_str == '-1':
            actors[name_key] = True
        elif val_str == '0':
            actors[name_key] = False
        else:
            actors[name_key] = val_str
    return actors

def parse_timestamp(text):
    match = re.match(r'(\d{2}:\d{2}:\d{2})', text)
    return match.group(1) if match else None

# === MQTT Funktionen ===
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"MQTT verbunden mit {MQTT_HOST}")
    else:
        print(f"MQTT Verbindungsfehler: {rc}")

def publish_discovery_sensors(client):
    """Home Assistant Discovery-Konfigurationen publishen (einmalig)"""
    # Temperaturen
    for sensor_id, config in TEMP_SENSORS.items():
        discovery_topic = f"homeassistant/sensor/heizung_{sensor_id}/config"
        payload = {
            "name": config["name"],
            "state_topic": f"{BASE_TOPIC}/temperature/{sensor_id}",
            "unit_of_measurement": config["unit"],
            "device_class": "temperature",
            "unique_id": f"{DEVICE_ID}_{sensor_id}_temp",
            "device": DEVICE_INFO
        }
        client.publish(discovery_topic, json.dumps(payload), retain=True)
        print(f"Discovery: {discovery_topic}")
    
    # Aktoren (als binary_sensor)
    for sensor_id, config in ACTOR_SENSORS.items():
        discovery_topic = f"homeassistant/binary_sensor/heizung_{sensor_id}/config"
        payload = {
            "name": config["name"],
            "state_topic": f"{BASE_TOPIC}/actor/{sensor_id}",
            "payload_on": "ON",
            "payload_off": "OFF",
            "device_class": "heat" if "heizung" in sensor_id else "running",
            "unique_id": f"{DEVICE_ID}_{sensor_id}_actor",
            "device": DEVICE_INFO
        }
        client.publish(discovery_topic, json.dumps(payload), retain=True)
        print(f"Discovery: {discovery_topic}")

def publish_data(client, temps, actors):
    """Sensorwerte publishen"""
    # Temperaturen
    for name, value in temps.items():
        topic = f"{BASE_TOPIC}/temperature/{name}"
        client.publish(topic, value, retain=True)
        print(f"Data: {topic} = {value}")
    
    # Aktoren
    for name, state in actors.items():
        topic = f"{BASE_TOPIC}/actor/{name}"
        payload = "ON" if state else "OFF"
        client.publish(topic, payload, retain=True)
        print(f"Data: {topic} = {payload}")

def main():
    print(f"Konfiguration geladen aus: {CONFIG_SOURCE}")
    print(f"MQTT Broker: {MQTT_HOST}:{MQTT_PORT}")
    print(f"Heizung URL: {HEIZUNG_URL}")
    
    # Daten holen
    try:
        raw = fetch_data()
        timestamp = parse_timestamp(raw)
        temps = parse_temperatures(raw)
        actors = parse_actors(raw)
        print(f"Gelesen um {timestamp}")
    except Exception as e:
        print(f"Fehler beim Abrufen: {e}", file=sys.stderr)
        sys.exit(1)
    
    # MQTT verbinden
    client = mqtt.Client()
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.on_connect = on_connect
    
    try:
        client.connect(MQTT_HOST, MQTT_PORT, 60)
        client.loop_start()
        
        # Discovery-Messages (entities erscheinen automatisch in HA)
        publish_discovery_sensors(client)
        
        # Aktuelle Daten
        publish_data(client, temps, actors)
        
        client.loop_stop()
        client.disconnect()
        print("MQTT Publishing erfolgreich abgeschlossen")
        
    except Exception as e:
        print(f"MQTT Fehler: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
