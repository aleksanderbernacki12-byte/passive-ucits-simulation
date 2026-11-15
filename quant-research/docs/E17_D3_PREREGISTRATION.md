# E17-D3: förregistrering

**Fryst 2026-11-15, innan reglerna körts på någon affär utanför utvecklingsuppsättningen och innan något valideringsfall dragits.** Maskinläsbar version: [edge_e17_d3.toml](../config/edge_e17_d3.toml). Regelkod: `src/quant_research/edge/e17_d3.py` och `src/quant_research/research_edge_e17_d3.py`, fryst i samma commit.

**Frågan:** går det att återskapa historiskt genomförbara investeringsbeslut i små kontantuppköp ur SEC-handlingar, utan väsentlig look-ahead?

**Vad D3 inte gör:** läser ingen kurs, räknar ingen avkastning, köper inga data och rör inget konto. D2 står kvar som fallen på K4 ([rättelsen](E17_D2_K4_CORRECTION.md)). D2:s utfallskategorier och tider används oförändrade.

## Vad som redan är känt, och därför inte blint
- **Utvecklingsuppsättningen:** de 60 fallen i D2:s blinda prov. Reglerna skrevs om sju gånger mot dem (se nedan). De räknas aldrig som valideringsbelägg.
- **D2:s fynd:** förslag före avtal i going private-affärer, en villkorad betalning som ordlistan missade, och anbudsflaggan fel i 4 av 53.
- **Ingen D3-regel har körts på de övriga 922 affärerna** före frysningen.

## 1. Händelsen
**Primär händelse:** det första offentliggörandet av ett undertecknat, slutligt avtal om kontantförvärv av målbolagets stamaktier. Ett icke-bindande förslag, en intresseanmälan, en avsiktsförklaring eller ett bud utan avtal blir **aldrig** händelsen. Sådant registreras separat.

Per affär registreras:

| # | Fält | Hur |
|---|---|---|
| 1 | Tidigaste offentliga förslag | Målbolagets handlingar (8-K med punkt 1.01/7.01/8.01 och bilagor, DEFA14A, SC 13D, SC TO-C, SC14D9C, SC TO-T, SC 14D9, SC 13E3) upp till 365 dagar före offentliggörandet, plus daterade meningar om offentliggjorda förslag i bakgrundsavsnittet |
| 2 | Bindande eller inte | Icke-bindande vid "non-binding", "preliminary", "indication of interest", "letter of intent" eller "no assurance". Bindande om det är ett inlett anbud (SC TO-T) utan avtal. Annars okänt |
| 3 | Datum för det undertecknade avtalet | "Agreement and Plan of Merger, dated as of …" eller "On …, … entered into …" i den kvalificerande handlingen, annars bakgrundsavsnittet |
| 4 | Tidigaste verifierbara offentliggörande | Det tidigaste av: SEC:s mottagningstid för den kvalificerande handlingen, pressmeddelandets datumrad om den är tidigare, ett pressmeddelandedatum i handlingens bilageförteckning (högst 30 dagar tidigare, inte före avtalet), och en daterad mening i bakgrundsavsnittet om att avtalet offentliggjordes (inte före avtalet) |
| 5 | SEC:s ursprungliga mottagningstid | För den kvalificerande handlingen |
| 6 | Kontantersättning vid offentliggörandet | Punkt 3 nedan |
| 7 | Tidigaste genomförbara handelsdag | Exakt SEC-tid: nästa öppning på NYSE efter mottagandet. Bara ett datum: nästa handelsdag efter datumet, eller samma dags öppning om källan säger "före börsens öppning" |

**Kvalificerande handling:** ett uttryck för ett undertecknat avtal ("entered into", "signed", "executed", "reached", "announced a definitive", "has agreed to be acquired", "pursuant to the merger agreement", "merger agreement dated") vars omgivande 300 tecken handlar om förvärv eller fusion, plus ett kontantpris per aktie, och en inledning (de första 2 500 tecknen) som inte är ett förslag, om den inte också anger avtalet. En 8-K läses tillsammans med upp till fyra bilagor. Sökfönstret är 120 dagar före D1:s beslutstid till 2 dagar efter.

**Oavgjort:** ingen kvalificerande handling, ett avtalsdatum efter offentliggörandet, eller en datumrad mer än en dag före avtalsdatumet. Oavgjorda affärer stannar i universumet och räknas. De går inte att handla.

**Kända gränser, sagda nu:** köparens egna handlingar under köparens CIK och nyhetsbyråer läses inte. Ett pressmeddelande som bara köparen lämnade syns bara om målbolaget nämner det i bilageförteckningen eller bakgrunden. Ett datum utan klockslag ger alltid nästa handelsdag, vilket kan göra inträdet en dag sent men aldrig för tidigt.

