# E17: affärsuniversum och mekanism

**Det finns 982 små amerikanska kontantaffärer 2007–2021, med mål värda 25 miljoner–1 miljard dollar. Det är i snitt 65 per år, och vid varje tidpunkt är cirka 30 öppna.** Universumet är byggt från 4 922 episoder i SEC:s kvartalsindex, med regler som låstes innan något utfall lästes ([förregistrering](E17_D1_PREREGISTRATION.md), `98cff59`). Handprovet visar att cirka 7 % ändå inte borde vara med. Inga kurser och inga avkastningar är lästa.

## Mekanism: varför målbolaget handlas under budet
Märkning: **[M]** minne av litteraturen, inte läst i dag. **[A]** antagande. Inget här är uppmätt i D1.

| Skäl | Vad det är | Ersättning eller felprissättning? |
|---|---|---|
| 1. Fullbordansrisk | Affären kan spricka, och kursen faller då ofta mot nivån före budet | **Ersättning för risk.** Spreaden ≈ sannolikhet för brott × fallhöjd, plus tidsvärde |
| 2. Myndigheter och konkurrens | HSR i 458 av 982 tillkännagivanden, utländska myndigheter i 54, CFIUS i 21, bank i 33, FCC i 13 [mätt i texten] | Ersättning. Tre av de brutna affärerna föll på CFIUS eller FTC |
| 3. Finansiering | Uttryckligt finansieringsvillkor i 0,9 % [mätt]. NetManage och Emageon sprack på finansiering | Ersättning |
| 4. Aktieägarnas godkännande | Röstning eller för låg anslutning. Dynegy och ALCO föll på röstning, BlueLinx på för låg anslutning | Ersättning |
| 5. Förseningar | Utbetalningen kommer senare än väntat | Ersättning för tid och osäker tid |
| 6. Likviditet och kapital | Arbitragekapitalet är begränsat | **Möjlig källa till överavkastning** [M] |
| 7. Slutlig ersättning | Överbud eller omförhandling. Höjt pris i 6 av 257 fullbordade affärer med läst slutpris, sänkt i 2 [mätt] | Båda hållen |
| 8. Alternativkostnad | Räntan under löptiden | Måste ingå i varje jämförelse |
| 9. Konkurrens mellan arbitragörer | Stora fonder pressar spreaden i stora affärer | **Kärnan i hypotesen** |

**Varför små affärer kan ha större spread:** fonder har mindre kapacitet i dem, risken kan vara högre, handelskostnaden är högre och bevakningen svagare.
- **Uppmätt:** små affärer bryts oftare än stora, 2,2 % mot 1,8 %, men intervallen överlappar.
- **Slutsats:** ett lågt börsvärde ger ingen fördel automatiskt. En fördel finns bara om den spread man kan handla till överstiger väntad förlust, kostnader, kapitalbindning och marknadsrisk. Litteraturen beskriver avkastningen som att sälja försäkring [M].

## Hur universumet byggdes
1. **Kvartalsindex 2007–2022:** 10 033 rader för `PREM14A`, `DEFM14A`, `PREM14C`, `DEFM14C`, `SC 14D9` och `SC14D9C`, från 4 709 CIK.
2. **Episoder:** målbolag och period, med ett nytt avsnitt efter mer än ett års uppehåll. 4 922 episoder med upptäckt 2007-01 till 2022-06.
3. **Tillkännagivande:** det första av målbolagets 8-K (punkt 1.01, 7.01 eller 8.01), `DEFA14A`, `SC14D9C`, `425` eller upptäcktsformulär inom 180 dagar, där texten nämner ett undertecknat avtal eller ett bud och ett kontantpris per aktie. Handlingar om affären läses först. Ett pressmeddelande upp till fem dagar tidigare går före.
4. **Villkor:** pris, bud eller fusion, finansieringsvillkor, myndigheter och väntad tid, bara från den handlingen.
5. **Storlek:** pris × antal aktier på omslaget till sista 10-K eller 10-Q före beslutstiden.
6. **Notering:** symbol eller noteringsmening i tillkännagivandet, eller börsnamn i sista 10-K. 12(b)-raden räcker inte ensam, enligt erfarenheten från E12-G2.

