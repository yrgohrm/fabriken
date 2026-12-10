# Nivå 8-1: Sorteringslinje  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita flödesschema/tillståndsdiagram  2) skriv kod  3) testa
#
# Linjen:
#   - start_button / stop_button startar och stoppar bandet (självhållning)
#   - lamp_running lyser när linjen går
#   - kameran (camera) ser färgen på lådorna: io.camera_color är "red", "blue",
#     "brown" eller "" (ingen låda)
#   - röda lådor ska knuffas ner i red_bin (pusher_red), blå i blue_bin
#     (pusher_blue), bruna åker vidare till other_bin
#   - sensor_red / sensor_blue är True när en låda står framför respektive kolv
#   - io.pusher_red = True knuffar ut kolven (sätt False igen nästa scan)
#
# Extra: sorted_display visar hur många lådor som passerat kameran.
#
# Ingångar:  start_button, stop_button, camera, camera_color, sensor_red, sensor_blue
# Utgångar:  conveyor, lamp_running, pusher_red, pusher_blue, sorted_display
#
# Tips: kameran står INTE vid kolvarna. Du måste komma ihåg färgerna på lådorna
# som är på väg – en lista är perfekt för det (append och pop(0)).

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med er kod


run_plc("8-1", scan)
