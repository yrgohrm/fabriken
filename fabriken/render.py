"""Ritar fabriken och sidopanelen med pygame. All grafik finns i den här filen."""

import math

import pygame

from . import __version__
from .components import (
    DIRECTIONS, Bin, Box, BoxFeeder, Button, Cabinet, Carton, ColorSensor, Conveyor, Display, Fence,
    Door, Elevator, Gate, Lamp, LevelTransmitter, Mixer, ObstacleSensor, PhotoSensor, Press, Pump, Pusher, Switch, Tank,
    TargetZone, TrafficLight, Valve,
)
from .engine import COMPLETED, FAILED
from .level import GRID_H, GRID_W

TILE = 40
GRID_PX_W = GRID_W * TILE
GRID_PX_H = GRID_H * TILE
PANEL_W = 400
WINDOW_SIZE = (GRID_PX_W + PANEL_W, GRID_PX_H)

# ------------------------------------------------------------------ färger
FLOOR = (52, 56, 63)
FLOOR_LINE = (59, 64, 72)
SAFETY = (226, 180, 40)
PANEL_BG = (27, 30, 35)
PANEL_LINE = (48, 52, 60)
TEXT = (226, 229, 233)
SOFT = (200, 204, 210)
MUTED = (146, 153, 163)
ACCENT = (100, 175, 255)
GOOD = (72, 192, 112)
BAD = (230, 84, 72)
STAR = (255, 200, 60)
LABEL_BG = (20, 22, 26, 170)
CODE = (160, 210, 255)

LAMP_COLORS = {  # (släckt, tänd)
    "green": ((32, 70, 42), (80, 230, 120)),
    "red": ((80, 30, 30), (255, 80, 70)),
    "yellow": ((80, 72, 25), (255, 225, 70)),
    "orange": ((85, 50, 20), (255, 150, 40)),
    "blue": ((28, 45, 85), (80, 160, 255)),
    "white": ((70, 72, 76), (245, 245, 240)),
}
BUTTON_COLORS = {
    "green": (40, 165, 80), "red": (210, 55, 50), "yellow": (230, 190, 40),
    "blue": (50, 110, 210), "black": (45, 45, 50),
}
BOX_COLORS = {  # (fyllning, kant)
    "brown": ((198, 148, 88), (138, 98, 54)),
    "red": ((205, 72, 62), (140, 40, 34)),
    "blue": ((62, 118, 210), (34, 70, 140)),
}


