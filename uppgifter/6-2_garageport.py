# Nivå 6-2: Garageport  –  SCANLÄGE, TILLSTÅNDSMASKIN
#
# open_button öppnar porten, close_button stänger den. Motorn ska stanna när
# porten når ändläget. Står något i vägen när porten stänger: stanna och öppna igen.
#
# Ingångar:  io.open_button, io.close_button
#            io.door_is_open      ändlägesgivare: porten är helt öppen
#            io.door_is_closed    ändlägesgivare: porten är helt stängd
#            io.obstacle          något står i portöppningen (klicka i fönstret)
# Utgångar:  io.door_motor_up, io.door_motor_down, io.warning_lamp
#
# Extra: warning_lamp lyser när porten rör sig.
#
# VARNING: motorn får aldrig köra åt båda hållen samtidigt, och den får inte
# fortsätta köra när porten redan är i ändläget.
#
# Rita ett tillståndsdiagram med tillstånden STILLA, ÖPPNAR och STÄNGER först.

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med din kod


run_plc("6-2", scan)
