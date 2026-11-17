# E12-G3, E14-G1 och E15-G1: förregistrering

**Låst 2026-11-17, före köp och innan någon licensierad data finns lokalt.** Maskinläsbar version: `config/sharadar_gates.toml`. Koden byggs och testas på syntetiska data före köpet och läggs till som ett daterat tillägg innan riktig data hämtas.

**Spärrarna läser ingen avkastning på signalhändelser.** De mäter täckning, justeringar och styrka.

E12-G2:s beslut står kvar. G2:s valideringsprov används inte som oberoende belägg. Nya prov dras med fröet `sharadar-gates-20261117`. Slutprovet från 2023 används inte.

**Märkning.** [V] läst i källan. [S] sökreferat. [M] mätt här. [A] mitt antagande.

## Gemensamt för de tre
- **Data:** Sharadar SEP (kurser, även avnoterade), ACTIONS, TICKERS (CIK, SIC, permaticker) och METRICS (börsvärde per dag). Signalerna kommer från SEC, gratis. Faktorerna (Carhart) kommer från Ken French.
- **Identitet:** händelsens CIK kopplas till Sharadars permaticker med en giltighetstid via TICKERS. Det fungerade i E12-G2 [M]. Kända fällor:
    - Sharadar flyttar historik till efterträdarens CIK.
    - Återanvända symboler skarvas, till exempel CCE och PNK.
    - Kopplingen görs därför på CIK och datum, inte på symbol.
- **Slutdatum:** rader efter 2022-12-30 tas bort redan vid inläsningen.
- **Kostnad för en köp- och säljrunda, frusen från E12-kostnadsgranskningen [M]:**
    - IBKR i ISK, cirka 0,8–1,0 % per runda i små amerikanska bolag, där spreaden dominerar
    - 4 rundor per år och plats ger 3,1–3,9 % per år
    - 15 % källskatt på utdelningar
- **Överlapp och samvariation:**
    - Testet görs i kalendertid. En månadsportfölj består av alla pågående händelser med lika vikt, och enheten är månaden.
    - Händelser som överlappar i tid och samvarierar räknas därför inte som oberoende.
    - Kapacitet med 8–10 platser redovisas separat och är inget test.

### Styrkemetod
- **MDE per år** = (z₁₋α/₂ + z₀.₈) · σ_m · 12 / √T, med α = 0,05/3 tvåsidigt (z totalt 3,236), där T är antal månader. Formeln är granskad i [E12_POWER_MODEL_AUDIT.md](E12_POWER_MODEL_AUDIT.md).
- **Före köp (ex ante):** σ_m = σ_i · √(ρ + (1−ρ)·E[1/N]), med σ_i 13–16 % per månad och ρ 0,01–0,02. Värdena kommer från E12-granskningen och antas gälla även för E14 och E15 [A]. Det ger σ_m cirka 1,3–2,3 %.
- **Efter köp (mätt):** 200 placeboportföljer utan signal inom ±12 månader, matchade på storleksgrupp, SIC-bransch med två siffror och kalendermånad. Varje månad har samma antal positioner som hypotesen och samma innehavstid.
    - σ_m är standardavvikelsen i Carhart-residualen.
    - Den övre 80 %-gränsen tas via block-bootstrap (12 månader, 2 000 dragningar).
    - Hela fördelningen redovisas.
- **Vad placebomåttet är och inte är:** det mäter bruset i en portfölj med samma konstruktion utan träffsäkerhet, alltså nollfördelningen för testet. **Det visar inte residualvolatiliteten i den oprövade strategin.** Signalbolagen kan ha andra exponeringar (fallna aktier, mikrobolag). Avvikelsen kan bara mätas i lönsamhetstestet, och dess förregistrering ska då använda den högre av de två skattningarna.

### Gemensamma kontroller (C1–C3), på nya prov om 200 händelser per hypotes, stratifierade på kvar eller senare avnoterad
| # | Kontroll | Klarad om |
|---|---|---|
| C1 | Händelsens CIK kopplas till en permaticker med en kurs i SEP på inträdesdagen | ≥ 95 %, och skillnaden mellan kvarvarande och avnoterade ≤ 5 procentenheter |
| C2 | 50 slumpade rader ur ACTIONS 2010–2022 (split, utdelning, avknoppning): justerad mot ojusterad kurs stämmer med händelsen inom 0,5 % | ≥ 48/50 |
| C3 | Avnoterade bolag har en sista stängningskurs inom 5 handelsdagar från avnoteringen | ≥ 90 % |

### Styrkekontroll P1
Klarad om placebons övre 80 %-gräns för σ_m ≤ gränsen nedan, så att MDE ≤ 5 % per år.

### Utslag per hypotes
- **GO till förregistrering av ett lönsamhetstest:** C1–C3 och P1 klarade.
- **NO-GO:** annars.

Bland dem som klarar sig väljs den med lägst uppmätt MDE. Vid lika väljs E12. Ett lönsamhetstest förregistreras separat och körs bara efter ditt uttryckliga beslut.

