# 🏹 Minecraft Fletcher Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)
![Resolution](https://img.shields.io/badge/Fullscreen-1920%C3%971080-2ECC71)
![Dependencies](https://img.shields.io/badge/deps-mss%20%2B%20pyautogui-2ECC71)
![Input](https://img.shields.io/badge/input-A%2FD%20only-orange)
![Trade](https://img.shields.io/badge/trade-sticks%20%E2%86%92%20emeralds-brightgreen)
![Size](https://img.shields.io/badge/size-tiny-blueviolet)

> Ein absichtlich winziger Python-Bot für genau eine Station bei 1080p: 10 Sekunden auf der Pressure Plate warten, Sticks vom Dispenser einsammeln, vier Fletcher abarbeiten, Smaragde in die Emerald-Kiste legen, zurücklaufen, wiederholen.

<p align="center">
  <img src="station.jpg" alt="Minecraft-Station: Pressure Plate mit Dispenser links, vier Fletcher in Glas-Zellen, Emerald-Kiste rechts" width="100%">
</p>

---

## 🧱 Die Station

Der Startpunkt links ist die **Pressure Plate**. Ein **Dispenser** wirft dort Sticks, die der Bot automatisch aufsammelt. Zwischen Start und dem ersten Fletcher darf keine Kiste stehen.

| Position | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| **Element** | 🔘 Pressure Plate + Dispenser | 🧑‍🌾 Fletcher 1 | 🧑‍🌾 Fletcher 2 | 🧑‍🌾 Fletcher 3 | 🧑‍🌾 Fletcher 4 | 💎 Emerald-Kiste |
| **Stick-Trade** | – | **Zeile 2** | Zeile 1 | **Zeile 2** | Zeile 1 | – |

```text
┌──────────────────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────────┐
│ 🔘 Pressure Plate    │  │ 🧑‍🌾 #1   │  │ 🧑‍🌾 #2   │  │ 🧑‍🌾 #3   │  │ 🧑‍🌾 #4   │  │  💎 Emeralds  │
│ + Dispenser (Sticks) │  │ Slot 2   │  │ Slot 1   │  │ Slot 2   │  │ Slot 1   │  │  Doppelkiste  │
└──────────────────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └───────────────┘
          ▲                                                                                   │
          └──────────────────────────────  A  ◀───  zurück  ────────────────────────────────┘
```

Im Code steht die Reihenfolge hart verdrahtet:

```python
TRADE_ROWS = (1, 0, 1, 0)   # Fletcher 1–4: Slot 2, 1, 2, 1
```

> [!IMPORTANT]
> Damit der Bot nach dem Zurückfahren zuverlässig **auf der Pressure Plate** stehen bleibt, links direkt neben die Platte einen Block als Anschlag setzen. Der Bot hält `A` gedrückt und stoppt dort. Ohne Anschlag `RESET_SECONDS` in `bot.py` passend justieren.

---

## 🔁 Ablauf

```mermaid
flowchart LR
    P[🔘 10 s auf der<br/>Pressure Plate] --> D[📦 Dispenser wirft Sticks<br/>Bot sammelt automatisch auf]
    D --> V1[Fletcher 1<br/>Slot 2]
    V1 --> V2[Fletcher 2<br/>Slot 1]
    V2 --> V3[Fletcher 3<br/>Slot 2]
    V3 --> V4[Fletcher 4<br/>Slot 1]
    V4 --> E[💎 Emerald-Kiste<br/>alle Smaragde einlagern]
    E --> L[A halten<br/>zurück zur Pressure Plate]
    L --> P
```

---

## ⚡ Quick Start

```powershell
git clone https://github.com/juniordeer/villager-bot.git
cd villager-bot
pip install -r requirements.txt
python bot.py
```

Keine Kalibrierung, keine `bot_config.json` – alle Koordinaten werden aus den Einstellungen und dem bekannten Minecraft-GUI-Layout berechnet.

**Nur zwei Libs:**

| Lib | Wofür |
| --- | --- |
| `mss` | Fullscreen-Screenshots für GUI- und Smaragd-Erkennung |
| `pyautogui` | A/D, Rechtsklick, Mausklicks, Not-Aus |

---

## ⚙️ Einstellungen

Alles steht oben in `bot.py` unter `EINSTELLUNGEN`:

```python
SCREEN_W = 1920
SCREEN_H = 1080
GUI_SCALE = 4              # Auto = 4 bei 1920x1080; bei manueller GUI-Scale z.B. 3 eintragen
TRADE_ROWS = (1, 0, 1, 0)  # Fletcher 1-4 von links: Slot 2, 1, 2, 1
PLATE_SECONDS = 10         # Stehzeit auf der Pressure Plate
RESET_SECONDS = 2.5        # A halten zum Zurückfahren
```

| Einstellung | Bedeutung |
| --- | --- |
| `SCREEN_W` / `SCREEN_H` | Fullscreen-Auflösung, Standard `1920` × `1080` |
| `GUI_SCALE` | GUI-Scale aus den Video-Einstellungen. Bei `Auto` und 1080p ist das `4`. Wenn Kisten-Slots nicht passen: dort nachschauen und hier eintragen |
| `TRADE_ROWS` | Stick-Trade-Zeile pro Fletcher: `(1, 0, 1, 0)` |
| `PLATE_SECONDS` | Stehzeit auf der Pressure Plate |
| `RESET_SECONDS` | Wie lange `A` zum Zurückfahren gehalten wird |

> [!TIP]
> Die Kisten-Slots werden aus `GUI_SCALE` berechnet. Falls sie nicht erkannt werden, stimmt fast immer `GUI_SCALE` nicht mit der Einstellung im Spiel überein.

Weitere Tuning-Werte: `CLICK_WAIT`, `SLOT_WAIT`, `STEP_HOLD`, `SETTLE`, `ADVANCE_HOLD`, `GUI_WAIT`, `MAX_SCAN_TRIES`.

---

## ▶️ Start

```powershell
python bot.py
```

1. `Enter` drücken
2. Innerhalb von **5 Sekunden** zu Minecraft wechseln (Fullscreen, Hauptmonitor)
3. Bot läuft

**🛑 Stoppen:** Maus in die **linke obere Bildschirmecke** ziehen (PyAutoGUI-Failsafe).

---

## 🧩 Voraussetzungen

- Windows + Python 3.10+
- Minecraft Java im **Fullscreen** auf dem Hauptmonitor, 1920×1080
- Bot steht beim Start auf der **Pressure Plate** am linken Startpunkt
- Dispenser wirft dort Sticks, die der Bot automatisch aufsammelt
- Emerald-Kiste ist eine **Doppelkiste** und enthält nur Smaragde
- Bot-Inventar enthält nur Sticks und Smaragde; in der Hand Sticks oder nichts
- Kein GUI zwischen Start und Fletcher 1
- Fullscreen-Auflösung und GUI-Scale bleiben unverändert

---

## ⚠️ Grenzen

> [!WARNING]
> Kein Live-Test im Repo. Fullscreen, GUI-Scale, Fokus und die Position auf der Pressure Plate müssen stimmen; bei Tod, Hunger oder Disconnect läuft der Bot nicht weiter.

- Der Dispenser sollte das Inventar nicht bis auf den letzten Slot füllen, sonst fehlt Platz für Smaragde.
- Keine Sperr-Erkennung: Es werden pro Fletcher immer 12 Trades versucht.
- Kein Respawn-, Hunger- oder Disconnect-Handling.
- Smaragd-Erkennung basiert auf Pixelregeln im Fullscreen-Screenshot.
- Erwartet eine gerade, freie Laufbahn vor der Station und einen geraden Blick.
- Falls `pyautogui` im Spiel nicht zuverlässig ankommt: Raw Input / Fullscreen-Fokus prüfen.

---

<p align="center"><sub>Gebaut für genau eine Pressure Plate und vier Fletcher bei 1080p. Nicht mehr, nicht weniger. 🧱</sub></p>
