# Projektöverlämning: quant-research

**Status 2026-11-04: forskningen återupptogs efter beslut, som Edge Discovery.** Se [nästa steg](docs/EDGE_DISCOVERY_NEXT_STEPS.md) och [E1-rapporten](docs/EDGE_E1_REPORT.md). Texten nedan gäller avslutningen 2026-11-03 och är oförändrad i sak. All kod, alla tester och alla dokument är bevarade. Det finns ingen livehandel och ingen kod som når ett riktigt konto.

## Sharadar: tekniskt förberett 2026-11-17, inget köpt
**Slutlig köpspärr:** [SHARADAR_FINAL_PURCHASE_GATE.md](docs/SHARADAR_FINAL_PURCHASE_GATE.md). **Runbook:** [SHARADAR_SUBSCRIPTION_RUNBOOK.md](docs/SHARADAR_SUBSCRIPTION_RUNBOOK.md). **Arkitektur:** [SHARADAR_SECURE_ARCHITECTURE.md](docs/SHARADAR_SECURE_ARCHITECTURE.md). **Licensfrågor:** [SHARADAR_LICENSE_QUESTIONS.md](docs/SHARADAR_LICENSE_QUESTIONS.md). **Beredskap och tillägg T1–T10:** [E12_E14_E15_GATE_READINESS.md](docs/E12_E14_E15_GATE_READINESS.md).
- **Kommandon:**
    - `sharadar-events-e12/e14/e15` bygger offentliga SEC-listor i `data/raw/SHARADAR_EVENTS`.
    - `sharadar-schema-check` och `sharadar-gate` körs **bara i licenskontot `qrlicensed`**.
- **Regler:**
    - Läs aldrig något under `/Users/qrlicensed`.
    - C1–C3 får inte visas för Claude utan Sharadars godkännande (§8).
    - Pre-commit-hooken (`audit/check_no_licensed_data.py`) måste vara på.
- **Väntar på dig:** mejlet till Sharadar, installation av kontot och verifiering, sedan köpbeslut.

## Sharadar-beredskap 2026-11-17: villkorat GO, inget köpt
**Dokument:** [SHARADAR_PURCHASE_READINESS.md](docs/SHARADAR_PURCHASE_READINESS.md) och [SHARADAR_GATES_PREREGISTRATION.md](docs/SHARADAR_GATES_PREREGISTRATION.md) (`config/sharadar_gates.toml`).
- **Val:** Sharadar direkt, Prices med full historik, 39 dollar för en månad.
- **Licens:** bara personligt bruk, radering inom 30 dagar, härledda resultat som inte kan återskapa data får sparas.
- **Egen handel:** troligen tillåten men olöst. Fråga till Sharadar.
- **AI:** rådata får aldrig nå Claude. Licensierad data ligger utanför repot, en hook stoppar åtkomst, och körningar skriver bara samlade värden.
- **Före betalning:** svar från Sharadar, skydden på plats, och spärrkoden testad på syntetiska data (40–60 timmar).
- **Inte gjort än:** kod för spärrarna och hooken.

## Datastrategi 2026-11-17: rekommendation A, inget köpt
**Dokument:** [DATA_STRATEGY_REVIEW.md](docs/DATA_STRATEGY_REVIEW.md).
- **Förslaget:** en månad Sharadar Core US Equities Bundle, cirka 69 dollar.
- **Varför:** den gör E12-G3, E14 och E15 prövbara. Kursdata för försvunna bolag var flaskhalsen, och Sharadar täckte 96,1 % i E12-G2.
- **Första användningen:** bara frysta styrkespärrar, utan signalavkastning.
- **Före köp, och köpet kräver ditt beslut:** läs licensen, särskilt om data får sparas efter uppsägning, bekräfta priset och lås spärrarna.
- **Svensk data:** ingen billig bekräftad källa. Börsdatas villkor förbjuder vinstdrivande bruk, och FinBas kräver SWAMID.

**E18 är stängd.** 284 filer från api.nasdaq.com är raderade; manifest i `reports/e18_raw_cleanup_manifest.json` och beskrivning i [E18_RAW_DATA_CLEANUP.md](docs/E18_RAW_DATA_CLEANUP.md).

