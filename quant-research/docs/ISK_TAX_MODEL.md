# ISK-skattemodell

**Hämtat 2026-11-03** från Skatteverkets [Skatt på investeringssparkonto](https://www.skatteverket.se/privat/skatter/vardepapper/investeringssparkontoisk.4.5fc8c94513259a4ba1d800037851.html), [Vanliga frågor](https://www.skatteverket.se/privat/etjansterochblanketter/svarpavanligafragor/investeringssparkonto.4.71004e4c133e23bf6db80001071.html) och [Betala kvarskatt](https://www.skatteverket.se/privat/deklaration/betalakvarskatt.4.12815e4f14a62bc048f106ca.html). Statslåneräntan är kontrollerad mot [Riksgälden](https://www.riksgalden.se/press-och-publicerat/pressmeddelanden-och-nyheter/nyheter/20252/statslanerantan-per-den-30-november-2025/). Modellen är ingen skatterådgivning.

Kod: [isk.py](../src/quant_research/tax/isk.py) och [scenarios.py](../src/quant_research/tax/scenarios.py). Regler: [isk_tax.toml](../config/isk_tax.toml).

## Reglerna
1. **Kapitalunderlag** = (värdet vid ingången av de fyra kvartalen + årets insättningar) / 4. Överföring från eget ISK räknas inte som insättning.
2. **Schablonintäkt** = kapitalunderlag × årets procentsats.
3. **Skatt** = 30 % av schablonintäkten minus avdrag för skattefri grundnivå.

| Inkomstår | Schablonintäkt | Skatt på underlaget | Fribelopp |
|---|---:|---:|---:|
| 2012 | 1,65 % | 0,495 % | 0 |
| 2013 | 1,49 % | 0,447 % | 0 |
| 2014 | 2,09 % | 0,627 % | 0 |
| 2015 | 0,90 % | 0,270 % | 0 |
| 2016 | 1,40 % | 0,420 % | 0 |
| 2017 | 1,25 % | 0,375 % | 0 |
| 2018 | 1,49 % | 0,447 % | 0 |
| 2019 | 1,51 % | 0,453 % | 0 |
| 2020 | 1,25 % | 0,375 % | 0 |
| 2021 | 1,25 % | 0,375 % | 0 |
| 2022 | 1,25 % | 0,375 % | 0 |
| 2023 | 2,94 % | 0,882 % | 0 |
| 2024 | 3,62 % | 1,086 % | 0 |
| 2025 | 2,96 % | 0,888 % | 150 000 kr |
| 2026 | 3,55 % | 1,065 % | 300 000 kr |

Sedan 2018 är satsen statslåneräntan den 30 november året före plus en procentenhet, minst 1,25 %. Tabellen är källan för alla år, och regeln används bara som kontroll. Varje år tillämpar bara sina egna värden, så fribeloppet från 2025 och 2026 kan inte spridas bakåt. För år före 2012 finns ingen regel, och uppslag ger fel.

**Fribeloppet gäller sammanlagt för ISK, kapitalförsäkring och PEPP.** Avdraget går i första hand till ISK. Modellen räknar den **extra** skatt kontot orsakar: personens skatt med kontot minus skatten utan.

## Skatt utifrån eller ur portföljen
| | Betald utifrån | Tagen ur portföljen |
|---|---|---|
| Portföljens värde | Påverkas inte | Minskar på betalningsdagen |
| Försäljning | Ingen | Kontanter först, sedan hela andelar i största innehavet, med courtage och spread |
| Kommande underlag | Oförändrat | Något lägre |
| Vad som räknas som kostnad | Skatten plus utebliven T-bill-ränta på pengarna utanför | Skatten plus utebliven avkastning i portföljen |

Skatten för ett år förfaller året efter. Skatten för 2022 förfaller 2023 och redovisas som en skuld vid periodens slut, utan någon marknadsdata från 2023.

## Antaganden
- **Betalningsdag:** 3 maj året efter, den sista dagen utan kostnadsränta på ett mindre belopp. I praktiken kan skatten falla senare.
- **Kvartalsvärde:** kontots stängningsvärde sista handelsdagen före kvartalet.
- **Start före ISK:** portföljen startar 2010-12, så 2011 är skattefritt och 2012 räknar ingången som ett värde, inte en insättning.
- **Annat sparande:** ett fast underlag i ett körningsfall. Kapitalunderlag för kapitalförsäkring och PEPP tas som givet och beräknas inte.
- **Avdrag:** antas kunna utnyttjas fullt ut mot kapitalinkomst.
- **Ej med:** skatt på kontantränta över gränsen, eftersom kontanter inte ger ränta i grundfallet. Utländsk källskatt. Regler för kapitalvinst utanför ISK år 2011.

## Oklarheter i källan
- Skatteverkets exempel med Peter visar 1 554 kr och skriver sedan "30 procent av 1 544 kronor". Beräkningen ger 1 554 kr och 466 kr, och modellen följer beräkningen.
- Sidan redovisar 466 kr i skatt för Peter, trots att hans underlag ligger under fribeloppet 2025. Annas och Amirs exempel visar avdraget. Modellen ger Peter 0 kr netto.
- Johan 2026 står som 2 662 kr och 4 437 kr, medan exakt beräkning ger 2 662,50 kr och 4 437,50 kr.
- **PEPP** omnämns på ISK-sidan, men jag har inte läst en separat sida om PEPP. Sådant sparande behandlas bara genom det sammanlagda fribeloppet.

## Kontroller
- **Skatteverkets exempel:** Peter, Anna, Amir och Johan återges som tester.
- **Riksgälden:** procentsatsen ur regeln stämmer med tabellen för de sex år jag kontrollerade.
- **Oberoende:** den separata bokföringen räknar om 2012–2022 med satser inskrivna för sig. Skillnad under ett öre varje år.

## Historiskt utfall
50 000 kr i 50/30/20: skatt 3 899 kr för 2012–2022 när den betalas utifrån, 255–489 kr per år.

| Portfölj, 50 000 kr | CAGR före skatt | Netto, utifrån | Netto, ur portföljen |
|---|---:|---:|---:|
| 50/30/20 | 8,20 % | 7,93 % | 7,81 % |
| Globala aktier | 12,12 % | 11,87 % | 11,74 % |
| 60/40 | 8,39 % | 8,11 % | 8,01 % |
| 60/40 med T-bill | 7,56 % | 7,27 % | 7,19 % |
| T-bill | 0,17 % | −0,23 % | −0,22 % |

**Skatten kostade cirka 0,4 procentenheter per år** med historiska regler, oberoende av hur ofta man handlar. Den är inte större för aktiv handel, men tar en större del av en låg avkastning. Utifrån-fallet ser bättre ut eftersom kapitalet ligger kvar i portföljen och finansieras av kontanter med låg ränta.

## Framåt från 2027
Antaganden och ingen prognos. 5 % avkastning, statslåneränta 2,55 %, tio år, skatten tas ur kontot, inget nysparande. Samtliga fall finns i [portfolio_robustness.json](../reports/portfolio_robustness.json).

| Kapital | Annat sparande | Fribelopp 300 000 kr: skatt år 1 | Fribelopp 150 000 kr | Inget fribelopp |
|---|---:|---:|---:|---:|
| 50 000 kr | 0 | 0 kr | 0 kr | 542 kr |
| 50 000 kr | 500 000 kr | 542 kr | 542 kr | 542 kr |
| 100 000 kr | 0 | 0 kr | 0 kr | 1 085 kr |
| 100 000 kr | 200 000 kr | 20 kr | 1 085 kr | 1 085 kr |
| 100 000 kr | 500 000 kr | 1 085 kr | 1 085 kr | 1 085 kr |
| 300 000 kr | 0 | 59 kr | 1 657 kr | 3 254 kr |

**Slutsats:** med 50 000–100 000 kr och lite annat sparande är skatten noll så länge 300 000-gränsen består. Med mer än 300 000 kr i annat sparande är den cirka 1,07 % per år på dessa pengar med dagens ränta. Det är tio gånger den fasta portföljens handelskostnad, så dina övriga tillgångar avgör skatten. Fribeloppet har funnits i två år och kan ändras politiskt.
