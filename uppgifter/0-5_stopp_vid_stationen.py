# Nivå 0-5: Stopp vid stationen
#
# Lådan ska etiketteras på vägen:
#   1. Kör lådan till stationen (ETIKETT) och stoppa bandet.
#   2. Låt lådan stå still i 2 sekunder.
#   3. Kör lådan vidare till målområdet (MÅL) och stoppa bandet.
# Bandet går 1 ruta per sekund. Räkna rutorna!
#
# Kommandon du behöver:
#   level.conveyor.start()
#   level.conveyor.stop()
#   wait(sekunder)

from fabriken import start_level, wait

level = start_level("0-5")

# Skriv din kod här under:
