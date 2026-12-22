# Fabriken

En liten fabrikssimulator för att lära sig programmera i Python. Eleven skriver kod i Thonny som styr lampor, transportband, pumpar och tankar i ett fabriksfönster, och nivåerna kontrollerar själva om lösningen fungerar.

```python
from fabriken import start_level, wait

level = start_level("1-3")
level.conveyor.start()
wait(3)
level.conveyor.stop()
```

## Innehåll

| Mapp/fil | Vad |
|---|---|
| `fabriken/` | Själva paketet |
| `fabriken/levels/` | Nivåfilerna |
| `uppgifter/` | Startfiler för eleverna (följer med i zip-filen) |
| `losningar/` | Lösningsförslag för läraren (följer **inte** med i zip-filen) |
| `tests/` | Automatiska tester |
| `tools/bygg_zip.py` | Bygger zip-filen till lärplattformen |
| `mallar/`, `EGNA_NIVAER.md` | Mallar och guide för lärarens egna nivåer |
| `LICENSE` | GNU GPL version 3 (följer med i zip-filen som `LICENSE.txt`) |
| `installera_fabriken.py`, `LAS_MIG.txt` | Följer med i zip-filen. Eleven öppnar skriptet i Thonny och trycker F5; det installerar Fabriken och pygame-ce i den Python som Thonny använder |

## Nivåer (version 0.12)