## E18-F1: stoppad 2026-11-17, rekommendation C
**Dokument:** [E18_F1_ECONOMIC_FEASIBILITY.md](docs/E18_F1_ECONOMIC_FEASIBILITY.md) och [E18_NEXT_DECISION.md](docs/E18_NEXT_DECISION.md).
- **Ingen auktoriserad automatisk källa för kurser:** api.nasdaq.com robots.txt `Disallow: /`, Nordnet förbjuder skrapning, Avanza kräver skriftligt tillstånd.
- **Gör inte fler anrop till api.nasdaq.com** eller mäklarnas sidor utan bekräftat tillstånd. G0 gjorde det innan robots.txt kontrollerades; det är redovisat i beslutsloggen.
- **Urval:** bara två vanliga emissioner handlades. Inga rabatter är räknade.
- **E18:** fortsatt `data_blocked` och lågprioriterad. Manuell observation för personligt bruk är beskriven men inte startad.
- **Öppen fråga till användaren:** ska den lokala cachen i `data/raw/E18/` och `data/raw/NEXTCAND/` raderas?

## E18-G0: avslutad 2026-11-17, DATA-BLOCKED
**Beslut:** [E18_G0_RESEARCH_DECISION.md](docs/E18_G0_RESEARCH_DECISION.md). Fryst i `ef0912c`, urvalet förseglat i `f28d930`.
- **Utfall:** 0 av 30 förfallna rätter och BTA:er har en serie via dokumenterad fri väg. Avnoterade aktier har ingen serie. Listade aktier har serier bara från cirka 2016.
- **Prisadressen:** api.nasdaq.com ger pågående rätter med köp- och säljkurs. Förfallna rätter finns bara bakom ett API-id som inte står i börsmeddelandet. Gissa eller räkna aldrig upp sådana id.
- **Spread:** öresrätter har 13–29 % spread.
- **E18:** `data_blocked`, oprövad.
- **Vägar framåt, alla kräver ditt beslut:** köpt HistoricalView, FinBas via lärosäte, eller en framåtriktad observationsstudie som sparar id medan rätten handlas.

**Kod:** `edge/e18.py`, `research_edge_e18.py`, kommandona `edge-e18-g0-sample` och `edge-e18-g0-check`. Rådata i `data/raw/E18/` (gitignorerad).

## Nästa kandidat: E18, vald 2026-11-16, G0 körd 2026-11-17
**Granskning:** [NEXT_EDGE_CANDIDATE_REVIEW.md](docs/NEXT_EDGE_CANDIDATE_REVIEW.md). Tre mekanismer prövades mot verkliga källor.
- **A. Nasdaq-meddelanden:** avvisad. Riktning kräver text, och avnoterade saknar kurser.
- **B. OMXS30-ändringar:** avvisad. Historiken är gratis, men det finns cirka 7 tillägg och 7 borttagningar 2009–2022.
- **C. Teckningsrätter, E18 (`evidence_gathering`):** vald villkorat. Tvingad försäljning före förfall, och blankning saknas. Händelserna kommer ur Nasdaq Stockholms börsmeddelanden med orderboks-ID och datum: 265 på Main Market 2009–2022.

**Blockering att lösa först:** priser för förfallna rätter. Yahoo ger 404. Hämtning från Nasdaqs nedladdningsadress stoppades av sessionens behörighetskontroll och kräver användarens godkännande.

**Nästa steg:** E18-G0, 30 emissioner, högst en dag, utan avkastning, med gränserna låsta före hämtning.

**Underlag:** räkning i `reports/next_candidate_rights_counts.json`, rådata i `data/raw/NEXTCAND/` (gitignorerad).

## E9-G1: avslutad 2026-11-16, NO-GO
**Beslut:** [E9_G1_RESEARCH_DECISION.md](docs/E9_G1_RESEARCH_DECISION.md). Protokoll fryst i `4b6ee27`. **P1 föll** (minsta upptäckbara effekt 0,34 % per signaldag med 14 säsonger mot rimliga 0,14 %) och **E1 föll** (cirka 380 kr netto per år vid 100 000 kr). Datakontrollerna U1, D1, D2, V1 (källa, punkt-i-tid), V2 och K1 föll också; betalningsregeln (avstämning + 3 handelsdagar) och dateringen av 2020-indragningarna höll. E9 `rejected` på styrka och ekonomi, inte falsifierad.

**Underlag:** `config/edge_e9_g1.toml`, `src/quant_research/edge/e9.py`, `research_edge_e9.py`, kommandon `edge-e9-g1-sample` och `edge-e9-g1-data`, rapporter `reports/e9_g1_*.json/csv`, rådata `data/raw/E9/` (gitignorerad). Dokument `docs/E9_*.md`.

**Lärdom för nästa kandidat:** mekanismer på marknadsnivå i ett land med en säsong per år ger för få oberoende observationer. Sök många oberoende händelser per år, i instrument som inte försvinner, med gratis punkt-i-tid-data. Nästa riktning är inte vald.

## Nästa riktning: E9, beslutad 2026-11-15
**Rekommendation:** [NEXT_RESEARCH_PRIORITY.md](docs/NEXT_RESEARCH_PRIORITY.md). E9, kurstryck från återinvesterade utdelningar under den svenska säsongen, på ett brett svenskt index. Valt framför PEAD (A) och svenska insynsköp (C), som båda är blockerade på kurser för försvunna bolag. **Första steget E9-G1 är gratis och läser ingen avkastning på signaldagar.** Det låses i Git innan någon data hämtas. Inget är startat. E17 är stängd och `rejected` på metod, inte ekonomi.

## E17-D3: avslutad 2026-11-15, NO-GO
**Beslut:** [E17_D3_RESEARCH_DECISION.md](docs/E17_D3_RESEARCH_DECISION.md). **T1 föll** (en signal cirka 32 handelsdagar för tidigt), liksom T2, C1, E1 och E2. C2 (anbudsflagga), U1, U2 och P1 klarade. E17 är `rejected` för genomförbarhet med fria SEC-data, inte för premien. D4 rekommenderas inte.

**Underlag:** förregistrering `docs/E17_D3_PREREGISTRATION.md` och `config/edge_e17_d3.toml` (fryst `bfdeb33`), kod `src/quant_research/edge/e17_d3.py` och `research_edge_e17_d3.py`, rekonstruktion `data/raw/E17SEC/d3/reconstruct.jsonl` (gitignorerad), universum `reports/e17_d3_universe.json(l)`, förseglade förutsägelser `reports/e17_d3_predictions*.json(l)` (`b9f86fe`), jämförelse `reports/e17_d3_review.json`, utslag `config/edge_e17_d3_resolution.toml`. Rapporter: `docs/E17_D2_K4_CORRECTION.md`, `docs/E17_D3_TIMING_VALIDATION.md`, `docs/E17_D3_CONSIDERATION_AUDIT.md`, `docs/E17_D3_INDEPENDENT_REVIEW.md`. Blindpaketen ligger i `~/Projects/e17-d3-blind-review/` utanför repot.

**Mätt:** 880 handelsbara av 982 (cirka 800 efter skattad E1-felandel), 1,7 % oavgjorda, central MDE 2,5 %. Blindprov 100 + 8: 1 tidig, 4 sena eller missade, 3 prisfel, 9 felaktigt medtagna (5 OTC ärvda från D2, 2 aktier, 2 villkorade), 3 falskt uteslutna (ticker "CVRS", "net cash position", "earn-out"-not), 0 fel anbudsflaggor.

**Nästa steg, inte beslutat:** E17 återupptas bara om användaren beslutar om full handverifiering (cirka 150–220 timmar) eller en köpt punkt-i-tid-databas för uppköp. 546 olästa universumaffärer finns kvar för ett eventuellt nytt prov.

## E17-D2: avslutad 2026-11-12, FURTHER DATA VALIDATION REQUIRED
**Beslut:** [E17_D2_RESEARCH_DECISION.md](docs/E17_D2_RESEARCH_DECISION.md). K1, K2, K3, K5, K6 och K7 klarade, **K4 föll**. E17 stannar i `evidence_gathering`. Inget köp, inga kurser, inget avkastningstest.

