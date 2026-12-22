from fabriken import start_level, wait

level = start_level("7-1")

# Steg: 0 = grönt, 1 = gult, 2 = rött, 3 = rött och gult
TIDER = [5, 2, 5, 1]


def set_lamp(lamp, lit):
    if lit:
        lamp.on()
    else:
        lamp.off()


def show(red, yellow, green):
    set_lamp(level.car_red, red)
    set_lamp(level.car_yellow, yellow)
    set_lamp(level.car_green, green)


step = 0
step_start = level.time

while True:
    if level.night_switch.is_on:
        # Nattläge: blinka gult, börja om från grönt när det slås av
        show(False, level.time % 1 < 0.5, False)
        step = 0
        step_start = level.time
    else:
        if level.time - step_start >= TIDER[step]:
            step = (step + 1) % 4
            step_start = level.time

        if step == 0:
            show(False, False, True)
        elif step == 1:
            show(False, True, False)
        elif step == 2:
            show(True, False, False)
        else:
            show(True, True, False)

    wait(0.05)
