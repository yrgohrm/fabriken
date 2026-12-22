from fabriken import start_level, wait

level = start_level("5-2")


def to_fahrenheit(celsius):
    return celsius * 1.8 + 32


print("100 °C =", to_fahrenheit(100), "°F")

level.fahrenheit_1.show(to_fahrenheit(level.celsius_1.value))
level.fahrenheit_2.show(to_fahrenheit(level.celsius_2.value))
level.fahrenheit_3.show(to_fahrenheit(level.celsius_3.value))
