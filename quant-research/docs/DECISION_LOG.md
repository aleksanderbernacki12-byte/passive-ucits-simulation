# Beslutslogg

Alla beslut 2026-11-03.

| Beslut | Alternativ | Val och skäl |
|---|---|---|
| Plats | Egen mapp eller ersätta projektet | Undermapp i samma repo, eftersom användaren ville fortsätta projektet och de tidigare resultaten ska vara orörda. |
| Konfiguration | YAML eller TOML | TOML, eftersom standardbiblioteket räcker och ett beroende slipper finnas. Avviker från föreslagna filnamn. |
| Dataprovider | Betald eller gratis | Yahoo och Riksbanken för forskning. Licensen är svag, se begränsningar. |
| Volym i data | Lita på eller ignorera | Noll volym betyder ingen handel den dagen, så ordern väntar. Signaler och värdering använder ändå kursen. Yahoo saknar volym för vissa äldre perioder. |
| Universum | Flera | WORLD, EMERGING, EUROPE, EURO_GOVT, GOLD. Inte optimerat, men valt med kunskap om historien. |
| Byte av fond | Behålla XACT OMXS30 | Bytt mot EXSA.DE före beräkning av avkastning: 2 490 dagars lucka och utdelningar som inte stämde med justerad kurs. |
| Signalvaluta | Lokal valuta eller SEK | SEK, eftersom investeraren bär valutarisken. |
| Signalgräns | Noll eller T-bill | Slå T-bill över samma period. |
| Lookback | 6 eller 12 månader | 12 i baslinjen, från forskningen. Resten är känslighet. |
| Riskstorlek | Flera | 3 % per tillgång, tak 30 %. Antagande och inte optimerat. |
| Stop-loss och drawdown-spärr | Med eller utan | Utan i baslinjen. Tidigare projekt visade att spärrar gör kriterier nästan automatiska och kan låsa kapital. |
| Kontanter | Ränta eller inte | Ingen ränta som standard. Fall med ränta redovisas. |
| Basprofil för kostnad | Procent eller fast avgift | Fast avgift, eftersom automation är målet och API-tillgång talar för den. Båda redovisas. |
| Slutprov | Köra eller inte | Inte kört. Strategin avvisades redan. |
| Live-handel | | Finns inte. `LIVE_TRADING_ENABLED = False` och ingen nätverkskod i `execution/`. |
| Git | Committa | Gjort efter användarens beslut, `a04e087`. |

## Ändring efter första resultatet
**Volymtak 10 % per dag lades till efter den första baslinjen.** Skälet var att motorn saknade likviditetsgräns, vilket uppdraget förbjuder. Reglerna ändrades inte för att förbättra utfallet, men ändringen gjordes efter att resultatet setts:

| Mått | Före | Efter |
|---|---:|---:|
| Slutvärde | 77 219 | 77 436 |
| t-värde | 1,62 | 1,65 |
| Alfa-t | −0,83 | −0,79 |
| Max Drawdown | 16,9 % | 15,3 % |

Samma kontroller underkändes före och efter, så beslutet påverkades inte. Båda körningarna finns i experimentloggen.

## Beslut under revision och Strategi B
| Beslut | Val och skäl |
|---|---|
| Referensmäklare | IBKR, enligt användarens beslut. Basprofil Fixed på Xetra, eftersom den är förutsägbar och bekräftad. Tiered redovisas som känslighet |
| Hämtning av prislistor | IBKR Ireland med vanlig `curl`, utan förfalskad identitet och utan inloggning |
| Kvartalsvisa beslut | Valt från kostnadsberäkningen, innan resultat fanns. Månadsvis kostar 2,8 % per år på 50 000 kr |
| Ingen absolut signal i B | B testar enbart relativ styrka. Absolut signal testades i A |
| Fondurval | Regler för noteringsdatum och volym. Två felaktiga fonder upptäcktes vid namnkontroll innan någon avkastning beräknats: `SXR4` är USA och inte Japan, `IQQP` är europeisk fastighet och inte Stillahavsregionen |
| Jämförelse mot utan signal | Lika vikt i alla fonder med tillräcklig historik, samma beslut och kostnader |
| Kostnadskontroll | B låses mot all kostnad, med spread och slippage. A:s låsta kontroll ändras inte i efterhand |
| Försök i Deflated Sharpe | 32: 18 här, 9 för A och 5 tidigare projekt |
| Strategi B | Avvisad. Ingen justering. Slutprovet används inte |
| Strategi C | Inte implementerad, enligt användarens beslut. Kostnadsberäkningen talar mot den |

Den låsta planen finns i commit `40203da`, före körningen.

## Beslut i portföljgranskningen
| Beslut | Val och skäl |
|---|---|
| Inriktning | Användarens beslut 2026-11-03: skatt, granskning av 50/30/20, bedömning av lågomsättning, och reviderad rekommendation. Strategi C byggs inte |
| Frysta resultat | Strategi A och B ändras inte. Motorn fick valfria kontoflöden som inte påverkar dem, vilket är kontrollerat |
| Skattekälla | Skatteverkets tabell för varje år. Regeln om statslåneränta används bara som kontroll |
| Fribelopp | 150 000 kr 2025 och 300 000 kr 2026, aldrig bakåt |
| Skatt för kontot | Den extra skatt kontot orsakar, med ISK före kapitalförsäkring och PEPP |
| Betalningsdag | 3 maj året efter, antagande |
| Plan före körning | Rutnät, byten, jämförelser och beslutsregler låsta i `5e26962` |
| Data före perioden | USA-noterade fonder 2005-01 till 2010-11 från det tidigare projektet, enbart för att täcka 2008 |
| CAGR | Räknas från startkapitalet i den nya granskningen. Frysta rapporter behåller sina tal, och skillnaden redovisas i `AUDIT.md` |
| Klassning | `robust` enligt låst regel, men jag bedömer regeln som mild, se `PORTFOLIO_ROBUSTNESS.md`. Regeln ändras inte |
| Rekommendation | Pausa strategiforskningen och välj eventuellt en enkel passiv lösning. Se `RESEARCH_DIRECTION_REVIEW.md` |

