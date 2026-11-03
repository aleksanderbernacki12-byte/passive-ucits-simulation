# Kostnader och tillgång hos Interactive Brokers

**Hämtat 2026-11-03** från IBKR Irelands publika sidor, som är den enhet svenska ISK-kunder rimligen hamnar hos. Ingen inloggning eller kontakt med IBKR har skett. Priserna kan ändras.

## Bekräftat i IBKR:s dokumentation
| Uppgift | Värde | Källa |
|---|---|---|
| Fixed, Tyskland via SmartRouting | 0,05 %, minst EUR 3, inga tredjepartsavgifter | [Courtage aktier](https://www.interactivebrokers.ie/en/pricing/commissions-stocks.php) |
| Fixed, Nederländerna via SmartRouting | 0,05 %, minst EUR 3. Fotnot: EUR 0,75 per avslut på Euronext-ETF:er | Samma |
| Tiered, Tyskland och Nederländerna | 0,05 %, minst EUR 1,25, högst EUR 29, plus tredjepartsavgifter | Samma |
| Tiered, Xetra, ETF | Börsavgift 0,0072 %, minst EUR 0,90. Clearing EUR 0,02 + 0,0008 %. Tillsyn EUR 0,01 | [Xetra-avgifter](https://www.interactivebrokers.ie/en/accounts/fees/IBIS-StkFees.php) |
| Tiered, Euronext, ETF | Börsavgift 0,006 %, minst EUR 1,20. Clearing EUR 0,10 | [Euronext-avgifter](https://www.interactivebrokers.ie/en/accounts/fees/combinedEurStkFees.php) |
| Sverige, SEK | Fixed 0,05 %, minst SEK 49. Tiered 0,05 %, minst SEK 10, plus börsavgift | Courtage aktier |
| Automatisk valutaväxling | Ungefär 0,03 % på kursen, utan separat courtage | [Valuta](https://www.interactivebrokers.ie/en/pricing/commissions-spot-currencies.php) |
| Manuell valutaväxling | 0,20 punkter, minst USD 2 per order | Samma |
| Order över natten | Räknas som ny order, så minimicourtaget kan tas igen | Samma |
| Ränta på SEK | 0 % upp till 110 000 SEK | [Räntor](https://www.interactivebrokers.ie/en/accounts/fees/pricing-interest-rates.php) |
| Bråkdelar av andelar | Finns på alla plattformar utom API | [Bråkdelar](https://www.interactivebrokers.ie/en/trading/fractional-trading.php) |
| API, även pappersläge | Livekontot ska vara öppet, finansierat och av typen IBKR Pro | [Web API](https://www.interactivebrokers.com/campus/ibkr-api-page/web-api-trading/) |
| Pappersläge | Öppnas först när kontot finansierats. Fyllnader simuleras från bästa bud | [Pappersläge](https://www.ibkrguides.com/clientportal/aboutpapertradingaccounts.htm) |
| ISK finns | Svenskt personnummer. Aktier, ETF:er, fonder, optioner, terminer, vissa obligationer. Inga avgifter för kontoöppning, underhåll eller överföring | [ISK](https://www.interactivebrokers.ie/en/accounts/isk-accounts.php) |
| Realtidsdata | Spot Market Germany L1 EUR 16,25 i månaden. Fördröjd data 15 minuter finns | [Marknadsdata](https://www.interactivebrokers.ie/en/pricing/market-data-pricing.php) |

## Vad det betyder för modellen
- **Basprofil:** Fixed på Xetra, 0,05 % och minst EUR 3 omräknat med dagens kurs. Golvet gäller upp till EUR 6 000 per order, alltså alla order här.
- **Valuta:** 0,03 % stämmer med det tidigare antagandet. Automatisk växling är billigast under cirka USD 6 700 per växling.
- **Hela andelar:** rätt modell, eftersom API inte tillåter bråkdelar.
- **Ingen ränta på kontanter:** rätt grundfall under 110 000 SEK.
- **Tiered är billigare på små order:** cirka EUR 2,20 på Xetra och EUR 2,55 på Euronext, men avgifterna är rörliga. Redovisas som känslighet.
- **Avgiftsfria ETF:er:** IBKR har ett program för över 150 ETF:er. Courtaget slopas vid köp men tas vid försäljning, enligt sidan. Jag har inte kunnat se vilka fonder som ingår, så det räknas inte in.

## Osäkert, bara antaganden
- **Spread och slippage:** 10–20 respektive 5 punkter är egna uppskattningar. Inget i IBKR:s dokumentation styrker dem.
- **Fotnoten om EUR 0,75:** tolkningen att den gäller Fixed bygger på fotnotens placering i tabellen. Strategi B använder Xetra och berörs inte. Världsindex, 50/30/20 och Strategi A använder `IWDA.AS` och kan vara upp till EUR 0,75 per avslut för billiga.
- **Historisk prissättning:** dagens prislista används på hela perioden. Det är en förenkling.
- **Realtidsdata behövs inte:** jag antar att kvartalsbeslut på stängningskurs fungerar utan abonnemang. Med Spot Market Germany blir kostnaden cirka 2 100 kr per år, eller 4,3 % av 50 000 kr.

## Kräver direkt bekräftelse från IBKR
1. Fungerar API och pappersläge på ett **ISK**? Den allmänna dokumentationen säger inget om just ISK.
2. **Vilka ETF:er är "ISK-eligible"?** Vid lanseringen 2025 nämndes utländska värdepapper, och lokal handel skulle komma senare. Ingen lista har hittats, varken för de 13 fonderna eller de tre i 50/30/20. `4GLD` är dessutom ett börshandlat värdepapper och ingen fond.
3. Gäller **automatisk växling** på ISK, och på vilket sätt tas den ut när kontot finansieras i SEK?
4. Gäller **EUR 0,75-avgiften** också Fixed på Euronext?
5. Behövs **marknadsdataabonnemang** för att lägga API-order på Xetra-ETF:er?
6. Vilka fonder omfattas av **programmet med avgiftsfria ETF:er**, och gäller det ISK?

## Belastning per handelsfrekvens
Se [ibkr_cost_load.md](../reports/ibkr_cost_load.md). Med Fixed, 15 punkters spread och 5 punkters slippage:

| Frekvens | 50 000 kr | 100 000 kr |
|---|---:|---:|
| Årlig ombalansering | 0,22 % | 0,12 % |
| Kvartalsvis rotation | 0,94 % | 0,68 % |
| Månadsvis rotation | 2,82 % | 2,03 % |
| Veckovis | 20,18 % | 13,31 % |
| Daglig | 48,89 % | 32,26 % |

**Strategi C:** väntar enligt beslut. Veckovis handel kostar 20 % per år på 50 000 kr, så strategin skulle behöva tjäna minst så mycket före kostnad för att gå jämnt ut. Det rättar också min tidigare uppskattning på 34–52 % per vecka, som byggde på andra antaganden. Full implementation är inte motiverad.
