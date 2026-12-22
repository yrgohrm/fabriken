# Nivå 8-3: Hiss med tre våningar  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita tillståndsdiagram  2) skriv kod  3) testa
# Krav: minst två egna funktioner.
#
#   - ett tryck på call_1, call_2 eller call_3 skickar hissen till den våningen
#   - vid varje våning hissen stannar på ska den stå still minst 1 sekund (dörrarna)
#   - anrop som görs medan hissen åker ska inte glömmas bort
#   - hissen får inte köra förbi översta eller nedersta våningen
#
# Kommandon ni behöver:
#   level.call_1.is_pressed          (samma för call_2 och call_3)
#   level.elevator.move_up()         motorn kör uppåt tills ni anropar stop()
#   level.elevator.move_down()       motorn kör nedåt tills ni anropar stop()
#   level.elevator.stop()
#   level.elevator.floor             1, 2 eller 3 när korgen står vid en våning,
#                                    None när den är mellan två våningar
#   level.floor_display.show(...)
#   level.time                       sekunder sedan nivån startade
#
# Extra: floor_display visar vilken våning hissen senast var vid.
#
# Tips: en lista med anrop som hissen betar av i tur och ordning
# (append() lägger till sist, pop(0) tar bort den första).

from fabriken import start_level, wait

level = start_level("8-3")

# Skriv er kod här under:

