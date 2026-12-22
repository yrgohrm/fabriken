"""Nivåkartan: visar alla nivåer, per kurspass, med elevens stjärnor.

Öppnas med ``from fabriken import show_map; show_map()`` eller ``python -m fabriken``.
"""

import os

from . import __version__, progress
from .errors import safe_print
from .level import available_levels, load_level

COLS_W = 200
MIN_COLS = 8  # så många nivåer får alltid plats bredvid varandra
CARD_H = 52


def _collect():
    levels = []
    for level_id, path in available_levels().items():
        try:
            lv = load_level(level_id)
        except Exception:  # en trasig nivåfil ska inte stoppa kartan
            continue
        levels.append((lv, path))
    # I passets ordning (Level.order). Nivåer utan pass kommer sist och behåller sin ordning.
    levels.sort(key=lambda item: (1, 0, 0) if item[0].session is None else (0, item[0].session, item[0].order))
    return levels


def show_map():
    """Öppna nivåkartan."""
    import pygame

    from .render import (ACCENT, BAD, GOOD, MUTED, PANEL_BG, SOFT, STAR, TEXT, WINDOW_SIZE, Fonts,
                         draw_stars, text, wrap)

    levels = _collect()
    data = progress.load()
    sessions = {}
    for lv, path in levels:
        sessions.setdefault(lv.session, []).append((lv, path))
    order = sorted((k for k in sessions if k is not None)) + ([None] if None in sessions else [])
    next_id = next((lv.id for lv, _ in levels if lv.session is not None
                    and data.get(lv.id, {}).get("best_stars", 0) == 0), None)
    total = sum(min(3, data.get(lv.id, {}).get("best_stars", 0)) for lv, _ in levels if lv.session)
    max_total = 3 * sum(1 for lv, _ in levels if lv.session)

    if os.environ.get("FABRIKEN_HEADLESS") == "1":
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_caption("Fabriken – nivåkarta")
    screen = pygame.display.set_mode(WINDOW_SIZE)
    f = Fonts()
    clock = pygame.time.Clock()
    # En rad per kurspass, nivåerna bredvid varandra
    top, label_w, gap = 86, 76, 6
    row_h = min(CARD_H + 5, (WINDOW_SIZE[1] - top - 46) // max(1, len(order)))
    card_h = row_h - 5
    cols = max([MIN_COLS] + [len(row) for row in sessions.values()])
    card_w = min(COLS_W, (WINDOW_SIZE[0] - 60 - label_w - (cols - 1) * gap) // cols)
    cards = []
    rows = []
    for ri, sess in enumerate(order):
        y = top + ri * row_h
        rows.append((sess, y))
        for ci, (lv, path) in enumerate(sessions[sess]):
            rect = pygame.Rect(30 + label_w + ci * (card_w + gap), y, card_w, card_h)
            cards.append((rect, lv, path))
    shot = os.environ.get("FABRIKEN_SCREENSHOT")
    frames = 0
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for rect, lv, path in cards:
                    if rect.collidepoint(e.pos):
                        safe_print(f"Nivå {lv.id}: öppna filen uppgifter/{path.name} i Thonny och tryck F5.")
        mouse = pygame.mouse.get_pos()
        screen.fill((34, 37, 43))
        text(screen, f"FABRIKEN  v{__version__}", f.tiny, MUTED, (30, 22))
        text(screen, "Nivåkarta", f.title, TEXT, (30, 40))
        text(screen, f"{total} av {max_total}", f.title, STAR, (WINDOW_SIZE[0] - 30, 26), "topright")
        text(screen, "stjärnor", f.small, MUTED, (WINDOW_SIZE[0] - 30, 56), "topright")
        for sess, y in rows:
            title = f"PASS {sess}" if sess is not None else "ÖVRIGT"
            text(screen, title, f.bold, ACCENT, (30, y + card_h // 2), "midleft")
        hovered = None
        for rect, lv, path in cards:
            entry = data.get(lv.id, {})
            stars = entry.get("best_stars", 0)
            hover = rect.collidepoint(mouse)
            if hover:
                hovered = (lv, path)
            bg = (52, 57, 66) if hover else PANEL_BG
            pygame.draw.rect(screen, bg, rect, border_radius=8)
            edge = STAR if lv.id == next_id else (GOOD if stars else (60, 65, 74))
            pygame.draw.rect(screen, edge, rect, 2, border_radius=8)
            text(screen, lv.id, f.bold, ACCENT, (rect.x + 7, rect.y + 3))
            lines = wrap(lv.title, f.tiny, card_w - 12)[:2]
            for i, line in enumerate(reversed(lines)):
                text(screen, line, f.tiny, TEXT, (rect.x + 7, rect.bottom - 3 - 12 * i), "bottomleft")
            # "NÄSTA" och "påbörjad" visas bara när nivån saknar stjärnor, så de får stjärnornas plats
            started = entry.get("attempts") and not stars
            if lv.session is not None and lv.id != next_id and not started:
                draw_stars(screen, rect.right - 60, rect.y + 4, stars, r=8, gap=2)
            if lv.id == next_id:
                tag = pygame.Rect(0, 0, 50, 16)
                tag.topright = (rect.right - 6, rect.y + 4)
                pygame.draw.rect(screen, STAR, tag, border_radius=9)
                text(screen, "NÄSTA", f.tiny, (40, 30, 5), tag.center, "center")
            elif started:
                text(screen, "påbörjad", f.tiny, BAD, (rect.right - 6, rect.y + 5), "topright")
        footer = "Klicka på en nivå för att se vilken fil du ska öppna."
        if hovered:
            footer = f"{hovered[0].title}:  öppna  uppgifter/{hovered[1].name}  i Thonny och tryck F5."
        text(screen, footer, f.text, SOFT, (WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] - 24), "center")
        pygame.display.flip()
        clock.tick(30)
        frames += 1
        if shot and frames == 3:
            pygame.image.save(screen, shot)
            running = False
    pygame.quit()
