from fabriken import run_plc

# Steg: 0 = grönt, 1 = gult, 2 = rött, 3 = rött och gult
TIDER = [5, 2, 5, 1]
LAMPOR = [  # (rött, gult, grönt)
    (False, False, True),
    (False, True, False),
    (True, False, False),
    (True, True, False),
]


def scan(io, mem):
    if io.night_switch:
        # Nattläge: blinka gult, börja om från grönt när det slås av
        io.car_red = False
        io.car_green = False
        io.car_yellow = io.time % 1 < 0.5
        mem.step = 0
        mem.t0 = io.time
        return

    if not mem.started:
        mem.started = True
        mem.t0 = io.time

    if io.time - mem.t0 >= TIDER[mem.step]:
        mem.step = (mem.step + 1) % 4
        mem.t0 = io.time

    io.car_red, io.car_yellow, io.car_green = LAMPOR[mem.step]


run_plc("6-1", scan)
