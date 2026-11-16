# E18-F1: snabb ekonomisk genomförbarhet för teckningsrätter

**2026-11-17. Utforskande, ingen bekräftelse.** E18-G0:s frysta resultat (DATA-BLOCKED), dess urval och tidigare beslut står kvar oförändrade. Inget är köpt, inga order är lagda och ingen bevakning pågår. **Utslag: urvalet gick inte att samla in med auktoriserade källor, så undersökningen stoppades enligt uppdraget.** Inga rabatter är beräknade.

**Märkning.** [V] läst i källan. [S] sökreferat. [M] mätt här. [A] mitt antagande.

## Fas 1: laglig åtkomst
| Källa | Vad den ger | Automatiserad åtkomst tillåten? |
|---|---|---|
| api.nasdaq.com (prisadressen bakom nasdaq.com) | Pågående rätter, aktier och BTA med köp- och säljkurs vid stängning, volym och avslut, men inget orderdjup [M, G0] | **Nej.** robots.txt: `User-agent: * Disallow: /` [V]. Inget dokumenterat API |
| www.nasdaq.com | Samma data, renderad i webbläsaren från adressen ovan | Bara för människor. Sidan begär `Crawl-delay: 30` [V], och datan hämtas från den förbjudna adressen |
| Nordnet | Orderbok och kurser för kunder | **Nej.** "under inga omständigheter tillåtet att skrapa" och ingen automatisk insamling utan skriftligt avtal [V] |
| Avanza | Orderbok och kurser för kunder | **Nej utan tillstånd.** Material får inte användas utan skriftligt tillstånd utöver det som tjänsten kräver [S]. robots.txt förbjuder inget, men det är inget tillstånd |
| Emittenternas pressmeddelanden (MFN, Cision, egen IR) | Villkor, kvot, teckningstid och utfall | Ja, vanlig läsning av offentliga meddelanden |
| Nasdaqs börsmeddelanden | ISIN, kortnamn, orderboks-ID och handelsdagar | Läsbara som webbsidor. Arkivets JSON-adress är också odokumenterad och användes inte i F1 |
| Betalda källor (HistoricalView, Infront, Millistream) | Historik och realtid | Inte prövat. Inga köp |

**Följder:**
- **E18-G0 hämtade från api.nasdaq.com trots robots.txt.** Jag kontrollerade inte filen före G0. Uppgifterna ligger bara lokalt i `data/raw/E18/` och `data/raw/NEXTCAND/` (gitignorerade) och har inte spridits. G0:s utslag DATA-BLOCKED står kvar. Spreadsiffrorna från ORX TR och BRIGHT TR som nämns nedan kommer därifrån och används bara som bakgrund.
- **Ingen auktoriserad automatisk källa för samtidiga köp- och säljkurser finns.** Det som återstår är manuell observation för personligt bruk, inloggad hos den egna mäklaren (se procedur nedan).

## Fas 2: tillgängliga emissioner just nu
Nasdaq Stockholms börsmeddelanden, sparade 2026-11-16 [M]:
| Emission | Typ | Handel i rätten | Med i F1 |
|---|---|---|---|
| Orexo (ORX TR) | Vanliga teckningsrätter, Main Market | 12–23 nov | Ja |
| Xspray (XSPRAY TR) | Vanliga teckningsrätter, Main Market | 17–26 nov | Ja |
| Immunovia, Nanologica | Uniträtter | — | Nej, uniträtter ingår i optioner |
| BrightBid | Vanliga, First North | slutade 13 nov | Nej, förfallen |

**Två emissioner, inte 10–15.** En ny källa för listan behövs inte. Med 70–100 vanliga emissioner per år [M, 2023–2025] tar ett urval på 10–15 cirka 6–10 veckor att samla.

**Villkor ur offentliga källor:**
- **Orexo [S]:**
  - teckningskurs 0,80 kr
  - 9 rätter per aktie på avstämningsdagen 10 november, och en rätt ger en ny aktie
  - teckningstid 12–26 november
  - cirka 253 Mkr, varav 69,2 % täcks av teckningsåtaganden och garantier
  - **Paritet per rätt:** *S − 0,80*, där *S* är aktiekursen.
  - Teoretisk kurs efter emissionen, räknad på stängningen 4,205 kr den 2 november: (4,205 + 9 × 0,80) / 10 ≈ 1,14 kr. Det ger cirka 0,34 kr per rätt vid den kursen.
  - Rätten noterades till 0,0035–0,0142 kr den 12–16 november [M, G0]. Det stämmer bara om aktien handlades nära 0,80 kr. **Detta går inte att kontrollera utan en tillåten källa för aktiekursen samma tid, och ingen rabatt räknas.**
