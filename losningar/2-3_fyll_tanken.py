from fabriken import start_level, wait

level = start_level("2-3")

mal = 800
fattas = mal - level.tank.level          # liter som fattas
liter_per_sekund = level.pump.flow / 60  # flödet anges i liter per minut
tid = fattas / liter_per_sekund

print("Pumpen ska gå i", tid, "sekunder")
level.pump.start()
wait(tid)
level.pump.stop()
