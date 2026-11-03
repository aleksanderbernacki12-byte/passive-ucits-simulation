# Backtest netto: 50/30/20 i SEK, efter ISK-skatt och med svensk räntefond

**Huvudperiod:** 2008-01-02 till 2026-10-30, 18,8 år. **Startkapital:** 10 000 SEK. **Kostnad:** 0,10 % per sida.
Alla siffror finns i `results/netto_summary.json`.

## Slutsats
Efter ISK-skatt och med svensk räntedel gav portföljen **7,42 % per år, Sharpe 0,89 och 16,3 % Max Drawdown**. Skatten kostade 0,69 procentenheter per år och 11 % av slutvärdet.

Den svenska räntefonden sänkte volatiliteten och höjde Sharpe, men den skyddade sämre i varje kris än de osäkrade euroobligationerna. Valutarisken var alltså till stor del en tillgång när det behövdes. Det är inget argument för att den alltid blir det.

## 1. Före och efter
| Mått, 2008–2026 | Euroobligationer, före skatt | Svenska räntor, före skatt | Euroobligationer, efter ISK | **Svenska räntor, efter ISK** |
|---|---:|---:|---:|---:|
| Slutvärde | 42 015 | 43 431 | 37 233 | **38 493** |
| CAGR | 7,92 % | 8,11 % | 7,23 % | **7,42 %** |
| Volatilitet | 8,0 % | 7,2 % | 8,1 % | **7,3 %** |
| Sharpe | 0,88 | 0,99 | 0,79 | **0,89** |
| Max Drawdown | 15,6 % | 16,3 % | 15,6 % | **16,3 %** |
| Längsta tid under topp | 629 dagar | 643 dagar | 670 dagar | **649 dagar** |
| År med förlust | 2 | 2 | 3 | **2** |
| 2008 | −2,5 % | −4,9 % | −3,6 % | **−6,1 %** |
| 2022 | −1,5 % | −2,4 % | −1,9 % | **−2,8 %** |
| Betald ISK-skatt | – | – | 2 379 | **2 431** |

- **Effekt av ISK-skatten:** −0,69 procentenheter i CAGR och −4 938 kronor i slutvärde. Skillnaden är större än skatten på 2 431 eftersom de betalda pengarna inte heller växer vidare. Sharpe sjunker från 0,99 till 0,89.
- **Effekt av räntefonden:** +0,19 procentenheter i CAGR, Sharpe +0,10 och Max Drawdown +0,7 procentenheter.

Sharpe mäts på nettot mot en statsskuldväxel före skatt, som gav 0,93 % per år. En sparare får också betala ISK-skatt på en räntefond i ISK, så jämförelsen är något hård mot portföljen.

### Mot ren aktieportfölj, efter ISK
| Mått, 2008–2026 | 50/30/20 netto | Ren aktie netto |
|---|---:|---:|
| Slutvärde | 38 493 | 50 125 |
| CAGR | 7,42 % | 8,94 % |
| Sharpe | 0,89 | 0,67 |
| Max Drawdown | 16,3 % | 37,8 % |
| 2008 | −6,1 % | −30,0 % |

Skatten på ren aktie blev 2 617 kronor, och CAGR sjönk från 9,64 % till 8,94 %.

## 2. Räntefonden som krockkudde
| Period | Aktier | Guld | Svenska räntor | Euroobligationer i SEK |
|---|---:|---:|---:|---:|
| 2008-01 till 2009-03 | −36,8 % | +54,1 % | +14,5 % | **+32,8 %** |
| 2020-02 till 2020-03 | −29,4 % | −5,6 % | −0,6 % | **+1,6 %** |
| 2021-12 till 2022-10 | −6,6 % | +12,9 % | −8,3 % | **−4,5 %** |

