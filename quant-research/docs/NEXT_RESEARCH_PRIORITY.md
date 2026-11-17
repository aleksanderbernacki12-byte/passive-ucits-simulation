# Nästa forskningsriktning efter E9

**Uppdatering 2026-11-17, Sharadar:** villkorat GO för Prices med full historik, 39 dollar för en månad. Spärrarna E12-G3, E14-G1 och E15-G1 är förregistrerade. Se [SHARADAR_PURCHASE_READINESS.md](SHARADAR_PURCHASE_READINESS.md).

**Uppdatering 2026-11-17, datastrategi:** E18 stängd. Rekommendation A i [DATA_STRATEGY_REVIEW.md](DATA_STRATEGY_REVIEW.md): överväg en månad Sharadar (cirka 69 dollar) för frysta styrkespärrar i E12, E14 och E15. Inget köpt.

**Uppdatering 2026-11-17:** E18-G0 gav DATA-BLOCKED och E18-F1 stoppades utan auktoriserad kurskälla; E18 är lågprioriterad ([E18_NEXT_DECISION.md](E18_NEXT_DECISION.md)). Se [E18_G0_RESEARCH_DECISION.md](E18_G0_RESEARCH_DECISION.md). Listan har nu ingen kandidat som kan prövas gratis. Den förmåga som skulle vidga urvalet mest är fortfarande överlevnadsfri nordisk prisdata med förfallna instrument.

**Rekommendation 2026-11-16: E18, rabatt i teckningsrätter i svenska företrädesemissioner. Första steget är datakontrollen E18-G0, gratis, högst en dag och utan avkastning.** Hela granskningen finns i [NEXT_EDGE_CANDIDATE_REVIEW.md](NEXT_EDGE_CANDIDATE_REVIEW.md). Inga sannolikheter för framgång anges.

| Kandidat | Utfall |
|---|---|
| A. Underreaktion på Nasdaq Nordic-meddelanden | Avvisad: riktning kräver textklassning, och kurser för avnoterade saknas |
| B. Indexändringar (OMXS30) | Avvisad: data gratis men cirka 7 + 7 händelser 2009–2022, och effekten avtar. R4 kvarstår |
| C. Teckningsrätter, registrerad som **E18** | Vald villkorat: tvingad försäljning före känt slutdatum, objektiva händelser, 265 på Main Market 2009–2022. **Pris för förfallna rätter är inte bekräftat** |

**Före G0 krävs ditt beslut:** godkänn hämtning från Nasdaqs publika prisadress för förfallna orderböcker, eller kontrollera en förfallen rätt manuellt på nasdaq.com. Om G0 faller saknar listan en stark kandidat. Nästa steg blir då att skaffa en överlevnadsfri nordisk prisdatabas, inte att starta ett nytt experiment.

---

# Tidigare: nästa forskningsriktning efter E17

**Rekommendation: E9, kurstryck från återinvesterade utdelningar under den svenska utdelningssäsongen, prövad på ett brett svenskt index. Första steget är en gratis datakontroll, E9-G1, som inte läser någon avkastning på signaldagar.** Ingenting är startat, köpt eller testat. Inga sannolikheter för framgång anges. Skriven 2026-11-15 efter att E17-D3 blev NO-GO. Den förra rekommendationen (E17, 2026-11-11) står kvar längst ned.

**Märkning.** [V] läst i källan. [S] sökreferat eller sammanfattning, inte fulltext. [M] mätt i det här projektet. [A] mitt antagande.

## Vad tidigare försök lärde oss
Det bindande hindret i nästan varje hypotes om enskilda aktier är inte signalen utan **kurserna med försvunna bolag**. Utan köp täcks försvunna amerikanska bolag till 73–84 % mot 97–98 % för de kvarvarande [M, E12_PRICE_DATA_FEASIBILITY.md]. E4, E5, E12, E13 och E15 stannar där. E17 föll på en annan sak: **en händelse som måste klassas ur text** gick inte att återskapa punkt-i-tid med fasta regler [M, E17-D3]. Nästa kandidat bör alltså
1. handlas i ett instrument som inte försvinner,
2. ha en signal som är ett tal med känt datum, inte en tolkning av text,
3. vara känd i förväg, så att tidpunkten inte kan bli fel åt det farliga hållet.

