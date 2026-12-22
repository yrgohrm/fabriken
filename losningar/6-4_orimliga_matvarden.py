from fabriken import start_level, wait

level = start_level("6-4")

values = [level.sensor_1.value, level.sensor_2.value, level.sensor_3.value,
          level.sensor_4.value, level.sensor_5.value]
print("Alla värden:", values)

good = []
for value in values:
    if value >= 0 and value <= 150:
        good.append(value)

print("Rimliga värden:", good)
level.average_display.show(sum(good) / len(good))
level.fault_display.show(len(values) - len(good))
