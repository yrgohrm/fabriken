"""Guldkant: partiklar och ljud.

Effekterna styrs inte av komponenterna själva. ``Effects.update`` tittar varje bildruta på
vad som har ändrats i simuleringen (en låda landade i en behållare, tanken svämmade över,
nivån blev klar …) och startar partiklar och ljud. Därför påverkar effekterna aldrig
simuleringen eller snabbtestet.

Ljuden genereras med modulen ``array`` (ingen numpy behövs). Finns inget ljudkort, eller körs
Fabriken utan fönster, blir det helt enkelt tyst. ``FABRIKEN_SOUND=0`` stänger av ljudet,
och M i fönstret växlar ljud av/på.
"""

import math
import os
import random
from array import array

import pygame

from .components import Box, Button, Pusher, Tank
from .engine import COMPLETED, FAILED

TILE = 40
RATE = 22050


# ===================================================================== ljud

def _tone(parts, volume=0.35, rate=RATE):
    """Bygg ett ljud av delar: (frekvens Hz eller None för brus, längd s, vågform)."""
    samples = array("h")
    rnd = random.Random(1)
    for freq, length, wave in parts:
        n = int(rate * length)
        for i in range(n):
            t = i / rate
            env = min(1.0, i / 120) * min(1.0, (n - i) / (rate * 0.03 + 1))  # mjuk start och slut
            if freq is None:
                v = rnd.uniform(-1, 1) * (1 - i / n)
            elif wave == "square":
                v = 0.6 if math.sin(2 * math.pi * freq * t) >= 0 else -0.6
            elif wave == "drop":  # frekvensen sjunker – "plopp"
                f = freq * (1.6 - 0.8 * i / n)
                v = math.sin(2 * math.pi * f * t) * (1 - i / n)
            else:
                v = math.sin(2 * math.pi * freq * t)
            samples.append(int(32767 * volume * env * v))
    return samples


SOUND_DEFS = {
    "click": [(1400, 0.025, "sine")],
    "plop": [(520, 0.12, "drop")],
    "thud": [(None, 0.10, "noise"), (90, 0.10, "drop")],
    "push": [(None, 0.16, "noise")],
    "splash": [(None, 0.35, "noise")],
    "win": [(523, 0.11, "square"), (659, 0.11, "square"), (784, 0.11, "square"), (1047, 0.30, "square")],
    "fail": [(196, 0.22, "square"), (147, 0.40, "square")],
    "star": [(1319, 0.09, "sine"), (1760, 0.16, "sine")],
}


class Sounds:
    def __init__(self, enabled):
        self.enabled = False
        self.muted = False
        self._sounds = {}
        if not enabled:
            return
        try:
            pygame.mixer.init(frequency=RATE, size=-16, channels=1, buffer=512)
            if pygame.mixer.get_init() is None:
                return
            rate, _, channels = pygame.mixer.get_init()  # kan redan vara startad med andra värden
            for name, parts in SOUND_DEFS.items():
                mono = _tone(parts, 0.18 if name in ("win", "fail") else 0.35, rate)
                if channels == 2:
                    stereo = array("h")
                    for v in mono:
                        stereo.append(v)
                        stereo.append(v)
                    mono = stereo
                self._sounds[name] = pygame.mixer.Sound(buffer=mono.tobytes())
            self.enabled = True
        except Exception:  # inget ljudkort, eller ljudet går inte att starta – då blir det tyst
            self.enabled = False

    def play(self, name):
        if self.enabled and not self.muted and name in self._sounds:
            try:
                self._sounds[name].play()
            except Exception:
                pass


# ===================================================================== partiklar

class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "age", "color", "size", "gravity", "kind")

    def __init__(self, x, y, vx, vy, life, color, size, gravity=0.0, kind="dot"):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life, self.age = life, 0.0
        self.color, self.size, self.gravity, self.kind = color, size, gravity, kind


WATER = (90, 160, 230)
BOX_RGB = {"brown": (198, 148, 88), "red": (220, 80, 70), "blue": (80, 140, 230)}
DUST = (150, 140, 120)
CONFETTI = [(240, 90, 90), (250, 200, 70), (90, 200, 120), (90, 160, 240), (200, 120, 230)]