**Underlag:** förregistrering `docs/E17_D2_PREREGISTRATION.md` och `config/edge_e17_d2.toml` (fryst `cd6b4de`), kod `src/quant_research/research_edge_e17_d2.py` och `edge/e17_blind.py`, handbeslut `config/edge_e17_d2_adjudication.toml`, regelbeslut `config/edge_e17_d2_rule_calls.toml`, utslag i blindprovet `config/edge_e17_d2_blind_resolution.toml`, universum B `reports/e17_d2_universe*.json(l)`, blindjämförelse `reports/e17_d2_blind_review.json` med hashade svar i `reports/e17_d2_blind_answers/`. Rapporter: `docs/E17_D2_OUTCOME_AUDIT.md`, `docs/E17_D2_UNIVERSE_CHANGES.md`, `docs/E17_D2_ANNOUNCEMENT_TIMING.md`, `docs/E17_D2_INDEPENDENT_REVIEW.md`.

**Mätt:** B 905 affärer, 27 brutna (3,0 %), 0 oavgjorda. Blindprov på 60 (tre AI-granskare ur samma modellfamilj, en per fall, inte fullt oberoende): 0 falska fullbordanden av 41, 0 fel utfall, 1 urvalsfel (Hutchinson, villkorad betalning), 2 fel tidsstämplar (Pioneer en dag sen, China XD på ett icke-bindande förslag). **K4:** den frysta koden tidsmätte bara 45 av 52 B-affärer. Handräkning av de sju övriga ger fall på båda läsningarna (China XD före avtalet, eller 5 av 52 = 9,6 % sena om ett kontantbud räknas). Avvikelsen står i beslutsloggen.

**Huvudbristen:** going private-affärer med ett offentligt förslag före avtalet (6 av 53 i provet), och en tidsregel som kan flytta beslutet till förslaget. Dessutom anbudsflagga fel i 4 av 53 och pris känt först vid stängning i 2.

**Nästa steg, inte beslutat:** användaren väljer mellan en förregistrerad E17-D3 (regel för förslag före avtal, bredare kontroll av villkorad betalning, anbudsflagga från formulär, pris vid beslut, nytt blint tidsprov) och att parkera E17. Blindpaketen ligger kvar i `~/Projects/e17-d2-blind-review/` (utanför repot) och kan byggas om med `edge-e17-d2-bundles`.

**Miljö:** repot ligger i `~/Projects/passive-ucits-simulation`. `.venv/bin/mypy` har fel tolkarväg, använd `.venv/bin/python -m mypy`. Starta inga parallella subagenter utan att fråga användaren (kvotskäl).

## Forskningsresultat
**Ingen av de undersökta aktiva strategierna har hittills visat en tillräckligt robust nettofördel under testade förutsättningar.**

Plattformen gjorde det den byggdes för: den prövade idéer mot låsta kriterier, efter realistiska kostnader och innan riktiga pengar var inblandade. Resultatet gäller testad data, testade fonder, testade konfigurationer och kapital under 100 000 kr. Det säger inte att sådana strategier aldrig kan fungera.

| Objekt | Status | Huvudresultat, 2010-12 till 2022-12, 50 000 kr, före skatt |
|---|---|---|
| Strategi A, tidsseriemomentum | **Avvisad** i testad konfiguration | t 1,65, alfa-t −0,79. CAGR 3,69 % |
| Strategi B, tvärsnittsmomentum på ETF:er | **Avvisad** i testad konfiguration | 6 av 14 kontroller underkända, alfa-t −0,52. CAGR 4,71 % |
| E1, ex-utdelning på ISK (2026-11-04) | **Avvisad** i testad konfiguration | Brutto −0,12 %, t −0,55. Netto −0,60 % per affär |
| E2, byte mellan aktieslag (2026-11-04) | **Avvisad** i testad konfiguration | Relativ −0,31 %, netto Bas −1,86 % per episod, 35 episoder |
| E8, inaktuella kurser i räntefonder (2026-11-04) | **Avvisad som handelsregel före backtest** | Handelsdagens rörelse ligger i ingångskursen, swing lyfter break-even till 2,6–3,2 %, villkor och skada på andra. [Beslut](docs/EDGE_E8_DECISION.md) |
| E4, insynsköp (2026-11-04) | **Datablockerad.** E4-A vald, inget avkastningstest | FI:s export stoppar vid 1 000 rader, Yahoo täcker 53 %. [Beslut](docs/EDGE_E4_DECISION.md) |
| E10, avknoppningar i USA (2026-11-04) | **E10-T1 faller på händelsekravet, hypotesen oprövad** | 79–89 händelser mot 150. Inga kurser analyserade. [Täckning](docs/E10_DATA_COVERAGE_REPORT.md), [protokoll](docs/NEXT_EDGE_EXPERIMENT.md) |
| E13, avknoppningar oberoende av formulär (2026-11-05) | **NO-GO, LOW-PRIORITY. Hypotesen oprövad** | 89 händelser, cirka 51 effektiva. Fryst symbolprov föll knappt, serier okontrollerade. Se `docs/E13_RESEARCH_DECISION.md` och `docs/NEXT_EDGE_PRIORITY.md` |
| E12, insynskluster i USA (2026-11-05, G2 2026-11-10) | **NO-GO, LOW-PRIORITY. Hypotesen oprövad** | Fryst CIK-spärr föll. E12-G2: börsnoterade rörelsebolag täcks utan väsentlig överlevnadsbias (försvunna 96 %), men minsta upptäckbara alfa 8,3 % per år ligger över kostnaden. Slutgranskning 2026-11-11: kostnad med IBKR cirka 3–4 %, styrka 3,8–6,4 %, E12-G3 inte motiverad. Se `docs/E12_G3_DECISION.md` och `docs/NEXT_RESEARCH_PRIORITY.md` |
| E17, små kontantuppköp i USA (D1 2026-11-11, D2 2026-11-12) | **FURTHER DATA VALIDATION REQUIRED. Inget avkastningstest** | D1: 982 affärer, spärr 2 föll (står kvar). D2-universum B: 905 affärer, 27 brutna (3,0 %), 0 oavgjorda. Blindprov: utfall och urval håller, K4 (tidsstämplar) föll på förslag före avtal. Se `docs/E17_D2_RESEARCH_DECISION.md` |
| E11, odd-lot-erbjudanden i USA (2026-11-04) | **Avvisad som handelsregel före test** | Källskatt på bruttobeloppet. [Karta](docs/GLOBAL_EDGE_OPPORTUNITY_MAP.md) |
| Strategi C, kort mean reversion | **Inte empiriskt testad** | Inte implementerad. Bara en kostnadsberäkning finns, så inget är sagt om dess fördel före kostnad |
| Fast 50/30/20 | **Kandidat vald i efterhand, inte godkänd** | Robust enligt låst regel, ingen trovärdig fördel. CAGR 8,20 %, Sharpe 0,85 |
| Globala aktier, 60/40 | Jämförelser, inte godkända | CAGR 12,12 % och 8,39 %, Sharpe 0,78 och 0,80 |

Fem tidigare hypoteser avslutades i andra mappar: `crypto-bot`, `markov-kelly-engine`, `crypto-hypothesis-research`, `commodity-trend-research` och `multi-asset-research`. De är inte omkörda här.

Läs vidare: [granskning av inriktningen](docs/RESEARCH_DIRECTION_REVIEW.md), [Strategi B](docs/STRATEGY_B_REPORT.md), [Strategi A](reports/strategy_a_baseline.md), [50/30/20](docs/PORTFOLIO_ROBUSTNESS.md), [ISK-skatt](docs/ISK_TAX_MODEL.md).

## Bevisläge
"Verifierat" betyder att räkningen är kontrollerad och går att upprepa. Det betyder inte att antagandena stämmer eller att historien upprepar sig.

### Verifierat
| Vad | Hur |
|---|---|
| Bokföring i SEK | Separat kod utan projektets moduler ger samma slutvärde, kostnader och order: Strategi A, 7 körningar för B och 26 kontroller för portföljen. Skillnad under ett öre |
| Reproducerbarhet | Alla forskningskommandon omkörda, identisk JSON och Markdown utom kodens kontrollsumma. Se [closure_verification.json](reports/closure_verification.json) |
| Look-ahead | Förvanskade framtida kurser ändrar inget tidigare, för A och B |
| Slutprovet | Se nedan |
| Datans oförändrade skick | Checksummor stämmer för 67 filer i de två använda snapshots och 19 äldre filer |
| ISK-skatt 2012–2026 | Skatteverkets tabell. Deras räkneexempel ingår som tester. Regeln stämmer mot Riksgälden för sex år |
| Tester | 221 tester och `mypy --strict` på källkod och tester. Ren installation godkänd. Avsiktliga fel fångas, se [AUDIT.md](docs/AUDIT.md) |
| IBKR:s publika prislistor | Lästa 2026-11-03. Inte bekräftade för ett konto |

### Bygger på antaganden
| Antagande | Varför det spelar roll |
|---|---|
| Spread och slippage, egna uppskattningar | Avgör kostnaden för aktiv handel |
| Dagens prislista gäller hela historien | Avgifterna var andra förr |
| Fyllnad vid öppningen, enligt Yahoo | Verkliga priser kan bli sämre. Testat grovt med fyllnad till stängning |
| Yahoos kurser stämmer | Saknar licens. Bara grov kontroll mot andra fonder |
| Fonderna går att handla och får ligga på ISK hos IBKR | **Inte bekräftat** |
| API och pappersläge fungerar på ISK | **Inte bekräftat** |
| Skatten betalas 3 maj, och avdrag kan utnyttjas fullt ut | Eget antagande. Liten effekt |
| T-bill som placering, utan fondavgift | Proxy. IBKR ger 0 % på SEK under 110 000 kr |
| Fonderna finns kvar, valda i efterhand | Överlevarbias och kunskap om historien |
| Tiden före 2010, USA-noterade fonder | Grov bild av 2008 med en annan metod |
| Skatteregler framåt, scenarier | Inga prognoser. Fribeloppet kan ändras |

### Inte oberoende granskat
- **Allt det här.** Samma författare skrev kod, planer, revision och rapporter. Separat kod fångar kodfel, men inte en regel som missförståtts på samma sätt två gånger.
- **Valet av låsta kriterier,** till exempel t ≥ 2 och reglerna för "robust". De är förhandsbestämda men inte prövade av någon annan.
- **Tolkningen av skattereglerna** för kapitalförsäkring och PEPP, och all skatterättslig tillämpning.
- **Forskningskällorna:** vissa återges ur minnet och är markerade i [STRATEGY_ASSESSMENT.md](docs/STRATEGY_ASSESSMENT.md).
- **De fem tidigare projekten:** har egna kontroller, inte omprövade här.

**Rekommenderad första åtgärd för en granskare:** läs de låsta planerna, kör `verify_closure.py`, och försök sedan hitta regelfel snarare än räknefel.

## Slutprovet från 2023
**Bekräftat: perioden från 2023-01-01 har inte använts i någon strategitest, något urval eller någon jämförelse på den här plattformen.**

- Alla tre rapporter slutar 2022-12-30 och anger `holdout_used: false`.
- Alla kurser, valutakurser, räntor, volymer och utdelningar efter 2022 förvanskades, liksom 14 544 rader i de äldre filerna. Alla tre rapporter blev identiska.
- Motkontroll: samma förvanskning inne i forskningsperioden ändrar resultatet, så kontrollen har verklig kraft.
- Ingen rad i experimentloggens 469 körningar har datum efter 2022 i sin konfiguration.

**Förbehåll, så att bekräftelsen inte tolkas för brett:**
- **Perioden är känd.** Tidigare rapporter i samma repo (`BACKTEST_REPORT.md`, `SEK_UCITS_REPORT.md`, `NETTO_SEK_UCITS_REPORT.md`) visar data till 2026, och författaren känner marknadshistorien. Slutprovet är orört, men inte helt rent.
- **Data finns på disk.** Snapshots innehåller rader från 2023. De skärs bort innan strategier körs. Kvalitetskontrollen `check` läser dem, men den redovisar bara datafel och ingen avkastning.
- **Skattesatser från 2023–2026** ingår i regeltabellen, och statslåneräntan 2,55 % används i framtidsscenarier. Det är regler och antaganden. De påverkar inte backtesterna.
- **Skatten för 2022** förfaller 2023 men räknas som en skuld utan marknadsdata därifrån.

