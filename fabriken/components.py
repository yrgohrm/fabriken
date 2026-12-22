"""Komponenterna i fabriken: lampor, knappar, transportband, givare, tankar …

Komponenterna innehåller bara logik. Hur de ritas finns i ``render.py``.

Konvention: allt som börjar med ``_`` är internt. Allt annat är det eleven får använda.
Rutnätskoordinater (x, y) räknas i rutor från övre vänstra hörnet.
"""

from .errors import FabrikenFel

# Riktningar för transportband: (dx, dy)
DIRECTIONS = {"right": (1, 0), "left": (-1, 0), "down": (0, 1), "up": (0, -1)}


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class Component:
    """Basklass. ``kind`` är komponenttypens namn på svenska (visas i panelen)."""

    kind = "Komponent"
    listed = True  # Visas i listan "Komponenter i koden"
    _commands = ()

    def __init__(self, name=None, x=0, y=0, label=None):
        if name is not None and not (isinstance(name, str) and name.isidentifier()):
            raise FabrikenFel(f"Komponentnamnet {name!r} går inte att använda i Python-kod.")
        self.name = name
        self.x = x
        self.y = y
        self.label = label
        self._sim = None

    # ----- skydd mot vanliga nybörjarmisstag -----
    def __setattr__(self, attr, value):
        if attr.startswith("_") or not self.__dict__.get("_frozen", False):
            object.__setattr__(self, attr, value)
            return
        if isinstance(getattr(type(self), attr, None), property):
            object.__setattr__(self, attr, value)  # går via propertyns setter
            return
        raise FabrikenFel(
            f"Du kan inte ändra {self.name}.{attr}. "
            f"Det här kan du använda: {', '.join(self._commands)}"
        )

    def __getattr__(self, attr):
        if attr.startswith("_"):
            raise AttributeError(attr)
        name = self.__dict__.get("name", "?")
        commands = ", ".join(type(self)._commands) or "(inget)"
        raise AttributeError(
            f"{self.kind} '{name}' har inget som heter '{attr}'. Det här finns: {commands}"
        )

    def _read_only(self, attr, hint):
        raise FabrikenFel(f"Du kan inte sätta {self.name}.{attr} direkt. {hint}")

    # ----- koppling till simuleringen -----
    def _alive(self):
        if self._sim is not None:
            self._sim.check_alive()

    def _now(self):
        return self._sim.time if self._sim is not None else 0.0

    def _wait_until(self, predicate, timeout=None):
        if self._sim is None:
            raise FabrikenFel("Nivån är inte startad. Börja med level = start_level(\"...\").")
        return self._sim.wait_until(predicate, timeout)

    def update(self, dt):
        """Anropas av simuleringen varje tidssteg."""

    def tiles(self):
        """Rutor som komponenten täcker (för musklick m.m.): (x, y, bredd, höjd)."""
        return (self.x, self.y, 1, 1)


# =====================================================================  Lampa

class Lamp(Component):
    kind = "Lampa"
    _commands = ("on()", "off()", "is_on")
    COLORS = ("green", "red", "yellow", "orange", "blue", "white")

    def __init__(self, name, x, y, color="green", label=None, on=False):
        super().__init__(name, x, y, label)
        if color not in self.COLORS:
            raise FabrikenFel(f"Okänd lampfärg {color!r}. Välj bland: {', '.join(self.COLORS)}")
        self.color = color
        self._on = bool(on)
        self._on_since = 0.0 if on else None
        self._periods = []  # Längd (s) på varje avslutad period då lampan lyst

    def on(self):
        """Tänd lampan."""
        self._alive()
        if not self._on:
            self._on = True
            self._on_since = self._now()

    def off(self):
        """Släck lampan."""
        self._alive()
        if self._on:
            self._on = False
            self._periods.append(self._now() - self._on_since)

    @property
    def is_on(self):
        """True om lampan lyser."""
        self._alive()
        return self._on

    @is_on.setter
    def is_on(self, value):
        self._read_only("is_on", f"Använd {self.name}.on() eller {self.name}.off().")

    def blink_count(self, min_duration=0.2):
        """Antal gånger lampan har tänts och släckts (och lyst minst min_duration sekunder)."""
        return sum(1 for d in self._periods if d >= min_duration)


# =====================================================================  Tryckknapp

class Button(Component):
    kind = "Tryckknapp"
    _commands = ("is_pressed", "wait_for_press()")
    COLORS = ("green", "red", "yellow", "blue", "black")

    def __init__(self, name, x, y, color="green", label=None):
        super().__init__(name, x, y, label)
        if color not in self.COLORS:
            raise FabrikenFel(f"Okänd knappfärg {color!r}. Välj bland: {', '.join(self.COLORS)}")
        self.color = color
        self._pressed = False
        self._press_count = 0
        self._locked = False  # låst intryckt med högerklick

    @property
    def is_pressed(self):
        """True så länge knappen hålls nedtryckt."""
        self._alive()
        return self._pressed

    @is_pressed.setter
    def is_pressed(self, value):
        self._read_only("is_pressed", "Knappen trycks in med musen i fabriksfönstret.")

    def wait_for_press(self, timeout=None):
        """Vänta tills någon trycker på knappen. Returnerar False om timeout (sekunder) gick ut."""
        start = self._press_count
        return self._wait_until(lambda: self._press_count > start, timeout)

    def _set_pressed(self, pressed):
        if pressed and not self._pressed:
            self._press_count += 1
        self._pressed = pressed


