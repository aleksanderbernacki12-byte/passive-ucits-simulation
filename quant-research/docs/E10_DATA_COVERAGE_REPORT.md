# E10: täckning av data

**E10-T1 klarar inte sitt krav på minst 150 händelser, och stoppas där.** Den ekonomiska hypotesen om avknoppningar är fortsatt **oprövad.** Ingen avkastning är beräknad.

## Den frysta spärren
| Krav, oförändrat | Gräns | Utfall |
|---|---:|---|
| Händelser | Minst 150 | **Faller: 79–89, cirka 100 med marginal** |
| Kurshistorik | Minst 90 % | **Inte mätt,** stoppad efter första kravet |
| Försvunna bolag | Minst 85 % | **Inte mätt** |
| Kontroll mot SEC-handlingar | Minst 18 av 20 | **Inte körd,** frysta formen. Blindprov med annat syfte, se [granskningen](E10_EVENT_UNIVERSE_AUDIT.md) |

**Tiingo-körningen avbröts** med 16 datumserier i cachen. De har inte analyserats och ingår inte i något resultat. Hämtningen är inte avkastning, men datan används inte.

## Kontroll av tjänsterna
| Fråga | Läge | Grund |
|---|---|---|
| SEC-format, fältnamn, datum | **Verifierat** | Riktiga svar |
| SEC:s fulltextsökning | **Verifierat** | Två frågor gav 500-fel, loggade |
| Tiingo, ursprungliga och justerade kurser | **Verifierat på kontroller** | AAPL |
| Split | **Verifierat på kontroll** | AAPL 2020 |
| Avknoppning hos moderbolag | **Delvis** | HPQ 2015 syns, belopp inte kontrollerat |
| Avnoterat bolag | **Ett fall** | WFM |
| Avknoppade bolags serier, generellt | **Inte mätt** | Stoppad |
| Datum utan kurser | **Verifierat** | Inga prisfält i riktiga svar |
| Stabil identifierare | **Saknas** | Ticker och datum, kopplat till CIK |
| When-issued | **Verifierat** | Egna serier, `-W` och `V`. Huvudserien kan också starta tidigare |

## Spårbarhet
| Vad | Värde |
|---|---|
| Fryst protokoll | `e495176`, oförändrat |
| Kod och rapporter | Se Git-logg från `70bb6ad` |
| Tiingos symbollista | `E10TI-20261104T152908`, sha256 `478cd0ce62f37d0adfc086204d7a78001744063757f3619a53b9703f684c6fee` |
| Räkning | [e10_event_audit.json](../reports/e10_event_audit.json) |
| Styrka | [e10_power_review.json](../reports/e10_power_review.json) |

## Korrigeringar av tidigare text
- **Victoria's Secret saknas inte.** Symbolen ändrades till `VSXY`.
- **Tidigare prov med 13 av 15** räknade fel eftersom jag sökte på gamla symboler.
- **Gränsen 147** var ingen definitiv övre gräns.