## 2. Ersättningen
**Priset** är det belopp avtalet definierar som "Merger Consideration" eller "Offer Price", annars det första kontantpriset per aktie. Parvärden, konverterings- och lösenpriser, tak efter "up to" och belopp per dollar är aldrig priset. **Slutligt betalt belopp ersätter aldrig det tillkännagivna.**

| Klass | Behandling |
|---|---|
| Fast kontant | Med |
| Intervall på högst 2 % av den nedre gränsen | Med, den nedre gränsen är priset |
| Bredare intervall | Ute |
| Villkorad: CVR, earn-out, milstolpsbetalning, tilläggsersättning, pris "up to", definierad "Additional Consideration" | Ute |
| Justering för nettokassa, rörelsekapital eller skuld nära priset | Ute |
| Escrow eller holdback nära priset | Ute |
| Aktier eller val mellan aktier och kontant | Ute |
| Pris som inte går att läsa | I universumet som oavgjord ersättning, går inte att handla |

**Konkurrerande bud, prisändringar och ändrade avtal** ändrar aldrig händelsens pris. De hör till D2:s utfallskategorier.

## 3. Affärens struktur
- **Byggs ur de formulär som faktiskt lämnades** med målbolaget som avsändare eller föremål, från 5 dagar före offentliggörandet till D2:s utfallstid (högst 400 dagar). Strukturen härleds aldrig ur allmän fusionstext.
- **Tvåstegsaffär med anbud:** SC TO-T eller SC 14D9 (inte 14D9-C) lämnades.
- **Fusion med röstning:** DEFM14A, PREM14A, DEFM14C eller PREM14C och inget anbudsformulär. **Båda** ger `tender_and_vote`. **Inget av dem** ger `unknown`.
- **Den tillkännagivna strukturen** registreras också ur texten ("will commence a tender offer" eller röstning).
- **För en svensk privatinvesterare:** vid fusion med röstning behövs ingen åtgärd, eftersom aktierna löses in. Vid anbud med uttalad efterföljande fusion (251(h), short-form, second-step, top-up) är det frivilligt att lämna in aktierna, och de som inte lämnas in löses in senare. Vid anbud utan sådan uppgift behöver aktierna lämnas in, och inlösen är obekräftad. Om IBKR:s ISK tar emot anbudsinstruktioner är fortfarande okontrollerat.
- **Delbud och bud utan avtal** är redan uteslutna i D2.

## 4. Valideringsprovet
| | |
|---|---|
| Frö | `e17-d3-validation-20261115` |
| Universumsstratum | 100 affärer med D3-status `tradable`, `unresolved_timing` eller `unresolved_consideration` |
| Uteslutet stratum | 20 affärer uteslutna av D2 eller av D3:s ersättningsregler |
| Uteslutna ur urvalet | Varje affär som redan lästs för E17: D1:s handprov (30), D2:s handbeslut (166), D2:s bekräftade regelbeslut och alla regelflaggor, och D2:s blinda prov (60) |
| Granskare | Tre AI-agenter ur samma modellfamilj, cirka 40 fall var, en granskare per fall. **Inte människor och inte fullt oberoende** |
| Blindhet | Paketen innehåller bolagsnamn, CIK, en ungefärlig period, filinglistan och dokumenttext. Inget D1-, D2- eller D3-fält och inget stratum. D3:s svar för provet skrivs och hashas (`reports/e17_d3_predictions_digest.json`) innan paketen byggs |
| Utslag | Varje oenighet avgörs mot handlingarna i `config/edge_e17_d3_resolution.toml`. En oavgjord oenighet räknas som D3-fel. Ett saknat svar räknas som fel i varje kontroll |
| Återanvändning | En regel som ändras efter frysningen blir en ny version och poängsätts aldrig på det här provet |

### Provstorlek
Gränserna gäller den ensidiga övre 95 %-gränsen (Clopper–Pearson), inte den observerade andelen. Noll fel bevisar alltså inte noll felrisk.

| Fall | Tillåtna fel för gränsen 5 % | Övre gräns vid noll fel |
|---:|---:|---:|
| 59 | 0 | 4,9 % |
| 93 | 1 | 3,2 % |
| **100** | **1** | **2,95 %** |
| 150 | 2 | 2,0 % |

Hur sannolikt det är att klara gränsen med 100 fall och högst 1 fel, beroende på den verkliga felandelen: 1 %: 74 %, 2 %: 40 %, 3 %: 20 %, 5 %: 4 %. T1 (noll tidiga signaler) klaras med 37 % sannolikhet om den verkliga andelen är 1 %. **T1 är strängt med flit,** eftersom ett för tidigt inträde är look-ahead och snedvrider ett lönsamhetstest åt det gynnsamma hållet. **Det uteslutna stratumet på 20** utesluter bara felandelar över cirka 14 % vid noll fel och är svagt. Det sägs nu.

