# Beslut i Edge Discovery

Beslut 2026-11-04. A och B står fast, och tidigare rapporter och körningar är orörda.

| Beslut | Val och skäl |
|---|---|
| Återuppta forskning | Användarens uppdrag "Quant Edge Discovery, Phase 2". Villkoret "specifik hypotes" i överlämningen uppfylls bara om en hypotes låses före test |
| Utgångspunkt | Mekanism före indikator |
| Språk | Dokument på svenska, som i övriga repot. Kod och commits på engelska |
| Registerformat | JSON i `experiments/edge_hypotheses.json`, valideras av test. Experimentloggen fortsätter vara append-only |
| Första experiment | E1, högst rang med användbar data. Se [rangordningen](EDGE_RESEARCH_RANKING.md) |
| Referenskostnad i E1 | Nordnet Mellan i stället för IBKR, eftersom aktien handlas på Stockholmsbörsen och prislistan är läst. Kampanjen med courtagefritt ingår inte. IBKR:s lägre minimum redovisas inte som bas, eftersom ISK-villkoren hos IBKR är obekräftade |
| Slutkurs eller öppning | Slutkurs i basen. Båda är auktioner, och Yahoos öppningskurser är sämre kontrollerade |
| Period | 2010–2022. Hämtningen stoppas vid 2022-12-30 |
| Krav på t | t ≥ 3 före kostnad, eftersom många signaler redan prövats i projektet |
| Stooq | Används inte, eftersom sidan har en spärr mot automatik |
| Personnamn i FI-data | Sparas inte i repot om registret används |
| Inga subagenter | Sparar användningskvot |

## Under och efter körningen
| Beslut | Val och skäl |
|---|---|
| Prisnätsfilter (A2) | Yahoo skalar om kurser men inte utdelningar. Låst i `381f770` före körning |
| Betsson och Ratos borttagna (A1, A4) | Inlösen som utdelning, och fel belopp |
| Nasdaq som kursskälla | Avböjd. Ingen data för 2016 i testet, och gränssnittet svarade inte på upprepade anrop. Fler försök gjordes inte |
| Kontroll av topp 20 (A5) | Inte utförd, eftersom rättning bara kan sänka ett negativt utfall. Avvikelse redovisad |
| E1 | **Avvisad.** Ingen justering |
| Prövning av 2023–2026 och pappersföljning | Körs inte, eftersom kriterierna inte klarades |
| E7 | Bara idé. Hittad i efterhand |