## Avslut
| Beslut | Val och skäl |
|---|---|
| Paus | Användaren godkände 2026-11-03 att pausa strategiforskningen. Inga nya strategier, optimeringar eller livehandel |
| Forskningsresultat | Ingen av de undersökta aktiva strategierna har hittills visat en tillräckligt robust nettofördel under testade förutsättningar |
| Strategi C | Inte empiriskt testad. Bara en kostnadsberäkning finns, så ingen slutsats dras om dess fördel före kostnad |
| Bevarande | All kod, testinfrastruktur och dokumentation behålls. Inget raderas utan uttryckligt godkännande |
| Kursfiler | Ligger kvar utanför Git, eftersom Yahoo-data saknar licens för spridning. De finns bara lokalt. Se `PROJECT_HANDOVER.md` |

## Edge Discovery, 2026-11-04
Forskningen återupptas efter användarens beslut. Se [EDGE_DISCOVERY_DECISIONS.md](EDGE_DISCOVERY_DECISIONS.md). A och B ändras inte.

## E2-spärr och datagenomgång, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| Spärrens kriterier | Låsta i `7e2b807` före A/B-kurser |
| Period för gapmått | Bara 2010–2016, så 2017–2022 är osedd för ett test |
| Spreadar | En ögonblicksbild från Nasdaqs lista 2026-11-04. Bara spread och omsättning sparas. Kostnadsdata, inte signal. Gäller perioden efter 2023, och används inte för att välja signal |
| Utfall | **GO enligt låst regel.** Regeln räknade varje månad som ett tillfälle. Ändras inte i efterhand, men en granskning visar 378–981 kr per år per separat tillfälle |
| Köp av data | Inget. Se [leverantörsgenomgången](DATA_PROVIDER_DUE_DILIGENCE.md) |
| Nästa experiment | E2-T1 på 2017–2022, se [beslutet](EDGE_NEXT_EXPERIMENT_DECISION.md). Inte körd, väntar på användarens godkännande |
| E3 | Datablockerad: Yahoo har fondkurser först från mars 2022 |

## E2-T1 och E3, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| Rättning av E2-förslaget | Före test. Bara när ägt slag är dyrt, två startlägen hålls isär, inget byte mellan bolag i huvudfallet. Se [förregistreringen](EDGE_E2_T1_PREREGISTRATION.md) |
| Frysning | `0dcc976`, före 2017–2022 |
| Oberoende | Kvoterna var osedda, men parlistan bygger på omsättning 2026. Inte fullt oberoende |
| E2 | **Avvisad.** Inga trösklar justeras |
| Fall C | Redovisas, kan inte ge stöd |
| Manuell kontroll av bolagshändelser | Slopad i planen, och öppet angiven. Prisnätet täcker omskalning |
| E3 | Hålls isär som A och B. Inget lönsamhetstest. Datablockerad |
| Avanzas gränssnitt | Bara kontroll av att data finns. Inte använt för forskning innan villkor lästs |
| AP7-artikel | Låst bakom betalvägg, inte använd |
| E8 | Ny kandidat. Väntar på användarens ställningstagande |

## E8 och inaktuella fondkurser, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| Testordning | Utförande och villkor före varje avkastningstest. Ingen backtest körd, ingen fondavkastning beräknad |
| Stickprov på data | Yahoo: bara datum och antal rader, inga avkastningar. 2023 och senare inte använt |
| Originalstudien | Fulltext låst. Bara abstract och referat, öppet angivet. Koefficienter tas från en kandidatuppsats och märks så |
| Rättelse | 45 stängda fonder enligt FI ersätter tidigare 35 från Bloomberg |
| Utförbar kurs | Handelsdagens avkastning ligger i ingångskursen, så signalen ger laggar från 2. Från 3 om kursen publiceras sent |
| Villkor | Tystnad i ett dokument räknas inte som tillstånd. Ingen juridisk bedömning är gjord |
| Kringgående | Inga upplägg för att undvika brytpunkt, swing, grind eller stängning |
| E8 | **Avvisad som handelsregel före backtest,** med break-even och villkor som skäl. Inte ett statistiskt nej |
| Fråga till Fondbolagens förening | Utkast klart, ej skickat. Rekommenderas inte nu |
| Nästa | E4 genom en spärr för data och kostnad. Inte startad, väntar på användaren |

