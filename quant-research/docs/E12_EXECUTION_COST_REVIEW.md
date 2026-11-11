# E12: handelskostnad

**Med IBKR sjunker E12:s årskostnad från 4,8–8,4 % till cirka 3,1–3,9 % av kapitalet, med ett spann på 1,9–5,6 %.** De officiella avgifterna faller från cirka 3,9 % till 0,5–1,5 %. Det som återstår är till största delen antagna spreadar, och dem kan bara riktiga kurser avgöra. Hos Nordnet eller Avanza blir kostnaden 6,3 %, med ett spann på 5,4–8,0 %. Den tidigare skattningen stämmer alltså för dem. Inga avkastningar är lästa.

Märkning: **[V]** läst i officiell källa i dag, **[S]** andrahand eller sökresultat från officiell sida, **[A]** antagande. Fastslaget i förväg i [edge_e12_review.toml](../config/edge_e12_review.toml) (`80a95d8`).

## Handelsfrekvens från den verkliga signallistan
Först in vid ledig plats, 91 kalenderdagar per innehav, användbara signaler 2006–2022. Hela åren 2007–2021.

| | 50 000 kr | 100 000 kr |
|---|---:|---:|
| Platser och belopp | 8 × 6 250 kr | 10 × 10 000 kr |
| **Hela affärer (köp och sälj) per år** | **32** | **40** |
| Per plats och år | 4,0 | 4,0 |
| Omsättning i en riktning, köp delat med kapital | 4,0 gånger per år | 4,0 |
| Investerad andel | cirka 100 % | cirka 100 % |

**Omsättning och hela affärer är olika storheter.** Omsättningen är 4 gånger kapitalet per år, men det motsvarar 32 eller 40 separata affärer, med en minimiavgift per order. Platserna är nästan alltid fulla, eftersom signalerna räcker. Ingen order blev omöjlig: priset understeg alltid positionsbeloppet.

## Officiella avgifter
| Post | Värde | Källa |
|---|---|---|
| IBKR Fixed | 0,005 dollar per aktie, minst 1 dollar, högst 1 % av ordervärdet | [S] IBKR:s prissida via sökning. Sidan nekade direkt läsning |
| IBKR Tiered | 0,0035 dollar per aktie, minst 0,35 dollar, plus börs- och clearingavgift, här 0,0032 dollar per aktie | [S] för avgiften, [A] för tillägget |
| IBKR växling | 0,2 baspunkter, minst 2 dollar. Automatisk växling vid affär: upp till 0,03 % i kurspåslag | [S] |
| SEC-avgift vid försäljning | 20,60 dollar per miljon, från 4 april 2026 | [V] SEC och FINRA |
| FINRA TAF vid försäljning | 0,000195 dollar per aktie, högst 9,79 dollar. **Pausad oktober–december 2026** | [S] FINRA |
| Nordnet, utanför Norden | Mini 0,25 %, minst 9 kr upp till 15 600 kr | [V] prislistan |
| Avanza, USA | Mini 0,25 %, minst 1 dollar | [S] |
| Växling hos Nordnet och Avanza | 0,25 % per riktning | [S]. Avanzas uppgifter är motstridiga, eftersom manuell växling kan vara billigare |

## Antagna handelskostnader
Halva spreaden per storleksgrupp, viktad med fördelningen i E12-G2:s urval, plus 0,05 % slippage [A].

| Fritt flytande värde | Andel | Halv spread [A] |
|---|---:|---:|
| Minst 700 miljoner dollar | 39 % | 0,05 % |
| 75–700 miljoner | 33 % | 0,20 % |
| Under 75 miljoner, plus 0,10 % för delfyllnad | 18 % | 0,60 % |
| Okänt | 11 % | 0,30 % |

Det ger 0,29 % per order, eller **2,3 % av kapitalet per år** vid 4 omsättningar. Lågt och högt scenario använder hälften respektive dubbla spreaden: 1,4 % och 4,1 %. **Detta är den största och mest osäkra posten.**

## Årskostnad som andel av kapitalet
Centralt scenario, 10 kronor per dollar.

| Mäklare och växling | 50 000 kr | 100 000 kr | Varav officiellt |
|---|---:|---:|---:|
| IBKR Fixed, automatisk växling vid varje affär | **3,9 %** | **3,4 %** | 1,5 / 1,1 % |
| IBKR Fixed, dollar hålls kvar och växlas en gång per år | 3,7 % | 3,2 % | 1,4 / 0,9 % |
| IBKR Tiered, automatisk växling | 3,2 % | 3,1 % | 0,9 / 0,7 % |
| IBKR Tiered, en växling | 3,0 % | 2,8 % | 0,6 / 0,5 % |
| **IBKR Fixed, manuell växling per affär (fälla)** | 6,2 % | 4,7 % | 3,9 / 2,4 % |
| Nordnet eller Avanza, växling vid varje affär | **6,3 %** | **6,3 %** | 3,9 / 4,0 % |
| Nordnet eller Avanza, dollar hålls kvar | 4,3 % | 4,3 % | 2,0 / 2,0 % |

- **Lågt till högt utförande** flyttar varje rad med −0,9 till +1,8 procentenheter. För IBKR Fixed vid 50 000 kronor blir spannet 3,0–5,6 %.
- **Växelkursen** spelar liten roll. Mellan 9 och 11 kronor per dollar flyttas IBKR-raderna med 0,1–0,3 procentenheter.
- **Manuell växling för varje affär hos IBKR är en fälla,** eftersom minimiavgiften på 2 dollar blir 0,3 % av en order på 625 dollar.

## Ändras E12:s kostnad på 4,8–8,4 %?
**Ja, väsentligt med IBKR, och nej med Nordnet eller Avanza.** IBKR halverar ungefär den totala kostnaden. Det beror på att växling i procent och courtage i procent ersätts av en avgift per order som blir liten. Kostnadshindret för E12 blir då cirka 3–4 % per år i stället för 5–8 %. **Det skärper kravet på testet:** ett informativt nej måste nu kunna utesluta effekter ned till cirka 3–4 %, inte bara 5 %.

## Konton och begränsningar
| Fråga | Svar |
|---|---|
| ISK hos IBKR | **Finns sedan september 2025** för den som är skattskyldig i Sverige och har personnummer. Det gäller utländska aktier och fonder, men inte onoterade värdepapper [S, IBKR:s pressmeddelande och ISK-sida] |
| Licensfråga | En svensk jämförelsesajt hävdar att bara FI-licensierade mäklare får erbjuda ISK. Det går emot IBKR:s egen lansering och är **ej utrett** |
| Kan dollar hållas inom ISK hos IBKR? | **Ej verifierat.** Jag har därför räknat med automatisk växling vid varje affär som huvudfall |
| OTC i ISK | Utanför E12:s universum. Nordnet erbjuder bara en begränsad OTC-lista |
| Amerikanska ETF:er | Stoppas för privatpersoner i EU av PRIIPs. Det gäller inte aktier |
| Prissidan hos IBKR | **Nekade direkt läsning (403).** Uppgifterna kommer från sökresultat ur IBKR:s egna sidor. Jag kringgick inte spärren |

## Spårbarhet
- [Kostnadsrapport](../reports/e12_cost_review.json), körning `edge-e12-cost-review`
- Källor: [IBKR aktier](https://www.interactivebrokers.com/en/pricing/commissions-stocks.php), [IBKR valuta](https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php), [IBKR ISK, press](https://interactivebrokers.ie/en/general/about/mediaRelations/10-6-25.php), [SEC avgift 2026](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2), [FINRA TAF](https://www.finra.org/rules-guidance/guidance/trading-activity-fee), [Nordnet prislista](https://www.nordnet.se/se/kundservice/prislista), [Avanza utland](https://www.avanza.se/konton-lan-prislista/prislista/handel-utland.html)
