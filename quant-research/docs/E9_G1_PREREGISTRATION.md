# E9-G1: förregistrering

**Fryst 2026-11-16, innan någon G1-mätning gjorts.** Maskinläsbar version: [edge_e9_g1.toml](../config/edge_e9_g1.toml). G1 är en gratis genomförbarhetskontroll. Den räknar ingen avkastning på dagar i mars–juni, köper inga data och testar inte lönsamhet.

**Märkning.** [V] läst i källan. [S] sammanfattning. [M] mätt här. [A] antagande.

## 1. Mekanismen enligt originalstudien
Läst: Hartzmark och Solomon, NBER w30688 (2022), fulltext [V]. AER-versionen 2025 ("Market-Wide Predictable Price Pressure") är inte läst i fulltext; dess sammanfattning anger en multiplikator på 1,9 [S].

| Punkt | Studien |
|---|---|
| Datum | **Betalningsdagen.** "When we refer to the timing of a dividend, we mean the payment date" [V]. Ex-dagen används bara för fondutdelningar, som saknar betalningsdag |
| Signal | Utdelningar betalda dag t och t−1 (Mkt Div Pay[t−1,t]), delade med marknadsvärdet dagen före. Robust mot marknadsvärde från t−20, t−60 och t−250 [V] |
| Förhandskunskap | I genomsnitt 21 dagar från beslut till ex-dag och 22 dagar från ex-dag till betalning, alltså 43 dagar [V, USA]. Studien visar också att utdelningar på samma kalenderdag tidigare år förutsäger avkastningen, så det är inte en sen reaktion på ny information [V] |
| Avkastning | Värdeviktad marknad samma dag. En standardavvikelse högre utbetalning: +3,2 räntepunkter mot ett snitt på 4,1. Dagar bland årets 10 största: +11,6 räntepunkter. Översta femtedelen cirka 8 mot 2 räntepunkter [V, USA] |
| Kontroller | År×månad-fixa effekter, veckodag, månadsskifte, Fed-möten och andra makrobesked. Robusta standardfel, **inte** klustrade över år [V] |
| Återgång | Ingen återgång inom en månad; efter ett kvartal går det inte att skilja [V] |
| Internationellt | 58 marknader ur Compustat Global, 1986–2017, **Sverige ingår**. Panel med fixa effekter land×år×månad: koefficient 30,2 (t 3,59), 1,2 räntepunkter per standardavvikelse, svagare än i USA (cirka 60) [V]. Ingen landsvis siffra; hur betalningsdagar togs fram internationellt anges inte i det jag läste |

**Slutsats om Sverige.** Panelresultatet motiverar en svensk prövning men lovar ingenting för Sverige ensamt: det är ett genomsnitt med fixa effekter per land och dag. Två skillnader drar åt olika håll. Svenska utbetalningar är samlade till en vårsäsong [A], vilket ger större flöden per dag men färre oberoende tillfällen. En stor andel utländska ägare [A] återinvesterar troligen inte i Sverige.

**De fem datumen hålls isär:** förslag (ofta i bokslutet), beslut (stämman), ex-dag, avstämningsdag och betalningsdag. Pengarna kan återinvesteras först från betalningsdagen. Ex-dagens mekaniska kursfall är inte mekanismen och används aldrig som signal.

## 2. Universum
| Roll | Val |
|---|---|
| Marknaden som genererar flödet | Alla stamaktier på Nasdaq Stockholm Main Market, även de som senare avnoterats |
| Instrumentet som handlas | En ETF eller indexfond på OMXS30. **OMXS30 är inte marknaden** |
| Skalning | Marknadsvärde 20 handelsdagar före, alltså aldrig samma dag |

**U1:** en fri källa ska ge, för minst 95 % av årets kontantutdelningar, punkt-i-tid-listning, antal aktier eller marknadsvärde, och beslutade kontantutdelningar med avstämnings- och betalningsdag. De kandidatkällor som prövas är listade i konfigurationen. **Faller U1 byts marknaden inte ut** mot OMXS30-bolag eller överlevare.