## E4 och insynsköp, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| Testordning | Mekanism, data och kostnad före avkastning. Ingen avkastning beräknad |
| Register | Exporten stoppar vid 1 000 rader. Inga uttag för att komma runt taket. 11 uttag gjorda, ett per år |
| Stoppade anrop | Tolv extra små uttag och en läsning av Nasdaqs lista stoppades av säkerhetsspärren och gjordes inte om. Frekvenser är därför grova och spreadar antagna |
| Personuppgifter | Råfiler lokalt utanför Git, saltad nyckel i kod, aggregat i rapporter |
| Dagens status | Används aldrig som filter, eftersom det vore framåtblickande |
| Kvalificerat köp | Fastställt före avkastning. Filtret släppte först inga köp 2016–2017 eftersom instrumenttyp saknas. Rättat, flaggat |
| Prisprov | Yahoo: nivåer och täckning, ingen avkastning. Kördes med filtret före rättelsen, så urvalet är 2018–2022 |
| Spärr | Tunna bolag och First North faller med antagna spreadar. Huvudlistan går vidare |
| Val | E4-A. E4-B kan inte formuleras rent. E4-C väntar. Rangordning är en bedömning |
| 2023 och senare | Ses inte som orört, enligt användarens instruktion |
| E4 | **Datablockerad,** inte avvisad. Protokollutkast finns, inte fryst |
| Fråga till FI | Utkast klart, ej skickat. Väntar på användaren |

## Datavägar för E4 och global kartläggning, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| E4-A | Bevarad och datablockerad. Inget test på ofullständig data |
| FI:s tak | Inga uttag eller försök att komma runt det. Frågan ändrad till begäran om allmän handling, ej skickad |
| Leveranskontroller | Skrivna före leverans. Rapporterar fel, fyller aldrig i rader |
| SEC | Anrop utan kontakt nekades med 403. Inte upprepat med annan identitet. Din e-post inte använd. Antal händelser därför inte mätt |
| Tiingo | Bara öppna symbollistan hämtad, inga kurser. Prov från minnet är ingen täckningsgrad |
| E11 | **Avvisad som handelsregel före test:** källskatt på bruttobeloppet enligt två lästa dokument. Öppnas igen bara vid skriftligt mäklarbesked |
| E12 | Inte vald. Nytt stöd svagt, och svarar inte på E4 |
| E10-T1 | **Vald och fryst före kurser.** Startår och väntetid bygger inte på uppmätt utfall, men väntetiden är påverkad av en läst sammanfattning |
| Period | 2016–2022. Slutprovet från 2023 hämtas inte. Ingen del kallas orörd |
| Rangordning | Bedömning. Inga vinstuppskattningar |
| Avanzas prislista | Gick inte att läsa. Courtage från jämförelsesidor och märkt så |

## E10, adaptrar och täckningsspärr, 2026-11-04
| Beslut | Val och skäl |
|---|---|
| Spärren | **Inte körd,** eftersom kontakt och nyckel saknas. Inga konton skapade, inga uppgifter påhittade |
| Protokoll | `e495176` oförändrat, inklusive alla gränser |
| E10-kurser | Ingen hämtningsfunktion finns. Bara datum, och svar med prisfält kastas innan de används |
| Kontroller av Tiingo | AAPL, HPQ och WFM, utanför listan. Valda före alla uppgifter. Inte körda |
| Tolkningar utanför protokollet | Datumfönster −30 till +15, 95 % börsdagar mot SPY, 15 dagar till Form 25, `needs_review` vid oklara fall. Valda utan utfall |
| Rättelse före körning | Kontrollen mot SEC tillåter nu handel före utdelning, efter att listan visade upp till 19 dagar. Ändrar inga gränser |
| Oberoende prov | CRA-tabellen. 13 av 15 direkt, med tickers från minnet. Ingen täckningsgrad |
| Slutprovet | Tiingo stoppas vid 2022-12-30 |

## E10, händelser och nyckel, 2026-11-05
| Beslut | Val och skäl |
|---|---|
| Tiingo-körningen | Stoppad vid granskning av nyckelhantering. Inga autentiserade anrop därefter |
| Nyckel | 23 tecken i sessionens logg. Hela nyckeln inte hittad. Rensning och skydd tillagda. Byte begärt |
| Sökmetod | Korrigerad utan utfall. Sista registreringsdatum används inte längre som beslut |
| Andra vägar | 10-12G, S-1 och S-4 räknas inte. Protokollet definierar händelser via 10-12B |
| 147 | Dras tillbaka som definitiv gräns |
| E10-T1 | **Faller på händelsekravet,** 79–89, cirka 100 med marginal, mot 150. Gränsen ändras inte |
| Övriga tre krav | Inte körda |
| Hypotesen | **Oprövad.** Ingen avkastning |
| Blindprov | Separat agent, 40 fall, samma resultat på 37 av 37 avgjorda. Inte fullt oberoende |
| Styrka | 150 saknade styrkeberäkning. Författarens misstag, redovisat |
| E13 | Förslag med eget ID. Inte fryst, inte kört |
| Tolkningsändringar | Datum, dokument, börs och symbol. Inget utfall sett när de gjordes |

## E13, genomförbarhet, 2026-11-05
| Beslut | Val och skäl |
|---|---|
| Godkännande | Användaren godkände utredning, inte backtest. E10-T1 oförändrat |
| Nyckel | Inte bytt. Inga autentiserade anrop. `edge-e13-series` spärrad |
| Primär definition | Vanlig proportionell avknoppning med första notering, oberoende av formulär. 89 händelser |
| Andra typer | Hålls isär, inte sammanslagna för urvalets skull |
| Fryst urval | Commit `0ddde61`, före täckningsresultat. Gränser 90 %, 85 %, 10 punkter |
| Symbolprov | **Föll** med 11,1 punkter. Handrättad status ger 9,4 men ändrar inte utfallet |
| Mitt statusfel | Fem försvunna bolag stod som noterade. Redovisat, regeln ändras inte i efterhand |
| Styrka | Riktiga datum, cirka 51 effektiva händelser. Inget lägsta antal valt |
| Prioritering | Bedömningsintervall. Avgörandemått och känslighet tillagda efter första rangordningen, E13 rättad från 56 till 51 |
| **Beslut** | **NO-GO, LOW-PRIORITY.** Hypotesen oprövad, inte förkastad |
| Nästa | Nyckelbyte, datumsteg, FI-mejl, sedan förslag om E12. Inget startat |

## E12, datautredning, 2026-11-05
| Beslut | Val och skäl |
|---|---|
| Källa | SEC:s kvartalsfiler 2006–2022, med kontakt i miljön. Inget från 2023 eller senare |
| Signal | Fryst i `83a87a2`, före all räkning. Titelmönster rättat i `b4c8748`, fortfarande före räkning |
| Avstämning | 88 av 88 mot EDGAR. Den första jämförelsen missade avrundning. Rättad och redovisad |
| Tidpunkt | Nästa öppning efter `FILING_DATE`. Mottagningsdag aldrig senare i 88 av 88 |
| Fryst täckningsprov | **Föll:** 81 %, försvunna 73 %, skillnad 17 punkter |
| Efterhandsmätning | Försvunna 78–84 % mot kvar 97–98 %, 2016–2022. Ändrar inte provet |
| Rutinflagga och skrivfelsgräns | Tillagda efter första räkningen, som varianter och användbart urval. Inga avkastningar sedda |
| Nyckel | Inte bytt. Inga autentiserade anrop |
| **Beslut** | **E12 DATA-BLOCKED på kurser, signalsidan klar. E12 före PEAD** |
| Sannolikheter | Tidigare procent i `NEXT_EDGE_PRIORITY.md` markerade som okalibrerade |

## E12, kostnad och dataköp, 2026-11-05
| Beslut | Val och skäl |
|---|---|
| Status | DATA-BLOCKED. Förregistrering bara utkast |
| Årskostnad | 4,8–8,4 % är fyra rundor à 1,2–2,1 %, med Nordnet- och Avanza-antaganden. Datakostnad redovisas separat |
| Portfölj | 8 platser vid 50 000 kr, 10 vid 100 000 kr. Först in, hashordning samma dag, 63 dagar, kontanter med ränta 0 |
| Första dagen | Hypotesen gäller drift efter reaktionen. Litteraturens tal gäller inte vår ingång |
| Sharadar | Publicerad testnyckel: bara metadata. `ACTIONS` nekades och prövades inte igen. Inga kurser |
| EODHD | Bara dokumentation. Demonyckeln nekade |
| Ny spärr | CIK-baserad, fryst i egen fil före kontroll. Gamla symbolspärren oförändrad |
| **Beslut** | **Inget köp nu.** Först gratis CIK-kontroll med användarens nyckel |


## E12, fryst CIK-spärr, 2026-11-10
| Beslut | Val och skäl |
|---|---|
| Data | Sharadar `TICKERS` med användarens nyckel, bara metadata. Nyckeln bara i anropshuvud, inte i någon fil |
| Utfall | **Föll:** 84,4 % mot 90, försvunna 77,1 % mot 85, skillnad 14,6 punkter mot 10 |
| Diagnos efter utfallet | 3 byten av CIK, 3 fonder i `SFP`, 1 kort historik, 8 saknas helt, mest OTC |
| Känslighet | Rättad identitet räcker inte. Godkänt kräver även fonder, och båda val är gjorda i efterhand. Inget godkännande |
| **Beslut** | **DATA-BLOCKED kvar. Inget köp.** Möjlig ny spärr med regler frysta före ett nytt urval |

## E12-G2, oberoende täckningsprov, 2026-11-10
| Beslut | Val och skäl |
|---|---|
| Rättelse | MCX i den första spärren var McorpCX, ett OTC-bolag, inte en fond. Förra diagnosen byggde på symbolen |
| Frysning | Universum, urval, identitetsregler och gränser i `8a448d6` före dragningen. Urvalet i `1d0a8a3`. Klassning och handbeslut i `f31250a`, före Sharadar |
| Universum | Rörelsebolag noterade på nationell börs vid signalen, bedömt från SEC-dokument. OTC mätt och redovisat. Fonder uteslutna av skäl som rör hypotesen |
| Avvikelser | `10KSB`-stavningen. Handläsning av alla OTC-klassningar, eftersom regeln om tom 12(b)-rad kallade 15 av 32 börsbolag OTC. En exakt ticker före en relaterad, efter kopplingen, vilket gjorde regeln strängare. Alla redovisade |
| Täckning | **Klarar spärren:** försvunna 96,1 % (nedre 92,7), skillnad 2,6 punkter (övre 6,1), OTC 2,1 %. Även den frysta regeln utan handbeslut klarar spärren |
| Genomförbarhet | **Faller:** minsta upptäckbara alfa 8,3 % per år mot gränsen 5 %, vid 3 % månadsstandardavvikelse och tre test. Kostnad 4,8–8,4 % |
| **Beslut** | **NO-GO enligt förregistreringen. E12 `low_priority`. Inget köp.** Ny styrkebedömning endast om spårningsfelet mäts utan insynsdata och förregistreras först |