| Nivå | Namn | Pass | Begrepp | Testfall |
|---|---|---|---|---|
| 1-1 | Tänd lampan | 1 | Instruktioner i ordning | 1 |
| 1-2 | Startsekvens | 1 | Instruktioner i rätt ordning | 1 |
| 1-3 | Flytta lådan | 1 | Instruktioner i ordning, vänta | 1 |
| 1-4 | Blinka varningslampan | 1 | Upprepning (förbereder loopar) | 1 |
| 1-5 | Fyll på tid | 1 | Vänta en uträknad tid | 1 |
| 1-6 | Stopp vid stationen | 1 | Längre följd av instruktioner | 1 |
| 1-7 | Öppna porten | 1 | Längre följd av instruktioner | 1 |
| 1-8 | Hissen upp och ner | 1 | Längre följd, räkna ut väntetider | 1 |
| 2-1 | Celsius till Fahrenheit | 2 | Variabler, en formel | 5 |
| 2-2 | Tankens nivå i procent | 2 | Variabler, beräkningar | 5 |
| 2-3 | Två tankar | 2 | Summa, medelvärde, parenteser | 5 |
| 2-4 | Skala givarsignalen | 2 | Skalning 4–20 mA | 5 |
| 2-5 | Fyll tanken | 2 | Beräkningar med enheter | 4 |
| 2-6 | Töm till rätt nivå | 2 | Beräkningar med enheter (2-5 åt andra hållet) | 4 |
| 2-7 | Rätt sträcka | 2 | Tid = sträcka / hastighet, mm och m | 4 |
| 2-8 | Blanda efter recept | 2 | Andelar, flera beräkningar i följd | 5 |
| 3-1 | Grindvakten | 3 | if/else | 2 |
| 3-2 | Tvåhandsmanöver | 3 | `and` (seriekopplade kontakter) | 6 |
| 3-3 | Får bandet starta? | 3 | `or` och `not` (parallellkopplade kontakter) | 4 |
| 3-4 | Nivålarm | 3 | if/elif/else, gränsvärden | 5 |
| 3-5 | Vilken färg? | 3 | if/elif/else, jämföra text | 3 |
| 3-6 | Fyll vid behov | 3 | if + beräkningar | 4 |
| 3-7 | Hand eller auto | 3 | `and` och `or` tillsammans | 6 |
| 3-8 | Smart port | 3 | if/elif/else med flera rader i varje gren | 4 |
| 4-1 | Blinka tio gånger | 4 | Första for-loopen | 1 |
| 4-2 | Räkna lådor | 4 | for-loop, räknare | 3 |
| 4-3 | Fyll tills det räcker | 4 | while-loop som väntar på ett villkor | 4 |
| 4-4 | Pressa en serie | 4 | for-loop med variabelt antal, while | 4 |
| 4-5 | Packa kartonger | 4 | Loop i loop | 2 |
| 4-6 | Sortera lådor | 4 | Loop med if inuti | 5 |
| 5-1 | Blinka med en funktion | 5 | Första egna funktionen, parametrar | 1 |
| 5-2 | Tre ugnar | 5 | Funktion med `return` | 3 |
| 5-3 | Två pressar | 5 | Funktion som returnerar True/False | 5 |
| 5-4 | Skala alla givare | 5 | Funktion med flera parametrar | 4 |
| 5-5 | Fyll tre tankar | 5 | Funktion som styr komponenter | 3 |
| 5-6 | Pump med hysteres | 5 | Egen funktion med parametrar och `return`, två gränsvärden | 4 |
| 6-1 | Medel och max | 6 | Lista, summa, medel, max | 4 |
| 6-2 | Färglistan | 6 | Tom lista, `append()`, räkna | 4 |
| 6-3 | Hitta tre fel | 6 | Felsökning (syntaxfel, körfel, logikfel), index | 4 |
| 6-4 | Orimliga mätvärden | 6 | Plocka ut värden ur en lista | 5 |
| 6-5 | Tre tankar | 6 | Felsökning (startfilen har tre fel), listor, funktioner | 3 |
| 6-6 | Pumpfel och kabelbrott | 6 | Upptäcka fel, larm, tidmätning | 5 |
| 7-1 | Trafikljus | 7 | Sekvens med stegvariabel och tid | 2 |
| 7-2 | Blandningsprocess | 7 | Sekvens i flera steg, kunna avbrytas | 4 |
| 7-3 | Garageport | 7 | Tillståndsmaskin, ändlägesgivare, hinder | 6 |
| 8-1 | Sorteringslinje (projekt) | 8 | Drifttillstånd, funktion med parametrar, räkna | 4 |
| 8-2 | Tvåpumpssystem (projekt) | 8 | Hysteres, växling, hjälppump, pumpfel, funktioner | 4 |
| 8-3 | Hiss med tre våningar (projekt) | 8 | Tillståndsmaskin, lista som kö, tid. Rekord: tid för tre anrop | 4 |
| P-1 | Start och stopp | – | Frivillig PLC-extra, scanläge: självhållning | 5 |
| P-2 | Räkna lådor med flank | – | Frivillig PLC-extra, scanläge: positiv flank, räknare | 3 |
| P-3 | Fördröjd start | – | Frivillig PLC-extra, scanläge: timer med `io.time` | 4 |
| S-1 | Sandlådan | – | Fri lek, alla komponenter (skriptläge) | – |
| S-2 | PLC-sandlådan | – | Fri lek i scanläget | – |

Första siffran är passet och den andra är ordningen, med de lättaste nivåerna först. Pass 1–3 har 8 nivåer var och pass 4–6 har 6 var.

## Snabbtest, stjärnor och tips

När eleven trycker F5 körs programmet först mot alla nivåns testfall, var och ett i en egen process, utan fönster och mycket snabbare än verklig tid (normalt under en sekund). Resultatet skrivs ut i Thonny och visas i panelen. Sedan öppnas fönstret med det första testfallet som misslyckades (eller ett slumpvis valt om allt gick bra), så att eleven *ser* felet.

- ★ alla vanliga testfall klaras
- ★★ även kantfallen (testfall med `stars=2`) klaras
- ★★★ även extrauppgifterna (mål med `optional=True`) klaras

Tipsen låses upp ett i taget: efter första misslyckade försöket visas tips 1, efter andra tips 2, osv.

Framstegen sparas i `%APPDATA%\Fabriken\framsteg.json` och visas på nivåkartan (`uppgifter/00_nivakarta.py` eller `python -m fabriken`). Nivåkartan visar vilken nivå som är "NÄSTA" men låser inga nivåer – elever som missat ett pass ska kunna hoppa direkt till rätt nivå.

## Effekter, ljud och rekord

