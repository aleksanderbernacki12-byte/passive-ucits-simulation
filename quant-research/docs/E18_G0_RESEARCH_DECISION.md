# E18-G0: forskningsbeslut

## Beslut: **DATA-BLOCKED**
Den låsta regeln ger DATA-BLOCKED, eftersom D1–D7 föll och bara D8 klarade. **Ingen historisk serie för en förfallen teckningsrätt eller BTA hittades via en dokumenterad, fri väg, och inte heller för något avnoterat bolags aktie.** Ingen paritet, rabatt eller avkastning beräknades. Inget köptes.

E18 sätts till `data_blocked`. Mekanismen är oprövad, inte avvisad.

**Underlag:**
- Protokoll fryst i `ef0912c`. Urvalet förseglades i `f28d930` efter fyra rättelser av tolkningen, alla före mätningen (se förregistreringen).
- Konfiguration: `config/edge_e18_g0.toml`.
- Rapporter: `reports/e18_g0_sample.json` och `reports/e18_g0_check.json`.
- Rådata: `data/raw/E18/`, gitignorerad.

## Kontrollerna
| # | Kontroll | Utfall | Gräns | Resultat |
|---|---|---|---|---|
| D1 | Rättens serie | 0/30, varav 0/15 avnoterade | 27/30 och 13/15 | **Föll** |
| D2 | Aktiens serie i fönstret | 11/30, varav 0/15 avnoterade | 27/30 och 13/15 | **Föll** |
| D3 | BTA-serie (med eller utan avslut) | 0/30 | 27/30 | **Föll** |
| D4 | Volym i rättens serie | 0/30 | 27/30 | **Föll** |
| D5 | Köp- och säljkurs i rättens serie | 0/30 | 27/30 | **Föll** |
| D6 | Teckningskurs och kvot i samma meddelande före handel | 12/30 | 27/30 | **Föll** (se förbehåll) |
| D7 | Emittentens teckningstid före handel | 18/30 | 27/30 | **Föll** (se förbehåll) |
| D8 | ISIN-avvikelser i hittade serier | 0 | 0 | Klarad |
| E1 | Spread i rätten | Ej mätbar | ≤ 10 % | — |

## Vad som faktiskt finns
| Data | Pågående instrument | Förfallna rätter och BTA | Avnoterade aktier | Listade aktier |
|---|---|---|---|---|
| Metadata (ISIN, kortnamn, orderboks-ID, handelsdagar) | Börsmeddelanden, gratis [M] | **Börsmeddelanden, gratis, 2009–2026** [M] | Börsmeddelanden [M] | Börsmeddelanden [M] |
| Senaste avslut och stängning per dag | api.nasdaq.com, gratis [M] | **Ingen dokumenterad väg.** Försvinner ur sökningen inom två handelsdagar. Serien finns kvar bakom ett API-id som inte står i meddelandet [M] | Ingen fri väg, och Yahoo ger 404 [M] | Gratis via sökningen, men **bara från cirka 2016**: 4 av 4 fönster före september 2016 var tomma, december 2016 och senare hade rader [M] |
| Köp- och säljkurs vid stängning | Ja [M] | Som ovan | Nej | Ja, i samma serie [M] |
| Volym, omsättning, antal avslut | Ja [M] | Som ovan | Nej | Ja [M] |
| Orderdjup | Nej | Nej | Nej | Nej |
| Allt ovan för förfallna instrument | — | **Köps:** Nasdaq Nordic HistoricalView med order- och avslutsdata per dag, äldre filer via Market Data Sales. Pris i prislistan från 436 euro per tillgångsslag, inte offererat [S] | Samma, eller FinBas via lärosäte (rätter inte dokumenterade) [V] | — |

**Om API-id:**
- Notiserna ger orderboks-ID (till exempel 568089). Den publika prisadressen använder andra id (TX7925630).
- Ett enda prov med ett härlett id visade att en förfallen rätts serie finns kvar. Det användes inte i kontrollen.
- Uppräkning av id vore att kringgå hur källan är tänkt att användas, och har inte gjorts.
- Två senare försök att undersöka historikens djup stoppades av sessionens behörighetskontroll. Det första innehöll ett gissat id och stoppades med rätta. De gjordes inte om.

