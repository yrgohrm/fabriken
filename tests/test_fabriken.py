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
    "5-4 utan larm": ("5-4", 2, """from fabriken import run_plc
def scan(io, mem):
    if io.tank_level < 300:
        io.pump = True
    if io.tank_level > 700:
        io.pump = False
run_plc("5-4", scan)
"""),
}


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
