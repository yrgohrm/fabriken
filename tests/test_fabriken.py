"""Tester för Fabriken. Kör med:  python -m pytest tests"""

import os
import subprocess
import sys
from pathlib import Path

import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["FABRIKEN_DATA"] = tempfile.mkdtemp(prefix="fabriken-test-")  # rör inte elevens framsteg

from fabriken import progress  # noqa: E402
from fabriken.components import (  # noqa: E402
    Bin, Box, BoxFeeder, Carton, Conveyor, Lamp, PhotoSensor, Pump, Pusher, Tank,
)
from fabriken.engine import COMPLETED, FAILED, RUNNING, Simulation  # noqa: E402
from fabriken.errors import FabrikenFel  # noqa: E402
from fabriken.level import Level, available_levels, compute_stars, load_level  # noqa: E402
from fabriken.quicktest import run_quick_test  # noqa: E402


def run_script(code_or_path, timeout=30):
    """Kör ett elevprogram utan synligt fönster och returnera (status, utskrift)."""
    env = dict(os.environ, FABRIKEN_HEADLESS="1", FABRIKEN_AUTOCLOSE="1", FABRIKEN_SPEED="10",
               FABRIKEN_TIMEOUT=str(timeout), PYTHONIOENCODING="utf-8")
    if isinstance(code_or_path, Path):
        args = [sys.executable, str(code_or_path)]
    else:
        args = [sys.executable, "-c", code_or_path]
    out = subprocess.run(args, env=env, capture_output=True, text=True, encoding="utf-8", timeout=120,
                         cwd=ROOT)
    text = out.stdout + out.stderr
    status = None
    for line in text.splitlines():
        if line.startswith("FABRIKEN-STATUS:"):
            status = line.split(":", 1)[1].strip()
    return status, text


# ------------------------------------------------------------------ lösningarna klarar nivåerna

SOLUTIONS = sorted((ROOT / "losningar").glob("*.py"))


@pytest.mark.parametrize("path", SOLUTIONS, ids=lambda p: p.stem)
def test_solution_gets_three_stars(path):
    level = load_level(path.stem.split("_")[0])
    results = run_quick_test(level, path)
    assert compute_stars(level, results) == 3, results


def test_student_run_shows_window_after_quick_test():
    status, text = run_script(ROOT / "losningar" / "3-1_grindvakten.py")
    assert "Snabbtest av nivå 3-1" in text
    assert status == COMPLETED, text


# ------------------------------------------------------------------ typiska elevfel ger rätt antal stjärnor

HEAD = "from fabriken import start_level, wait\n"
STUDENT_MISTAKES = {
    "3-3 gränsvärde med <=": ("3-3", 1, """level = start_level("3-3")
if level.tank.level <= 200:
    level.low_lamp.on()
elif level.tank.level >= 800:
    level.high_lamp.on()
else:
    level.ok_lamp.on()
"""),
    "3-2 or i stället för and": ("3-2", 0, """level = start_level("3-2")
if level.left_hand.is_pressed or level.right_hand.is_pressed:
    level.press.start()
else:
    level.alarm_lamp.on()
"""),
    "4-1 räknar 6": ("4-1", 0, """level = start_level("4-1")
level.conveyor.start()
for i in range(6):
    level.sensor.wait_for_box()
level.conveyor.stop()
"""),
    "4-1 utan display": ("4-1", 2, """level = start_level("4-1")
level.conveyor.start()
for i in range(5):
    level.sensor.wait_for_box()
level.conveyor.stop()
"""),
    "4-2 stoppar inte bandet": ("4-2", 0, """level = start_level("4-2")
level.conveyor.start()
for k in range(3):
    for i in range(6):
        level.carton.wait_for_box()
    level.carton.replace()
"""),
    "4-3 stoppar bandet": ("4-3", 2, """level = start_level("4-3")
level.conveyor.start()
for i in range(8):
    level.camera.wait_for_box()
    if level.camera.color == "blue":
        level.conveyor.stop()
        level.pusher.push()
        level.conveyor.start()
"""),
    "2-3 med time.sleep": ("2-3", 3, """import time
level = start_level("2-3")
level.pump.start()
time.sleep((800 - level.tank.level) / (level.pump.flow / 60))
level.pump.stop()
"""),
    "2-1 med hårdkodat svar": ("2-1", 0, """level = start_level("2-1")
level.level_display.show(25)
"""),
    "5-1 utan självhållning": ("5-1", 0, """from fabriken import run_plc
def scan(io, mem):
    io.conveyor = io.start_button
    io.lamp_running = io.start_button
run_plc("5-1", scan)
"""),
    "5-1 start går före stopp": ("5-1", 1, """from fabriken import run_plc
def scan(io, mem):
    mem.motor = io.start_button or (mem.motor and not io.stop_button)
    io.conveyor = mem.motor
    io.lamp_running = mem.motor
run_plc("5-1", scan)
"""),
    "5-2 utan flank": ("5-2", 0, """from fabriken import run_plc
def scan(io, mem):
    io.conveyor = True
    if io.sensor:
        mem.count = mem.count + 1
    io.counter_display = mem.count
run_plc("5-2", scan)
"""),
    "5-3 timern startas om": ("5-3", 1, """from fabriken import run_plc
def scan(io, mem):
    if io.start_button:
        mem.warning = True
        mem.t0 = io.time
    if mem.warning and io.time - mem.t0 >= 3:
        mem.warning = False
        mem.running = True
    if io.stop_button:
        mem.warning = False
        mem.running = False
    io.warning_lamp = mem.warning
    io.conveyor = mem.running
run_plc("5-3", scan)
"""),
    "5-4 utan hysteres": ("5-4", 0, """from fabriken import run_plc
def scan(io, mem):
    io.pump = io.tank_level < 300
run_plc("5-4", scan)
"""),
    "6-1 utan rött+gult": ("6-1", 0, """from fabriken import run_plc
T = [5, 2, 5]
L = [(False, False, True), (False, True, False), (True, False, False)]
def scan(io, mem):
    if not mem.started:
        mem.started = True
        mem.t0 = io.time
    if io.time - mem.t0 >= T[mem.step]:
        mem.step = (mem.step + 1) % 3
        mem.t0 = io.time
    io.car_red, io.car_yellow, io.car_green = L[mem.step]
run_plc("6-1", scan)
"""),
    "6-2 utan ändlägen": ("6-2", 0, """from fabriken import run_plc
def scan(io, mem):
    if io.open_button:
        mem.step = 1
    if io.close_button:
        mem.step = 2
    io.door_motor_up = mem.step == 1
    io.door_motor_down = mem.step == 2
run_plc("6-2", scan)
"""),
    "6-2 utan hinder": ("6-2", 1, """from fabriken import run_plc
def scan(io, mem):
    if mem.step == 0:
        if io.open_button and not io.door_is_open:
            mem.step = 1
        elif io.close_button and not io.door_is_closed:
            mem.step = 2
    elif mem.step == 1 and io.door_is_open:
        mem.step = 0
    elif mem.step == 2 and io.door_is_closed:
        mem.step = 0
    io.door_motor_up = mem.step == 1
    io.door_motor_down = mem.step == 2
    io.warning_lamp = mem.step != 0
run_plc("6-2", scan)
"""),
    "6-3 startar om vid varje tryck": ("6-3", 1, """from fabriken import run_plc
def scan(io, mem):
    if io.start_button:
        mem.step = 1
    if mem.step == 1 and io.tank_level >= 300:
        mem.step = 2
    elif mem.step == 2 and io.tank_level >= 600:
        mem.step = 3
        mem.t0 = io.time
    elif mem.step == 3 and io.time - mem.t0 >= 5:
        mem.step = 4
    elif mem.step == 4 and io.tank_level < 1:
        mem.step = 0
        mem.done = True
    io.pump_a = mem.step == 1
    io.pump_b = mem.step == 2
    io.mixer = mem.step == 3
    io.drain = mem.step == 4
    io.done_lamp = mem.done and mem.step == 0
run_plc("6-3", scan)
"""),
    "8-1 kommer bara ihåg senaste färgen": ("8-1", 0, """from fabriken import run_plc
def scan(io, mem):
    mem.running = (io.start_button or mem.running) and not io.stop_button
    io.conveyor = mem.running
    io.lamp_running = mem.running
    if io.camera:
        mem.color = io.camera_color
    io.pusher_red = io.sensor_red and mem.color == "red"
    io.pusher_blue = io.sensor_blue and mem.color == "blue"
run_plc("8-1", scan)
"""),
    "8-2 bara en pump": ("8-2", 0, """from fabriken import run_plc
def scan(io, mem):
    if io.tank_level < 400:
        io.pump_1 = True
    if io.tank_level > 700:
        io.pump_1 = False
run_plc("8-2", scan)
"""),
    "8-3 glömmer anrop under resan": ("8-3", 1, """from fabriken import run_plc
def scan(io, mem):
    if not mem.moving:
        for k, p in ((1, io.call_1), (2, io.call_2), (3, io.call_3)):
            if p: mem.target = k
    here = 1 if io.at_floor_1 else 2 if io.at_floor_2 else 3 if io.at_floor_3 else None
    if here: mem.last = here
    if not mem.target: mem.target = 1
    if not mem.last: mem.last = 1
    up = mem.target > mem.last and here != mem.target
    down = mem.target < mem.last and here != mem.target
    mem.moving = up or down
    io.elevator_up = up
    io.elevator_down = down
run_plc("8-3", scan)
"""),
    "5-4 utan larm": ("5-4", 2, """from fabriken import run_plc
def scan(io, mem):
    if io.tank_level < 300:
        io.pump = True
    if io.tank_level > 700:
        io.pump = False
run_plc("5-4", scan)
"""),
}