## De tre mekanismerna
### A. Kursdrift efter resultat (PEAD)
| Fråga | Svar |
|---|---|
| Vem skapar felprissättningen | Investerare som underreagerar på resultatnyheter, särskilt i små och lite bevakade bolag |
| Varför den kan bestå | Kostnad och kapacitet i mikrobolag; drift utan risk att handla stort |
| Vem konkurrerar | Kvantfonder, sedan 2000-talet med maskinläsning av rapporter inom sekunder |
| Offentlig information | XBRL-filer med mottagningstid per minut [M]. Analytikerförväntningar (I/B/E/S) är inte fria |
| Tidigaste inträde | Öppningen efter publiceringen. **Den första reaktionen går förlorad,** och frågan är bara om något återstår efter den |
| Historisk data | Signal gratis från SEC. **Kurser för försvunna bolag saknas utan köp** [M] |
| Frekvens | Cirka 20 000 rapporter per år i USA [A] |
| Kostnader | Mikrobolag: spread, courtage, valutaväxling i ISK, många rundor |
| Styrka | Antalet hjälper inte mot gemensam risk; kalendertid 2016–2022 ger liknande gränser som E12, 3,6–7,6 % per år [M] |
| Look-ahead och urval | Omräknade siffror i senare XBRL, saknade försvunna bolag, CIK utan symbol [M] |
| Evidens | Martineau 2022: drift borta i bolag utom mikrobolag sedan cirka 2006, och analytikeröverraskningar förutsäger inget efter dagen sedan 2006 [S]. Dickerson, Julliard och Mueller 2025 hävdar att drift lever som faktor; Subrahmanyam 2025 menar att skillnaden främst följer av testupplägget [S] |
| Netto meningsfull? | Bara om drift finns kvar i mikrobolag efter dag 1, där kostnaden är högst. Osannolikt för den här kapitalstorleken, men inte bevisat |

**Signaltyperna är inte utbytbara.** Analytikeröverraskning (SUE mot konsensus) kräver betald punkt-i-tid-konsensus. Redovisningsöverraskning (säsongsslumpvandring på XBRL) är gratis men svagare och mer brusig. Kursreaktionsbaserad överraskning (avkastning kring publiceringen) använder själva första reaktionen, och då är frågan om fortsättning, inte reaktion. Martineaus negativa resultat gäller främst analytikermåttet. Inget av de tre går att pröva här utan kurser för försvunna bolag.

**Minsta test som kan avfärda A:** redan gjort. Kurstäckningen för försvunna bolag föll i E12 [M]. Utan köp är A blockerad.

