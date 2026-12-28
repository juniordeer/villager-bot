# Minecraft Fletcher-Bot

Ein Python-Skript, das vor einer Reihe aus Fletchern, einer Sticks-Kiste und einer Smaragd-Kiste steht. Es fährt nur mit **A/D** seitlich, handelt und lagert aus.

## Aufbau laut Screenshot

Reihenfolge von links nach rechts:

1. Fletcher 1–4
2. Doppelkiste mit Sticks (im Screenshot als „Holz“ beschriftet)
3. Doppelkiste für Smaragde („Emerald“)

Beide Kisten müssen **Doppelkisten** sein. Die Sticks-Kiste darf nur Sticks enthalten. Der Bot steht links vor der Reihe und schaut geradeaus.

## Voraussetzungen

- Windows, Python 3.10+
- Minecraft Java läuft mit dem Modpack, Bot-Account ist eingeloggt
- Bot steht **links vor der Reihe**, Blick geradeaus
- In der Hand hält der Bot **Sticks oder nichts** (keine Blöcke/Eimer)
- Fenstergröße, GUI-Scale und Position bleiben unverändert

## Installation

```powershell
pip install -r requirements.txt
```

## Kalibrierung (einmalig)

```powershell
python bot.py --calibrate
```

1. Bei einem Fletcher das Handelsfenster öffnen und den Stick-Trade auswählen.
2. Maus auf die Stick-Trade-Zeile legen, Enter, 5 Sekunden Zeit.
3. Maus auf den Smaragd-Output-Slot legen, Enter, 5 Sekunden.
4. Handelsfenster schließen, eine der beiden Doppelkisten öffnen.
5. Maus auf den obersten linken Kisten-Slot legen, Enter, 5 Sekunden.
6. Maus auf den Slot direkt rechts daneben legen, Enter, 5 Sekunden.
7. Anzahl der Fletcher eingeben (Standard 4).
8. Kiste mit Esc schließen, links vor die Reihe stellen, geradeaus schauen.

## Start

```powershell
python bot.py
```

**Ablauf pro Runde**

1. Bot fährt nach rechts, öffnet die Fletcher-Fenster kurz und schließt sie wieder.
2. Bei der Sticks-Kiste nimmt er per Shift-Klick aus allen Kisten-Slots Sticks, bis das Inventar voll ist.
3. Er fährt nach links zurück.
4. Er fährt die Fletcher-Reihe ab und versucht bei jedem Fletcher 12 Trades: Trade-Zeile anklicken, Shift-Klick auf Output. Sticks zieht Minecraft dabei automatisch aus dem Inventar.
5. Bei der Sticks-Kiste geht er nur vorbei. Bei der Emerald-Kiste lagert er alle Smaragd-Stacks aus dem Inventar per Shift-Klick ein; Sticks bleiben im Inventar.
6. Er fährt nach links zurück, wartet 120 Sekunden auf den Restock und beginnt von vorn.

**Stoppen:** Maus in die linke obere Bildschirmecke ziehen (PyAutoGUI-Failsafe) oder `Strg+Alt+Q`.

## Grenzen

- Sticks müssen in der linken Doppelkiste liegen; andere Items in dieser Kiste würden mitgenommen.
- Keine Sperr-Erkennung: Pro Fletcher werden immer 12 Trades versucht, gesperrte werden ignoriert.
- Smaragd-Erkennung im Inventar läuft über grüne Pixel; sie ist auf Sticks und Smaragde im Inventar ausgelegt.
- Bei geänderter Fenstergröße `bot_config.json` löschen und neu kalibrieren.
- Erwartet eine gerade, freie Laufbahn vor der Reihe und einen geraden Blick auf Villager und Kisten.

Tuning-Werte wie Wartezeiten und Scan-Schrittweite stehen oben in `bot.py`.
