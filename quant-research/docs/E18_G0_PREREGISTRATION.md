# E18-G0: förregistrering av datakontrollen för teckningsrätter

**Låst 2026-11-17 innan urvalet dras och innan någon täckning mäts.** Maskinläsbar version: `config/edge_e18_g0.toml`. Kod: `src/quant_research/edge/e18.py` och `research_edge_e18.py`, kommandona `edge-e18-g0-sample` och `edge-e18-g0-check`. Gratis data, ingen avkastning, ingen rabatt mot paritet, inget köp.

**Märkning.** [V] läst i källan. [S] sökreferat. [M] mätt här. [A] mitt antagande.

## 1. Åtkomst, prövad före frysningen [M]
Nedan står det som redan var känt när gränserna sattes. Det redovisas för att ingen ska tro att gränserna valdes blint.
| Fråga | Svar |
|---|---|
| Publik källa | Den prisadress som nasdaq.com själv använder: api.nasdaq.com `nordic/search` och `instruments/{id}/chart/download`. Den svarar utan inloggning med ett ärligt klientnamn. Den är **inte dokumenterad som API** och har inga publicerade villkor för automatisk hämtning. Nasdaqs användarvillkor gick inte att läsa (tidsgräns) |
| Fält | Per dag: köp- och säljkurs vid stängning, öppning, högsta, lägsta, stängning, medelkurs, volym, omsättning och antal avslut. **Orderdjup finns inte** |
| Pågående rätt (ORX TR) | Full serie från första handelsdagen, med köp- och säljkurs och volym |
| BTA före första avslut | Rader finns men alla fält är tomma. Det går att skilja från en serie som saknas |
| Identitet | API-id (till exempel TX7925630) är **inte** orderboks-ID:t i börsmeddelandet (568089). Det gemensamma är ISIN |
| Förfallen rätt i sökningen | Försvinner inom två handelsdagar (BRIGHT TR). Gamla rätter (CANTA TR, juni 2026) hittas inte på ISIN eller kortnamn |
| Förfallen rätt med känt id | Serien finns kvar. Jag gjorde ett enda prov med ett **härlett** id (TX7885810 = BTA-id minus 2) och fick hela serien. **Härledda id används inte i G0.** Det är ingen dokumenterad väg, och uppräkning av id vore att kringgå hur källan är tänkt att användas |
| Avnoterade bolag | Kungsleden och Meda saknas i sökningen. Yahoo ger 404 |
| Dokumenterade alternativ | Nasdaq Nordic HistoricalView med order- och avslutsdata per dag, äldre filer via Market Data Sales, i prislistan från 436 euro per tillgångsslag [S]. End-of-day-filen kostar 986 euro i månaden [S]. FinBas kräver anknytning till ett lärosäte, och täckning av rätter är inte dokumenterad [V] |

**Följd:** D1 och D3 väntas falla. Kontrollen bekräftar och dokumenterar det på ett låst urval. Gränserna är desamma som föreslogs 2026-11-16, före åtkomstproven, och de är inte justerade efteråt.

## 2. Mekanismen i formler
- **Villkor.** Teckningskurs *K*. Antal rätter per ny aktie *m*.
- **Under teckningstiden.** Stamaktien kostar *S*, rätten *R* och BTA:n *B*.
- **Paritet.** Det teoretiska värdet av en rätt är *Rₚ = (S − K) / m*. *S* handlas redan utan rätt (ex-rätt), så den räknas direkt.
- **Observerad rabatt** mot stängningskurser: *d = (Rₚ − R) / Rₚ*. Den visar hur priserna förhåller sig till varandra. **Den är ingen vinst som går att ta hem.**
- **Rabatt som går att handla:**
  - kostnad per ny aktie: *m · R_ask + K + courtage*
  - värde per ny aktie: *S_bid* eller *B_bid* den dag BTA:n eller aktien kan säljas
  - vinst: *π = S_bid(t₂) − (m · R_ask(t₀) + K) − kostnader*, där *t₀* är köpet och *t₂* försäljningen
- **Aktierisken.** *π* innehåller *S(t₂) − S(t₀)*, så strategin har full aktierisk från köp till försäljning. Bara köp är möjligt, så risken kan inte säkras i ISK.
- **Tider:**
  - Rättens sista handelsdag ligger normalt 2–3 handelsdagar före teckningstidens slut [A].
  - Förvaltare som Avanza och Nordnet har ofta en egen sista dag för anmälan, 1–2 bankdagar före emittentens [A, kontrolleras i G0:s del om genomförande].
  - BTA bokas efter betalning och omvandlas till aktie när emissionen registrerats hos Bolagsverket, normalt 2–6 veckor senare [A].
  - **BTA:n är inte säkert säljbar.** Både ORX BTA och BRIGHT BTA saknade avslut i provet [M]. Fram till omvandlingen kan kapitalet vara bundet.
- **Glöms teckningen bort** förfaller rätterna utan värde. Missad sista dag hos förvaltaren betyder hela insatsen i rätter.

## 3. Ram och urval
- **Ram.** Nasdaq Stockholms börsmeddelanden om notering av vanliga teckningsrätter på Main Market 2010–2022, ur de redan sparade meddelandena (sha256 `3c7b0f98…7cdad`). Uniträtter utesluts. Meddelanden utan exakt ett rättblock eller utan emittentmening utesluts och listas.
- **Strata, enligt låst regel:**
  - *listad:* emittenten finns i dag som "Shares"-instrument i Nasdaqs sökning, och det rensade namnet är lika med det rensade emittentnamnet eller börjar med det, eller tvärtom
  - *avnoterad:* emittenten hittas inte så
  - Namnbyten hamnar fel, som avnoterad. Det redovisas men rättas inte.
