# E8: tidslinjer för utförande

**Signalen går att se före ordern, men den starkaste laggen går inte att fånga, eftersom kursen du får redan innehåller handelsdagens avkastning.** En publicerad kurs är inte en kurs du kan handla till.

## Grundregeln
Dag T är den dag ordern utförs. Du lägger ordern före brytpunkten på T, och får NAV för T, som sätts efter brytpunkten.

| Avkastning | Vem äger den? |
|---|---|
| R(T−1), känd signal | Redan passerad |
| **R(T), handelsdagen** | **Finns i din ingångskurs. Du äger den inte** |
| R(T+1) och framåt | Din |

**Följd.** Signalen R(T−1) kan bara ge dig laggar från 2. Laggkoefficienten för dag 1, som är störst i kriser (0,252 i uppsatsen), går inte att använda. Har NAV för T−1 inte hunnit publiceras när ordern läggs är signalen R(T−2), och då börjar du från lagg 3. Se `first_capturable_lag` i [stale_nav.py](../src/quant_research/edge/stale_nav.py).

## Tidslinjer för de mest relevanta fonderna
Normal bankdag, order direkt hos fondbolaget. Via mäklare kan orderstoppet ligga tidigare. Det är inte kontrollerat.

### AMF Företagsobligationsfond
| Steg | Tid | Källa |
|---|---|---|
| Signal: NAV för T−1 | Värderad T−1 16:00. Publiceringstid ej angiven | V |
| Sista order | T 15:00. Köplikvid måste finnas på fondens konto före 15:00 | V |
| Bindande | Limit går inte. Återkallelse ej funnet. Köp via bankgiro kan ta upp till två bankdagar | V |
| NAV sätts | T cirka 16:00, alltid efter brytpunkten | V |
| Tillämpad kurs | NAV T | V |
| Likvid | Normalt T+1, upp till tre likviddagar om tillgångar måste säljas | V |

### Spiltan Räntefond Sverige och Högräntefond
| Steg | Tid | Källa |
|---|---|---|
| Signal: NAV för T−1 | Senast bankdagen efter fastställandet, alltså senast under T | V |
| Sista order | T 16:00. Köp kräver pengar på fondens konto | V |
| Bindande | Inlösen återkallas bara med medgivande | V |
| NAV sätts | Beräknas på dagen, tid ej angiven | V |
| Tillämpad kurs | NAV T | V |
| Likvid | "Snarast". Kan avvaktas om försäljning missgynnar övriga | V |

### Cliens FRN och Företagsobligationer
| Steg | Tid | Källa |
|---|---|---|
| Signal: NAV för T−1 | Senast påföljande bankdag | V |
| Sista order | T 15:00. Teckningslikvid på kontot före 15:00 | V |
| Bindande | Återkallelse bara med medgivande. Limit går inte | V |
| NAV sätts | Handelsdagen | V |
| Tillämpad kurs | NAV T | V |
| Likvid | Ej funnet | |

### Lannebo High Yield och Sustainable Corporate Bond
| Steg | Tid | Källa |
|---|---|---|
| Signal: NAV för T−1 | Senast bankdagen efter | V |
| Sista order | T 15:00 | V |
| Bindande | Återkallelse bara med medgivande | V |
| NAV sätts | Efter brytpunkten. **Justeras med högst 2 % respektive 1 % om nettoflödet passerar en icke offentlig tröskel** | V |
| Tillämpad kurs | Justerat NAV T. **Du vet inte vid ordern om justering sker** | V |
| Likvid | Ej funnet | |

### Carnegie Corporate Bond, redovisas men är blockerad av villkor
| Steg | Tid | Källa |
|---|---|---|
| Sista order | T 15:30 Luxemburg | V |
| Tillämpad kurs | NAV T, partiell swing, grind 10 % | V |
| Likvid | T+3 | V |
| Regel | Market timing inte tillåtet, order kan avvisas | V |

