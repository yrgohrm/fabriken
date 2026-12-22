# Nivå 8-2: Tvåpumpssystem  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita tillståndsdiagram  2) skriv kod  3) testa
# Krav: minst två egna funktioner.
#
# En tank med två pumpar. Vatten tappas hela tiden ur tanken.
#   - under 400 liter: starta EN pump
#   - över 700 liter: stoppa alla pumpar
#   - under 250 liter: starta den andra pumpen också (hjälppump)
#   - pumparna ska turas om att vara den som startar först (jämnt slitage)
#   - pumpfel: om en pump är startad men has_flow inte blivit True på
#     2 sekunder – tänd fault_lamp_N, stoppa pumpen och använd den andra
#
# Kommandon ni behöver (samma för pump_2 och fault_lamp_2):
#   level.tank.level                 nivån i liter
#   level.pump_1.start()  .stop()
#   level.pump_1.is_running          True om programmet har startat pumpen
#   level.pump_1.has_flow            True om det verkligen kommer vatten
#   level.fault_lamp_1.on()  .off()
#   level.time                       sekunder sedan nivån startade
#
# Tips: bygg i små steg och kör snabbtestet ofta. Börja med en pump och hysteres
# (som 5-1), lägg sedan till hjälppumpen, sedan växlingen, sist pumpfelen.
# Funktioner gör koden lättare: samma övervakning behövs för båda pumparna.

from fabriken import start_level, wait

level = start_level("8-2")

# Skriv er kod här under:

