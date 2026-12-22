"""Fabriksfönstret: körs i en egen tråd så att elevens program kan köras uppifrån och ner
i huvudtråden med blockerande kommandon som ``wait(3)`` och ``sensor.wait_for_box()``.

Miljövariabler (för test och för att ta skärmbilder):
    FABRIKEN_SPEED=10          simuleringen går 10 gånger fortare
    FABRIKEN_HEADLESS=1        inget synligt fönster
    FABRIKEN_AUTOCLOSE=1       stäng när nivån är klar/misslyckad (eller efter FABRIKEN_TIMEOUT sim-sekunder)
    FABRIKEN_SCREENSHOT=fil    spara en skärmbild (när fönstret stängs, eller vid FABRIKEN_SCREENSHOT_AT sim-sekunder)

I scanläget finns dessutom: paus (mellanslag), stega en scan (S eller högerpil) och fart (F).
Högerklick på en knapp låser den intryckt (bra när man stegar, eller vill hålla in två knappar).
"""

import json
import os
import sys
import threading
import time
import traceback
from time import sleep as _sleep

from .components import Button, Gate, ObstacleSensor, Switch
from .engine import RUNNING
from .errors import safe_print


class App:
    def __init__(self, sim, rerunner=None):
        self.sim = sim
        self.rerunner = rerunner  # kör om elevens program vid klick (bara vissa nivåer)
        env = os.environ.get
        self.speed = float(env("FABRIKEN_SPEED", "1"))
        self.headless = env("FABRIKEN_HEADLESS") == "1"
        self.autoclose = env("FABRIKEN_AUTOCLOSE") == "1"
        self.timeout = float(env("FABRIKEN_TIMEOUT", "120"))
        self.screenshot = env("FABRIKEN_SCREENSHOT")
        self.screenshot_at = float(env("FABRIKEN_SCREENSHOT_AT", "-1"))
        self.ready = threading.Event()
        self.error = None
        self._held = None
        self.paused = False
        self.speeds = (1.0, 0.25, 0.05)  # 0.05 = en scan per sekund
        self.speed_index = 0
        self.renderer = None

    def start(self):
        thread = threading.Thread(target=self._run, name="Fabriken", daemon=False)
        self.sim.sim_thread = thread
        thread.start()
        self.ready.wait(20)
        if self.error is not None:
            raise self.error

    # ------------------------------------------------------------------
    def _run(self):
        try:
            if self.headless:
                os.environ["SDL_VIDEODRIVER"] = "dummy"
            import pygame

            from .render import WINDOW_SIZE, Renderer
            from .window import Window

            pygame.init()
            lv = self.sim.level
            pygame.display.set_caption(f"Fabriken – Nivå {lv.id}: {lv.title}")
            window = Window(WINDOW_SIZE)
            renderer = Renderer(window.canvas)
            renderer.mouse = window.mouse
            from .effects import Effects

            renderer.effects = Effects(sound=not self.headless)
            self.renderer = renderer
            renderer.draw(self.sim, 0)
            window.flip()
        except Exception as e:  # pragma: no cover - visas för eleven
            self.error = e
            self.sim.close()
            self.ready.set()
            return
        self.ready.set()
        try:
            self._loop(pygame, window, renderer)
        except Exception:
            safe_print("Ett internt fel uppstod i Fabriken:")
            traceback.print_exc()
        finally:
            self.sim.close()
            pygame.quit()
            if self.sim.plc is not None and self.sim.plc.stuck:
                os._exit(0)  # elevens scan kommer aldrig att bli klar – avsluta hela programmet

    def _loop(self, pygame, window, renderer):
        screen = window.canvas
        clock = pygame.time.Clock()
        ended_at = None
        shot_taken = False
        while True:
            real_dt = min(clock.tick(60) / 1000.0, 0.1)
            sim = self.sim
            quit_requested = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    quit_requested = True
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._mouse_down(window.to_canvas(event.pos))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                    self._lock_button(window.to_canvas(event.pos))
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                    renderer.effects.toggle_mute()
                elif event.type == pygame.KEYDOWN and sim.plc is not None:
                    self._key(pygame, event.key)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self._mouse_up()
            if quit_requested:
                break

            sim = self._rerun_if_changed()
            if sim.plc is None or not self.paused:
                sim.advance(real_dt * self.speed * self.speeds[self.speed_index])
            renderer.paused = self.paused
            renderer.click_reruns = self.rerunner is not None
            renderer.speed = self.speeds[self.speed_index]
            renderer.draw(sim, real_dt)
            window.flip()

            if self.screenshot and not shot_taken and 0 <= self.screenshot_at <= sim.time:
                pygame.image.save(screen, self.screenshot)
                shot_taken = True

            if self.autoclose:
                if sim.state != RUNNING and ended_at is None:
                    ended_at = time.monotonic()
                if ended_at is not None and time.monotonic() - ended_at > 0.3:
                    break
                if sim.time > self.timeout:
                    break

        if self.screenshot and not shot_taken:
            pygame.image.save(screen, self.screenshot)
        if self.autoclose:
            safe_print(f"FABRIKEN-STATUS: {sim.state}")

    # ------------------------------------------------------------------ omkörning vid klick
    def _changed(self, component):
        if self.rerunner is not None:
            self.rerunner.changed(component)

    def _rerun_if_changed(self):
        new = self.rerunner.tick() if self.rerunner is not None else None
        if new is not None:
            self.sim = new
            if self._held is not None:  # knappen hålls fortfarande in, men i den nya simuleringen
                self._held = new.level.component(self._held.name)
        return self.sim

    def _mouse_up(self):
        if self._held is not None:
            self._held._set_pressed(False)
            self._changed(self._held)
            self._held = None

    # ------------------------------------------------------------------ scanlägets kontroller
    def _key(self, pygame, key):
        if key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key in (pygame.K_s, pygame.K_RIGHT):
            self.step_scan()
        elif key == pygame.K_f:
            self.speed_index = (self.speed_index + 1) % len(self.speeds)

    def step_scan(self):
        """Pausa och kör simuleringen fram till och med nästa scan."""
        sim = self.sim
        self.paused = True
        target = sim.plc.scan_count + 1
        limit = sim.time + 1.0
        while sim.plc.scan_count < target and not sim.plc.stopped and sim.time < limit:
            sim.advance(sim.STEP)

    def _control(self, pos):
        r = self.renderer
        for name, rect in (getattr(r, "controls", None) or {}).items():
            if rect.collidepoint(pos):
                if name == "pause":
                    self.paused = not self.paused
                elif name == "step":
                    self.step_scan()
                elif name == "speed":
                    self.speed_index = (self.speed_index + 1) % len(self.speeds)
                return True
        return False

    def _button_at(self, pos, types):
        from .render import TILE

        tx, ty = pos[0] / TILE, pos[1] / TILE
        for c in self.sim.level.components:
            if isinstance(c, types):
                x, y, w, h = c.tiles()
                if x <= tx < x + w and y <= ty < y + h:
                    return c
        return None

    def _lock_button(self, pos):
        b = self._button_at(pos, Button)
        if b is not None:
            b._set_pressed(not b._pressed)
            b._locked = b._pressed
            self._changed(b)

    def _mouse_down(self, pos):
        from .render import TILE

        if self.sim.plc is not None and self._control(pos):
            return
        tx, ty = pos[0] / TILE, pos[1] / TILE
        for c in self.sim.level.components:
            if isinstance(c, (Button, Gate, Switch, ObstacleSensor)):
                x, y, w, h = c.tiles()
                if isinstance(c, Gate):  # grinden ritas på rutans överkant och ska gå att träffa från båda håll
                    y, h = y - 0.5, h + 0.5
                if x <= tx < x + w and y <= ty < y + h:
                    if isinstance(c, Gate):
                        c._set_closed(not c._closed)
                    elif isinstance(c, Switch):
                        c._set_on(not c._on)
                    elif isinstance(c, ObstacleSensor):
                        c._set_blocked(not c._blocked)
                    else:
                        c._locked = False
                        c._set_pressed(True)
                        self._held = c
                    self._changed(c)
                    return


class TestRunner:
    """Kör simuleringen så fort som möjligt utan fönster (snabbtestets testprocess).

    Efter att elevens program har väckts (t.ex. när wait(3) är klar) väntar simuleringen tills
    programmet har kommit fram till nästa väntan, så att resultatet blir detsamma som i fönstret."""

    REAL_LIMIT = 40  # sekunder verklig tid

    def __init__(self, sim):
        self.sim = sim

    def start(self):
        thread = threading.Thread(target=self._run, name="Fabriken-test", daemon=False)
        self.sim.sim_thread = thread
        thread.start()

    def _student_settled(self, main, limit):
        sim = self.sim
        t0 = time.monotonic()
        while (not sim.student_blocked and main.is_alive() and sim.student_error is None
               and time.monotonic() - t0 < limit):
            sim.student_waits.wait(0.005)

    def _run(self):
        sim = self.sim
        main = threading.main_thread()
        start = time.monotonic()
        try:
            if sim.plc is not None:  # scanläget: elevens scan körs i takt med simuleringen
                while (sim.state == RUNNING and sim.time < sim.level.time_limit and sim.student_error is None
                       and time.monotonic() - start < self.REAL_LIMIT):
                    sim.advance(1 / 30)
                return
            self._student_settled(main, 0.5)  # låt programmet köra fram till första väntan
            while (sim.state == RUNNING and sim.time < sim.level.time_limit and sim.student_error is None
                   and time.monotonic() - start < self.REAL_LIMIT):
                student_running = main.is_alive()
                woke = sim.advance(1 / 30)
                if student_running:
                    if woke:
                        self._student_settled(main, 0.05)
                    else:
                        _sleep(0)
        except Exception:
            sim.student_error = "Internt fel i Fabriken: " + traceback.format_exc().splitlines()[-1]
        finally:
            sys.stdout.write("\nFABRIKEN-RESULT " + json.dumps(sim.result()) + "\n")
            sys.stdout.flush()
            os._exit(0)