## 3. Ändringar mot utkastet i NEXT_RESEARCH_PRIORITY.md
| Utkast | Nu | Varför |
|---|---|---|
| D2 "bruttoindex minus prisindex" som schema | **Strukets.** Indexets ex-justering används aldrig för flöden | Det ger ex-dagar, inte betalningsdagar, och bara indexbolag |
| D1 index från 2008 | Index från 2008-11-17; säsonger 2009–2022 | Fria indexdata börjar 2008-11-17 [M, före frysning]; Nasdaqs API ger bara tio år |
| D2 30 ex-dagar inom 10 % | V1 och V2: 42 utdelningar, tre per år, primärkälla | Betalningsdagen, inte ex-dagen, måste kontrolleras; stratifierat per år |
| D3 38 av 40 | V1: högst 2 fel av 42 | Samma stränghet, delbart med år. Övre 95 %-gräns vid 2 fel är cirka 14 %, alltså svagt |
| D4 beslutat mot utbetalt aggregat < 5 % | V3: daterade återkallelser 2020 finns i primärkällor | Aggregatet kan inte räknas utan U1 |
| D5 avnoterade < 5 % | V4: mäts bara med en U1-källa | Det finns ingen fri ram för avnoterade bolag [M, före frysning] |
| P1 MDE per dag mot rundans kostnad | P1: MDE mot rimlig bruttoeffekt; E1 separat för netto | Per-dag-MDE och rundkostnad är inte jämförbara storheter |
| K1 villkor belagda | Oförändrad | |
| (saknades) U1 universum, D2 instrument, E1 ekonomi | Tillagda | Krav i uppdraget |

## 4. Validering av betalningsdagar
- **Ram:** Yahoos utdelningar för E1:s 78 aktier. Ramen innehåller bara överlevare och används bara för att dra provet, aldrig som universum.
- **Prov:** 42 utdelningar, tre per år 2009–2022, frö `e9-g1-20261116`.
- **Primärkälla:** Nasdaqs nyhetsarkiv, som är börsens egen distribution med publiceringstid, och bolagets IR-arkiv om meddelandet saknas där.
- **För varje utdelning** registreras förslag, beslut, eventuell återkallelse, ex-dag, avstämningsdag, betalningsdag, belopp, om den är extra, kontanter eller aktier, och antal betalningar per år.

| # | Kontroll | Gräns |
|---|---|---|
| V1 regel | Betalningsdag = avstämningsdag + 3 handelsdagar i Stockholm | Högst 2 fel av 42 |
| V1 källa | Daterat primärmeddelande hittat | Högst 2 saknade av 42 |
| V1 punkt-i-tid | Avstämnings- och betalningsdag publicerade minst 5 handelsdagar före betalningen | Högst 2 fel av 42 |
| V2 Yahoo | Ex-dag och belopp, efter split, stämmer inom 0,5 % | Högst 2 fel av 42 |
| V3 2020 | Daterat förslag och återkallelse, uppskjutning eller sänkning för slumpade 2020-kandidater | Minst 9 av 10 |
| V4 avnoterade | Täckning | Bara med en U1-källa |

## 5. Indexdata
| # | Kontroll | Gräns |
|---|---|---|
| D1 | OMXS30, OMXS30GI, OMXSPI och OMXSGI finns på handelsdagarna | ≥ 99 % |
| D1 | Nasdaqs OMXS30 mot Yahoos ^OMX | Inom 0,10 % på ≥ 99 % av dagarna |
| D2 | XACT OMXS30 finns 2009–2022 | ≥ 99 % av dagarna; utdelningar listade; avvikelse mot OMXS30GI redovisad |

