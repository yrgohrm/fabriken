from fabriken import start_level, wait

level = start_level("2-8")

bestallning = level.order_display.value
vatten = bestallning * 0.8
koncentrat = bestallning * 0.2

tid_vatten = vatten / (level.water_pump.flow / 60)
tid_koncentrat = koncentrat / (level.juice_pump.flow / 60)

level.water_pump.start()
wait(tid_vatten)
level.water_pump.stop()

level.juice_pump.start()
wait(tid_koncentrat)
level.juice_pump.stop()