# =====================================================================  Transportband

class Conveyor(Component):
    kind = "Transportband"
    _commands = ("start()", "stop()", "is_running")

    def __init__(self, name, x, y, length, direction="right", speed=1.0):
        super().__init__(name, x, y)
        if direction not in DIRECTIONS:
            raise FabrikenFel(f"Okänd riktning {direction!r}. Välj bland: {', '.join(DIRECTIONS)}")
        self.length = length
        self.direction = direction
        self.speed = speed  # rutor per sekund
        self._running = False
        self._boxes = []
        self._runs = []  # [starttid, sluttid eller None]
        self._phase = 0.0  # för animering av bandet
        self._end_bin = None

    def ends_in(self, bin):
        """(Nivåfiler) Lådor som åker av bandets slut hamnar i den här behållaren."""
        self._end_bin = bin
        return bin

    def start(self):
        """Starta bandet."""
        self._alive()
        if not self._running:
            self._running = True
            self._runs.append([self._now(), None])

    def stop(self):
        """Stoppa bandet."""
        self._alive()
        if self._running:
            self._running = False
            self._runs[-1][1] = self._now()

    @property
    def is_running(self):
        """True om bandet går."""
        self._alive()
        return self._running

    @is_running.setter
    def is_running(self, value):
        self._read_only("is_running", f"Använd {self.name}.start() eller {self.name}.stop().")

    def pos(self, s):
        """Rutkoordinat (flyttal) för punkten s rutor in på bandet, räknat från början."""
        if self.direction == "right":
            return (self.x + s, self.y + 0.5)
        if self.direction == "left":
            return (self.x + self.length - s, self.y + 0.5)
        if self.direction == "down":
            return (self.x + 0.5, self.y + s)
        return (self.x + 0.5, self.y + self.length - s)

    def tiles(self):
        if self.direction in ("right", "left"):
            return (self.x, self.y, self.length, 1)
        return (self.x, self.y, 1, self.length)

    def run_time(self):
        """Total tid bandet har gått."""
        total = 0.0
        for start, end in self._runs:
            total += (end if end is not None else self._now()) - start
        return total

    def update(self, dt):
        if not self._running:
            return
        step = self.speed * dt
        self._phase = (self._phase + step) % 1.0
        on_belt = sorted((b for b in self._boxes if b._state == "belt"), key=lambda b: -b._s)
        ahead = None
        for box in on_belt:
            new_s = box._s + step
            if ahead is not None and ahead._state == "belt":
                new_s = min(new_s, ahead._s - Box.SIZE - 0.05)
            box._s = max(box._s, new_s)
            if box._s > self.length:
                box._start_falling()
            ahead = box


# =====================================================================  Låda

class Box(Component):
    kind = "Låda"
    listed = False
    SIZE = 0.7  # i rutor
    FALL_TIME = 0.5
    PUSH_TIME = 0.35
    COLORS = ("brown", "red", "blue")

    def __init__(self, conveyor, at=0.5, name=None, color="brown"):
        super().__init__(name)
        if color not in self.COLORS:
            raise FabrikenFel(f"Okänd lådfärg {color!r}. Välj bland: {', '.join(self.COLORS)}")
        self.conveyor = conveyor
        self.color = color
        self._s = at
        self._state = "belt"  # belt, falling, pushing, fallen, binned
        self._t = 0.0
        self._from = None
        self._target = None  # behållaren lådan är på väg till
        conveyor._boxes.append(self)

    def position(self):
        """Lådans mittpunkt i rutkoordinater."""
        if self._state == "belt":
            return self.conveyor.pos(self._s)
        if self._state == "binned":
            return self._target.center()
        k = self.progress()
        fx, fy = self._from
        if self._target is not None:
            tx, ty = self._target.center()
        else:
            dx, dy = DIRECTIONS[self.conveyor.direction]
            tx, ty = fx + dx * 0.6, fy + dy * 0.6
        return (fx + (tx - fx) * k, fy + (ty - fy) * k)

    def progress(self):
        if self._state == "belt":
            return 0.0
        if self._state in ("fallen", "binned"):
            return 1.0
        duration = self.FALL_TIME if self._state == "falling" else self.PUSH_TIME
        return min(self._t / duration, 1.0)

    @property
    def has_fallen(self):
        """True om lådan har hamnat på golvet."""
        return self._state == "fallen"

    def _start_falling(self):
        self._from = self.conveyor.pos(self.conveyor.length)
        bin = self.conveyor._end_bin
        self._target = bin if (bin is not None and bin._is_present()) else None
        self._state = "falling"
        self._t = 0.0

    def _start_push(self, bin):
        self._from = self.conveyor.pos(self._s)
        self._target = bin
        self._state = "pushing"
        self._t = 0.0

    def update(self, dt):
        if self._state in ("falling", "pushing"):
            self._t += dt
            duration = self.FALL_TIME if self._state == "falling" else self.PUSH_TIME
            if self._t >= duration:
                if self._target is not None and self._target._is_present():
                    self._state = "binned"
                    self._target._receive(self)
                else:
                    if self._target is not None:  # behållaren försvann under tiden
                        self._from = self.position()
                        self._target = None
                    self._state = "fallen"