### B. Tvingade eller förutsägbara flöden: återinvesterade utdelningar (E9)
| Fråga | Svar |
|---|---|
| Vem skapar felprissättningen | Mottagare av utdelningar, särskilt fonder och indexförvaltare, som återinvesterar kontanterna på kända dagar. Flödet är oinformerat |
| Varför den kan bestå | Aggregerad efterfrågan på hela marknaden kan inte arbitreras bort av en part utan marknadsrisk. Hartzmark och Solomon finner en prismultiplikator på cirka 1,9 på marknadsnivå [S, AER 2025] |
| Vem konkurrerar | Kortsiktiga makroaktörer och terminshandlare. Effekten är publicerad 2022–2025, så den kan försvagas |
| Offentlig information | Utdelningsförslag i bokslutet, beslut på stämman och avstämningsdag veckor i förväg. Betalningsdagen följer Euroclears praxis efter avstämningsdagen [A, ska verifieras] |
| Tidigaste inträde | Stängningen före betalningsdagen, efter stämmobeslutet. Signalen är känd långt innan, så tidpunkten kan inte bli tidig |
| Historisk data | Breda svenska index och indexfonder försvinner inte. XACT OMXS30 har daglig kurs från 2007-01-29 och OMXS30 från 2008-11-20 hos Yahoo [M]. Bruttoindex finns inte där [M]. Utdelningar per aktie finns för 78 svenska aktier från E1, med kända fel som rättades [M] |
| Frekvens | En säsong per år, främst april–maj [A]; några få affärer per år |
| Kostnader | Courtage och spread i en indexfond eller ETF; låga i förhållande till andra kandidater |
| Styrka | **Den stora begränsningen.** Dagarna klumpar sig i en säsong per år, så de effektiva observationerna är närmare antalet år än antalet dagar |
| Look-ahead och urval | Utdelningar som drogs tillbaka (bankerna 2020) får inte tas från de faktiska utbetalningarna [A]. Försvunna bolags utdelningar saknas i Yahoo, men de är små i aggregatet [A, ska mätas] |
| Evidens | Gäller i genomsnitt i 58 länder, starkare när återinvesteringen är hög och likviditeten låg [S]. Inget tecken på återgång under månaden efter, enligt arbetspappret från 2022 [S]. En nordisk uppsats om utdelningsmånadspremien finner återgång efter betalningen [S]. Om Sverige ingår i de 58 är inte kontrollerat |
| Netto meningsfull? | **Begränsat.** Det är tidsstyrning av marknadsexponering några veckor per år. Även om effekten finns blir vinsten för 50 000–100 000 kr sannolikt några tusen kronor per år i bästa fall [A]. Värdet ligger i att frågan kan avgöras billigt och rent |

**Index-effekter (R4)** är det andra tydliga tvingade flödet. Det är avvisat på dokumenterad försvagning [S, Greenwood och Sammon] och saknade historiska indexlistor, och tas inte upp igen.

### C. Segmenterad marknad och långsam informationsspridning: svenska insynsköp (E4)
| Fråga | Svar |
|---|---|
| Vem skapar felprissättningen | Marknaden underreagerar på insiders köp i små bolag med lite bevakning |
| Varför den kan bestå | Små svenska bolag är för små för stora fonder. **Små kapital är här en fördel** |
| Vem konkurrerar | Privata investerare och tjänster som bevakar FI:s register |
| Offentlig information | FI:s insynsregister med publiceringstid per sekund [V, E4] |
| Tidigaste inträde | Nästa öppning efter publiceringen |
| Historisk data | **FI:s export stoppar vid 1 000 av 169 571 rader;** mejl till FI är skrivet men inte skickat. **Kurser för avnoterade svenska bolag saknas utan köp** (FinBas kräver anknytning till ett lärosäte) [M] |
| Frekvens | Hundratals kluster per år [A] |
| Kostnader | Spread i småbolag är det största; courtage i ISK |
| Styrka | Rimlig i antal, men samma gemensamma risk som E12 |
| Look-ahead och urval | Rättelser och borttagna personer i registret; avnoterade bolag |
| Evidens | Ny analys finner ingen avkastning efter 2017 [S, E4]. Amerikansk motsvarighet: främst dag 1 [S, E12] |
| Netto meningsfull? | Möjligen, om drift finns efter dag 1 i småbolag. Spreaden avgör |

**Minsta test som kan avfärda C:** kräver två leveranser, FI:s register och svenska avnoterade kurser, som inte finns gratis. Blockerad.

