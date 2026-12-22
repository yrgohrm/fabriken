from fabriken import start_level, wait

level = start_level("3-7")

auto = level.auto_switch.is_on
lag_niva = level.tank.level < 300
knapp = level.manual_button.is_pressed

if (auto and lag_niva) or (not auto and knapp):
    level.pump.start()