# =====================================================================  Fotocell

class PhotoSensor(Component):
    kind = "Fotocell"
    _commands = ("is_active", "wait_for_box()", "wait_for_clear()")

    def __init__(self, name, conveyor, at):
        """``at`` är rutans nummer på bandet (0 = första rutan). Givaren sitter mitt i rutan."""
        super().__init__(name)
        self.conveyor = conveyor
        self.at = at
        self._s = at + 0.5
        self._active = False
        self._arrivals = 0
        self._stuck = None
        self.x, self.y = (int(v) for v in conveyor.pos(self._s))

    def _box_in_front(self):
        half = Box.SIZE / 2
        for b in self.conveyor._boxes:
            if b._state == "belt" and abs(b._s - self._s) < half:
                return b
        return None

    def _sees_box(self):
        if self._stuck is not None:  # felinjektion: givaren har fastnat
            return self._stuck
        return self._box_in_front() is not None

    def update(self, dt):
        active = self._sees_box()
        if active and not self._active:
            self._arrivals += 1
        self._active = active

    @property
    def is_active(self):
        """True när en låda står framför givaren."""
        self._alive()
        return self._active

    @is_active.setter
    def is_active(self, value):
        self._read_only("is_active", "Givaren känner själv av om en låda står framför den.")

    def wait_for_box(self, timeout=None):
        """Vänta tills nästa låda kommer fram till givaren."""
        start = self._arrivals
        return self._wait_until(lambda: self._arrivals > start, timeout)

    def wait_for_clear(self, timeout=None):
        """Vänta tills det inte står någon låda framför givaren."""
        return self._wait_until(lambda: not self._active, timeout)


# =====================================================================  Färgkamera

class ColorSensor(PhotoSensor):
    """En kamera som ser färgen på lådan framför den.

    I scanläget ger den två signaler: ``<namn>`` (True när en låda står framför) och
    ``<namn>_color`` (\"red\", \"blue\", \"brown\" eller \"\" när ingen låda syns)."""

    def _plc_signals(self):
        def color():
            box = self._box_in_front() if self._stuck is None else None
            return box.color if box is not None else ""
        return [(self.name, "in", False, self._sees_box), (f"{self.name}_color", "in", True, color)]

    kind = "Färgkamera"
    _commands = PhotoSensor._commands + ("color",)

    @property
    def color(self):
        """Färgen på lådan framför kameran: "red", "blue" eller "brown". None om ingen låda står där."""
        self._alive()
        box = self._box_in_front()
        return box.color if box is not None else None

    @color.setter
    def color(self, value):
        self._read_only("color", "Kameran ser själv vilken färg lådan har.")


# =====================================================================  Tank

class Tank(Component):
    kind = "Tank"
    _commands = ("level", "capacity")

    def __init__(self, name, x, y, capacity=1000, level=0, size=3, show_value=True):
        """``size`` är tankens diameter i rutor. ``show_value=False`` döljer siffrorna på mätaren."""
        super().__init__(name, x, y)
        self._capacity = capacity
        self._level = float(level)
        self.size = size
        self.show_value = show_value
        self._overflowed = False
        self._spill = 0.0  # liter som runnit över

    @property
    def level(self):
        """Hur många liter som finns i tanken."""
        self._alive()
        return round(self._level, 1)

    @level.setter
    def level(self, value):
        self._read_only("level", "Använd en pump för att fylla tanken.")

    @property
    def capacity(self):
        """Hur många liter som får plats i tanken."""
        return self._capacity

    @capacity.setter
    def capacity(self, value):
        self._read_only("capacity", "Tankens storlek går inte att ändra.")

    def _set_level(self, liters):
        """(Nivåfiler/testfall) Sätt nivån direkt."""
        self._level = float(liters)

    @property
    def has_overflowed(self):
        return self._overflowed

    def fraction(self):
        return max(0.0, min(1.0, self._level / self._capacity))

    def _add(self, liters):
        self._level += liters
        if self._level > self._capacity:
            self._spill += self._level - self._capacity
            self._level = self._capacity
            self._overflowed = True
        self._level = max(0.0, self._level)

    def center(self):
        return (self.x + self.size / 2, self.y + self.size / 2)

    def tiles(self):
        return (self.x, self.y, self.size, self.size)