## E12-G3: insynsköp i kluster (USA)
| Del | Fastställt |
|---|---|
| Mekanism | Insynspersoner som köper samtidigt kan ha information som priset inte har tagit in helt. Publicerat: reaktionen sker främst dag 1 [V, Zhao 2026, sammanfattning]. E12 handlar efter dag 1 |
| Händelse | Kluster av köp på öppna marknaden enligt E12-G2:s frysta regler (`config/edge_e12_g2*.toml`) |
| Signalkälla | SEC:s insynsdata. FILING_DATE stämmer med inlämningsdagen i 88 av 88 fall [M] |
| Identitet | CIK i handlingen, kopplad till permaticker |
| Antal | 4 316 användbara kluster 2016–2022 och 11 059 för 2006–2022 [M] |
| Period, T | 2006-01 till 2022-12, 204 månader |
| Inträde och innehav | Nästa öppning efter inlämningsdagen, 63 handelsdagar |
| MDE före köp | 3,5–6,3 % per år [A, enligt formeln ovan] |
| Gräns för σ_m | **1,82 %**, oförändrad från [E12_G3_DECISION.md](E12_G3_DECISION.md) |
| Hinder som återstår | Ingen alfa efter dag 1 enligt nyaste studien [S]. Spreadarna (2,3 % per år) är antagna |

## E14-G1: första 13D-anmälan (USA)
| Del | Fastställt |
|---|---|
| Mekanism | En ägare över 5 % med avsikt att påverka. Publicerat: avkastning kring anmälan utan senare återgång [S, Brav m.fl. 2008]. Det är oklart hur mycket som återstår efter att anmälan publicerats |
| Händelse | Första SC 13D (inte /A) per kombination av målbolag och anmälare, där målbolaget är stamaktie på NYSE, Nasdaq eller NYSE MKT på anmälningsdagen. Fonder, SPAC-bolag och egenanmälan utesluts. **Syftet klassas inte ur text** (E17:s lärdom). Det späder ut aktivismen med passiva och uppköpsrelaterade anmälningar |
| Dubbletter | En händelse per målbolag inom 63 handelsdagar. Första anmälan gäller |
| Signalkälla | EDGAR:s index med acceptanstid (UTC, E17:s lärdom) |
| Identitet | Målbolagets CIK, kopplad till permaticker |
| Antal | 2 220 första 13D i hela SEC under 2019 [M]. Andelen med börsnoterade målbolag är okänd, uppskattningsvis 800–1 200 per år [A] |
| Period, T | 2010-01 till 2022-12, 155 månader |
| Inträde och innehav | Nästa öppning efter acceptanstiden, 63 handelsdagar |
| MDE före köp | 4,1–7,2 % per år [A] |
| Gräns för σ_m | **1,60 %** |
| Hinder som återstår | Utspädning med icke-aktivister. Det mesta av rörelsen kan ligga före inträdet. Fristen kortades till 5 arbetsdagar 2024, så historien skiljer sig från i dag |

## E15-G1: kursdrift efter rapport ur XBRL (USA)
| Del | Fastställt |
|---|---|
| Mekanism | Investerare underreagerar på resultatöverraskningar. Publicerat: kraftigt försvagad sedan 2006 och i mikrobolag från cirka 2016 [S, Martineau 2022], men ifrågasatt i nyare arbeten [S] |
| Händelse | 10-Q och 10-K i SEC:s Financial Statement Data Sets med vinst per aktie efter utspädning (före utspädning om den saknas) för rapportens eget kvartal, som först rapporterad |
| Signal | SUE = (EPS_q − EPS_q−4) / standardavvikelsen i de 8 föregående säsongsändringarna. Köp översta decilen bland månadens händelser |
| Signalkälla | Acceptanstid i datamängdernas `sub`-tabell [M] |
| Identitet | Bara CIK, ingen symbol i XBRL [M]. Kopplas via TICKERS |
| Antal | Cirka 16 000 rapporter per år för börsnoterade bolag [A], varav cirka 1 600 i toppdecilen |
| Period, T | 2012-01 till 2022-12, 131 månader. Det krävs 8 ändringar och data från 2009 |
| Inträde och innehav | Nästa öppning efter acceptanstiden, 60 handelsdagar. **Resultat-8-K:n kommer före 10-Q:n, med en median på 1 dag, 26 % över 5 dagar och 9 % över 20. Den första reaktionen missas alltså** [M, 174 bolag, skevt urval] |
| MDE före köp | 4,4–7,8 % per år [A] |
| Gräns för σ_m | **1,47 %** |
| Hinder som återstår | Publicerad nedgång. Mikrobolag med hög kostnad. Restateringar (bara först rapporterade värden används) |

## Vad som bara går att mäta efter köpet
σ_m, C1–C3, faktiskt antal händelser med kurs, avnoteringar och storleksfördelningen. Före köpet finns bara MDE-intervallen ovan, och alla tre korsar gränsen på 5 %.
