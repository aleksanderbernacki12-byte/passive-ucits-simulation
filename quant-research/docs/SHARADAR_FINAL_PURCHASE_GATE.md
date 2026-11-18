# Sharadar: slutlig köpspärr

**2026-11-17, slutkontroll före köp. Beslut: PURCHASE NOT READY.** Inget är köpt, ingen betald data är hämtad och ingen avkastning är läst. Nästa beslut gäller bara om datan ska köpas. Ingen ny hypotes ingår.

**E14 är uppskjuten (ditt beslut 2026-11-18).** Köpförberedelsen gäller E12 och E15. Hämtningen från SEC är stoppad, och de 9 213 sparade huvudena ligger kvar om E14 tas upp igen.

## Hinder som återstår
| # | Hinder | Vem | Hur det löses |
|---|---|---|---|
| B1 | **Licenskontot `qrlicensed` finns inte** (`id qrlicensed` → no such user). Säkerhetsspärren räknas därför inte som klarad | Du | Kör `audit/sharadar_isolation_setup.sh` och `audit/sharadar_isolation_verify.sh`. Alla rader ska vara OK, och Claude Code ska nekas kanariefilen |
| B2 | **Inget skriftligt ja på egen handel** (fråga 1). Utan det är svaret NO-GO, eftersom syftet med forskningen är egen handel | Du | Skicka mejlet i [licensfrågorna](SHARADAR_LICENSE_QUESTIONS.md) |
| B3 | **CIK i `TICKERS.secfilings` är inte bekräftat.** TICKERS har ingen CIK-kolumn enligt sharadar.com/docs/tickers. Utan CIK går ingen händelse att koppla, eftersom kopplingen aldrig görs på symbol | Du och Sharadar | Fråga 6 i mejlet, och schemakontrollen på det fria provet (runbooken steg 0.7). **Säger `cik_in_secfilings` fail: köp inte** |
| B4 | **C1:s nämnare för E15.** SEC-listan innehåller registrerade bolag som inte är börsnoterade. De räknas som `absent` och fäller C1 av definitionsskäl, inte på grund av datakvaliteten. T14 löser det bara för bolag som Sharadar listar som en annan värdepapperstyp | Ditt beslut, före data | **Förslag:** för E15 räknas C1 på händelser från bolag som SEC klassar som accelererade filers (afs LAF/ACC). De har minst 75 miljoner dollar i fritt börsvärde och är nästan alltid börsnoterade (antagande, inte provat). Urvalet bestäms ur SEC-data, utan Sharadar, så det blir inte cirkulärt. Gränsen 95 % behålls. Alternativet är att stryka E15 och bara köra E12 |
| B5 | **Löst genom beslut:** E14 är uppskjuten, eftersom SEC begränsade hämtningen även vid ett anrop per sekund. E12 och E15 är klara | — | — |
| B6 | Pris och plan är inte bekräftade på dagen för köp | Du | sharadar.com/subscribe |

E12 kan köras utan B4. **Ett köp som bara gäller E12 kräver alltså B1, B2, B3 och B6. Ska E15 ingå krävs också beslut om B4.**

E14 körs inte, men den frysta gränsen z = 3,236 för tre hypoteser behålls. Det är den försiktiga tolkningen och ändrar ingen tröskel.

## Svar på de sju punkterna i slutkontrollen
| # | Punkt | Utfall |
|---|---|---|
| 1 | SEC-listorna är fullständiga, går att återskapa och har rätt tidsstämplar | **E12: ja.** 11 059 rader, inga utanför perioden, inga på helgdagar och inga dubbletter. Byggd två gånger med samma SHA-256 (`bba1f9f2…`). Dagen är SEC:s inlämningsdag, och inträdet sker nästa handelsdag. **E15: ja.** 6 586 rader, inga utanför perioden, inga på helgdagar och inga dubbletter. Byggd två gånger ur samma SEC-filer med samma SHA-256. Tidsstämpeln är SEC:s acceptanstid. **E14: uppskjuten** (B5). Kontrollen görs med `sharadar-event-summary` |
| 2 | Antalen redovisas var för sig | Se tabellen nedan |
| 3 | Styrkan tar hänsyn till överlapp, klustring per emittent och realistisk volatilitet | **Ja, efter tilläggen T11–T13** (före data, gränserna oförändrade): placebon följer emittentens upprepningar, månaderna räknas om till effektivt oberoende, och σ_m skalas med volatiliteten före händelsen. Före tilläggen underskattades σ_m. Begränsningen kvarstår: placebon mäter inte strategins egen residual |
| 4 | Syntetisk implementation, och oprövade schemaantaganden | **Implementationen är komplett och testad.** 715 tester, `mypy --strict` och `verify_closure` gröna. Oprövade antaganden U3–U9 finns i beredskapsdokumentet. Det kritiska är U3 (CIK) |
| 5 | Kontot är skapat och provat innan säkerhetsspärren godkänns | **Nej** (B1). Säkerhetsspärren är inte godkänd |
| 6 | Ingen licensdata och inga skyddade slutsatser kan exporteras av misstag | **Ja, i koden.** Två nya skydd: positionsantal räknas som §8-fält, eftersom de annars avslöjar täckningen tillsammans med de offentliga SEC-antalen, och schemakontrollen skriver bara fasta ord. Kvar finns en svag indirekt kanal via σ_m (se arkitekturdokumentet). Du läser exporten innan Claude ser den |
| 7 | Frysta gränser och tidigare beslut är oförändrade | **Ja.** `config/sharadar_gates.toml` är orörd sedan `b6a1884`. Tilläggen T11–T15 gjordes före data och gör P1 strängare, aldrig mildare. T14 och T15 rättar definitioner |

## Antal, var för sig
| | E12 | E14 | E15 |
|---|---|---|---|
| Råa signaler ur SEC | 11 059 kluster 2006-01-03 till 2022-09-15 | 18 878 första SC 13D 2010–2022 (accessioner). Huvuden hämtade för 9 213 | 6 586 i toppdecilen, 2013-05-01 till 2022-12-28 |
| Unika emittenter | 4 145. Högst 26 händelser per emittent | Väntar | 2 356. Högst 28 händelser per emittent |
| Kopplingsbara värdepapper | Kan bara mätas med Sharadar. E12-G2: 97,5 % av börsnoterade rörelsebolag täckta. Huvuduniversum cirka 10 400 (94 %) efter fonder och OTC | Okänt | Kan bara mätas med Sharadar. 95 % av händelserna kommer från bolag som någon gång varit accelererade filers |
| Väntade köpbara portföljhändelser | Cirka 10 100 (11 059 × 0,94 × 0,975). Inga upprepningar inom 63 dagar | Väntar | Högst 6 586. 267 (4,1 %) upprepar emittenten inom 60 dagar |
| Effektiva oberoende observationer | 201 månader med positioner, i snitt cirka 159 samtidiga. 2 294 effektiva emittenter (Σn)²/Σn². Testet är en tidsserie, så avgörande är T_eff = månader × (1−ρ)/(1+ρ), som mäts i placebon (T12) | Väntar | 116 månader med positioner mot planerade 131, i snitt cirka 155 samtidiga. 1 382 effektiva emittenter. T12 gör P1 strängare på grund av de färre månaderna |

Positionsantalen ovan bygger på en kalender med bara vardagar, utan helgdagar, och är ungefärliga. Andelen accelererade filers räknar bolag som haft den statusen i någon rapport 2009–2022, inte just vid händelsen.

## Vad ett köp ger, om hindren löses
- MDE före köpet: 3,5–6,3 % (E12), 4,1–7,2 % (E14) och 4,4–7,8 % (E15) per år, mot gränsen 5 %. T12 och T13 kan bara höja dem.
- Ett NO-GO för alla tre är fullt möjligt, och även det är ett avgörande svar.
- Ett lönsamhetstest kräver ditt separata beslut och en egen förregistrering, och det görs inom samma månad.