# =====================================================================  Pump

class Pump(Component):
    kind = "Pump"
    _commands = ("start()", "stop()", "is_running", "has_flow", "flow")

    def __init__(self, name, x, y, tank, flow=600):
        """``flow`` är pumpens flöde i liter per minut."""
        super().__init__(name, x, y)
        self.tank = tank
        self._flow = flow
        self._running = False
        self._angle = 0.0
        self._broken = False  # felinjektion: motorn går inte fast den fått startsignal
        self._pumped = 0.0  # liter som pumpats totalt
        self._starts = 0  # hur många gånger pumpen har startats

    def start(self):
        """Starta pumpen."""
        self._alive()
        if not self._running:
            self._starts += 1
        self._running = True

    def stop(self):
        """Stoppa pumpen."""
        self._alive()
        self._running = False

    @property
    def is_running(self):
        self._alive()
        return self._running

    @is_running.setter
    def is_running(self, value):
        self._read_only("is_running", f"Använd {self.name}.start() eller {self.name}.stop().")

    @property
    def flow(self):
        """Pumpens flöde i liter per minut."""
        return self._flow

    @flow.setter
    def flow(self, value):
        self._read_only("flow", "Pumpens flöde går inte att ändra.")

    def _turning(self):
        """True om pumpen verkligen går (startad och inte trasig)."""
        return self._running and not self._broken

    @property
    def has_flow(self):
        """True om det verkligen kommer vatten ur pumpen (flödesvakt). En trasig pump kan vara
        startad (is_running är True) utan att ha något flöde."""
        self._alive()
        return self._turning()

    @has_flow.setter
    def has_flow(self, value):
        self._read_only("has_flow", "Flödesvakten känner själv av om pumpen ger vatten.")

    def update(self, dt):
        if self._turning():
            liters = self._flow / 60.0 * dt
            self.tank._add(liters)
            self._pumped += liters
            self._angle = (self._angle + 540 * dt) % 360


# =====================================================================  Nivågivare

class LevelTransmitter(Component):
    kind = "Nivågivare 4–20 mA"
    _commands = ("ma",)

    def __init__(self, name, tank):
        super().__init__(name, tank.x + tank.size / 2 - 0.5, tank.y)
        self.tank = tank
        self._fault_ma = None  # felinjektion: t.ex. 0.0 = kabelbrott

    def _ma(self):
        if self._fault_ma is not None:
            return self._fault_ma
        return round(4 + 16 * self.tank.fraction(), 2)

    @property
    def ma(self):
        """Givarens signal i milliampere: 4 mA = tom tank, 20 mA = full tank."""
        self._alive()
        return self._ma()

    @ma.setter
    def ma(self, value):
        self._read_only("ma", "Givaren mäter själv nivån i tanken.")


# =====================================================================  Display

class Display(Component):
    kind = "Display"
    _commands = ("show(värde)", "value")

    def __init__(self, name, x, y, label="", unit="", decimals=1, width=3):
        super().__init__(name, x, y, label)
        self.unit = unit
        self.decimals = decimals
        self.width = width
        self._value = None

    def show(self, value):
        """Visa ett värde på displayen."""
        self._alive()
        self._value = value

    @property
    def value(self):
        """Värdet som visas just nu (None om inget visats)."""
        return self._value

    @value.setter
    def value(self, v):
        self._read_only("value", f"Använd {self.name}.show(...).")

    def text(self):
        v = self._value
        if v is None:
            return "----"
        if _is_number(v):
            return f"{v:.{self.decimals}f}".replace(".", ",")
        return str(v)[:10]

    def shows(self, expected, tolerance):
        """True om displayen visar ett tal som ligger inom ``tolerance`` från ``expected``."""
        return _is_number(self._value) and abs(self._value - expected) <= tolerance

    def tiles(self):
        return (self.x, self.y, self.width, 1)


# =====================================================================  Dekor och golvmarkeringar

class TargetZone(Component):
    """Ett målområde på golvet (grön markering)."""

    kind = "Målområde"
    listed = False

    def __init__(self, x, y, w=1, h=1, label="MÅL"):
        super().__init__(None, x, y, label)
        self.w = w
        self.h = h

    def contains(self, box):
        bx, by = box.position()
        return self.x <= bx <= self.x + self.w and self.y <= by <= self.y + self.h

    def tiles(self):
        return (self.x, self.y, self.w, self.h)


class Cabinet(Component):
    """Ett styrskåp/en manöverpanel som lampor och knappar kan sitta på (bara utseende)."""

    kind = "Skåp"
    listed = False

    def __init__(self, x, y, w, h, label=""):
        super().__init__(None, x, y, label)
        self.w = w
        self.h = h

    def tiles(self):
        return (self.x, self.y, self.w, self.h)


# =====================================================================  Behållare och kartong

