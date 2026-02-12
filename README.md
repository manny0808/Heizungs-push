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
- 📊 **Dashboard Cards**: Fertige YAML-Vorlagen für schöne Visualisierungen

## Voraussetzungen

- Python 3
- `paho-mqtt` Bibliothek (`pip3 install paho-mqtt`)
- Zugriff auf Heizungs-URL (z.B. `https://deine-heizung.local/data.php`)
- MQTT-Broker (z.B. Mosquitto auf `dein-mqtt-broker.local:1883`)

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

### 3. Konfiguration erstellen

**Wichtig:** Credentials gehören NICHT in den Code! Erstelle eine `config.py` aus der Vorlage:

```bash
cp config.py.example config.py
nano config.py
```

Passe die Werte in `config.py` an:
```python
MQTT_HOST = "dein-mqtt-broker.local"      # z.B. "192.168.1.100"
MQTT_PORT = 1883
MQTT_USER = "dein-mqtt-username"
MQTT_PASS = "dein-mqtt-passwort"
HEIZUNG_URL = "https://deine-heizung.local/data.php"
```

**Alternative:** Umgebungsvariablen verwenden:
```bash
export MQTT_HOST="dein-mqtt-broker.local"
export MQTT_USER="dein-mqtt-username"
export MQTT_PASS="dein-mqtt-passwort"
export HEIZUNG_URL="https://deine-heizung.local/data.php"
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
cp config.py /opt/heizung/  # Wichtig: Config auch mitkopieren!
```

### 6. Testen

```bash
cd /opt/heizung
python3 heizung-mqtt.py
```

Bei Erfolg siehst du:
```
Konfiguration geladen aus: config.py
MQTT verbunden mit dein-mqtt-broker.local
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

## Dashboard Cards (Visualisierung)

Siehe `dashboard-cards.yaml` für fertige Dashboard-Karten:

### Schnellstart:

1. **In Home Assistant:**
   - Einstellungen → Dashboards → Dein Dashboard bearbeiten
   - Rechts oben auf „Card hinzufügen“
   - Unten auf „YAML-Modus“ wechseln

2. **CODE kopieren aus** `dashboard-cards.yaml`

3. **Optionen in der Datei:**

   **CARD 1:** Gauge Cards (Standard, empfohlen für Temperaturanzeige)  
   **CARD 2:** Mini-Graph (Verlauf über 24h) – benötigt HACS → mini-graph-card  
   **CARD 3:** Übersichtskarte mit allen Werten  
   **CARD 4:** Wasserkessel Style (Thermometer-Look)  

### Screenshot (empfohlene Anordnung):

```
┌────────────────────────────┬──────────────┐
│  Temperatur Verlauf (2)    │  Boiler (1)│
│  [Graph über 24h]          │  [Gauge]   │
│                            │            │
├──────────────────────────────────────────┤
│  Übersicht alle Werte (3)               │
│  Außen | Vorlauf | Keller | ...          │
└──────────────────────────────────────────┘
```

## Dateiformat

### Heizungs-Daten
Die HEIZUNG gibt Rohdaten im Format:
```
08:13:43#Mischer offen @0@#...#Temp_Boiler_unten 51,25 #Temp_Ausen -2,25 #...
```
- `@-1@` = EIN (an)
- `@0@` = AUS (aus)
- Komma als Dezimaltrenner

### Projektstruktur
```
Heizungs-push/
├── heizung-mqtt.py        # Hauptscript (keine Credentials hardcoded!)
├── config.py.example      # Config-Vorlage
├── config.py              # Deine echte Config (.gitignore – nie commiten!)
├── dashboard-cards.yaml   # Dashboard-Vorlagen für HA
├── .gitignore            # Dateien die Git ignorieren soll
└── README.md             # Diese Datei
```

## Troubleshooting

**MQTT Verbindung fehlgeschlagen:**
- Prüfe Host, Port, User/Passwort in `config.py`
- Firewall-Regeln prüfen

**Heizung nicht erreichbar:**
- URL im Browser testen
- SSL-Zertifikat prüfen (falls self-signed)

**Sensoren erscheinen nicht in HA:**
- MQTT-Integration in HA installiert?
- Discovery aktiviert? (standardmäßig ja)
- Topics mit MQTT-Explorer prüfen

**Config wird nicht geladen:**
- Prüfe: `config.py` existiert im selben Verzeichnis
- Rechte: `chmod 600 config.py` (nur Lesbar für Owner)

## Sicherheitshinweise

⚠️ **config.py gehört NICHT ins Git!**  
Die `.gitignore` ignoriert sie automatisch.

Wenn du trotzdem per Umgebungsvariablen arbeiten willst:
```bash
# Cron mit Umgebungsvariablen:
echo '*/2 * * * * root export MQTT_HOST="..."; /usr/bin/python3 /opt/heizung/heizung-mqtt.py >> /var/log/heizung-mqtt.log 2>&1' | sudo tee /etc/cron.d/heizung-mqtt
```

Oder erstelle eine `.env`-Datei und lade sie im Cron:
```bash
*/2 * * * * root cd /opt/heizung && source .env && /usr/bin/python3 heizung-mqtt.py >> /var/log/heizung-mqtt.log 2>&1
```

## Lizenz

MIT – Mach was du willst damit.
