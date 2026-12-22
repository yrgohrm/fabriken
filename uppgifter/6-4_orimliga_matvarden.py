# Nivå 6-4: Orimliga mätvärden
#
# Fem givare mäter temperaturen i samma ugn, men trasiga givare visar
# orimliga värden. Rimliga värden är från 0 till och med 150 grader.
#
# Räkna medelvärdet av BARA de rimliga värdena och visa det på average_display.
#
# Extra: visa antalet trasiga givare på fault_display.
#
# Kommandon du behöver:
#   level.average_display.show(x)
#   level.fault_display.show(x)

from fabriken import start_level, wait

level = start_level("6-4")

values = [level.sensor_1.value, level.sensor_2.value, level.sensor_3.value,
          level.sensor_4.value, level.sensor_5.value]
print("Alla värden:", values)

# Skriv din kod här under:
