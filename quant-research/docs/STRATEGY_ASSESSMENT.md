# Strategibedömning

**Datum:** 2026-11-03. Bedömningen av Strategi A uppdaterades efter baslinjen, som är markerad nedan.

## Slutsats
Ingen strategi har visat förväntad lönsamhet under de här villkoren. Prioriteringen gäller vad som är värt att testa, inte vad som väntas fungera. Den enkla jämförelsen är en fast billig portfölj: den behöver ingen signal, och en strategi måste slå den för att motivera sitt arbete.

| Rang | Strategi | Skäl |
|---:|---|---|
| Jämförelse | Fast, billig portfölj | Lägst kostnad och komplexitet. Inget test av skicklighet. |
| 1 | B på UCITS-ETF:er | Starkast forskning, och går att testa utan överlevarbias på aktienivå. Få tillgångar begränsar den. |
| 2 | A, varianter | Baslinjen är avvisad. Bara värd att återuppta med ny data, inte genom justering. |
| 3 | Lågvolatilitet eller faktor-ETF | Ingen aktiv handel, men kort historik i UCITS-format och faktorrisk i stället för edge. |
| 4 | B på enskilda aktier | Historiska indexmedlemmar saknas, så resultat kan inte kallas opartiska. |
| 5 | C, kort mean reversion | Kostnaderna är troligen avgörande med det här kapitalet. |

## Bevisläge
**Verifierat:** bibliografin eller huvudfyndet bekräftat i en sökning 2026-11-03. **Ur minnet:** inte verifierat här, och inga detaljer ska bygga på det.

