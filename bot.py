#!/usr/bin/env python3
"""Handelt per A/D-Strafe mit einer Reihe Fletcher und nutzt Sticks aus dem Inventar."""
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
CLICK_WAIT = 0.22
STEP_HOLD = 0.05
SETTLE = 0.12
ADVANCE_HOLD = 0.22
MAX_SCAN_TRIES = 60
POLL_SECONDS = 120
DEFAULT_FLETCHERS = 4
MIN_CHANGED_FRACTION = 0.15
PIXEL_DELTA = 25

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
    n = input("Anzahl der Fletcher in der Reihe [4]: ").strip()
    fletchers = int(n) if n else DEFAULT_FLETCHERS
    cfg = {
        "win_w": int(win.width),
        "win_h": int(win.height),
        "trade_row": trade_row,
        "output": output,
        "fletchers": fletchers,
    }
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"\nGespeichert in {CONFIG_PATH}")
    print("Handelsfenster mit Esc schließen, links vor die Reihe stellen, geradeaus schauen, dann Skript neu starten.")


def load_config():
    if not CONFIG_PATH.exists():
        calibrate()
        return None
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    win = find_window(cfg["win_w"], cfg["win_h"])
    for key in ("trade_row", "output"):
        x, y = cfg[key]
        if not (0 <= x < cfg["win_w"] and 0 <= y < cfg["win_h"]):
            raise SystemExit(f"{key} liegt außerhalb des Fensters. bot_config.json löschen und neu kalibrieren.")
    return cfg, win


def tap_direction(key: str, hold: float) -> None:
    pydirectinput.keyDown(key)
    try:
        time.sleep(hold)
    finally:
        pydirectinput.keyUp(key)
    time.sleep(SETTLE)


def click_trade_cycle(cfg, win) -> None:
    row = (int(win.left + cfg["trade_row"][0]), int(win.top + cfg["trade_row"][1]))
    out = (int(win.left + cfg["output"][0]), int(win.top + cfg["output"][1]))
    for _ in range(12):
        pyautogui.click(row[0], row[1])  # Trade wählen/füllt Eingangsslots aus dem Inventar
        time.sleep(CLICK_WAIT)
        pyautogui.keyDown("shift")
        try:
            pyautogui.click(out[0], out[1])  # Shift-Klick auf Output = ein Trade
        finally:
            pyautogui.keyUp("shift")
        time.sleep(CLICK_WAIT)
    pyautogui.press("esc")
    time.sleep(CLICK_WAIT)


def open_villager_here(win) -> bool:
    before = grab(win)
    pydirectinput.rightClick()
    time.sleep(GUI_WAIT)
    after = grab(win)
    return gui_differs(before, after)


def find_and_trade(win, cfg) -> bool:
    for _ in range(MAX_SCAN_TRIES):
        if open_villager_here(win):
            click_trade_cycle(cfg, win)
            return True
        tap_direction("d", STEP_HOLD)
    return False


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

    if keyboard is not None:
        keyboard.add_hotkey("ctrl+alt+q", emergency_exit)

    focus(win)
    n = int(cfg["fletchers"])
    reset_left = max(1.2, 0.35 * n)
    log("Bot läuft. Beenden: Maus in die linke obere Ecke oder Strg+Alt+Q. Sticks müssen im Inventar sein.")

    try:
        while True:
            for i in range(n):
                if i > 0:
                    tap_direction("d", ADVANCE_HOLD)
                if not find_and_trade(win, cfg):
                    raise SystemExit("Kein Fletcher gefunden. Position, Blick oder Fenster prüfen.")
                log(f"Fletcher {i + 1}/{n} bearbeitet")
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
