# E17: datakrav för ett lönsamhetstest

**SEC-data räcker för affärerna, villkoren och utfallen, med tidsstämpel. Kurser måste köpas.** Sharadar täcker de aktier som behövs, även avnoterade, men saknar köp- och säljkurser och har ingen gratis tabell över företagshändelser. Inga data är köpta. Ingen kurs är läst, bara datum i metadata.

Märkning: **[V]** läst i källa eller uppmätt, **[S]** andrahand, **[A]** antagande.

## Vad som behövs och var det finns
| Behov | Källa | Status |
|---|---|---|
| Affär, köpare, datum, pris per aktie, villkor | SEC: 8-K, `SC14D9C`, `DEFA14A`, proxy och erbjudandehandlingar | **Finns, gratis.** Byggt i D1 [V] |
| Exakt tidpunkt för tillkännagivandet | SEC:s mottagningstid. JSON-filen anger UTC trots märkningen. Omräknad till New York och kontrollerad mot SEC:s indexsida [V] | **Finns** |
| Fullbordan, avbrott, ändrat pris | SEC: 8-K punkt 1.02, 2.01, 5.01, Form 25 och 15 | **Finns.** Slutpriset läses ur 8-K vid fullbordan, när det står där |
| Kurser efter tillkännagivandet | Sharadar `SEP`: open, high, low, close, volym, ojusterad stängning [V, dokumentationen] | **Måste köpas** |
| Ojusterade kurser | `SEP.closeunadj` [V] | Måste köpas. Spreaden ska räknas mot ojusterat pris, eftersom budet är i nominella dollar |
| Köp- och säljkurser | **Saknas i `SEP`** [V] | Ersätts med skattning från dagliga högsta och lägsta kurser, Corwin–Schultz eller Abdi–Ranaldo [S]. Ett test behövs mot NBBO för ett urval |
| Avnoterade aktier | `TICKERS` har `isdelisted` och `lastpricedate` [V]. Auspex: sista kurs 2015-05-04, SEC-avnotering 2015-05-05 | **Finns.** Spärr 3 mäter täckningen |
| Sista handelskurs | `lastpricedate` och sista raden i `SEP` | Måste köpas |
| Kontant ersättning vid fullbordan | SEC-texten i fullbordans-8-K. Sharadar `ACTIONS` beskriver uppköp och motpart, men fältet `value` är odefinierat [V, dokumentationen] | **SEC är huvudkällan.** Sista handelskurs får aldrig likställas med utbetalningen |
| Kurser efter brott | `SEP` för aktier som fortsätter handlas | Måste köpas. Om aktien flyttar till OTC slutar Sharadars serie, och förlusten blir okänd |
| Stabil identitet | `permaticker`, CIK i `secfilings` och tidigare tickers [V] | **Finns.** Regler från E12-G2 |
| Ränta för kapitalbindning | Statsskuldväxlar från FRED | Gratis [A] |

## Vad gratisnyckeln gav
- **`TICKERS`:** hela tabellen, redan hämtad i E12.
- **`ACTIONS`:** bara ett urval av storbolag, till exempel AAPL och IBM, med utdelningar. Ett anrop för Auspex gav inga rader. **Hela tabellen kräver prenumeration** [V, två anrop].

## Det som inte går att få
- **Historiska köp- och säljkurser** finns inte hos Sharadar. TAQ från NYSE är för dyrt för det här projektet [A].
- **Förlust när en aktie flyttas till OTC efter ett brott** kan saknas i serien. Spärr 3 räknar sådana fall som otäckta.
- **Utbetalningsdag vid kontant fusion.** Den följer av avvecklingen (T+2, och T+1 från 2024-05-28 [V, SEC]) och av betalagenten, men syns inte i kursdata. Antas vara några handelsdagar [A].

## Kostnad
Sharadar-paketet, en månad: cirka 69 dollar [S, E12]. Samma månad kan också köra E12:s placebostudie.

## Vad ett köp skulle möjliggöra
**E17-T1:** för varje affär i huvuduniversumet beräknas spreaden vid nästa öppning efter beslutstiden, mot budpriset. Den jämförs sedan med:
1. brottsrisken, skattad utan att använda just den affärens utfall,
2. uppmätt förlust vid brott,
3. kostnader enligt [E12:s kostnadsmodell](E12_EXECUTION_COST_REVIEW.md),
4. kapitalbindning till räntan.

Resultatet blir en kalendertidsportfölj med marknadsrisk som skiljer på upp- och nedgång. Det testet förregistreras först om D1:s spärrar klaras.
