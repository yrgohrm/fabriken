from fabriken import start_level, wait

level = start_level("6-6")


def ma_to_liters(ma):
    return (ma - 4) / 16 * 1000


alarm = False
last_ok = level.time  # senaste tidpunkten då pumpen gjorde som den skulle

while True:
    ma = level.level_sensor.ma

    # Kabelbrott: en 4–20 mA-givare ger aldrig under 4 mA när den fungerar
    cable_ok = ma >= 3.5
    if not cable_ok:
        alarm = True

    # Pumpfel: startad men inget flöde på 2 sekunder
    if level.pump.is_running and not level.pump.has_flow:
        if level.time - last_ok > 2:
            alarm = True
    else:
        last_ok = level.time

    if level.reset_button.is_pressed and cable_ok:
        alarm = False

    liters = ma_to_liters(ma)
    if alarm:
        level.pump.stop()
        level.alarm_lamp.on()
    else:
        level.alarm_lamp.off()
        if liters < 300:
            level.pump.start()
        elif liters > 700:
            level.pump.stop()

    wait(0.05)