def test_starter_files_for_debugging_levels_fail(tmp_path):
    """Startfilerna till 7-1 (saknar felhantering) och 7-2 (innehåller tre fel) ska inte klara nivån."""
    for name in ("7-1_pumpfel_och_kabelbrott.py", "7-2_tre_tankar.py", "8-1_sorteringslinje.py",
                 "8-2_tvapumpssystem.py", "8-3_hiss.py"):
        level = load_level(name.split("_")[0])
        assert compute_stars(level, run_quick_test(level, ROOT / "uppgifter" / name)) == 0


@pytest.mark.parametrize("name", list(STUDENT_MISTAKES))
def test_typical_mistakes_get_expected_stars(name, tmp_path):
    level_id, expected, code = STUDENT_MISTAKES[name]
    script = tmp_path / f"{level_id}_elev.py"
    script.write_text(HEAD + code, encoding="utf-8")
    level = load_level(level_id)
    assert compute_stars(level, run_quick_test(level, script)) == expected


@pytest.mark.parametrize("code, fragment", [
    ('level = start_level("0-1")\nsvar = input("?")', "input()"),
    ('level = start_level("0-1")\nlevel.green_lamp.of()', "har inget som heter 'of'"),
    ('from fabriken import run_plc\ndef scan(io, mem):\n    while True:\n        pass\nrun_plc("0-1", scan)',
     "ingen PLC-nivå"),
])
def test_quick_test_explains_problems(code, fragment, tmp_path):
    from fabriken.quicktest import summarize

    script = tmp_path / "0-1_elev.py"
    script.write_text(HEAD + code, encoding="utf-8")
    level = load_level("0-1")
    rows = summarize(level, run_quick_test(level, script))
    assert fragment in rows[0][2]


def test_every_level_has_a_starter_file():
    starters = {p.stem.split("_")[0] for p in (ROOT / "uppgifter").glob("*.py")}
    assert set(available_levels()) <= starters


@pytest.mark.parametrize("level_id", list(available_levels()))
def test_every_level_loads(level_id):
    level = load_level(level_id)
    assert level.id == level_id


# ------------------------------------------------------------------ felaktiga lösningar klarar inte nivåerna

WRONG = {
    "box_falls_off": ('level = start_level("0-2")\nlevel.conveyor.start()\nwait(15)\nlevel.conveyor.stop()', FAILED),
    "box_too_short": ('level = start_level("0-2")\nlevel.conveyor.start()\nwait(1)\nlevel.conveyor.stop()', RUNNING),
    "red_still_on": ('level = start_level("0-1")\nlevel.green_lamp.on()', RUNNING),
    "four_blinks": ('level = start_level("0-3")\nfor i in range(4):\n    level.warning_lamp.on()\n    wait(0.5)\n'
                    '    level.warning_lamp.off()\n    wait(0.5)', RUNNING),
    "overflow": ('level = start_level("2-3")\nlevel.pump.start()\nwait(30)\nlevel.pump.stop()', FAILED),
    "wrong_scaling": ('level = start_level("2-2")\nlevel.percent_display.show(level.level_sensor.ma / 20 * 100)', RUNNING),
    "string_on_display": ('level = start_level("2-1")\nlevel.level_display.show(str(level.tank.level / 5))', RUNNING),
}


