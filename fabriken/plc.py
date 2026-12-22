"""Scanläget: eleven skriver en funktion ``scan(io, mem)`` som anropas var 50:e millisekund,
precis som OB1 i en PLC.

Varje scan:  1. ingångarna läses in i processavbilden (``io``)
             2. elevens ``scan(io, mem)`` körs
             3. utgångarna skrivs ut till fabriken

``io``  = in- och utgångar (processavbilden I/Q). Namnen kommer från nivåns komponenter.
``mem`` = elevens eget minne som finns kvar mellan scanningarna (som M-minnet). Allt i ``mem``
          är ``False`` tills eleven ger det ett värde – precis som i en PLC där minnet nollställs.

Elevens funktion körs i huvudtråden (så att Thonnys debugger fungerar), medan simuleringen
körs i fönstrets tråd. Tar en scan för lång tid (t.ex. en while-loop som aldrig tar slut) går
PLC:n i STOPP, precis som när cykeltidsövervakningen löser ut i en riktig PLC.
"""

import sys
import threading
import traceback

from .components import (
    Button, Conveyor, Display, Gate, Lamp, LevelTransmitter, PhotoSensor, Press, Pump, Pusher, Valve,
)
from .errors import FabrikenFel

SCAN_TIME = 0.05  # sekunder mellan scanningarna
WATCHDOG = 1.0  # sekunder verklig tid som en scan får ta


class Signal:
    """En in- eller utgång i processavbilden."""

    def __init__(self, name, direction, number=False, read=None, write=None):
        self.name = name
        self.direction = direction  # "in" eller "out"
        self.number = number  # True = analog (tal), False = digital (True/False)
        self.read = read
        self.write = write
        self.address = ""
        self.value = 0 if number else False


def _set_pusher(p, value):
    if value and p._t is None:
        p._t = 0.0
        p._grabbed = False


def _display_value(v):
    return int(v) if isinstance(v, bool) else v


def auto_signals(level):
    """Skapa in- och utgångar för nivåns komponenter (efter deras namn)."""
    signals = []
    for c in level.components:
        if not c.name or not c.listed:
            continue
        if hasattr(type(c), "_plc_signals"):  # komponenter med flera signaler (t.ex. en port)
            for name, direction, number, fn in c._plc_signals():
                signals.append(Signal(name, direction, number, read=fn if direction == "in" else None,
                                      write=fn if direction == "out" else None))
        elif isinstance(c, Button):
            signals.append(Signal(c.name, "in", read=lambda c=c: c._pressed))
        elif isinstance(c, PhotoSensor):
            signals.append(Signal(c.name, "in", read=lambda c=c: c._sees_box()))
        elif isinstance(c, Gate):
            signals.append(Signal(c.name, "in", read=lambda c=c: c._closed))
        elif isinstance(c, LevelTransmitter):
            signals.append(Signal(c.name, "in", True, read=lambda c=c: c._ma()))
        elif isinstance(c, Lamp):
            signals.append(Signal(c.name, "out", write=lambda v, c=c: c.on() if v else c.off()))
        elif isinstance(c, (Conveyor, Pump)):
            signals.append(Signal(c.name, "out", write=lambda v, c=c: c.start() if v else c.stop()))
        elif isinstance(c, Valve):
            signals.append(Signal(c.name, "out", write=lambda v, c=c: c.open() if v else c.close()))
        elif isinstance(c, Press):
            signals.append(Signal(c.name, "out", write=lambda v, c=c: c.start() if v and c._t is None else None))
        elif isinstance(c, Pusher):
            signals.append(Signal(c.name, "out", write=lambda v, c=c: _set_pusher(c, v)))
        elif isinstance(c, Display):
            signals.append(Signal(c.name, "out", True, write=lambda v, c=c: c.show(_display_value(v))))
    return signals


def assign_addresses(signals):
    """Ge signalerna adresser som i en Siemens-PLC: I0.0, Q0.0, IW64, QW80 …"""
    bits = {"in": 0, "out": 0}
    words = {"in": 64, "out": 80}
    for s in signals:
        prefix = "I" if s.direction == "in" else "Q"
        if s.number:
            s.address = f"{prefix}W{words[s.direction]}"
            words[s.direction] += 2
        else:
            n = bits[s.direction]
            s.address = f"{prefix}{n // 8}.{n % 8}"
            bits[s.direction] += 1


# =====================================================================  io och mem

