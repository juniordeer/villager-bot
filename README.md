# 🏹 Minecraft Fletcher Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)
![Dependencies](https://img.shields.io/badge/deps-mss%20%2B%20pyautogui-2ECC71)
![Input](https://img.shields.io/badge/input-A%2FD%20only-orange)
![Trade](https://img.shields.io/badge/trade-sticks%20%E2%86%92%20emeralds-brightgreen)
![Size](https://img.shields.io/badge/size-tiny-blueviolet)

> Ein absichtlich winziger Python-Bot für genau eine Station: links Sticks nehmen, vier Fletcher abarbeiten, rechts Smaragde einlagern, zurücklaufen, warten, wiederholen.

---

## 🧱 Die Station

Die Reihenfolge ist fest verdrahtet und sieht immer so aus:

| Position | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| **Element** | 🧰 Sticks-Kiste | 🧑‍🌾 Fletcher 1 | 🧑‍🌾 Fletcher 2 | 🧑‍🌾 Fletcher 3 | 🧑‍🌾 Fletcher 4 | 💎 Emerald-Kiste |
| **Stick-Trade** | – | Zeile 1 | **Zeile 2** | Zeile 1 | **Zeile 2** | – |

```text
┌──────────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────────┐
│  🧰 Sticks   │  │ 🧑‍🌾 #1   │  │ 🧑‍🌾 #2   │  │ 🧑‍🌾 #3   │  │ 🧑‍🌾 #4   │  │  💎 Emeralds  │
│   Doppelkiste│  │ Slot 1   │  │ Slot 2   │  │ Slot 1   │  │ Slot 2   │  │  Doppelkiste  │
└──────────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └───────────────┘
       ▲                                                                          │
       └────────────────────────────  A  ◀───  zurück  ───────────────────────────┘
```

Im Code steht dafür genau eine Zeile:

```python
TRADE_ROWS = (0, 1, 0, 1)   # 0 = erster Trade-Slot, 1 = zweiter Trade-Slot
```

---

## 🔁 Ablauf

```mermaid
flowchart LR
    S([Start links]) --> C[🧰 Sticks-Kiste<br/>Inventar füllen]
    C --> V1[Fletcher 1<br/>Slot 1]
    V1 --> V2[Fletcher 2<br/>Slot 2]
    V2 --> V3[Fletcher 3<br/>Slot 1]
    V3 --> V4[Fletcher 4<br/>Slot 2]
    V4 --> E[💎 Emerald-Kiste<br/>Smaragde einlagern]
    E --> L[A halten<br/>zurück nach links]
    L --> W[⏳ 120 s warten]
    W --> C
```

1. **🧰 Sticks holen** – Kiste öffnen, alle Slots per Shift-Klick leeren, Inventar füllen. Zwei Stacks bleiben als Puffer in der Kiste, damit Platz für Smaragde und Reststicks bleibt.
2. **🏹 Handeln** – Fletcher 1–4 nacheinander öffnen, je 12-mal die feste Stick-Zeile anklicken und den Output per Shift-Klick nehmen.
3. **💎 Einlagern** – Emerald-Kiste öffnen und alle grünen Smaragd-Stacks aus dem Inventar per Shift-Klick einzahlen.
4. **⬅️ Zurück** – mit `A` nach links fahren.
5. **⏳ Warten** – 120 Sekunden auf den Restock warten.
6. **🔁 Repeat** – ab Schritt 1.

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
| `mss` | Fullscreen-Screenshots für GUI- und Inventar-Erkennung |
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
| 2 | Handelsfenster schließen, Kiste öffnen, Maus mittig auf den **obersten linken Kisten-Slot**, `Alt+Tab`, `Enter` |
| 3 | Maus mittig auf den **obersten rechten Slot derselben Reihe**, `Alt+Tab`, `Enter` |

> [!TIP]
> Die Maus beim Zurückwechseln nicht bewegen. `Alt+Tab` lassen, wie es ist – sonst wird die falsche Position gespeichert.

Die Trade-Zeile wird **nicht** kalibriert: Sie wird aus dem Output-Slot und der GUI-Scale berechnet. Die Reihenfolge `(0, 1, 0, 1)` ist fest im Skript hinterlegt.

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
- Beide Kisten sind **Doppelkisten**
- Links liegen nur Sticks, rechts nur Smaragde
- Bot-Account hat nur Sticks und Smaragde im Inventar
- In der Hand: Sticks oder nichts
- Fullscreen-Auflösung und GUI-Scale bleiben unverändert

---

## ⚙️ Tuning

Alle Stellschrauben stehen oben in `bot.py`:

| Konstante | Bedeutung |
| --- | --- |
| `TRADE_ROWS` | Stick-Trade-Zeile pro Fletcher: `(0, 1, 0, 1)` |
| `POLL_SECONDS` | Wartezeit zwischen Runden (Standard: `120`) |
| `CLICK_WAIT` | Pause zwischen GUI-Klicks |
| `SETTLE` | Warten bis der Spieler nach A/D stillsteht |
| `STEP_HOLD` | Kleiner D-Tap beim Suchen des nächsten Ziels |
| `MAX_SCAN_TRIES` | Maximale Scan-Versuche pro Ziel |

---

## ⚠️ Grenzen

> [!WARNING]
> Kein Live-Test im Repo. Fullscreen, GUI-Scale und Fokus müssen stimmen; bei Tod, Hunger oder Disconnect läuft der Bot nicht weiter.

- Keine Sperr-Erkennung: Es werden pro Fletcher immer 12 Trades versucht.
- Kein Respawn-, Hunger- oder Disconnect-Handling.
- Smaragd-/Stick-Erkennung basiert auf Pixelregeln im Fullscreen-Screenshot.
- Erwartet eine gerade, freie Laufbahn vor der Station und einen geraden Blick.
- Falls `pyautogui` im Spiel nicht zuverlässig ankommt: Raw Input / Fullscreen-Fokus prüfen.

---

<p align="center"><sub>Gebaut für genau eine Reihe Fletcher. Nicht mehr, nicht weniger. 🧱</sub></p>