class Bin(Component):
    """En behållare som lådor kan hamna i (i slutet av ett band, eller dit en kolv knuffar dem)."""

    kind = "Behållare"
    _commands = ("count",)

    def __init__(self, name, x, y, label=None):
        super().__init__(name, x, y, label)
        self._boxes = []
        self._received = 0

    @property
    def count(self):
        """Antal lådor i behållaren."""
        self._alive()
        return len(self._boxes)

    @count.setter
    def count(self, value):
        self._read_only("count", "Behållaren räknar själv sina lådor.")

    def colors(self):
        return [b.color for b in self._boxes]

    def center(self):
        return (self.x + 0.5, self.y + 0.5)

    def _is_present(self):
        return True

    def _receive(self, box):
        self._boxes.append(box)
        self._received += 1


class Carton(Bin):
    """En kartong som fylls med lådor och kan bytas ut med ``replace()``."""

    kind = "Kartong"
    _commands = ("count", "wait_for_box()", "replace()")
    REPLACE_TIME = 1.2

    def __init__(self, name, x, y, capacity=6, label=None):
        super().__init__(name, x, y, label)
        self.capacity = capacity
        self._shipped = []  # antal lådor i varje kartong som skickats iväg
        self._replace_t = None
        self._overfull = False

    def wait_for_box(self, timeout=None):
        """Vänta tills nästa låda har hamnat i kartongen."""
        start = self._received
        return self._wait_until(lambda: self._received > start, timeout)

    def replace(self):
        """Skicka iväg kartongen och ställ dit en ny, tom. Väntar tills den nya står på plats."""
        self._alive()
        if self._replace_t is None:
            self._shipped.append(len(self._boxes))
            self._boxes = []
            self._replace_t = 0.0
        self._wait_until(lambda: self._replace_t is None)

    def _is_present(self):
        return self._replace_t is None

    def _receive(self, box):
        super()._receive(box)
        if len(self._boxes) > self.capacity:
            self._overfull = True

    def update(self, dt):
        if self._replace_t is not None:
            self._replace_t += dt
            if self._replace_t >= self.REPLACE_TIME:
                self._replace_t = None

    def replace_progress(self):
        return None if self._replace_t is None else self._replace_t / self.REPLACE_TIME


# =====================================================================  Lådmatare

class BoxFeeder(Component):
    """Lägger nya lådor på början av ett band. ``colors`` är en lista med färger i tur och ordning,
    ``intervals`` hur många sekunder det är mellan lådorna (ett tal eller en lista)."""

    kind = "Lådmatare"
    listed = False

    def __init__(self, conveyor, colors=None, count=None, intervals=1.5, first=0.3):
        super().__init__(None, *(int(v) for v in conveyor.pos(0)))
        self.conveyor = conveyor
        if colors is None:
            colors = ["brown"] * (count if count is not None else 1000)
        self._colors = list(colors)
        self._intervals = intervals
        self._t = 0.0
        self._next = first
        self._spawned = 0

    def _set(self, colors=None, intervals=None):
        """(Testfall) Ändra vilka lådor som kommer."""
        if colors is not None:
            self._colors = list(colors)
        if intervals is not None:
            self._intervals = intervals

    @property
    def remaining(self):
        return len(self._colors) - self._spawned

    def _interval(self, i):
        if isinstance(self._intervals, (list, tuple)):
            return self._intervals[i % len(self._intervals)]
        return self._intervals

    def update(self, dt):
        self._t += dt
        if self._spawned >= len(self._colors) or self._t < self._next:
            return
        if any(b._state == "belt" and b._s < 1.4 for b in self.conveyor._boxes):
            return  # platsen är upptagen (minst 1 ruta mellan lådornas mittpunkter)
        box = Box(self.conveyor, at=0.4, color=self._colors[self._spawned])
        box._sim = self._sim
        box._frozen = True
        if self._sim is not None:
            self._sim.level.components.append(box)
        self._spawned += 1
        self._next = self._t + self._interval(self._spawned)


# =====================================================================  Kolv (pusher)

class Pusher(Component):
    """En pneumatisk kolv vid sidan av ett band som knuffar ner lådor i en behållare."""

    kind = "Kolv"
    _commands = ("push()", "is_out")
    STROKE = 0.6  # sekunder ut och tillbaka

    def __init__(self, name, conveyor, at, bin, side=1):
        """``at`` = rutans nummer på bandet, ``side`` = vilken sida behållaren står på (1 eller -1)."""
        super().__init__(name)
        self.conveyor = conveyor
        self.at = at
        self.bin = bin
        self.side = side
        self._s = at + 0.5
        self._t = None
        self._pushed = 0
        self.x, self.y = (int(v) for v in conveyor.pos(self._s))

    def push(self):
        """Knuffa ut kolven och vänta tills den är tillbaka. En låda framför kolven hamnar i behållaren."""
        self._alive()
        if self._t is None:
            self._t = 0.0
            self._grabbed = False
        self._wait_until(lambda: self._t is None)

    @property
    def is_out(self):
        """True medan kolven är ute."""
        self._alive()
        return self._t is not None

    @is_out.setter
    def is_out(self, value):
        self._read_only("is_out", f"Använd {self.name}.push().")

    def extension(self):
        """0 = inne, 1 = helt ute."""
        if self._t is None:
            return 0.0
        half = self.STROKE / 2
        return self._t / half if self._t < half else max(0.0, 2 - self._t / half)

    def update(self, dt):
        if self._t is None:
            return
        self._t += dt
        if not self._grabbed and self._t >= self.STROKE * 0.2:
            self._grabbed = True
            for b in self.conveyor._boxes:
                if b._state == "belt" and abs(b._s - self._s) < 0.45:
                    b._start_push(self.bin)
                    self._pushed += 1
                    break
        if self._t >= self.STROKE:
            self._t = None