## Reproducera
```bash
cd quant-research
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python audit/verify_closure.py   # kör om allt i en temporär mapp, jämför och skriver reports/closure_verification.json
```

| Resultat | Data | Konfiguration | Kod | Rapport |
|---|---|---|---|---|
| Strategi A | `data/raw/20261103T155101` | `config/research.toml`, `config/strategies.toml` | Körd på `c8d4cd4` | `reports/strategy_a_baseline.*` |
| Kostnader hos IBKR | Inga marknadsdata | `config/research.toml` | Körd på `40203da` | `reports/ibkr_cost_load.*` |
| Strategi B | `data/raw/20261103T190013` | `config/strategy_b.toml`, låst i `40203da` | Körd på `40203da` | `reports/strategy_b_evaluation.*` |
| 50/30/20, skatt | Samma, plus `../data` | `config/portfolio_robustness.toml`, `config/isk_tax.toml`, låsta i `5e26962` | Körd mellan `5e26962` och `eb360e4` | `reports/portfolio_robustness.*` |

- **Slutversionen av koden** reproducerar alla rapporter, utom kodens kontrollsumma. Motorn har ändrats sedan körningarna på sätt som inte påverkar dem, vilket omkörningen visar.
- **Miljö:** Python 3.14.4 och exakta versioner i [environment.lock.txt](config/environment.lock.txt).
- **Experimentlogg:** `experiments/registry.jsonl` är append-only och hade 469 rader vid avslutningen, med omkörningar och avbrutna försök kvar.

**Största risken: kursfilerna finns bara lokalt.** `data/raw/**/*.csv` och `../data/**/*.csv` ligger utanför Git, cirka 16 MB, eftersom Yahoo-data saknar licens för spridning. Checksummorna ligger i Git, så en ändring upptäcks, men försvunna filer går inte att återskapa exakt med ny hämtning. **Säkerhetskopiera `quant-research/data/raw/` och `data/` privat** om resultaten ska kunna köras om senare. Repot har inte heller någon fjärrkopia.

## Systemarkitektur
```text
passive-ucits-simulation/
├── data/                   Äldre kursfiler, används för tiden före 2010
└── quant-research/
    ├── config/             Universum, kostnader, perioder, kriterier, skatt, miljö
    ├── data/raw/<id>/      Snapshots med checksummor
    ├── src/quant_research/
    │   ├── data/           Providers, snapshot, kvalitet, Market och MarketView
    │   ├── strategies/     Vikter från en marknadsvy
    │   ├── backtesting/    Motor, order, kostnader, kontoflöden
    │   ├── tax/            ISK per inkomstår och scenarier
    │   ├── validation/     Perioder, kriterier, statistik, walk-forward, logg
    │   ├── reporting/      Nyckeltal, rapporter, kapital
    │   ├── execution/      Simulerad mäklare, utan nätverkskod
    │   ├── research*.py    Sätter ihop forskningskörningarna
    │   └── cli.py          Kommandon, inget för slutprov eller mäklare
    ├── audit/              Separat bokföring och kontroller
    ├── tests/, experiments/, reports/, docs/
```

**Dataflöde:** provider → snapshot → kvalitetskontroll → `Market` → `MarketView` → strategi → vikter → motor → resultat → nyckeltal → rapport.

**Viktiga gränser:**
- En strategi får bara `MarketView`, som inte kan visa data efter sitt datum.
- Beslut vid stängning fylls tidigast nästa handelsdags öppning.
- `ResearchSplit.research_market` skär bort slutprovet innan strategier körs.
- `LIVE_TRADING_ENABLED = False`. `execution/` saknar nätverkskod.

