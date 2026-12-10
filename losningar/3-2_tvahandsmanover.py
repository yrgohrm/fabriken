from fabriken import start_level, wait

level = start_level("3-2")

if level.left_hand.is_pressed and level.right_hand.is_pressed and level.gate.is_closed:
    level.press.start()
else:
    level.alarm_lamp.on()