- **Euroobligationerna skyddade bättre i alla tre perioderna.** Kronan föll i kriserna, och det gav dem en extra uppgång i kronor.
- **Svenska räntor gav jämnare utveckling:** deras månadskorrelation mot aktier var −0,00 mot 0,09 för euroobligationerna, och portföljens volatilitet sjönk.
- **Ränterisken finns kvar:** 2022 föll de svenska räntorna 8,3 %. Valutarisken försvinner, men inte risken för stigande räntor.
- **Sedan XACT startade** gav den 0,39 % per år mot euroobligationernas 0,49 %, så räntedelen har gett lite i båda fallen.

## 3. Hur stabilt är resultatet?
| Variant, efter ISK | CAGR före skatt | CAGR efter skatt | Sharpe efter skatt | Max Drawdown |
|---|---:|---:|---:|---:|
| Huvudfallet, 2008–2026 | 8,11 % | 7,42 % | 0,89 | 16,3 % |
| Verklig ISK-tid, 2012–2026 | 9,34 % | 8,74 % | 1,08 | 16,3 % |
| Verklig XACT, från 2016-09 | 9,76 % | 9,09 % | 1,07 | 16,3 % |
| IWDA och 4GLD, från 2009-11 | 9,39 % | 8,73 % | 1,09 | 16,3 % |

| Övriga varianter av huvudfallet | CAGR efter skatt | Sharpe | Max Drawdown |
|---|---:|---:|---:|
| Utan guld (62,5/37,5) | 6,49 % | 0,71 | 20,2 % |
| Utan ombalansering | 7,72 % | 0,83 | 18,2 % |
| Fram till slutet av 2023 | 6,47 % | 0,84 | – |

- **Framåt kan skatten kosta mer:** historiskt var den i snitt cirka 0,67 % per år, men 1,065 % för 2026. Står den kvar kostar den ungefär en hel procentenhet per år i stället för 0,69.
- **Guld och de senaste åren bär fortfarande mycket av resultatet.** Utan guld sjunker CAGR med 0,93 procentenheter, och utan 2024–2026 med 0,95.
- **Fribelopp:** ett konto som startar på 1 000 000 kronor slutar på 3 853 919 med fribeloppen för 2025 och 2026, mot 3 849 301 utan. Effekten är liten här, eftersom fribeloppen bara gäller två år.

## Så räknas ISK-skatten
Skatten är 30 % av en schablonintäkt: kapitalunderlaget gånger statslåneräntan den 30 november året innan.
- **Före 2016:** bara statslåneräntan.
- **2016–2017:** plus 0,75 procentenheter.
- **Från 2018:** plus 1 procentenhet.
- **Golv:** schablonen är minst 1,25 % sedan 2016.
- **Kapitalunderlag:** insättningen plus värdet vid ingången av kommande kvartal, delat med 4.

| Inkomstår | Skatt | Inkomstår | Skatt | Inkomstår | Skatt |
|---|---:|---|---:|---|---:|
| 2008* | 1,258 % | 2015 | 0,307 % | 2022 | 0,375 % |
| 2009* | 0,875 % | 2016 | 0,450 % | 2023 | 0,858 % |
| 2010* | 0,960 % | 2017 | 0,375 % | 2024 | 1,086 % |
| 2011* | 0,885 % | 2018 | 0,447 % | 2025 | 0,888 % |
| 2012 | 0,532 % | 2019 | 0,453 % | 2026 | 1,065 % |
| 2013 | 0,442 % | 2020 | 0,375 % | | |
| 2014 | 0,672 % | 2021 | 0,375 % | | |

*ISK fanns inte före 2012, så de här åren räknas som om samma regel gällt.

- **Säkra tal:** statslåneräntan för 2017, 2018, 2019, 2022, 2024, 2025 och 2026 kommer från publicerade källor. Övriga år använder Riksbankens 10-åriga ränta. Där båda finns skiljer de högst 0,25 procentenheter, vilket motsvarar högst 0,075 procentenheter i skatt per år. Golvet gör 2020 och 2021 okänsliga för felet.
- **Inga skatter i förskott:** varje års sats använder bara räntan från november året innan.
- **Betalning:** skatten dras från portföljen årets sista handelsdag, och 2026 års hela skatt dras vid slutet. Verkligen betalas den via deklarationen året efter, så modellen är något för hård.
- **Fribelopp:** ingår inte i huvudfallet. Beloppet är 150 000 kronor för 2025 och 300 000 för 2026, gemensamt för personens konton, så ett konto under beloppet betalar mindre än här.

