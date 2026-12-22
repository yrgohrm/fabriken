"""Fönstret på skärmen. Krymper när skärmen är för liten, t.ex. på en laptop med 150 % skalning.

Fabriken ritar alltid på en yta (``canvas``) i full storlek. Får fönstret plats är ytan själva fönstret.
Annars krymps bilden när den visas, och musens läge räknas om åt andra hållet.
"""

import os
import sys

FRAME = (16, 39)  # fönsterramens bredd och höjd (med namnlisten)
TITLE = 31        # namnlistens höjd ovanför bilden
SNAP = 0.985      # saknas bara några pixlar behålls full storlek, eftersom krympt text blir suddig


def fit(size, area):
    """Skalan (högst 1) som gör att ett fönster med innehållet ``size`` får plats på ytan ``area``."""
    scale = min((area[0] - FRAME[0]) / size[0], (area[1] - FRAME[1]) / size[1])
    return 1.0 if scale >= SNAP else max(scale, 0.3)


def _work_area():
    """Skärmen utan aktivitetsfältet: (x, y, bredd, höjd). None om det inte går att ta reda på."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    rect = wintypes.RECT()
    if not ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(rect), 0):  # SPI_GETWORKAREA
        return None
    return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top


class Window:
    def __init__(self, size, area=None):
        """Öppna fönstret. ``pygame.init()`` ska redan vara anropad."""
        import pygame

        self._pygame = pygame
        if area is None and pygame.display.get_driver() != "dummy":
            area = _work_area()
        self.scale = 1.0
        if area is not None:
            x, y, w, h = area
            self.scale = fit(size, (w, h))
            shown = [round(v * self.scale) for v in size]
            left = x + max(0, (w - shown[0]) // 2)
            top = y + TITLE + max(0, (h - shown[1] - FRAME[1]) // 2)  # namnlisten ska alltid synas
            os.environ["SDL_VIDEO_WINDOW_POS"] = f"{left},{top}"
        if self.scale == 1.0:
            self.canvas = self._screen = pygame.display.set_mode(size)
        else:
            self._screen = pygame.display.set_mode(shown)
            self.canvas = pygame.Surface(size).convert()

    def flip(self):
        if self.canvas is not self._screen:
            self._pygame.transform.smoothscale(self.canvas, self._screen.get_size(), self._screen)
        self._pygame.display.flip()

    def to_canvas(self, pos):
        """Räkna om ett läge i fönstret till ett läge på ritytan."""
        return pos if self.scale == 1.0 else (int(pos[0] / self.scale), int(pos[1] / self.scale))

    def mouse(self):
        return self.to_canvas(self._pygame.mouse.get_pos())