Mer i [ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Kommandon
```bash
.venv/bin/python -m pytest                                  # tester, bara syntetisk data
.venv/bin/mypy                                              # strict, källkod och tester
.venv/bin/quant-research --root . check <snapshot>          # datakvalitet
.venv/bin/quant-research --root . baseline 20261103T155101  # Strategi A
.venv/bin/quant-research --root . strategy-b 20261103T190013
.venv/bin/quant-research --root . costs
.venv/bin/quant-research --root . edge-e1 E1-20261103T233356
.venv/bin/quant-research --root . edge-e2-t1 E2T1-20261104T001846
.venv/bin/quant-research --root . edge-e8-economics
.venv/bin/quant-research --root . edge-e4-audit E4FI-20261104T010118
.venv/bin/quant-research --root . portfolio
python3 audit/check_strategy_a.py                           # separat bokföring
python3 audit/check_strategy_b.py
python3 audit/check_portfolio.py
PYTHONPATH=src .venv/bin/python audit/run_audit.py          # slutprov, look-ahead, bokföring
PYTHONPATH=src .venv/bin/python audit/run_audit_b.py
.venv/bin/python audit/verify_closure.py                    # hela kontrollen, utan att ändra repot
```
**Observera:** `baseline`, `strategy-b` och `portfolio` skriver över rapporter och lägger till rader i loggen. Använd `verify_closure.py` för att bara kontrollera. `run_audit*.py` och `check_*.py` skriver över revisionsfilerna i `reports/`. `fetch` och `fetch-b` hämtar ny data från nätet.

## Begränsningar
Hela listan finns i [KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md). De viktigaste:
- **Tolv år, få tillgångar och få oberoende händelser.** Perioden gynnades av starka aktier, särskilt USA, och en svagare krona: minst 1,65 procentenheter per år.
- **Ingen överlevarfri data,** så aktieurval kan inte testas opartiskt.
- **CAGR i de frysta rapporterna för A och B** räknas från första stängningen, med en skillnad på högst 0,08 procentenheter. Rätta tal finns i [AUDIT.md](docs/AUDIT.md). Tabellen ovan använder rätt tal för B, medan A visar sin frysta rapport.
- **Rapporterna för A och B är före skatt.**
- **Inga likviddagar, börskalendrar eller inflationsdata.**

## Villkor för att återuppta forskningen
Minst ett av dessa måste vara uppfyllt:

| Villkor | Vad som krävs |
|---|---|
| Ny data | Verkligt ny information, till exempel överlevarfri aktiedata, med klar licens |
| Specifik hypotes | Ekonomisk motivering för varför fördelen finns och varför den inte är bortkonkurrerad, och en väntad fördel före kostnad som klart överstiger kostnaden vid verkligt kapital |
| Större kapital | Så att fasta kostnader blir små. Realtidsdata hamnar under 0,25 % per år först vid cirka 860 000 kr |
| Nya handelsvillkor | Bekräftat väsentligt lägre kostnader, eller avgiftsfria ETF:er via API på ISK |

**Så här startas ett nytt försök:**
1. Läs avvisade hypoteser ovan. Ompröva inte A eller B med nya parametrar på samma data.
2. Kör `verify_closure.py` och testerna, så att utgångsläget är känt.
3. Räkna kostnaden innan något annat, med `costs`.
4. Skriv hypotes, urval, parametrar, jämförelser och kriterier. Committa dem **före** första körningen.
5. Räkna alla försök, även de från tidigare projekt.
6. Kör en gång. Ett avvisat utfall justeras inte på samma data.

**Slutprovet** körs bara för en strategi som klarat alla låsta kontroller, med egna kriterier låsta först och högst en gång. Knappt fyra år kan avslöja fel men inte bevisa en fördel. Ingen handel med riktiga pengar utan ett nytt, uttryckligt beslut, och först efter pappersläge.

## Öppna frågor utanför forskningen
Dessa är användarens egna beslut och kräver ingen ny kod.
- **Risknivå:** hur stor nedgång i kronor som går att bära.
- **Genomförande:** kostnadsjämförelse mellan 2–3 mäklare, inklusive indexfonder utan courtage. Frågorna till IBKR finns i [IBKR_COSTS.md](docs/IBKR_COSTS.md).
- **Skatt:** sammanlagt sparande i ISK, kapitalförsäkring och PEPP mot 300 000 kr.

Inget i det här projektet är personlig rådgivning.