# =====================================================================  Skyddsgrind och staket

class Gate(Component):
    """En skyddsgrind med en givare som känner av om grinden är stängd. Klicka för att öppna/stänga."""

    kind = "Skyddsgrind"
    _commands = ("is_closed",)

    def __init__(self, name, x, y, w=2, closed=True, label=None):
        super().__init__(name, x, y, label)
        self.w = w
        self._closed = closed

    @property
    def is_closed(self):
        """True om grinden är stängd."""
        self._alive()
        return self._closed

    @is_closed.setter
    def is_closed(self, value):
        self._read_only("is_closed", "Grinden öppnas och stängs med musen i fabriksfönstret.")

    def _set_closed(self, closed):
        self._closed = bool(closed)

    def tiles(self):
        return (self.x, self.y, self.w, 1)


class Fence(Component):
    """Ett staket runt en maskin (bara utseende)."""

    kind = "Staket"
    listed = False

    def __init__(self, x, y, w, h):
        super().__init__(None, x, y)
        self.w = w
        self.h = h

    def tiles(self):
        return (self.x, self.y, self.w, self.h)


# =====================================================================  Press

class Press(Component):
    kind = "Press"
    _commands = ("start()", "is_running")
    CYCLE = 1.2  # sekunder för ett pressarbete

    def __init__(self, name, x, y, label=None):
        super().__init__(name, x, y, label)
        self._t = None
        self._strokes = 0

    def start(self):
        """Gör ett pressarbete (pressen går ner och upp igen)."""
        self._alive()
        if self._t is None:
            self._t = 0.0
            self._strokes += 1

    @property
    def is_running(self):
        """True medan pressen arbetar."""
        self._alive()
        return self._t is not None

    @is_running.setter
    def is_running(self, value):
        self._read_only("is_running", f"Använd {self.name}.start().")

    def depth(self):
        """0 = uppe, 1 = nere."""
        if self._t is None:
            return 0.0
        k = self._t / self.CYCLE
        return min(1.0, k / 0.4) if k < 0.4 else (1.0 if k < 0.6 else max(0.0, (1 - k) / 0.4))

    def update(self, dt):
        if self._t is not None:
            self._t += dt
            if self._t >= self.CYCLE:
                self._t = None

    def tiles(self):
        return (self.x, self.y, 2, 2)


# =====================================================================  Ventil

class Valve(Component):
    """En ventil som tömmer en tank."""

    kind = "Ventil"
    _commands = ("open()", "close()", "is_open", "flow")

    def __init__(self, name, x, y, tank, flow=600):
        """``flow`` = flöde i liter per minut när ventilen är öppen."""
        super().__init__(name, x, y)
        self.tank = tank
        self._flow = flow
        self._open = False

    def open(self):
        """Öppna ventilen."""
        self._alive()
        self._open = True

    def close(self):
        """Stäng ventilen."""
        self._alive()
        self._open = False

    @property
    def is_open(self):
        self._alive()
        return self._open

    @is_open.setter
    def is_open(self, value):
        self._read_only("is_open", f"Använd {self.name}.open() eller {self.name}.close().")

    @property
    def flow(self):
        """Flöde i liter per minut."""
        return self._flow

    @flow.setter
    def flow(self, value):
        self._read_only("flow", "Ventilens flöde går inte att ändra.")

    def update(self, dt):
        if self._open:
            self.tank._add(-self._flow / 60.0 * dt)


# =====================================================================  Vridomkopplare

class Switch(Component):
    """En omkopplare med två lägen (av/på). Klicka i fönstret för att vrida den."""

    kind = "Omkopplare"
    _commands = ("is_on",)

    def __init__(self, name, x, y, label=None, on=False):
        super().__init__(name, x, y, label)
        self._on = bool(on)

    @property
    def is_on(self):
        """True om omkopplaren står på."""
        self._alive()
        return self._on

    @is_on.setter
    def is_on(self, value):
        self._read_only("is_on", "Omkopplaren vrids med musen i fabriksfönstret.")

    def _set_on(self, on):
        self._on = bool(on)

    def _plc_signals(self):
        return [(self.name, "in", False, lambda: self._on)]