- **Xspray:** cirka 135 Mkr och teckning till cirka 29 november, enligt ett sökreferat utan årtal. **Teckningskurs och kvot är inte bekräftade** [S].

**Fälten som inte kunde observeras:**
- bästa säljkurs i rätten
- bästa köpkurs i aktien
- volym på dessa nivåer
- omsättning i dag
- förvaltarens sista anmälningsdag
- om BTA:n handlas

Dessa fält får inte gissas, så **ingen indikativ rabatt är beräknad.**

## Fas 3: ekonomisk spärr, utifrån det som är belagt
| Fråga | Belagt | Antagande | Bedömning |
|---|---|---|---|
| 1. Överlever rabatten kostnaderna? | Rätter med öreskurs hade 13–29 % spread [M, G0, källa enligt ovan]. Vid en kurs på 0,004 kr är ett prissteg (0,0005) 12,5 % | Courtage cirka 0,25 % och minst 1 kr [A] | **Oavgjort.** Rabatten måste överstiga en spread på 10–30 % för öresrätter. För rätter med kronkurs är spreaden okänd |
| 2. Betalar den aktierisken? | Kapitalet är bundet från köp av rätten tills BTA:n eller aktien kan säljas. BTA:er för ORX och BRIGHT hade inga avslut [M, G0] | Omvandlingen tar 2–6 veckor [A] | **Nej, inte belagt.** Aktierisken i en kapitalsvag emittent under några veckor kan vara större än varje rimlig rabatt |
| 3. Går det med 5 000–10 000 kr? | Rätten omsatte 42 000–142 000 kr per dag [M, G0] | — | **Troligen ja för rätten.** Försäljningen är osäker, eftersom BTA:n kan vara tom |
| 4. Händer det tillräckligt ofta? | 15–30 per år på Main Market och 40–70 på First North [M] | Cirka hälften har tillräcklig likviditet [A] | **Smalt.** Med en position på 10 000 kr och 50 tillfällen per år blir en nettomarginal på 5 % cirka 25 000 kr per år, **om** marginalen finns. Kapaciteten är liten |
| 5. Skiljer det sig från att köpa aktien? | Att köpa rätter och teckna ger samma aktierisk som att köpa aktien, plus bundet kapital och risk att missa en sista dag | — | **Bara rabatten skiljer.** Utan belagd rabatt är det sämre än att köpa aktien |

**Sammantaget:** inga belagda observationer visar att en rabatt finns. De strukturella kostnader som är belagda (minsta prissteg, BTA utan handel, bundet kapital) talar emot.

## Manuell observation för personligt bruk (om du vill göra B själv)
Varje observation görs inloggad hos din egen mäklare med realtidskurser. Klockslaget noteras på sekunden och ingenting automatiseras.
1. **Under rättens sista tre handelsdagar,** kl. 10:00, 13:00 och 17:20, före stängningsauktionen:
   - rättens bästa sälj- och köpkurs och volymen på bästa nivå
   - aktiens bästa sälj- och köpkurs och volymen på bästa nivå
   - om kurserna är realtid eller fördröjda
   - dagens omsättning
2. **Ur emittentens pressmeddelande:**
   - teckningskurs *K*
   - rätter per ny aktie *m*
   - teckningstidens slut
   - förvaltarens sista dag, ur mäklarens meddelande om bolagshändelsen
3. **Rabatten räknas bara när båda kurserna noteras inom samma minut:** *d = ((S_bid − K)/m − R_ask) / ((S_bid − K)/m)*. Notera det som en observation, inte en vinst.
4. **BTA:n:** om den har handlats före teckningstidens slut, och vilket datum omvandlingen till aktie är aviserad.
5. **Mall:** `datum;tid;emission;R_bid;R_ask;R_vol_ask;S_bid;S_ask;S_vol_bid;K;m;realtid(j/n);BTA_handlad(j/n);förvaltarens_sista_dag`

Med 10–15 emissioner ger det en grov bild av om rabatterna mot säljkurs alls överstiger spreaden. Det är ingen statistisk prövning.