def px(v):
    return int(round(v * TILE))


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def star_points(cx, cy, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def draw_stars(surface, x, y, stars, r=9, gap=4):
    """Rita tre stjärnor från (x, y) = övre vänstra hörnet. Returnerar bredden."""
    for i in range(3):
        cx = x + r + i * (2 * r + gap)
        pts = star_points(cx, y + r, r)
        if i < stars:
            pygame.draw.polygon(surface, STAR, pts)
        else:
            pygame.draw.polygon(surface, (90, 94, 102), pts, 2)
    return 3 * 2 * r + 2 * gap


def draw_check(surface, rect, ok):
    if ok:
        pygame.draw.rect(surface, GOOD, rect, border_radius=3)
        pygame.draw.lines(surface, (15, 40, 20), False,
                          [(rect.x + 3, rect.y + rect.h // 2), (rect.x + rect.w * 0.42, rect.bottom - 4),
                           (rect.right - 3, rect.y + 4)], 3)
    else:
        pygame.draw.rect(surface, BAD, rect, border_radius=3)
        pygame.draw.line(surface, (60, 15, 12), (rect.x + 4, rect.y + 4), (rect.right - 5, rect.bottom - 5), 3)
        pygame.draw.line(surface, (60, 15, 12), (rect.right - 5, rect.y + 4), (rect.x + 4, rect.bottom - 5), 3)


class Fonts:
    def __init__(self):
        sys = pygame.font.SysFont
        self.small = sys("segoeui,arial", 13)
        self.text = sys("segoeui,arial", 15)
        self.bold = sys("segoeui,arial", 15, bold=True)
        self.title = sys("segoeui,arial", 22, bold=True)
        self.banner = sys("segoeui,arial", 30, bold=True)
        self.code = sys("consolas,couriernew", 13)
        self.code_b = sys("consolas,couriernew", 14, bold=True)
        self.code_s = sys("consolas,couriernew", 11)
        self.lcd = sys("consolas,couriernew", 22, bold=True)
        self.tiny = sys("segoeui,arial", 11, bold=True)


def text(surface, txt, font, color, pos, anchor="topleft"):
    img = font.render(str(txt), True, color)
    r = img.get_rect(**{anchor: pos})
    surface.blit(img, r)
    return r


def wrap(txt, font, width):
    lines = []
    for para in txt.split("\n"):
        words, line = para.split(" "), ""
        for w in words:
            test = (line + " " + w).strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = w
        lines.append(line)
    return lines


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.f = Fonts()
        self.overlay = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.t = 0.0  # verklig tid för animationer
        self.mouse = pygame.mouse.get_pos  # musens läge på ritytan, byts av fönstret om det är krympt
        self.effects = None  # partiklar och ljud (effects.py), sätts av fönstret
        self.paused = False
        self.speed = 1.0
        self.click_reruns = False  # programmet körs om när man klickar (rerun.py)
        self.controls = {}  # knapparna i PLC-panelen: namn -> Rect (läses av app.py)

    # ================================================================ huvudfunktion
    def draw(self, sim, dt):
        self.t += dt
        if self.effects is not None:
            self.effects.update(sim, dt)
        self.overlay.fill((0, 0, 0, 0))
        self._floor()
        comps = list(sim.level.components)
        for cls, fn in DRAW_ORDER:
            for c in comps:
                if type(c) is cls:
                    fn(self, c)
        if self.effects is not None:
            self.effects.draw(self.overlay)
        self.screen.blit(self.overlay, (0, 0))
        for c in comps:
            if c.name and c.listed:
                self._name_label(c)
        if self.effects is not None:
            dx, dy = self.effects.offset()
            if dx or dy:  # skaka golvet när något går fel
                self.screen.subsurface((0, 0, GRID_PX_W, GRID_PX_H)).scroll(dx, dy)
        if sim.plc is not None:
            self._plc_box(sim)
        if self.click_reruns:
            self._rerun_note(sim)
        self._banner(sim)
        self._panel(sim)

    # ================================================================ hjälpfunktioner
    def text(self, txt, font, color, pos, anchor="topleft"):
        return text(self.screen, txt, font, color, pos, anchor)

    def glow(self, center, radius, color, alpha=90):
        for i in range(4, 0, -1):
            r = int(radius * i / 4)
            pygame.draw.circle(self.overlay, (*color, int(alpha / (i + 0.5))), center, r)

    def _floor(self):
        s = self.screen
        s.fill(FLOOR)
        for x in range(GRID_W + 1):
            pygame.draw.line(s, FLOOR_LINE, (x * TILE, 0), (x * TILE, GRID_PX_H))
        for y in range(GRID_H + 1):
            pygame.draw.line(s, FLOOR_LINE, (0, y * TILE), (GRID_PX_W, y * TILE))
        stripe = 8
        for i in range(0, GRID_PX_W + GRID_PX_H, 24):
            for (a, b) in (((i, 0), (i - stripe, stripe)), ((i, GRID_PX_H - stripe), (i - stripe, GRID_PX_H))):
                pygame.draw.line(s, SAFETY, a, b, 5)
        pygame.draw.rect(s, (30, 32, 36), (0, 0, GRID_PX_W, GRID_PX_H), 2)

    def _name_label(self, c):
        x, y, w, h = c.tiles()
        if isinstance(c, (PhotoSensor, Pusher)):
            side = -c.side if isinstance(c, Pusher) else 1
            dist = 1.55 if isinstance(c, Pusher) else 0.95
            cx, cy = c.conveyor.pos(c._s)
            dx, dy = DIRECTIONS[c.conveyor.direction]
            nx, ny = -dy, dx
            pos = (px(cx + nx * side * dist), px(cy + ny * side * dist))
            anchor = "center"
        elif isinstance(c, LevelTransmitter):
            pos, anchor = (px(c.tank.x + c.tank.size / 2) - 20, px(c.tank.y) + 6), "midright"
        elif isinstance(c, Conveyor):
            px_, py_ = self._belt_point(c, min(1.2, c.length / 2), 0.95)
            pos, anchor = (px_, py_), "center"
        elif isinstance(c, Gate):
            pos, anchor = (px(x + w / 2), px(y) + 10), "midtop"
        elif getattr(c, "_label_side", None) == "right":
            pos, anchor = (px(x + w) + 6, px(y + 0.55)), "midleft"
        elif isinstance(c, Door):
            pos, anchor = (px(x + w) + 14, px(y + 0.5)), "midleft"
        elif isinstance(c, Elevator):
            pos, anchor = (px(x + 1), px(y + h) + 4), "midtop"
        elif isinstance(c, ObstacleSensor):
            pos, anchor = (px(x + w) + 14, px(y + 0.5)), "midleft"
        elif isinstance(c, Mixer):
            cx, cy = c.tank.center()
            pos, anchor = (px(cx), px(cy) + 22), "midtop"
        else:
            pos, anchor = (px(x + w / 2), px(y + h) + 3), "midtop"
        img = self.f.code.render(c.name, True, CODE)
        r = img.get_rect(**{anchor: pos}).inflate(8, 2)
        bg = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(bg, LABEL_BG, bg.get_rect(), border_radius=4)
        self.screen.blit(bg, r)
        self.screen.blit(img, img.get_rect(center=r.center))

    def _human_label(self, c, color=MUTED):
        if c.label:
            x, y, w, h = c.tiles()
            self.text(c.label.upper(), self.f.tiny, color, (px(x + w / 2), px(y) + 2), "midbottom")

    def _belt_point(self, conv, s, v):
        """Pixelpunkt s rutor längs bandet och v rutor åt sidan från mittlinjen."""
        cx, cy = conv.pos(s)
        dx, dy = DIRECTIONS[conv.direction]
        nx, ny = -dy, dx
        return (px(cx + nx * v), px(cy + ny * v))

    def _belt_quad(self, conv, s1, s2, v1, v2):
        return [self._belt_point(conv, s1, v1), self._belt_point(conv, s2, v1),
                self._belt_point(conv, s2, v2), self._belt_point(conv, s1, v2)]

    def _mini_box(self, color, center, size):
        fill, edge = BOX_COLORS.get(color, BOX_COLORS["brown"])
        r = pygame.Rect(0, 0, size, size)
        r.center = center
        pygame.draw.rect(self.screen, fill, r, border_radius=2)
        pygame.draw.rect(self.screen, edge, r, 1, border_radius=2)

    def _box_surface(self, color, size):
        fill, edge = BOX_COLORS.get(color, BOX_COLORS["brown"])
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(surf, fill, surf.get_rect(), border_radius=3)
        pygame.draw.rect(surf, edge, surf.get_rect(), 2, border_radius=3)
        c = size // 2
        if color == "brown":
            pygame.draw.rect(surf, (226, 200, 150), (c - 3, 2, 6, size - 4))
        elif color == "red":  # kryss – så att färgblinda också ser skillnad
            k = size // 4
            pygame.draw.line(surf, (255, 225, 220), (c - k, c - k), (c + k, c + k), 4)
            pygame.draw.line(surf, (255, 225, 220), (c + k, c - k), (c - k, c + k), 4)
        elif color == "blue":  # ring
            pygame.draw.circle(surf, (220, 235, 255), (c, c), size // 4, 3)
        return surf

    # ================================================================ golv, skåp och staket
    def draw_zone(self, z):
        r = pygame.Rect(px(z.x), px(z.y), px(z.w), px(z.h))
        pygame.draw.rect(self.overlay, (80, 210, 120, 55), r)
        pts = [r.topleft, r.topright, r.bottomright, r.bottomleft, r.topleft]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            length = max(abs(x2 - x1), abs(y2 - y1))
            for d in range(0, length, 10):
                t1, t2 = d / length, min(d + 6, length) / length
                pygame.draw.line(self.overlay, (110, 235, 140, 230),
                                 (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1),
                                 (x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2), 2)
        if z.label:
            self.text(z.label, self.f.tiny, (140, 240, 160), (r.centerx, r.top - 2), "midbottom")

    def draw_cabinet(self, c):
        r = pygame.Rect(px(c.x), px(c.y), px(c.w), px(c.h)).inflate(-6, -6)
        pygame.draw.rect(self.overlay, (0, 0, 0, 70), r.move(4, 5), border_radius=6)
        pygame.draw.rect(self.screen, (78, 84, 95), r, border_radius=6)
        pygame.draw.rect(self.screen, (102, 109, 121), r, 2, border_radius=6)
        if c.label:
            plate = pygame.Rect(0, 0, min(r.w - 16, self.f.tiny.size(c.label.upper())[0] + 16), 16)
            plate.midtop = (r.centerx, r.top + 5)
            pygame.draw.rect(self.screen, (40, 43, 49), plate, border_radius=3)
            self.text(c.label.upper(), self.f.tiny, (200, 205, 212), plate.center, "center")

    def draw_fence(self, f):
        r = pygame.Rect(px(f.x), px(f.y), px(f.w), px(f.h))
        pygame.draw.rect(self.overlay, (230, 190, 60, 18), r)
        pygame.draw.rect(self.screen, (150, 140, 90), r, 3)
        for x in range(f.x, f.x + f.w + 1):
            for y in (f.y, f.y + f.h):
                pygame.draw.rect(self.screen, (210, 175, 50), (px(x) - 4, px(y) - 4, 8, 8))
        for y in range(f.y, f.y + f.h + 1):
            for x in (f.x, f.x + f.w):
                pygame.draw.rect(self.screen, (210, 175, 50), (px(x) - 4, px(y) - 4, 8, 8))

    def draw_gate(self, g):
        y = px(g.y)
        x1, x2 = px(g.x), px(g.x + g.w)
        pygame.draw.line(self.screen, FLOOR, (x1 + 5, y), (x2 - 5, y), 7)  # lucka i staketet
        for x in (x1, x2):
            pygame.draw.rect(self.screen, (210, 175, 50), (x - 5, y - 5, 10, 10))
        if g._closed:
            pygame.draw.line(self.screen, (230, 190, 50), (x1 + 6, y), (x2 - 6, y), 7)
            for k in range(x1 + 12, x2 - 6, 14):
                pygame.draw.line(self.screen, (40, 40, 40), (k, y - 3), (k - 5, y + 3), 3)
            led_col = (90, 240, 120)
        else:
            ang = math.radians(65)
            length = x2 - x1 - 10
            end = (x1 + 5 + length * math.cos(ang), y + length * math.sin(ang))
            pygame.draw.line(self.screen, (230, 190, 50), (x1 + 5, y), end, 7)
            led_col = (255, 80, 70)
        led = (x2 + 10, y - 10)
        pygame.draw.circle(self.screen, led_col, led, 4)
        self.glow(led, 12, led_col, 110)
        self.text("STÄNGD" if g._closed else "ÖPPEN", self.f.tiny, led_col, (x2 + 18, y - 10), "midleft")

    # ================================================================ band och lådor
    def draw_conveyor(self, c):
        L = c.length
        s = self.screen
        pygame.draw.polygon(self.overlay, (0, 0, 0, 60),
                            [(x + 3, y + 4) for x, y in self._belt_quad(c, 0, L, -0.45, 0.45)])
        pygame.draw.polygon(s, (30, 33, 38), self._belt_quad(c, 0, L, -0.36, 0.36))
        k = (c._phase * 2) % 0.5
        while k < L:
            pygame.draw.line(s, (48, 52, 59), self._belt_point(c, k, -0.34), self._belt_point(c, k, 0.34), 2)
            k += 0.5
        for i in range(1, int(L), 2):
            a = self._belt_point(c, i + 0.35, -0.15)
            b = self._belt_point(c, i + 0.6, 0)
            d = self._belt_point(c, i + 0.35, 0.15)
            pygame.draw.lines(s, (70, 76, 86), False, [a, b, d], 3)
        for v1, v2 in ((-0.46, -0.36), (0.36, 0.46)):
            pygame.draw.polygon(s, (112, 119, 130), self._belt_quad(c, 0, L, v1, v2))
        for e in (0, L):
            pygame.draw.line(s, (130, 137, 148), self._belt_point(c, e, -0.46), self._belt_point(c, e, 0.46), 4)
        m = self._belt_quad(c, 0.1, 0.6, -0.78, -0.46)
        pygame.draw.polygon(s, (66, 72, 82), m)
        pygame.draw.polygon(s, (95, 102, 114), m, 2)
        led = self._belt_point(c, 0.35, -0.62)
        color = (90, 240, 120) if c._running else (40, 60, 45)
        pygame.draw.circle(s, color, led, 4)
        if c._running:
            self.glow(led, 12, (90, 240, 120), 120)

    def draw_feeder(self, f):
        c = f.conveyor
        quad = self._belt_quad(c, -0.95, 0.05, -0.5, 0.5)
        pygame.draw.polygon(self.overlay, (0, 0, 0, 70), [(x + 3, y + 4) for x, y in quad])
        pygame.draw.polygon(self.screen, (84, 90, 101), quad)
        pygame.draw.polygon(self.screen, (120, 127, 138), quad, 2)
        inner = self._belt_quad(c, -0.8, -0.1, -0.35, 0.35)
        pygame.draw.polygon(self.screen, (40, 43, 49), inner)
        if 0 < f.remaining < 500:
            cx = sum(p[0] for p in inner) / 4
            cy = sum(p[1] for p in inner) / 4
            self.text(str(f.remaining), self.f.bold, (220, 224, 230), (cx, cy), "center")

    def draw_box(self, b):
        if b._state == "binned":
            return
        k = b.progress()
        size = px(Box.SIZE)
        surf = self._box_surface(b.color, size)
        if b._state in ("falling", "fallen") and b._target is None:
            surf = pygame.transform.rotozoom(surf, 35 * k, 1 - 0.18 * k)
        elif b._state in ("falling", "pushing"):
            surf = pygame.transform.rotozoom(surf, 0, 1 - 0.35 * k)
        x, y = b.position()
        r = surf.get_rect(center=(px(x), px(y)))
        pygame.draw.rect(self.overlay, (0, 0, 0, 80), r.move(3, 4).inflate(-6, -6), border_radius=3)
        self.screen.blit(surf, r)

    def draw_sensor(self, ps):
        c = ps.conveyor
        for side in (-1, 1):
            p = self._belt_point(c, ps._s, side * 0.6)
            r = pygame.Rect(0, 0, 11, 11)
            r.center = p
            pygame.draw.rect(self.screen, (44, 48, 54), r, border_radius=2)
            pygame.draw.rect(self.screen, (120, 126, 136), r, 1, border_radius=2)
        a = self._belt_point(c, ps._s, -0.52)
        b = self._belt_point(c, ps._s, 0.52)
        if not ps._active:
            pygame.draw.line(self.overlay, (255, 70, 60, 170), a, b, 2)
        led = self._belt_point(c, ps._s, -0.6)
        pygame.draw.circle(self.screen, (255, 200, 40) if ps._active else (90, 70, 30), led, 3)
        if ps._active:
            self.glow(led, 12, (255, 200, 40), 140)

    def draw_camera(self, cs):
        c = cs.conveyor
        p = self._belt_point(c, cs._s, 0.68)
        box = cs._box_in_front()
        a = self._belt_point(c, cs._s - 0.3, 0.3)
        b = self._belt_point(c, cs._s + 0.3, 0.3)
        pygame.draw.polygon(self.overlay, (150, 200, 255, 40 if box is None else 90), [p, a, b])
        body = pygame.Rect(0, 0, 22, 18)
        body.center = p
        pygame.draw.rect(self.screen, (44, 48, 54), body, border_radius=4)
        pygame.draw.rect(self.screen, (130, 136, 146), body, 2, border_radius=4)
        lens = BOX_COLORS[box.color][0] if box is not None else (25, 30, 40)
        pygame.draw.circle(self.screen, lens, body.center, 6)
        pygame.draw.circle(self.screen, (160, 168, 180), body.center, 6, 1)

    def draw_pusher(self, pu):
        c = pu.conveyor
        side = pu.side
        ext = pu.extension()
        cyl = self._belt_quad(c, pu._s - 0.22, pu._s + 0.22, -side * 0.55, -side * 1.3)
        pygame.draw.polygon(self.overlay, (0, 0, 0, 70), [(x + 3, y + 4) for x, y in cyl])
        pygame.draw.polygon(self.screen, (80, 120, 170), cyl)
        pygame.draw.polygon(self.screen, (130, 170, 215), cyl, 2)
        head_v = -side * 0.5 + side * ext * 0.95
        a = self._belt_point(c, pu._s, -side * 0.55)
        b = self._belt_point(c, pu._s, head_v)
        pygame.draw.line(self.screen, (200, 205, 212), a, b, 5)
        plate = self._belt_quad(c, pu._s - 0.38, pu._s + 0.38, head_v, head_v - side * 0.1)
        pygame.draw.polygon(self.screen, (170, 178, 190), plate)

    def draw_bin(self, b):
        r = pygame.Rect(px(b.x) + 2, px(b.y) + 2, TILE - 4, TILE - 4)
        pygame.draw.rect(self.overlay, (0, 0, 0, 80), r.move(3, 4), border_radius=4)
        pygame.draw.rect(self.screen, (70, 76, 86), r, border_radius=4)
        pygame.draw.rect(self.screen, (28, 31, 36), r.inflate(-8, -8), border_radius=3)
        pygame.draw.rect(self.screen, (125, 132, 143), r, 2, border_radius=4)
        self._contents(b, r)
        self._human_label(b)

    def _contents(self, b, r):
        boxes = b._boxes[-9:]
        for i, box in enumerate(boxes):
            col, row = i % 3, i // 3
            self._mini_box(box.color, (r.x + 9 + col * 11, r.bottom - 9 - row * 11), 9)
        if b._boxes:
            tag = pygame.Rect(0, 0, 18, 16)
            tag.topright = (r.right + 6, r.top - 6)
            pygame.draw.rect(self.screen, (20, 22, 26), tag, border_radius=8)
            self.text(str(len(b._boxes)), self.f.tiny, TEXT, tag.center, "center")

    def draw_carton(self, c):
        k = c.replace_progress()
        dy = 0
        if k is not None:
            dy = px(1.5 * k * 2) if k < 0.5 else px(1.5 * (1 - (k - 0.5) * 2))
        r = pygame.Rect(px(c.x) + 2, px(c.y) + 2 + dy, TILE - 4, TILE - 4)
        pygame.draw.rect(self.overlay, (0, 0, 0, 80), r.move(3, 4), border_radius=3)
        pygame.draw.rect(self.screen, (176, 132, 80), r, border_radius=3)
        pygame.draw.rect(self.screen, (120, 86, 48), r, 2, border_radius=3)
        pygame.draw.rect(self.screen, (110, 80, 46), r.inflate(-10, -10), border_radius=2)
        if k is None:
            self._contents(c, r)
        self.text(f"KARTONG {len(c._shipped) + 1}", self.f.tiny, MUTED, (px(c.x + 0.5), px(c.y) + 2), "midbottom")
        if c._shipped:
            self.text(f"skickade: {len(c._shipped)}", self.f.tiny, MUTED, (px(c.x + 1) + 8, px(c.y + 0.5)),
                      "midleft")

    # ================================================================ lampor, knappar, display
    def draw_lamp(self, lamp):
        cx, cy = px(lamp.x + 0.5), px(lamp.y + 0.55)
        off, on = LAMP_COLORS[lamp.color]
        pygame.draw.circle(self.screen, (34, 37, 42), (cx, cy), 15)
        pygame.draw.circle(self.screen, (120, 126, 136), (cx, cy), 15, 2)
        pygame.draw.circle(self.screen, on if lamp._on else off, (cx, cy), 11)
        if lamp._on:
            self.glow((cx, cy), 40, on, 110)
            pygame.draw.circle(self.screen, lerp_color(on, (255, 255, 255), 0.6), (cx - 4, cy - 4), 3)
        self._human_label(lamp)

    def draw_button(self, b):
        r = pygame.Rect(px(b.x) + 5, px(b.y) + 8, TILE - 10, TILE - 10)
        pygame.draw.rect(self.screen, (36, 39, 45), r, border_radius=5)
        pygame.draw.rect(self.screen, (120, 126, 136), r, 2, border_radius=5)
        col = BUTTON_COLORS[b.color]
        if b._pressed:
            pygame.draw.circle(self.screen, lerp_color(col, (0, 0, 0), 0.35), r.center, 9)
            pygame.draw.circle(self.screen, (255, 255, 255), r.center, 13, 1)
            self.glow(r.center, 26, (255, 255, 255), 50)
            if b._locked:
                self.text("LÅST", self.f.tiny, STAR, (r.centerx, r.bottom + 1), "midtop")
        else:
            pygame.draw.circle(self.screen, lerp_color(col, (0, 0, 0), 0.4), (r.centerx + 1, r.centery + 2), 11)
            pygame.draw.circle(self.screen, col, r.center, 11)
            pygame.draw.circle(self.screen, lerp_color(col, (255, 255, 255), 0.4), (r.centerx - 3, r.centery - 3), 3)
        self._human_label(b)

    def draw_display(self, d):
        r = pygame.Rect(px(d.x) + 2, px(d.y) + 2, px(d.width) - 4, TILE - 4)
        pygame.draw.rect(self.overlay, (0, 0, 0, 80), r.move(3, 4), border_radius=5)
        pygame.draw.rect(self.screen, (58, 63, 72), r, border_radius=5)
        lcd = r.inflate(-8, -8)
        pygame.draw.rect(self.screen, (16, 28, 20), lcd, border_radius=3)
        col = (110, 255, 150) if d._value is not None else (40, 80, 55)
        unit_w = self.f.small.size(d.unit)[0] + 4 if d.unit else 0
        self.text(d.text(), self.f.lcd, col, (lcd.right - 6 - unit_w, lcd.centery), "midright")
        if d.unit:
            self.text(d.unit, self.f.small, (90, 200, 120), (lcd.right - 4, lcd.centery + 3), "midright")
        if d.label:
            self.text(d.label.upper(), self.f.tiny, MUTED, (r.left + 2, r.top - 2), "bottomleft")

    # ================================================================ tank, pump, ventil
    def draw_tank(self, t):
        cx, cy = (px(v) for v in t.center())
        R = px(t.size / 2) - 4
        if t._overflowed:
            spill = min(1.0, 0.3 + t._spill / max(t._capacity, 1) * 4)
            pr = int(R * (1.15 + 0.5 * spill))
            pygame.draw.ellipse(self.overlay, (60, 130, 220, 110),
                                pygame.Rect(0, 0, pr * 2 + 20, pr * 2).move(cx - pr - 5, cy - pr + 8))
        pygame.draw.circle(self.overlay, (0, 0, 0, 80), (cx + 4, cy + 5), R)
        pygame.draw.circle(self.screen, (122, 130, 141), (cx, cy), R)
        pygame.draw.circle(self.screen, (150, 158, 168), (cx, cy), R, 2)
        f = t.fraction()
        inner = R - 7
        pygame.draw.circle(self.screen, (36, 41, 50), (cx, cy), inner)
        pygame.draw.circle(self.screen, lerp_color((44, 62, 88), (52, 128, 215), f), (cx, cy), inner - 2)
        for i in range(3):
            rr = int((inner - 6) * (((self.t * 0.25 + i / 3) % 1.0)))
            if rr > 4:
                pygame.draw.circle(self.overlay, (255, 255, 255, int(30 * f)), (cx, cy), rr, 1)
        hatch = (cx + R // 3, cy - R // 3)
        pygame.draw.circle(self.screen, (100, 108, 118), hatch, max(6, R // 6))
        pygame.draw.circle(self.screen, (140, 148, 158), hatch, max(6, R // 6), 2)
        g = pygame.Rect(px(t.x + t.size) + 6, px(t.y) + 6, 14, px(t.size) - 12)
        pygame.draw.rect(self.screen, (24, 26, 30), g, border_radius=3)
        fill = g.inflate(-4, -4)
        h = int(fill.h * f)
        pygame.draw.rect(self.screen, (60, 150, 240), (fill.x, fill.bottom - h, fill.w, h), border_radius=2)
        for q in (0.25, 0.5, 0.75):
            yy = fill.bottom - int(fill.h * q)
            pygame.draw.line(self.screen, (120, 126, 136), (g.right, yy), (g.right + 4, yy))
        pygame.draw.rect(self.screen, (120, 126, 136), g, 1, border_radius=3)
        if t.show_value:
            self.text(f"{t._level:.0f} l", self.f.small, TEXT, (g.centerx, g.bottom + 2), "midtop")
        if t._overflowed:
            self.text("ÖVERFULL!", self.f.bold, BAD, (cx, cy), "center")

    def _pipe(self, comp, running, inward=True):
        cx, cy = px(comp.x + 0.5), px(comp.y + 0.5)
        tx, ty = comp.tank.center()
        R = comp.tank.size / 2 - 0.1
        d = math.hypot(tx - (comp.x + 0.5), ty - (comp.y + 0.5)) or 1
        ex = px(tx - (tx - (comp.x + 0.5)) / d * R)
        ey = px(ty - (ty - (comp.y + 0.5)) / d * R)
        pygame.draw.line(self.screen, (70, 75, 84), (cx, cy), (ex, ey), 12)
        pygame.draw.line(self.screen, (128, 135, 146), (cx, cy), (ex, ey), 8)
        if running:
            k = (self.t * 3) % 1.0
            for i in range(3):
                q = (k + i / 3) % 1.0
                if not inward:
                    q = 1 - q
                pygame.draw.circle(self.screen, (90, 170, 250),
                                   (int(cx + (ex - cx) * q), int(cy + (ey - cy) * q)), 3)

    def draw_pipe(self, p):
        self._pipe(p, p._turning())

    def draw_valve_pipe(self, v):
        self._pipe(v, v._open, inward=False)

    def draw_pump(self, p):
        cx, cy = px(p.x + 0.5), px(p.y + 0.5)
        pygame.draw.circle(self.overlay, (0, 0, 0, 80), (cx + 3, cy + 4), 16)
        pygame.draw.circle(self.screen, (64, 104, 160), (cx, cy), 16)
        pygame.draw.circle(self.screen, (110, 150, 205), (cx, cy), 16, 2)
        for i in range(3):
            a = math.radians(p._angle + i * 120)
            pygame.draw.line(self.screen, (210, 225, 240), (cx, cy),
                             (cx + 11 * math.cos(a), cy + 11 * math.sin(a)), 3)
        pygame.draw.circle(self.screen, (40, 60, 90), (cx, cy), 4)
        led = (cx + 13, cy - 13)
        pygame.draw.circle(self.screen, (90, 240, 120) if p._running else (40, 60, 45), led, 4)
        if p._running:
            self.glow(led, 12, (90, 240, 120), 120)
        if p._broken and p._running:
            self._fault_badge((cx - 14, cy - 14))

    def draw_valve(self, v):
        cx, cy = px(v.x + 0.5), px(v.y + 0.5)
        col = (80, 200, 120) if v._open else (150, 156, 166)
        for sgn in (-1, 1):
            tri = [(cx + sgn * 13, cy - 10), (cx, cy), (cx + sgn * 13, cy + 10)]
            pygame.draw.polygon(self.screen, col, tri)
            pygame.draw.polygon(self.screen, (40, 44, 50), tri, 2)
        pygame.draw.line(self.screen, (40, 44, 50), (cx, cy), (cx, cy - 14), 3)
        pygame.draw.rect(self.screen, col, (cx - 7, cy - 18, 14, 5))

    def draw_transmitter(self, lt):
        t = lt.tank
        r = pygame.Rect(0, 0, 26, 22)
        r.center = (px(t.x + t.size / 2), px(t.y) + 6)
        pygame.draw.rect(self.screen, (214, 172, 46), r, border_radius=4)
        pygame.draw.rect(self.screen, (120, 96, 30), r, 2, border_radius=4)
        self.text("LT", self.f.tiny, (40, 32, 10), r.center, "center")

    # ================================================================ press
    def draw_press(self, p):
        r = pygame.Rect(px(p.x) + 3, px(p.y) + 3, 2 * TILE - 6, 2 * TILE - 6)
        pygame.draw.rect(self.overlay, (0, 0, 0, 90), r.move(4, 5), border_radius=4)
        pygame.draw.rect(self.screen, (64, 69, 78), r, border_radius=4)
        stripe = r.inflate(-4, -4)
        pygame.draw.rect(self.screen, SAFETY, stripe, 5, border_radius=3)
        for k in range(stripe.left, stripe.right - 4, 12):
            pygame.draw.line(self.screen, (40, 40, 40), (k, stripe.top), (k + 5, stripe.top + 5), 3)
            pygame.draw.line(self.screen, (40, 40, 40), (k, stripe.bottom - 5), (k + 5, stripe.bottom), 3)
        d = p.depth()
        size = int(44 - 14 * d)
        ram = pygame.Rect(0, 0, size, size)
        ram.center = r.center
        pygame.draw.rect(self.screen, lerp_color((150, 158, 170), (95, 100, 110), d), ram, border_radius=3)
        pygame.draw.rect(self.screen, (200, 206, 214), ram, 2, border_radius=3)
        pygame.draw.circle(self.screen, (60, 64, 72), ram.center, 6)
        if p._t is not None:
            self.glow(r.center, 50, (255, 120, 60), 60)
        self._human_label(p)

    # ================================================================ banderoll och panel
    def _rerun_note(self, sim):
        """Raden längst ner på golvet: att man kan klicka, eller varför programmet kördes om."""
        lines = [(sim.trigger, ACCENT)] if sim.trigger else [
            ("Klicka och prova! Då börjar testfallet om och ditt program körs igen.", SOFT)]
        if any(isinstance(c, Button) for c in sim.level.components):
            lines.append(("Högerklicka på en knapp för att hålla den intryckt.", MUTED))
        for i, (line, color) in enumerate(reversed(lines)):
            self.text(line, self.f.text, color, (GRID_PX_W // 2, GRID_PX_H - 16 - 20 * i), "midbottom")

    def _banner(self, sim):
        if sim.state not in (COMPLETED, FAILED):
            return
        if sim.state == COMPLETED and sim.trigger is not None:
            return  # efter ett klick räcker det med bockarna i panelen
        good = sim.state == COMPLETED
        title = "NIVÅN KLAR!" if good else "MISSLYCKADES"
        message = sim.message
        if good and sim.test_results is not None and sim.stars == 0:
            title, message = "KLART I DET HÄR TESTFALLET", "Men inte i alla – se snabbtestet till höger."
        if sim.plc is not None and sim.plc.stopped:
            title = "PLC I STOPP"
            message = message.replace("PLC:n gick i STOPP. ", "")
        color = GOOD if good else BAD
        plc = sim.plc is not None
        lines = wrap(message, self.f.text, 400 if plc else 560)
        w = max([self.f.banner.size(title)[0]] + [self.f.text.size(ln)[0] for ln in lines]) + 60
        r = pygame.Rect(0, 0, w, 64 + 20 * len(lines))
        r.midtop = ((px(12.25) // 2) if plc else GRID_PX_W // 2, 20)
        bg = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(bg, (18, 20, 24, 225), bg.get_rect(), border_radius=12)
        pygame.draw.rect(bg, (*color, 255), bg.get_rect(), 3, border_radius=12)
        self.screen.blit(bg, r)
        self.text(title, self.f.banner, color, (r.centerx, r.top + 10), "midtop")
        for i, line in enumerate(lines):
            self.text(line, self.f.text, TEXT, (r.centerx, r.top + 52 + 20 * i), "midtop")

    def _section(self, x, y, w, title):
        pygame.draw.line(self.screen, PANEL_LINE, (x, y), (x + w, y))
        self.text(title, self.f.tiny, MUTED, (x, y + 8))
        return y + 26

    def _panel(self, sim):
        s = self.screen
        lv = sim.level
        x0 = GRID_PX_W
        pad = 18
        w = PANEL_W - 2 * pad
        pygame.draw.rect(s, PANEL_BG, (x0, 0, PANEL_W, GRID_PX_H))
        pygame.draw.line(s, PANEL_LINE, (x0, 0), (x0, GRID_PX_H), 2)
        x = x0 + pad
        y = 14
        self.text(f"FABRIKEN  v{__version__}", self.f.tiny, MUTED, (x, y))
        if sim.stars is not None:
            draw_stars(s, x + w - 66, y - 3, sim.stars, r=11, gap=0)
        y += 20
        self.text(f"Nivå {lv.id}", self.f.bold, ACCENT, (x, y))
        y += 20
        for line in wrap(lv.title, self.f.title, w):
            self.text(line, self.f.title, TEXT, (x, y))
            y += 28
        y += 2
        for line in wrap(lv.description, self.f.text, w):
            self.text(line, self.f.text, SOFT, (x, y))
            y += 19
        y += 10

        # ---- snabbtest
        rows = sim.test_results
        if rows:
            ok = sum(1 for r in rows if r[1])
            y = self._section(x, y, w, f"SNABBTEST – {ok} AV {len(rows)} TESTFALL KLARA")
            for i, (name, passed, why, edge) in enumerate(rows):
                shown = i == sim.scenario_index and sim.trigger is None
                if shown:
                    pygame.draw.rect(s, (40, 46, 56), pygame.Rect(x - 6, y - 2, w + 12, 21), border_radius=4)
                draw_check(s, pygame.Rect(x, y + 2, 15, 15), passed)
                self.text(name + ("  (kantfall)" if edge else ""), self.f.text, TEXT if shown else SOFT,
                          (x + 24, y))
                if shown:
                    r = self.text("VISAS", self.f.tiny, ACCENT, (x + w, y + 3), "topright")
                    pygame.draw.polygon(s, ACCENT, [(r.left - 4, r.centery - 4), (r.left - 4, r.centery + 4),
                                                    (r.left - 10, r.centery)])
                y += 21
                if shown and not passed and why:
                    for line in wrap(why, self.f.small, w - 24)[:3]:
                        self.text(line, self.f.small, (240, 130, 120), (x + 24, y))
                        y += 17
            y += 6

        # ---- testsekvens i det visade testfallet
        seq = sim.sequence
        if seq is not None and seq.steps():
            title = "TESTSEKVENS"
            if len(sim.scenarios) > 1:
                title = f"TESTSEKVENS – I FÖNSTRET: {sim.scenario.name.upper()}"
            y = self._section(x, y, w, title)
            y = self._sequence(seq, x, y, w)

        # ---- mål i det visade testfallet
        if lv.goals:
            title = "MÅL"
            if seq is not None:
                title = "EXTRA"
            elif len(sim.scenarios) > 1:
                title = f"MÅL – I FÖNSTRET: {sim.scenario.name.upper()}"
            if sim.trigger is not None:
                title = "MÅL – MED DINA ÄNDRINGAR"
            y = self._section(x, y, w, title)
            for g in lv.goals:
                met = g.met or (sim.state == COMPLETED and not g.optional)
                box = pygame.Rect(x, y + 2, 15, 15)
                if met:
                    draw_check(s, box, True)
                else:
                    pygame.draw.rect(s, (110, 116, 126), box, 2, border_radius=3)
                label = ("Extra: " if g.optional and seq is None else "") + g.text
                for line in wrap(label, self.f.text, w - 24):
                    self.text(line, self.f.text, TEXT if met else SOFT, (x + 24, y))
                    y += 19
                y += 3
        # ---- status
        y += 4
        status = pygame.Rect(x, y, w, 28)
        if sim.plc is not None and sim.plc.stopped:
            col, txt = BAD, "PLC i STOPP – rätta och kör igen"
        elif sim.state == COMPLETED:
            col, txt = GOOD, "Klar!"
        elif sim.state == FAILED:
            col, txt = BAD, "Misslyckades – kör igen"
        elif sim.plc is not None and self.paused:
            col, txt = STAR, "Pausad"
        else:
            col, txt = ACCENT, "Kör …"
        pygame.draw.rect(s, lerp_color(PANEL_BG, col, 0.25), status, border_radius=6)
        pygame.draw.rect(s, col, status, 1, border_radius=6)
        self.text(txt, self.f.bold, col, (status.x + 10, status.centery), "midleft")
        self.text(f"{sim.time:6.1f} s", self.f.code_b, TEXT, (status.right - 10, status.centery), "midright")
        y = status.bottom + 12

        # ---- rekord
        rec = getattr(sim, "record", None)
        if rec is not None:
            from .quicktest import record_text
            box = pygame.Rect(x, y, w, 28)
            col = STAR if rec["new"] else ACCENT
            pygame.draw.rect(s, lerp_color(PANEL_BG, col, 0.18), box, border_radius=6)
            pygame.draw.rect(s, col, box, 1, border_radius=6)
            self.text(record_text(rec), self.f.small, col, (box.x + 10, box.centery), "midleft")
            y = box.bottom + 12

        # ---- tips
        if sim.hints and sim.stars == 0:
            lines = wrap(sim.hints[-1], self.f.text, w - 20)
            box = pygame.Rect(x, y, w, 26 + 19 * len(lines))
            pygame.draw.rect(s, (52, 46, 26), box, border_radius=6)
            pygame.draw.rect(s, (150, 125, 50), box, 1, border_radius=6)
            self.text(f"TIPS {len(sim.hints)}", self.f.tiny, STAR, (box.x + 10, box.y + 6))
            yy = box.y + 22
            for line in lines:
                self.text(line, self.f.text, (240, 226, 190), (box.x + 10, yy))
                yy += 19
            y = box.bottom + 12

        # ---- komponenter
        listed = [c for c in lv.components if c.name and c.listed]
        if listed and y < GRID_PX_H - 60 and sim.plc is None:
            y = self._section(x, y, w, "KOMPONENTER I KODEN")
            for c in listed:
                if y > GRID_PX_H - 22:
                    self.text("…", self.f.code_b, CODE, (x, y))
                    break
                self.text(f"level.{c.name}", self.f.code_b, CODE, (x, y))
                self.text(c.kind, self.f.small, MUTED, (x + w, y + 1), "topright")
                y += 19


def _sequence(self, seq, x, y, w):
    """Testsekvensens steg med status."""
    s = self.screen
    upcoming = next((st for st in seq.steps() if st.status in ("pending", "active")), None)
    for st in seq.steps():
        if y > GRID_PX_H - 150:
            self.text("…", self.f.text, MUTED, (x + 24, y))
            y += 19
            break
        box = pygame.Rect(x, y + 2, 15, 15)
        if st is upcoming:
            pygame.draw.rect(s, (40, 46, 56), pygame.Rect(x - 6, y - 1, w + 12, 20), border_radius=4)
        if st.kind == "action":
            col = ACCENT if st.status == "ok" else (90, 110, 140)
            pygame.draw.polygon(s, col, [(box.x + 3, box.y + 1), (box.x + 3, box.bottom - 1), (box.right - 1, box.centery)])
        elif st.status == "ok":
            draw_check(s, box, True)
        elif st.status == "fail":
            draw_check(s, box, False)
        else:
            pygame.draw.rect(s, ACCENT if st.status == "active" else (110, 116, 126), box, 2, border_radius=3)
        when = st.when()
        self.text(when, self.f.small, MUTED, (x + 24, y + 2))
        tx = x + 24 + max(62, self.f.small.size(when)[0] + 8)
        label = ("Extra: " if st.optional else "") + st.text
        col = TEXT if st.status in ("ok", "active") else (240, 130, 120) if st.status == "fail" else SOFT
        if st.kind == "action":
            col = SOFT
        for line in wrap(label, self.f.text, x + w - tx):
            self.text(line, self.f.text, col, (tx, y))
            y += 19
        y += 1
    return y + 4


def _plc_box(self, sim):
    """PLC:n på golvet: in- och utgångar, minnet och knappar för paus/stega/fart."""
    s = self.screen
    plc = sim.plc
    r = pygame.Rect(px(12.25), 12, px(5.5), GRID_PX_H - 24)
    pygame.draw.rect(self.overlay, (0, 0, 0, 90), r.move(4, 5), border_radius=8)
    self.screen.blit(self.overlay, (0, 0))
    self.overlay.fill((0, 0, 0, 0))
    pygame.draw.rect(s, (30, 33, 39), r, border_radius=8)
    pygame.draw.rect(s, (96, 104, 116), r, 2, border_radius=8)
    head = pygame.Rect(r.x, r.y, r.w, 34)
    pygame.draw.rect(s, (44, 70, 92), head, border_top_left_radius=8, border_top_right_radius=8)
    self.text("PLC", self.f.bold, TEXT, (r.x + 12, head.centery), "midleft")
    if plc.stopped:
        state, col = "STOP", BAD
    elif self.paused:
        state, col = "PAUS", STAR
    else:
        state, col = "RUN", GOOD
    pill = pygame.Rect(0, 0, 54, 20)
    pill.midright = (r.right - 10, head.centery)
    pygame.draw.rect(s, lerp_color((30, 33, 39), col, 0.35), pill, border_radius=10)
    pygame.draw.circle(s, col, (pill.x + 11, pill.centery), 4)
    self.text(state, self.f.tiny, col, (pill.x + 19, pill.centery), "midleft")
    self.text(f"scan nr {plc.scan_count}", self.f.small, SOFT, (pill.x - 10, head.centery), "midright")

    x, w = r.x + 12, r.w - 24
    y = head.bottom + 8
    controls_top = r.bottom - 84

    def row(addr, name, value, yy):
        if isinstance(value, bool):
            on = value
            pygame.draw.circle(s, (34, 37, 42), (x + 6, yy + 9), 6)
            pygame.draw.circle(s, GOOD if on else (70, 76, 86), (x + 6, yy + 9), 5)
            vtxt, vcol = ("True", GOOD) if on else ("False", MUTED)
        else:
            vtxt = _fmt_value(value)
            vcol = CODE
        if addr:
            self.text(addr, self.f.tiny, MUTED, (x + 18, yy + 3))
        nx = x + 18 + (44 if addr else 0)
        vr = self.text(vtxt, self.f.code, vcol, (x + w, yy + 1), "topright")
        font = self.f.code if self.f.code.size(name)[0] <= vr.left - nx - 6 else self.f.code_s
        self.text(name, font, TEXT, (nx, yy + 1 if font is self.f.code else yy + 3))

    for title, direction in (("INGÅNGAR – läses: io.namn", "in"), ("UTGÅNGAR – skrivs: io.namn = …", "out")):
        sigs = [sg for sg in plc.signals if sg.direction == direction]
        if not sigs:
            continue
        self.text(title, self.f.tiny, MUTED, (x, y))
        y += 17
        for sg in sigs:
            row(sg.address, sg.name, sg.value, y)
            y += 19
        y += 6
    self.text("MINNE – mem.namn", self.f.tiny, MUTED, (x, y))
    y += 17
    try:
        items = list(plc.mem._values.items())
    except RuntimeError:
        items = []
    if not items:
        self.text("(tomt)", self.f.small, MUTED, (x + 18, y))
        y += 19
    for name, value in items:
        if y > controls_top - 40:
            self.text("…", self.f.code, MUTED, (x + 18, y))
            break
        row("", name, value, y)
        y += 19
    y = max(y + 6, controls_top - 30)
    self.text("io.time", self.f.code, MUTED, (x, controls_top - 26))
    self.text(f"{sim.time:.2f} s".replace(".", ","), self.f.code, CODE, (x + w, controls_top - 26), "topright")

    # knappar
    pygame.draw.line(s, PANEL_LINE, (r.x + 8, controls_top), (r.right - 8, controls_top))
    bw = (w - 12) // 3
    labels = (("pause", "KÖR" if self.paused else "PAUS"), ("step", "STEGA"),
              ("speed", {1.0: "FART 1×", 0.25: "FART ¼×"}.get(self.speed, "1 SCAN/S")))
    self.controls = {}
    mouse = self.mouse()
    for i, (name, label) in enumerate(labels):
        b = pygame.Rect(x + i * (bw + 6), controls_top + 10, bw, 28)
        hover = b.collidepoint(mouse)
        active = (name == "pause" and self.paused) or (name == "speed" and self.speed != 1.0)
        pygame.draw.rect(s, (60, 66, 78) if hover else (46, 51, 60), b, border_radius=6)
        pygame.draw.rect(s, STAR if active else (96, 104, 116), b, 1, border_radius=6)
        self.text(label, self.f.tiny, STAR if active else TEXT, b.center, "center")
        self.controls[name] = b
    self.text("Mellanslag = paus · S = stega · F = fart", self.f.tiny, MUTED, (r.centerx, controls_top + 46), "midtop")
    self.text("Högerklick på en knapp låser den intryckt", self.f.tiny, MUTED, (r.centerx, controls_top + 61),
              "midtop")


def _fmt_value(v):
    if isinstance(v, float):
        txt = f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) < 1e6 else f"{v:.3g}"
        return txt.replace(".", ",")
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        txt = '"' + v + '"'
        return txt if len(txt) <= 12 else txt[:11] + "…"
    if isinstance(v, (list, tuple, dict, set)):
        txt = repr(v)
        return txt if len(txt) <= 14 else txt[:13] + "…"
    return type(v).__name__


Renderer._sequence = _sequence
Renderer._plc_box = _plc_box


def _fault_badge(self, center):
    pygame.draw.circle(self.screen, BAD, center, 8)
    self.text("!", self.f.bold, (255, 255, 255), center, "center")


def draw_switch(self, sw):
    cx, cy = px(sw.x + 0.5), px(sw.y + 0.55)
    pygame.draw.circle(self.screen, (34, 37, 42), (cx, cy), 15)
    pygame.draw.circle(self.screen, (120, 126, 136), (cx, cy), 15, 2)
    ang = math.radians(-45 if sw._on else -135)
    end = (cx + 12 * math.cos(ang), cy + 12 * math.sin(ang))
    pygame.draw.line(self.screen, (220, 224, 230), (cx, cy), end, 6)
    pygame.draw.circle(self.screen, (220, 224, 230), (cx, cy), 5)
    self.text("0", self.f.tiny, MUTED, (cx - 17, cy - 17), "center")
    self.text("1", self.f.tiny, GOOD if sw._on else MUTED, (cx + 17, cy - 17), "center")
    self._human_label(sw)


def draw_traffic_light(self, tl):
    r = pygame.Rect(px(tl.x) + 3, px(tl.y) + 2, TILE - 6, px(tl.height) - 4)
    pygame.draw.rect(self.overlay, (0, 0, 0, 90), r.move(3, 4), border_radius=8)
    pygame.draw.rect(self.screen, (24, 26, 30), r, border_radius=8)
    pygame.draw.rect(self.screen, (90, 96, 106), r, 2, border_radius=8)
    if tl.label:
        self.text(tl.label.upper(), self.f.tiny, MUTED, (r.centerx, r.top - 2), "midbottom")


def draw_door(self, d):
    s = self.screen
    y = px(d.y)
    x1, x2 = px(d.x), px(d.x + d.w)
    # väggar på båda sidor om öppningen
    pygame.draw.rect(s, (96, 102, 112), (x1 - TILE, y + 8, TILE, TILE - 16))
    pygame.draw.rect(s, (96, 102, 112), (x2, y + 8, TILE, TILE - 16))
    pygame.draw.rect(s, (40, 43, 48), (x1, y + 10, x2 - x1, TILE - 20))
    # portbladet: blir kortare ju mer öppen porten är
    length = int((x2 - x1) * (1 - d._pos))
    if length > 2:
        panel = pygame.Rect(x1, y + 10, length, TILE - 20)
        pygame.draw.rect(s, (196, 160, 70), panel)
        for k in range(panel.left + 10, panel.right, 10):
            pygame.draw.line(s, (140, 112, 44), (k, panel.top + 2), (k, panel.bottom - 3), 2)
        pygame.draw.rect(s, (120, 96, 36), panel, 2)
    # rörelsepil
    if d._moving():
        sign = 1 if d._down else -1
        mx = x1 + max(length, 14) + 6 * sign
        cy = y + TILE // 2
        pts = [(mx, cy - 7), (mx, cy + 7), (mx + 10 * sign, cy)]
        pygame.draw.polygon(s, STAR, pts)
    # ändlägesgivare
    for label, on, xx in (("STÄNGD", d._is_closed(), x1 - TILE // 2), ("ÖPPEN", d._is_open(), x2 + TILE // 2)):
        pygame.draw.circle(s, GOOD if on else (60, 66, 74), (xx, y + TILE // 2), 6)
        self.text(label, self.f.tiny, GOOD if on else MUTED, (xx, y + 6), "midbottom")
    if d._broken and (d._up or d._down):
        self._fault_badge((x1 + 12, y + 6))
    if d._crushed:
        self.text("KLÄMD!", self.f.bold, BAD, ((x1 + x2) // 2, y + TILE // 2), "center")


def draw_obstacle(self, o):
    s = self.screen
    y = px(o.y) + TILE // 2
    x1, x2 = px(o.x), px(o.x + o.door.w)
    for xx in (x1 - 6, x2 + 6):
        pygame.draw.rect(s, (60, 64, 72), (xx - 4, y - 8, 8, 16), border_radius=2)
    mid = (x1 + x2) // 2
    if o._blocked:
        pygame.draw.line(s, (255, 90, 70), (x1, y), (mid - 18, y), 2)
        pygame.draw.circle(self.overlay, (0, 0, 0, 90), (mid + 3, y + 4), 15)
        pygame.draw.circle(s, (230, 120, 60), (mid, y), 14)
        pygame.draw.circle(s, (250, 210, 170), (mid, y), 7)
    else:
        for k in range(x1, x2, 12):
            pygame.draw.line(s, (255, 90, 70), (k, y), (min(k + 6, x2), y), 2)


def draw_mixer(self, m):
    cx, cy = (px(v) for v in m.tank.center())
    pygame.draw.circle(self.screen, (60, 66, 76), (cx, cy), 9)
    for i in range(2):
        a = math.radians(m._angle + i * 90)
        dx, dy = 22 * math.cos(a), 22 * math.sin(a)
        pygame.draw.line(self.screen, (220, 226, 234), (cx - dx, cy - dy), (cx + dx, cy + dy), 5)
    pygame.draw.circle(self.screen, (90, 240, 120) if m._running else (40, 60, 45), (cx, cy), 5)


def draw_elevator(self, e):
    s = self.screen
    shaft = pygame.Rect(px(e.x), px(e.y), 2 * TILE, px(e.floors * e.floor_h))
    pygame.draw.rect(self.overlay, (0, 0, 0, 90), shaft.move(4, 5))
    pygame.draw.rect(s, (30, 33, 38), shaft)
    pygame.draw.rect(s, (110, 116, 126), shaft, 3)
    for k in range(1, e.floors + 1):
        top = px(e.floor_y(k))
        bottom = top + px(e.floor_h)
        pygame.draw.line(s, (90, 96, 106), (shaft.left - 14, bottom), (shaft.left, bottom), 4)
        self.text(f"VÅN {k}", self.f.tiny, MUTED, (shaft.left - 16, bottom - 4), "bottomright")
        on = e._floor() == k
        led = (shaft.right + 8, bottom - 14)
        pygame.draw.circle(s, GOOD if on else (60, 66, 74), led, 5)
    # korgen: våning 1 längst ner
    car_h = px(e.floor_h) - 12
    bottom1 = px(e.floor_y(1)) + px(e.floor_h)
    car_bottom = bottom1 - int(e._pos * px(e.floor_h))
    car = pygame.Rect(shaft.left + 6, car_bottom - car_h, shaft.w - 12, car_h - 4)
    pygame.draw.rect(s, (150, 120, 70), car, border_radius=4)
    pygame.draw.rect(s, (220, 190, 120), car, 2, border_radius=4)
    pygame.draw.line(s, (90, 70, 40), (car.centerx, car.top + 4), (car.centerx, car.bottom - 4), 2)
    pygame.draw.line(s, (90, 96, 106), (car.centerx, shaft.top), (car.centerx, car.top), 2)
    if e._moving():
        sign = -1 if e._up else 1
        cx, cy = car.centerx, car.centery
        pygame.draw.polygon(s, STAR, [(cx - 9, cy - 6 * sign), (cx + 9, cy - 6 * sign), (cx, cy + 8 * sign)])
    if e._overrun:
        self.text("UTANFÖR!", self.f.bold, BAD, car.center, "center")


Renderer.draw_elevator = draw_elevator
Renderer._fault_badge = _fault_badge
Renderer.draw_switch = draw_switch
Renderer.draw_traffic_light = draw_traffic_light
Renderer.draw_door = draw_door
Renderer.draw_obstacle = draw_obstacle
Renderer.draw_mixer = draw_mixer


DRAW_ORDER = [
    (TargetZone, Renderer.draw_zone),
    (Fence, Renderer.draw_fence),
    (Gate, Renderer.draw_gate),
    (Cabinet, Renderer.draw_cabinet),
    (Conveyor, Renderer.draw_conveyor),
    (BoxFeeder, Renderer.draw_feeder),
    (PhotoSensor, Renderer.draw_sensor),
    (ColorSensor, Renderer.draw_camera),
    (Pusher, Renderer.draw_pusher),
    (Bin, Renderer.draw_bin),
    (Carton, Renderer.draw_carton),
    (Pump, Renderer.draw_pipe),
    (Valve, Renderer.draw_valve_pipe),
    (Tank, Renderer.draw_tank),
    (Pump, Renderer.draw_pump),
    (Valve, Renderer.draw_valve),
    (LevelTransmitter, Renderer.draw_transmitter),
    (Press, Renderer.draw_press),
    (Display, Renderer.draw_display),
    (TrafficLight, Renderer.draw_traffic_light),
    (Door, Renderer.draw_door),
    (Elevator, Renderer.draw_elevator),
    (ObstacleSensor, Renderer.draw_obstacle),
    (Mixer, Renderer.draw_mixer),
    (Switch, Renderer.draw_switch),
    (Lamp, Renderer.draw_lamp),
    (Button, Renderer.draw_button),
    (Box, Renderer.draw_box),
]