- **Effekter:** konfetti när nivån är klar, plask när tanken svämmar över, damm när en låda hamnar på golvet och golvet som skakar när något går fel. Effekterna ritas bara i fönstret och påverkar aldrig simuleringen eller snabbtestet (`effects.py`).
- **Ljud:** korta ljud som skapas i programmet (ingen ljudfil eller numpy behövs). **M** i fönstret stänger av ljudet; `FABRIKEN_SOUND=0` stänger av det helt. Saknas ljudkort blir det tyst.
- **Rekord:** en nivå kan ha ett rekord att tävla om med `level.score(...)` (se 8-3). Eleven ser sitt resultat och sitt rekord efter snabbtestet. Klassöversikten visar en topplista från elevernas inlämnade filer.

## Klicka och prova (omkörning vid klick)

I 3-1, 3-2, 3-3, 3-7, 3-8 och 5-3 körs elevens program en gång uppifrån och ner. När man klickar på en grind, knapp, omkopplare eller ett hinder i fönstret börjar testfallet om med de nya lägena, och **programmet körs igen från början**. Eleven behöver inte ändra något i sin kod. Målen i panelen visar om programmet gjorde rätt i det nya läget.

- Allt annat i nivån börjar också om, t.ex. portens läge och tankens nivå. Utskrifter med `print()` kommer en gång per körning.
- Klickar man medan programmet fortfarande arbetar (t.ex. `wait(4)` i 3-8) körs det om när det är klart.
- Ett program med egen `while True:` körs aldrig om. Det läser ju av givarna själv.
- Högerklick på en knapp håller den intryckt, så att man kan hålla in två knappar i 3-2.
- Klicken påverkar inte stjärnorna. De kommer från snabbtestet.

Koden finns i `fabriken/rerun.py`. En nivå slår på det med `level.rerun_on_click(update)`.

## Loopar som styr hela tiden (pass 5–8)

Nivåerna 5-6, 6-5, 6-6 och alla i pass 7–8 pågår en viss tid och ska reagera på knappar och givare. Programmet är en vanlig `while`-loop:

```python
from fabriken import start_level, wait

level = start_level("5-6")

while True:
    if level.tank.level < 300:
        level.pump.start()
    if level.tank.level > 700:
        level.pump.stop()
    wait(0.05)
```

- `wait(0.05)` sist i loopen låter fabriken gå vidare. Saknas den hinner programmet inte med, och då säger snabbtestet det i sin förklaring. `wait(0.1)` går också bra.
- `level.time` är sekunder sedan nivån startade och används för att mäta tid utan att stanna loopen.
- `pusher.push()` väntar tills kolven är tillbaka (0,6 s). Operatören i 8-1 håller därför in stoppknappen i en sekund.
- 7-1 går att lösa med bara `wait(5)`, `wait(2)` och så vidare, men då blir det två stjärnor. Extrauppgifterna i 7-1 och 7-2 (nattläge, avbryt) kräver att programmet kan reagera mitt i ett steg.

## Scanläget (frivilligt extramaterial)

Scanläget ingår inte i kursen, men finns kvar i P-1 till P-3 och S-2 för den som vill se hur en PLC arbetar.

Nivåer med `mode="plc"` körs med `run_plc` i stället för `start_level`:

```python
from fabriken import run_plc

def scan(io, mem):
    mem.motor = (io.start_button or mem.motor) and not io.stop_button
    io.conveyor = mem.motor

run_plc("P-1", scan)
```

