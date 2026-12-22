# Nivå 7-3: Garageport  –  TILLSTÅNDSMASKIN
#
# open_button öppnar porten, close_button stänger den. Motorn ska stanna när
# porten når ändläget. Står något i vägen när porten stänger: stanna och öppna igen.
#
# Kommandon du behöver:
#   level.open_button.is_pressed     level.close_button.is_pressed
#   level.door.move_up()             motorn kör uppåt tills du anropar stop()
#   level.door.move_down()           motorn kör nedåt tills du anropar stop()
#   level.door.stop()
#   level.door.is_open               True när porten är helt öppen
#   level.door.is_closed             True när porten är helt stängd
#   level.obstacle.is_blocked        något står i portöppningen (klicka i fönstret)
#   level.warning_lamp.on()          level.warning_lamp.off()
#
# Extra: warning_lamp lyser när porten rör sig.
#
# VARNING: motorn får inte fortsätta köra när porten redan är i ändläget.
#
# Rita ett tillståndsdiagram med tillstånden STILLA, ÖPPNAR och STÄNGER först.

from fabriken import start_level, wait

level = start_level("7-3")

step = 0  # 0 = står still, 1 = öppnar, 2 = stänger

while True:
    # Skriv din kod här

    wait(0.05)
