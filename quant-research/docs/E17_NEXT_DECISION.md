# E17-D1: beslut

## Inte redo för ett lönsamhetstest. E17 får nästa insats, men som ett rensningssteg utan kostnad (E17-D2), inte som ett köp.

**Antalet affärer, styrkan och kapitalet räcker. Men en frusen spärr föll: för många utfall är oavgjorda. Handkontrollen visar dessutom att cirka 7 % av universumet inte hör dit, och att regeln missar vart sjunde brott.** Spärrarna sänks inte. Inga data är köpta och inga kurser lästa.

## Spärrarna, låsta i `98cff59`
| # | Spärr | Utfall | Gräns | Klarar |
|---|---|---|---|---|
| 1 och 7 | Antal och styrka | Minsta upptäckbara nettoalfa **1,75 %** per år centralt, 1,4–2,2 % i alla hörn | högst 3 % | **Ja** |
| 2 | Fullständiga utfall | **1,7 %** oavgjorda bland affärer före 2021 (pågående plus ersatta), mot halvbredden **0,94 %**. Missade avbrott i upptäckten: 0 av 6 | högst halvbredden | **Nej** |
| 3 | Data | Sharadars metadata täcker 90,9 % totalt och 90,5 % av brutna (19 av 21). Skillnaden mot fullbordade är 1,7 punkter | minst 90 %, högst 5 punkter | Ja, **bräckligt**. Brutna är bara 21, med 95 % intervall 71–97 % |
| 4 | Tidsstämplar | 0 av 30 före pressmeddelandet. 3 av 30 (10 %) mer än fyra handelsdagar sent | 0 och högst 10 % | Ja, **på gränsen** |
| 5 | Kapital | Median 30 öppna affärer | minst 8 och 10 | **Ja** |
| 6 | Nedsida | Halvbredd för väntad årlig brottsförlust **0,56 %** | högst 3 % | **Ja** |

**Utöver spärrarna:**
- **Handprov på 30:** 2 affärer borde inte vara med (blandad ersättning, villkorad betalning), 1 utfall är fel och 30 av 30 priser är rätt.
- **Valideringen av utfallsregeln:** inga falska brott, men 18 av 21 brott hittas. Valideringen är inte oberoende, se [utfallen](E17_EVENT_OUTCOMES.md).

**Om spärr 2 räknas om efter handgenomgången** (8 affärer utanför definitionen tas bort och 3 avgörs som brutna) blir andelen oavgjorda cirka 0,5 % och spärren skulle klaras. **Det är en efterhandskänslighet, inte ett godkännande.**

## Svar på de sju frågorna
| # | Fråga | Svar |
|---|---|---|
| 1 | Antal kvalificerande affärer | **982** huvudaffärer 2007–2021 (65 per år, 31–128). Dessutom 548 stora |
| 2 | Fullbordade och misslyckade | 924 fullbordade, **21 brutna**, 21 överbjudna, 5 ersatta och 11 oavgjorda. Brutna bland avgjorda 2,2 % (1,4–3,3 %). Handgranskning tyder på 3 fler brott |
| 3 | Tid till fullbordan | Median **75 dagar**, 90 % inom 166. Efter 90 dagar är 39 % oavgjorda, efter 180 dagar 11 % och efter ett år 3,5 % |
| 4 | Information vid beslutstiden | **Ja.** Pris och villkor finns i SEC-handlingen med mottagningstid. Inget läcker, vilket är testat. 10 % av tillkännagivandena hittas för sent |
| 5 | Går misslyckade affärer att studera tillförlitligt? | **Med handläsning, ja. Automatiskt, inte än.** Regeln hittar 86 % av brotten utan falska brott. Förlusten vid brott kräver kurser |
| 6 | Statistiskt informativt test? | **Ja, på antalet:** cirka 30 öppna affärer per månad ger minsta upptäckbara nettoalfa runt 2 %. **Men styrkan bygger på antaget brus per affär och antagen förlust**, och krisförluster kan vara större än modellen fångar |
| 7 | Nästa forskningsinsats? | **Ja, som E17-D2 utan kostnad.** Inte som köp förrän D2 klarat spärr 2 med oförändrad gräns |

## E17-D2: vad som ska göras, låst före körning
1. **Handläs alla affärer som inte är tydligt fullbordade** (cirka 58), och ett slumpprov på fullbordade med lång löptid. Alla beslut loggas.
2. **Skärp definitionen före en ny körning,** med regler som låses innan de tillämpas:
   - SPAC-bolag (SIC 6770) ut,
   - delbud, minibud och återköpsbud ut,
   - "half in stock and half in cash" räknas som blandat,
   - villkorade kontantbetalningar räknas som CVR,
   - notering kontrolleras mot börsnamn för icke-noterade fastighetsbolag.
3. **Hitta det första tillkännagivandet,** genom att också läsa målbolagets 8-K punkt 7.01 och 8.01 upp till 30 dagar före affärshandlingen.
4. **Kör spärr 2 och 4 igen med samma gränser.** Faller de igen är E17 DATA-BLOCKED på datakvalitet.

**Insats:** 15–25 timmar [A]. 0 kronor.

## Om D2 klarar sig
- **Köpgranskning:** Sharadar en månad, cirka 69 dollar [S]. Samma månad kan köra E12:s placebostudie.
- **E17-T1 förregistreras:** spreaden vid nästa öppning mot sannolikhetsvägd förlust vid brott (uppmätt), kostnader, ränta och marknadsrisk som är större i nedgångar. Slutprovet från 2023 rörs inte.

## Det som talar emot redan nu
- **Brottsrisken är låg, 2,2 %.** Om marknaden prissätter det rätt är spreaden liten, och kostnaden på cirka 2 % per år kan äta den.
- **Förlusterna i kriser kan vara stora och samtidiga.** Strategin liknar att sälja en försäkring.
- **Antalet affärer har sjunkit** till 31–65 per år efter 2014.

## Spårbarhet
[Förregistrering](E17_D1_PREREGISTRATION.md), [universum](E17_DEAL_UNIVERSE.md), [utfall](E17_EVENT_OUTCOMES.md), [avbrottsrisk](E17_FAILURE_RISK.md), [genomförbarhet](E17_EXECUTION_FEASIBILITY.md), [datakrav](E17_DATA_REQUIREMENTS.md), [analys](../reports/e17_d1_analysis.json), [datakontroll](../reports/e17_data_gate.json).
