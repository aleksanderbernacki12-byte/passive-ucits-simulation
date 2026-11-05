# E13: styrka

**Testet kan bara upptäcka mycket stora effekter, och ett nej utesluter bara cirka 16–20 % per år efter kostnad. Det kan varken bekräfta eller avfärda en fördel nära kostnaden.** Inget lägsta antal väljs, eftersom ingen rimlig tillgänglig nivå räcker. Standardavvikelser och korrelationer är antaganden [A]. Utfallen är syntetiska, inga verkliga avkastningar har använts.

## Beroende mellan händelser
Korrelation skalas med hur länge två innehav överlappar. Riktiga datum och moderbolag används, så samma moder och år väger tyngre.

| Korrelation, marknad och samma moder | Effektiva händelser av 89 |
|---|---:|
| 0 och 0 | 89 |
| 0,02 och 0,10 | 69 |
| **0,05 och 0,20, mittfall** | **51** |
| 0,10 och 0,30 | 36 |
| 0,20 och 0,30 | 23 |

Med mittfallet motsvarar 89 händelser alltså ungefär 51 oberoende. Tidigare E13-förslag räknade med 100 händelser och en grövre klustermodell, och var för optimistiskt.

## Styrka, mittfallet, brutto
Chans att t blir minst 2 vid given sann överavkastning per år.

| SD per händelse | 4 % | 6 % | 9 % | 13,4 % | 95 %-intervall ± | Minsta effekt med 80 % |
|---:|---:|---:|---:|---:|---:|---:|
| 30 % | 15 % | 29 % | 56 % | 89 % | 8,2 | 11,9 % |
| 40 % | 10 % | 18 % | 35 % | 66 % | 10,9 | 15,9 % |
| 50 % | 8 % | 13 % | 24 % | 47 % | 13,7 | 19,8 % |
| 70 % | 6 % | 8 % | 14 % | 27 % | 19,1 | 27,7 % |

## Stor effekt mot marginell fördel
| Fråga, SD 40 %, mittfall | Chans |
|---|---:|
| Upptäcka rapporterade 13,4 %, brutto | 66 % |
| Visa att 13,4 % slår en kostnad på 2,2 % | 50 % |
| Visa att 6 % slår kostnad 2,2 %, en liten men handlingsbar fördel | **9 %** |
| Visa att 4 % slår samma kostnad | **5 %** |
| Falskt positivt om inget finns över kostnaden | cirka 2 % |

## Antal som skulle behövas
Mittfallets beroende och 80 % chans, brutto. Med 15 händelser per år.

| Effekt | SD 40 % | SD 50 % | År, SD 40 % |
|---|---:|---:|---:|
| 13,4 % | 125 | 195 | 8 |
| 9 % | 276 | 432 | 18 |
| 6 % | 621 | 971 | 41 |
| 4 % | 1 398 | 2 185 | 93 |

Efter 2,2 % kostnad krävs 178 händelser vid 13,4 % och 1 549 vid 6 %.

## Vinnare och förlorare
4 000 körningar med lognormala utfall, mittfallet. Medel 13,4 %.

| SD | Andel signifikanta | Medianhändelse | Tre största, andel av positivt medel | Signifikans borta utan dessa tre |
|---:|---:|---:|---:|---:|
| 40 % | 70 % | +6 % | 33 % | 29 % |
| 70 % | 21 % | −5 % | 60 % | 56 % |
| 100 % | 8 % | −16 % | 85 % | 68 % |

**Medelvärde är inte det en liten portfölj får.** Vid hög spridning kan medianhändelsen förlora medan medelvärdet ser bra ut. Ett resultat kan då hänga på tre aktier.

**Att ignorera beroendet ger fler falska fynd:** vid SD 40 % och nolleffekt blir andelen 5,6 % mot 1,5 % med justering, och 8,1 % vid starkare beroende.

## Kostnad och kapital
Avser en runda per år plus kravet 1 000 kr per år i vinst.

| Segment | Runda | Krav, 100 000 kr | Krav, 50 000 kr |
|---|---:|---:|---:|
| Stort | 1,2 % | 2,2 % | 3,2 % |
| Medelstort | 1,5 % | 2,5 % | 3,5 % |
| Litet | 2,1 % | 3,1 % | 4,1 % |
| Mikro | 4,1 % | 5,1 % | 6,1 % |

Spreadar är antaganden. **Kapitalet tvingar fram ett val:**
- **Alla händelser:** cirka 15 samtidiga innehav, order på 3 300–6 700 kr.
- **Fem positioner:** en händelse av tre, order på 10 000–20 000 kr, och portföljen avviker cirka 22 % per år från index [A]. Med 3 % verklig nettofördel ligger den ändå efter index över fem år cirka 4 gånger av 10.
- **Pengar:** 3 % netto på 100 000 kr är 3 000 kr per år.

## Vad ett oklart resultat betyder
| Utfall | Får slutsatsen | Får inte slutsatsen |
|---|---|---|
| t under 2, skattning positiv | Stor effekt är inte visad | Att fördel saknas |
| Övre gräns under cirka 16–20 % netto | Mycket stora påståenden stöds inte i 2016–2021 | Att 4–10 % saknas |
| t över 2 | Skäl till papperslogg | Att fördel finns: samma författare, en period, få händelser |
| Signifikans försvinner utan tre aktier | Bräckligt | Något om framtiden |

## Spårbarhet
[e13_power.json](../reports/e13_power.json), kommando `edge-e13-power`, frö 20261105.
