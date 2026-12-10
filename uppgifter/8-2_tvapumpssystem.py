# Nivå 8-2: Tvåpumpssystem  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita tillståndsdiagram  2) skriv kod  3) testa
#
# En tank med två pumpar. Vatten tappas hela tiden ur tanken.
#   - under 400 liter: starta EN pump
#   - över 700 liter: stoppa alla pumpar
#   - under 250 liter: starta den andra pumpen också (hjälppump)
#   - pumparna ska turas om att vara den som startar först (jämnt slitage)
#   - pumpfel: om en pump fått startsignal men pump_N_running inte blivit True
#     på 2 sekunder – tänd fault_lamp_N, stoppa pumpen och använd den andra
#
# Ingångar:  tank_level (liter), pump_1_running, pump_2_running
# Utgångar:  pump_1, pump_2, fault_lamp_1, fault_lamp_2
#
# Tips: bygg i små steg och kör snabbtestet ofta. Börja med en pump och hysteres
# (som 5-4), lägg sedan till hjälppumpen, sedan växlingen, sist pumpfelen.
# Funktioner gör koden lättare: samma övervakning behövs för båda pumparna.

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med er kod


run_plc("8-2", scan)
