# E9-G1: forskningsbeslut

## Beslut: **NO-GO**

Den låsta regeln ger NO-GO: **P1 föll** (minsta upptäckbara effekt 0,34 % per signaldag mot rimliga 0,14 %) och **E1 föll** (nettoalfa cirka 0,38 % per år vid 100 000 kr mot gränsen 1 %). Även datakontrollerna U1, D1, D2, V1 (källa och punkt-i-tid), V2 och K1 föll, så beslutet hade annars blivit DATA-BLOCKED. Ingen gräns ändrades efter resultaten. Ingen avkastning på dagar i mars–juni räknades. Inga data köptes och inget lönsamhetstest gjordes.

**NO-GO betyder inte att mekanismen är falsk.** Det betyder att 14 svenska utdelningssäsonger inte räcker för att skilja en effekt av studiens storlek från brus, och att en sådan effekt inte skulle ge en meningsfull nettoavkastning för 50 000–100 000 kr.

## Kontrollerna
| # | Kontroll | Utfall | Resultat |
|---|---|---|---|
| U1 | Fri källa för hela marknaden | Ingen | **Föll** |
| D1 | Indexserier ≥ 99 % | 98,94 % mot låst referens; 99,41 % mot riktig kalender | **Föll** (definitionsfel, redovisat) |
| D1 | Nasdaq mot Yahoo | 99,91 % | Klarad |
| D2 | ETF 2009–2022 | 50,8 % | **Föll** |
| V1 regel | Betalning = avstämning + 3 dagar | 2 fel, 8 ej prövbara | Klarad bokstavligt |
| V1 källa | Primärkälla med båda datumen | 9 saknas | **Föll** |
| V1 punkt-i-tid | Båda datumen ≥ 5 dagar före | 16 fel | **Föll** |
| V2 | Yahoo ex-dag och belopp | 9 fel | **Föll** |
| V3 | 2020 daterat | 10 av 10 | Klarad |
| V4 | Avnoterade | Ej mätbar | — |
| P1 | Styrka | MDE 0,34 % mot 0,14 % | **Föll** |
| E1 | Netto ≥ 1 % per år | 0,38 % (100 000 kr), −0,18 % (50 000 kr) | **Föll** |
| K1 | Officiella kostnader | Spread odokumenterad | **Föll** |

Detaljer:
- [Förregistrering](E9_G1_PREREGISTRATION.md)
- [Universum](E9_MARKET_UNIVERSE.md)
- [Betalningsdagar](E9_PAYMENT_DATE_VALIDATION.md)
- [Indexdata](E9_INDEX_DATA_AUDIT.md)
- [Styrka](E9_POWER_ANALYSIS.md)
- [Kostnader](E9_EXECUTION_COST_REVIEW.md)

## Svar på de sju frågorna
1. **Är mekanismen rätt återgiven?** Ja. Signalen är utbetalningar på betalningsdagen och dagen före, delade med marknadsvärdet dagen före eller tidigare. Ex-dagen och indexets ex-justering används aldrig. Ett schema byggt på utbetalda belopp hade gett look-ahead 2020 i varannan rambolag.
2. **Finns pålitliga historiska svenska betalningsdagar?** Delvis. Nasdaqs arkiv har dem per bolag och regeln om tre handelsdagar håller för vanliga utdelningar. Men 9 av 42 saknar en primärkälla med båda datumen. Inlösen och utländska emittenter följer andra tider. Det finns heller ingen fri källa för hela marknaden med marknadsvärde.
3. **Räcker indexdata?** För prisindex ja, från 2008-11-17, med 21 saknade amerikanska helgdagar. För ETF:en nej före december 2013.
4. **Har testet tillräcklig styrka?** Nej. MDE 0,34 % per signaldag (14 år) mot 0,07–0,20 % rimligt.
5. **Kan effekten överstiga kostnaderna?** Knappt. Vid 100 000 kr blir det centralt 0,38 % per år netto, och vid 50 000 kr negativt.
6. **Går det att genomföra med 50 000–100 000 kr?** Tekniskt ja, med en ETF i ISK och order i slutauktionen. Ekonomiskt inte meningsfullt.
7. **Ska E9 gå vidare till ett lönsamhetsexperiment?** **Nej.**

## Avvikelser
1. **D1:s referenskalender** (Nasdaq OMXSPI ∪ Yahoo ^OMX) innehöll ickedagar och saknade amerikanska helgdagar. D1 redovisas som underkänd ändå.
2. **V1 mättes mot en riktig svensk handelskalender**, som förregistreringen kräver ("Nasdaq Stockholm sessions"). En första kalender gav två skenbara fel (1 maj 2018), som rättades före sammanställningen.
3. **IR-arkiv söktes inte** för fyra fall utan träff i Nasdaqs arkiv. De räknas som saknade.
4. **Euroclear och FI** prövades bara genom sökning och kännedom, inte genom förfrågan.
5. **AER-versionen 2025** lästes inte i fulltext; NBER 2022 lästes.

## Vad som återstår
E9 sätts till `rejected` på styrka och ekonomi, inte som falsifierad. Den kan bara återupptas om en ny datakälla ger väsentligt fler oberoende tillfällen:
- **Fler marknader:** samma test i en panel av europeiska marknader, som studiens internationella del. Det är en annan hypotes och kräver nya data.
- **Månadsdata från fonder:** återinvesteringsflöden direkt. Ingen sådan källa är känd.

Det breda sökandet efter en verklig fördel fortsätter. **E9 visar ett mönster:** mekanismer på marknadsnivå i ett land med en säsong per år ger för få oberoende observationer. Nästa kandidat bör ha många oberoende händelser per år, i ett instrument som inte försvinner, med gratis punkt-i-tid-data.