## Jämförelse
| Dimension | A. PEAD | B. E9 utdelningsflöden | C. E4 insynsköp |
|---|---|---|---|
| Ekonomisk attraktivitet | Låg för den här kapitalstorleken: kvarvarande drift finns i dyra mikrobolag | **Låg till måttlig:** få affärer, liten vinst i kronor | Måttlig: små kapital passar småbolag |
| Datatillgång utan köp | Signal ja, kurser **nej** [M] | **Index ja** [M]; utdelningsschema ska byggas och kontrolleras | Register **nej**, kurser **nej** |
| Statistisk prövbarhet | Gemensam risk; omstridd evidens | **Svag punkt:** en säsong per år | Rimlig i antal |
| Genomförbarhet | Valuta, courtage, många rundor | **God:** svensk indexfond eller ETF i ISK | Spread i småbolag |
| Forskningsinsats till svar | Stor | **Liten** [A] | Stor |
| Kostnad för ett avgörande svar | Köp av kursdata | **0 kr** för G1 | Köp eller anknytning |
| Risk att upprepa E17 | Måttlig | **Liten:** ingen textklassning, belopp med datum | Måttlig: registerrättelser |

**Slutsats:** B är den enda kandidaten där ett avgörande svar går att nå utan köp, utan textklassning och utan överlevarbias i instrumentet. Dess svaghet är ekonomisk storlek och statistisk styrka, och båda prövas **innan** någon avkastning läses. A och C är bättre ekonomiska idéer men är blockerade på samma kurshinder som tidigare.

## Rekommenderat experiment: E9
| Punkt | Innehåll |
|---|---|
| Falsifierbar hypotes | På handelsdagar då de i förväg kända kontantutdelningarna till ägare av svenska börsaktier är bland årets största, ger ett brett svenskt index högre avkastning än andra dagar. Skillnaden ska vara större än kostnaden för en runda i ett ISK-instrument, fördelad över de dagar en runda täcker |
| Mekanism | Oinformerad återinvestering av kända kontantflöden, som ger kurstryck när likviditeten inte räcker |
| Minsta datamängd | Daglig kurs för ett brett svenskt index eller en indexfond 2008–2022; schema per dag för utdelningar som beslutats (avstämningsdag, belopp per aktie och antal aktier, eller bruttoindex minus prisindex); betalningsfördröjning efter avstämningsdag |
| Tidigaste försvarbara handelstid | Stängningen dagen före betalningsdagen, och bara för utdelningar som beslutats på stämman före inträdet |
| Utvecklings- och prövningsperiod | 2008–2015 för utveckling, 2016–2022 för prövning. **Från 2023 är det låsta slutprovet** och används inte |

### Första gratiskontrollen, E9-G1 (läser ingen avkastning)
Låses i Git innan någon data hämtas. Ingen avkastning på signaldagar räknas eller visas.

| # | Kontroll | Gräns |
|---|---|---|
| D1 | Indexserie: fri daglig kurs för OMXS30 eller ett bredare svenskt index, eller en ISK-handlad indexfond, 2008–2022 | ≥ 99 % av handelsdagarna |
| D2 | Utdelningsschema: aggregerat utdelningsbelopp per dag från gratiskällor (helst bruttoindex minus prisindex; annars aktie för aktie med E1:s rättningar och antal aktier) | För 30 slumpade ex-dagar avviker beloppet högst 10 % från bolagens egna pressmeddelanden i minst 27 |
| D3 | Betalningsfördröjning: Euroclears regel för betalningsdag efter avstämningsdag | Rätt i minst 38 av 40 slumpade utdelningar (stratifierade per år) enligt bolagens pressmeddelanden |
| D4 | Beslutade mot utbetalda utdelningar | Indragna eller ändrade utdelningar (till exempel 2020) identifieras; avvikelsen mellan beslutat och utbetalt aggregat ska vara under 5 % per år, annars krävs schemat i beslutad form |
| D5 | Täckning: bolag som fanns men har avnoterats | Andelen av årets utdelningsbelopp som saknas, uppskattad från indexvikter, under 5 % per år |
| P1 | Styrka: årsklustrad standardavvikelse från indexets dagliga avkastning **utanför säsongen** (juli–februari), och antalet förregistrerade signaldagar | Minsta upptäckbara överavkastning per signaldag (80 % styrka, t 2,0) under den nivå där en runda i ISK-instrumentet går jämnt ut |
| K1 | Kostnad: courtage och spread för det valda instrumentet, eller fondens villkor för täta köp och försäljningar | Belagt från mäklarens och fondens villkor, inte antaget |

