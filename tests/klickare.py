"""Hjälpprogram för testerna: kör ett elevprogram i det riktiga fönstret (osynligt) och klickar med musen.

    python klickare.py <program.py> <steg> <steg> …

Steg: ``gate`` = vänsterklick, ``gate:right`` = högerklick, ``button:down`` / ``button:up`` = håll in / släpp,
``wait:0.5`` = vänta. Efter varje steg skrivs läget ut som en JSON-rad. Huvudtråden lever vidare när
elevens program är slut, precis som i Thonny.
"""
import json
import os
import runpy
import sys
import time

os.environ.update(FABRIKEN_HEADLESS="1", FABRIKEN_SPEED="4")
os.environ.setdefault("FABRIKEN_SCENARIO", "0")


def sim():
    from fabriken import runner
    return runner._rerunner.sim if runner._rerunner is not None else runner._handle._sim


def state():
    s = sim()
    out = {"state": s.state, "trigger": s.trigger, "message": s.message}
    for c in s.level.components:
        for attr in ("_on", "_strokes", "_running", "_pressed", "_closed", "_blocked"):
            if c.name and attr in c.__dict__:
                out[c.name + attr] = getattr(c, attr)
    return out


def click(name, how):
    import pygame
    x, y, w, h = sim().level.component(name).tiles()
    pos = (int((x + w / 2) * 40), int((y + h / 2) * 40))
    button = 3 if how == "right" else 1
    if how != "up":
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=button, pos=pos))
    if how != "down":
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=button, pos=pos))


def main():
    import pygame
    try:
        runpy.run_path(sys.argv[1], run_name="__main__")
    except Exception as e:  # noqa: BLE001 - Thonny visar felet och lever vidare
        print("KRASCH", type(e).__name__)
    time.sleep(0.7)
    print("LÄGE", json.dumps(state()), flush=True)
    for step in sys.argv[2:]:
        name, _, how = step.partition(":")
        if name == "wait":
            time.sleep(float(how))
        elif name == "shot":
            pygame.image.save(pygame.display.get_surface(), how)
        else:
            click(name, how)
            time.sleep(0.7)
        print("LÄGE", json.dumps(state()), flush=True)
    pygame.event.post(pygame.event.Event(pygame.QUIT))


if __name__ == "__main__":
    main()