## Publiceringsrisken
"Senast bankdagen efter" lämnar öppet om kursen hinner komma före 15:00. Ett stickprov i E3 från Pensionsmyndigheten visade publicering både 14:30–21:00 samma dag och 08:00–11:00 nästa dag [V]. Historiska tidsstämplar finns inte fritt. Ett test måste därför anta den sämre tidpunkten om inget annat kan visas. **Dagens rutin säger inte hur det var 2018.**

## Regler som prövats
| Regel | Bedömning | Skäl |
|---|---|---|
| Använd NAV T för att handla till NAV T | **Avvisad** | Information efter brytpunkten |
| Se R(T−1), räkna med R(T) | **Avvisad** | R(T) ligger i ingångskursen |
| Se R(T−1), order T, äg från R(T+1) | **Utförbar i princip** | Faller ekonomiskt, se nedan |
| Se marknadsrörelser under T, order före brytpunkten | **Blockerad** | Ingen SEK-kredit-ETF hittad. Ingen fri historik med tidsstämpel. Och det är just det CSSF och FI kallar arbitrage |
| Sälj vid stress, köp tillbaka senare | **Avvisad** | Störst skada på andra, träffas av swing och stängning |
| Sätt order precis före brytpunkten för att minska glappet | **Ändrar inget** | Kursen är fortfarande okänd, och signalen ligger kvar i T−1 |

Ingen regel har utformats för att ta sig runt brytpunkt, swing eller stängning.

## Vad det ger i kronor
**Exempel på 100 000 kr. Inte ett test.** Koefficienter ur EUR-uppsatsen. Bärkraft 3–5 % [A]. Kontantränta 0 [A].

| Läge | Ett dagsfall | Undvikt fall | Förlorad bärkraft | Swing | Resultat |
|---|---:|---:|---:|---:|---:|
| Normal dag, dag 2–5 (0,197) | 0,3 % | 59 kr | 48–79 kr | 0 | **+11 till −20 kr** |
| Oro, dag 2–3 (0,169) | 1,0 % | 169 kr | 24–40 kr | 0 | **+129 till +145 kr** |
| Oro med 0,5 % swing | 1,0 % | 169 kr | 24–40 kr | 500 kr | **−355 till −371 kr** |
| Oro med fonden stängd | 1,0 % | 0 | | | **Ingen affär** |

Den enda lönsamma raden kräver en dag då fondens kurs faller minst 1 %, fonden är öppen och ingen swing sker. Då går också andra ut, och flödena gör swing troligare.

## Brytpunkt för signalen
Vilket dagsfall krävs för att det ska löna sig att lämna fonden? Från [edge_e8_economics.md](../reports/edge_e8_economics.md):

| Koefficienter | NAV känd | Fångas | Dagar ute | Utan swing | Swing 0,5 % | Swing 1 % |
|---|---:|---:|---:|---:|---:|---:|
| Alla dagar | T−1 | 0,197 | 4 | 0,24–0,40 % | 2,78–2,94 % | 5,32–5,48 % |
| Alla dagar, IG | T−1 | 0,209 | 4 | 0,23–0,38 % | 2,62–2,77 % | 5,01–5,16 % |
| Alla dagar, HY | T−1 | 0,184 | 4 | 0,26–0,43 % | 2,98–3,15 % | 5,69–5,87 % |
| Lugna dagar | T−1 | 0,111 | 2 | 0,21–0,36 % | 4,72–4,86 % | 9,22–9,37 % |
| Orolig dag | T−1 | 0,169 | 2 | 0,14–0,24 % | 3,10–3,19 % | 6,06–6,15 % |
| Alla dagar | T−2 | 0,078 | 3 | 0,46–0,76 % | 6,87–7,17 % | 13,28–13,58 % |

**Känslighet: om svenska fonder är mer inaktuella.** Med hela 0,5 i fångad koefficient, fyra dagar ute: 0,10–0,16 % utan swing och 1,10–1,16 % med 0,5 % swing. Svagheten beror alltså mest på swing, och kvarstår om koefficienten är mer än dubbelt så stor. Utan swing i fonden blir tröskeln låg, men då kvarstår stängning, villkor och skadan på andra sparare.
