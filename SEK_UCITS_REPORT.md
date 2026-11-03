# Backtest i SEK: Passiv portfölj 50/30/20 med UCITS-fonder

**Huvudperiod:** 2008-01-02 till 2026-10-30, 18,8 år. **Startkapital:** 10 000 SEK. **Kostnad:** 0,10 % per sida.
Alla siffror finns i `results/sek_summary.json`. Sharpe räknas på månadsavkastning mot svensk 3-månaders statsskuldväxel.

## Slutsats
I kronor gav portföljen 7,92 % per år, Sharpe 0,88 och 15,6 % Max Drawdown. Motsvarande portfölj av USA-noterade fonder i USD gav under samma period 7,32 %, Sharpe 0,65 och 26,2 %.

Den mindre risken kommer till stor del från kronan, som tenderade att falla när världsmarknaden föll. Det skyddet är historiskt och inte garanterat. Kronan försvagades dessutom under perioden, och det gav en medvind som inte kan förväntas upprepas.

## 1. SEK mot USD
| Mått, 2008–2026 | UCITS i SEK | Samma USA-fonder i SEK | USA-fonder i USD |
|---|---:|---:|---:|
| Slutvärde från 10 000 | **42 015** | 57 823 | 37 808 |
| CAGR | **7,92 %** | 9,77 % | 7,32 % |
| Volatilitet | 8,0 % | 8,9 % | 9,5 % |
| Sharpe | **0,88** | 0,99 | 0,65 |
| Max Drawdown | **15,6 %** | 16,4 % | 26,2 % |
| Längsta tid under topp | 629 dagar | 482 dagar | 730 dagar |
| År med förlust | 2 | 1 | 4 |
| 2008 | −2,5 % | +4,3 % | −13,6 % |
| 2022 | −1,5 % | −0,4 % | −13,7 % |

Sharpe i USD mäts mot amerikanska T-bills, övriga mot svenska statsskuldväxlar. Största fallet i SEK slutade i mars 2020, och i USD i mars 2009.

**Över hela 2005–2026**, bara med USA-fonderna: 8,00 % i USD och 9,98 % i SEK, med Max Drawdown 26,0 % och 16,4 %. Sharpe blir 0,70 respektive 0,99. Sharpe 0,70 skiljer sig från 0,63 i `BACKTEST_REPORT.md` eftersom den rapporten räknade på daglig avkastning.

### Varför valutan betyder så mycket
| Period | USD/SEK | EUR/SEK |
|---|---:|---:|
| 2008–2026, per år | +2,3 % | +0,8 % |
| Slutet av 2007 till mars 2009 | +41,9 % | +22,3 % |
| Slutet av 2021 till oktober 2022 | +24,6 % | +7,6 % |
| Februari till mars 2020 | +1,6 % | +3,3 % |

- **Kronan dämpade kriserna 2008 och 2022:** den föll samtidigt som tillgångarna, och det gjorde utländska innehav mer värda i kronor.
- **Inte 2020:** då var kronans fall litet, och det är därför det största fallet i SEK kom just då.
- **Långsiktig medvind:** en dollar kostade 6,43 kronor i starten och 9,83 i slutet. Stärks kronan i stället blir effekten den omvända.

## 2. Mot en ren aktieportfölj i SEK
| Mått, 2008–2026 | 50/30/20 | Ren aktie |
|---|---:|---:|
| Slutvärde | 42 015 | 56 596 |
| CAGR | 7,92 % | 9,64 % |
| Sharpe | 0,88 | 0,72 |
| Max Drawdown | 15,6 % | 36,9 % |
| Längsta tid under topp | 629 dagar | 2 114 dagar |
| 2008 | −2,5 % | −28,9 % |

Aktier gav 1,7 procentenheter mer per år. I gengäld föll de mer än dubbelt så mycket och låg under toppen nästan sex år.

## 3. Hur stabilt är resultatet?
| Variant | CAGR | Sharpe | Max Drawdown |
|---|---:|---:|---:|
| Huvudfallet | 7,92 % | 0,88 | 15,6 % |
| Utan ombalansering | 8,35 % | 0,85 | 18,0 % |
| Utan guld (62,5/37,5) | 6,93 % | 0,72 | 20,9 % |
| Fram till slutet av 2023 | 6,96 % | 0,83 | 15,6 % |
| Kostnad 0,35 % per sida | 7,89 % | 0,88 | 15,6 % |