| Källa | Innehåll | Status |
|---|---|---|
| [Moskowitz, Ooi, Pedersen (2012), JFE 104(2)](https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250) | Avkastning kvarstår 1–12 månader i terminer, med delvis omsvängning | Verifierat |
| [Huang, Li, Wang, Zhou (2020), JFE 135(3)](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794) | Svagt stöd per tillgång, och strategin liknar en regel baserad på historiskt medelvärde | Verifierat |
| [Hurst, Ooi, Pedersen (2017), JPM](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing) | Trendföljning över mycket lång tid. Från en kapitalförvaltare med intresse i frågan. | Verifierat |
| [Daniel, Moskowitz (2016), JFE 122(2)](https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:221-247) | Momentum kan drabbas av sällsynta, ihållande förlustperioder | Verifierat, delvis via arbetsversion |
| [Novy-Marx, Velikov (2016), RFS 29(1)](https://www.nber.org/papers/w20721) | Kostnader sänker anomalier, och en köp/håll-zon är effektiv | Verifierat |
| [Bailey, López de Prado (2014), JPM 40(5)](https://papers.ssrn.com/abstract=2460551) | Deflated Sharpe | Verifierat. Formeln bygger på andrahandskällor. |
| [Barber, Odean (2000), JF 55(2)](https://faculty.haas.berkeley.edu/odean/papers/returns/Returns.html) | Hushåll som handlade mest fick sämst nettoavkastning | Verifierat |
| Jegadeesh, Titman (1993), JF | Aktiemomentum över 3–12 månader | Ur minnet |
| Jegadeesh (1990), JF, och Lehmann (1990), QJE | Kortsiktig omsvängning | Ur minnet |
| Nagel (2012), RFS | Omsvängning som ersättning för likviditet | Ur minnet |
| Harvey, Liu, Zhu (2016), RFS | Högre t-gränser vid många tester | Ur minnet |

**Våra egna försök:** fem tidigare förregistrerade tester på krypto, råvaror och flera tillgångsslag gav NO-GO. De räknas inte in i Deflated Sharpe men gör att bevisen här bör läsas strängare.

## Strategi A: Tidsseriemomentum
- **Ekonomiskt skäl:** trög informationsspridning, flockbeteende och riskpremier är förslag. Bevisen är omstridda, se Huang m.fl.
- **Data:** dagskurser med utdelningar, valutakurs och kort ränta. Finns.
- **Utförande:** enkelt. Månadsvis, få order och ingen blankning.
- **Risk:** snabba omsvängningar, långa perioder utan trend, samtidiga fall.
- **Kostnadskänslighet:** måttlig. Fast avgift slår hårt mot små order.
- **Genomförbarhet:** god. Forskningen bygger dock på många terminer med blankning, medan vi har fem ETF:er utan blankning.
- **Bevis:** medelhög i bred form, låg i den här formen.
- **Efter baslinjen:** avvisad, se `reports/strategy_a_baseline.md`. Signalen slog inte samma portfölj utan signal.

## Strategi B: Tvärsnittsmomentum

**Status 2026-11-03:** testad och avvisad, se [rapporten](STRATEGY_B_REPORT.md). Texten nedan skrevs före testet.
- **Ekonomiskt skäl:** underreaktion och flockbeteende är förslag. Bevisen är bredare än för A.
- **Data:** aktier kräver historiska indexmedlemmar, som vi saknar. ETF:er kräver bara kurser.
- **Utförande:** enkelt på ETF:er. Aktier kräver fler och mindre order.
- **Risk:** momentumkrascher, koncentration, sektorsamling.
- **Kostnadskänslighet:** hög på aktier. Köp/håll-zon minskar den.
- **Genomförbarhet:** på ETF:er rimlig. Med under 100 000 kronor räcker kapitalet till få aktier, och aktieresultat skulle bära överlevarbias.
- **Bevis:** hög för aktier, lägre för få breda ETF:er. Multi-asset-testet i det tidigare projektet visade ingen säker fördel.

## Strategi C: Kort mean reversion

**Status 2026-11-03:** inte empiriskt testad och inte implementerad. Texten nedan är en bedömning före test. Kostnadsberäkningen finns i [IBKR_COSTS.md](IBKR_COSTS.md).
- **Ekonomiskt skäl:** ersättning för att ge likviditet är det mest trovärdiga skälet. En privatperson köper dock likviditet snarare än säljer den.
- **Data:** dagsdata räcker för ett första test, men öppningskurser från Yahoo är svaga.
- **Utförande:** kräver hög disciplin och bra pris vid varje handel.
- **Risk:** köp i fallande marknader och fall som fortsätter.
- **Kostnadskänslighet:** avgörande. Se räkneexemplet nedan.
- **Genomförbarhet:** låg.
- **Bevis:** forskningen pekar mest på aktier och intradagsnivå, och resultaten är starkt beroende av kostnader.

**Räkneexempel:** 50 000 kronor i fem positioner om 10 000 kronor. Med fast avgift 33 kronor är köp och sälj 0,66 % av positionen. Omsatt varje vecka blir det 52 × 0,66 % ≈ 34 % per år, före spread. Med 0,25 % courtage och 0,25 % växling per sida blir det 52 × 1 % = 52 %. Siffrorna är antaganden men visar storleksordningen.

## Andra strategier
- **Fast billig portfölj:** bäst utgångspunkt för den som inte kan visa en edge. Se projektets `NETTO_SEK_UCITS_REPORT.md`.
- **Lågvolatilitet eller faktorfonder:** ger exponering utan handel, men testas inte här än.
- **Händelsedrivet eller intradag:** utesluts av kapital, data och krav på utförande.

## Mäklarvillkor

**Status 2026-11-03:** ersatt för IBKR av [IBKR_COSTS.md](IBKR_COSTS.md), som bygger på officiella prislistor. Texten nedan skrevs före det.
Datum 2026-11-03. Prislistorna kunde inte hämtas direkt (403 respektive tomt svar), så uppgifterna kommer från andrahandskällor och **måste verifieras**.

- **Avanza:** [jämförelsesida](https://isk-guiden.se/avanza-recension/) anger 0,25 % med minst 1 krona i Mini och [0,25 % valutaväxling](https://isk-guiden.se/avanza-vs-nordnet/). Jag hittade [ingen officiell handels-API](https://awesome.ecosyste.ms/projects/github.com%2Fvmorsell%2Favanza-sdk-go), bara inofficiella bibliotek. De används inte här.
- **Interactive Brokers:** [ISK sedan 2025](https://www.placera.se/pressmeddelanden/interactive-brokers-group-a-interactive-brokers-launches-tax-efficient-investment-savings-account-isk-in-sweden-20250930), [cirka 3 EUR per order för västeuropeiska värdepapper](https://www.interactivebrokers.co.jp/en/pricing/commissions-stocks-europe.php?re=europe), och [cirka 0,03 % vid automatisk växling](https://quantroutine.com/brokers/interactive-brokers-currency-conversion-guide/). API och pappersläge är inte bekräftade i den här granskningen.
- **USA-noterade ETF:er:** antas inte vara tillgängliga, enligt uppdraget. Alla instrument är noterade i Europa.

**Konsekvens:** automation talar för en API-mäklare med fast avgift, vilket är dyrt för små order. Båda profilerna modelleras.