@pytest.mark.parametrize("name", list(WRONG))
def test_wrong_solution_does_not_complete(name):
    code, expected = WRONG[name]
    status, text = run_script("from fabriken import start_level, wait\n" + code, timeout=25)
    assert status == expected, text


# ------------------------------------------------------------------ vänliga felmeddelanden

@pytest.mark.parametrize("code, fragment", [
    ('start_level("9-9")', "Hittar ingen nivå"),
    ('level = start_level("0-1")\nlevel.green_lamp.of()', "har inget som heter 'of'"),
    ('level = start_level("0-1")\nlevel.lamp.on()', "Nivån har ingen komponent som heter 'lamp'"),
    ('level = start_level("0-1")\nlevel.green_lamp.is_on = True', "green_lamp.on()"),
    ('level = start_level("0-2")\nwait("3")', "wait() vill ha ett tal"),
    ('level = start_level("0-1")\nstart_level("0-1")', "bara anropas en gång"),
])
def test_friendly_errors(code, fragment):
    status, text = run_script("from fabriken import start_level, wait\n" + code, timeout=3)
    assert fragment in text, text


# ------------------------------------------------------------------ logik utan fönster

def make_sim(*components, goals=()):
    level = Level("T-1", "Test")
    for c in components:
        level.add(c)
    for text, check in goals:
        level.goal(text, check)
    return Simulation(level)


def test_conveyor_moves_box_and_sensor_counts_arrivals():
    conv = Conveyor("c", 0, 0, length=10)
    b1, b2 = Box(conv, at=0.5), Box(conv, at=2.5)
    sensor = PhotoSensor("s", conv, at=5)
    sim = make_sim(conv, b1, b2, sensor)
    conv._running = True
    sim.advance(1.0)
    assert b2._s == pytest.approx(3.5, abs=0.02)
    sim.advance(5.0)
    assert sensor._arrivals == 2


def test_boxes_queue_instead_of_overlapping():
    conv = Conveyor("c", 0, 0, length=4)
    b1, b2 = Box(conv, at=3.9), Box(conv, at=2.5)
    sim = make_sim(conv, b1, b2)
    conv._running = True
    sim.advance(0.8)
    assert b1.has_fallen
    assert b2._s < conv.length


def test_pump_fills_tank_and_overflow_is_detected():
    tank = Tank("t", 0, 0, capacity=100, level=0)
    pump = Pump("p", 0, 0, tank, flow=600)  # 10 l/s
    sim = make_sim(tank, pump)
    pump._running = True
    sim.advance(5.0)
    assert tank._level == pytest.approx(50, abs=0.5)
    sim.advance(6.0)
    assert tank.has_overflowed


def test_level_completes_only_after_hold_time():
    lamp = Lamp("l", 0, 0)
    sim = make_sim(lamp, goals=[("lyser", lambda: lamp._on)])
    lamp._on = True
    sim.advance(1.0)
    assert sim.state == RUNNING
    sim.advance(1.0)
    assert sim.state == COMPLETED


def test_setting_unknown_attribute_gives_swedish_error():
    lamp = Lamp("l", 0, 0)
    make_sim(lamp)
    with pytest.raises(FabrikenFel):
        lamp.color = "red"


def test_box_falls_into_bin_at_end_of_conveyor():
    conv = Conveyor("c", 0, 0, length=3)
    bin_ = conv.ends_in(Bin("b", 3, 0))
    box = Box(conv, at=2.5)
    sim = make_sim(conv, bin_, box)
    conv._running = True
    sim.advance(2.0)
    assert box._state == "binned" and bin_._boxes == [box]


def test_pusher_moves_box_into_side_bin():
    conv = Conveyor("c", 0, 0, length=10)
    side = Bin("side", 4, 2)
    box = Box(conv, at=4.5, color="blue")
    pusher = Pusher("p", conv, at=4, bin=side)
    sim = make_sim(conv, side, box, pusher)
    pusher._t = 0.0
    pusher._grabbed = False
    sim.advance(1.0)
    assert side.colors() == ["blue"]


