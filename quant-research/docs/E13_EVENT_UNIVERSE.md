# E13: händelser

**89 vanliga avknoppningar 2016-01-01 till 2021-11-30 hör till primärhypotesen. Det är cirka 15 per år. Att räkna alla formulär höjer antalet från 81 till 89, inte till 150.** Inga kurser eller avkastningar har använts. E10-T1 och dess resultat är oförändrade.

## Definition, oberoende av formulär
En händelse är primär om allt detta gäller:
- Moderbolaget delar ut hela eller större delen av dotterbolaget proportionellt till sina ägare.
- Ägarna gör inget val, och inget utbyteserbjudande förekommer.
- Dotterbolaget går inte upp i ett annat bolag vid utdelningen.
- Aktien handlas publikt för första gången i samband med utdelningen.
- Primär notering är NYSE, Nasdaq eller NYSE American, i stam- eller REIT-aktier.
- Första reguljära handelsdag ligger i perioden. Sista dagen ger plats för 21 dagars väntan och 252 dagars innehav före slutprovet.

Formuläret avgör inget. Det visar bara var bolaget hittades.

## Transaktionstyper
| Typ | Antal funna | Hör till | Skäl |
|---|---:|---|---|
| **Vanlig proportionell avknoppning** | **89** | **Primärhypotes** | Tvingad försäljning gäller direkt |
| Delpost med första notering | 2 | Bara känslighet | Liten float och annan ägarbild |
| Utbyte och split-off | 6 | Eget experiment | Ägarna väljer själva, så få sitter med oönskade aktier |
| Reverse Morris Trust | 18 | Eget experiment | Ägarna får aktier i ett redan prissatt bolag, ingen ny aktie |
| Börsintroduktion före utdelning | 6 | Eget experiment | Prissättning och analys började före utdelningen |
| Post i redan noterat bolag | 5 | Eget experiment | Aktien har redan pris och ägare |
| Omstrukturering, tracking stock | 9 | Utesluts | Ingen ny verksamhet i ägarnas händer |
| OTC eller inte handlingsbar | 10 | Utesluts | Ingen större börs |
| Primär notering utanför USA | 6 | Utesluts | Annan marknad, kostnad och ägarbild |
| Enheter, warranter, preferens | 5 | Utesluts | Andra skatte- och kostnadsvillkor |

De andra grupperna slås inte ihop för att öka urvalet. **Det största tillskottet, 18 fusioner, mäter något annat än primärhypotesen.** Även fusionerna och utbytena tillsammans skulle vara för få för ett eget test i dag.

## Räkning
| Mått | Antal |
|---|---:|
| Från E10:s 10-12B-granskning | 81 |
| Tillagda via 10-12G, S-1 och S-4: Zedge, Rafael, Hamilton Beach, Vimeo | 4 |
| Tillagda bara via oberoende lista: EuroDry, Maxeon, Cognyte, OceanPal | 4 |
| **Primära** | **89** |
| Med delposter som känslighet | 91 |
| Rimlig övre nivå med marginal för missade små bolag | cirka 100 |

| År | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|
| Händelser | 22 | 12 | 19 | 9 | 12 | 15 |

## Fristående kontroll
StockAnalysis årstabeller 2016–2021 lästes efter SEC-sökningen.

| Lista | Primära bolag |
|---|---:|
| SEC-sökning | 85 |
| StockAnalysis | 88 |
| I båda | 84 |
| Fångst–återfångst | 89 |

**89 är ett golv, inte en skattning.** Båda listorna gynnar större bolag, och alla fyra tillägg hittades bara genom tabellen. Det visar att min sökning inte var fullständig: 4 av 88 missades, och alla fyra hade utländska bolag eller 20-F i bilden. Kanadas skattemyndighets tabell har 15 rader för 2020–2021. Alla finns i posterna: 13 primära, Upjohn som fusion och VMware som post i ett noterat bolag.

## Spårbarhet och svagheter
- **Poster:** [e13_event_records.csv](../reports/e13_event_records.csv), en rad per händelse med skäl och källa. Källdata: [konfigurationen](../config/edge_e13_event_universe.toml). Uteslutningar från E10 finns i [E10:s granskning](../config/edge_e10_event_review.toml).
- **Delvis ur minnet:** typ för flera av de 67 övriga, datum där SEC-texten saknar uppgift, och alla OTC-uppgifter. De är märkta i källkolumnen.
- **Lättare granskade:** de åtta tillagda har inte läst dokument på samma nivå som E10:s 81.
- **Oläst:** Rhino SpinCo, som därför står utanför primärgruppen.
- **Spärrad gräns:** egenskaper som REIT, kvarhållen post, jämn delning och mikrobolag är flaggade men tar inte bort någon rad.
- **Ingen oberoende granskare** har prövat typerna. Blindprovet från E10 gäller bara E10:s etiketter.
