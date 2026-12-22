# Nivå 3-8: Smart port
#
# Porten är antingen helt öppen eller helt stängd när programmet startar.
#   - Är den stängd:                         öppna den.
#   - Är den öppen och inget är i vägen:     stäng den.
#   - Är den öppen men något står i vägen:   tänd blocked_lamp, rör inte porten.
# Det tar 4 sekunder att öppna eller stänga. Stoppa motorn efteråt.
#
# Kommandon du behöver:
#   level.door.is_open            level.door.is_closed
#   level.obstacle.is_blocked
#   level.door.move_up()          level.door.move_down()
#   level.door.stop()
#   level.blocked_lamp.on()
#   wait(4)
#
# Tips: rita ett flödesschema först!

from fabriken import start_level, wait

level = start_level("3-8")

# Skriv din kod här under:
