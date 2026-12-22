# Nivå 4-4: Blinka tio gånger
#
# I 0-3 blinkade du lampan tre gånger genom att kopiera rader.
# Nu ska den blinka 10 gånger. Använd en for-loop!
# Lampan ska vara släckt när du är klar.
#
# Extra: tänd done_lamp när alla blinkningar är klara, inte tidigare.
#
# Kommandon du behöver:
#   level.warning_lamp.on()     level.warning_lamp.off()
#   level.done_lamp.on()
#   wait(0.5)
#
# Så här ser en for-loop ut. Raderna med indrag körs 3 gånger:
#
#   for i in range(3):
#       print("Varv", i)

from fabriken import start_level, wait

level = start_level("4-4")

# Skriv din kod här under:
