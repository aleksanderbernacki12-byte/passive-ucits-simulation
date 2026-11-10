# E12-G2: förregistrering

> **Efter genomförandet, 2026-11-10:** tre avvikelser redovisas i [täckningsrapporten](E12_G2_COVERAGE_REPORT.md#avvikelser-från-förregistreringen). Beslutet blev NO-GO, se [beslutet](E12_G2_RESEARCH_DECISION.md). Texten nedan står kvar som den frystes.

**Frågan:** går det att återskapa ett historiskt köpbart amerikanskt aktieuniversum utan väsentlig överlevnadsbias? Det är inte ett försök att rädda E12. Den frysta CIK-spärren föll och står kvar oförändrad.

Fryst i [edge_e12_g2.toml](../config/edge_e12_g2.toml) och i koden [e12_g2.py](../src/quant_research/edge/e12_g2.py) och [research_edge_e12_g2.py](../src/quant_research/research_edge_e12_g2.py). Allt committades innan urvalet drogs. Inga kurser och inga avkastningar ingår.

## Vad jag visste före frysningen
- **Utfallet av den första spärren och de 15 missarna.** Det mesta var OTC-bolag, tre var byten av CIK och två var fonder. Reglerna nedan är därför inte blinda för de felen. Skyddet är att urvalet är nytt, att bolagen från den första spärren är uteslutna och att alla gränser är satta före dragningen.
- **Sharadars kurstabell har bara 6 OTC-värdepapper.** OTC-bolag blir alltså i praktiken otäckta. Jag tar ändå med dem och mäter dem.
- **Antal per cell** i populationen, men inget om täckning i det nya urvalet.

## Population
| Steg | Regel | Antal |
|---|---|---:|
| P0 | Alla klustersignaler enligt den frysta signalregeln, 2006-01-01 till 2022-09-15 | 25 939 |
| Rutin | Uteslutna, som i E12:s styrkeanalys | 843 |
| P1, användbara | Senaste insynspris 5–5 000 dollar, minst 50 000 dollar, inte allt samma dag och pris | 11 059 från 4 145 bolag |
| Under 5 dollar | Utanför P1. 80 dras ändå för att mätas | |

**Prisgolvet 5 dollar** fanns i E12 innan någon leverantör kontrollerades. Skälen är ekonomiska: amerikanska regler för penny stocks, mycket breda spreadar och små order. Bortfallet redovisas.

## Köpbart universum, alltid från SEC och dagen före signalen
| Krav | Regel | Skäl |
|---|---|---|
| Rörelsedrivande bolag | Bolag som lämnat fondrapporter (N-CSR och liknande) räknas som fonder och utesluts | Hypotesen gäller insynspersoner som vet mer om sitt eget bolag. En fonds värde är dess publicerade substansvärde. BDC behålls och redovisas som egen grupp |
| Handelsplats | **Huvuduniversum: aktien är noterad på en nationell börs vid signalen.** Bedöms från senaste årsredovisningen inom 550 dagar före signalen. Försättsbladets 12(b)-rad avgör, annars texten. Före mars 2007 kunde Nasdaq-bolag stå under 12(g) | Nordnet erbjuder bara ett begränsat urval av amerikanska OTC-aktier. Jag hittade ingen källa för Avanzas OTC-utbud. Swedbank har bara NYSE och Nasdaq i appen. Spreadar på OTC är mycket stora |
| OTC | Mäts och redovisas. **Utesluts inte för att leverantören saknar dem.** Om de utgör mer än 25 % av rörelsebolagens signaler är begränsningen för stor, och spärren faller | Ett huvuduniversum som utelämnar en stor del av signalerna testar en annan hypotes |
| Oklart | Text som inte går att avgöra läses för hand i SEC-dokumentet, före någon koppling mot leverantör. Varje beslut loggas i `config/edge_e12_g2_review.toml`. Mer än 10 % oklart efter läsning: spärren faller | |
| Byte mellan årsredovisning och signal | Noteringsformulär efter en OTC-rapport, eller avnoteringsformulär efter en börsrapport, gör posten oklar | Informationen måste gälla signaldagen |
| Likviditet | **Kan inte mätas utan kurser och volym.** Ingår därför inte i spärren, som blir strängare av det. Fritt flytande värde från försättsbladet används som historiskt storleksmått: under 75 miljoner, 75–700 miljoner och minst 700 miljoner dollar (SEC:s gränser) | |

## Urval
- **Frö:** `e12-g2-20261110`. Ordningen ges av SHA-256 över frö och `CIK|datum`.
- **Celler:** fyra perioder × om bolaget finns i SEC:s aktuella lista. 60 per cell, totalt 480.
- **Överlapp:** högst en händelse per bolag. Inget bolag från de 96 i den första spärren.
- **Diagnostik:** 80 händelser under 5 dollar, med samma regler. De ingår aldrig i spärren.

## Identitet på värdepappersnivå
Sharadar `TICKERS`, tabellerna SEP och SFP, och bara stamaktier. Ett **värdepapper** räknas, inte bara bolaget.
1. Samma CIK, och symbolen från insynsrapporten finns bland ticker eller tidigare ticker.
2. Samma CIK och bara en stamaktie, där namnet stämmer med SEC:s nuvarande eller tidigare namn (likhet minst 0,5).
3. Annan CIK, till exempel efterträdare eller moderbolag: symbolen finns bland ticker eller tidigare ticker, namnet stämmer och datumen täcker signalen.

Flera aktieslag utan matchande symbol räknas som `unresolved_class`. Ett CIK som matchar men har fel namn räknas som `unresolved_identity`. **Båda räknas som saknade.**

Därefter måste kursdatum täcka signalen och 91 dagar, eller sluta vid en registrerad avnotering. **Metadata visar inte att serien är fullständig eller rätt justerad.** Det måste kontrolleras efter ett eventuellt köp.

## Gränser, satta före dragningen
Mäts på huvuduniversumet. Alla intervall är 95 %.

| Mått | Gräns |
|---|---|
| Försvunna bolag, täckning | Minst 90 %, och nedre gräns minst 85 % (Wilson) |
| Skillnad, kvar minus försvunna | Högst 5 punkter, och övre gräns högst 10 (Newcombe) |
| Alla, viktat mot populationen | Minst 90 % |
| Varje storleksgrupp med minst 30 händelser | Minst 85 % |
| OTC-andel av rörelsebolagens signaler, viktad | Högst 25 % |
| Oklar handelsplats efter läsning | Högst 10 % |

## Genomförbarhet, utan avkastning
Utgår från de användbara signalernas datum, skalade med den uppmätta andelen köpbara. Ett negativt test räknas som informativt om minsta upptäckbara alfa är högst 5 % per år. Det gäller tre test, en månadsstandardavvikelse på 3 % och kalendertidsmetoden.

## Beslut
| Utfall | Beslut |
|---|---|
| Alla gränser klarade, och ett negativt test vore informativt | GO TO PURCHASE REVIEW |
| Någon täcknings- eller universumgräns faller | DATA-BLOCKED |
| Täckning klarar sig, men universumet är för litet eller ett nej skulle inte säga något | NO-GO |

**Inget köp.** Ett GO betyder bara att ett köp kan prövas.
