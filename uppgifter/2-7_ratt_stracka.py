# Nivå 2-7: Rätt sträcka
#
# Lådan står på olika ställen varje gång. Flytta den till målområdet.
# Räkna ut hur länge bandet ska gå:  tid = sträcka / hastighet
#
# Se upp med enheterna! Avståndet är i MILLIMETER men hastigheten i METER
# per sekund.
#
# Kommandon du behöver:
#   level.distance_display.value    avståndet till målet i mm
#   level.speed_display.value       bandets hastighet i m/s
#   level.conveyor.start()
#   level.conveyor.stop()
#   wait(sekunder)

from fabriken import start_level, wait

level = start_level("2-7")

# Skriv din kod här under:
