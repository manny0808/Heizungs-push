# LOGO! Monitor Heizungs-MQTT Integration

MQTT-Publisher für Heizungs-Daten mit Home Assistant Discovery-Support.

## Übersicht

Dieses Python-Script liest Daten von einer Heizungssteuerung (`data.php`) und publisht sie via MQTT an Home Assistant. Dank **MQTT Discovery** werden die Sensoren automatisch in Home Assistant erkannt – keine manuelle YAML-Konfiguration nötig.

### Technisches Setup

| Komponente | Beschreibung |
|------------|--------------|
| **Steuerung** | Siemens LOGO! (Kleinsteuerung/PLC) |
| **Schnittstelle** | USB-Programmierkabel an Windows-Rechner |
| **Monitor-Software** | Siemens LOGO! Monitor (Webinterface) |
| **Datenquelle** | `data.php` vom LOGO! Monitor |
| **Integration** | Python Script → MQTT → Home Assistant |

Dies ist ein **Retrofit-Projekt**: Eine bestehende industrielle Siemens-Steuerung wird ohne Hardware-Eingriff "smart" gemacht, indem die Daten über das Webinterface ausgelesen und in ein modernes Smart Home System übertragen werden.

## Features

- 🌡️ **5 Temperatursensoren**: Boiler unten/mitte, Holzkessel, Vorlauf, Außen
- 🔥 **4 Aktoren**: Heizung Parterre/Keller/Dachwohnung, Pumpe Holzkessel
- 🏠 **Home Assistant Discovery**: Sensoren erscheinen automatisch
- ⏰ **Automatische Updates**: Alle 2 Minuten via Cron

## Voraussetzungen

- Python 3
- `paho-mqtt` Bibliothek (`pip3 install paho-mqtt`)
- Zugriff auf Heizungs-URL (`https://heizung.lan.brunner-it.com/data.php`)
- MQTT-Broker (z.B. Mosquitto auf `ha.lan.brunner-it.com:1883`)

## Installation

### 1. Repository klonen

```bash
git clone https://github.com/manny0808/Heizungs-push.git
cd Heizungs-push
```

### 2. Abhängigkeiten installieren

```bash
pip3 install paho-mqtt
```

### 3. Konfiguration anpassen

Öffne `heizung-mqtt.py` und passe folgende Werte an:

```python
HEIZUNG_URL = "https://deine-heizung.local/data.php"
MQTT_HOST = "dein-mqtt-broker.local"
MQTT_PORT = 1883
MQTT_USER = "dein-username"
MQTT_PASS = "dein-passwort"
```

### 4. Script ausführbar machen

```bash
chmod +x heizung-mqtt.py
```

### 5. Crontab einrichten

Erstelle eine System-Cron-Datei:

```bash
echo '*/2 * * * * root /usr/bin/python3 /opt/heizung/heizung-mqtt.py >> /var/log/heizung-mqtt.log 2>&1' | sudo tee /etc/cron.d/heizung-mqtt
chmod 644 /etc/cron.d/heizung-mqtt
```

Script in das Zielverzeichnis kopieren:

```bash
mkdir -p /opt/heizung
cp heizung-mqtt.py /opt/heizung/
```

### 6. Testen

```bash
python3 /opt/heizung/heizung-mqtt.py
```

Bei Erfolg siehst du:
```
MQTT verbunden mit ha.lan.brunner-it.com
Discovery: homeassistant/sensor/heizung_boiler_unten/config
...
Data: heizung/temperature/boiler_unten = 51.25
MQTT Publishing erfolgreich abgeschlossen
```

## Home Assistant Integration

Die Sensoren erscheinen automatisch unter:
**Einstellungen → Geräte & Dienste → MQTT → Heizung Brunner**

Enthaltene Sensoren:
| Sensor | Typ | Einheit |
|--------|-----|---------|
| Heizung Boiler Unten | Temperatur | °C |
| Heizung Boiler Mitte | Temperatur | °C |
| Heizung Holzkessel | Temperatur | °C |
| Heizung Vorlauf | Temperatur | °C |
| Heizung Außen | Temperatur | °C |
| Heizung Parterre | Binary | Heat |
| Heizung Keller | Binary | Heat |
| Heizung Dachwohnung | Binary | Heat |
| Heizung Pumpe Holzkessel | Binary | Running |

## Datenformat

Die Heizung liefert Rohdaten im Format:
```
08:13:43#Mischer offen @0@#...#Temp_Boiler_unten 51,25 #Temp_Ausen -2,25 #...
```

- `@-1@` = EIN (an)
- `@0@` = AUS (aus)

## Troubleshooting

**MQTT Verbindung fehlgeschlagen:**
- Prüfe Host, Port, User/Passwort
- Firewall-Regeln prüfen

**Heizung nicht erreichbar:**
- URL im Browser testen
- SSL-Zertifikat prüfen (falls self-signed)

**Sensoren erscheinen nicht in HA:**
- MQTT-Integration in HA installiert?
- Discovery aktiviert? (standardmäßig ja)
- Topics mit MQTT-Explorer prüfen

## Lizenz

MIT – Mach was du willst damit.
