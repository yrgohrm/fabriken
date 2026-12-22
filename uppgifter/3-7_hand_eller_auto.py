# Nivå 3-7: Hand eller auto
#
# Pumpen kan styras på två sätt. Starta pumpen om:
#   - auto_switch är på OCH nivån är under 300 liter
#   ELLER
#   - auto_switch är av OCH manual_button hålls in
# Annars ska pumpen stå still.
#
# Kommandon du behöver:
#   level.auto_switch.is_on          True om omkopplaren står på auto
#   level.manual_button.is_pressed
#   level.tank.level
#   level.pump.start()
#
# Tips: det går att lösa med and/or i en enda if-sats, eller med if och elif.
#       Prova gärna båda! Vilken är lättast att läsa?

from fabriken import start_level, wait

level = start_level("3-7")

# Skriv din kod här under:
