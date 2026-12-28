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
VERSION = 4

GUI_WAIT = 0.35
CLICK_WAIT = 0.20
SLOT_WAIT = 0.06
STEP_HOLD = 0.05
SETTLE = 0.36
ADVANCE_HOLD = 0.22
CHEST_ADVANCE_HOLD = 0.65
MAX_SCAN_TRIES = 80
POLL_SECONDS = 120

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


def has_stick(raw, cx, cy, scale):
    px = list(slot_samples(raw, cx, cy, scale))
    return sum(r > 75 and r - g > 12 and g - b > 5 and r - b > 25 for b, g, r in px) / len(px) > 0.02


def geom(cfg):
    x0, y0 = cfg["c0"]
    scale = max(1, round((cfg["c1"][0] - x0) / 144))
    return x0, y0, 18 * scale, float(scale)


def valid_geom(cfg):
    x0, y0 = cfg["c0"]
    raw = cfg["c1"][0] - x0
    scale = max(1, round(raw / 144))
    return abs(raw - 144 * scale) <= max(12, 8 * scale) and abs(cfg["c1"][1] - y0) <= max(10, 3 * scale)


def find_stick_trade(cfg, raw):
    ox, oy = cfg["out"]
    scale = geom(cfg)[3]
    for row in range(2):  # Novize-Trades stehen in den ersten zwei Zeilen
        icon_y = round(oy + (-19 + 20 * row) * scale)
        stick = has_stick(raw, round(ox - 211 * scale), icon_y, scale)
        emerald = has_emerald(raw, round(ox - 148 * scale), icon_y, scale)
        if stick and emerald:
            return round(ox - 180 * scale), round(oy + (-18 + 20 * row) * scale)
    return None


def chest_slots(cfg):
    x0, y0, step, _ = geom(cfg)
    return [(x0 + c * step, y0 + r * step) for r in range(6) for c in range(9)]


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


def withdraw_sticks(cfg):
    for x, y in chest_slots(cfg):
        shift(x, y)
    park()
    raw = grab()
    _, _, _, scale = geom(cfg)
    sticks = [p for p in inv_slots(cfg) if has_stick(raw, p[0], p[1], scale)]
    if len(sticks) > 6:  # zwei Slots fuer Smaragde und zuruecklaufende Reststicks freihalten
        for x, y in sticks[-2:]:
            shift(x, y, 0.10)


def deposit_emeralds(cfg):
    park()
    raw = grab()
    _, _, _, scale = geom(cfg)
    for x, y in inv_slots(cfg):
        if has_emerald(raw, x, y, scale):
            shift(x, y, 0.10)


def run_round(cfg, n):
    if not open_next():  # Sticks-Kiste
        return False
    withdraw_sticks(cfg)
    close()
    tap("d", CHEST_ADVANCE_HOLD)
    for _ in range(n):
        if not open_next():
            return False
        time.sleep(0.15)
        row = find_stick_trade(cfg, grab())
        if row is None:
            raise SystemExit("Stick-Trade nicht in den ersten zwei Zeilen gefunden.")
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
        "fletchers": int(input("Anzahl Fletcher [4]: ").strip() or 4),
        "out": ask_point("Handelsfenster oeffnen, Maus mittig auf den Smaragd-Output-Slot legen."),
    }
    cfg["c0"] = ask_point("Handelsfenster schliessen, Kiste oeffnen, Maus mittig auf den obersten linken Kisten-Slot legen.")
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
    n = int(cfg["fletchers"])
    reset_left = (n + 4.0) / 4.3 + 0.6

    input("Enter druecken, dann in den naechsten 5 Sekunden zu Minecraft (Fullscreen) wechseln. > ")
    time.sleep(5)
    log("Bot laeuft. Stoppen: Maus in die linke obere Bildschirmecke ziehen.")
    try:
        while True:
            if not run_round(cfg, n):
                raise SystemExit("Kiste/Fletcher nicht gefunden. Position, Blick und Fullscreen pruefen.")
            tap("a", reset_left)
            log(f"Runde fertig, warte {POLL_SECONDS} s.")
            time.sleep(POLL_SECONDS)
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
