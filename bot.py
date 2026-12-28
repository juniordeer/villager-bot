#!/usr/bin/env python3
"""Handelt per A/D-Strafe mit einer Reihe Fletcher: Sticks aus der Kiste holen, handeln, Smaragde einlagern."""
from __future__ import annotations

import ctypes
import json
import os
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

import mss
import numpy as np
import pyautogui
import pydirectinput
import pygetwindow as gw

try:
    import keyboard
except Exception:
    keyboard = None

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "bot_config.json"

GUI_WAIT = 0.35
CLICK_WAIT = 0.20
SLOT_WAIT = 0.06
STEP_HOLD = 0.05
SETTLE = 0.36
ADVANCE_HOLD = 0.22
CHEST_ADVANCE_HOLD = 0.65
MAX_SCAN_TRIES = 80
POLL_SECONDS = 120
DEFAULT_FLETCHERS = 4
MIN_CHANGED_FRACTION = 0.15
PIXEL_DELTA = 25
RESERVED_INV_SLOTS = 2
CONFIG_VERSION = 2

pyautogui.PAUSE = 0.02
pyautogui.FAILSAFE = True
pydirectinput.PAUSE = 0.02

SCT = mss.mss()


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def find_window(width=None, height=None):
    wins = [
        w for w in gw.getAllWindows()
        if w.title and "minecraft" in w.title.lower() and w.visible
        and w.width > 300 and w.height > 200
    ]
    if not wins:
        raise SystemExit("Minecraft-Fenster nicht gefunden. Spiel starten und Fenster nicht minimieren.")
    if width is not None and height is not None:
        wins = [w for w in wins if int(w.width) == width and int(w.height) == height]
        if not wins:
            raise SystemExit("Fenstergröße hat sich geändert. bot_config.json löschen und neu kalibrieren.")
    return max(wins, key=lambda w: w.width * w.height)


def focus(win) -> None:
    try:
        win.activate()
    except Exception:
        pass
    time.sleep(0.35)


def foreground_hwnd():
    if sys.platform != "win32":
        return None
    fn = ctypes.windll.user32.GetForegroundWindow
    fn.restype = ctypes.c_void_p
    return fn()


def ensure_focus(win) -> None:
    if sys.platform != "win32":
        return
    try:
        if foreground_hwnd() == int(win._hWnd):
            return
        focus(win)
        if foreground_hwnd() != int(win._hWnd):
            raise SystemExit("Minecraft-Fenster ist nicht im Vordergrund. Fenster anklicken und Skript neu starten.")
    except AttributeError:
        pass


def check_failsafe() -> None:
    p = pyautogui.position()
    if p.x <= 1 and p.y <= 1:
        raise pyautogui.FailSafeException


def grab(win) -> np.ndarray:
    raw = SCT.grab({
        "left": int(win.left),
        "top": int(win.top),
        "width": int(win.width),
        "height": int(win.height),
    })
    return np.asarray(raw, dtype=np.int16)[:, :, :3].copy()