def test_carton_replace_ships_contents():
    conv = Conveyor("c", 0, 0, length=2)
    carton = conv.ends_in(Carton("k", 2, 0, capacity=2))
    boxes = [Box(conv, at=1.5), Box(conv, at=0.5)]
    sim = make_sim(conv, carton, *boxes)
    conv._running = True
    sim.advance(3.0)
    assert len(carton._boxes) == 2
    carton._shipped.append(len(carton._boxes))
    carton._boxes = []
    carton._replace_t = 0.0
    sim.advance(2.0)
    assert carton._shipped == [2] and carton._is_present()


def test_feeder_spawns_boxes_with_space_between():
    conv = Conveyor("c", 0, 0, length=20)
    feeder = BoxFeeder(conv, count=3, intervals=0.1)
    sim = make_sim(conv, feeder)
    conv._running = True
    sim.advance(10)
    positions = sorted(b._s for b in conv._boxes)
    assert len(positions) == 3
    assert all(b - a >= 1.0 - 1e-6 for a, b in zip(positions, positions[1:]))


def test_compute_stars():
    level = Level("T-2", "Test")
    level.scenario("a")
    level.scenario("kant", stars=2)
    level.goal("g", lambda: True)
    level.goal("extra", lambda: True, optional=True)
    done = {"state": "completed", "extras_met": True}
    assert compute_stars(level, [done, done]) == 3
    assert compute_stars(level, [done, dict(done, extras_met=False)]) == 2
    assert compute_stars(level, [done, {"state": "running"}]) == 1
    assert compute_stars(level, [{"state": "failed"}, done]) == 0


def test_progress_is_recorded():
    progress.record("X-1", 0)
    entry = progress.record("X-1", 2)
    assert entry["attempts"] == 2 and entry["failed"] == 1 and entry["best_stars"] == 2


def test_level_map_opens():
    env = dict(os.environ, FABRIKEN_HEADLESS="1", FABRIKEN_SCREENSHOT=str(Path(os.environ["FABRIKEN_DATA"]) / "map.png"))
    out = subprocess.run([sys.executable, "-m", "fabriken"], env=env, capture_output=True, timeout=60, cwd=ROOT)
    assert out.returncode == 0, out.stderr


# ------------------------------------------------------------------ scanläget

PLC = "from fabriken import run_plc\n"


@pytest.mark.parametrize("body, fragment", [
    ("    while not io.start_button:\n        pass\n", "Cykeltiden överskreds"),
    ("    io.conveyer = True\n", "ingen utgång som heter io.conveyer"),
    ("    io.start_button = True\n", "är en ingång (I0.0)"),
    ("    io.conveyor = 5\n", "vill ha True eller False"),
])
def test_plc_errors_are_explained(body, fragment, tmp_path):
    from fabriken.quicktest import summarize

    script = tmp_path / "5-1_elev.py"
    script.write_text(PLC + "def scan(io, mem):\n" + body + 'run_plc("5-1", scan)\n', encoding="utf-8")
    level = load_level("5-1")
    rows = summarize(level, run_quick_test(level, script))
    assert fragment in rows[0][2]


def test_start_level_refuses_plc_level():
    status, text = run_script('from fabriken import start_level\nstart_level("5-1")\n')
    assert "run_plc" in text


def make_plc(level, scan):
    import threading

    from fabriken.plc import Plc

    sim = Simulation(level, quiet=True)
    sim.plc = Plc(sim, scan, watchdog=5)
    threading.Thread(target=sim.plc.serve, daemon=True).start()
    return sim


def test_plc_scans_every_50_ms_and_keeps_memory():
    level = Level("T-3", "Test", mode="plc")
    lamp = level.add(Lamp("lamp", 0, 0))

    def scan(io, mem):
        mem.n = mem.n + 1
        io.lamp = mem.n >= 10

    sim = make_plc(level, scan)
    sim.advance(0.4)
    assert sim.plc.scan_count == 9 and not lamp.is_on  # scan vid 0, 0.05 … 0.40
    sim.advance(0.05)
    assert sim.plc.mem.n == 10 and lamp.is_on
    sim.close()


def test_plc_addresses_and_outputs_keep_value():
    from fabriken.components import Button, Display

    level = Level("T-4", "Test", mode="plc")
    b = level.add(Button("b", 0, 0))
    level.add(Lamp("lamp", 1, 0))
    level.add(Display("d", 2, 0))
    level.io_input("level_in", lambda: 12.5, number=True)

    def scan(io, mem):
        if io.b:
            io.lamp = True
        io.d = io.level_in

    sim = make_plc(level, scan)
    plc = sim.plc
    assert [(s.name, s.address) for s in plc.signals] == [
        ("b", "I0.0"), ("level_in", "IW64"), ("lamp", "Q0.0"), ("d", "QW80")]
    b._set_pressed(True)
    sim.advance(0.1)
    b._set_pressed(False)
    sim.advance(0.5)
    assert plc.io.lamp is True and plc.io.d == 12.5
    sim.close()


