# Revision av första milstolpen

**Omfattning:** kod, baslinjerapport, experimentlogg och metod vid commit `a04e087`. Kör om med `python audit/check_strategy_a.py` och `PYTHONPATH=src python audit/run_audit.py`. Siffrorna finns i `reports/audit_strategy_a.json`.

**Begränsning:** samma författare skrev motorn och revisionen. Separat kod fångar kodfel, men inte en regel som missförståtts på samma sätt båda gångerna. Ingen utomstående har granskat något, så resultaten är inte oberoende verifierade.

## Resultat
| Fråga | Kontroll | Utfall |
|---|---|---|
| Look-ahead | Framtiden kapad vid 5 datum och förvanskad vid 11 datum, sedan jämförelse av tidigare dagar | Ingen skillnad |
| Slutprovet | Kurser i slutprovet förvanskade i minnet | Resultatet oförändrat. Sista affär 2022-12-30. Inga rader i loggen avser slutprovet |
| SEK-bokföring | Kontanter plus positioner mot kontovärde, samt hela penningflödet | Fel 0,00 kr. Lägsta kassa 8,35 kr |
| Kostnader | Varje affärs pris, courtage och växlingsavgift räknade om från kursen | Fel 0,00 |
| Volymtak | Varje affär mot 10 % av dagens volym | 0 över taket, utom slutlikvidationen |
| Reproducerbarhet | Omkörning av commit `a04e087` | Identisk JSON |
| Separat bokföring | Egen kod med standardbiblioteket, utan projektets kod, daglig logik från rådata | 77 435,68 kr och 179 order, samma som motorn |

## Fel och brister
| # | Fynd | Allvar | Åtgärd | Effekt |
|---|---|---|---|---|
| 1 | Kostnadsmåttet saknade spread och slippage, 1 899 kr | Medel | `Fill.implicit_cost` och `all_in_annual_cost_share` | Strategi A kostar 1,10 % per år i stället för 0,85 %. Rapporten sa "Godkänd" på ett mått som underskattade kostnaden |
| 2 | Ränta beräknades på saldot efter dagens affärer och utdelningar | Låg | Räntan räknas nu först på dagen | Bara känslighetsraden "kontanter ger ränta": 78 310 kr blev 78 313 kr |
| 3 | Courtagegolvet var fast i SEK, inte i EUR som hos IBKR | Låg | `commission_minimum_listing` följer dagens kurs | Ingen på frusen profil. Används i IBKR-profilerna |
| 4 | Tidigare rapport sa att `mypy --strict` var rent, men konfigurationen täckte bara `src` | Låg, men felaktigt rapporterat | Testerna rättade (17 fel) och ingår nu | Inga körresultat påverkas |

Strategi A:s kontroll för kostnad är låst till det gamla måttet och visar fortfarande Godkänd. Med all kostnad hade den också underkänts där, vilket inte ändrar beslutet. Strategi B låses mot all kostnad.

## Svagheter som inte är fel
- **Öppningskurser:** 3 av 179 affärer skedde på en öppning över 3 % från föregående stängning. Fylls allt till stängningskurs blir slutvärdet 75 479 kr i stället för 77 436 kr, ungefär 0,2 procentenheter per år.
- **Delade order:** 13 affärer följer tätt efter en annan i samma fond, vilket kostar högst 429 kr extra i courtage. IBKR behandlar också order över natten som nya, så modellen är rimlig.
- **Växelkurs vid öppning:** motorn använder dagens fixing, som egentligen publiceras senare samma dag. Det gäller priset vid affären och inte signalen, så det är ingen fördel i signalen.
- **Justerad kurs:** `adj_close` från Yahoo är bakåtjusterad med senare utdelningar. Strategierna använder bara kvoter, och dem påverkar justeringen inte. Nivåer får inte användas.
- **Slutprovet är bara orört i den här plattformen.** Tidigare rapporter i samma repo visar perioden 2023–2026, så kännedom om den finns.

## Strategi B
Samma kontroller kördes på den låsta körningen. Se `reports/audit_strategy_b.json` och `reports/audit_strategy_b_ledger.json`.

| Fråga | Utfall |
|---|---|
| Separat bokföring | Slutvärde, kostnader och order lika för sju körningar, inklusive walk-forward |
| Slutprovet | Förvanskade kurser ändrade inget. Inga affärer efter 2022-12-30 |
| Look-ahead | Förvanskad framtid vid 10 datum ändrade inget tidigare |
| Volymtak | Inga affärer över taket |
| Omkörning | Identisk JSON. Efter en ren omstrukturering av walk-forward-urvalet är allt utom kodens kontrollsumma identiskt |

**Avsiktliga fel:** 22 lades in i en kopia av koden, och 7 överlevde först: för kort lookback, kopplingen av tre kontroller, urvalets tidsgräns, kolumnval i `Market.select` och reglerna för jämförelseportföljen. Inget av dem fanns i den riktiga koden. Nya tester fångar nu alla.

**Rapportens kodsumma:** `006bbb58` avser körningen före omstruktureringen. Den körningen behålls, eftersom planen tillåter en enda körning och resultatet är oförändrat.
