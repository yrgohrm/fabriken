from fabriken import start_level, wait

level = start_level("2-6")

ska_bort = level.tank.level - 200
liter_per_sekund = level.valve.flow / 60
tid = ska_bort / liter_per_sekund

print("Ventilen ska vara öppen i", tid, "sekunder")
level.valve.open()
wait(tid)
level.valve.close()
