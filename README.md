# Minecraft Fletcher-Bot

Ein Python-Skript, das vor einer Reihe Fletcher steht, mit **A/D** seitlich fährt und mit Sticks handelt. Es nutzt keinen Mod, kein HID und kein Mineflayer.

## Voraussetzungen

- Windows, Python 3.10+
- Minecraft Java läuft mit dem Modpack, Bot-Account ist eingeloggt
- Sticks liegen im Inventar (das Skript zieht sie automatisch aus beliebigen Inventar-Slots in das Handelsfenster)
- Bot steht **links vor der Fletcher-Reihe**, schaut geradeaus auf die Reihe
- In der Hand hält der Bot **Sticks oder nichts** (keine Blöcke/Eimer, die beim Rechtsklick platziert werden könnten)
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
2. Maus auf die Stick-Trade-Zeile legen, im Terminal Enter drücken, 5 Sekunden Zeit zum Feinjustieren.
3. Maus auf den Smaragd-Output-Slot legen, Enter, 5 Sekunden.
4. Anzahl der Fletcher eingeben (Standard 4).
5. Danach: Handelsfenster mit Esc schließen, links vor die Reihe stellen, geradeaus schauen.

## Start

```powershell
python bot.py
```

Der Bot fährt die Reihe mit A/D ab, handelt pro Fletcher 12-mal (Sticks werden automatisch aus dem Inventar in die Eingangsslots geladen), fährt zurück, wartet 120 Sekunden auf den Restock und wiederholt das.

**Stoppen:** Maus in die linke obere Bildschirmecke ziehen (PyAutoGUI-Failsafe) oder `Strg+Alt+Q`.

## Grenzen

- Nur Handeln. Kisten, Craften und Smaragd-Einlagern sind nicht enthalten.
- Keine Sperr-Erkennung: Der Bot versucht immer 12 Trades und wartet zwischen den Runden. Gesperrte Trades werden einfach ignoriert.
- Sticks müssen manuell/im Inventar nachgefüllt werden; Smaragde sammeln sich im Inventar.
- Bei geänderter Fenstergröße `bot_config.json` löschen und neu kalibrieren.
- Erwartet eine gerade, freie Laufbahn vor der Reihe und einen geraden Blick auf die Villager.

Tuning-Werte wie Wartezeiten und Scan-Schrittweite stehen oben in `bot.py`.