- `scan(io, mem)` körs var 50:e millisekund (simulerad tid): ingångar läses → `scan` körs → utgångar skrivs.
- `io` är processavbilden. Signalerna skapas automatiskt från komponenternas namn, och får Siemens-adresser i den ordning de finns i nivåfilen (I0.0 …, Q0.0 …, IW64, QW80). Knappar, fotoceller och grindar blir digitala ingångar, nivågivare analoga ingångar; lampor, band, pumpar, ventiler, pressar och kolvar digitala utgångar; displayer analoga utgångar. Utgångar behåller sitt värde mellan scanningarna, precis som i en PLC.
- `mem` är elevens minne. Allt som inte fått något värde är `False` (som nollställt M-minne), så `mem.count + 1` fungerar direkt.
- `io.time` är simulerad tid i sekunder (för timers).
- PLC:n ritas på golvet (rutorna x ≥ 12 ska därför lämnas tomma i PLC-nivåer) med alla in- och utgångar och minnet, live.
- **Paus** (mellanslag), **stega en scan** (S eller högerpil) och **fart** 1× / ¼× / 1 scan per sekund (F) – även som knappar i PLC:n. Högerklick på en tryckknapp låser den intryckt, så att man kan stega medan den hålls in.
- **Cykeltidsövervakning:** blir en scan inte klar inom 1 sekund (t.ex. en `while`-loop som väntar) går PLC:n i STOPP med en förklaring. Övervakningen stängs av när Thonnys debugger används, så att man kan stega in i `scan`.
- Fel i `scan` (t.ex. stavfel i `io.conveyer`) sätter PLC:n i STOPP, slår av alla utgångar och skriver felet med radnummer i Thonny.

## Komponenter

| Klass | Eleven använder |
|---|---|
| `Lamp` | `on()`, `off()`, `is_on` |
| `Button` | `is_pressed`, `wait_for_press()` (trycks med musen) |
| `Conveyor` | `start()`, `stop()`, `is_running` |
| `PhotoSensor` | `is_active`, `wait_for_box()`, `wait_for_clear()` |
| `Tank` | `level` (liter), `capacity` |
| `Pump` | `start()`, `stop()`, `is_running` (startad), `has_flow` (ger verkligen vatten), `flow` (l/min) |
| `LevelTransmitter` | `ma` (4–20 mA) |
| `Display` | `show(värde)`, `value` |
| `Gate` | `is_closed` (klicka i fönstret för att öppna/stänga) |
| `Press` | `start()`, `is_running` |
| `Valve` | `open()`, `close()`, `is_open`, `flow` |
| `ColorSensor` | som `PhotoSensor` + `color` (`"red"`, `"blue"`, `"brown"`). Scanläge: även `<namn>_color` |
| `Pusher` | `push()` (väntar tills kolven är tillbaka), `is_out` |
| `Bin` | `count` |
| `Carton` | `count`, `wait_for_box()`, `replace()` |
| `Switch` | `is_on` (vrids med musen) |
| `Door` | `move_up()`, `move_down()`, `stop()`, `is_open`, `is_closed`. Scanläge: `<namn>_motor_up`, `<namn>_motor_down`, `<namn>_is_open`, `<namn>_is_closed` |
| `ObstacleSensor` | `is_blocked` (hinder ställs dit med musen) |
| `Mixer` | `start()`, `stop()`, `is_running` |
| `Elevator` | `move_up()`, `move_down()`, `stop()`, `floor` (1, 2 … eller `None` mellan våningarna). Scanläge: `<namn>_up`, `<namn>_down`, `at_floor_1` … `at_floor_N` |
| `Stopwatch` | Används bara i nivåfiler, för rekord (`level.score`) |
| `Box`, `BoxFeeder`, `TargetZone`, `Cabinet`, `Fence`, `TrafficLight` | Används bara i nivåfiler |

**Felinjektion** (i ett testfalls `setup` eller med `seq.do(...)` under testet): `pump._broken = True` (pumpen går inte fast den fått startsignal), `photo_sensor._stuck = True/False` (givaren har fastnat), `level_transmitter._fault_ma = 0.0` (kabelbrott), `door._broken = True`. Se `6-6_pumpfel_och_kabelbrott.py`.

## Egna nivåer

En nivå är en Python-fil som heter `<id>_<namn>.py` och skapar en variabel `level`. Se filerna i `fabriken/levels/` som exempel – `3-2_tvahandsmanover.py` visar testfall (`level.scenario(...)`), mål, kantfall och tips.

