# Sharadar: köpberedskap

**Skriven 2026-11-17. Ingenting är köpt eller hämtat.** Uppdraget är att stanna före betalningen.

**Märkning.** [V] läst på leverantörens sida i dag. [S] sökreferat. [M] mätt här. [A] mitt antagande. Jag är inte jurist, och läsningen av villkoren är ingen juridisk rådgivning.

## Rekommendation: **villkorat GO** för **Sharadar direkt, Prices, full historik, en månad: 39 dollar** [V]
**Betala inte förrän tre villkor är uppfyllda:**
1. **Sharadar bekräftar skriftligt fråga 1:** att egen handel med eget kapital ryms i personligt bruk.
2. **Skydden i avsnitt 4 är på plats:** rådata utanför repot, Claude stängs ute från rådata, och bara samlade utdata visas.
3. **Koden för spärrarna är byggd och testad på syntetiska data,** och läggs till förregistreringen som ett tillägg. Månaden ska gå till mätning, inte till programmering.

Uppfylls inte villkor 1: **NO-GO**. Licensen skulle då inte täcka syftet med forskningen.

## 1. Köpalternativ
| Alternativ | Innehåll | Historik | Pris | Villkor |
|---|---|---|---|---|
| **Sharadar direkt, Prices, full** | tickers, actions, sp500, stocks (SEP), funds, metrics, descriptions | Kurser från december 1997, aktiva och avnoterade [V] | **39 dollar per månad**, 299 per år [V] | Personlig licens [V] |
| Sharadar direkt, Prices, 10 år | Samma | Cirka 2016– | 19 dollar per månad [V] | Kortar E12 från 204 till cirka 73 månader och E14 och E15 lika mycket. MDE stiger med cirka 1,4–1,7 gånger. **Inte lämplig** |
| Sharadar direkt, Prices, 5 år | Samma | Cirka 2021– | 9 dollar per månad [V] | Täcker knappt forskningsperioden. **Inte lämplig** |
| Sharadar direkt, Bundle, full | Allt ovan plus fundamentals, daily, events, insiders, holdings | Från 1998 | 69 dollar per månad, 499 per år [V] | Behövs inte: signalerna för E12, E14 och E15 kommer gratis från SEC |
| Nasdaq Data Link, Sharadar | Samma tabeller | Samma | 39 och 69 dollar per månad (läst 2026-11-05) [V] | **Villkoren gick inte att läsa** (data.nasdaq.com/terms ger 404). Inget skäl att välja den vägen |

**Billigaste lämpliga:** Prices med full historik, månadsvis, direkt hos Sharadar. Den innehåller avnoterade aktier (SEP), bolagshändelser, TICKERS med CIK och SIC, och METRICS med börsvärde för storleksmatchning. Det är allt spärrarna kräver.

**Uppsägning:**
- Betalda avgifter återbetalas inte vid uppsägning (§9) [V].
- Användningen kan avslutas vid periodens slut (§10) [V].
- Om prenumerationen förnyas automatiskt står inte på sidan. **Säg upp direkt efter köpet, så att den inte förnyas.** Tillgången gäller ändå månaden ut [A, ska bekräftas].

## 2. Licensen
| Fråga | Vad villkoren säger | Bedömning |
|---|---|---|
| Personlig forskning | "granted solely to natural persons for personal use" (§2) [V] | **Förenlig** |
| Egen handel med eget kapital | Förbjudet är bland annat "trading or investing on behalf of others" och "professional research" (§2) [V]. Egen handel nämns inte. Handelsloggar ("trade logs") får sparas (§6, §10) [V], vilket tyder på att egen handel är förutsedd | **Troligen förenlig, men olöst.** Fråga 1 |
| Claude Code och andra AI-tjänster | Inget om AI. "you may not transfer or make available access to … the Service Data to others" och inget delande av data (§4) [V] | **Olöst.** Att skicka rådata till en AI-leverantör kan vara att göra den tillgänglig för andra. **Behandlas som inte tillåtet.** Fråga 2 |
| Härledda resultat | Research outputs, backtestresultat, modeller, sammanfattande statistik och handelsloggar får sparas om de inte innehåller och inte kan återskapa data eller tabeller (§10) [V]. Härledd data som tillåter rekonstruktion får inte delas (§4) [V] | Samlade mått (MDE, σ_m, täckningsandelar) får sparas. Tabeller per händelse med kurser får inte det |
| Radering | Inom 30 dagar efter avslut: alla kopior, även nedladdningar, bulkfiler, cachar och utdrag. Intyg på begäran (§10) [V] | Hanteras enligt avsnitt 4 |
| Professionell användning | Förbjuden. Inget konto för organisationer (§2, §3) [V] | Forskningen görs av dig som privatperson. Fråga 3 |
| Lag och jurisdiktion | Ingen lagvalsklausul, bara en ansvarsbegränsning (§15) [V] | Noteras |

### Frågor till Sharadar, att skicka från ditt eget konto
1. **Egen handel:** "Is it within the personal-use license to use Sharadar data, and research results derived from it, to make investment decisions for my own account with my own capital, as a private individual?"
2. **AI-verktyg:** "May I process the data with an AI coding assistant (for example Claude Code) if the raw Services Data stays on my computer and only my own code and aggregate, non-reconstructive statistics (coverage rates, portfolio volatility) are sent to the AI provider? Would sending any raw rows to a third-party AI service count as making the data available to others under §4?"
3. **Status:** "Does running an unrelated small business affect eligibility, if the data is only used privately for my own research and investing?"
4. **Sparat efter avslut:** "Do retained research outputs include a list of CIK-to-permaticker links used for an event study, or event-level abnormal returns without prices? Or only aggregate statistics?"
5. **Uppsägning och bulk:** "Does a monthly plan renew automatically, and does access continue to the end of the paid month after cancelling? Does the one-month full-history Prices plan include the complete bulk file for SEP, ACTIONS, TICKERS and METRICS?"

## 3. Planerad månad
**Före köpet, utan kostnad, cirka 40–60 timmar:**
- Bygg kod för inläsning, koppling på CIK och datum, C1–C3 och placeboportföljer.
- Testa allt på syntetiska data. Sharadars gratis DJIA-30-data kan användas för att kontrollera format, under samma skydd som nedan.
- Bygg om SEC-underlaget för E14 (13D-index med acceptanstid) och E15 (Financial Statement Data Sets).
- Lägg till koden som tillägg i förregistreringen.

**Under månaden, cirka 30–50 timmar:**
| Vecka | Arbete | Utdata som får sparas |
|---|---|---|
| 1 | Hämta bulkfiler en gång. Ta bort rader efter 2022-12-30 vid inläsningen. C1 koppling och täckning, C2 justeringar, C3 avnoteringar | Andelar, antal, kontrollsummor för bulkfilerna |
| 2 | P1: placeboportföljer och bootstrap för E12, E14 och E15 | σ_m-fördelningar och MDE |
| 3 | Välj kandidat enligt regeln. Förregistrera eventuellt ett lönsamhetstest. **Ditt separata beslut** | Beslutsdokument |
| 4 | Kör lönsamhetstestet bara om du godkänt det, annars inget | Samlade nyckeltal, utan kurser |
| Dag 28–30 | Spara de tillåtna härledda resultaten. Radera all licensierad data, inklusive cachar. Skriv ett raderingsprotokoll | Raderingsmanifest med kontrollsummor, utan data |

**Viktigt:** ett lönsamhetstest som godkänns senare än vecka 4 kräver en ny prenumerationsmånad. Samma gäller det framtida slutprovet från 2023, eftersom inga rader därifrån sparas.

## 4. Skydd: hålla rådata borta från Git och från Claude
- **Plats:** licensierad data läggs utanför repot, i en egen mapp i hemkatalogen, aldrig i `quant-research/`. Den hamnar då aldrig i Git.
- **Spärr för Claude Code:** en PreToolUse-hook stoppar varje verktygsanrop vars indata nämner den mappen, utom de godkända körkommandona. Den sätts upp via inställningarna före köpet, med ditt godkännande.
- **Körningar:**
    - Kommandona skriver bara samlade värden: andelar, antal, σ_m, MDE och avgjort/ej avgjort.
    - Felmeddelanden tvättas, så att inga rader, symboler eller kurser syns.
    - Listor över vilka bolag som saknas stannar lokalt hos dig.
- **Vem kör:**
    - Säkrast är att **du** kör hämtningen och de tre spärrkommandona, och visar Claude bara rapporterna med samlade värden.
    - Felsökning på riktiga rader gör du lokalt. Claude får bara se felets typ.
- **Kan analysen göras lokalt utan att Claude ser rader?** **Ja**, om koden är färdig och testad före köpet och bara samlade värden skrivs ut. Begränsningen är felsökning: varje fel som bara syns i riktig data måste lösas av dig, eller beskrivas utan data.
- **Om fråga 2 får ett ja** kan reglerna lättas, men bara inom det svaret.

## 5. Vad köpet ger
- **E12, E14 och E15 får ett avgörande svar på om ett test vore informativt.** Svaret är MDE mot 5 % per år, efter en kontroll av täckning, justeringar och avnoteringar.
- **Före köpet** korsar alla tre gränsen: 3,5–6,3, 4,1–7,2 och 4,4–7,8 % per år [A]. Ett NO-GO för alla tre är ett fullt möjligt och användbart utfall.
- **Hinder som köpet inte löser:**
    - E12: ingen alfa efter dag 1 enligt nyaste studien.
    - E14: utspädning med icke-aktivister, eftersom syftet inte klassas ur text, och att rörelsen kan ligga före inträdet.
    - E15: publicerad nedgång, och att 8-K:n går före.
    - Alla tre: kostnad 3–4 % per år, antagna spreadar och 15 % källskatt.
- **Arbete:** cirka 40–60 timmar före och 30–50 timmar under månaden. Kostnad 39 dollar.

## 6. Utslag
**Villkorat GO.** Sharadar Prices med full historik i en månad, 39 dollar, köpt direkt. Betala först när villkor 1–3 överst är uppfyllda. Säg upp prenumerationen direkt efter köpet.
