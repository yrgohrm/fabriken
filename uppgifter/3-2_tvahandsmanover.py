# Nivå 3-2: Tvåhandsmanöver
#
# Pressen får bara starta om BÅDA knapparna hålls in OCH grinden är stängd.
# Annars ska larmlampan tändas.
#
# Ditt program testas med många olika kombinationer av knappar och grind.
#
# Kommandon du behöver:
#   level.left_hand.is_pressed
#   level.right_hand.is_pressed
#   level.gate.is_closed
#   level.press.start()
#   level.alarm_lamp.on()
#
# Fundera: i ladder kopplar man kontakter i SERIE när alla villkor måste vara uppfyllda.
#          Vilket ord gör samma sak i Python?

from fabriken import start_level, wait

level = start_level("3-2")

# Skriv din kod här under:

