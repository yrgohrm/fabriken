"""Nivåer: hur en nivå beskrivs, och hur nivåfiler hittas och laddas.

En nivåfil är en vanlig Python-fil som skapar en variabel som heter ``level``::

    from fabriken.level import Level
    from fabriken.components import Lamp

    level = Level(id="0-1", title="Tänd lampan", description="...")
    lamp = level.add(Lamp("green_lamp", x=8, y=7, color="green"))
    level.goal("Den gröna lampan lyser", lambda: lamp.is_on)

Filen ska heta ``<id>_<namn>.py``, t.ex. ``0-1_tand_lampan.py``.
"""

import os
import runpy
import sys
from pathlib import Path

from .errors import FabrikenFel

GRID_W = 18
GRID_H = 16


class Goal:
    def __init__(self, text, check, optional=False):
        self.text = text
        self.check = check
        self.optional = optional
        self.met = False


class Scenario:
    """Ett testfall. ``setup`` anropas innan nivån startar och kan t.ex. ändra tankens nivå.
    ``stars=2`` betyder att testfallet är ett kantfall som krävs för den andra stjärnan."""

    def __init__(self, name, setup=None, stars=1):
        self.name = name
        self.setup = setup
        self.stars = stars


class FailRule:
    def __init__(self, text, check):
        self.text = text
        self.check = check


class Level:
    """Beskriver en nivå: komponenter, mål och vad som räknas som misslyckande."""

    def __init__(self, id, title, description="", mode="script", hold_time=1.5, session=None,
                 time_limit=60, order=None):
        self.id = id
        self.title = title
        self.description = description
        self.mode = mode
        # Vilket kurspass nivån hör till (för nivåkartan). Gissas från id om det inte anges.
        self.session = session if session is not None else _session_from_id(id)
        # Var i passet nivån visas på nivåkartan. Vanligtvis samma som numret efter strecket, men en lätt
        # nivå med högt nummer kan flyttas fram: order=1.5 hamnar mellan nivå 1 och 2.
        self.order = order if order is not None else _order_from_id(id)
        # Längsta tid (simulerade sekunder) ett testfall får ta i snabbtestet.
        self.time_limit = time_limit
        self.scenarios = []
        self.hints = []
        # Hur länge (sekunder) alla mål måste vara uppfyllda i sträck för att nivån ska vara klar.
        self.hold_time = hold_time
        self.components = []
        self.goals = []
        self.fail_rules = []
        self.custom_signals = []  # (namn, "in"/"out", analog, funktion) – egna signaler i scanläget
        self.score_def = None  # rekord/topplista, se score()
        self.on_rerun = None  # se rerun_on_click()

    def io_input(self, name, read, number=False):
        """(Scanläge) En egen ingång ``io.<name>``. ``read()`` returnerar värdet, t.ex. tankens nivå."""
        self.custom_signals.append((name, "in", number, read))

    def io_output(self, name, write, number=False):
        """(Scanläge) En egen utgång ``io.<name>``. ``write(värde)`` anropas efter varje scan."""
        self.custom_signals.append((name, "out", number, write))

    def add(self, component):
        """Lägg till en komponent. Returnerar komponenten så att den kan sparas i en variabel."""
        for c in self.components:
            if c.name and c.name == component.name:
                raise FabrikenFel(f"Nivån har redan en komponent som heter '{component.name}'.")
        self.components.append(component)
        return component

    def goal(self, text, check, optional=False):
        """Ett mål. ``check`` är en funktion utan parametrar som returnerar True när målet är uppfyllt.
        Valfria mål (optional=True) visas som "Extra" och krävs inte för att klara nivån."""
        self.goals.append(Goal(text, check, optional))

    def scenario(self, name, setup=None, stars=1):
        """Lägg till ett testfall. Alla testfall körs i snabbtestet; elevens kod måste klara alla."""
        self.scenarios.append(Scenario(name, setup, stars))

    def score(self, name, unit, value, scenario=0, lower_is_better=True):
        """Ett rekord att tävla om, t.ex. tid. ``value()`` läses av när testfallet ``scenario``
        (nummer eller namn) är klart. Eleven ser sitt rekord efter snabbtestet, och läraren kan visa en
        topplista med klassöversikten. Rekord räknas bara när nivån är klar (minst en stjärna)."""
        names = [sc.name for sc in self.all_scenarios()]
        if isinstance(scenario, str):
            if scenario not in names:
                raise FabrikenFel(f"score(): det finns inget testfall som heter {scenario!r}.")
            scenario = names.index(scenario)
        self.score_def = {"name": name, "unit": unit, "value": value, "scenario": scenario,
                          "lower_is_better": lower_is_better}

    def rerun_on_click(self, update):
        """Kör elevens program igen när någon klickar på en knapp, grind eller liknande i fönstret.

        För nivåer där programmet körs en gång uppifrån och ner och bara läser av givarna en gång.
        Testfallet börjar om, men med de lägen man klickat fram. ``update()`` anropas då och ska räkna ut
        vad som är rätt svar i det nya läget. Se 3-1_grindvakten.py."""
        self.on_rerun = update

    def hint(self, text):
        """Ett tips. Tipsen visas ett i taget efter misslyckade försök."""
        self.hints.append(text)

    def all_scenarios(self):
        return self.scenarios or [Scenario("Standard")]

    def fail_if(self, text, check):
        """Nivån misslyckas direkt om ``check()`` blir True."""
        self.fail_rules.append(FailRule(text, check))

    def component(self, name):
        for c in self.components:
            if c.name == name:
                return c
        return None

    @property
    def full_name(self):
        return f"{self.id} {self.title}"


