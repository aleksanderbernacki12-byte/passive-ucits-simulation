# E13: datakontroll

**Den frysta metadataspärren föll knappt: 11,1 punkters skillnad mellan kvarvarande och försvunna bolag mot gränsen 10. Felet är litet och osäkert, men inget efterhandsresultat ändrar utfallet. Kursserierna är inte kontrollerade, eftersom Tiingo-nyckeln inte är bytt.** Inga kurser har lästs och ingen avkastning har räknats.

## Säkerhet
| Punkt | Läge |
|---|---|
| Nyckel | **Inte bytt.** Lokal jämförelse med sessionsloggen visar att den exponerade delen fortfarande gäller |
| Autentiserade anrop i detta arbete | **Noll** |
| Spärr | `edge-e13-series` vägrar starta medan nyckeln är oförändrad. Bara en hash ligger lokalt, utanför Git |
| Visat i logg | Inga nyckelvärden |

## Förfarandet
Regeln committades i `0ddde61` innan täckningen lästes. Listan över bolag kommer från SEC-handlingar, och statusen från SEC:s formulär. **Inte helt blint:** jag såg delar av Tiingo-listan under E10.

Hash av frö och CIK valde högst 8 bolag per grupp. Ett bolag kan tillhöra flera grupper.

| Grupp | Regel | I ramen | I urvalet |
|---|---|---:|---:|
| Noterade | Inget av nedan | 62 | 10 |
| Köpta | Avnotering med 8-K 2.01 eller 5.01 | 17 | 8 |
| Konkurs | 8-K 1.03 | 8 | 8 |
| Annan avnotering | Avnotering, inga senare rapporter | 2 | 2 |
| Bytt symbol | Alias i händelseposten eller SEC | 18 | 10 |
| When-issued | Nämns i registreringstexten | 75 | 23 |
| Annan bolagshändelse | 8-K 3.03 | 56 | 20 |

## Frysta resultat, symbollistan
| Mått | Utfall | Gräns | Klarat? |
|---|---:|---:|---|
| Alla, 28 | 92,9 % | 90 % | Ja |
| Försvunna, 18 | 88,9 %, 95 % intervall 67–97 % | 85 % | Ja, men osäkert |
| Skillnad mot noterade | **11,1 punkter** | 10 | **Nej** |
| **Spärren** | | | **Faller** |

Ett enda bolag avgör utfallet. Gränsen ändras inte, och inget nytt urval görs.

## Efterhandskontroll, avgör inget
Alla 89, av nyfikenhet och felsökning.
- **Mitt statusfel:** Versum, Apergy, Spirit MTA, Retail Value och Equitrans står som noterade, men är försvunna. Formulären syntes inte i SEC-svaret. Tiingos slutdatum stämmer i stället.
- **Med handrättad status:** 86 av 89 täcks, 57 av 57 noterade, och 29 av 32 försvunna, 91 %, intervall 76–97 %. Skillnad 9,4 punkter.
- **Slutsats:** ingen tydlig överlevarbias i metadata, men **provet har inte klarat det.**

## Exakta hinder
1. **Symbol utan stabil identitet. Tre fall av 89.** Pinnacle (`PNK`), Parkway (`PKY`) och Hertz (`HTZ`, `HTZGQ`) tog över moderbolagets symbol. Listan visar en rad med start 1990, 1973 och 2006. Gammal och ny aktie kan alltså vara ihopskarvade. **De repareras inte i tysthet.** De förblir otäckta.
2. **Alias krävs ofta.** 13 av 81 täckta fall hittades bara genom senare symbol, och 5 av 7 täckta konkursfall i urvalet. Utan alias sjunker täckningen till 68 av 89, 76 %. Alias kommer från SEC eller StockAnalysis, och dokumenteras per bolag.
3. **Konkursens slut är ofullständigt.** Nuvectra, Armstrong Flooring, LSC, Baudax och Loyalty syns bara som OTC-rader. `QHC` slutar 2020-04-07 medan `QHCCQ` löper till juli. En serie som tar slut kan alltså dölja den sista förlusten. Inga avnoteringsavkastningar finns.
4. **Kursserier ej kontrollerade för urvalet.** Kräver bytt nyckel.
5. **Äldre historik.** Avslutade rader är få före cirka 2015, enligt E10. Det går alltså inte att enkelt förlänga perioden för mer styrka.

## Cachade datumserier
15 unika serier från E10, före stoppet. **Inte det frysta urvalet.** Bara datum.

| Mått | Utfall |
|---|---|
| Dagar utan lucka, mot gemensam kalender | 100 % i alla 15 |
| Försvunna som går till slutet | Bioverativ, Delphi, Nuvectra, Quality Care, Quorum, Versum |
| Rader före SEC-dag, when-issued | Alcoa 10, Aptevo 8, Bioverativ 14, Yum China 11 |

Lovande men svagt: kalendern består av samma serier, och bara 6 av de 15 finns i urvalet. **Raderna före SEC-dagen visar att seriens första rad inte får användas som första reguljära dag.**

## Spårbarhet
[Urval](../reports/e13_coverage_sample.json), [symbolprov](../reports/e13_listing_gate.json), cachade serier i den lokala filen `reports/e13_cached_series.json`, utanför Git eftersom den bygger på API-data, [fryst regel](../config/edge_e13_feasibility.toml). Symbolfil sha256 `478cd0ce62f37d0adfc086204d7a78001744063757f3619a53b9703f684c6fee`. Tiingo-data stannar lokalt.
