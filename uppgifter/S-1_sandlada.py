# Sandlådan – fri lek
#
# Här finns alla komponenter. Prova olika kommandon och se vad som händer!
# Listan till höger i fönstret visar vad komponenterna heter.
#
# Kommandon du behöver:
#   level.green_lamp.on()  .off()          (samma för red_lamp)
#   level.conveyor.start()  .stop()
#   level.sensor.wait_for_box()            väntar tills en låda står framför givaren
#   level.sensor.is_active                 True när en låda står framför givaren
#   level.start_button.is_pressed          True medan knappen hålls in (samma för stop_button)
#   level.start_button.wait_for_press()    väntar tills någon trycker på knappen
#   level.pump.start()  .stop()            fyller tanken
#   level.valve.open()  .close()           tömmer tanken
#   level.tank.level                       antal liter i tanken
#   level.tank_sensor.ma                   givarens signal, 4–20 mA
#   level.display.show(x)                  visar värdet x på displayen
#   wait(2)                                väntar i 2 sekunder

from fabriken import start_level, wait

level = start_level("S-1")

level.green_lamp.on()
level.conveyor.start()
level.sensor.wait_for_box()
level.conveyor.stop()
print("En låda kom fram till givaren!")