**Ytterligare arbete motiveras om** D1–D5, P1 och K1 klaras. Då förregistreras E9-T1: ett enda test av överavkastningen på signaldagar 2016–2022, med fasta definitioner från 2008–2015.

**Omedelbart avvisande om:**
- **P1 faller.** Då kan effekten inte skiljas från brus vid en storlek som lönar sig, och E9 avvisas som oprövbar för den här investeraren innan någon avkastning läses.
- **D2, D3 eller D4 faller utan en gratis lösning.** Då är E9 `data_blocked`.
- **K1 visar att fonden förbjuder täta byten och att ETF:ens kostnad ligger över P1:s nivå.**

**Insats:** cirka 10–20 timmar för G1 [A], 0 kronor. Inget köp av data.

## Det som inte ändras
- E17 är `rejected` på metod, inte på ekonomi (se registret, `rejection_basis`). Ingen D4, ingen handgranskning, inget köp.
- E12 förblir `low_priority`, E4 och E5 `data_blocked`, E15 en idé.
- Tiingo-nyckeln är fortfarande inte bytt. E9-G1 behöver den inte.

## Källor
[Hartzmark och Solomon, AER 2025](https://econpapers.repec.org/RePEc:aea:aecrev:v:115:y:2025:i:9:p:3171-3213), [NBER-versionen 2022](https://ideas.repec.org/p/nbr/nberwo/30688.html), [Chicago Booth Review](https://www.chicagobooth.edu/review/dividend-payouts-lead-stock-price-bumps), [Nordisk utdelningsmånadspremie, Aalto](https://aaltodoc.aalto.fi/items/83834b55-aaf1-48eb-8f79-4ffe61a5eafd/full), [Martineau 2022](https://ideas.repec.org/a/now/jnlcfr/104.00000122.html), [UCLA Anderson om PEAD](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again), [Columbia: PEAD har minskat](https://business.columbia.edu/sites/default/files-efs/imce-uploads/CEASA/Events%20Page/PEAD_Declined_over_time.pdf).

---

# Tidigare rekommendation, 2026-11-11 (ersatt)
*Bevarad oförändrad i sak. E17 blev sedan NO-GO i D3.*

**Rekommendation: E17, fusionsarbitrage i små amerikanska kontantaffärer, med ett första steg som bara använder gratis SEC-data.** E12 förblir `low_priority` (se [beslutet](E12_G3_DECISION.md)). Ingenting är startat, köpt eller testat. Inga sannolikheter för framgång anges.

Ersätter inte [NEXT_EDGE_PRIORITY.md](NEXT_EDGE_PRIORITY.md). Dess procenttal är redan märkta som okalibrerade, och dess timskattning för fusionsarbitrage gällde ett komplett test, inte ett första datasteg.

### Varför inte mer E12
| Fråga | Svar |
|---|---|
| Kan E12-G3 ge ett GO? | **Nej.** Den kan bara visa att ett test vore informativt. Ett GO kräver sedan ett lönsamhetstest, och närmaste nya studie finner ingen alfa efter dag 1 |
| Vad återstår om G3 godkänns? | Om alfan finns. Spreadar (2,3 % per år, antagna). Skarvade serier och avnoteringsavkastning. Dagligt börsvärde. Ett mycket brusigt eget utfall med 8–10 aktier |
| Kostnad till ett giltigt lönsamhetstest | Sharadar en till två månader, 69–138 dollar. Kalibrering 20–30 timmar, test 60–100 timmar |
| Avgör ett gratis steg något? | **Nej.** Gratis data ger bara en nedre gräns för residualrisken |

### Mekanismen i E17
När ett börsbolag ska köpas för kontanter handlas aktien under budpriset tills affären är klar. Skillnaden är betalning för risken att affären spricker, för att pengarna är bundna och för att arbitragekapitalet är begränsat. I små affärer är kapitalet mindre och uppmärksamheten lägre [M, litteratur om fusionsarbitrage, inte läst i dag].

**Varför den kan ge ett tydligare svar än E12:**
- **Det mesta av utfallet per affär är känt i förväg.** Budpriset står i handlingen. Om affären fullföljs blir vinsten ungefär spreaden. Det osäkra är främst om och när affären spricker.
- **Brott, tid och antal syns gratis i SEC:s formulär** innan någon kurs köps.
- **Mindre beroende av jämförelseportföljen.** Affärernas avkastning styrs främst av om de fullföljs, inte av storlek och momentum.

**Kända risker:**
- **Förluster samlas i kriser,** som 2008 och 2020. Strategin liknar att sälja försäkring.
- **Spreadar i små målbolag** äter av avkastningen.
- **Budstrukturer med aktier eller villkorade tillägg (CVR)** måste uteslutas.
- **Bra deltagande i kontanta uppköpserbjudanden** genom IBKR i ISK är inte verifierat. Försäljning på börsen före slutdagen fungerar alltid.

### Första steget, E17-D1, utan kostnad
| Del | Innehåll |
|---|---|
| Källor | EDGAR: `SC TO-T` och tillägg, `DEFM14A` och `PREM14A`, 8-K punkt 1.01, 1.02 och 2.01, `25-NSE` och `15-12B`. Alla gratis. Projektets SEC-klient och fulltextsökning finns redan |
| Mängd | SEC 2019: 221 `DEFM14A` och 88 `SC TO-T` [mätt, NEXT_EDGE_PRIORITY.md]. Kontantaffärer med små mål är en delmängd |
| Utdata | Varje kontantaffär 2010–2022 med budpris, datum, utfall (fullföljd, bruten eller ändrad) och tid till slut. Ingen kurs |
| Frågor som avgörs | Antal affärer per år efter storleksgräns. Andel som spricker. Tid till slut. Hur ofta budet höjs. Om antalet räcker för styrka |
| Spärr, låses före räkning | Minsta antal affärer och en övre gräns för hur osäker brottsfrekvensen får vara, satta efter en styrkeberäkning för avkastning per affär |
| Insats | 15–25 timmar [A]. 0 kronor |

**Först därefter behövs kurser,** för spreaden dagen efter tillkännagivandet och förlusten vid brott. Samma Sharadar-månad kan då också köra E12:s placebostudie. **Ett köp tjänar alltså två frågor.**

### Andra riktningar som prövades
| Kandidat | Varför inte nu |
|---|---|
| E12-G3 | Ovan |
| E15, kursdrift efter resultat | Kraftigt försvagad enligt nyare arbeten [S]. Samma kurshinder och fler mikrobolag |
| E14, aktivister med 13D | Samma problem med brus och jämförelse som E12 |
| E16, ändrad text i 10-K | Stor ny infrastruktur innan något första svar |
| E9, svenska utdelningsåterinvesteringar | Kräver betalningsdatum och belopp per bolag samt ett billigt instrument. Underlaget är inte kartlagt |
| E6, svenska avknoppningar | För få händelser, som E10 och E13 visade |

### Beroenden som gäller oavsett riktning
- **Byt Tiingo-nyckeln.** Den behövs för alla kursdata utan köp.
- **Bekräfta IBKR:s ISK-villkor för amerikanska aktier:** om dollar kan hållas i kontot, och hur deltagande i uppköpserbjudanden fungerar.
- **Inget köp utan att en frusen spärr passerats först.**
