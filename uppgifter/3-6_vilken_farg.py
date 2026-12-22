# Nivå 3-6: Vilken färg?
#
# En låda står framför kameran. Tänd rätt lampa:
#   röd låda ("red")     ->  red_lamp
#   blå låda ("blue")    ->  blue_lamp
#   någon annan färg     ->  unknown_lamp
# Bara en lampa får lysa.
#
# Kommandon du behöver:
#   level.camera.color        färgen som text, t.ex. "red"
#   level.red_lamp.on()       level.blue_lamp.on()       level.unknown_lamp.on()
#
# Kom ihåg: ett likhetstecken (=) sparar ett värde, två (==) jämför.

from fabriken import start_level, wait

level = start_level("3-6")

# Skriv din kod här under:
