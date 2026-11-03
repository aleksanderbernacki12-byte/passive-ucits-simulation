# Backtest: Passiv portfölj 50/30/20

**Period:** 2004-12-31 till 2026-10-30, 21,8 år. **Startkapital:** 10 000 USD. **Kostnad:** 0,10 % per sida.
Alla siffror finns i `results/summary.json`.

## Slutsats
Portföljen gav 8,00 % per år med ungefär halva aktiernas volatilitet och mindre än halva deras största fall. Ren aktieportfölj gav mer pengar, 8,89 % per år, men föll 57 %.

Max Drawdown blev ändå 26 %, alltså över gränserna på 10–15 % i våra tidigare tester. Det här är en beskrivning av historien och inget test. Vikterna valdes dessutom efter att vi sett guldets starka år.

## 1. Avkastning och risk
| Mått | 50/30/20 | Ren aktie | Utan ombalansering | Utan guld (62,5/37,5) |
|---|---:|---:|---:|---:|
| Slutvärde | 53 648 | 64 136 | 54 126 | 45 566 |
| Total avkastning | 436,5 % | 541,4 % | 441,3 % | 355,7 % |
| CAGR | **8,00 %** | 8,89 % | 8,04 % | 7,19 % |
| Volatilitet | 10,2 % | 19,6 % | 10,8 % | 11,2 % |
| Sharpe mot T-bills | **0,63** | 0,44 | 0,61 | 0,52 |
| Max Drawdown | **26,0 %** | 57,2 % | 26,5 % | 33,5 % |
| Längsta tid under topp | 730 dagar | 1 943 dagar | 756 dagar | 1 070 dagar |
| År med förlust | 4 | 5 | 5 | 3 |
| 2008 | −12,8 % | −38,3 % | −13,1 % | −17,3 % |
| 2022 | −13,7 % | −18,0 % | −13,5 % | −16,9 % |

Som jämförelse gav T-bills 1,80 % per år. Per tillgång: guld 10,07 %, aktier 8,89 % och obligationer 3,09 %. Portföljens största fall slutade 2009-03-09, och det sämsta enskilda året var 2022.

## 2. Ombalansering
**Hur ofta:** regeln ger en gång per år, 21 gånger under perioden. Den var sällan nödvändig för att hålla vikterna nära målen. Största avvikelsen var i snitt 4,1 procentenheter och översteg 5 procentenheter bara fem år.

| År | Största avvikelse | Vad som hände |
|---|---:|---|
| 2008 | 14,6 p.e. | Aktier föll till 35 % |
| 2013 | 9,8 p.e. | Aktier 60 %, guld 14 % |
| 2025 | 6,0 p.e. | Guld 26 % |
| 2009 | 5,9 p.e. | Obligationer 24 % |
| 2021 | 5,9 p.e. | Aktier 56 % |

**Effekt:** ombalanseringen styrde risken, men gav ingen extra avkastning.
- **Avkastning:** 8,00 % med ombalansering mot 8,04 % utan, så i stort sett lika.
- **Risk:** volatiliteten sjönk från 10,8 % till 10,2 %, och Sharpe steg från 0,61 till 0,63.
- **Viktdrift:** utan ombalansering slutade portföljen på 59 % aktier, 11 % obligationer och 30 % guld. Det är en annan portfölj än den avsedda.
- **Kostnad:** 40,56 totalt för alla ombalanseringar, cirka 1,9 per år. Omsättningen var i snitt 4,1 % per gång.
- **Beror på perioden:** 2005–2015 vann ombalansering, 6,80 % mot 5,96 %. 2016–2026 vann den utan, 9,24 % mot 10,21 %.

## 3. Hur stabilt är resultatet?
| Period | 50/30/20 CAGR | Sharpe | Ren aktie CAGR | Sharpe |
|---|---:|---:|---:|---:|
| 2005–2015 | 6,80 % | 0,54 | 5,53 % | 0,30 |
| 2016–2026 | 9,24 % | 0,74 | 12,42 % | 0,64 |
| 2005–2023 | 7,01 % | 0,58 | 7,59 % | 0,39 |

- **Guld betydde mycket:** utan guld blir CAGR 7,19 % och drawdown 33,5 %. Att guld slog aktier över 22 år är ovanligt och kan inte räknas som förväntat.
- **Slutet drog upp resultatet:** utan 2024–2026 sjunker CAGR från 8,00 % till 7,01 %.
- **Obligationer gav lite:** 3,09 % per år, och de skyddade inte 2022. Daglig korrelation mot aktier var −0,26 i snitt, men det skyddet är inte konstant.

## Metod
- **Aktier:** URTH från 2012-01-12. Före det en fast 60/40-mix av SPY och EFA, eftersom URTH saknas. Under URTH:s tid gav mixen 12,09 % per år mot URTH:s 11,98 %, med veckokorrelation 0,97.
- **Obligationer och guld:** IEF och GLD.
- **Ränta:** FRED `DTB3`, med föregående dags ränta i Sharpe.
- **Ombalansering:** till stängningskursen på årets sista handelsdag. Beslutet beror bara på kalendern och fasta vikter, så det finns ingen look-ahead. Saknas ett pris väntar ombalanseringen till nästa dag med alla priser.
- **Data:** Yahoo Finance, justerade stängningskurser. URTH saknar handel 198 dagar, och de dagarna värderas till senast kända pris. Kontrollsummor finns i `data/MANIFEST.sha256`.
- **Slut:** positionerna säljs inte vid slutet, så slutvärdet är före försäljningskostnad.

## Kontroller
- 25 tester och `mypy --strict` är gröna. 10 avsiktliga fel fångades av testerna.
- En separat omräkning från råa kursfiler, utan projektets kod, gav samma slutvärde: 53 647,78.
- Testerna hittade ett riktigt fel i beräkningen av tid under topp, som rättades före körningen.

## Begränsningar
- **Fonderna är inte UCITS:** simuleringen använder USA-noterade fonder som proxy. Faktiska UCITS-fonder har andra avgifter, spårning och källskatt, och historiken går inte lika långt tillbaka.
- **Allt är i USD:** kronans rörelser ingår inte och kan ändra resultatet kraftigt för en svensk investerare.
- **Skatt ingår inte:** varken ISK-schablon, källskatt eller kapitalvinstskatt.
- **Obligationer är inte globala:** IEF är amerikanska statsobligationer, medan en global valutasäkrad fond beter sig annorlunda.
- **Efterhandsval:** vikterna valdes med kunskap om historien, och perioden har bara ett fåtal stora marknadsfall.
- **Bara en historia:** 22 år räcker inte för att säga att samma förhållande mellan tillgångarna gäller framåt.
