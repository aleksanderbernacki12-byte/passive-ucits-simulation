# E10: granskning av händelser

**Händelselistan finns inte ännu. Bara klassningsreglerna finns, och de är inte prövade på en enda riktig SEC-handling.** Inga kurser har påverkat dem. Riktiga krav på träffsäkerhet kan bedömas först vid körning.

## Läget för varje kontroll
| Kontroll | Källa | Läge |
|---|---|---|
| Moder- och dotterbolag | Text i 10-12B, listan från Kanada | **Kod finns, inte verifierad.** 15 par från CRA |
| Utdelningsdag | 8-K, fristående CRA-datum | **Kod finns, inte verifierad.** CRA-dag är skatteuppgift, inte handelsdag |
| Tillkännagivande | Första 10-12B | **Bara inlämningsdag.** Pressmeddelande eller 8-K kan vara tidigare |
| Identifierare | CIK från SEC | **Beskrivet av SEC.** Fältnamn delvis från minnet, och koden stoppar om de saknas |
| Tickerbyten | SEC:s nuvarande tickers och tidigare namn | **Delvis.** Historiska tickers finns inte i svaren jag läst |
| Återanvända tickers | Datumfönster, 739 dubbletter | **Testat på påhittade fall.** Täcker kända exempel som `ADT`, inte bevisat fullt |
| Första handelsdag | Tiingo, datum | **Inte körd.** Handel före utdelning syns som start |
| Försvinnanden | Form 25, 15-12B | **Kod finns, inte verifierad.** Dag är inlämning, inte sista handel |
| Uppköp eller konkurs | Inte klassat | **Saknas.** Krävs senare, och är inte del av spärren |
| Utdelningskvot | Text, senare Form 8937 | **Kod finns, inte verifierad.** Form 8937 ligger hos bolagen, så inte i bulk |
| Klassning | Regler på text | **Bara på påhittade texter** |

## Så byggs listan
1. Hämta `form.idx` för 2014–2021, alltså 32 anrop, i stället för en fråga per bolag.
2. Ta bolag med 10-12B eller 10-12B/A, och behåll första inlämningsdag per CIK. **Bara handlingarna används, aldrig kursdata.**
3. Klassa den senaste versionen av texten.
4. Hämta bolagets SEC-historik, och läs högst tre 8-K efter registreringen för utdelningsdagen.
5. Behåll dagar från 2016-01-01 till 2021-11-30.
6. Spara varje avvisning med skäl.

## Klassningsregler
| Etikett | Regel |
|---|---|
| `spin_off` | Ord om avknoppning, pro rata-utdelning och ägare till moderbolaget |
| `rejected_fund` | Sluten fond eller BDC |
| `rejected_foreign` | Uttalad status som foreign private issuer |
| `rejected_holding_reorganization` | Holdingomstrukturering utan avknoppningsord |
| `rejected_no_distribution` | Ingen utdelning |
| `review_ipo_then_distribution` | Börsintroduktion före utdelning. **Protokollet har särskild regel, så de läses** |
| `review_distribution_without_spin_wording` | Utdelning utan tydliga ord |
| `review_no_exchange`, `review_no_distribution_day` | Börs eller dag saknas |

**Risk:** reglerna letar efter ord och kan släppa igenom riskfaktortext. Bolag som utan formell status är utländska, till exempel irländska, stannar kvar. Det är en tolkning av "utländska emittenter", och den måste prövas på utfallet av de 20 kontrollerna.

## Fristående kontroll
Kanadas tabell är fristående från SEC och valdes inte på utfall. Men den täcker bara godkännanden från 2020, kräver bolagets samtycke och saknar kvoter.

| Tagna bort | Skäl |
|---|---|
| VMware | Var redan noterat, så inget nytt bolag. **Ett 10-12B kan se likadant ut, testa vid körning** |
| EchoStar BSS | Ingen notering |
| Alcon, Essity, Nordic Entertainment | Utländska |

**Fler oberoende listor behövs.** Reuters-sammanställningen är för smal. `stockspinoffs.com` nåddes inte som kalender. Form 8937 kan bekräfta enstaka fall.

## Oförklarade skillnader
| Fall | Vad | Läge |
|---|---|---|
| Victoria's Secret | `VSCO` saknas som aktie | **Oförklarat** |
| Loyalty Ventures | `LYLTQ` har två rader, en på två dagar | **Oförklarat** |
| ADT | Slutar 2020 trots minne om uppköp 2016 | **Oförklarat, kan vara blandade bolag** |
| Time Inc | Klassad som fond | Fel i listan |
| Serier före utdelning | Upp till 19 dagar | Sannolikt handel före start. **Inte bekräftat** |

Vid körning skrivs avvikelser till `reports/edge_e10_gate.json`, och de får inte tas bort.
