#!/usr/bin/env python3
"""Tiny Fletcher-Bot: A/D-Strafe, Sticks aus linker Kiste, handeln, Smaragde in rechte Kiste."""
import ctypes
import json
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

import mss
import pyautogui as pg

pg.PAUSE = 0.02
pg.FAILSAFE = True

HERE = Path(__file__).resolve().parent
CFG_PATH = HERE / "bot_config.json"
VERSION = 5
# Reihenfolge der Villager von links nach rechts; 0 = erster Trade-Slot, 1 = zweiter Trade-Slot.
TRADE_ROWS = (1, 0, 1, 0)

GUI_WAIT = 0.35
CLICK_WAIT = 0.20
SLOT_WAIT = 0.06
STEP_HOLD = 0.05
SETTLE = 0.36
ADVANCE_HOLD = 0.22
MAX_SCAN_TRIES = 80
PLATE_SECONDS = 10
RESET_SECONDS = 2.5

SCT = mss.mss()
MON = SCT.monitors[1]
W, H = MON["width"], MON["height"]


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def grab():
    return SCT.grab(MON).bgra


def gui_differs(a, b):
    hit = total = 0
    for y in range(H // 10, H - H // 10, 8):
        row = y * W * 4
        for x in range(W // 10, W - W // 10, 8):
            i = row + x * 4
            if abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) > 75:
                hit += 1
            total += 1
    return hit / total > 0.15


def slot_samples(raw, cx, cy, scale):
    half = max(2, round(7 * scale))
    step = max(1, half // 4)
    for y in range(cy - half, cy + half, step):
        row = y * W * 4
        for x in range(cx - half, cx + half, step):
            i = row + x * 4
            yield raw[i], raw[i + 1], raw[i + 2]  # B, G, R


def has_emerald(raw, cx, cy, scale):
    px = list(slot_samples(raw, cx, cy, scale))
    return sum(g > 100 and g - r > 35 and g - b > 20 for b, g, r in px) / len(px) > 0.03


def geom(cfg):
    x0, y0 = cfg["c0"]
    scale = max(1, round((cfg["c1"][0] - x0) / 144))
    return x0, y0, 18 * scale, float(scale)


def valid_geom(cfg):
    x0, y0 = cfg["c0"]
    raw = cfg["c1"][0] - x0
    scale = max(1, round(raw / 144))
    return abs(raw - 144 * scale) <= max(12, 8 * scale) and abs(cfg["c1"][1] - y0) <= max(10, 3 * scale)


def trade_row(cfg, row):
    ox, oy = cfg["out"]
    scale = geom(cfg)[3]
    return round(ox - 180 * scale), round(oy + (-18 + 20 * row) * scale)


def inv_slots(cfg):
    x0, y0, step, scale = geom(cfg)
    slots = [(x0 + c * step, y0 + (121 + r * 18) * scale) for r in range(3) for c in range(9)]
    return slots + [(x0 + c * step, y0 + 179 * scale) for c in range(9)]


def shift(x, y, wait=SLOT_WAIT):
    pg.keyDown("shift")
    try:
        pg.click(int(x), int(y))
    finally:
        pg.keyUp("shift")
    time.sleep(wait)


def park():
    pg.moveTo(W - 20, H - 20)
    time.sleep(0.15)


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
        after = grab()
        if gui_differs(before, after):
            return True
        tap("d", STEP_HOLD)
    return False


def deposit_emeralds(cfg):
    park()
    raw = grab()
    _, _, _, scale = geom(cfg)
    for x, y in inv_slots(cfg):
        if has_emerald(raw, x, y, scale):
            shift(x, y, 0.10)


def run_round(cfg):
    time.sleep(PLATE_SECONDS)  # auf der Pressure Plate stehen bleiben, Dispenser gibt Sticks
    for row_index in TRADE_ROWS:
        if not open_next():
            return False
        row = trade_row(cfg, row_index)
        for _ in range(12):
            pg.click(*row)
            time.sleep(CLICK_WAIT)
            shift(*cfg["out"], CLICK_WAIT)
        close()
        tap("d", ADVANCE_HOLD)
    if not open_next():  # Emerald-Kiste
        return False
    deposit_emeralds(cfg)
    close()
    return True


def ask_point(label):
    input(f"{label}\nMaus im Spiel aufs Ziel legen, mit Alt+Tab zurueck und Enter druecken. > ")
    p = pg.position()
    return [p.x, p.y]


def calibrate():
    print("Kalibrierung im Fullscreen. Das Handelsfenster ist zunaechst geschlossen.")
    cfg = {
        "version": VERSION,
        "screen": [W, H],
        "out": ask_point("Handelsfenster oeffnen, Maus mittig auf den Smaragd-Output-Slot legen."),
    }
    cfg["c0"] = ask_point("Handelsfenster schliessen, Emerald-Kiste oeffnen, Maus mittig auf den obersten linken Kisten-Slot legen.")
    cfg["c1"] = ask_point("Maus mittig auf den obersten rechten Slot derselben Kisten-Reihe legen.")
    if not valid_geom(cfg):
        raise SystemExit("Kisten-Slots nicht erkannt. Nochmal versuchen.")
    CFG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print("Gespeichert. Kiste schliessen, links vor die Sticks-Kiste stellen, geradeaus schauen, dann normal starten.")


def main():
    if "--calibrate" in sys.argv:
        calibrate()
        return
    if not CFG_PATH.exists():
        raise SystemExit("bot_config.json fehlt. Erst: python bot.py --calibrate")
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    if cfg.get("version") != VERSION or cfg.get("screen") != [W, H] or not valid_geom(cfg):
        raise SystemExit("bot_config.json ist alt/ungueltig. Loeschen und neu kalibrieren.")
    input("Enter druecken, dann in den naechsten 5 Sekunden zu Minecraft (Fullscreen) wechseln. > ")
    time.sleep(5)
    log("Bot laeuft. Stoppen: Maus in die linke obere Bildschirmecke ziehen.")
    try:
        while True:
            if not run_round(cfg):
                raise SystemExit("Fletcher oder Emerald-Kiste nicht gefunden. Position, Blick und Fullscreen pruefen.")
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
