"""Felmeddelanden på svenska."""


class FabrikenFel(Exception):
    """Fel som beror på hur Fabriken används. Meddelandet är skrivet för eleven."""


def safe_print(text):
    """Skriv ut text även om konsolen inte klarar alla tecken."""
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"), flush=True)