def gui_differs(a: np.ndarray, b: np.ndarray) -> bool:
    ga = a.mean(axis=2)
    gb = b.mean(axis=2)
    h, w = ga.shape
    central = (slice(h // 10, h - h // 10), slice(w // 10, w - w // 10))
    changed = (np.abs(ga[central] - gb[central]) > PIXEL_DELTA).mean()
    return bool(changed > MIN_CHANGED_FRACTION)


def cursor_offset(win) -> list[int]:
    p = pyautogui.position()
    return [int(p.x - win.left), int(p.y - win.top)]


def capture_point(win, label: str) -> list[int]:
    print(f"\n{label}\nMaus im Spiel auf das Ziel legen, im Terminal Enter drücken; danach bleiben 5 s zum Feinjustieren.")
    input("> ")
    focus(win)
    print("  5 s ...", flush=True)
    time.sleep(5)
    return cursor_offset(win)


def calibrate() -> None:
    win = find_window()
    print("Kalibrierung. Das Spiel muss laufen, das Handelsfenster noch geschlossen sein.")
    input("Öffne jetzt bei einem Fletcher das Handelsfenster und wähle den Stick-Trade. Dann Enter. > ")
    trade_row = capture_point(win, "Maus auf die Stick-Trade-Zeile legen (nicht auf den Output).")
    output = capture_point(win, "Maus auf den Smaragd-Output-Slot legen.")
    input("Schließe das Handelsfenster und öffne eine der beiden Doppelkisten. Dann Enter. > ")
    chest0 = capture_point(win, "Maus mittig auf den obersten linken Slot der Kiste legen (nicht ins Spieler-Inventar).")
    chest1 = capture_point(win, "Maus mittig auf den obersten rechten Slot derselben Kisten-Reihe legen.")
    raw = chest1[0] - chest0[0]
    scale = max(1, int(round(raw / 144.0)))  # 8 Slots Abstand = 8 * 18 GUI-Pixel * GUI-Scale
    if abs(raw - 144 * scale) > max(12, 8 * scale) or abs(chest1[1] - chest0[1]) > max(10, 3 * scale):
        raise SystemExit("Kisten-Slots nicht erkannt. Obersten linken und obersten rechten Slot derselben Reihe mittig treffen.")
    n = input("Anzahl der Fletcher in der Reihe [4]: ").strip()
    try:
        fletchers = int(n) if n else DEFAULT_FLETCHERS
    except ValueError:
        raise SystemExit("Anzahl muss eine Zahl sein.")
    if fletchers < 1:
        raise SystemExit("Anzahl muss mindestens 1 sein.")
    cfg = {
        "version": CONFIG_VERSION,
        "win_w": int(win.width),
        "win_h": int(win.height),
        "trade_row": trade_row,
        "output": output,
        "chest_slot0": chest0,
        "chest_slot1": chest1,
        "fletchers": fletchers,
    }
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"\nGespeichert in {CONFIG_PATH}")
    print("Kiste mit Esc schließen, links vor die Reihe stellen, geradeaus schauen, dann Skript neu starten.")


def load_config():
    if not CONFIG_PATH.exists():
        calibrate()
        return None
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    required = ("version", "win_w", "win_h", "trade_row", "output", "chest_slot0", "chest_slot1", "fletchers")
    if cfg.get("version") != CONFIG_VERSION or any(k not in cfg for k in required):
        raise SystemExit("bot_config.json ist von der alten Version. Datei löschen und mit --calibrate neu kalibrieren.")
    win = find_window(cfg["win_w"], cfg["win_h"])
    for key in ("trade_row", "output", "chest_slot0", "chest_slot1"):
        x, y = cfg[key]
        if not (0 <= x < cfg["win_w"] and 0 <= y < cfg["win_h"]):
            raise SystemExit(f"{key} liegt außerhalb des Fensters. bot_config.json löschen und neu kalibrieren.")
    raw = cfg["chest_slot1"][0] - cfg["chest_slot0"][0]
    scale = max(1, int(round(raw / 144.0)))
    if abs(raw - 144 * scale) > max(12, 8 * scale) or abs(cfg["chest_slot1"][1] - cfg["chest_slot0"][1]) > max(10, 3 * scale):
        raise SystemExit("Kisten-Slots in bot_config.json sind ungültig. Datei löschen und neu kalibrieren.")
    if int(cfg["fletchers"]) < 1:
        raise SystemExit("Anzahl der Fletcher muss mindestens 1 sein.")
    return cfg, win


def tap_direction(key: str, hold: float) -> None:
    check_failsafe()
    pydirectinput.keyDown(key)
    try:
        time.sleep(hold)
    finally:
        pydirectinput.keyUp(key)
    time.sleep(SETTLE)


def shift_click(x: float, y: float, wait: float = SLOT_WAIT) -> None:
    pyautogui.keyDown("shift")
    try:
        pyautogui.click(int(x), int(y))
    finally:
        pyautogui.keyUp("shift")
    time.sleep(wait)


def close_gui() -> None:
    pyautogui.press("esc")
    time.sleep(CLICK_WAIT)


def chest_geometry(cfg):
    x0, y0 = cfg["chest_slot0"]
    raw = cfg["chest_slot1"][0] - x0
    scale = max(1, int(round(raw / 144.0)))
    return x0, y0, 18 * scale, float(scale)


def chest_slots(cfg):
    x0, y0, step, _ = chest_geometry(cfg)
    for row in range(6):
        for col in range(9):
            yield x0 + col * step, y0 + row * step


def player_slots(cfg):
    x0, y0, step, scale = chest_geometry(cfg)
    for row in range(3):
        for col in range(9):
            yield x0 + col * step, y0 + (121 + row * 18) * scale
    for col in range(9):
        yield x0 + col * step, y0 + 179 * scale


def slot_colors(pic: np.ndarray, cx: float, cy: float, scale: float):
    half = max(2, int(round(7 * scale)))
    x0 = max(0, int(round(cx)) - half)
    y0 = max(0, int(round(cy)) - half)
    crop = pic[y0:y0 + 2 * half, x0:x0 + 2 * half]
    if crop.size == 0:
        return None
    return crop[..., 0], crop[..., 1], crop[..., 2]


def slot_has_emerald(pic: np.ndarray, cx: float, cy: float, scale: float) -> bool:
    colors = slot_colors(pic, cx, cy, scale)
    if colors is None:
        return False
    b, g, r = colors
    green = (g > 100) & (g - r > 35) & (g - b > 20)
    return bool(green.mean() > 0.03)


def slot_has_stick(pic: np.ndarray, cx: float, cy: float, scale: float) -> bool:
    colors = slot_colors(pic, cx, cy, scale)
    if colors is None:
        return False
    b, g, r = colors
    brown = (r > 75) & (r - g > 12) & (g - b > 5) & (r - b > 25)
    return bool(brown.mean() > 0.02)


def click_trade_cycle(cfg, win) -> None:
    row = (int(win.left + cfg["trade_row"][0]), int(win.top + cfg["trade_row"][1]))
    out = (int(win.left + cfg["output"][0]), int(win.top + cfg["output"][1]))
    for _ in range(12):
        pyautogui.click(row[0], row[1])  # Trade wählen/füllt Eingangsslots aus dem Inventar
        time.sleep(CLICK_WAIT)
        shift_click(out[0], out[1], CLICK_WAIT)  # Shift-Klick auf Output = ein Trade
    close_gui()


def right_click_opens_gui(win) -> bool:
    ensure_focus(win)
    check_failsafe()
    before = grab(win)
    pydirectinput.rightClick()
    time.sleep(GUI_WAIT)
    after = grab(win)
    return gui_differs(before, after)


def open_next(win) -> bool:
    for _ in range(MAX_SCAN_TRIES):
        if right_click_opens_gui(win):
            return True
        tap_direction("d", STEP_HOLD)
    return False


def withdraw_sticks(cfg, win) -> None:
    for dx, dy in chest_slots(cfg):
        shift_click(win.left + dx, win.top + dy)


def park_cursor(win) -> None:
    pyautogui.moveTo(int(win.left + win.width - 20), int(win.top + win.height - 20))


def reserve_inventory_slots(cfg, win) -> None:
    # Zwei Stacks zurueck in die Kiste: Smaragd-Output und zuruecklaufende Reststicks brauchen Platz.
    park_cursor(win)
    time.sleep(0.20)
    _, _, _, scale = chest_geometry(cfg)
    pic = grab(win)
    stick_slots = [(dx, dy) for dx, dy in player_slots(cfg) if slot_has_stick(pic, dx, dy, scale)]
    if len(stick_slots) <= 6:
        return
    for dx, dy in stick_slots[-RESERVED_INV_SLOTS:]:
        shift_click(win.left + dx, win.top + dy, 0.10)


def chest_contains_sticks(cfg, pic: np.ndarray) -> bool:
    _, _, _, scale = chest_geometry(cfg)
    return any(slot_has_stick(pic, dx, dy, scale) for dx, dy in chest_slots(cfg))


def deposit_emeralds(cfg, win) -> None:
    park_cursor(win)
    time.sleep(0.15)
    pic = grab(win)
    if chest_contains_sticks(cfg, pic):
        raise SystemExit("Statt der Emerald-Kiste wurde die Sticks-Kiste geoeffnet. Nichts eingelagert.")
    _, _, _, scale = chest_geometry(cfg)
    for dx, dy in player_slots(cfg):
        if slot_has_emerald(pic, dx, dy, scale):
            shift_click(win.left + dx, win.top + dy, 0.10)


def fill_sticks(cfg, win, n: int) -> bool:
    for _ in range(n):
        if not open_next(win):
            return False
        close_gui()
        tap_direction("d", ADVANCE_HOLD)
    if not open_next(win):  # Holz-Kiste
        return False
    withdraw_sticks(cfg, win)
    reserve_inventory_slots(cfg, win)
    close_gui()
    return True


def trade_and_deposit(cfg, win, n: int) -> bool:
    for _ in range(n):
        if not open_next(win):
            return False
        click_trade_cycle(cfg, win)
        tap_direction("d", ADVANCE_HOLD)
    if not open_next(win):  # Holz-Kiste: nur vorbeigehen
        return False
    close_gui()
    tap_direction("d", CHEST_ADVANCE_HOLD)
    if not open_next(win):  # Emerald-Kiste
        return False
    deposit_emeralds(cfg, win)
    close_gui()
    return True


def emergency_exit() -> None:
    for key in ("a", "d"):
        try:
            pydirectinput.keyUp(key)
        except Exception:
            pass
    try:
        pyautogui.keyUp("shift")
    except Exception:
        pass
    os._exit(0)


def selftest() -> None:
    base = np.zeros((90, 120, 3), dtype=np.int16)
    assert not gui_differs(base, base.copy())
    changed = base.copy()
    changed[20:70, 30:90, :] = 128
    assert gui_differs(base, changed)
    emerald_slot = np.zeros((40, 40, 3), dtype=np.int16)
    emerald_slot[10:30, 10:30, 0] = 60   # B
    emerald_slot[10:30, 10:30, 1] = 200  # G
    emerald_slot[10:30, 10:30, 2] = 80   # R
    assert slot_has_emerald(emerald_slot, 20, 20, 1.0)
    stick_slot = np.zeros((40, 40, 3), dtype=np.int16)
    stick_slot[10:30, 10:30, 0] = 40
    stick_slot[10:30, 10:30, 1] = 80
    stick_slot[10:30, 10:30, 2] = 130
    assert not slot_has_emerald(stick_slot, 20, 20, 1.0)
    assert slot_has_stick(stick_slot, 20, 20, 1.0)
    assert not slot_has_stick(emerald_slot, 20, 20, 1.0)
    gray = np.full((40, 40, 3), 80, dtype=np.int16)
    assert not slot_has_stick(gray, 20, 20, 1.0)
    print("selftest ok")


def main() -> None:
    if "--selftest" in sys.argv:
        selftest()
        return
    if "--calibrate" in sys.argv:
        calibrate()
        return

    loaded = load_config()
    if loaded is None:
        return
    cfg, win = loaded
    n = int(cfg["fletchers"])
    reset_left = (n + 4.0) / 4.3 + 0.6

    if keyboard is not None:
        keyboard.add_hotkey("ctrl+alt+q", emergency_exit)

    focus(win)
    log("Bot läuft. Stoppen: Maus in die linke obere Ecke oder Strg+Alt+Q.")

    try:
        while True:
            if not fill_sticks(cfg, win, n):
                raise SystemExit("Holz-Kiste nicht gefunden. Position, Blick oder Fenster prüfen.")
            tap_direction("a", reset_left)
            log("Sticks aufgefüllt.")
            if not trade_and_deposit(cfg, win, n):
                raise SystemExit("Fletcher oder Emerald-Kiste nicht gefunden. Position, Blick oder Fenster prüfen.")
            tap_direction("a", reset_left)
            log(f"Runde fertig, warte {POLL_SECONDS} s auf Restock.")
            time.sleep(POLL_SECONDS)
    except pyautogui.FailSafeException:
        log("Not-Aus (Maus in der Ecke).")
    finally:
        for key in ("a", "d", "shift"):
            try:
                pydirectinput.keyUp(key)
            except Exception:
                pass
            try:
                pyautogui.keyUp(key)
            except Exception:
                pass


if __name__ == "__main__":
    main()
