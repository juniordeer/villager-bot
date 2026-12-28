# 🏹 Minecraft Fletcher Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)
![Dependencies](https://img.shields.io/badge/deps-mss%20%2B%20pyautogui-2ECC71)
![Input](https://img.shields.io/badge/input-A%2FD%20only-orange)
![Trade](https://img.shields.io/badge/trade-sticks%20%E2%86%92%20emeralds-brightgreen)
![Size](https://img.shields.io/badge/size-tiny-blueviolet)

> Ein absichtlich winziger Python-Bot für genau eine Station: 10 Sekunden auf der Pressure Plate warten, Sticks vom Dispenser einsammeln, vier Fletcher abarbeiten, Smaragde in die Emerald-Kiste legen, zurücklaufen, wiederholen.

<p align="center">
  <img src="station.jpg" alt="Minecraft-Station: Pressure Plate mit Dispenser links, vier Fletcher in Glas-Zellen, Emerald-Kiste rechts" width="100%">
</p>

---

## 🧱 Die Station

Der Startpunkt links ist die **Pressure Plate**. Ein **Dispenser** wirft dort Sticks, die der Bot automatisch aufsammelt. Zwischen Start und dem ersten Fletcher darf keine Kiste stehen – die alte Sticks-Kiste muss weg oder hinter den Startpunkt.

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
> Damit der Bot nach dem Zurückfahren zuverlässig **auf der Pressure Plate** stehen bleibt, links direkt neben die Platte einen Block als Anschlag setzen. Der Bot hält `A` gedrückt und stoppt dort. Ohne Anschlag muss `RESET_SECONDS` in `bot.py` passend justiert werden.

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

1. **🔘 10 Sekunden warten** – Bot bleibt auf der Pressure Plate stehen, der Dispenser wirft Sticks, die automatisch ins Inventar wandern.
2. **🏹 Handeln** – Fletcher 1–4 nacheinander öffnen, je 12-mal die feste Stick-Zeile anklicken und den Output per Shift-Klick nehmen.
3. **💎 Einlagern** – Emerald-Kiste öffnen und alle Smaragd-Stacks aus dem Inventar per Shift-Klick einzahlen.
4. **⬅️ Zurück** – mit `A` zurück zur Pressure Plate fahren.
5. **🔁 Repeat** – ab Schritt 1.

---

## ⚡ Quick Start

```powershell
git clone https://github.com/juniordeer/villager-bot.git
cd villager-bot
pip install -r requirements.txt
python bot.py --calibrate
python bot.py
```

**Nur zwei Libs:**

| Lib | Wofür |
| --- | --- |
| `mss` | Fullscreen-Screenshots für GUI- und Smaragd-Erkennung |
| `pyautogui` | A/D, Rechtsklick, Mausklicks, Not-Aus |

---

## 🎯 Kalibrierung

Einmalig ausführen, alte `bot_config.json` vorher löschen:

```powershell
python bot.py --calibrate
```

| Schritt | Aktion |
| --- | --- |
| 1 | Handelsfenster öffnen, Maus **mittig auf den Smaragd-Output-Slot**, `Alt+Tab`, `Enter` |
| 2 | Handelsfenster schließen, **Emerald-Kiste** öffnen, Maus mittig auf den **obersten linken Kisten-Slot**, `Alt+Tab`, `Enter` |
| 3 | Maus mittig auf den **obersten rechten Slot derselben Reihe**, `Alt+Tab`, `Enter` |

> [!TIP]
> Die Maus beim Zurückwechseln nicht bewegen. `Alt+Tab` lassen, wie es ist – sonst wird die falsche Position gespeichert.

Die Trade-Zeile wird **nicht** kalibriert: Sie wird aus dem Output-Slot und der GUI-Scale berechnet. Die Reihenfolge `(1, 0, 1, 0)` ist fest im Skript hinterlegt.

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
- Minecraft Java im **Fullscreen** auf dem Hauptmonitor
- Bot steht beim Start auf der **Pressure Plate** am linken Startpunkt
- Dispenser wirft dort Sticks, die der Bot automatisch aufsammelt
- Emerald-Kiste ist eine **Doppelkiste** und enthält nur Smaragde
- Bot-Inventar enthält nur Sticks und Smaragde; in der Hand Sticks oder nichts
- Kein GUI zwischen Start und Fletcher 1
- Fullscreen-Auflösung und GUI-Scale bleiben unverändert

---

## ⚙️ Tuning

Alle Stellschrauben stehen oben in `bot.py`:

| Konstante | Bedeutung |
| --- | --- |
| `TRADE_ROWS` | Stick-Trade-Zeile pro Fletcher: `(1, 0, 1, 0)` |
| `PLATE_SECONDS` | Stehzeit auf der Pressure Plate (Standard: `10`) |
| `RESET_SECONDS` | Wie lange `A` zum Zurückfahren gehalten wird (Standard: `2.5`) |
| `CLICK_WAIT` | Pause zwischen GUI-Klicks |
| `SETTLE` | Warten bis der Spieler nach A/D stillsteht |
| `STEP_HOLD` | Kleiner D-Tap beim Suchen des nächsten Ziels |
| `MAX_SCAN_TRIES` | Maximale Scan-Versuche pro Ziel |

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

<p align="center"><sub>Gebaut für genau eine Pressure Plate und vier Fletcher. Nicht mehr, nicht weniger. 🧱</sub></p>
