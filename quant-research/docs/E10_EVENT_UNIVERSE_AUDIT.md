# E10: granskning av händelser

**E10-T1 faller på sitt krav om händelser: 79–89 kvalificerade, och cirka 100 med marginal för fel, mot gränsen 150. Bristen beror på den frysta definitionen, inte på sökningen.** Det finns fler avknoppningar via andra formulär, men de ligger utanför protokollet. Inga kurser har använts.

**Min tidigare gräns 147 var fel att kalla definitiv.** Se "Gränser".

## Svaret
| Fråga | Svar |
|---|---|
| Missar sökningen 10-12B-bolag? | **Nej.** SEC:s kvartalsindex är fullständigt per formulär |
| Missar klassningen riktiga fall? | **Ja, först.** Datum och dokument gav falska uteslutningar. Rättat, och varje bolag lästes igenom |
| Finns avknoppningar via andra vägar? | **Ja, minst 27.** Protokollet definierar händelser via 10-12B och utesluter 10-12G uttryckligen |
| Felar E10-T1 på riktigt? | **Ja, under sin frysta definition** |
| Är hypotesen om avknoppningar prövad? | **Nej.** Ingen avkastning är beräknad |

## Räkning, alla 238 bolag
| Kategori | Antal |
|---:|---|
| **79** | Bekräftade med två källor: SEC-handling plus noteringsdatum eller skattemyndighetens tabell |
| **2** | Bekräftade med en källa: Pinnacle Entertainment och Parkway. Noteringsraderna går inte att koppla |
| **8** | Oklara, se nedan |
| 18 | Utanför perioden, verifierat datum |
| 11 | Inte genomförda, eller utan egen notering |
| 24 | Ingen avknoppning, bara ny notering, omstrukturering eller skalbolag |
| 20 | Privatpersoner och dödsbon som lämnat in formuläret |
| 17 | Avvisade på text: ingen utdelning |
| 59 | Sista registrering före juli 2015, 16 av dem utan bevisat datum |

Skälet per bolag finns i [granskningsfilen](../config/edge_e10_event_review.toml). **Avslut och försäljning bygger delvis på mitt minne,** tillsammans med avsaknad av notering och 8-K. De är därför inte bekräftade på samma sätt.

### Oklara, 8
OncoCyte och AquaBounty (delposter), Diamond S (utdelning och fusion), Venator (börsintroduktion först), Gaia, Telemynd, CEN Biotech och American Capital Income.

## Gränser
| Mått | Antal | Grund |
|---|---:|---|
| Nedre | **79** | Två källor |
| Frusen övre | **89** | Bekräftade plus alla oklara |
| Övre med felmarginal | **cirka 100** | Plus 16 % felaktiga uteslutningar av 68 (se nedan) |
| Logiskt tak | 157 | **Räknar avbrutna affärer, skalbolag och fonder som giltiga.** Ingen rimlig uppskattning |
| **Gräns i protokollet** | **150** | |

För att nå 150 krävs att 61 av de 68 uteslutna utan datumbevis ändå kvalificerar. Blindprovet fann 0 av 17, vilket ger högst cirka 16 % med 95 % säkerhet. **Därför anser jag bristen avgjord,** även om enskilda bolag kan vara fel.

## Fel som rättades
| Fel | Följd | Rättelse |
|---|---|---|
| Sista versionen hade bara bilagor | LSC och GXO avvisades | Läser upp till fyra versioner |
| Ett 8-K flera år senare | HPE, Fortive och Corteva fick fel datum | 180 dagar efter registreringen |
| Datum i tidigare stycke | Manitowoc Foodservice 2015 i stället för 2016 | Manuell rättelse, CRA |
| Sluten fond nämnd i texten | CSW och Jackson avvisades | Fondregeln gäller inte tydliga avknoppningar |
| Inga 8-K-uppgifter | Organon och 56 andra utan datum | Fler formuleringar och informationsdokument |
| Börsförkortningar | Navient utan börs | Fler mönster |

**Sista registreringsdatumet** gav falska uteslutningar i datumfönstret och är därför bara ett hjälpmedel. Beslutet ligger nu per bolag.

## Andra vägar, utanför protokollet
Funna med SEC:s fulltextsökning och minnet. **Listan är inte fullständig:** tio fraser för 8-K, åtta för andra formulär, och två frågor för 2016 misslyckades.

| Väg | Exempel |
|---|---|
| 10-12G | Zedge, Rafael Holdings, Upjohn, Everett SpinCo, Seattle SpinCo, Rhino SpinCo, Ingersoll-Rand HoldCo |
| S-1 | Valvoline, Livent, Elanco, Arlo, Hamilton Beach Brands, Riviera Resources, Newmark |
| S-4 | CommerceHub, Liberty Expedia, Black Knight, Cannae, GCI Liberty, Liberty Latin America, Covetrus, Envista, IAC, Vimeo, ChampionX, Nutrition & Biosciences, PF2 SpinCo |

Flera av dem gick direkt upp i ett annat bolag och fick ingen egen notering. **Alla vägar sammantaget** ger högst 116, och kanske upp till cirka 140 med marginal. En oberoende artikel räknar 249 frivilliga avknoppningar 2007–2017, omkring 23 per år, vilket ger cirka 136 på sex år. **Även breddat är 150 alltså inte säkert. Det är en fråga för ett nytt experiment.**

## Korrigering mot behörighet
| Typ | Exempel | Tillåtet nu? |
|---|---|---|
| **Fel i upptäckten** | Datum, dokumentläsning, börsmönster | **Ja,** gjort, utan utfall |
| **Ändrad behörighet** | Räkna 10-12G, S-1, S-4 | **Nej,** skulle ändra protokollet |

## Oberoende granskning
En separat agent fick 40 slumpade fall, frö 20261105, med utdragen text och utan mina etiketter. [Resultat](../reports/e10_blind_review.json).

| Mina etiketter | Granskaren: kvalificerar | Kvalificerar inte | Oklart |
|---|---:|---:|---:|
| Bekräftad, 20 | **20** | 0 | 0 |
| Utesluten, 17 | 0 | **17** | 0 |
| Oklar, 3 | 2 | 0 | 1 |

**Begränsningar:** granskaren har samma modellursprung, och jag valde texten den såg. Den är oberoende av mina etiketter, inte av mitt urval. Granskaren fick inte kontrollera mot källan själv. Ingen människa har granskat.

## Spårbarhet
- Bevis, lokalt: `data/raw/E10GATE-20261104T152908/cache/audit/evidence.json`, sha256 `2366f324ae2633b8106a390e2f44b3ce2d8aee010eb038ae067a89a711e50bba`
- Skript: [e10_event_evidence.py](../audit/e10_event_evidence.py), räkning `edge-e10-events`
- Avvikelser kvar: ADT:s datum och dubbla `LYLTQ`-rader är oförklarade. Victoria's Secret är **förklarat:** symbolen byttes till `VSXY`