## Antal per regel
| Grupp | Episoder |
|---|---:|
| **Huvudgrupp: kontant, noterad, 25 miljoner–1 miljard dollar** | **982** |
| Stora kontantaffärer, över 1 miljard (jämförelse) | 548 |
| Inget kvalificerande tillkännagivande: aktieaffärer utan kontantpris, köparens proxy, fondsammanslagningar | 2 008 |
| Aktier eller blandad ersättning | 519 |
| Fonder | 192 |
| Notering inte bekräftad | 188 |
| Under 25 miljoner dollar | 146 |
| Tillkännagivande utanför 2007–2021 | 125 |
| Storlek okänd | 83 |
| Fientligt bud eller förslag utan avtal | 60 |
| Villkorade tillägg (CVR) | 46 |
| Konkurs eller nödläge | 25 |

### Per år, huvudgruppen
| 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 81 | 52 | 101 | 80 | 77 | 74 | 43 | 57 | 60 | 65 | 48 | 43 | 31 | 42 |

**Antalet faller över tiden,** från över 100 per år före 2011 till 31–65 per år efter 2014. **41 % är kontantbud** och resten fusioner med röstning. Vanligaste branscher: programvara och tjänster (SIC 73) med 197, elektronik (36) med 96 och instrument (38) med 88.

## Fel som hittades och rättades före analysen
| Fel | Upptäckt | Rättelse |
|---|---|---|
| "Exchange ratio" för optioner togs som aktieersättning (Silicon Image) | Granskning av 2015 | Bara aktier till aktieägarna räknas |
| Notering kontrollerades i 10-Q utan börsrad | Pericom och Advent föll bort | Sista 10-K plus noteringsmeningar |
| Upptäckten stannade efter åtta tidiga 8-K (Salix) | 2015 | Handlingar om affären läses först |
| "$184 per share in cash and stock" lästes som kontant (Anthem–Cigna) | 2015 | Blandat pris känns igen. Formulär 425 betyder aktier. Avtalet måste vara ingånget |
| Omslag med antal aktier skrivs på många sätt | 2015 | Talet närmast "outstanding", aldrig ett dollarbelopp |

## Fel som återstår
| Fel | Storlek | Källa |
|---|---|---|
| Blandad ersättning som missas ("half in stock and half in cash", Conexant) | 1 av 30 i handprovet | Handprov |
| Villkorad kontantbetalning som missas ("contingent cash payment right", New Frontier) | 1 av 30 | Handprov |
| SPAC-bolag vars inlösenpris liknar ett bud (6 fullbordade, 1 bruten) | Cirka 0,7 % | Sökning på SIC 6770 |
| Delbud, minibud och omkapitalisering (Innoviva/GSK, Donegal, Asta, CPA:18, Palm 2007 med flera) | Cirka 1–1,5 % | Handgenomgång av oavgjorda fall och textsökning |
| **Totalt felaktigt med** | **Cirka 7 % i handprovet (2 av 30), 95 % intervall 2–21 %** | |

**Avvikelse från förregistreringen:** SEC-sidor senare än tre år efter upptäckten hämtades inte. Det gjordes för att bygget annars hade tagit cirka 17 timmar. Affärer som inte är avgjorda efter tre år räknas som censurerade. Omklassningen av alla utfall använder samma gräns för alla år.

## Spårbarhet
- Kod: [merger_arb.py](../src/quant_research/edge/merger_arb.py) och [research_edge_e17.py](../src/quant_research/research_edge_e17.py). Körningar `edge-e17-events`, `edge-e17-reclassify` och `edge-e17-analysis`.
- Rådata ligger lokalt utanför Git: `data/raw/E17SEC/`, med index, SEC-historik, 34 327 handlingar och `events_*.jsonl`.
- Varje händelse har nummer och adress för tillkännagivandet, antalet aktier och utfallet.
