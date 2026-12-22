from fabriken import start_level, wait

level = start_level("7-2")

# Steg: 0 = vänta på start, 1 = fyll A, 2 = fyll B, 3 = rör om, 4 = töm
step = 0
mix_start = 0

while True:
    if level.stop_button.is_pressed and step != 0:
        # Avbryt: stoppa allt och töm tanken
        level.pump_a.stop()
        level.pump_b.stop()
        level.mixer.stop()
        level.drain.open()
        step = 4

    if step == 0:
        if level.start_button.is_pressed:
            level.done_lamp.off()
            level.pump_a.start()
            step = 1
    elif step == 1:
        if level.tank.level >= 300:
            level.pump_a.stop()
            level.pump_b.start()
            step = 2
    elif step == 2:
        if level.tank.level >= 600:
            level.pump_b.stop()
            level.mixer.start()
            mix_start = level.time
            step = 3
    elif step == 3:
        if level.time - mix_start >= 5:
            level.mixer.stop()
            level.drain.open()
            step = 4
    elif step == 4:
        if level.tank.level < 1:
            level.drain.close()
            level.done_lamp.on()
            step = 0

    wait(0.05)
