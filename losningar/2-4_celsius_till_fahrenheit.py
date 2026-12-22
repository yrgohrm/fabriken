from fabriken import start_level, wait

level = start_level("2-4")

celsius = level.celsius_display.value
fahrenheit = celsius * 1.8 + 32

print(celsius, "°C =", fahrenheit, "°F")
level.fahrenheit_display.show(fahrenheit)
