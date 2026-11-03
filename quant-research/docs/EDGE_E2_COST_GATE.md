# E2: ekonomisk spärr för dubbla aktieslag

**Status: kriterierna låsta före hämtning av A/B-kurser.** Utfallet läggs till nedan.

## Vad spärren prövar
Inte om strategin fungerar. Bara om **en rimlig avvikelse ens kan betala kostnaden** vid 50 000 och 100 000 kr. Spärren använder ingen framtida kursrörelse och ingen handelsregel.

## Låsta val
- **Mått:** `log(A/B)` mot egen median över 250 föregående dagar.
- **Bara mätbara dagar:** båda slagen handlade minst 1 miljon kronor den dagen, och båda ligger på prisnätet från E1.
- **Period:** 2010–2016. **Hämtningen stoppas vid 2016-12-30,** så 2017–2022 förblir osedd för ett eventuellt test. Från 2023 används inte.
- **Episod:** en parmånad där |avvikelsen| når kravet. Antalet oberoende handelstillfällen är troligen lägre.
- **Antagande om stängning:** hälften av avvikelsen stängs. **Inget stöd, bara ett antagande.** Det testas först om spärren släpper igenom.
- **Högst 12 cykler per år** med en position åt gången.

## Beslutsregel
| Beslut | Regel |
|---|---|
| **NO-GO** | Scenariot Optimistisk klarar inte minst 6 episoder och 1 000 kr per år vid 100 000 kr |
| **DATA-BLOCKED** | Optimistisk klarar det, men Bas gör det inte. Då avgör omätta spreadar utfallet |
| **GO** till låst test | Bas klarar det vid 50 000 eller 100 000 kr |

GO betyder bara att ett test på 2017–2022 är motiverat, och aldrig att fördelen finns.

Spärren räknar bara par där det tunnaste slaget i dag omsätter minst 1 miljon kronor per dag.

## Dagens kurser
Spreadar läses från Nasdaqs lista 2026-11-04, en ögonblicksbild. Bara spread och omsättning sparas, inga kurser. Det är kostnadsdata från perioden efter 2023 och används inte för att välja signal.