**Från 2009-11-13**, med dagens vanliga fonder (IWDA, EUNH, 4GLD): 9,37 %, Sharpe 1,06 och 16,6 %. Huvudfonderna gav 8,63 %, Sharpe 1,00 och 15,6 % från samma datum. Huvudfallet kan alltså underskatta en billigare portfölj, men skillnaden kan också bero på hur Yahoo justerar utdelningar. Det har jag inte kunnat skilja åt.

- **Avkastning per tillgång i SEK:** guld 10,49 %, aktier 9,65 % och obligationer 1,33 % per år. Statsskuldväxlar gav 0,93 %.
- **Guld betydde mycket:** utan guld sjunker CAGR med en procentenhet, och drawdown stiger till 20,9 %.
- **Obligationerna gav nästan bara ränta:** 1,33 % per år. Deras nytta var att sänka risken, inte att ge avkastning.
- **Ombalansering:** 18 gånger, i snitt 4,2 procentenheters största avvikelse, över 5 bara fyra år. Kostnad totalt 29,05 SEK. Den kostade 0,43 procentenheter i avkastning men sänkte drawdown från 18,0 % till 15,6 %. Utan den hade portföljen slutat på 63 % aktier, 9 % obligationer och 29 % guld.

## Metod
| Tillgång | Huvudfall från 2008 | Valuta | Från 2009-11 |
|---|---|---|---|
| Globala aktier | IQQW.DE, iShares MSCI World UCITS | EUR | IWDA.AS |
| Obligationer | EXHA.DE, iShares eb.rexx tyska statsobligationer | EUR | EUNH.DE, euroområdets statsobligationer |
| Guld | PHAU.L, WisdomTree Physical Gold | USD | 4GLD.DE, Xetra-Gold, EUR |

- **Valuta:** Riksbankens dagliga USD/SEK och EUR/SEK. Saknad kurs fylls bara framåt, högst 7 dagar. Priset i SEK är fondens pris gånger dagens kurs.
- **Ränta:** Riksbankens 3-månaders statsskuldväxel, med föregående dags ränta.
- **Ombalansering:** till stängningskursen på årets sista dag då alla tre fonder har pris. Vikterna är fasta, så ingen framtida information används.
- **Volym:** Yahoo saknar volym för hela 2008 för dessa fonder, men priserna rör sig normalt, med högst 5 oförändrade dagar av cirka 250. För UCITS-fonderna avgör därför inte volym om ett pris gäller.
- **Fonder före 2009:** IWDA och EUNH finns inte i datan före 2009, så huvudfallet använder äldre fonder för att få med finanskrisen.

## Kontroller
- 44 tester och `mypy --strict` är gröna. 8 nya avsiktliga fel fångades av testerna.
- En separat omräkning från råa filer gav samma slutvärde och drawdown: 42 015,25 och 15,58 %.
- USD-fallet 2005–2026 ger samma slutvärde som `BACKTEST_REPORT.md`: 53 647,78.

## Begränsningar
- **Kronans roll kan ändras:** både krisskyddet och den långsiktiga försvagningen är historiska mönster.
- **Valutarisk i räntedelen:** obligationerna är osäkrade euroobligationer. En svensk räntefond eller en SEK-säkrad fond beter sig annorlunda och har inte testats.
- **Skatt ingår inte:** varken ISK-schablon eller andra skatter.
- **Handelskostnad är ett antagande:** 0,35 % är ett räkneexempel med valutaväxling, inte en verklig prislista. Fondernas tillgänglighet hos din mäklare är inte kontrollerad.
- **Tidsskillnad:** valutakursen sätts vid annan tid på dagen än fondens stängning, vilket ger lite brus i dagliga värden.
- **Efterhandsval:** vikterna och fonderna valdes med kunskap om historien, och guld gick ovanligt starkt under perioden.
- **Låg svensk ränta:** statsskuldväxeln var låg och ibland negativ under en stor del av perioden, vilket gör Sharpe högre än den hade blivit med högre ränta.
- **Max Drawdown över tidigare gränser:** 15,6 % ligger strax över gränsen på 15 % i våra tidigare tester.
- **Inget test:** det här är en beskrivning av historien och ger inget GO.
