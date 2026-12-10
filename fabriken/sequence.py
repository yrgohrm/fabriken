"""Testsekvenser: en "operatör" som trycker på knappar vid bestämda tider, och kontroller av
vad som ska ha hänt. Används främst i scanlägets nivåer, där rätt svar beror på *när* något sker.

Exempel i en nivåfil::

    seq = level.add(TestSequence())

    def start_then_stop():
        seq.press(start_button, at=1.0)
        seq.check_during(1.5, 3.0, "Bandet går (även när knappen släppts)", lambda: conveyor.is_running)
        seq.press(stop_button, at=3.0)
        seq.check(3.5, "Bandet har stannat", lambda: not conveyor.is_running)

    level.scenario("Start och stopp", start_then_stop)

Nivån är klar när alla kontroller har klarats. En kontroll som inte stämmer gör att testfallet
misslyckas direkt, med en förklaring. Kontroller med ``optional=True`` räknas som extrauppgifter.
"""

from .components import Component

EPS = 1e-6
PENDING, ACTIVE, OK, FAIL = "pending", "active", "ok", "fail"


def fmt(t):
    """Tid som text med decimalkomma, t.ex. 1,5."""
    return f"{t:.1f}".replace(".", ",")


class Step:
    def __init__(self, kind, text, start, end=None, cond=None, action=None, optional=False, grace=0.0,
                 shown=True):
        self.kind = kind  # action / check / during / within / always
        self.text = text
        self.start = start
        self.end = end
        self.cond = cond
        self.action = action
        self.optional = optional
        self.grace = grace
        self.shown = shown
        self.status = PENDING
        self._bad_for = 0.0

    def when(self):
        """Tidsangivelse för panelen."""
        if self.kind == "always":
            return "Hela tiden"
        if self.kind == "within":
            return f"{fmt(self.start)}–{fmt(self.end)} s"
        if self.end is not None:
            return f"{fmt(self.start)}–{fmt(self.end)} s"
        return f"{fmt(self.start)} s"


class TestSequence(Component):
    kind = "Testsekvens"
    listed = False

    def __init__(self):
        super().__init__(None)
        self._steps = []
        self._failed = None  # felmeddelande när en (obligatorisk) kontroll inte stämde
        self._extras_ok = True
        self._end = 0.0

    # ------------------------------------------------------------ för nivåfiler
    def press(self, button, at, hold=0.3):
        """Operatören trycker på en knapp och släpper den efter ``hold`` sekunder."""
        self._add(Step("action", f"Operatören trycker på {button.name}", at,
                       action=lambda: button._set_pressed(True)))
        self._add(Step("action", "", at + hold, action=lambda: button._set_pressed(False), shown=False))

    def hold(self, button, start, end):
        """Operatören håller in en knapp från ``start`` till ``end``."""
        self._add(Step("action", f"Operatören håller in {button.name}", start, end=end,
                       action=lambda: button._set_pressed(True)))
        self._add(Step("action", "", end, action=lambda: button._set_pressed(False), shown=False))

    def do(self, at, text, action, shown=True):
        """Gör något vid en viss tid, t.ex. öppnar en grind. ``text`` visas i panelen."""
        self._add(Step("action", text, at, action=action, shown=shown))

    def check(self, at, text, cond, optional=False):
        """``cond()`` måste vara sant vid tiden ``at``."""
        self._add(Step("check", text, at, cond=cond, optional=optional))

    def check_during(self, start, end, text, cond, optional=False):
        """``cond()`` måste vara sant hela tiden mellan ``start`` och ``end``."""
        self._add(Step("during", text, start, end=end, cond=cond, optional=optional))

    def check_within(self, start, end, text, cond, optional=False):
        """``cond()`` måste bli sant någon gång mellan ``start`` och ``end``."""
        self._add(Step("within", text, start, end=end, cond=cond, optional=optional))

    def always(self, text, cond, start=0.0, end=None, grace=0.0, optional=False):
        """``cond()`` måste vara sant hela testet (från ``start``). Får vara falskt högst ``grace`` sekunder
        i sträck. ``cond`` kan returnera en text i stället för False – då visas texten som förklaring."""
        self._add(Step("always", text, start, end=end, cond=cond, optional=optional, grace=grace))

    def end_at(self, t):
        """Testet pågår minst till tiden ``t`` (annars till sista händelsen)."""
        self._end = max(self._end, t)

    # ------------------------------------------------------------ för simuleringen och panelen
    def _add(self, step):
        self._steps.append(step)
        self._steps.sort(key=lambda s: (s.kind != "always", s.start))
        self._end = max(self._end, step.end if step.end is not None else step.start)

    def steps(self):
        return [s for s in self._steps if s.shown]

    def has_extras(self):
        return any(s.optional for s in self._steps)

    def passed(self):
        return (self._failed is None and self._now() >= self._end - EPS
                and all(s.status == OK for s in self._steps if not s.optional))

    def extras_ok(self):
        return self._extras_ok and all(s.status == OK for s in self._steps if s.optional)

    def unmet(self):
        return [s.text for s in self._steps if s.shown and not s.optional and s.status != OK]

    def _fail(self, step, message):
        step.status = FAIL
        if step.optional:
            self._extras_ok = False
        elif self._failed is None:
            self._failed = message

    def update(self, dt):
        t = self._now()
        for s in self._steps:
            if s.status in (OK, FAIL) or t < s.start - EPS:
                continue
            if s.kind == "action":
                s.action()
                s.status = OK
                continue
            result = _evaluate(s.cond)
            good = result is True
            if s.kind == "check":
                if good:
                    s.status = OK
                else:
                    self._fail(s, f"Vid {fmt(s.start)} s: {s.text} – det stämde inte.")
            elif s.kind == "during":
                s.status = ACTIVE
                if not good:
                    self._fail(s, f"{s.text} – det slutade stämma vid {fmt(t)} s.")
                elif t >= s.end - EPS:
                    s.status = OK
            elif s.kind == "within":
                s.status = ACTIVE
                if good:
                    s.status = OK
                elif t >= s.end - EPS:
                    self._fail(s, f"{s.text} – det hände inte före {fmt(s.end)} s.")
            elif s.kind == "always":
                end = s.end if s.end is not None else self._end
                s.status = ACTIVE
                if good:
                    s._bad_for = 0.0
                else:
                    s._bad_for += dt
                    if s._bad_for > s.grace + EPS:
                        why = result if isinstance(result, str) else s.text + " – det stämde inte"
                        self._fail(s, f"Vid {fmt(t)} s: {why}")
                        continue
                if t >= end - EPS:
                    s.status = OK


def _evaluate(cond):
    try:
        result = cond()
    except Exception:  # ett fel i nivåfilens kontroll räknas som "stämmer inte"
        return False
    if isinstance(result, str):
        return result
    return bool(result)
