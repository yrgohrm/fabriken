from fabriken import start_level, wait

level = start_level("5-6")


def is_safe(button, gate):
    return button.is_pressed and gate.is_closed


if is_safe(level.button_1, level.gate_1):
    level.press_1.start()
else:
    level.alarm_1.on()

if is_safe(level.button_2, level.gate_2):
    level.press_2.start()
else:
    level.alarm_2.on()
