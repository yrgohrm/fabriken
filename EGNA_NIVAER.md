# Egna nivåer i Fabriken

En nivå är en vanlig Python-fil. Det enklaste sättet att göra en egen är att kopiera en mall i
[`mallar/`](mallar/) eller en befintlig nivå i [`fabriken/levels/`](fabriken/levels/) och ändra i den.

## 1. Skapa nivåfilen

- Filnamnet ska vara `<id>_<namn>.py`, t.ex. `3-5_nodstopp.py`, och id:t ska vara samma som i `Level(id="3-5", ...)`.
- Id som börjar med en siffra hamnar i det passet på nivåkartan. Andra id (t.ex. `X-1`) hamnar under "Övrigt".
- Nivåkartan sorterar efter numret. Med `Level(..., order=1.5)` hamnar nivån i stället mellan nummer 1 och 2 i passet.
- Vanlig nivå (alla pass): utgå från [`mallar/X-1_min_skriptniva.py`](mallar/X-1_min_skriptniva.py).
- Nivå som pågår en viss tid, med en operatör som trycker på knappar: se `fabriken/levels/7-3_garageport.py`.
- PLC-nivå (frivilligt extramaterial): utgå från [`mallar/X-2_min_plcniva.py`](mallar/X-2_min_plcniva.py). Lämna rutorna x ≥ 12 tomma, för där ritas PLC:n.

## 2. Delarna i en nivå

| Del | Vad | Exempel |
|---|---|---|
| Komponenter | Det som finns på golvet. Namnen blir `level.namn` i skriptläget och `io.namn` i scanläget. | `level.add(Lamp("red_lamp", 11, 6, color="red"))` |
| Testfall | Varje testfall körs i snabbtestet. `setup()` ställer in startläget. `stars=2` = kantfall. | `level.scenario("Precis 500 liter", setup, stars=2)` |
| Mål | Skriptläget: alla mål ska vara uppfyllda i 1,5 s. `optional=True` = extrauppgift (⭐⭐⭐). | `level.goal("Lampan lyser", lambda: lamp.is_on)` |
| Misslyckanden | Testfallet misslyckas direkt. | `level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)` |
| Testsekvens | Båda lägena: operatör + kontroller över tid. | `seq.press(...)`, `seq.check(...)`, `seq.always(...)` |
| Tips | Visas ett i taget efter misslyckade försök. | `level.hint("Använd if och else.")` |
| Omkörning vid klick | För nivåer med knappar eller grindar där programmet körs en gång. Programmet körs igen när man klickar. `update()` räknar ut vad som är rätt i det nya läget. | `level.rerun_on_click(update)`, se `3-1_grindvakten.py` |
| Rekord | Valfritt: ett värde att tävla om, t.ex. tid. Läses av när ett visst testfall är klart. | `level.score("Tid", "s", lambda: watch.time, scenario="Snabbt")` |

Komponenterna finns i [`fabriken/components.py`](fabriken/components.py) och listas i [README.md](README.md#komponenter).
Felinjektion (trasig pump, givare som fastnat, kabelbrott) beskrivs också där.

Rekord mäts ofta med ett osynligt stoppur: `watch = level.add(Stopwatch(lambda: villkor))` ger
`watch.time` = tiden då villkoret först blev sant. Se `fabriken/levels/8-3_hiss.py`.

**Stjärnor:** ⭐ alla vanliga testfall klaras · ⭐⭐ även kantfallen · ⭐⭐⭐ även extramålen.

## 3. Kontrollera nivån

```
python -m fabriken.kontrollera mallar/X-1_min_skriptniva.py
python -m fabriken.kontrollera mallar/X-1_min_skriptniva.py min_losning.py
```

Den första raden kontrollerar att nivån går att ladda, att allt ligger på golvet och att testfallen går att
starta. Den andra kör dessutom snabbtestet med din lösning – en bra lösning ska få tre stjärnor. Skriv
gärna också en *felaktig* lösning och kontrollera att den INTE klarar nivån.

## 4. Dela ut nivån

1. Lägg nivåfilen i `uppgifter/nivaer/` och en startfil för eleverna i `uppgifter/` (se [`mallar/startfil_plc.py`](mallar/startfil_plc.py)).
2. Bygg en ny zip: `python tools/bygg_zip.py`. Nivån kommer med automatiskt och syns på nivåkartan.

Eleverna kan också få bara de två filerna och lägga dem i sina egna `uppgifter/` och `uppgifter/nivaer/`.
