from fabriken import start_level, wait

level = start_level("7-3")

# Steg: 0 = står still, 1 = öppnar, 2 = stänger
STILL, OPENING, CLOSING = 0, 1, 2
step = STILL

while True:
    blocked = level.obstacle.is_blocked

    if step == STILL:
        if level.open_button.is_pressed and not level.door.is_open:
            step = OPENING
        elif level.close_button.is_pressed and not level.door.is_closed and not blocked:
            step = CLOSING
    elif step == OPENING:
        if level.door.is_open:
            step = STILL
    elif step == CLOSING:
        if blocked:
            step = OPENING  # något i vägen – öppna igen
        elif level.door.is_closed:
            step = STILL

    if step == OPENING:
        level.door.move_up()
    elif step == CLOSING:
        level.door.move_down()
    else:
        level.door.stop()

    if step == STILL:
        level.warning_lamp.off()
    else:
        level.warning_lamp.on()

    wait(0.05)
