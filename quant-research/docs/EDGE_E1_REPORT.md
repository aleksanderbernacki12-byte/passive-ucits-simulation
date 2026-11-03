# E1: ex-utdelning på ISK, forskningsrapport

**E1 är avvisad i testad konfiguration. Inget tecken på en handelsbar fördel.** 0 av 10 strategikriterier klarades. De två datakriterierna klarades.

Det här är ett empiriskt avvisat resultat, inget misslyckande. Hypotesen hade en tydlig mekanism, och testet kunde säga nej.

## Svar på hypotesen
Köp i slutauktionen dagen före ex-dagen, sälj i slutauktionen på ex-dagen, utan skatt på utdelningen.

| Mått, 2010–2022, 281 händelser i 40 aktier | Värde |
|---|---:|
| Brutto mot marknaden, per affär | **−0,12 %** |
| t, årsgrupperat | −0,55 |
| 95 % intervall över år | −0,30 % till +0,18 % |
| Median drop-off-kvot | 1,05 |
| Kostnad per runda, bas | 0,476 % |
| Netto bas | −0,60 % (t −4,87) |
| Netto stress | −0,90 % |
| Positiva år, netto | 1 av 13 |
| Kapital 100 000 kr, per år | −5 716 kr |

**Vad det betyder:** kursen föll i snitt med hela utdelningen. Skatteskillnaden syns inte som en fördel i de här bolagen under den här perioden. Det stämmer med Daunfeldts tidigare svenska resultat, och inte med uppsatsen från SSE.

**Även utan courtage:** kostnaden 0,20 % ligger över den övre gränsen 0,18 %. Tillfälliga courtagefria erbjudanden räcker alltså inte.

## Kriterier
| Kod | Krav | Utfall | Klarat |
|---|---|---:|---|
| D1 | Minst 30 aktier, 200 händelser | 40, 281 | Ja |
| D2 | Minst 95 % rätta datum | 95 % (19 av 20) | Ja, på gränsen |
| G1 | Brutto positiv, t ≥ 3 | −0,12 %, t −0,55 | Nej |
| G2 | Netto positiv, t ≥ 2 | −0,60 % | Nej |
| G3 | Stress positiv | −0,90 % | Nej |
| G4 | Båda perioder positiva | −0,36 %, −0,77 % | Nej |
| G5 | Minst 70 % positiva år | 7,7 % | Nej |
| G6 | Växer med D/P | Lutning −0,21, t −1,69 | Nej |
| G7 | Median drop-off under 1 | 1,05 | Nej |
| G8 | Falska datum rena | −0,06 %, t −1,75, men jämförs mot negativt utfall | Nej |
| G9 | Inte koncentrerad | −0,68 %, −0,69 % | Nej |
| G10 | 1 000 kr per år, drawdown högst 15 % | −5 716 kr, 77 % | Nej |

Hela utfallet per år finns i [edge_e1_evaluation.md](../reports/edge_e1_evaluation.md).

**G8 är formellt underkänd eftersom kravet jämför mot en positiv effekt.** Falska datum visar inget avvikande i sig, så det är inget tecken på ett mätfel.

## Datafelen var det viktigaste fyndet
Utan rättningen hade samma test gett **+0,37 %** brutto i 414 händelser, med rättningen −0,12 % i 281. Det hade sett ut som en fördel i linje med forskningen. Se [datagenomförbarhet](EDGE_DATA_FEASIBILITY.md).

Felen hittades före körningen, och tillägget låstes i `381f770` innan något utfall fanns.

