"""Tester för Fabriken. Kör med:  python -m pytest tests"""

import json
import os
import re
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
    "3-4 gränsvärde med <=": ("3-4", 1, """level = start_level("3-4")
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
    "4-2 räknar 6": ("4-2", 0, """level = start_level("4-2")
level.conveyor.start()
for i in range(6):
    level.sensor.wait_for_box()
level.conveyor.stop()
"""),
    "4-2 utan display": ("4-2", 2, """level = start_level("4-2")
level.conveyor.start()
for i in range(5):
    level.sensor.wait_for_box()
level.conveyor.stop()
"""),
    "4-5 stoppar inte bandet": ("4-5", 0, """level = start_level("4-5")
level.conveyor.start()
for k in range(3):
    for i in range(6):
        level.carton.wait_for_box()
    level.carton.replace()
"""),
    "4-6 stoppar bandet": ("4-6", 2, """level = start_level("4-6")
level.conveyor.start()
for i in range(8):
    level.camera.wait_for_box()
    if level.camera.color == "blue":
        level.conveyor.stop()
        level.pusher.push()
        level.conveyor.start()
"""),
    "2-5 med time.sleep": ("2-5", 3, """import time
level = start_level("2-5")
level.pump.start()
time.sleep((800 - level.tank.level) / (level.pump.flow / 60))
level.pump.stop()
"""),
    "2-2 med hårdkodat svar": ("2-2", 0, """level = start_level("2-2")
level.level_display.show(25)
"""),
    "1-2 utan väntan": ("1-2", 0, """level = start_level("1-2")
level.power_lamp.on()
level.heat_lamp.on()
level.ready_lamp.on()
"""),
    "1-2 fel ordning": ("1-2", 0, """level = start_level("1-2")
level.ready_lamp.on()
wait(1)
level.heat_lamp.on()
wait(1)
level.power_lamp.on()
"""),
    "1-6 stannar inte på stationen": ("1-6", 0, """level = start_level("1-6")
level.conveyor.start()
wait(9)
level.conveyor.stop()
"""),
    "1-7 glömmer stoppa motorn": ("1-7", 0, """level = start_level("1-7")
level.door.move_up()
wait(7)
level.door.move_down()
"""),
    "1-8 utan lampa": ("1-8", 2, """level = start_level("1-8")
level.elevator.move_up()
wait(4)
level.elevator.stop()
wait(2)
level.elevator.move_down()
wait(2)
level.elevator.stop()
"""),
    "1-8 lampan släcks för sent": ("1-8", 2, """level = start_level("1-8")
level.elevator.move_up()
wait(4)
level.elevator.stop()
level.unload_lamp.on()
wait(2)
level.elevator.move_down()
wait(2)
level.elevator.stop()
level.unload_lamp.off()
"""),
    "2-3 glömda parenteser": ("2-3", 0, """level = start_level("2-3")
a = level.tank_1.level
b = level.tank_2.level
level.total_display.show(a + b)
level.average_display.show(a + b / 2)
"""),
    "2-7 glömmer mm till m": ("2-7", 0, """level = start_level("2-7")
level.conveyor.start()
wait(level.distance_display.value / level.speed_display.value)
level.conveyor.stop()
"""),
    "2-8 samma tid för båda pumparna": ("2-8", 0, """level = start_level("2-8")
tid = level.order_display.value / (level.water_pump.flow / 60)
level.water_pump.start()
level.juice_pump.start()
wait(tid)
level.water_pump.stop()
level.juice_pump.stop()
"""),
    "3-3 and i stället för or": ("3-3", 0, """level = start_level("3-3")
if level.emergency_stop.is_pressed and not level.gate.is_closed:
    level.warning_lamp.on()
else:
    level.conveyor.start()
"""),
    "3-7 glömmer att knappen bara gäller i hand": ("3-7", 1, """level = start_level("3-7")
if (level.auto_switch.is_on and level.tank.level < 300) or level.manual_button.is_pressed:
    level.pump.start()
"""),
    "3-8 kollar hindret först": ("3-8", 1, """level = start_level("3-8")
if level.obstacle.is_blocked:
    level.blocked_lamp.on()
elif level.door.is_closed:
    level.door.move_up()
    wait(4)
    level.door.stop()
else:
    level.door.move_down()
    wait(4)
    level.door.stop()
"""),
    "3-8 utan hinder": ("3-8", 0, """level = start_level("3-8")
if level.door.is_closed:
    level.door.move_up()
else:
    level.door.move_down()
wait(4)
level.door.stop()
"""),
    "4-1 lampan för klar tänds i loopen": ("4-1", 2, """level = start_level("4-1")
for i in range(10):
    level.warning_lamp.on()
    wait(0.5)
    level.warning_lamp.off()
    wait(0.5)
    level.done_lamp.on()
"""),
    "4-1 blinkar 11 gånger": ("4-1", 0, """level = start_level("4-1")
for i in range(11):
    level.warning_lamp.on()
    wait(0.5)
    level.warning_lamp.off()
    wait(0.5)
"""),
    "4-3 while före start behöver ingen if": ("4-3", 3, """level = start_level("4-3")
level.pump.start()
while level.tank.level < 750:
    wait(0.05)
level.pump.stop()
"""),
    "4-3 fast tid": ("4-3", 0, """level = start_level("4-3")
level.pump.start()
wait(5.5)
level.pump.stop()
"""),
    "4-4 väntar inte på pressen": ("4-4", 0, """level = start_level("4-4")
for i in range(level.order_display.value):
    level.press.start()
"""),
    "5-2 print i stället för return": ("5-2", 0, """level = start_level("5-2")
def to_fahrenheit(celsius):
    print(celsius * 1.8 + 32)
level.fahrenheit_1.show(to_fahrenheit(level.celsius_1.value))
level.fahrenheit_2.show(to_fahrenheit(level.celsius_2.value))
level.fahrenheit_3.show(to_fahrenheit(level.celsius_3.value))
"""),
    "5-4 glömmer startvärdet": ("5-4", 0, """level = start_level("5-4")
def scale(ma, low, high):
    return (ma - 4) / 16 * high
level.level_display.show(scale(level.level_ma.value, 0, 2000))
level.pressure_display.show(scale(level.pressure_ma.value, 0, 10))
level.temp_display.show(scale(level.temp_ma.value, -50, 150))
"""),
    "5-3 beroende if-satser": ("5-3", 0, """level = start_level("5-3")
if level.button_1.is_pressed and level.gate_1.is_closed:
    level.press_1.start()
elif level.button_2.is_pressed and level.gate_2.is_closed:
    level.press_2.start()
else:
    level.alarm_1.on()
    level.alarm_2.on()
"""),
    "6-2 stoppar inte bandet": ("6-2", 0, """level = start_level("6-2")
colors = []
level.conveyor.start()
for i in range(8):
    level.camera.wait_for_box()
    colors.append(level.camera.color)
level.red_display.show(colors.count("red"))
level.blue_display.show(colors.count("blue"))
"""),
    "6-4 delar med 5": ("6-4", 0, """level = start_level("6-4")
values = [level.sensor_1.value, level.sensor_2.value, level.sensor_3.value, level.sensor_4.value,
          level.sensor_5.value]
level.average_display.show(sum(v for v in values if 0 <= v <= 150) / 5)
"""),
    "6-4 gränserna räknas som trasiga": ("6-4", 1, """level = start_level("6-4")
values = [level.sensor_1.value, level.sensor_2.value, level.sensor_3.value, level.sensor_4.value,
          level.sensor_5.value]
good = [v for v in values if 0 < v < 150]
level.average_display.show(sum(good) / len(good))
level.fault_display.show(5 - len(good))
"""),
    "P-1 utan självhållning": ("P-1", 0, """from fabriken import run_plc
def scan(io, mem):
    io.conveyor = io.start_button
    io.lamp_running = io.start_button
run_plc("P-1", scan)
"""),
    "P-1 start går före stopp": ("P-1", 1, """from fabriken import run_plc
def scan(io, mem):
    mem.motor = io.start_button or (mem.motor and not io.stop_button)
    io.conveyor = mem.motor
    io.lamp_running = mem.motor
run_plc("P-1", scan)
"""),
    "P-2 utan flank": ("P-2", 0, """from fabriken import run_plc
def scan(io, mem):
    io.conveyor = True
    if io.sensor:
        mem.count = mem.count + 1
    io.counter_display = mem.count
run_plc("P-2", scan)
"""),
    "P-3 timern startas om": ("P-3", 1, """from fabriken import run_plc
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
run_plc("P-3", scan)
"""),
    "5-6 utan hysteres": ("5-6", 0, """level = start_level("5-6")
while True:
    if level.tank.level < 300:
        level.pump.start()
    else:
        level.pump.stop()
    wait(0.05)
"""),
    "5-6 utan larm": ("5-6", 2, """level = start_level("5-6")
def pump_should_run(liters, running):
    if liters < 300:
        return True
    if liters > 700:
        return False
    return running
while True:
    if pump_should_run(level.tank.level, level.pump.is_running):
        level.pump.start()
    else:
        level.pump.stop()
    wait(0.1)
"""),
    "5-6 glömmer loopen": ("5-6", 0, """level = start_level("5-6")
if level.tank.level < 300:
    level.pump.start()
"""),
    "7-1 bara wait, ingen stegvariabel": ("7-1", 2, """level = start_level("7-1")
while True:
    level.car_green.on()
    wait(5)
    level.car_green.off()
    level.car_yellow.on()
    wait(2)
    level.car_yellow.off()
    level.car_red.on()
    wait(5)
    level.car_yellow.on()
    wait(1)
    level.car_yellow.off()
    level.car_red.off()
"""),
    "7-1 utan rött+gult": ("7-1", 0, """level = start_level("7-1")
while True:
    level.car_green.on()
    wait(5)
    level.car_green.off()
    level.car_yellow.on()
    wait(2)
    level.car_yellow.off()
    level.car_red.on()
    wait(5)
    level.car_red.off()
"""),
    "7-2 utan avbryt": ("7-2", 2, """level = start_level("7-2")
while True:
    level.start_button.wait_for_press()
    level.done_lamp.off()
    level.pump_a.start()
    while level.tank.level < 300:
        wait(0.05)
    level.pump_a.stop()
    level.pump_b.start()
    while level.tank.level < 600:
        wait(0.05)
    level.pump_b.stop()
    level.mixer.start()
    wait(5)
    level.mixer.stop()
    level.drain.open()
    while level.tank.level > 0:
        wait(0.05)
    level.drain.close()
    level.done_lamp.on()
"""),
    "7-2 startar om vid varje tryck": ("7-2", 1, """level = start_level("7-2")
step = 0
while True:
    if level.start_button.is_pressed:
        step = 1
        level.drain.close()
        level.mixer.stop()
        level.pump_a.start()
    if step == 1 and level.tank.level >= 300:
        level.pump_a.stop()
        level.pump_b.start()
        step = 2
    elif step == 2 and level.tank.level >= 600:
        level.pump_b.stop()
        level.mixer.start()
        t0 = level.time
        step = 3
    elif step == 3 and level.time - t0 >= 5:
        level.mixer.stop()
        level.drain.open()
        step = 4
    elif step == 4 and level.tank.level < 1:
        level.drain.close()
        level.done_lamp.on()
        step = 0
    wait(0.05)
"""),
    "7-3 utan ändlägen": ("7-3", 0, """level = start_level("7-3")
while True:
    if level.open_button.is_pressed:
        level.door.move_up()
    if level.close_button.is_pressed:
        level.door.move_down()
    wait(0.05)
"""),
    "7-3 utan hinder": ("7-3", 1, """level = start_level("7-3")
step = 0
while True:
    if step == 0:
        if level.open_button.is_pressed and not level.door.is_open:
            step = 1
            level.door.move_up()
        elif level.close_button.is_pressed and not level.door.is_closed:
            step = 2
            level.door.move_down()
    elif (step == 1 and level.door.is_open) or (step == 2 and level.door.is_closed):
        step = 0
        level.door.stop()
    wait(0.05)
"""),
    "8-1 bandet går bara medan knappen hålls in": ("8-1", 0, """level = start_level("8-1")
while True:
    if level.start_button.is_pressed:
        level.conveyor.start()
        level.lamp_running.on()
    else:
        level.conveyor.stop()
        level.lamp_running.off()
    wait(0.05)
"""),
    "8-1 utan display": ("8-1", 2, """level = start_level("8-1")
while True:
    if level.start_button.is_pressed:
        level.conveyor.start()
        level.lamp_running.on()
    if level.stop_button.is_pressed:
        level.conveyor.stop()
        level.lamp_running.off()
    if level.camera_red.color == "red":
        level.pusher_red.push()
    if level.camera_blue.color == "blue":
        level.pusher_blue.push()
    wait(0.05)
"""),
    "8-2 bara en pump": ("8-2", 0, """level = start_level("8-2")
while True:
    if level.tank.level < 400:
        level.pump_1.start()
    if level.tank.level > 700:
        level.pump_1.stop()
    wait(0.05)
"""),
    "8-3 glömmer anrop under resan": ("8-3", 1, """level = start_level("8-3")
last = 1
while True:
    target = None
    if level.call_1.is_pressed:
        target = 1
    elif level.call_2.is_pressed:
        target = 2
    elif level.call_3.is_pressed:
        target = 3
    if target is not None and target != last:
        if target > last:
            level.elevator.move_up()
        else:
            level.elevator.move_down()
        while level.elevator.floor != target:
            wait(0.05)
        level.elevator.stop()
        last = target
    wait(0.05)
"""),
}


STARTERS = sorted(p for p in (ROOT / "uppgifter").glob("[0-8]-*.py"))


@pytest.mark.parametrize("path", STARTERS, ids=lambda p: p.stem)
def test_starter_files_run_but_do_not_pass(path):
    """Startfilerna ska gå att köra som de är, men inte klara nivån."""
    level = load_level(path.stem.split("_")[0])
    results = run_quick_test(level, path)
    assert compute_stars(level, results) == 0
    if level.id != "6-3":  # startfilen till 6-3 har ett syntaxfel som eleven ska hitta
        assert not any(r.get("error") for r in results), results


def test_hitta_tre_fel_needs_all_three_corrections(tmp_path):
    """Startfilen till 6-3 har tre fel. Två rättade räcker inte."""
    code = (ROOT / "uppgifter" / "6-3_hitta_tre_fel.py").read_text(encoding="utf-8")
    fixes = [("range(1, 5)\n", "range(1, 5):\n"), ("range(1, 5)", "range(4)"), ("level > 200", "level < 200")]
    level = load_level("6-3")
    for skip in (None, 0, 1, 2):
        text = code
        for i, (a, b) in enumerate(fixes):
            assert text.count(a) == 1
            if i != skip:
                text = text.replace(a, b)
        script = tmp_path / f"6-3_{skip}.py"
        script.write_text(text, encoding="utf-8")
        assert compute_stars(level, run_quick_test(level, script)) == (3 if skip is None else 0), skip


def test_enough_levels_per_session():
    """Pass 1–3 ska ha minst 8 uppgifter var, pass 4–6 minst 6."""
    sessions = [load_level(i).session for i in available_levels()]
    assert all(sessions.count(s) >= 8 for s in (1, 2, 3))
    assert all(sessions.count(s) >= 6 for s in (4, 5, 6))


def test_level_numbers_are_session_and_order():
    """Första siffran är passet, andra är ordningen 1, 2, 3 … utan luckor. Kartan följer numren."""
    from fabriken.levelmap import _collect

    levels = [lv for lv, _ in _collect()]
    for session in range(1, 9):
        ids = [lv.id for lv in levels if lv.session == session]
        assert ids == [f"{session}-{i}" for i in range(1, len(ids) + 1)]
    assert [lv.id for lv in levels][-2:] == ["S-1", "S-2"]


def test_files_have_same_names_everywhere():
    names = {d: {p.name for p in (ROOT / d).glob("[1-8]-*.py")} for d in ("fabriken/levels", "uppgifter", "losningar")}
    assert names["fabriken/levels"] == names["uppgifter"] == names["losningar"]


@pytest.mark.parametrize("area, shrinks", [
    ((1920, 1032), False), ((1280, 672), False), ((1366, 720), False),  # 100 %, 1920 med 150 %, 1366 med 100 %
    ((1093, 566), True), ((1009, 552), True),
])
def test_window_fits_the_screen(area, shrinks):
    from fabriken.window import FRAME, fit

    scale = fit((1120, 640), area)
    assert (scale < 1) == shrinks
    if shrinks:
        assert 1120 * scale + FRAME[0] <= area[0] + 1 and 640 * scale + FRAME[1] <= area[1] + 1


def test_clicks_hit_the_right_component_in_a_shrunk_window(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_VIDEO_WINDOW_POS", "")
    import pygame

    from fabriken.app import App
    from fabriken.render import TILE
    from fabriken.window import Window

    pygame.init()
    try:
        window = Window((1120, 640), area=(0, 0, 1009, 552))
        assert pygame.display.get_surface().get_width() < 1000 and window.canvas.get_size() == (1120, 640)
        window.flip()
        sim = Simulation(load_level("3-1"))
        gate = sim.level.component("gate")
        x, y, w, h = gate.tiles()
        on_screen = [round((v + d / 2) * TILE * window.scale) for v, d in ((x, w), (y, h))]
        closed = gate._closed
        App(sim)._mouse_down(window.to_canvas(on_screen))
        assert gate._closed != closed
    finally:
        pygame.quit()


def test_gate_can_be_clicked_on_both_sides_of_its_line():
    from fabriken.app import App
    from fabriken.render import TILE

    sim = Simulation(load_level("3-1"))
    gate = sim.level.component("gate")
    for dy in (-4, 0, 4, 30):
        closed = gate._closed
        App(sim)._mouse_down(((gate.x + 1) * TILE, gate.y * TILE + dy))
        assert gate._closed != closed, dy


@pytest.mark.parametrize("path", sorted((ROOT / "uppgifter").glob("[1-8PS]-*.py")), ids=lambda p: p.stem)
def test_exercise_lists_its_commands(path):
    """Varje startfil har avsnittet "Kommandon du behöver", och kommandona i det finns på nivån."""
    comments = "\n".join(r for r in path.read_text(encoding="utf-8").splitlines() if r.startswith("#"))
    assert re.search(r"^# Kommandon (du|ni) behöver", comments, re.M)
    level = load_level(path.stem.split("_")[0])
    section = re.split(r"^# Kommandon (?:du|ni) behöver", comments, flags=re.M)[1].split("\n#\n")[0]
    for name, attr in re.findall(r"\blevel\.(\w+)(?:\.(\w+))?", section):
        if name != "time":
            component = level.component(name)
            assert component is not None and (not attr or hasattr(component, attr)), f"{name}.{attr}"


def test_installer_explains_when_zip_is_not_unpacked(tmp_path):
    script = tmp_path / "installera_fabriken.py"
    script.write_text((ROOT / "installera_fabriken.py").read_text(encoding="utf-8"), encoding="utf-8")
    r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=30)
    assert r.returncode == 1 and "Packa upp HELA zip-filen" in r.stdout and "Traceback" not in r.stderr


def test_course_level_layouts_are_valid():
    from fabriken.kontrollera import check

    for level_id, path in available_levels().items():
        if level_id[0] in "0123456":
            errors, _, _ = check(path)
            assert not errors, (level_id, errors)


def test_tre_tankar_needs_all_three_corrections(tmp_path):
    """Startfilen till 6-5 har tre fel. Två rättade räcker inte."""
    code = (ROOT / "uppgifter" / "6-5_tre_tankar.py").read_text(encoding="utf-8")
    fixes = [("running == False", "running = False"),
             ("level.tank_2.level, level.pump_1.is_running", "level.tank_2.level, level.pump_2.is_running"),
             ("level.pump_3, pump_should_run(level.tank_1.level", "level.pump_3, pump_should_run(level.tank_3.level")]
    level = load_level("6-5")
    for skip in (None, 0, 1, 2):
        text = code
        for i, (a, b) in enumerate(fixes):
            assert text.count(a) == 1
            if i != skip:
                text = text.replace(a, b)
        script = tmp_path / f"6-5_{skip}.py"
        script.write_text(text, encoding="utf-8")
        assert compute_stars(level, run_quick_test(level, script)) == (2 if skip is None else 0), skip


def test_loop_without_wait_is_explained(tmp_path):
    from fabriken.quicktest import summarize

    script = tmp_path / "5-6_elev.py"
    script.write_text(HEAD + 'level = start_level("5-6")\nwhile True:\n    level.pump.stop()\n', encoding="utf-8")
    level = load_level("5-6")
    rows = summarize(level, run_quick_test(level, script))
    assert "saknar wait()" in rows[0][2]


def test_course_levels_use_script_mode():
    """Scanläget finns bara i extranivåerna (P-…) och PLC-sandlådan."""
    plc = [i for i in available_levels() if load_level(i).mode == "plc"]
    assert plc == ["P-1", "P-2", "P-3", "S-2"]


@pytest.mark.parametrize("name", list(STUDENT_MISTAKES))
def test_typical_mistakes_get_expected_stars(name, tmp_path):
    level_id, expected, code = STUDENT_MISTAKES[name]
    script = tmp_path / f"{level_id}_elev.py"
    script.write_text(HEAD + code, encoding="utf-8")
    level = load_level(level_id)
    assert compute_stars(level, run_quick_test(level, script)) == expected


@pytest.mark.parametrize("code, fragment", [
    ('level = start_level("1-1")\nsvar = input("?")', "input()"),
    ('level = start_level("1-1")\nlevel.green_lamp.of()', "har inget som heter 'of'"),
    ('from fabriken import run_plc\ndef scan(io, mem):\n    while True:\n        pass\nrun_plc("1-1", scan)',
     "ingen PLC-nivå"),
])
def test_quick_test_explains_problems(code, fragment, tmp_path):
    from fabriken.quicktest import summarize

    script = tmp_path / "1-1_elev.py"
    script.write_text(HEAD + code, encoding="utf-8")
    level = load_level("1-1")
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
    "box_falls_off": ('level = start_level("1-3")\nlevel.conveyor.start()\nwait(15)\nlevel.conveyor.stop()', FAILED),
    "box_too_short": ('level = start_level("1-3")\nlevel.conveyor.start()\nwait(1)\nlevel.conveyor.stop()', RUNNING),
    "red_still_on": ('level = start_level("1-1")\nlevel.green_lamp.on()', RUNNING),
    "four_blinks": ('level = start_level("1-4")\nfor i in range(4):\n    level.warning_lamp.on()\n    wait(0.5)\n'
                    '    level.warning_lamp.off()\n    wait(0.5)', RUNNING),
    "overflow": ('level = start_level("2-5")\nlevel.pump.start()\nwait(30)\nlevel.pump.stop()', FAILED),
    "wrong_scaling": ('level = start_level("2-4")\nlevel.percent_display.show(level.level_sensor.ma / 20 * 100)', RUNNING),
    "string_on_display": ('level = start_level("2-2")\nlevel.level_display.show(str(level.tank.level / 5))', RUNNING),
}


@pytest.mark.parametrize("name", list(WRONG))
def test_wrong_solution_does_not_complete(name):
    code, expected = WRONG[name]
    status, text = run_script("from fabriken import start_level, wait\n" + code, timeout=25)
    assert status == expected, text


# ------------------------------------------------------------------ vänliga felmeddelanden

@pytest.mark.parametrize("code, fragment", [
    ('start_level("9-9")', "Hittar ingen nivå"),
    ('level = start_level("1-1")\nlevel.green_lamp.of()', "har inget som heter 'of'"),
    ('level = start_level("1-1")\nlevel.lamp.on()', "Nivån har ingen komponent som heter 'lamp'"),
    ('level = start_level("1-1")\nlevel.green_lamp.is_on = True', "green_lamp.on()"),
    ('level = start_level("1-3")\nwait("3")', "wait() vill ha ett tal"),
    ('level = start_level("1-1")\nstart_level("1-1")', "bara anropas en gång"),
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


# ------------------------------------------------------------------ omkörning vid klick (rerun.py)

def click(program, *steps, scenario=0):
    """Kör ett program i fönstret och klicka. Returnerar (läget efter varje steg, all utskrift)."""
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONIOENCODING="utf-8", FABRIKEN_SOUND="0",
               FABRIKEN_SCENARIO=str(scenario))
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "klickare.py"), str(program), *steps], env=env,
                         capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=ROOT)
    text = out.stdout + out.stderr
    return [json.loads(ln[5:]) for ln in out.stdout.splitlines() if ln.startswith("LÄGE ")], text


def test_click_reruns_program():
    states, text = click(ROOT / "losningar" / "3-1_grindvakten.py", "gate", "gate")
    assert [(s["green_lamp_on"], s["red_lamp_on"]) for s in states] == [(True, False), (False, True), (True, False)]
    assert all(s["state"] == COMPLETED for s in states), text  # målen räknas om efter klicket
    assert text.count("programmet körs igen") == 2


def test_wrong_program_fails_goal_after_click(tmp_path):
    script = tmp_path / "elev.py"
    script.write_text(HEAD + 'level = start_level("3-1")\nlevel.green_lamp.on()\n', encoding="utf-8")
    states, _ = click(script, "gate")
    assert [s["state"] for s in states] == [COMPLETED, RUNNING]


def test_two_buttons_can_be_locked_with_right_click():
    states, _ = click(ROOT / "losningar" / "3-2_tvahandsmanover.py", "left_hand:right", "right_hand:right",
                      scenario=4)  # inga händer
    assert [s["press_strokes"] for s in states] == [0, 0, 1]
    assert [s["alarm_lamp_on"] for s in states] == [True, True, False]


def test_held_button_is_released_in_new_run():
    states, _ = click(ROOT / "losningar" / "3-7_hand_eller_auto.py", "manual_button:down", "manual_button:up",
                      scenario=3)  # handläge
    assert [s["pump_running"] for s in states] == [False, True, False]


def test_click_while_program_runs_waits_until_it_is_done():
    """Porten stängs (4 s) när hindret kommer. Omkörningen får inte avbryta programmet."""
    states, text = click(ROOT / "losningar" / "3-8_smart_port.py", "obstacle", "wait:2", scenario=1)
    assert states[0]["state"] == RUNNING or states[0]["trigger"] is None
    assert states[-1]["trigger"] and states[-1]["blocked_lamp_on"] and states[-1]["state"] == COMPLETED, text
    assert "Fabriksfönstret stängdes" not in text


def test_program_with_own_loop_is_never_rerun(tmp_path):
    script = tmp_path / "elev.py"
    script.write_text(HEAD + """level = start_level("3-1")
while True:
    if level.gate.is_closed:
        level.green_lamp.on()
        level.red_lamp.off()
    else:
        level.green_lamp.off()
        level.red_lamp.on()
    wait(0.05)
""", encoding="utf-8")
    # loopen tar aldrig slut, så klicket kommer från en egen tråd
    script.write_text("""import json, threading, time
def klicka():
    import klickare
    time.sleep(1)
    klickare.click("gate", "")
    time.sleep(0.7)
    print("LÄGE", json.dumps(klickare.state()), flush=True)
    import pygame
    pygame.event.post(pygame.event.Event(pygame.QUIT))
threading.Thread(target=klicka, daemon=True).start()
""" + script.read_text(encoding="utf-8"), encoding="utf-8")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT), str(ROOT / "tests")]), PYTHONIOENCODING="utf-8",
               FABRIKEN_SOUND="0", FABRIKEN_HEADLESS="1", FABRIKEN_SCENARIO="0")
    out = subprocess.run([sys.executable, str(script)], env=env, capture_output=True, text=True, encoding="utf-8",
                         timeout=60, cwd=ROOT)
    state = json.loads(next(ln[5:] for ln in out.stdout.splitlines() if ln.startswith("LÄGE ")))
    assert state["red_lamp_on"] and not state["green_lamp_on"] and state["trigger"] is None


def test_crash_in_rerun_is_shown_and_window_survives(tmp_path):
    script = tmp_path / "elev.py"
    script.write_text(HEAD + """level = start_level("3-1")
if level.gate.is_closed:
    level.green_lamp.on()
else:
    level.red_lampa.on()
""", encoding="utf-8")
    states, text = click(script, "gate", "gate")
    assert "heter 'red_lampa'" in text and "line 6" in text and "rerun.py" not in text
    assert states[-1]["green_lamp_on"] and states[-1]["state"] == COMPLETED


def test_one_shot_levels_with_inputs_rerun():
    """Nivåer där programmet körs en gång men det finns något att klicka på ska köras om vid klick."""
    from fabriken.rerun import INPUTS
    from fabriken.sequence import TestSequence

    for level_id in available_levels():
        level = load_level(level_id)
        if level.mode == "plc" or level_id.startswith("S"):
            continue
        clickable = any(type(c) in INPUTS for c in level.components)
        steered = any(isinstance(c, TestSequence) for c in level.components)  # programmet har en egen loop
        assert (level.on_rerun is not None) == (clickable and not steered), level_id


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

    script = tmp_path / "5-6_elev.py"
    script.write_text(PLC + "def scan(io, mem):\n" + body + 'run_plc("P-1", scan)\n', encoding="utf-8")
    level = load_level("P-1")
    rows = summarize(level, run_quick_test(level, script))
    assert fragment in rows[0][2]


def test_start_level_refuses_plc_level():
    status, text = run_script('from fabriken import start_level\nstart_level("P-1")\n')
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


def test_door_and_elevator_commands_in_script_mode():
    from fabriken.components import Door, Elevator

    door, lift = Door("door", 0, 0, open_time=2.0), Elevator("lift", 8, 0)
    sim = make_sim(door, lift)
    assert door.is_closed and not door.is_open and lift.floor == 1
    door.move_up()
    lift.move_up()
    sim.advance(1.0)
    assert not door.is_closed and not door.is_open and lift.floor is None
    sim.advance(1.0)
    door.stop()
    lift.stop()
    assert door.is_open and lift.floor == 2
    door.move_up()
    door.move_down()  # byter riktning utan att köra åt båda hållen
    sim.advance(0.5)
    assert not door._both and not door.is_open
    with pytest.raises(FabrikenFel, match="move_up"):
        lift.floor = 3


def test_pump_has_flow_only_when_it_works():
    pump = Pump("pump", 0, 0, Tank("tank", 2, 0))
    make_sim(pump)
    assert not pump.has_flow
    pump.start()
    assert pump.is_running and pump.has_flow
    pump._broken = True
    assert pump.is_running and not pump.has_flow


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
    from fabriken.components import ColorSensor
    from fabriken.plc import auto_signals

    level = Level("T-9", "Test", mode="plc")
    level.add(ColorSensor("camera", level.add(Conveyor("conveyor", 0, 0, length=5)), at=2))
    names = {s.name: s for s in auto_signals(level)}
    assert names["camera_color"].number and names["camera"].direction == "in"


def test_export_and_class_overview(tmp_path, monkeypatch):
    from fabriken.export import export_progress
    from fabriken.klassoversikt import build

    monkeypatch.setenv("FABRIKEN_HEADLESS", "1")
    for i, name in enumerate(["Anna Ek", "Bo Ström"]):
        monkeypatch.setenv("FABRIKEN_DATA", str(tmp_path / f"d{i}"))
        progress.record("1-1", 3)
        progress.record("5-6", i)
        progress.record("X-1", 1)
        path = export_progress(name, folder=tmp_path / "in")
    assert path.name == "framsteg_Bo_Ström.json"
    html_path, csv_path, n = build(tmp_path / "in")
    assert n == 2 and "Anna Ek" in html_path.read_text(encoding="utf-8")
    rows = csv_path.read_text(encoding="utf-8-sig").splitlines()
    head = rows[0].split(";")
    anna = rows[1].split(";")
    assert anna[head.index("1-1")] == "3" and anna[head.index("5-6")] == "0" and anna[1] == "4"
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