class IO:
    """Processavbilden. Ingångar läses (``io.start_button``), utgångar skrivs (``io.conveyor = True``)."""

    def __init__(self, plc):
        object.__setattr__(self, "_plc", plc)

    def _signal(self, name):
        s = self._plc.by_name.get(name)
        if s is None:
            raise AttributeError(
                f"Det finns ingen signal som heter io.{name}. "
                f"Ingångar: {self._plc.names('in')}. Utgångar: {self._plc.names('out')}."
            )
        return s

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return self._signal(name).value

    @property
    def time(self):
        """Tiden i sekunder sedan nivån startade (för timers)."""
        return round(self._plc.sim.time, 3)

    def __setattr__(self, name, value):
        if name == "time":
            raise FabrikenFel("io.time är tiden sedan start. Den går inte att ändra – spara den i mem i stället.")
        if name.startswith("_"):
            raise FabrikenFel(f"Det finns ingen utgång som heter io.{name}.")
        s = self._plc.by_name.get(name)
        if s is None:
            raise FabrikenFel(f"Det finns ingen utgång som heter io.{name}. Utgångar: {self._plc.names('out')}.")
        if s.direction == "in":
            raise FabrikenFel(
                f"io.{name} är en ingång ({s.address}). Ingångar kommer från fabriken och kan bara läsas. "
                f"Utgångar: {self._plc.names('out')}."
            )
        if s.number:
            if isinstance(value, bool):
                value = int(value)
            if not isinstance(value, (int, float)):
                raise FabrikenFel(f"io.{name} är en analog utgång ({s.address}) och vill ha ett tal. Du gav {value!r}.")
        else:
            if isinstance(value, str) or value not in (True, False):
                raise FabrikenFel(
                    f"io.{name} är en digital utgång ({s.address}) och vill ha True eller False. Du gav {value!r}."
                )
            value = bool(value)
        s.value = value

    def __dir__(self):
        return [s.name for s in self._plc.signals] + ["time"]

    def __repr__(self):
        return "<io: " + ", ".join(f"{s.name}={s.value!r}" for s in self._plc.signals) + ">"


class Memory:
    """Elevens minne. Allt som inte fått något värde är False (som nollställt M-minne)."""

    def __init__(self):
        object.__setattr__(self, "_values", {})

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return self._values.setdefault(name, False)

    def __setattr__(self, name, value):
        if name.startswith("_"):
            raise FabrikenFel("Namn i mem får inte börja med _.")
        self._values[name] = value

    def __dir__(self):
        return list(self._values)

    def __repr__(self):
        return "<mem: " + ", ".join(f"{k}={v!r}" for k, v in self._values.items()) + ">"


# =====================================================================  PLC:n

class Plc:
    def __init__(self, sim, scan, watchdog=WATCHDOG):
        self.sim = sim
        self.scan = scan
        level = sim.level
        inputs = [s for s in auto_signals(level) if s.direction == "in"]
        outputs = [s for s in auto_signals(level) if s.direction == "out"]
        for name, direction, number, fn in level.custom_signals:
            sig = Signal(name, direction, number, read=fn if direction == "in" else None,
                         write=fn if direction == "out" else None)
            (inputs if direction == "in" else outputs).append(sig)
        self.signals = inputs + outputs
        assign_addresses(self.signals)
        self.by_name = {s.name: s for s in self.signals}
        self.io = IO(self)
        self.mem = Memory()
        self.watchdog = watchdog
        self.scan_count = 0
        self.stopped = False
        self.stop_reason = ""
        self.stuck = False  # elevens scan blev aldrig klar
        self._t = SCAN_TIME  # första scanningen sker direkt
        self._request = threading.Event()
        self._done = threading.Event()
        self._error = None

    def names(self, direction):
        return ", ".join(s.name for s in self.signals if s.direction == direction) or "(inga)"

    # ------------------------------------------------------------ i simuleringens tråd
    def tick(self, dt):
        self._t += dt
        if self._t >= SCAN_TIME - 1e-9:
            self._t -= SCAN_TIME
            self.cycle()

    def cycle(self):
        if self.stopped:
            return
        for s in self.signals:
            if s.direction == "in":
                try:
                    s.value = s.read()
                except Exception:
                    pass
        self._error = None
        self._done.clear()
        self._request.set()
        if not self._done.wait(self.watchdog):
            self.stuck = True
            self._stop(
                "Cykeltiden överskreds! scan() blev inte klar. Har du en while-loop i scan()? "
                "En scan får aldrig vänta – nästa scan kommer ändå om 50 ms.",
                error=False,
            )
            return
        if self._error is not None:
            self._stop(f"Fel i scan(): {self._error}", error=True)
            return
        self.scan_count += 1
        for s in self.signals:
            if s.direction == "out":
                s.write(s.value)

    def _stop(self, reason, error):
        self.stopped = True
        self.stop_reason = reason
        for s in self.signals:  # en PLC i STOPP slår av alla utgångar
            if s.direction == "out":
                s.value = 0 if s.number else False
                try:
                    s.write(s.value)
                except Exception:
                    pass
        sim = self.sim
        if error:
            sim.student_error = self._error
        sim._plc_failed("PLC:n gick i STOPP. " + reason)

    # ------------------------------------------------------------ i huvudtråden
    def serve(self):
        """Kör elevens scan varje gång simuleringen ber om det, tills fönstret stängs."""
        while not self.sim.closed:
            if not self._request.wait(0.05):
                continue
            self._request.clear()
            try:
                self.scan(self.io, self.mem)
            except FabrikenFel as e:
                self._error = str(e)
                if not self.sim.quiet:
                    traceback.print_exception(type(e), e, e.__traceback__.tb_next, file=sys.stderr)
            except Exception as e:  # noqa: BLE001 - visas för eleven
                self._error = f"{type(e).__name__}: {e}"
                if not self.sim.quiet:
                    traceback.print_exception(type(e), e, e.__traceback__.tb_next, file=sys.stderr)
            finally:
                self._done.set()


def check_scan_function(scan):
    import inspect

    if not callable(scan):
        raise FabrikenFel("run_plc() vill ha din scan-funktion, t.ex. run_plc(\"P-1\", scan) – utan parenteser efter scan.")
    try:
        params = inspect.signature(scan).parameters
    except (TypeError, ValueError):
        return
    if len(params) != 2:
        raise FabrikenFel("Scan-funktionen ska ha två parametrar: def scan(io, mem):")
