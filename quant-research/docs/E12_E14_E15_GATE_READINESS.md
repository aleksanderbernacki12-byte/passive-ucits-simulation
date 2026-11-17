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
| E14 | **18 878** första SC 13D 2010–2022 (accessioner). Efter huvudhämtningen: se `e14_events.csv` | Börsnoterat målbolag avgörs först med Sharadar |
| E15 | Byggs ur SEC:s Financial Statement Data Sets 2009q2–2022q4 | EPS-parsern prövad på riktiga 2019q1: 2 937 av 5 087 10-Q/10-K har EPS för egen period |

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

## Det som inte är provat
- **Riktiga Sharadar-format:** kolumnnamn, betydelsen av `value` i ACTIONS, och börsfältet för avnoterade. Schemakontrollen fångar namnen. Betydelsen prövas vecka 1.
- **Minne och tid** med full SEP-historik. Panelen är float32: cirka 4 300 dagar × 12 000 aktier ≈ 200 MB per matris, och fyra matriser.
- **Isoleringen i ett riktigt licenskonto** (`audit/sharadar_isolation_verify.sh` efter installationen).
