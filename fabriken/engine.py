"""Simuleringen: tid, uppdatering av komponenter, mål och väntan.

Simuleringen vet ingenting om grafik. Den körs i fönstrets tråd (se ``app.py``),
medan elevens program körs i huvudtråden och anropar komponenterna.
"""

import threading
from time import sleep as _sleep  # originalet, även om time.sleep byts ut i testläget

from .errors import safe_print
from .sequence import TestSequence

RUNNING, COMPLETED, FAILED = "running", "completed", "failed"


class _Waiter:
    def __init__(self, predicate):
        self.predicate = predicate
        self.event = threading.Event()


class Simulation:
    STEP = 1 / 120  # simuleringens tidssteg i sekunder

    def __init__(self, level, scenario_index=0, quiet=False):
        self.level = level
        self.scenarios = level.all_scenarios()
        self.scenario_index = scenario_index % len(self.scenarios)
        self.scenario = self.scenarios[self.scenario_index]
        self.quiet = quiet  # inga utskrifter (används i snabbtestet)
        self.time = 0.0
        self.state = RUNNING
        self.message = ""
        self.extras_met = False
        self.closed = False
        self.sim_thread = None  # sätts av fönstret
        self.student_blocked = False  # True medan elevens program väntar i wait() o.d.
        self.student_waits = threading.Event()  # signalerar till snabbtestet att programmet börjat vänta
        self.student_error = None
        self.test_results = None  # snabbtestets resultat (visas i panelen)
        self.record = None  # rekord från snabbtestet (se Level.score)
        self.stars = None
        self.hints = []  # tips som visas i panelen
        self.trigger = None  # varför programmet körts om, t.ex. "gate ändrades …" (se rerun.py)
        self.plc = None  # sätts av run_plc() i scanläget
        self.sequence = next((c for c in level.components if isinstance(c, TestSequence)), None)
        self._polls = 0  # hur många gånger programmet läst eller styrt något sedan senaste väntan
        self.busy_loop = False  # True om programmet har en loop utan wait()
        self._hold = 0.0
        self._waiters = []
        self._lock = threading.Lock()
        if self.scenario.setup is not None:
            self.scenario.setup()
        for c in level.components:
            c._sim = self
            c._frozen = True

    def _print(self, text):
        if not self.quiet:
            safe_print(text)

    # ------------------------------------------------------------ tid
    def advance(self, dt):
        """Kör simuleringen dt sekunder framåt i små steg.

        Avbryter i förtid (och returnerar True) om elevens program väntar på något som just hände,
        så att programmet hinner reagera innan simuleringen går vidare."""
        remaining = dt
        while remaining > 1e-9:
            step = min(self.STEP, remaining)
            self.step(step)
            remaining -= step
            if self._wake_waiters():
                return True
        return False

    def step(self, dt):
        for c in self.level.components:
            c.update(dt)
        self.time += dt
        if self.plc is not None:
            self.plc.tick(dt)
        self._evaluate(dt)

    def _plc_failed(self, message):
        if self.state == RUNNING:
            self.state = FAILED
            self.message = message
            self._print(f"\n❌ {message}")

    # ------------------------------------------------------------ mål
    def _evaluate(self, dt):
        if self.state != RUNNING:
            return
        for rule in self.level.fail_rules:
            if _safe_check(rule.check):
                self.state = FAILED
                self.message = rule.text
                self._print(f"\n❌ Misslyckades: {rule.text}")
                return
        seq = self.sequence
        if seq is not None and seq._failed:
            self.state = FAILED
            self.message = seq._failed
            self._print(f"\n❌ Misslyckades: {seq._failed}")
            return
        required_met = seq is None or seq.passed()
        for goal in self.level.goals:
            goal.met = _safe_check(goal.check)
            if not goal.optional and not goal.met:
                required_met = False
        if not self.level.goals and seq is None:
            return
        self._hold = self._hold + dt if required_met else 0.0
        if self._hold >= self.level.hold_time:
            self.state = COMPLETED
            self.message = "Alla mål är uppfyllda!"
            self.extras_met = (all(g.met for g in self.level.goals if g.optional)
                               and (seq is None or seq.extras_ok()))
            self._print("\n✅ Alla mål är uppfyllda i fönstret!")

    def result(self):
        """Resultatet av en körning, som skickas från snabbtestet."""
        score = None
        sd = self.level.score_def
        if sd is not None and sd["scenario"] == self.scenario_index and self.state == COMPLETED:
            try:
                value = sd["value"]()
                score = None if value is None else round(float(value), 2)
            except Exception:  # noqa: BLE001 - ett trasigt rekord får inte fälla nivån
                score = None
        return {
            "score": score,
            "scenario": self.scenario_index,
            "state": self.state,
            "message": self.message,
            "extras_met": self.extras_met,
            "time": round(self.time, 2),
            "unmet": [g.text for g in self.level.goals if not g.optional and not g.met]
            + (self.sequence.unmet() if self.sequence is not None else []),
            "has_extras": any(g.optional for g in self.level.goals)
            or (self.sequence is not None and self.sequence.has_extras()),
            "error": self.student_error,
            "busy_loop": self.busy_loop,
        }

    # ------------------------------------------------------------ väntan (anropas från elevens tråd)
    def check_alive(self):
        if threading.current_thread() is self.sim_thread:
            return
        if self.closed:
            raise SystemExit("Fabriksfönstret stängdes – programmet avslutas.")
        self._polls += 1
        if self._polls > 1000:
            self.busy_loop = True
        _sleep(0)  # låt fönstret hinna rita även om eleven har en snabb loop

    def wait_until(self, predicate, timeout=None):
        """Blockera tills predicate() är sann. Returnerar False om timeout (simulerade sekunder) gick ut."""
        self.check_alive()
        if predicate():
            return True
        deadline = None if timeout is None else self.time + timeout
        if deadline is None:
            cond = predicate
        else:
            cond = lambda: predicate() or self.time >= deadline  # noqa: E731
        waiter = _Waiter(cond)
        with self._lock:
            self._waiters.append(waiter)
        self._polls = 0
        self.student_blocked = True
        self.student_waits.set()
        try:
            while not waiter.event.wait(0.05):
                self.check_alive()
        finally:
            self.student_blocked = False
            with self._lock:
                if waiter in self._waiters:
                    self._waiters.remove(waiter)
        self.check_alive()
        return predicate()

    def wait(self, seconds):
        target = self.time + seconds
        self.wait_until(lambda: self.time >= target - 1e-9)

    def _wake_waiters(self):
        woke = False
        with self._lock:
            for w in list(self._waiters):
                if _safe_check(w.predicate):
                    self.student_blocked = False
                    self.student_waits.clear()
                    w.event.set()
                    self._waiters.remove(w)
                    woke = True
        return woke

    def close(self):
        self.closed = True
        with self._lock:
            for w in self._waiters:
                w.event.set()
            self._waiters.clear()


def _safe_check(check):
    try:
        return bool(check())
    except Exception:  # ett fel i en nivåfils kontroll ska inte krascha fönstret
        return False
