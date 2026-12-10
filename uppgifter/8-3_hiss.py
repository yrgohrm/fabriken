# Nivå 8-3: Hiss med tre våningar  –  PROJEKT (i par)
#
# Arbetsgång: 1) rita tillståndsdiagram  2) skriv kod  3) testa
#
#   - ett tryck på call_1, call_2 eller call_3 skickar hissen till den våningen
#   - at_floor_N är True när korgen står vid våning N – stanna där
#   - vid varje våning hissen stannar på ska den stå still minst 1 sekund (dörrarna)
#   - anrop som görs medan hissen åker ska inte glömmas bort
#   - motorn får aldrig köra åt båda hållen samtidigt
#
# Extra: floor_display visar vilken våning hissen senast var vid.
#
# Ingångar:  call_1, call_2, call_3, at_floor_1, at_floor_2, at_floor_3
# Utgångar:  elevator_up, elevator_down, floor_display
#
# Tips: en lista med anrop (mem.calls) som hissen betar av i tur och ordning.

from fabriken import run_plc


def scan(io, mem):
    pass  # ersätt med er kod


run_plc("8-3", scan)
