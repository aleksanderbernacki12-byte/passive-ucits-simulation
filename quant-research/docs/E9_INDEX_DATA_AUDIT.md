# E9-G1: indexdata

**D1 föll enligt sin låsta definition (98,94 % mot 99 %), men felet sitter i definitionen. D2 föll tydligt: Yahoo saknar XACT OMXS30 före december 2013.** Indexnivåerna stämmer med Yahoo till 99,9 %. Resultat: `reports/e9_g1_data.json`. Rådata: `data/raw/E9/` (gitignorerad).

## Källor
| Serie | Källa | Första dag | Sista |
|---|---|---|---|
| OMXS30, OMXS30GI, OMXSPI, OMXSGI | indexes.nasdaqomx.com, fri historik | 2008-11-17 | 2022-12-30 |
| ^OMX (OMXS30) | Yahoo | 2008-11-20 | 2022-12-30 |
| XACT OMXS30 | Yahoo | 2007-01-29 (8 rader), sedan 2013-12-02 | 2022-12-30 |

Nasdaqs öppna API ger bara tio år, från 2016-11-14.

## D1
| Mått | Utfall | Gräns |
|---|---:|---:|
| Täckning mot låst referens (Nasdaq OMXSPI ∪ Yahoo ^OMX), OMXS30 och OMXS30GI | **0,9894** | 0,99 |
| Samma för OMXSPI och OMXSGI | 0,9938 | 0,99 |
| OMXS30 mot Yahoo inom 0,10 % | 0,9991 (största avvikelse 0,59 %) | 0,99 |

**Orsaken till felet:**
- Nasdaqs indexsajt saknar 21 Stockholmsdagar som infaller på amerikanska helgdagar, till exempel Martin Luther King-dagen, Presidents' Day, Memorial Day och Thanksgiving.
- OMXSPI har 20 rader på dagar då Stockholmsbörsen var stängd.
- Föreningsmängden som referens räknade därför ickedagar som handelsdagar.

Mot en riktig svensk handelskalender är täckningen 99,41 % för alla fyra index. **Det räknas inte om till godkänt.** Felet i den låsta definitionen redovisas som avvikelse. D1 kan lösas gratis: Yahoos ^OMX fyller de amerikanska helgdagarna för prisindexet, men inte för bruttoindexen.

## D2: instrumentet
| Mått | Utfall |
|---|---|
| XACT OMXS30, täckning 2009–2022 | **50,8 %** (gräns 99 %). Inga kurser 2008–nov 2013, glest 2016–2018 |
| Daglig skillnad mot OMXS30GI | sd 0,24 %, årlig spårningsavvikelse 3,8 %. Troligen orsakad av senaste kurs mot indexstängning och av luckorna, inte av fonden |
| Årlig skillnad | −1,8 % till +0,4 % (2013–2022) |
| Utdelningar från ETF:en | 2008–2012 (4,00; 3,90; 3,44; 5,60; 1,64 kr), därefter inga |
| Indexbyte | Fonden följer nu OMXS30 ESG Responsible enligt Handelsbanken [S]. Datum ej fastställt |

**Pris- mot totalavkastning:** OMXS30 och OMXSPI är prisindex. Investerarens avkastning är bruttoindexets minus avgift och spårningsavvikelse. ETF:en delade ut fram till 2012 och skulle då ha gett ett kassaflöde under själva utdelningssäsongen.

**Fri lösning för D2 som inte prövats:** fondbolagets NAV-historik eller Nasdaqs egna dagsdata för ETF:en före 2016.

## Genomförbarhet vid in- och utträde
Inträde vid stängning dagen före betalningsdagen kräver en order i slutauktionen. Den är tillgänglig för ETF:er på Nasdaq Stockholm. Historiska spreadar i slutauktionen är inte mätta.
