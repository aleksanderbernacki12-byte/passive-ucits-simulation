# E10: täckning av data

**Den frysta spärren är inte körd, eftersom `SEC_USER_AGENT` och `TIINGO_API_TOKEN` saknas. E10 är fortsatt blockerad, varken godkänd eller underkänd.** Inga E10-kurser är hämtade. All kod är klar och testad, men bara mot handskrivna testsvar.

| Spårbarhet | Värde |
|---|---|
| Fryst protokoll | `e495176`, oförändrat i [NEXT_EDGE_EXPERIMENT.md](NEXT_EDGE_EXPERIMENT.md) |
| Kod | `31642f9` |
| Tiingos symbollista | `E10TI-20261104T152908`, sha256 `478cd0ce62f37d0adfc086204d7a78001744063757f3619a53b9703f684c6fee`, 109 194 rader. Lokalt, utanför Git |
| Oberoende prov | [rapport](../reports/edge_e10_independent_pilot.json), sha256 `7421691ec0a94846678f5acd4c5dd352c7e2542338263074f1c4973354390c70` |
| Dataprov | [rapport](../reports/edge_e10_data_audit.json), sha256 `7605334228104422eed4695cbe500d63389e6f9e862cb0475ed0fdfc1974f29e` |
| Konfiguration | `config/edge_e10.toml`, sha256 `effeb80561baecb56885b4ca759476c3c9111fb5a5eed15576ef77a72811d50c` |

## Spärren
| Krav, oförändrat | Gräns | Utfall |
|---|---:|---|
| Händelser | Minst 150 | **Inte mätt** |
| Kurshistorik | Minst 90 % | **Inte mätt** |
| Försvunna bolag | Minst 85 % | **Inte mätt** |
| Kontroll mot SEC-handlingar | Minst 18 av 20 | **Inte körd** |

## Vad som går att lita på
| Fråga till Tiingo | Läge | Grund |
|---|---|---|
| Ursprungliga kurser | **Beskrivet, inte prövat** | Fälten `open` till `close` i dokumentationen |
| Justerade kurser | **Beskrivet, inte prövat** | Fälten `adjOpen` till `adjClose` |
| Bolagshändelser | **Beskrivet, inte prövat** | `splitFactor` omfattar "split, reverse split, or distribution factor", `divCash` omfattar utdelning |
| Avnoterade bolag | **Delvis sett i listan, kurser inte prövade** | Dokumentationen säger inget. 7 600 noterade rader slutar före 2026 |
| Avknoppade bolag | **Antagande** | Se provet nedan |
| Stabil identifierare | **Saknas i det jag läst** | Slutdagens dokumentation visar bara ticker. `permaTicker` hittades inte |
| Datumfrågor utan kurser | **Antagande** | `columns` finns i tredje parts klient. `columns=date` är inte bekräftat |

**En symbol bevisar inget.** Dokumentationen säger att metadata visar tillgångar "currently covered", och att tomma datum betyder ingen kursdata. Därför räknas ett bolag bara om alla börsdagar levereras.

## Oberoende prov
Händelser från Kanadas skattemyndighets tabell, från 2020, utan koppling till utfall. Tickers skrev jag ur minnet, så det är **ingen täckningsgrad.** Inga serier eller kurser hämtades.

| Mått | Resultat |
|---|---|
| Amerikanska händelser | 15 |
| Direkt funna med rätt datum | **13** |
| Funnen bara under senare symbol | 1: Loyalty Ventures, `LYLTQ`, med ett andra tvådagarsrad och separat `LYLTV` |
| **Saknas som vanlig aktie** | **1: Victoria's Secret.** Bara `VSCO-W`, 21 juli till 2 augusti 2021 |
| Serien börjar före utdelningsdagen | 11 av 13, upp till 19 dagar |
| Försvunna bolag före 2023 i provet | **0, så provet säger inget om kravet på 85 %** |

**Två följder:**
1. **Ett levande, stort bolag saknas.** Listan är inte fullständig även där risken borde vara låg. Allvarligare än något jag såg i föregående prov.
2. **Kursserien kan börja med handel före reguljär start.** Väntetiden räknas från första *reguljära* handelsdag enligt protokollet, och måste alltså utgå från SEC-datumet, inte från seriens första rad. Noterat till en framtida körning. Inget i protokollet ändras.

## Hur täckningen räknas
Bara datum och identifierare. Tolkningarna nedan saknas i protokollet. De är bestämda före all data och ändrar inga gränser.

| Del | Regel |
|---|---|
| Rätt instrument | Seriens start 30 dagar före till 15 dagar efter utdelningen, med ticker från SEC |
| Har kursserie | Börsdagar till och med den sista, minst 95 % av SPY:s kalender |
| Försvunnet bolag | Form 25, 25-NSE, 15-12B eller 15-12G till och med 2022-12-30 |
| Serien når slutet | Slutdatum inom 15 dagar från SEC-formuläret |
| Fall för granskning | Ett klarat resultat blir `needs_review` tills varje oklart fall är läst |

## Vad som är byggt för att stoppa fel
- **Kursfunktion för E10 saknas.** Bara datumfrågor finns, och svar med prisfält kastas innan de används. Kurser finns bara för tre kontrollbolag utanför listan.
- **Tiingo stoppas vid 2022-12-30,** enligt regeln om slutprovet.
- **Spärren vägrar indata med priskolumner.**

## Tester
407 tester och `mypy --strict` är gröna, och `verify_closure` går igenom. Kedjan hela vägen är prövad mot en fejkad SEC och en fejkad Tiingo: den klarar, stoppar och återupptas som tänkt. **Inga tester har sett ett riktigt svar,** så format kan avvika.