- **Urval.** 15 per stratum i ordning efter sha256(frö | meddelande-id), med fröet `e18-g0-20261117`. Har ett stratum färre än 15 tas alla.
- **Precision.**
  - Med 27 av 30 klaras D1 med sannolikheten 0,94 om sann täckning är 95 %, och 0,32 vid 85 %.
  - Med 13 av 15 avnoterade klaras det med 0,96 vid 95 % och 0,40 vid 80 %.
  - Wilson-intervall: 0 av 15 ger 0–20 %, och 0 av 30 ger 0–11 %.
  - Provet räcker för att skilja "nästan allt finns" från "nästan inget finns", inte för ett precist mått mellan 80 och 95 %. Den skillnaden avgör inte beslutet.

## 4. Kontroller per emission
| # | Kontroll | Klarad om |
|---|---|---|
| D1 | Rättens serie har handlade rader i fönstret, hittad via dagens publika sökning på ISIN eller kortnamn | ≥ 27/30 och ≥ 13/15 avnoterade |
| D2 | Stamaktiens serie i fönstret, via dagens sökning på emittentens namn | ≥ 27/30 och ≥ 13/15 avnoterade |
| D3 | BTA:ns serie finns, med eller utan avslut (`listed_no_trades` räknas, `missing` gör det inte) | ≥ 27/30 |
| D4 | Volym syns i rättens handlade rader | ≥ 27/30 |
| D5 | Köp- och säljkurs syns i rättens handlade rader | ≥ 27/30 |
| D6 | Ett emittentmeddelande 1–180 dagar före rättens första handelsdag innehåller både teckningskurs och kvot, enligt de låsta reglerna i `detect_terms` | ≥ 27/30 |
| D7 | Emittentens teckningstid finns i ett sådant meddelande | ≥ 27/30 |
| D8 | ISIN i varje hittad serie är detsamma som i börsmeddelandet | 0 avvikelser |
| E1 | Median av rättens relativa stängningsspread de tre sista handlade dagarna | ≤ 10 % |

- **Fönster:** för rätt och aktie från första handelsdagen −7 till sista +7 kalenderdagar. För BTA:n första handelsdagen till +90 dagar.
- **D6 och D7** prövas på högst åtta meddelanden per emission, de senaste före första handelsdagen, som söks med de låsta orden i koden.
- **Fem fall** läses för hand och redovisas, men ändrar inte utslaget.

**Saknat jämfört med aldrig handlat:**
- *missing* betyder att källan inte gav någon serie.
- *listed_no_trades* betyder att serien finns men att inget avslut skett.
- En rätt som aldrig handlats räknas inte som täckt i D1. Det är ovanligt, eftersom rätter ges till alla ägare, och redovisas om det händer.

## 5. Beslutsregel
- **DATA-BLOCKED** om någon av D1–D8 faller.
- **NO-GO** om alla klaras men E1 överstiger 10 %. En så stor spread kräver en rabatt som inget publicerat stöder.
- **GO TILL G1-DESIGN** annars. GO tillåter bara design, inget lönsamhetstest och inget köp.

Faller D1 bedöms om en framåtriktad observationsstudie med pappershandel går att utforma, men den startas inte. Den skulle registrera id för pågående rätter och deras serier medan de finns, och kan inte ge historisk validering.

## 6. Det G0 inte gör
- Den räknar ingen paritet, rabatt eller avkastning.
- Den läser ingen stängningskurs efter rättens sista handelsdag i något analytiskt syfte. Serierna hämtas bara för att räkna rader och fält.
- Den använder inga härledda id, inga inloggningar och inga betalda källor.

## Tillägg före förseglingen, 2026-11-17
Alla fyra ändringar gjordes efter frysningen `ef0912c` men **innan någon täckning mättes**. De rör bara tolkningen av börsmeddelandena och frågegränsen. Fröet, strata, gränserna och beslutsregeln är oförändrade. Urvalet drogs om med samma regel efter varje rättelse.

| # | Fel | Rättelse |
|---|---|---|
| 1 | Från 2020 skriver Nasdaqs mall "the subscription rights in Nasdaq". Sju meddelanden fick emittenten "Nasdaq" och hamnade fel som avnoterade. Vissa meddelanden har datum som 1/11/2021 | Emittenten tas ur rubriken i första hand. Datum i formen M/D/ÅÅÅÅ läses |
| 2 | api.nasdaq.com svarar ibland 400 under belastning | Upp till tre nya försök med väntetid, så att en strypt fråga inte räknas som saknad data |
| 3 | En rubrik har ett skrivfel i meddelandenumret ("(16/!2)"). Tecknet "!" gav 400 i sökningen | Parenteser med siffror tas bort ur rubriken, och skiljetecken tas bort ur namnnyckeln |
| 4 | Äldre formuleringar: "Or derbook ID", inget kommatecken före "the", "25 th , 2011", "2013 ," och rubriker utan "paid subscription" | Texten normaliseras före tolkningen, och rubriken läses också som "subscription rights of/in X" |

**Ram efter tilläggen:** 242 emissioner, 103 listade och 139 avnoterade. 6 är uteslutna: två med två rättklasser (Sweco, Midsona), en med företrädesrätter för preferensaktier (Sagax) och tre utan rättblock i meddelandet (Eniro, Karo Pharma, Nordic Mines). Före tilläggen var ramen 222 emissioner med 26 uteslutna.

**Kända felklassningar i strata, inte rättade:** namnbyten räknas som avnoterade, till exempel CLX (nu Sinch) och Oasmia (nu Vivesto).