## Förbehåll
- **D6 och D7 underskattar.** Nyhetsarkivets parameter `company=` kräver arkivets exakta bolagsnamn. 11 av 30 emittenter hittades inte så, till exempel efter namnbyten. Utslaget gäller den låsta automatiska regeln, inte frågan om villkoren var offentliga. I de 19 fall där bolaget hittades fanns kurs och kvot i samma meddelande i 12 och teckningstid i 18.
- **De fem handlästa fallen** som förregistreringen lovade gjordes inte. Behörighetskontrollen stoppade fortsatt läsning efter de avbrutna försöken. Det ändrar inte utslaget, som förregistreringen säger.
- **Tillägg 5, efter förseglingen men innan något resultat visades:** körningen kraschade när prisadressen svarade `charts: null`. Det räknas nu som "missing", alltså ingen serie. Ingen gräns ändrades.
- **Strata:** namnbyten räknas som avnoterade, som förregistrerat (CLX, Oasmia, ITAB med flera). Det sänker D2 bland de avnoterade, men D1 och D3 är 0/30 i båda strata.

## Genomförande med 50 000–100 000 kr, i den mån det gick att belägga
| Fråga | Underlag |
|---|---|
| Spread i rätter | Pågående exempel [M]: ORX TR 0,0035/0,004 (13 %), dagen före 0,0092/0,0122 (28 %). BRIGHT TR sista dagen 0,0006/0,0008 (29 %). Rätter med öreskurs har en relativ spread på 10–30 % bara på grund av minsta prissteg. Rabatten måste vara större än så |
| Omsättning | ORX TR 42 000–142 000 kr per dag [M]. Räcker för en position på cirka 10 000 kr, inte för 50 000 kr på en dag |
| BTA-likviditet | ORX BTA och BRIGHT BTA hade inga avslut i provet [M]. **BTA:n kan inte antas vara säljbar.** Kapitalet kan vara bundet tills omvandlingen till aktie, normalt 2–6 veckor [A] |
| Kontanter för teckning | Teckningskurs gånger antal nya aktier, betalat vid teckning. Positionen är alltså rättens pris plus hela teckningsbeloppet |
| Sista dag hos förvaltaren | Avanza och Nordnet har normalt en egen sista anmälningsdag före emittentens [A, inte kontrollerat]. Historiska förvaltardagar finns inte arkiverade [A] |
| ISK och kapitalförsäkring | Teckning i ISK och kapitalförsäkring antas möjlig hos Avanza och Nordnet. IBKR är inte bekräftat [A] |
| Courtage | Cirka 0,25 % och minst 1 kr per order i minimiklass [A]. Liten post jämfört med spreaden |
| Förfall utan teckning | Missad sista dag betyder att hela insatsen i rätter går förlorad |

**Slutsats om genomförandet:** även med data skulle E18 bara fungera om rabatterna i genomsnitt är betydligt större än 10–30 % spread på öresrätter, eller om man väljer emissioner där rätten har en kurs på kronor. Det är ett krav på G1 om E18 återupptas.

## En framåtriktad observationsstudie, bedömd men inte startad
- **Möjligt i princip.**
  - Medan en rätt handlas finns den i den publika sökningen med sitt API-id [M].
  - Ett id som sparas då ger hela serien efter förfallet [M, ett prov].
  - Om id:t sparas medan instrumentet är listat behövs ingen gissning.
  - Det ger cirka 70–100 emissioner per år med vanliga rätter på Main Market och First North [M, 2023–2025].
- **Begränsningar:**
  - **Ingen historisk validering.**
  - Prisadressen är inte ett dokumenterat API, och Nasdaqs användarvillkor är olästa (tidsgräns).
  - För 2,8 procentenheters MDE på innehavet krävs cirka 1–3 år.
  - Pappershandel mäter inte verklig fyllnad i tunna rätter.
  - Studien kräver ditt beslut om källan och om villkoren först.
- **Inte startad.** Den förutsätter också att rabatten klart överstiger spreaden ovan.

## Vad som återstår
E18 kan bara återupptas på något av dessa sätt:
1. En köpt historisk källa. Nasdaq HistoricalView eller motsvarande, med en offert som jämförs med vad ett avgörande svar är värt. Kräver ditt beslut.
2. FinBas via lärosäte, om databasen täcker rätter och BTA.
3. En framåtriktad observationsstudie enligt ovan, efter ditt beslut om källan.

Ingen av dem är startad.