def _session_from_id(level_id):
    first = level_id.split("-")[0]
    if first.isdigit():
        return max(1, int(first))
    return None


def _order_from_id(level_id):
    last = level_id.split("-")[-1]
    return int(last) if last.isdigit() else 0


def compute_stars(level, results):
    """Räkna ut stjärnor (0–3) från snabbtestets resultat (en dict per testfall, i samma ordning).

    ⭐   alla vanliga testfall klaras
    ⭐⭐  även kantfallen (testfall med stars=2) klaras – finns inga kantfall ges stjärnan direkt
    ⭐⭐⭐ även extrauppgifterna (valfria mål) klaras i alla testfall – finns inga ges stjärnan direkt
    """
    scenarios = level.all_scenarios()
    pairs = list(zip(scenarios, results))
    if not all(r.get("state") == "completed" for sc, r in pairs if sc.stars <= 1):
        return 0
    if not all(r.get("state") == "completed" for sc, r in pairs if sc.stars == 2):
        return 1
    has_extras = any(g.optional for g in level.goals) or any(r.get("has_extras") for r in results)
    if has_extras and not all(r.get("extras_met") for r in results):
        return 2
    return 3


# ---------------------------------------------------------------- hitta nivåer

def level_dirs():
    """Mappar där nivåfiler letas efter, i prioritetsordning.

    1. Mappen i miljövariabeln FABRIKEN_NIVAER (om den finns)
    2. En mapp ``nivaer`` bredvid elevens/lärarens program
    3. Nivåerna som följer med Fabriken
    """
    dirs = []
    env = os.environ.get("FABRIKEN_NIVAER")
    if env:
        dirs.append(Path(env))
    if sys.argv and sys.argv[0]:
        dirs.append(Path(sys.argv[0]).resolve().parent / "nivaer")
    dirs.append(Path(__file__).parent / "levels")
    return [d for d in dirs if d.is_dir()]


def _level_id_from_file(path):
    return path.stem.split("_", 1)[0]


def available_levels():
    """Alla nivåer som hittas: {id: sökväg}. Tidigare mappar vinner över senare."""
    found = {}
    for d in reversed(level_dirs()):
        for p in sorted(d.glob("*.py")):
            if p.name.startswith("_"):
                continue
            found[_level_id_from_file(p)] = p
    return dict(sorted(found.items(), key=lambda kv: _sort_key(kv[0])))


def _sort_key(level_id):
    parts = []
    for part in level_id.split("-"):
        parts.append((0, int(part), "") if part.isdigit() else (1, 0, part))
    return parts


def load_level(name, levels=None):
    """Ladda en nivå. ``name`` kan vara t.ex. ``"0-1"`` eller ``"0-1 Tänd lampan"``."""
    if not isinstance(name, str) or not name.strip():
        raise FabrikenFel('start_level() vill ha nivåns nummer som text, t.ex. start_level("0-1").')
    level_id = name.strip().split()[0]
    levels = levels if levels is not None else available_levels()
    if level_id not in levels:
        names = ", ".join(levels) or "(inga)"
        raise FabrikenFel(f'Hittar ingen nivå som heter "{level_id}". Nivåer som finns: {names}')
    path = levels[level_id]
    namespace = runpy.run_path(str(path), run_name="fabriken_level")
    level = namespace.get("level")
    if not isinstance(level, Level):
        raise FabrikenFel(f"Nivåfilen {path.name} skapar ingen variabel 'level' med en Level.")
    return level
