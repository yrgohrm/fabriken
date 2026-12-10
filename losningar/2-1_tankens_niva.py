from fabriken import start_level, wait

level = start_level("2-1")

liter = level.tank.level
kapacitet = level.tank.capacity
procent = liter / kapacitet * 100

print("Liter:", liter)
print("Procent:", procent)
level.level_display.show(procent)
