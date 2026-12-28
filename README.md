# Minecraft Fletcher-Bot

Ein Python-Skript für folgende Station: links eine Sticks-Kiste, rechts daneben vier Fletcher, ganz rechts eine Emerald-Kiste. Der Bot fährt nur mit **A/D** seitlich, handelt und lagert aus.

## Aufbau laut Screenshot

Reihenfolge von links nach rechts:

1. Doppelkiste mit Sticks
2. Fletcher 1–4
3. Doppelkiste für Smaragde

Beide Kisten müssen **Doppelkisten** sein. In der linken Kiste dürfen nur Sticks liegen, in der rechten nur Smaragde. Der Bot steht links vor der Station und schaut geradeaus.

## Voraussetzungen

- Windows, Python 3.10+
- Minecraft Java läuft mit dem Modpack, Bot-Account ist eingeloggt
- Bot steht **links vor der Sticks-Kiste**, Blick geradeaus
- In der Hand hält der Bot **Sticks oder nichts** (keine Blöcke/Eimer)
- Der Bot-Account hat nur Sticks und Smaragde im Inventar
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
5. Maus mittig auf den obersten linken Kisten-Slot legen, Enter, 5 Sekunden.
6. Maus mittig auf den obersten rechten Slot derselben Kisten-Reihe legen, Enter, 5 Sekunden.
7. Anzahl der Fletcher eingeben (Standard 4).
8. Kiste mit Esc schließen, links vor die Sticks-Kiste stellen, geradeaus schauen.

Eine alte `bot_config.json` vorher löschen.

## Start

```powershell
python bot.py
```

**Ablauf pro Runde**

1. Bot fährt von links nach rechts und öffnet die Sticks-Kiste.
2. Er zieht per Shift-Klick Sticks aus allen Kisten-Slots, bis das Inventar voll ist. Danach legt er zwei Sticks-Stacks zurück in die Kiste, damit Platz für Smaragde und zurücklaufende Reststicks bleibt.
3. Er umgeht die Kiste, fährt die Fletcher-Reihe ab und versucht bei jedem Fletcher 12 Trades: Trade-Zeile anklicken, Shift-Klick auf Output. Sticks zieht Minecraft dabei automatisch aus dem Inventar.
4. Er öffnet die Emerald-Kiste rechts und lagert alle Smaragd-Stacks aus dem Inventar per Shift-Klick ein; Sticks bleiben im Inventar. Enthält die geöffnete Kiste Sticks, bricht er ab, statt Smaragde in die falsche Kiste zu legen.
5. Er fährt mit A zurück nach links, wartet 120 Sekunden auf den Restock und beginnt von vorn.

**Stoppen:** Maus in die linke obere Bildschirmecke ziehen (PyAutoGUI-Failsafe) oder `Strg+Alt+Q` (pynput).

## Grenzen

- Sticks müssen in der linken Doppelkiste liegen; andere Items in dieser Kiste würden mitgenommen.
- Keine Sperr-Erkennung: Pro Fletcher werden immer 12 Trades versucht, gesperrte werden ignoriert. Für den Restock muss jeder Fletcher seinen Fletching Table erreichen können.
- Smaragd-/Stick-Erkennung im Inventar läuft über Pixel; sie ist auf Sticks und Smaragde im Inventar ausgelegt.
- Kein Respawn-, Hunger- oder Todes-Handling: Bei Tod oder Disconnect läuft der Bot nicht weiter.
- Bei geänderter Fenstergröße `bot_config.json` löschen und neu kalibrieren.
- Erwartet eine gerade, freie Laufbahn vor der Station und einen geraden Blick auf Villager und Kisten.

Tuning-Werte wie Wartezeiten und Scan-Schrittweite stehen oben in `bot.py`.
