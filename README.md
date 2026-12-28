# Minecraft Fletcher-Bot

Tiny Python-Bot für die Station laut Screenshot:

```
[Sticks-Kiste] [Fletcher 1] [Fletcher 2] [Fletcher 3] [Fletcher 4] [Emerald-Kiste]
```

Der Bot steht links vor der Sticks-Kiste, schaut geradeaus und nutzt nur **A/D**, Rechtsklick und GUI-Klicks.

## Voraussetzungen

- Windows, Python 3.10+
- Minecraft läuft im **Fullscreen** auf dem Hauptmonitor, Bot-Account ist eingeloggt
- Beide Kisten sind Doppelkisten; links nur Sticks, rechts nur Smaragde
- Bot-Inventar enthält nur Sticks und Smaragde; in der Hand Sticks oder nichts
- Fenstergröße, Fullscreen-Auflösung und GUI-Scale bleiben unverändert

## Installation

```powershell
pip install -r requirements.txt
```

Nur `mss` (Screenshots) und `pyautogui` (Eingaben). `numpy`, `pynput`, `pywinctl` und `pydirectinput` sind entfernt.

## Kalibrierung (einmalig)

```powershell
python bot.py --calibrate
```

Für jeden Punkt im Spiel die Maus aufs Ziel legen, mit **Alt+Tab** zurück ins Terminal und Enter drücken (Maus nicht bewegen):

1. Handelsfenster öffnen, Stick-Trade wählen, Maus auf Stick-Trade-Zeile
2. Maus auf Smaragd-Output-Slot
3. Handelsfenster schließen, Kiste öffnen, Maus mittig auf obersten linken Kisten-Slot
4. Maus mittig auf obersten rechten Slot derselben Kisten-Reihe
5. Anzahl Fletcher eingeben (Standard 4)

Alte `bot_config.json` vorher löschen.

## Start

```powershell
python bot.py
```

Enter drücken und innerhalb von 5 Sekunden zu Minecraft wechseln.

**Ablauf pro Runde**

1. Start links → Sticks-Kiste öffnen, Sticks einsammeln (Inventar füllen, zwei Sticks-Stacks bleiben als Puffer in der Kiste)
2. Fletcher 1–4 nacheinander: Handel öffnen, 12-mal Trade-Zeile + Shift-Klick auf Output, schließen
3. Emerald-Kiste rechts öffnen, Smaragde per Shift-Klick einlagern
4. Mit A zurück nach links fahren
5. 120 Sekunden warten, dann wiederholen

**Stoppen:** Maus in die linke obere Bildschirmecke ziehen (PyAutoGUI-Failsafe).

## Grenzen

- Kein Hotkey mehr; Fullscreen und Fokus müssen nach dem 5-Sekunden-Countdown stimmen.
- Kein Todes-, Hunger- oder Disconnect-Handling.
- Keine Sperr-Erkennung; pro Fletcher werden immer 12 Trades versucht.
- Smaragd-/Stick-Erkennung basiert auf Pixelregeln im Fullscreen-Screenshot.

Tuning-Werte stehen oben in `bot.py`.