## 5. Kriterier, låsta här
| # | Kriterium | Gräns |
|---|---|---|
| T1 | Tidiga signaler: D3:s genomförbara öppning före den verifierade tidigaste | **0** av 100 |
| T2 | Tidsfel: tidig, mer än en handelsdag sen, missat avtal (D3 oavgjord men avtalet verifierbart), eller tidsatt utan undertecknat avtal | Övre gräns < 5 % (högst 1) |
| C1 | Ersättning: pris fel med mer än $0,005, eller villkorad betalning felklassad åt något håll | Övre gräns < 5 % (högst 1) |
| C2 | Anbudsflagga fel mot verifierad struktur | Övre gräns < 8 % (högst 3) |
| E1 | Felaktigt medtagna enligt de frysta reglerna på verifierade fakta | Övre gräns < 5 % (högst 1) |
| E2 | Felaktigt uteslutna bland 20 | Övre gräns < 25 % (högst 1). Svagt |
| U1 | Oavgjord tid eller ersättning i D3-universumet | ≤ 5 % |
| U2 | Provfall i universumet utan verifierad genomförbar öppning | ≤ 5 av 100 |
| P1 | Styrka: central minsta upptäckbara alfa (förlust 0,25, brus 0,02, D1:s formel) på handelsbara affärer, och median öppna affärer per månad | ≤ 3 % och ≥ 10 |

En sen signal på exakt en handelsdag räknas inte som fel, eftersom regeln medvetet väljer nästa handelsdag när klockslaget saknas.

## 6. Beslutsregel
| Beslut | Villkor |
|---|---|
| **GO TO PRICE-DATA REVIEW** | Alla nio kriterier klaras. Ger en köpgranskning av kursdata, aldrig ett köp eller ett avkastningstest |
| **DATA-BLOCKED** | T1 och P1 klaras, högst två andra kriterier faller, och rapporten namnger ett specifikt hinder med en konkret lösning som inte består i att validera samma regler igen |
| **NO-GO** | T1 eller P1 faller, eller fler än två kriterier faller, eller felen saknar ett specifikt lösbart hinder |

**Om D3 faller** rekommenderas inte en D4 automatiskt. Först prövas om ett nytt varv realistiskt kan ändra beslutet.

## 7. Utvecklingen före frysningen
Reglerna prövades bara på D2:s 60 fall och syntetiska tester. Ändringarna, i ordning:
1. Tidszonsfel för handavgjorda utfallstider.
2. Ett avtal om konvertibla lån ("Purchase Agreement", "conversion price $35.31") kvalificerade. Avtalet krävs nu i ett förvärvssammanhang, och konverterings-, lösen- och parvärdesbelopp rensas.
3. "reached a definitive agreement", "announced a definitive agreement" och "has agreed to be acquired" lades till.
4. En 8-K prövas nu samlat (huvuddokument och bilagor). Fönstret sträcker sig 2 dagar efter D1.
5. Pressmeddelandedatum i bilageförteckningen räknas som tidigare offentliggörande (Silverleaf: lämnad 9 februari, pressmeddelande 3 februari).
6. Det i avtalet definierade beloppet ("Merger Consideration") går före andra belopp (CIFC, Condor), och parvärde före orden rensas (CafePress).
7. Belopp per dollar ("$0.01 per share for each $0.5 million") hoppas över, och starka tecken på villkorad betalning ("up to $X per share", definierad "Additional Consideration") letas i hela filingens början (Hutchinson).

På utvecklingsuppsättningen ger den frysta versionen China XD 2020-06-15 (avtalet, inte förslaget), Pioneer 2007-05-22, Hutchinson villkorad till $3,62, Cbeyond intervall till $9,97 och fusion med röstning för de fyra som D1 felaktigt flaggade som anbud. **Det är utvecklingsresultat och inget belägg för träffsäkerheten.**

## Avvikelser
Varje avvikelse från det här dokumentet skrivs i [beslutsloggen](DECISION_LOG.md) och i slutrapporten.

## Bilaga: instruktioner till granskarna
<!-- REVIEW-INSTRUCTIONS-START -->
# Blind review of US acquisition filings (E17-D3)

You are an independent reviewer in a data-quality audit. Your answers will be compared with another classification that you must not see. Accuracy matters more than speed. Write "unknown" when the documents do not settle a point; never guess.

## What you may read
- Only the case folders assigned to you under the review folder, and this file.
- Do NOT read any other folder on this machine (nothing under `passive-ucits-simulation` or `quant-research`, nothing under `e17-d2-blind-review`), do NOT read other reviewers' answers, and do NOT use the web. Breaking this rule voids the review.

## A case folder
- `case.txt`: the company and its SEC CIK, and a rough period of interest.
- `filings.tsv`: filings of the forms that matter, with SEC acceptance time in New York time, form, 8-K items, accession and the saved text files.
- `all_forms.tsv`: every filing in the period (form and time only). Use it to see which forms were filed: SC TO-T or SC 14D9 (a tender offer), DEFM14A, PREM14A, DEFM14C or PREM14C (a vote or written consent), Form 25 or 15 (delisting).
- `*.txt`: document text. Proxy and tender documents are long: search for "Background of the", "press release", "publicly announced", "non-binding", "proposal", "Agreement and Plan of Merger", "dated as of", "per share in cash", "Merger Consideration", "Offer Price", "contingent", "escrow", "adjust", "up to", "251(h)", "top-up", "tender offer".

## The question
Find the first **executed, definitive agreement** under which someone agreed to pay **cash** for this company's common shares (a merger agreement or a tender offer agreement). A non-binding proposal, indication of interest, letter of intent or an offer without an agreement is NOT that agreement; record it separately as a proposal. If there is no such agreement (for example the company is the buyer, a blank-check company doing its combination, selling assets, a self-tender, or the deal pays in stock), say so.

Answer from the documents:
1. `deal_found`: true or false.
2. `buyer`.
3. `definitive_agreement_executed`: true, false or "unknown".
4. `agreement_executed_date`: when the agreement was signed (YYYY-MM-DD).
5. `agreement_first_public_date`: the date the executed agreement was first made public (press release, filing, or as stated in the Background section), `agreement_first_public_session`: one of before_open, during_session, after_close, unknown (only say before_open or after_close if a document says so), and `agreement_first_public_source` (file name and a short quote).
6. `first_sec_filing_with_agreement`: {"accession", "acceptance_time"} of the earliest listed filing that states the executed agreement and its price.
7. `earliest_public_proposal`: null, or {"date", "binding": true/false/"unknown", "price", "source"} for the earliest PUBLIC proposal or offer for this company before the agreement (made public in a filing, press release or Schedule 13D, as the documents show).
8. `consideration_type`: one of fixed, narrow_range (a price range at most 2 % wide), wide_range, base_plus_contingent (extra amounts that depend on later events or amounts, an "up to" price), cvr_or_earnout, net_cash_or_working_capital_adjustment, escrow_or_holdback (part of the holders' price), mixed_cash_stock, election, other, unknown.
9. `cash_price_low` and `cash_price_high`: the cash per share as announced with the executed agreement (the same number twice if fixed; the base amount for base_plus_contingent). Never the amount finally paid if it differs.
10. `structure`: statutory_merger (holders vote or consent, no tender offer), two_step_tender (tender offer then merger), tender_and_vote, tender_without_agreement, other, unknown.
11. `back_end_merger_for_untendered_shares`: true, false or "unknown" (for tender offers: do the documents say shares not tendered are converted into the same cash in a following merger?).
12. `exclusion_reason`: none, spac, partial_or_issuer_offer, mixed_consideration, not_fixed_cash, not_listed, no_definitive_agreement, company_is_buyer, not_an_acquisition_of_this_company, other.
13. `listed_exchange`: NYSE, Nasdaq, NYSE American/AMEX, OTC/pink sheets, not listed, unknown.
14. `confidence`: high, medium or low. `notes`: anything odd, contradictory or missing.

## Output
One JSON file per case at `answers/case_NNN.json` (three digits) in the review folder, with exactly the keys above plus `case` (the number). Dates as YYYY-MM-DD, times as given in filings.tsv. Write each file as soon as the case is done. When all your cases are done, reply with one line per case.
<!-- REVIEW-INSTRUCTIONS-END -->

**Avvikelser efter frysningen, 2026-11-15:**
1. **Uteslutet stratum 8 i stället för 20.** När alla redan lästa affärer tagits bort fanns bara 8 uteslutna kvar. Med 8 fall kan E2 inte klaras ens med noll fel (övre gräns 31 % mot 25 %). Gränsen ändrades inte. E2 redovisas som underkänd, och ett fel i E2 avgör inte beslutet ensamt.
2. **Krasch i universumsammanställningen.** Handavgjorda utfallstider utan tidszon fick `universe_summary` att krascha. Rättat i `b9f86fe` före förseglingen av provet. Ingen regel ändrades.
3. **Bilagor hämtade vid avgörandet.** I två fall (Smart & Final, Watford) saknade paketet pressmeddelandet som bilaga. Bilagan hämtades från EDGAR för att avgöra oenigheten. Granskarna såg den inte.