## Så byggs räntedelen
- **Från 2016-09-02:** XACT Obligation, en UCITS-fond i SEK med svenska stats-, kommun- och bostadsobligationer och 0,10 % årsavgift.
- **Före det:** en beräknad serie, eftersom Yahoo saknar äldre kurser för svenska räntefonder. Den håller en svensk 5-årig statsobligation till Riksbankens ränta, minus samma avgift.
- **Validering mot XACT:** månadskorrelation 0,94. Serien gav −0,57 % per år mot XACT:s +0,58 %, och volatilitet 3,5 % mot 2,7 %. 5 år valdes eftersom den följde fonden bäst av 2, 5 och 10 år, med 0,84 och 0,89 för de andra.
- **Försiktig på avkastning:** serien saknar bostadsobligationernas extra ränta och justerades inte upp. Åren före 2016 är ändå ingen verklig fondhistorik.
- **Övrigt:** aktier är IQQW.DE och guld PHAU.L, som i `SEK_UCITS_REPORT.md`.

## Kontroller
- 74 tester och `mypy --strict` är gröna. 11 nya avsiktliga fel fångades av testerna.
- En separat omräkning från råa filer gav samma slutvärde, drawdown och skatt: 38 493,01, 16,28 % och 2 430,77.
- Fallet utan skatt med euroobligationer ger samma slutvärde som `SEK_UCITS_REPORT.md`: 42 015,25.

## Begränsningar
- **SEK-säkrad global räntefond saknas:** ingen med tillräcklig historik fanns i datakällan, så den har inte testats.
- **Beräknad historik:** åtta av nästan nitton år av räntedelen är en beräknad serie.
- **Kronans roll kan ändras:** 50 % aktier och 20 % guld bär fortfarande valutarisk, och den drog ner risken historiskt.
- **Efterhandsval:** vikter och fonder valdes med kunskap om historien.
- **Regler kan ändras:** ISK-reglerna har ändrats flera gånger och kan ändras igen.
- **Inte testat:** handelskostnader hos din mäklare och utbud av fonder.
- **Inget test:** det här beskriver historien och ger inget GO.

## Källor
- [Fondbolagens Förening, ISK-rapport oktober 2024](https://fondbolagen.se/globalassets/faktaindex/studier-o-undersokningar/isk/isk-rapport-okt-2024.pdf): skattereglernas historik.
- [Handelsbanken, så beräknas skatt på ISK](https://www.handelsbanken.se/sv/privat/spara/sparformer/investeringssparkonto/sa-beraknas-skatt-pa-isk) och [ISK-guiden, schablonskatt 2026](https://isk-guiden.se/guider/schablonskatt-2026/): skatt och fribelopp.
- [Placera 2018](https://www.placera.se/nyheter/sa-hog-blir-skatten-pa-isk-nasta-ar-2018-11-30), [Placera 2023](https://www.placera.se/nyheter/sa-hog-blir-skatten-pa-isk-nasta-ar-2023-11-23), [Placera 2025](https://placera.se/nyheter/sa-mycket-hojs-skatten-pa-isk-nasta-ar-2025-11-27) och [Forvis Mazars](https://www.forvismazars.com/se/sv/insikter/nyheter-artiklar/artiklar-fraan-forvis-mazars-nyhetsbrev/statslaaneraenta-foer-2025-aer-faststaelld): publicerade statslåneräntor.
- [Nordnet, XACT Obligation](https://www.nordnet.se/etf/lista/xact-obligation-ucits-etf-xact-obligation-xsto) och [Trackinsight](https://www.trackinsight.com/en/fund/XACT.OBLIGATION): fondens innehåll, avgift och startdatum.
- Riksbanken och Yahoo Finance: kurser, räntor och statsskuldväxel.
