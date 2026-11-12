# Projektöverlämning: quant-research

**Status 2026-11-04: forskningen återupptogs efter beslut, som Edge Discovery.** Se [nästa steg](docs/EDGE_DISCOVERY_NEXT_STEPS.md) och [E1-rapporten](docs/EDGE_E1_REPORT.md). Texten nedan gäller avslutningen 2026-11-03 och är oförändrad i sak. All kod, alla tester och alla dokument är bevarade. Det finns ingen livehandel och ingen kod som når ett riktigt konto.

## E17-D2: exakt läge 2026-11-12 (för nästa session)
**Klart och committat** (senaste `ffb8760` plus denna commit): förregistrering `docs/E17_D2_PREREGISTRATION.md` och `config/edge_e17_d2.toml` (fryst `cd6b4de`), kod `src/quant_research/research_edge_e17_d2.py` och `edge/e17_blind.py` med tester, handbeslut på 166 affärer `config/edge_e17_d2_adjudication.toml`, regelbeslut `config/edge_e17_d2_rule_calls.toml`, universum B i `reports/e17_d2_universe*.json(l)`, rapporterna `docs/E17_D2_OUTCOME_AUDIT.md` och `docs/E17_D2_UNIVERSE_CHANGES.md`. Utkast, inte committat före denna commit: `docs/E17_D2_ANNOUNCEMENT_TIMING.md` (K4-avsnittet tomt).

**Uppmätt hittills:** B 905 affärer (77 borttagna, 24 omklassade, 143 tidigare beslutstid). K1 klarad (0 oavgjorda mot halvbredd 1,12 %), K5 klarad (0,22 punkter), K6 klarad (25/27 = 92,6 %), K7 klarad (median 18 öppna). Styrka på B: minsta upptäckbara alfa 2,4 % centralt (1,7–3,5 %). Avvikelser från protokollet redovisas i rapporterna (regelflaggor bekräftade för hand, 21 handborttagningar utanför regellistan).

**Blind granskning:** 60 paket (45 fullbordade, 15 övriga, frö `e17-d2-blind-20261112`) i `~/Projects/e17-d2-blind-review/cases/`, instruktioner `INSTRUCTIONS.md`, svar i `answers/case_NN.json` (utanför repot, skrivs av tre AI-granskare). Nyckeln case→affär ligger i `data/raw/E17SEC/d2/blind_key.jsonl`. Paketen kan byggas om med `edge-e17-d2-bundles <mapp>` från cachen.

**Kvar, i ordning:**
1. Kontrollera att alla 60 svar finns. Kör `edge-e17-d2-blind-compare ~/Projects/e17-d2-blind-review/answers` (hashar och kopierar svaren till `reports/e17_d2_blind_answers/` före jämförelse).
2. Avgör varje oenighet mot handlingarna i `config/edge_e17_d2_blind_resolution.toml` (`[cases."<event_id>"] outcome = "d2"|"reviewer"|"both_wrong"`, samma för eligibility, price, first_public, first_filing), kör jämförelsen igen → K2, K3, K4.
3. Skriv `docs/E17_D2_INDEPENDENT_REVIEW.md`, fyll K4 i tidsrapporten, skriv `docs/E17_D2_RESEARCH_DECISION.md` med beslutsregeln i förregistreringen punkt 7.
4. Uppdatera `experiments/edge_hypotheses.json` (E17), `docs/DECISION_LOG.md` och denna handover. Kör pytest, `.venv/bin/python -m mypy` och `audit/verify_closure.py`. Committa.

**Miljö:** repot flyttades till `~/Projects/passive-ucits-simulation`; `.venv` är ominstallerad (`pip install -e ".[dev]"`). `.venv/bin/mypy` har fel tolkarväg, använd `python -m mypy`. Starta inga parallella subagenter utan att fråga användaren (kvotskäl).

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
| E17, små kontantuppköp i USA (D1 2026-11-11, D2 pågår 2026-11-12) | **Datainsamling. D2 halvvägs, inget beslut** | D1: 982 affärer, spärr 2 föll (står kvar). D2-universum B: 905 affärer, 27 brutna (3,0 %), 0 oavgjorda, K1/K5/K6/K7 klarade; K2–K4 väntar på blind granskning. Se avsnittet E17-D2 nedan |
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