# =====================================================================  Trafikljus (hus)

class TrafficLight(Component):
    """(Dekor) Ett trafikljushus. Lamporna läggs till som vanliga Lamp på rutorna i huset."""

    kind = "Trafikljus"
    listed = False

    def __init__(self, x, y, height=3, label=None):
        super().__init__(None, x, y, label)
        self.height = height

    def mount(self, *lamps):
        """(Nivåfiler) Lamporna i huset får sina namn till höger i stället för under."""
        for lamp in lamps:
            lamp._label_side = "right"
        return self

    def tiles(self):
        return (self.x, self.y, 1, self.height)


# =====================================================================  Port

class Door(Component):
    """En port med motor (upp/ner) och två ändlägesgivare.

    Signaler i scanläget: ``<namn>_motor_up``, ``<namn>_motor_down`` (utgångar) och
    ``<namn>_is_open``, ``<namn>_is_closed`` (ingångar)."""

    kind = "Port"
    _commands = ("move_up()", "move_down()", "stop()", "is_open", "is_closed")

    def __init__(self, name, x, y, w=4, open_time=4.0, position=0.0, label=None):
        super().__init__(name, x, y, label)
        self.w = w
        self.open_time = open_time
        self._pos = float(position)  # 0 = stängd, 1 = öppen
        self._up = False
        self._down = False
        self._broken = False
        self._both = False  # motorn har fått köra åt båda hållen samtidigt
        self._strain = 0.0  # hur länge motorn kört mot ett ändläge (s)
        self._max_strain = 0.0
        self._crushed = False  # porten stängde på ett hinder
        self._obstacle = None

    # ----- eleven styr porten med move_up(), move_down() och stop() -----
    def move_up(self):
        """Kör porten uppåt tills stop() anropas."""
        self._alive()
        self._set_down(False)
        self._set_up(True)

    def move_down(self):
        """Kör porten nedåt tills stop() anropas."""
        self._alive()
        self._set_up(False)
        self._set_down(True)

    def stop(self):
        """Stoppa motorn."""
        self._alive()
        self._set_up(False)
        self._set_down(False)

    @property
    def is_open(self):
        """True när porten är helt öppen (ändlägesgivare)."""
        self._alive()
        return self._is_open()

    @is_open.setter
    def is_open(self, value):
        self._read_only("is_open", f"Använd {self.name}.move_up().")

    @property
    def is_closed(self):
        """True när porten är helt stängd (ändlägesgivare)."""
        self._alive()
        return self._is_closed()

    @is_closed.setter
    def is_closed(self, value):
        self._read_only("is_closed", f"Använd {self.name}.move_down().")

    def _is_open(self):
        return self._pos >= 0.999

    def _is_closed(self):
        return self._pos <= 0.001

    def _moving(self):
        return (self._up != self._down) and not self._broken

    def update(self, dt):
        if self._up and self._down:
            self._both = True
        if not self._moving():
            self._strain = 0.0
            return
        step = dt / self.open_time
        if self._up:
            if self._is_open():
                self._strain += dt
            self._pos = min(1.0, self._pos + step)
        else:
            if self._is_closed():
                self._strain += dt
            new = max(0.0, self._pos - step)
            if self._obstacle is not None and self._obstacle._blocked and new < 0.3:
                self._crushed = True
                new = max(new, 0.3)
            self._pos = new
        self._max_strain = max(self._max_strain, self._strain)

    def tiles(self):
        return (self.x, self.y, self.w, 1)

    def _set_up(self, v):
        self._up = bool(v)

    def _set_down(self, v):
        self._down = bool(v)

    def _plc_signals(self):
        n = self.name
        return [
            (f"{n}_is_open", "in", False, self._is_open),
            (f"{n}_is_closed", "in", False, self._is_closed),
            (f"{n}_motor_up", "out", False, self._set_up),
            (f"{n}_motor_down", "out", False, self._set_down),
        ]


class ObstacleSensor(Component):
    """En ljusridå i portöppningen. True när något står i vägen. Klicka i fönstret för att ställa dit ett hinder."""

    kind = "Hindergivare"
    _commands = ("is_blocked",)

    def __init__(self, name, door, label=None):
        super().__init__(name, door.x, door.y + 1, label)
        self.door = door
        door._obstacle = self
        self._blocked = False

    @property
    def is_blocked(self):
        self._alive()
        return self._blocked

    @is_blocked.setter
    def is_blocked(self, value):
        self._read_only("is_blocked", "Hindret ställs dit med musen i fabriksfönstret.")

    def _set_blocked(self, blocked):
        self._blocked = bool(blocked)

    def tiles(self):
        return (self.x, self.y, self.door.w, 1)

    def _plc_signals(self):
        return [(self.name, "in", False, lambda: self._blocked)]


# =====================================================================  Omrörare