## E12, slutgranskning av kostnad och styrka, 2026-11-11
| Beslut | Val och skäl |
|---|---|
| Frysning | Antaganden och regel för E12-G3 i `80a95d8`, före alla siffror. Inga avkastningar lästa. G2:s gränser oförändrade |
| Kostnad | 32 eller 40 hela affärer per år, omsättning 4 gånger per år. IBKR 3,1–3,9 % centralt (1,9–5,6 %), Nordnet och Avanza 6,3 %. Officiellt 0,5–1,5 % mot 3,9 %. Spreadar, 2,3 %, är antagna och störst. IBKR-ISK finns sedan 2025. Om dollar kan hållas i kontot är inte verifierat |
| Styrka | G2:s 3 % per månad var odefinierad. Strukturell modell med verkliga antal ger 3,8–6,4 % (centralt) och 2,9–7,9 % (hela rutnätet). Simuleringen bekräftar formeln, med 79–81 % styrka. Bara 2016–2022 ger 6,0–10,0 % |
| Rättelse i koden | IBKR:s tak på 1 % binder före minimiavgiften. Fångat av test före körning |
| E12-G3 | Spannet korsar 5 %, men den avgörande parametern kräver köpta aktiekurser. Studien är utformad men inte körd |
| **Beslut** | **E12 REMAINS LOW-PRIORITY.** Nästa riktning: E17-D1 med gratis SEC-data |

## E17-D1, små kontantuppköp i USA, 2026-11-11
| Beslut | Val och skäl |
|---|---|
| Frysning | Period, universum, utfallsregler och sex spärrformler i `98cff59`, innan något utfall lästes |
| Data | SEC:s kvartalsindex 2007–2022, 4 922 episoder, 34 327 handlingar. Inga kurser. Två korta metadataanrop mot Sharadar `ACTIONS`, som bara gav ett urval |
| Avvikelser | Utfall läses högst tre år efter upptäckt, för byggtiden. Utfallsregeln skrevs om tre gånger efter att den lästs mot 51 handbedömda fall. Fyra handbeslut rättades när regeln och jag var oense. Alla redovisade |
| Utfall | 982 affärer, 924 fullbordade, 21 brutna, 21 överbjudna, 5 ersatta och 11 oavgjorda. Median 75 dagar. Brott samlade 2008, 2018 och 2020 |
| Spärrar | Styrka, kapital, nedsida och data klarade. Tidsstämplar klarade på gränsen. **Spärr 2 föll:** 1,7 % oavgjorda mot 0,94 % |
| Handprov | 2 av 30 felaktigt med, 1 av 30 fel utfall, 30 av 30 priser rätt, 0 läckor |
| **Beslut** | **Inte redo för lönsamhetstest. E17 `evidence_gathering`.** Nästa insats E17-D2: handgranskning och skärpt definition, låst före körning, utan kostnad. Gränserna sänks inte |

## E17-D2, rättat universum och blind granskning, 2026-11-12
| Beslut | Val och skäl |
|---|---|
| Frysning | Regler, utfallskategorier, blindprov och K1–K7 i `cd6b4de`, innan någon ny klassning. Jämförelsekoden fryst i `ffb8760`, innan något granskarsvar fanns |
| Universum B | 905 affärer: 77 borttagna, 24 omklassade, 143 med tidigare beslutstid. 27 brutna (3,0 %), 0 oavgjorda |
| Blind granskning | 60 affärer, tre AI-agenter ur samma modellfamilj, en per fall. Inte människor och inte fullt oberoende. Svaren hashade före jämförelsen |
| Utslag | 11 oenigheter avgjorda mot handlingarna i `config/edge_e17_d2_blind_resolution.toml`. B hade fel i 3: Hutchinson (villkorad betalning, ska ut), Pioneer (en dag sen) och China XD (beslut på ett icke-bindande förslag) |
| **Avvikelse** | Den frysta koden tidsmäter K4 bara när granskaren också tar med affären, och mätte därför 45 av provets 52 B-affärer. Förregistreringen gäller alla 52. De sju räknades för hand, och handräkningen går före kodens `passed: true`. Koden ändrades inte efter att svaren lästs |
| Kriterier | K1, K2, K3, K5, K6 och K7 klarade. **K4 föll:** med läsningen "undertecknat avtal" ligger China XD före avtalet, och med läsningen "kontantbud räcker" är 5 av 52 (9,6 %) mer än fyra handelsdagar sena |
| **Beslut** | **FURTHER DATA VALIDATION REQUIRED.** E17 `evidence_gathering`. Inget köp, inga kurser. Förslag till nästa steg: E17-D3, förregistrerad, för förslag före avtal, villkorad betalning, anbudsflagga, pris vid beslut och ett nytt blint tidsprov. Gränserna sänks inte |

## E17-D3, punkt-i-tid-validering, 2026-11-15
| Beslut | Val och skäl |
|---|---|
| K4-rättelse | Versionerat tillägg `e17-d2-k4-amendment-v1` (`f6b1c3d`) med regressionstester. K4 faller på båda läsningarna. D2:s beslut står kvar, och rättelsen är inget belägg för att D2 klarades |
| Frysning | Händelse, ersättning, struktur, provet och T1–P1 med koden i `bfdeb33`, innan reglerna kördes utanför D2:s 60 utvecklingsfall. Förutsägelserna förseglade i `b9f86fe` innan paketen byggdes |
| Data | 982 affärer, 14 724 fria SEC-anrop. Inga kurser, inga köp, inget konto |
| **Avvikelse 1** | Uteslutet stratum 8 i stället för 20: poolen var slut efter att lästa affärer tagits bort. E2 kan inte klaras med 8 fall. Gränsen ändrades inte |
| **Avvikelse 2** | `universe_summary` kraschade på utfallstider utan tidszon. Rättat i `b9f86fe` före förseglingen. Ingen regel ändrad |
| **Avvikelse 3** | Två pressmeddelandebilagor hämtades från EDGAR för att avgöra oenigheter. Granskarna såg dem inte |
| Blind granskning | 108 fall, tre AI-agenter ur samma modellfamilj, 36 var. Inte människor och inte fullt oberoende. 18 oenigheter, 17 avgjorda för granskaren. Ett gemensamt fel (CPI International) hittat vid utslagen och redovisat men inte räknat av koden |
| Kriterier | **T1 föll** (Frozen Food Express cirka 32 handelsdagar för tidigt, från en bakgrundsmening om förhandlingar). T2 5/100, C1 3/100, E1 9/100 och E2 3/8 föll. C2, U1, U2 och P1 klarade |
| **Beslut** | **NO-GO.** E17 `rejected` för genomförbarhet med fria SEC-data. D4 rekommenderas inte. Återupptas bara genom uttryckligt beslut om full handverifiering eller köpt punkt-i-tid-data |

## Prioritering efter E17, 2026-11-15
| Beslut | Val och skäl |
|---|---|
| E17 | Stängd utan ändring av historiska beslut. Registret skiljer nu metodavslag från ekonomiskt falsifierad (`rejection_basis`, `economic_hypothesis_tested: false`) och sparar kontrollsummor för rekonstruktion och förseglade förutsägelser. Användaren avstår D4, full handgranskning och köp |
| Kandidater | A PEAD, B återinvesterade utdelningar (E9), C svenska insynsköp (E4). Inga sannolikheter. Jämförda på ekonomi, data, prövbarhet, genomförande, insats och kostnad för ett avgörande svar |
| Lärdom | Hinder i nästan varje hypotes om enskilda aktier är kurser för försvunna bolag (E12 mätte 73–84 %). E17 visade att händelser som måste tolkas ur text inte går att återskapa punkt-i-tid med fasta regler |
| **Val** | **E9.** Enda kandidaten med ett avgörande svar utan köp, utan textklassning och utan överlevarbias i instrumentet. Svagheter, sagda före data: en säsong per år och liten vinst i kronor |
| Nästa steg | E9-G1, gratis och utan avkastning på signaldagar: indexserie, utdelningsschema, betalningsfördröjning, beslutat mot utbetalt, avnoterade, styrka och kostnad. Låses innan data hämtas. Inget lönsamhetstest |

## E9-G1, kurstryck från återinvesterade utdelningar, 2026-11-16
| Beslut | Val och skäl |
|---|---|
| Mekanism | NBER 2022 läst i fulltext: signalen är betalningsdagen och dagen före, delade med marknadsvärdet dagen före. Ex-dagen och indexets ex-justering är aldrig signal. Sverige ingår i studiens 58 marknader, men det finns ingen landsvis siffra |
| Revision före frysning | Utkastets schema från bruttoindex minus prisindex ströks (ger ex-dagar, inte betalningar). P1 jämförs med rimlig effekt, inte med rundkostnad; E1 tillagd för netto. Säsongsåret är enheten. U1, D2 och V3 tillagda |
| Frysning | Protokoll, kod och tester i `4b6ee27`, innan någon G1-mätning |
| **Avvikelse 1** | D1:s referens (Nasdaq OMXSPI ∪ Yahoo ^OMX) hade ickedagar och saknade amerikanska helgdagar. D1 redovisas som underkänd (98,94 %); mot riktig kalender 99,41 % |
| **Avvikelse 2** | V1 mättes mot riktig svensk handelskalender. Två skenbara fel från en första kalender (1 maj 2018) rättades före sammanställningen |
| **Avvikelse 3** | IR-arkiv söktes inte för fyra fall; de räknas som saknade. Euroclear och FI prövades genom sökning, inte förfrågan |
| Resultat | P1 föll (MDE 0,34 % mot 0,14 % per signaldag), E1 föll (0,38 % netto vid 100 000 kr). U1, D1, D2, V1 källa och punkt-i-tid, V2 och K1 föll. V1-regeln och V3 (2020, 10/10) klarade |
| **Beslut** | **NO-GO.** E9 `rejected` på styrka och ekonomi, inte falsifierad. Inget lönsamhetstest |

## Val av nästa kandidat efter E9, 2026-11-16
| Beslut | Val och skäl |
|---|---|
| E9 | Oförändrad: protokoll, resultat och NO-GO står kvar. Ingen E9-G2 |
| Felmönster | Kurser för försvunna bolag, händelser ur text, för få oberoende tillfällen, effekt under kostnad, sent upptäckta hinder. Hårda krav och preferenser skrivna i `docs/NEXT_EDGE_CANDIDATE_REVIEW.md`. Gratis data är en preferens, inte ett krav |
| A, Nasdaq-meddelanden | Avvisad före test. Kategorierna saknar riktning, så signalen kräver textklassning. Yahoo ger 404 för avnoterade (KLED.ST, MEDA-A.ST) |
| B, indexändringar | Avvisad före test, R4 kvarstår. OMXS30-översynerna 2009–2026 är gratis och tidsstämplade, men 20 av 29 lästa saknar ändring. Cirka 7 tillägg och 7 borttagningar 2009–2022 |
| C, teckningsrätter (E18) | Vald villkorat. 265 vanliga emissioner på Main Market 2009–2022 och 155 på First North 2020–2022 ur börsmeddelanden med orderboks-ID och datum. Pris för förfallna rätter är inte bekräftat: Yahoo ger 404, och försöket mot Nasdaqs nedladdningsadress stoppades av sessionens behörighetskontroll och kördes inte |
| Nästa steg | E18-G0: gratis datakontroll, högst en dag och utan avkastning. Gränserna låses före hämtning. Kräver användarens godkännande av priskällan. Faller G0 är listan utan stark kandidat, och då rekommenderas en överlevnadsfri nordisk prisdatabas |
| Läst avkastning | Ingen. Inga köp, inga affärer |

## E18-G0, datakontroll för teckningsrätter, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| Åtkomst före frysning | api.nasdaq.com (sökning och prisnedladdning) svarar med ett ärligt klientnamn och ger pågående rätter per dag med köp- och säljkurs, volym och antal avslut. Förfallna rätter försvinner ur sökningen inom två handelsdagar. API-id står inte i börsmeddelandet. Ett enda prov med ett härlett id visade att serien finns kvar; härledda id används inte |
| Frysning | Ram, strata, frö, gränserna D1–D8 och E1 samt beslutsregeln låstes i `ef0912c` innan urvalet drogs |
| **Tillägg 1–4** | Fel i tolkningen av börsmeddelandena (mallen "rights in Nasdaq", datumformat, skrivfel, äldre formuleringar) och strypta frågor rättades **innan någon täckning mättes**. Ramen gick från 222 till 242 emissioner. Urvalet förseglades i `f28d930` |
| **Tillägg 5** | `charts: null` räknas som saknad serie. Rättat efter en krasch, innan något resultat visades |
| Resultat | D1 0/30, D2 11/30 (0/15 avnoterade, inga rader för listade före cirka 2016), D3–D5 0/30, D6 12/30, D7 18/30, D8 klarad |
| Behörighet | Två uppföljande försök om historikens djup stoppades av sessionens behörighetskontroll, det första med rätta eftersom det innehöll ett gissat id. De gjordes inte om. De fem handlästa fallen är inte gjorda och ändrar inte utslaget |
| **Beslut** | **DATA-BLOCKED.** E18 `data_blocked`. En framåtriktad observationsstudie är bedömd men inte startad. Köp (HistoricalView) eller FinBas kräver användarens beslut |

## E18-F1, snabb ekonomisk genomförbarhet, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| Åtkomst | api.nasdaq.com har `Disallow: /` för alla robotar. Nordnet förbjuder skrapning och automatisk insamling. Avanza kräver skriftligt tillstånd. Ingen auktoriserad automatisk källa för samtidiga köp- och säljkurser |
| **Efterlevnad** | E18-G0 anropade api.nasdaq.com innan robots.txt kontrollerades. G0:s utslag DATA-BLOCKED står kvar. Rådatan ligger kvar lokalt och gitignorerad och sprids inte. Om den ska raderas är användarens beslut. Inga fler anrop utan bekräftat tillstånd |
| Urval | Två vanliga emissioner handlas (Orexo, Xspray), inte 10–15. Orexos villkor är offentliga (0,80 kr, 9 rätter per aktie, en rätt per ny aktie). Xsprays är inte bekräftade. Inga kurser är insamlade och ingen rabatt är räknad |
| Spärr | Belagt: 10–30 % spread i öresrätter, BTA:er utan avslut, bundet kapital. Ingen belagd rabatt. Frekvensen är 15–30 per år på Main Market |
| **Beslut** | **C: E18 behålls som DATA-BLOCKED och lågprioriterad.** B är möjlig bara som användarens egen manuella observation enligt proceduren i `docs/E18_F1_ECONOMIC_FEASIBILITY.md` |

## E18 stängd, rensning och datastrategi, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| E18 | Stängd som DATA-BLOCKED och lågprioriterad, enligt användaren. Inget mer arbete med E18 och ingen automatisk hämtning från Nasdaq |
| Rensning | 284 filer från api.nasdaq.com (`data/raw/E18/chart`, `search`) raderades efter ett manifest med kontrollsummor (`reports/e18_raw_cleanup_manifest.json`). Nyhetsarkivet och börsmeddelandena behölls; deras värdar saknar robots.txt. Härledda rapporter i Git står kvar. Koden vägrar nu värden. G0 kan granskas men inte räknas om från rådata |
| Flaskhalsar | Kurser för försvunna bolag med stabil identitet stoppar E4, E5, E10, E13, E14, E15 och E16. Avvisade på ekonomi och därför inte lösbara med köp: A, B, E1, E2, E8, E11, R1–R3 och E9 (styrka och ekonomi) |
| Källor | Sharadar (USA, 96,1 % av försvunna bolag täckta [M], cirka 69 dollar per månad). Norgate Platinum (630 dollar per år). EODHD (19,99 dollar per månad, Stockholm obekräftat). Börsdata (villkoren förbjuder vinstdrivande bruk). HistoricalView (minst 436 euro). FinBas och WRDS kräver anknytning till ett lärosäte |
| **Rekommendation** | **A:** en månad Sharadar Core US Equities Bundle förtjänar övervägande, för styrkespärrarna E12-G3, E14-G1 och E15-G1. De låses före köpet och läser ingen signalavkastning. Inget köpt. Licens och pris läses om först. Svenska frågor till Börsdata och SHoF kan skickas parallellt |

## Sharadar: köpberedskap och spärrar, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| Alternativ | Sharadar direkt: Prices med full historik 39 dollar per månad, Bundle 69, 10 år 19, 5 år 9 [V]. Nasdaq Data Links villkor gick inte att läsa (404). Prices räcker, eftersom signalerna kommer gratis från SEC |
| Licens | Bara personligt bruk. Radering inom 30 dagar efter avslut. Härledda resultat som inte kan återskapa data får sparas. Ingen återbetalning. Egen handel nämns inte (troligen tillåten); AI-tjänster nämns inte (behandlas som otillåtet för rådata). Frågor till Sharadar formulerade |
| Spärrar | E12-G3, E14-G1 och E15-G1 låsta i `config/sharadar_gates.toml` före köp. C1–C3 (täckning, justeringar, avnoteringar) och P1 (placebobaserad σ_m, MDE ≤ 5 % per år, α 0,05/3). Gränser för σ_m: 1,82 % (oförändrad), 1,60 % och 1,47 %. Ingen signalavkastning läses. G2:s prov används inte som belägg. Slutprovet från 2023 rörs inte |
| Placebo | Mäter nollfördelningen för en portfölj med samma konstruktion, inte den oprövade strategins residual. Ett senare lönsamhetstest använder den högre skattningen |
| **Utslag** | **Villkorat GO**, 39 dollar för en månad, efter (1) skriftligt svar om egen handel, (2) skydd för rådata mot Git och Claude, (3) kod testad på syntetiska data. Inget köpt |

## Sharadar: förberedelse före köp, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| Licens | §8 förbjuder att slutsatser om datans värde eller lämplighet lämnas till utomstående utan skriftligt godkännande. C1–C3 räknas därför som utvärderingar och stannar i licenskontot. Mejl med fem frågor skrivet, inte skickat |
| Arkitektur | Separat dolt macOS-konto `qrlicensed` (700) som enda plats för licensdata. Claude Code kan inte byta konto, eftersom sudo kräver lösenord (provat). Lager i Python (rot, symlänkar, nätverk, underprocesser, tvättade fel, tempfiler), en exportlista med §8-uppdelning och en pre-commit-hook. Isoleringen i det riktiga kontot är inte provad, eftersom kontot inte finns än |
| Kod | Spärrarna E12-G3, E14-G1 och E15-G1 är implementerade enligt `config/sharadar_gates.toml` (oförändrad). Tillägg T1–T10 före data står i `docs/E12_E14_E15_GATE_READINESS.md` (bland annat storlek via dollaromsättning, E15-decil utan look-ahead och E14 utan börsfilter) |
| Prov | 23 nya tester: gates och säkerhet med markördata. Hela sviten och `mypy --strict` gröna |
| SEC-listor | E12: 11 059, exakt som frysta E12. E14: 18 878 första SC 13D 2010–2022 före börsfilter. E15 byggs ur SEC:s datamängder. Rättelse: EPS finns i 52–61 % av rapporterna, inte 90–93 % |
| Status | Inget köpt, ingen data hämtad, ingen avkastning läst |

## Sharadar: slutkontroll före köp, 2026-11-17
| Beslut | Val och skäl |
|---|---|
| Utslag | **PURCHASE NOT READY.** Hinder B1–B6 i `docs/SHARADAR_FINAL_PURCHASE_GATE.md`: kontot inte skapat, inget ja på egen handel, CIK i `secfilings` obekräftat, C1:s nämnare för E14/E15 kräver beslut, E14/E15-listor ej klara, pris ej bekräftat |
| Styrka | Tillägg T11 (placebo följer emittentens överlappande signaler), T12 (P1 med T_eff = T(1−ρ)/(1+ρ)), T13 (σ_m × volatilitetskvot före händelsen, signaldagen läses aldrig). Före data, bara strängare. Gränserna oförändrade |
| Definitioner | T14: C1 utan okopplade händelser som Sharadar listar som annan värdepapperstyp. T15: dollaromsättning = close × volume (båda split-justerade enligt sharadar.com/prices) |
| Export | Positionsantal flyttade till §8-fält, eftersom de med offentliga SEC-antal avslöjar täckningen |
| Schema | Schemakontrollen provar kategorier, CIK i `secfilings` och åtgärdskoder. Ska köras på det fria provet före köp. Fråga 6 tillagd i mejlet |
| SEC | E12 återskapad med samma SHA-256. E14-hämtningen begränsades av SEC efter 8 398 huvuden. Den återupptas från cachen med 0,5 s mellan anropen, utan ändrad identitet |
| E15 och E14, 2026-11-18 | E15 klar: 6 586 händelser från 2013-05-01, 116 månader med positioner mot planerade 131. Tillägg T16 utesluter 11 rapporter utan räkenskapsperiod. E14 inte klar: 9 213 av 18 878 huvuden, SEC begränsar även vid ett anrop per sekund. Utslaget är fortfarande PURCHASE NOT READY |
| E14 uppskjuten, 2026-11-18 | Användarens beslut: gå vidare utan E14 tills vidare, eftersom SEC begränsar hämtningen av huvuden. Förberedelsen gäller E12 och E15. E14 är inte förkastad och ingen avkastning är läst. Frysta gränser oförändrade, inklusive z = 3,236 för tre hypoteser |
