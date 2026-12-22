from fabriken import start_level, wait

level = start_level("4-6")

antal = level.order_display.value

for i in range(antal):
    level.press.start()
    while level.press.is_running:
        wait(0.05)
    level.counter_display.show(i + 1)