class Mixer(Component):
    """En omrörare i en tank."""

    kind = "Omrörare"
    _commands = ("start()", "stop()", "is_running")

    def __init__(self, name, tank):
        cx, cy = tank.center()
        super().__init__(name, cx - 0.5, cy - 0.5)
        self.tank = tank
        self._running = False
        self._run_time = 0.0
        self._angle = 0.0

    def start(self):
        self._alive()
        self._running = True

    def stop(self):
        self._alive()
        self._running = False

    @property
    def is_running(self):
        self._alive()
        return self._running

    @is_running.setter
    def is_running(self, value):
        self._read_only("is_running", f"Använd {self.name}.start() eller {self.name}.stop().")

    def update(self, dt):
        if self._running:
            self._run_time += dt
            self._angle = (self._angle + 300 * dt) % 360

    def _plc_signals(self):
        return [(self.name, "out", False, lambda v: self.start() if v else self.stop())]


# =====================================================================  Hiss

class Elevator(Component):
    """En hiss i ett schakt. Våning 1 är längst ner.

    Signaler i scanläget: ``<namn>_up`` och ``<namn>_down`` (motorn, utgångar) och
    ``at_floor_1`` … ``at_floor_N`` (True när hisskorgen står vid våningen, ingångar)."""

    kind = "Hiss"
    _commands = ("move_up()", "move_down()", "stop()", "floor")
    WINDOW = 0.04  # hur nära en våning korgen måste vara för att givaren ska ge True (i våningar)

    def __init__(self, name, x, y, floors=3, floor_h=4, speed=0.5, floor=1):
        super().__init__(name, x, y)
        self.floors = floors
        self.floor_h = floor_h
        self.speed = speed  # våningar per sekund
        self._pos = float(floor - 1)  # 0 = våning 1
        self._up = False
        self._down = False
        self._both = False
        self._overrun = False
        self._visits = []  # våningar där hissen har stannat (minst 0,5 s)
        self._still = 0.0
        self._moved = False

    # ----- eleven styr hissen med move_up(), move_down() och stop() -----
    def move_up(self):
        """Kör hissen uppåt tills stop() anropas."""
        self._alive()
        self._set_down(False)
        self._set_up(True)

    def move_down(self):
        """Kör hissen nedåt tills stop() anropas."""
        self._alive()
        self._set_up(False)
        self._set_down(True)

    def stop(self):
        """Stoppa motorn."""
        self._alive()
        self._set_up(False)
        self._set_down(False)

    @property
    def floor(self):
        """Våningen hisskorgen står vid (1, 2, 3 …), eller None mellan två våningar."""
        self._alive()
        return self._floor()

    @floor.setter
    def floor(self, value):
        self._read_only("floor", f"Använd {self.name}.move_up() och {self.name}.move_down().")

    def _floor(self):
        """Våningen korgen står vid (1, 2, …) eller None mellan våningarna."""
        k = round(self._pos)
        return k + 1 if abs(self._pos - k) < self.WINDOW else None

    def _moving(self):
        return self._up != self._down

    def update(self, dt):
        if self._up and self._down:
            self._both = True
        if self._moving():
            self._moved = True
            self._still = 0.0
            self._pos += (self.speed if self._up else -self.speed) * dt
            top = self.floors - 1
            if self._pos > top + 0.12 or self._pos < -0.12:
                self._overrun = True
            self._pos = max(-0.15, min(top + 0.15, self._pos))
            return
        floor = self._floor()
        if floor is not None and self._moved:
            self._still += dt
            if self._still >= 0.5:
                self._visits.append(floor)
                self._moved = False

    def tiles(self):
        return (self.x, self.y, 2, self.floors * self.floor_h)

    def floor_y(self, floor):
        """Rutkoordinat (överkant) för en våning."""
        return self.y + (self.floors - floor) * self.floor_h

    def _set_up(self, v):
        self._up = bool(v)

    def _set_down(self, v):
        self._down = bool(v)

    def _plc_signals(self):
        signals = [(f"at_floor_{k}", "in", False, (lambda k=k: self._floor() == k))
                   for k in range(1, self.floors + 1)]
        signals += [(f"{self.name}_up", "out", False, self._set_up),
                    (f"{self.name}_down", "out", False, self._set_down)]
        return signals


# =====================================================================  Stoppur (för nivåfiler)

class Stopwatch(Component):
    """Osynligt stoppur för rekord: ``time`` blir simuleringstiden första gången ``condition()`` är True.

    Används i nivåfiler tillsammans med ``level.score(...)``, se 8-3_hiss.py."""

    kind = "Stoppur"
    listed = False

    def __init__(self, condition):
        super().__init__(None)
        self._condition = condition
        self._now = 0.0
        self._time = None

    @property
    def time(self):
        """Tiden (sekunder) då villkoret först blev sant, eller None."""
        return self._time

    def update(self, dt):
        self._now += dt
        if self._time is None and self._condition():
            self._time = round(self._now, 2)

    def tiles(self):
        return (0, 0, 0, 0)