def test_step_scan_runs_exactly_one_scan():
    from fabriken.app import App

    level = Level("T-5", "Test", mode="plc")
    level.add(Lamp("lamp", 0, 0))
    sim = make_plc(level, lambda io, mem: None)
    app = App(sim)
    sim.advance(0.2)
    before = sim.plc.scan_count
    app.step_scan()
    assert sim.plc.scan_count == before + 1 and app.paused
    sim.close()


def test_sequence_checks():
    from fabriken.components import Button
    from fabriken.sequence import TestSequence

    level = Level("T-6", "Test")
    b = level.add(Button("b", 0, 0))
    seq = level.add(TestSequence())
    seq.press(b, at=1.0, hold=0.5)
    seq.check(1.2, "knappen är intryckt", lambda: b._pressed)
    seq.check_during(1.7, 2.5, "knappen är släppt", lambda: not b._pressed)
    seq.check_within(0, 3, "extra", lambda: False, optional=True)
    sim = Simulation(level, quiet=True)
    sim.advance(5)
    assert sim.state == COMPLETED and not sim.extras_met
    assert sim.result()["has_extras"]

    level2 = Level("T-7", "Test")
    seq2 = level2.add(TestSequence())
    seq2.check(1.0, "omöjligt", lambda: False)
    sim2 = Simulation(level2, quiet=True)
    sim2.advance(2)
    assert sim2.state == FAILED and "Vid 1,0 s: omöjligt" in sim2.message


# ------------------------------------------------------------------ paket 4: nya komponenter och fel

def test_door_moves_stops_at_limits_and_detects_misuse():
    from fabriken.components import Door, ObstacleSensor

    door = Door("door", 0, 0, open_time=2.0)
    obstacle = ObstacleSensor("obstacle", door)
    sim = make_sim(door, obstacle)
    door._set_up(True)
    sim.advance(2.1)
    assert door._is_open() and door._max_strain > 0
    door._set_up(False)
    door._set_down(True)
    obstacle._set_blocked(True)
    sim.advance(2.0)
    assert door._crushed and door._pos >= 0.3
    door._set_up(True)
    sim.advance(0.1)
    assert door._both


def test_door_signals_in_plc():
    from fabriken.components import Door

    level = Level("T-8", "Test", mode="plc")
    level.add(Door("door", 0, 0))

    def scan(io, mem):
        io.door_motor_up = not io.door_is_open

    sim = make_plc(level, scan)
    names = [(s.name, s.address) for s in sim.plc.signals]
    assert names == [("door_is_open", "I0.0"), ("door_is_closed", "I0.1"),
                     ("door_motor_up", "Q0.0"), ("door_motor_down", "Q0.1")]
    sim.advance(4.5)
    assert sim.plc.io.door_is_open and not sim.plc.io.door_motor_up
    sim.close()


def test_faults_broken_pump_stuck_sensor_and_cable_break():
    from fabriken.components import LevelTransmitter

    tank = Tank("t", 0, 0, capacity=100, level=50)
    pump = Pump("p", 0, 0, tank, flow=600)
    lt = LevelTransmitter("lt", tank)
    conv = Conveyor("c", 0, 0, length=5)
    sensor = PhotoSensor("s", conv, at=3)
    sim = make_sim(tank, pump, lt, conv, sensor)
    pump._broken = True
    pump._running = True
    sim.advance(1)
    assert tank._level == 50 and not pump._turning()
    sensor._stuck = True
    assert sensor._sees_box()
    lt._fault_ma = 0.0
    assert lt.ma == 0.0


def test_switch_and_mixer():
    from fabriken.components import Mixer, Switch

    sw = Switch("sw", 0, 0)
    tank = Tank("t", 0, 0)
    mixer = Mixer("m", tank)
    sim = make_sim(sw, tank, mixer)
    sw._set_on(True)
    mixer.start()
    sim.advance(1.0)
    assert sw.is_on and abs(mixer._run_time - 1.0) < 0.02


def test_elevator_moves_between_floors_and_detects_overrun():
    from fabriken.components import Elevator

    e = Elevator("elevator", 0, 0, floors=3, speed=0.5)
    sim = make_sim(e)
    assert e._floor() == 1
    e._set_up(True)
    sim.advance(2.0)
    assert e._floor() == 2
    e._set_up(False)
    sim.advance(0.6)
    assert e._visits == [2]
    e._set_up(True)
    sim.advance(2.5)
    assert e._overrun
    e._set_down(True)
    sim.advance(0.1)
    assert e._both


def test_camera_gives_color_signal_in_plc():
    from fabriken.plc import auto_signals

    level = load_level("8-1")
    names = {s.name: s for s in auto_signals(level)}
    assert names["camera_color"].number and names["camera"].direction == "in"


def test_export_and_class_overview(tmp_path, monkeypatch):
    from fabriken.export import export_progress
    from fabriken.klassoversikt import build

    monkeypatch.setenv("FABRIKEN_HEADLESS", "1")
    for i, name in enumerate(["Anna Ek", "Bo Ström"]):
        monkeypatch.setenv("FABRIKEN_DATA", str(tmp_path / f"d{i}"))
        progress.record("0-1", 3)
        progress.record("5-1", i)
        progress.record("X-1", 1)
        path = export_progress(name, folder=tmp_path / "in")
    assert path.name == "framsteg_Bo_Ström.json"
    html_path, csv_path, n = build(tmp_path / "in")
    assert n == 2 and "Anna Ek" in html_path.read_text(encoding="utf-8")
    rows = csv_path.read_text(encoding="utf-8-sig").splitlines()
    head = rows[0].split(";")
    anna = rows[1].split(";")
    assert anna[head.index("0-1")] == "3" and anna[head.index("5-1")] == "0" and anna[1] == "4"
    assert "X-1" in head  # nivåer som inte följer med Fabriken (t.ex. lärarens egna) får egna kolumner


def test_level_checker_accepts_templates_and_finds_problems(tmp_path):
    from fabriken.kontrollera import check

    for template in (ROOT / "mallar").glob("X-*.py"):
        errors, warnings, info = check(template)
        assert not errors and not warnings, (template, errors, warnings)
    bad = tmp_path / "Y-1_trasig.py"
    bad.write_text("from fabriken.level import Level\nfrom fabriken.components import Lamp\n"
                   "level = Level(id='Y-2', title='T')\nlevel.add(Lamp('l', 40, 2))\n", encoding="utf-8")
    errors, warnings, info = check(bad)
    assert any("utanför golvet" in e for e in errors) and any("Y-2" in e for e in errors)


def test_records_are_saved_and_shown_in_toplist(tmp_path, monkeypatch):
    from fabriken.export import export_progress
    from fabriken.klassoversikt import build, toplists

    sd = {"name": "Tid", "unit": "s", "lower_is_better": True}
    monkeypatch.setenv("FABRIKEN_HEADLESS", "1")
    for i, (name, times) in enumerate([("Anna", [12.0, 10.5, 11.0]), ("Bo", [9.8])]):
        monkeypatch.setenv("FABRIKEN_DATA", str(tmp_path / f"d{i}"))
        for t in times:
            entry = progress.record("8-3", 3, t, sd)
        progress.record("8-3", 0, 5.0, sd)  # räknas inte: nivån inte klar
        export_progress(name, folder=tmp_path / "in")
    assert entry["best_score"] == 9.8
    top = toplists(__import__("fabriken.klassoversikt", fromlist=["x"]).read_exports(tmp_path / "in"))
    assert top["8-3"][2] == [("Bo", 9.8), ("Anna", 10.5)]
    html_path, _, _ = build(tmp_path / "in")
    assert "Topplistor" in html_path.read_text(encoding="utf-8")


def test_effects_react_to_events_without_sound():
    import pygame

    from fabriken.effects import Effects

    pygame.init()
    tank = Tank("t", 0, 0, capacity=100, level=99)
    pump = Pump("p", 0, 0, tank, flow=600)
    sim = make_sim(tank, pump)
    fx = Effects(sound=False)
    fx.update(sim, 0.02)
    pump.start()
    sim.advance(1.0)
    fx.update(sim, 0.02)
    assert len(fx.particles) > 20 and not fx.sounds.enabled
    surface = pygame.Surface((720, 640), pygame.SRCALPHA)
    fx.draw(surface)