class Effects:
    """Partiklar och ljud för ett fabriksfönster."""

    def __init__(self, sound=True):
        self.particles = []
        self.sounds = Sounds(sound and os.environ.get("FABRIKEN_SOUND", "1") != "0")
        self._box_state = {}
        self._overflow = set()
        self._pushing = set()
        self._pressed = set()
        self._state = None
        self._shake = 0.0
        self._first = True
        self._rnd = random.Random()

    # ------------------------------------------------------------ händelser
    def update(self, sim, dt):
        comps = sim.level.components
        quiet = self._first  # första bildrutan: bara läs av läget
        for c in comps:
            if isinstance(c, Box) or hasattr(c, "_boxes"):
                for b in getattr(c, "_boxes", []):
                    self._box(b, quiet)
            if isinstance(c, Tank):
                if c.has_overflowed and c not in self._overflow:
                    self._overflow.add(c)
                    if not quiet:
                        self.splash(c)
                if c in self._overflow and self._rnd.random() < 12 * dt:
                    self._drip(c)
            elif isinstance(c, Pusher):
                out = c.is_out
                if out and c not in self._pushing and not quiet:
                    self.sounds.play("push")
                (self._pushing.add if out else self._pushing.discard)(c)
            elif isinstance(c, Button):
                down = c._pressed or getattr(c, "_locked", False)
                if down and c not in self._pressed and not quiet:
                    self.sounds.play("click")
                (self._pressed.add if down else self._pressed.discard)(c)
        if sim.state != self._state:
            if sim.state == COMPLETED and sim.trigger is not None:
                pass  # inget firande varje gång programmet körs om efter ett klick
            elif not quiet and sim.state == COMPLETED:
                self.confetti()
                self.sounds.play("win")
            elif not quiet and sim.state == FAILED:
                self.sounds.play("fail")
                self._shake = 0.35
            self._state = sim.state
        self._first = False
        self._move(dt)

    def _box(self, b, quiet):
        old = self._box_state.get(id(b))
        self._box_state[id(b)] = b._state
        if quiet or old == b._state or old is None:
            return
        x, y = (v * TILE for v in b.position())
        if b._state == "binned":
            self.sounds.play("plop")
            for _ in range(8):
                a = self._rnd.uniform(0, 2 * math.pi)
                sp = self._rnd.uniform(20, 70)
                self.particles.append(Particle(x, y, math.cos(a) * sp, math.sin(a) * sp, 0.35,
                                               BOX_RGB.get(b.color, DUST), 3))
        elif b._state == "fallen":
            self.sounds.play("thud")
            self._shake = max(self._shake, 0.15)
            for _ in range(14):
                a = self._rnd.uniform(0, 2 * math.pi)
                sp = self._rnd.uniform(15, 60)
                self.particles.append(Particle(x, y, math.cos(a) * sp, math.sin(a) * sp, 0.6, DUST, 4))

    def splash(self, tank):
        self.sounds.play("splash")
        cx, cy = ((tank.x + tank.size / 2) * TILE, (tank.y + tank.size / 2) * TILE)
        r = tank.size / 2 * TILE
        for _ in range(60):
            a = self._rnd.uniform(0, 2 * math.pi)
            sp = self._rnd.uniform(40, 160)
            self.particles.append(Particle(cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.9,
                                           math.cos(a) * sp, math.sin(a) * sp, self._rnd.uniform(0.4, 0.9),
                                           WATER, self._rnd.choice((2, 3, 4))))

    def _drip(self, tank):
        cx, cy = ((tank.x + tank.size / 2) * TILE, (tank.y + tank.size / 2) * TILE)
        r = tank.size / 2 * TILE
        a = self._rnd.uniform(0, 2 * math.pi)
        self.particles.append(Particle(cx + math.cos(a) * r, cy + math.sin(a) * r, math.cos(a) * 25,
                                       math.sin(a) * 25, 0.7, WATER, 3))

    def confetti(self, width=720):
        for _ in range(90):
            self.particles.append(Particle(self._rnd.uniform(40, width - 40), self._rnd.uniform(-40, 0),
                                           self._rnd.uniform(-40, 40), self._rnd.uniform(60, 160),
                                           self._rnd.uniform(1.6, 2.6), self._rnd.choice(CONFETTI),
                                           self._rnd.choice((4, 5, 6)), gravity=60, kind="confetti"))

    def toggle_mute(self):
        self.sounds.muted = not self.sounds.muted
        return self.sounds.muted

    # ------------------------------------------------------------ rörelse och ritning
    def _move(self, dt):
        self._shake = max(0.0, self._shake - dt)
        alive = []
        for p in self.particles:
            p.age += dt
            if p.age >= p.life:
                continue
            p.vy += p.gravity * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            if p.kind == "dot":
                p.vx *= 0.92
                p.vy *= 0.92
            alive.append(p)
        self.particles = alive[-600:]

    def offset(self):
        """Skakning (i bildpunkter) när något går fel."""
        if self._shake <= 0:
            return (0, 0)
        k = self._shake * 14
        return (int(self._rnd.uniform(-k, k)), int(self._rnd.uniform(-k, k)))

    def draw(self, surface):
        for p in self.particles:
            fade = 1 - p.age / p.life
            alpha = int(255 * min(1.0, fade * 1.5))
            if p.kind == "confetti":
                w = max(1, int(p.size * abs(math.sin(p.age * 9 + p.x))))
                rect = pygame.Rect(int(p.x), int(p.y), w, p.size)
                pygame.draw.rect(surface, (*p.color, alpha), rect)
            else:
                pygame.draw.circle(surface, (*p.color, alpha), (int(p.x), int(p.y)), max(1, int(p.size * fade + 1)))