## Motbevisning
### Kan avvisningen vara fel?
| Invändning | Prövning | Slutsats |
|---|---|---|
| Kodfel | Separat stdlib-räkning, `audit/check_edge_e1.py`: samma antal, medel, t och kostnad, största skillnad under 1e−15 | Avvisad som förklaring |
| Datafel gör utfallet för dåligt | Utan de 20 % sämsta händelserna: +0,47 %, fortfarande under kostnaden 0,476 %. Stickprovet visade ett fel på 20 | Mycket osannolikt |
| Fel period | 2010–2019: +0,03 % | Ändrar inget. 2021–2022 drar ned, men hela perioden täcker inte kostnaden |
| Fel likviditetsnivå | Omsättning över 50 miljoner kronor: −0,18 % | Ingen förbättring |
| Fel utdelningsnivå | D/P från 0 %: −0,11 %. Hög halva −0,22 %, låg −0,02 % | Tvärtom mot hypotesen |
| Marknadsexponering | Beta 1,06, alfa −0,13 % | Inte förklaringen |
| Större position | 100 000 kr: −0,46 % | Otillräckligt |
| Bolag som saknas | Överlevarbias drar sannolikt inte utfallet nedåt i någon större grad, men det är obevisat | Kvarstår |

### Svagaste antagandena
1. **Urvalet efter filtret.** Bolag med senare avknoppning eller emission föll bort före den händelsen, till exempel Atlas Copco, Sandvik, SCA och Securitas under stora delar av perioden. **Resultatet gäller alltså inte hela börsen.** En professionell skeptiker börjar här, och kan bara prövas med riktiga historiska kurser.
2. **Beloppen.** Bara 19 belopp i stickprovet och 7 stora är kontrollerade. Ett fel hittades. Fel i små händelser kan finnas kvar, i båda riktningar.
3. **Slutkurser från Yahoo.** Antas vara slutauktionens pris. Inte kontrollerat.
4. **Bara stora och medelstora bolag.** Det säger inget om småbolag, där uppsatsen kan ha fångat något annat. Skillnaden mot uppsatsens +0,698 % är **inte förklarad**.
5. **Bolagsrapporter på samma dag.** Flera extremer sammanfaller troligen med kvartalsrapporter. Ger brus, inte en riktning, men jag har inte kontrollerat det.

### Övriga fel att granska
- **Läckage:** filter från `t−2` eller tidigare, test på syntetisk data. Snapshot slutar 2022-12-30.
- **Multipla test:** ett huvudtest, ingen justering. Hela projektet har prövat många idéer, därför t ≥ 3.
- **Avvikelse från planen:** A5 begärde kontroll av de 20 bästa händelserna. **Inte utförd,** eftersom rättning bara kan sänka ett redan negativt utfall. Listan finns i [edge_e1_adversarial.json](../reports/edge_e1_adversarial.json).
- **Tidigare kunskap:** jag hade läst forskningen, och stickprov och datakontroller visade kursnivåer och utdelningar men inga ex-dagsutfall.

## Ett oväntat mönster, inte ett resultat
Köp i slutauktionen före ex-dagen och försäljning i öppningen gav **+0,34 % rått** (år-t 7,8). Kontroll på andra dagar i samma aktier och månader: +0,09 %. Under ex-dagen föll kursen sedan −0,45 %, mot −0,01 % på kontrolldagarna.

**Det här är inte en upptäckt:**
- Mönstret hittades i efterhand, under en känslighetskontroll.
- Yahoos öppningskurser är inte kontrollerade. Mönstret kan vara ett datafel, till exempel öppningskurser som inte speglar utdelningen.
- Inte justerat för marknaden.
- 0,34 % är ändå under baskostnaden 0,476 %.

Det registreras som idé E7, utan något stöd ännu. Det behöver riktiga öppningspriser och en ny period.

## Reproducera
```bash
.venv/bin/quant-research --root . edge-e1 E1-20261103T233356   # skriver rapport och lägger till en rad i loggen
python3 audit/check_edge_e1.py
PYTHONPATH=src .venv/bin/python audit/adversarial_e1.py
```
Kursfilerna ligger utanför Git och finns bara lokalt, precis som tidigare.

**Slutprov och framåttest:** inget av dem körs, eftersom E1 inte klarade kriterierna. Data från 2023 är inte hämtad.
