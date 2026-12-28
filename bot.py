#!/usr/bin/env python3
"""Tiny Fletcher-Bot fuer 1920x1080 Fullscreen."""
import ctypes
import sys
import time

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

import mss
import pyautogui as pg

# ===================== EINSTELLUNGEN =====================
SCREEN_W = 1920
SCREEN_H = 1080
GUI_SCALE = 4              # Auto = 4 bei 1920x1080; bei manueller GUI-Scale z.B. 3 eintragen
TRADE_ROWS = (1, 0, 1, 0)  # Fletcher 1-4 von links: Slot 2, 1, 2, 1
PLATE_SECONDS = 10         # Stehzeit auf der Pressure Plate
RESET_SECONDS = 2.5        # A halten zum Zurueckfahren
CLICK_WAIT = 0.20
SLOT_WAIT = 0.06
STEP_HOLD = 0.05
SETTLE = 0.36
ADVANCE_HOLD = 0.22
GUI_WAIT = 0.35
MAX_SCAN_TRIES = 80
# =========================================================

pg.PAUSE = 0.02
pg.FAILSAFE = True

SCT = mss.mss()
MON = SCT.monitors[1]
if (MON["width"], MON["height"]) != (SCREEN_W, SCREEN_H):
    raise SystemExit(f"Bildschirm ist {MON['width']}x{MON['height']}, EINSTELLUNGEN erwarten {SCREEN_W}x{SCREEN_H}.")

S = float(GUI_SCALE)
SW, SH = SCREEN_W // GUI_SCALE, SCREEN_H // GUI_SCALE

# Merchant GUI (276x166) und Doppelkiste (176x222) sind im Fullscreen zentriert.
MX, MY = (SW - 276) // 2, (SH - 166) // 2
OUT = ((MX + 229) * GUI_SCALE, (MY + 46) * GUI_SCALE)  # Smaragd-Output-Slot, Mitte
CX, CY = (SW - 176) // 2, (SH - 222) // 2
C0 = ((CX + 17) * GUI_SCALE, (CY + 27) * GUI_SCALE)   # oberster linker Kisten-Slot, Mitte
STEP = 18 * GUI_SCALE


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def grab():
    return SCT.grab(MON).bgra


def gui_differs(a, b):
    hit = total = 0
    for y in range(SCREEN_H // 10, SCREEN_H - SCREEN_H // 10, 8):
        row = y * SCREEN_W * 4
        for x in range(SCREEN_W // 10, SCREEN_W - SCREEN_W // 10, 8):
            i = row + x * 4
            if abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) > 75:
                hit += 1
            total += 1
    return hit / total > 0.15


def has_emerald(raw, cx, cy):
    half = round(7 * S)
    step = max(1, half // 4)
    hit = total = 0
    for y in range(cy - half, cy + half, step):
        row = y * SCREEN_W * 4
        for x in range(cx - half, cx + half, step):
            i = row + x * 4
            b, g, r = raw[i], raw[i + 1], raw[i + 2]
            hit += g > 100 and g - r > 35 and g - b > 20
            total += 1
    return hit / total > 0.03


def inv_slots():
    x0, y0 = C0
    slots = [(x0 + c * STEP, y0 + round((121 + r * 18) * S)) for r in range(3) for c in range(9)]
    return slots + [(x0 + c * STEP, y0 + round(179 * S)) for c in range(9)]


def trade_row(row):
    return OUT[0] - round(180 * S), round(OUT[1] + (-18 + 20 * row) * S)


def shift(x, y, wait=SLOT_WAIT):
    pg.keyDown("shift")
    try:
        pg.click(int(x), int(y))
    finally:
        pg.keyUp("shift")
    time.sleep(wait)


def close():
    pg.press("esc")
    time.sleep(CLICK_WAIT)


def tap(key, hold):
    pg.keyDown(key)
    try:
        time.sleep(hold)
    finally:
        pg.keyUp(key)
    time.sleep(SETTLE)


def open_next():
    for _ in range(MAX_SCAN_TRIES):
        before = grab()
        pg.rightClick()
        time.sleep(GUI_WAIT)
        if gui_differs(before, grab()):
            return True
        tap("d", STEP_HOLD)
    return False


def deposit_emeralds():
    pg.moveTo(SCREEN_W - 20, SCREEN_H - 20)
    time.sleep(0.15)
    raw = grab()
    for x, y in inv_slots():
        if has_emerald(raw, x, y):
            shift(x, y, 0.10)


def run_round():
    time.sleep(PLATE_SECONDS)  # auf der Pressure Plate stehen bleiben, Dispenser gibt Sticks
    for row_index in TRADE_ROWS:
        if not open_next():
            return False
        row = trade_row(row_index)
        for _ in range(12):
            pg.click(*row)
            time.sleep(CLICK_WAIT)
            shift(*OUT, CLICK_WAIT)
        close()
        tap("d", ADVANCE_HOLD)
    if not open_next():  # Emerald-Kiste
        return False
    deposit_emeralds()
    close()
    return True


def main():
    input("Enter druecken, dann in den naechsten 5 Sekunden zu Minecraft (Fullscreen) wechseln. > ")
    time.sleep(5)
    log("Bot laeuft. Stoppen: Maus in die linke obere Bildschirmecke ziehen.")
    try:
        while True:
            if not run_round():
                raise SystemExit("Fletcher oder Emerald-Kiste nicht gefunden. EINSTELLUNGEN pruefen.")
            tap("a", RESET_SECONDS)
            log("Runde fertig, zurueck auf der Pressure Plate.")
    except pg.FailSafeException:
        log("Not-Aus.")
    finally:
        for key in ("a", "d", "shift"):
            try:
                pg.keyUp(key)
            except Exception:
                pass


if __name__ == "__main__":
    main()
