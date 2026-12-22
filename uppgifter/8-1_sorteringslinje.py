# Nivå 8-1: Sorteringslinje  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita flödesschema/tillståndsdiagram  2) skriv kod  3) testa
# Krav: minst två egna funktioner.
#
# Linjen:
#   - start_button startar bandet, och det fortsätter gå när knappen släpps
#   - stop_button stoppar bandet
#   - lamp_running lyser när linjen går
#   - röda lådor ska knuffas ner i red_bin, blå i blue_bin,
#     och bruna ska åka vidare till other_bin
#
# Kommandon ni behöver:
#   level.start_button.is_pressed    level.stop_button.is_pressed
#   level.conveyor.start()  .stop()
#   level.lamp_running.on() .off()
#   level.camera_red.color           färgen på lådan framför pusher_red:
#                                    "red", "blue", "brown" eller None (ingen låda)
#   level.camera_blue.color          samma sak framför pusher_blue
#   level.pusher_red.push()          knuffar och väntar tills kolven är tillbaka
#   level.pusher_blue.push()
#   level.red_bin.count              antal lådor (samma för blue_bin och other_bin)
#   level.sorted_display.show(...)
#
# Extra: sorted_display visar hur många lådor som ligger i behållarna sammanlagt.
#
# Obs: loopen måste hinna titta på båda kamerorna och knapparna hela tiden.
# Använd därför inte wait_for_box() eller wait_for_press() här.

from fabriken import start_level, wait

level = start_level("8-1")

# Skriv er kod här under:

