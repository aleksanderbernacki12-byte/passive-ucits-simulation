# Nästa forskningsriktning

**Rekommendation: E17, fusionsarbitrage i små amerikanska kontantaffärer, med ett första steg som bara använder gratis SEC-data.** E12 förblir `low_priority` (se [beslutet](E12_G3_DECISION.md)). Ingenting är startat, köpt eller testat. Inga sannolikheter för framgång anges.

Ersätter inte [NEXT_EDGE_PRIORITY.md](NEXT_EDGE_PRIORITY.md). Dess procenttal är redan märkta som okalibrerade, och dess timskattning för fusionsarbitrage gällde ett komplett test, inte ett första datasteg.

## Varför inte mer E12
| Fråga | Svar |
|---|---|
| Kan E12-G3 ge ett GO? | **Nej.** Den kan bara visa att ett test vore informativt. Ett GO kräver sedan ett lönsamhetstest, och närmaste nya studie finner ingen alfa efter dag 1 |
| Vad återstår om G3 godkänns? | Om alfan finns. Spreadar (2,3 % per år, antagna). Skarvade serier och avnoteringsavkastning. Dagligt börsvärde. Ett mycket brusigt eget utfall med 8–10 aktier |
| Kostnad till ett giltigt lönsamhetstest | Sharadar en till två månader, 69–138 dollar. Kalibrering 20–30 timmar, test 60–100 timmar |
| Avgör ett gratis steg något? | **Nej.** Gratis data ger bara en nedre gräns för residualrisken |

## Mekanismen i E17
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

## Första steget, E17-D1, utan kostnad
| Del | Innehåll |
|---|---|
| Källor | EDGAR: `SC TO-T` och tillägg, `DEFM14A` och `PREM14A`, 8-K punkt 1.01, 1.02 och 2.01, `25-NSE` och `15-12B`. Alla gratis. Projektets SEC-klient och fulltextsökning finns redan |
| Mängd | SEC 2019: 221 `DEFM14A` och 88 `SC TO-T` [mätt, NEXT_EDGE_PRIORITY.md]. Kontantaffärer med små mål är en delmängd |
| Utdata | Varje kontantaffär 2010–2022 med budpris, datum, utfall (fullföljd, bruten eller ändrad) och tid till slut. Ingen kurs |
| Frågor som avgörs | Antal affärer per år efter storleksgräns. Andel som spricker. Tid till slut. Hur ofta budet höjs. Om antalet räcker för styrka |
| Spärr, låses före räkning | Minsta antal affärer och en övre gräns för hur osäker brottsfrekvensen får vara, satta efter en styrkeberäkning för avkastning per affär |
| Insats | 15–25 timmar [A]. 0 kronor |

**Först därefter behövs kurser,** för spreaden dagen efter tillkännagivandet och förlusten vid brott. Samma Sharadar-månad kan då också köra E12:s placebostudie. **Ett köp tjänar alltså två frågor.**

## Andra riktningar som prövades
| Kandidat | Varför inte nu |
|---|---|
| E12-G3 | Ovan |
| E15, kursdrift efter resultat | Kraftigt försvagad enligt nyare arbeten [S]. Samma kurshinder och fler mikrobolag |
| E14, aktivister med 13D | Samma problem med brus och jämförelse som E12 |
| E16, ändrad text i 10-K | Stor ny infrastruktur innan något första svar |
| E9, svenska utdelningsåterinvesteringar | Kräver betalningsdatum och belopp per bolag samt ett billigt instrument. Underlaget är inte kartlagt |
| E6, svenska avknoppningar | För få händelser, som E10 och E13 visade |

## Beroenden som gäller oavsett riktning
- **Byt Tiingo-nyckeln.** Den behövs för alla kursdata utan köp.
- **Bekräfta IBKR:s ISK-villkor för amerikanska aktier:** om dollar kan hållas i kontot, och hur deltagande i uppköpserbjudanden fungerar.
- **Inget köp utan att en frusen spärr passerats först.**