I nivåer med styrande loopar (pass 5–8) och i scanläget beror rätt svar på *när* saker händer. Där används en testsekvens (`fabriken/sequence.py`, se `7-3_garageport.py`): en operatör som trycker på knappar vid bestämda tider (`seq.press`, `seq.hold`, `seq.do`) och kontroller (`seq.check`, `seq.check_during`, `seq.check_within`, `seq.always`). Kontrollerna visas i panelen och bockas av medan testet går. Egna signaler i scanläget läggs till med `level.io_input(...)` / `level.io_output(...)`. Lägg egna nivåer i en mapp `nivaer` bredvid elevens program, eller ange en mapp i miljövariabeln `FABRIKEN_NIVAER`.

**Mallar och guide:** se [EGNA_NIVAER.md](EGNA_NIVAER.md) och [`mallar/`](mallar/). Kontrollera en nivå med `python -m fabriken.kontrollera <nivåfil> [lösning.py]`.

## Lärarverktyg

- **Elevernas framsteg:** eleven kör `uppgifter/00_exportera_framsteg.py`, skriver sitt namn och lämnar in filen `framsteg_<namn>.json` på lärplattformen.
- **Klassöversikt:** samla filerna i en mapp och kör `python -m fabriken.klassoversikt <mapp>`. Det skapar `klassoversikt.html` (stjärnor per elev och nivå, öppnas i webbläsaren) och `klassoversikt.csv` (för Excel). Lärarens egna nivåer får egna kolumner. Nivåer med rekord får en topplista under tabellen – bra att visa på projektorn.

## För utvecklare

```powershell
python -m pip install -e .
python -m pip install pytest
python -m pytest tests
python tools/bygg_zip.py
```

Miljövariabler för test och skärmbilder: `FABRIKEN_HEADLESS=1` (inget fönster), `FABRIKEN_SPEED=10` (snabbare), `FABRIKEN_AUTOCLOSE=1` (stäng när nivån är avgjord), `FABRIKEN_TIMEOUT=30` (sim-sekunder), `FABRIKEN_SCREENSHOT=fil.png`, `FABRIKEN_SCREENSHOT_AT=2.5`, `FABRIKEN_QUICKTEST=0` (hoppa över snabbtestet), `FABRIKEN_SCENARIO=2` (visa ett visst testfall), `FABRIKEN_DATA=mapp` (var framstegen sparas), `FABRIKEN_SOUND=0` (inget ljud).

### Hur det fungerar

I scanläget (`plc.py`) körs elevens `scan` i huvudtråden – så att Thonnys debugger fungerar – medan simuleringen i fönstrets tråd ber om en scan var 50:e ms och väntar tills den är klar. Simuleringen och elevens kod turas alltså om, och resultatet blir detsamma i snabbtestet som i fönstret.

Snabbtestet (`quicktest.py`) startar elevens program igen i en ny process per testfall med `FABRIKEN_TESTMODE=1`. Där körs simuleringen utan fönster så fort det går; efter varje väntan i elevens program pausar simuleringen tills programmet kommit fram till nästa väntan, så att resultatet blir detsamma som i fönstret. `time.sleep()` byts ut mot simulerad tid i testprocessen.

Fabriksfönstret körs i en egen tråd. Elevens program körs i huvudtråden, uppifrån och ner, och kommandon som `wait(3)` blockerar tills simuleringen har gått 3 sekunder. Simuleringen (`engine.py`) och komponenterna (`components.py`) vet inget om grafik – allt ritande finns i `render.py`. Därför kan testerna köra simuleringen utan fönster.

## Licens

Copyright (C) 2026 Yrgo, högre yrkesutbildning Göteborg

Fabriken är fri programvara: du får sprida och ändra den enligt villkoren i GNU General Public License version 3, som den publicerats av Free Software Foundation. Programmet sprids i hopp om att det ska vara användbart, men UTAN NÅGON GARANTI. Hela licenstexten finns i [LICENSE](LICENSE).

Fabriken använder [pygame-ce](https://github.com/pygame-community/pygame-ce), som har licensen LGPL (version 2 eller senare) och går att kombinera med GPL v3. pygame-ce följer inte med i zip-filen, utan hämtas från PyPI vid installationen. Den som bygger ett paket där pygame-ce ingår, t.ex. en exe-fil, måste också följa licenserna för pygame-ce och de bibliotek som följer med det (bland annat SDL).
