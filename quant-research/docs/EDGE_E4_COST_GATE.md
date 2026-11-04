# E4: kostnadsspärr

**Spärren utesluter tunna bolag och First North med dessa antaganden, men inte huvudlistan på Nasdaq Stockholm.** Ett köp måste slå sin jämförelse med cirka 0,9–1,6 % över tre månader i likvida och medelstora bolag. Den positiva avkastningen är inte antagen, och ingen avkastning är mätt.

**Viktigt.** Spreadar per segment är **mina antaganden,** eftersom historiska bud och utbud inte finns fritt. Bara den likvida raden har stöd i mätning: Nasdaqs lista 2026-11-04 visar median 0,09 % halv spread och P90 0,39 % för 48 A/B-slag, alltså stora bolag. Stödpunkter för tunna bolag är Nasdaqs auktionsgräns på 7 % genomsnittlig spread och ett exempel på likviditetsgarant med tak på 4 % [S]. Ett försök att läsa hela listan igen stoppades av säkerhetsspärren och kördes inte. Se [kalkylen](../reports/edge_e4_cost_gate.json).

## Modell
- **Kostnad för en runda:** courtage, halv spread, 0,05 % slippage och kvadratrotspåverkan, två gånger. Daglig volatilitet 2,5 % [A]. Billigaste plan för ordern väljs.
- **Krav på överavkastning:** kostnaden plus 1 000 kr per år i vinst, samma krav som för E2, utslaget på alla affärer.
- **Inget om skatt.** ISK påverkar inte per affär.

## Fem positioner, tre månader
| Segment | Antagen halv spread | Omsättning per dag | 50 000 kr: runda | Krav | 100 000 kr: runda | Krav | Krav per år, av kapitalet |
|---|---:|---:|---:|---:|---:|---:|---:|
| Likvid | 0,07 % | 100 Mkr | 0,77 % | **1,26 %** | 0,66 % | **0,92 %** | 3,7–5,1 % |
| Medelstort | 0,20 % | 5 Mkr | 1,11 % | **1,61 %** | 1,05 % | **1,30 %** | 5,2–6,4 % |
| Litet, huvudlista | 0,50 % | 1 Mkr | 1,85 % | **2,35 %** | 1,84 % | **2,09 %** | 8,4–9,4 % |
| First North med garant | 1,00 % | 0,3 Mkr | 3,06 % | **3,56 %** | 3,14 % | **3,38 %** | 13,5–14,2 % |
| Tunt | 3,00 % | 0,05 Mkr | 7,72 % | **8,22 %** | 8,07 % | **8,32 %** | cirka 33 % |

## Fem positioner, sex månader
| Segment | 50 000 kr: krav | 100 000 kr: krav | Krav per år, av kapitalet |
|---|---:|---:|---:|
| Likvid | 1,76 % | 1,17 % | 2,3–3,5 % |
| Medelstort | 2,11 % | 1,55 % | 3,1–4,2 % |
| Litet, huvudlista | 2,85 % | 2,34 % | 4,7–5,7 % |
| First North med garant | 4,06 % | 3,64 % | 7,3–8,1 % |
| Tunt | 8,72 % | 8,57 % | cirka 17 % |

## Jämfört med litteraturen, bara som referens
Svenska uppsatser anger 2,3 % över 63 dagar från publicering, med överlevarbias och utan kostnad, och dag 1 ingår. Hoppar man över den första dagen återstår cirka 2,1 %. Nyare amerikanska arbeten ser mindre.

| Segment | Krav, 3 mån | Rum kvar, om 2,1 % gällde | Slutsats |
|---|---:|---:|---|
| Likvid | 0,9–1,3 % | 0,8–1,2 % | **Möjligt** |
| Medelstort | 1,3–1,6 % | 0,5–0,8 % | **Möjligt, tunt** |
| Litet, huvudlista | 2,1–2,4 % | 0 eller negativt | **Tveksamt** |
| First North | 3,4–3,6 % | Negativt | **Nej** |
| Tunt | cirka 8 % | Negativt | **Nej** |

**Problemet.** Effekten antas ofta störst i små bolag, där den inte går att ta. I stora bolag är kostnaden låg, men där är informationsfördelen troligen lägst. Det är inte säkert för Sverige, se [litteraturen](EDGE_E4_LITERATURE.md), men det är huvudskälet till att vara skeptisk.

## Kapital, spridning och kassa
| Punkt | Bedömning |
|---|---|
| **Positioner** | Tre är för koncentrerat för en signal med stor spridning. Fem är ett minimum. Tio ger 5 000 kr per order vid 50 000 kr |
| **Order** | 5 000–20 000 kr. Courtage hos Mini 0,25 %, hos Liten 0,20–0,39 % |
| **Likviditet** | Om ordern får vara högst 1 % av dagsomsättningen krävs 1 Mkr vid 10 000 kr och 2 Mkr vid 20 000 kr. Regeln bygger på kostnad, inte på utfall |
| **Fler signaler än platser** | Grovt 200–400 kluster per år på Nasdaq Stockholm, innan filter. 5 positioner i 3 månader tar emot 20 per år. **Kapitalet räcker inte till allt, så turordningen måste bestämmas före test** |
| **Kassa** | Köp samlas efter rapporter, så det kommer perioder med tom kassa och perioder utan signal. Kontant på ISK ger låg avkastning. Bör räknas med i test |
| **Tid** | Daglig läsning av register, 5–10 minuter. 500–1 000 kr per år i vinst räcker dåligt som ersättning |

## Bolagshändelser
- **Företrädesemissioner:** vanliga i små bolag. En position kan kräva nytt kapital eller att rätter säljs. Teckning är ingen köpsignal.
- **Yahoo:** kursnivån avviker över 30 % från FI:s pris i 23 % av fallen. Samma orsak som i E1.
- **Uppköp och konkurs:** måste räknas in. Att utelämna dem är den största enskilda felkällan.
- **Aktieslag:** köp kan vara i tunt slag. Handla det likvida, och räkna inte tunn slagskostnad i klustret.

## Vad spärren kräver
1. Bara **Nasdaq Stockholm huvudlista,** med ordern högst 1 % av genomsnittlig dagsomsättning de föregående 60 dagarna.
2. Minst 5 positioner och minst 3 månaders innehav.
3. Överavkastning som klart slår **1,3–1,6 %** per affär vid 3 månader.
4. First North och mindre marknader redovisas bara som jämförelse.

## Brister
- Spreadar är antaganden, och dagens spread är troligen lägre än 2016–2020.
- Modellen har ingen stress för spreadvidgning i kriser.
- Stressnivån från E2 används inte i tabellen. Den skulle höja kraven och ingår i protokollet.
- Kampanjer utan courtage räknas inte in.