Prisindex är inte investerarens avkastning. ETF:ens avvikelse mot bruttoindex redovisas för alla månader, eftersom den inte är en avkastning på signaldagar.

## 6. Styrka och ekonomi
**Den oberoende enheten är säsongsåret.** Det finns 14 år 2009–2022, varav 7 i prövningshalvan. Framtida T1 jämför, inom varje år, indexavkastningen på K = 8 signaldagar med övriga dagar i mars–juni. Jämförelsen tar hand om vårens säsongsmönster, och t-testet görs över år med 13 frihetsgrader.

| Del | Hur |
|---|---|
| σ och beroende | Dagliga logavkastningar för OMXSPI **bara i kontrollmånaderna juli–februari**. AR(1) och variansförhållande |
| Analytisk MDE | (t₀,₉₇₅,₁₃ + t₀,₈₀,₁₃) × σ × √(1/K + 1/(85−K)) × √(variansförhållande) / √14 |
| Korskontroll | Blockbootstrap (block om 10 dagar) av kontrollmånader på 14 pseudosäsonger om 85 dagar med K signaldagar på ett fast mönster |
| Rimlig bruttoeffekt | β × (årlig utdelningsavkastning × koncentrationsandel / K), med β 30 (internationellt) eller 60 (USA) och andelen 0,3, 0,5 eller 0,7. Årlig utdelningsavkastning = medel av (OMXSGI − OMXSPI) per år, **en planeringsstorlek, aldrig en daglig signal** |
| P1 | MDE per signaldag ≤ rimlig effekt per signaldag vid β 60, andel 0,5, K 8 |
| E1 | Förväntad nettoalfa = K × effekt − 4 rundor × kostnad per runda ≥ 1,0 % av kapitalet per år |

Fyra lager hålls isär:
1. Upptäckbarhet, som prövas i P1.
2. Rimlig bruttoeffekt, som ingår i P1.
3. Netto efter kostnad, som prövas i E1.
4. Kronor för 50 000–100 000 kr, som redovisas.

En säsong kan vara statistiskt upptäckbar men ändå inte lönsam.

## 7. Konkurrerande förklaringar, låsta för en framtida T1
Kontrollerna är valda nu, utan någon avkastning på signaldagar:
- Jämförelse inom samma vårfönster och år (fixa effekter för år×månad).
- Veckodag, månadsskifte (−1 till +3), Riksbankens och Feds räntebesked, svenska KPI-dagar.
- Antal OMXS30-bolag som rapporterar samma dag.
- Global marknad (STOXX Europe 600 samma dag).
- Helgdagsnära dagar.
- Placebo 1: signaldagar flyttade 20 handelsdagar.
- Placebo 2: förra årets schema på samma kalenderdagar, som i studien.

T1 skrivs bara efter ett GO och körs bara efter ett eget beslut.

## 8. Beslutsregel
| Beslut | Villkor |
|---|---|
| **NO-GO** | P1 eller E1 faller. Det falsifierar inte mekanismen |
| **DATA-BLOCKED** | P1 och E1 klaras, men U1, D1, D2, V1, V2 eller V3 faller, och ett specifikt hinder med en konkret lösning namnges |
| **GO TO E9-T1 PREREGISTRATION** | Allt klaras. Ger rätt att skriva T1, inte att köra den |

Alla kontroller körs och redovisas, även om en tidigare faller. Gränserna ändras inte efter resultaten.

## Spaning före frysningen (inga utfall)
- Fri indexhistorik från Nasdaqs indexsajt finns från 2008-11-17, och Yahoos ^OMX från 2008-11-20.
- Nasdaqs öppna API ger tio år.
- Nasdaqs sidor för bolagshändelser i index kräver abonnemang och används inte.
- Nasdaqs nyhetsarkiv går per bolag tillbaka till minst 2009, men kan inte bläddras djupt per marknad.

Inga avkastningar, täckningsgrader eller provfall har räknats.
