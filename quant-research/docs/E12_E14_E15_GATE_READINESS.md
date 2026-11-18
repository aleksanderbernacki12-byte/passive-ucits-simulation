# E12-G3, E14-G1 och E15-G1: teknisk beredskap

**2026-11-17. Ingen Sharadar-data finns och ingen avkastning är läst.** Koden kör de frysta spärrarna i `config/sharadar_gates.toml` (oförändrad) mot syntetiska data. Händelselistorna är byggda ur offentliga SEC-data.

## Kod
| Del | Fil | Kommando |
|---|---|---|
| Identitet, C1–C3, panel, placebo, residual, MDE | `src/quant_research/edge/sharadar_gates.py` | — |
| SEC-signaler (13D-huvuden, EPS först rapporterad, SUE, decil) | `src/quant_research/edge/sec_signals.py` | — |
| Offentliga händelselistor | `src/quant_research/research_sharadar_events.py` | `sharadar-events-e12`, `sharadar-events-e14 [--fetch-headers]`, `sharadar-events-e15` |
| Körning i licenskontot | `src/quant_research/research_sharadar_gates.py` | `sharadar-schema-check`, `sharadar-gate --hypothesis E12/E14/E15 --export-dir ...` |
| Skydd | `src/quant_research/licensed/guard.py`, `export.py`, `audit/check_no_licensed_data.py`, `audit/sharadar_isolation_*.sh` | — |
| Tester | `tests/test_sharadar_gates.py` (13), `tests/test_licensed_security.py` (10), `tests/sharadar_synthetic.py` | `pytest` |

**Funktioner:**
- **Identitet:** koppling på CIK och datum, aldrig på enbart symbol. Återanvända symboler hålls isär av giltighetsfönstren. Vid flera träffar väljs primärklassen och räknas som tvetydig.
- **C1 täckning:** andel av alla händelser som är kopplade och har kurs på inträdesdagen, plus skillnaden mellan kvarvarande och avnoterade.
- **C2 justeringar:** split mot `close/closeunadj`, utdelning och avknoppning mot `closeadj/close`.
- **C3 sista handelsdag:** sista kurs inom 5 handelsdagar före avnoteringen.
- **Slutprovet:** rader efter 2022-12-30 tas bort när panelen byggs.
- **Portföljer:** lika vikt per dag, inträde vid öppningen (öppning till stängning den första dagen), innehav som klipps vid sista kurs.
- **Placebo:** 200 portföljer, samma storleksgrupp dagen före och samma tvåsiffriga SIC, utan signal inom ±365 dagar. Saknas cellen används samma storleksgrupp, och det räknas.
- **Residual och styrka:** Carhart-residual, block-bootstrap och MDE.
- **Saknade data rapporteras:** okopplade, tvetydiga, utan kurs, utan matchning och reservval.
- **Upprepbarhet:** alla slumpdragningar via sha256(frö|etikett), provat.

**Begränsningen gäller fortfarande:** placeboportföljerna mäter nollfördelningen för en portfölj med samma konstruktion utan träffsäkerhet. **De visar inte residualvolatiliteten i den oprövade strategin.**

## Händelselistor ur SEC (offentliga, inga kurser)
| Hypotes | Resultat | Kommentar |
|---|---|---|
| E12 | **11 059** händelser 2006-01-01 till 2022-09-15 | Exakt den frysta varianten "usable and not routine" (`reports/e12_event_counts.json`). Första versionen gav 11 337 utan rutinfiltret och rättades före data |
| E14 | **18 878** första SC 13D 2010–2022 (accessioner). **Uppskjuten 2026-11-18:** 9 213 huvuden hämtade, `e14_events.csv` saknas och spärren körs inte | SEC begränsar hämtningen även vid ett anrop per sekund. Börsnoterat målbolag avgörs först med Sharadar |
| E15 | **6 586** händelser 2013-05-01 till 2022-12-28, från 2 356 emittenter, ur 168 254 först rapporterade EPS och 64 013 SUE | Ingen händelse 2012 och 80 under 2013, eftersom XBRL infördes stegvis och SUE kräver lång historik. Cirka 800 per år, inte 1 600 som antogs. 116 månader med positioner mot planerade 131 |

## Tillägg före data
Alla gjordes efter frysningen `b6a1884` men innan någon Sharadar-data eller signalavkastning finns. Gränserna i konfigurationen är oförändrade.
| # | Ändring | Skäl |
|---|---|---|
| T1 | **Storlek** matchas på kvintiler av 21 dagars median av dollaromsättning (`closeunadj × volume`), inte börsvärde | Det är inte bekräftat att Prices-planen ger börsvärde per dag. Dollaromsättning finns säkert i SEP |
| T2 | **E15-decilen** sätts med gränsen från de 3 föregående kalendermånadernas SUE (minst 50 händelser), inte samma månad | Samma månad hade använt rapporter som kommer senare, alltså look-ahead |
| T3 | **C1** räknas på alla händelser, inte på ett prov om 200 | Ingen handgranskning behövs, och en totalräkning är mer precis. Gränserna är oförändrade |
| T4 | **C2:** splitkvoten godtas åt båda hållen. Avknoppning prövas som en utdelning med `value` | Sharadars riktning och tolkning av `value` är okända. Prövas med DJIA-30-provet eller schemakontrollen innan resultaten läses |
| T5 | **P1:** beslutsstorheten är medianen över 200 placebo av varje placebos 80 %-övre gräns. MDE använder antalet månader med positioner | Konfigurationen sade inte hur övre gränsen samlas. Med antal uppmätta månader blir MDE ärligare än med det planerade |
| T6 | **E12** använder G2:s frysta variant och sista signaldag 2022-09-15 | Så att 63 dagars innehav slutar före slutprovet |
| T7 | **Avnotering under innehav:** positionen slutar vid sista kurs, därefter kontant. Sharadar har ingen avnoteringsavkastning | Känd skevhet. C3 mäter hur nära sista kurs ligger |
| T8 | **E14:** ett ensamt SUBJECT-COMPANY krävs i huvudet. Anmälare = målbolag utesluts. **Börsfiltret (NYSE, Nasdaq, NYSE MKT) är inte implementerat**, bara kategorin Domestic Common Stock | Sharadars börsfält för avnoterade är obekräftat. Ska läggas till eller avstås som tillägg vecka 1, innan C1 läses |
| T9 | **E15:** EPS-enheten i datamängderna är `USD`, inte `USD/shares`. Acceptanstiden är New York-tid | Prövat på 2019q1: alla före 17:30 har samma inlämningsdag |
| T10 | **Rättelse av ett tidigare påstående:** i 2019q1 har bara 61 % av 10-K och 52 % av 10-Q någon EPS i datamängderna, inte 90–93 % som angavs i E12_VS_PEAD_DECISION.md | Färre E15-händelser än antaget. C1 och P1 mäter följden |
| T11 | **Klustring per emittent:** när samma aktie har överlappande signaler behåller placebon sin tidigare aktie (`carry_over_pairs`), så placebon blir lika koncentrerad som strategin. `issuer_repeat_share` rapporteras | Tidigare drogs en ny aktie per händelse. Placebon blev då mer diversifierad än strategin och σ_m underskattades |
| T12 | **Överlappande innehav och autokorrelation:** P1 jämför `sigma_m_adjusted` = övre gränsen × √(T_plan / T_eff), där T_eff = månader med positioner × (1−ρ)/(1+ρ) och ρ är placebornas medianautokorrelation. Negativ ρ räknas inte till godo | Gränsen 1,82/1,60/1,47 % härleddes ur MDE ≤ 5 % med T_plan oberoende månader. 63 dagars överlappande innehav kan ge positiv ρ, och då är månaderna inte oberoende. Villkoret är matematiskt detsamma som MDE_eff ≤ 5 % |
| T13 | **Realistisk residualvolatilitet:** σ_m skalas med max(1, volatilitetskvot). Kvoten = signalaktiernas genomsnittliga dagliga standardavvikelse ÷ placeboaktiernas, mätt över 60 handelsdagar som slutar 2 handelsdagar före inträdet | Placebon matchas på storlek och bransch men inte på volatilitet. 13D-mål och resultatöverraskningar är ofta mer volatila. Signaldagen och allt efter den läses aldrig (test `test_volatility_window_ends_before_the_signal_day`). Det här är en approximation och mäter fortfarande inte strategins egen residual |
| T14 | **C1:s nämnare:** okopplade händelser vars CIK Sharadar bara listar som annan värdepapperstyp (fond, ETF, ADR, preferensaktie) räknas som utanför universumet och rapporteras som `out_of_universe_share`. CIK som Sharadar inte listar alls räknas fortfarande mot C1 (`absent_share`) | Händelsedefinitionerna gäller stamaktier. E12-G2 visade cirka 6 % fonder och OTC bland E12-händelserna, så C1 hade underkänts av definitionen och inte av datakvaliteten. Gränsen 95 % är oförändrad |
| T16 | **E15:** rapporter utan räkenskapsår eller period utesluts (11 av 168 254) | De går inte att placera i ett kvartal |
| T15 | **Storlek:** dollaromsättning = `close × volume`, inte `closeunadj × volume` | Sharadars dokumentation (sharadar.com/prices) anger både `close` och `volume` som split-justerade. Den gamla formeln hade gett fel omsättning före varje split |

## Antaganden om Sharadars schema som inte är provade
Källa för det som är bekräftat: sharadar.com/prices, /docs/tickers och /docs/actions, lästa 2026-11-17.
| # | Antagande | Status | Följd om det är fel | Kontroll |
|---|---|---|---|---|
| U1 | Kolumnnamnen i SEP, TICKERS och ACTIONS | **Bekräftade** i dokumentationen | — | `sharadar-schema-check` |
| U2 | `close`, `open` och `volume` är split-justerade. `closeadj` är justerad för split, utdelning och avknoppning. `closeunadj` är ojusterad | **Bekräftat** (T15 följer av det) | — | — |
| U3 | **CIK går att läsa ur `secfilings`** (`CIK=` i URL:en). TICKERS har ingen CIK-kolumn | **Inte dokumenterat.** Kritiskt | Ingen koppling alls, och C1 underkänns | Schemakontrollen: `cik_in_secfilings` för minst 90 % av stamaktieraderna. **Körs på det fria provet före köpet** |
| U4 | Kategorierna heter exakt `Domestic Common Stock`, `… Primary Class` och `… Secondary Class`, och aktier har `table = SEP` | Inte dokumenterat | Tomt universum, och C1 underkänns | Schemakontrollen: `categories` |
| U5 | Åtgärdskoderna `split`, `dividend`, `delisted` (och `spinoff`) | Bara `split` syns i dokumentationen | C2 och C3 kan inte köras | Schemakontrollen: `action_codes` |
| U6 | Riktningen på `value` för split, och `value` för avknoppning | Inte dokumenterat | C2 kan underkännas felaktigt. Riktningen godtas åt båda hållen (T4) | Vecka 1, innan C2 läses |
| U7 | Börsfältet för avnoterade bolag (E14:s börsfilter, T8) | Inte dokumenterat | E14 innehåller OTC | Vecka 1, innan C1 läses |
| U8 | `firstpricedate`/`lastpricedate` täcker hela handelsperioden. `isdelisted` är Y/N | Format bekräftat, innehåll inte | Felaktiga giltighetsfönster för återanvända symboler | C1 visar ambiguous och absent |
| U9 | Minne och tid med full SEP-historik (float32, cirka 200 MB per matris) | Inte provat i full skala | Körningen avbryts | 20 miljoner rader tog 9 s syntetiskt |

## Det som inte är provat
- **Riktiga Sharadar-format:** se U3–U8. Schemakontrollen fångar U1 och U3–U5.
- **Minne och tid** med full SEP-historik. Panelen är float32: cirka 4 300 dagar × 12 000 aktier ≈ 200 MB per matris, och fyra matriser.
- **Isoleringen i ett riktigt licenskonto** (`audit/sharadar_isolation_verify.sh` efter installationen).
