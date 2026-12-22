from fabriken import start_level, wait

level = start_level("2-7")

meter = level.distance_display.value / 1000
hastighet = level.speed_display.value
tid = meter / hastighet

print("Bandet ska gå i", tid, "sekunder")
level.conveyor.start()
wait(tid)
level.conveyor.stop()
