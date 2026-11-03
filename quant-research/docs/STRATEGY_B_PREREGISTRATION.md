# Strategi B: låst plan

**Låst före första körningen.** Inga avkastningar för de nya fonderna har beräknats när den här filen committas. Fonderna valdes på noteringsdatum, volym och namn. Alla värden finns i `config/strategy_b.toml`.

**Inte helt förutsättningslöst:** två fonder (`EXSA`, `4GLD`) finns också i Strategi A, och projektet `multi-asset-research` testade en liknande idé på USA-noterade fonder och avvisade den med alfa-t 1,25. Författaren känner också till marknadshistorien.

## Hypotes
Fonder som gått starkast relativt andra under det senaste året fortsätter i snitt att gå bättre under nästa kvartal, så mycket att det ger mervärde **efter kostnader** mot samma universum utan rangordning.

**Nollhypotes:** ingen nettofördel. Att strategin avvisas är ett fullt giltigt utfall.

## Regler
| Del | Regel |
|---|---|
| Universum | 13 fonder på Xetra i EUR, se tabellen nedan |
| Urval | Första kurs senast 2010-06-30, högst 25 % dagar utan volym 2011–2013, median minst EUR 25 000 per dag 2011–2013, en fond per korg |
| Signal | Totalavkastning i SEK över 252 handelsdagar, utan de senaste 21 |
| Portfölj | Lika vikt i de 3 starkaste, alltid investerad. Lika värden avgörs på namn |
| Beslut | Sista handelsdagen i februari, maj, augusti och november |
| Utförande | Nästa handelsdags öppning, hela andelar, avvikelseband 25 %, minsta order 500 kr, högst 10 % av dagens volym |
| Kostnad | IBKR Fixed, 0,03 % växling, 5 punkter slippage, antagen spread |
| Konto | 50 000 kr, ingen ränta på kontanter, ingen skatt |

**Kvartalsvis:** valt från kostnadsberäkningen, där månadsvis rotation kostar 2,8 % per år på 50 000 kr. Månadsvis redovisas bara som känslighet.

| Korg | Fond | Ticker |
|---|---|---|
| USA | iShares Core S&P 500 | IUSA.DE |
| Europa | iShares STOXX Europe 600 | EXSA.DE |
| Europa småbolag | iShares STOXX Europe Small 200 | EXSE.DE |
| Japan | iShares MSCI Japan | IQQJ.DE |
| Asien utom Japan | iShares MSCI AC Far East ex-Japan | IQQF.DE |
| Tillväxtmarknader | iShares MSCI EM | EUNM.DE |
| Tyska statsobligationer | iShares eb.rexx Government Germany | EXHA.DE |
| Företagsobligationer EUR | iShares Core € Corp Bond | EUN5.DE |
| Inflationsskyddat EUR | iShares € Inflation Linked Govt Bond | IBCI.DE |
| USA:s statsobligationer | iShares $ Treasury Bond 7-10yr | IUSM.DE |
| Guld | Xetra-Gold | 4GLD.DE |
| Råvaror | iShares Diversified Commodity Swap | EXXY.DE |
| Fastigheter | iShares Developed Markets Property Yield | IQQ6.DE |

**Bortvalda på likviditet:** SXR8 och SXR1 (Pacific), EUNN och IJPA (Japan), EUNH (för universumet), SXRM. En bred fond för euroländernas statsobligationer klarade inte reglerna, så korgen är tyska statsobligationer.

## Jämförelser
| Jämförelse | Exakt definition |
|---|---|
| Samma universum utan signal | Lika vikt i alla fonder med tillräcklig historik, samma beslut, band och kostnader |
| Fast 50/30/20 | 50 % WORLD (IWDA.AS), 30 % EURO_GOVT (EUNH.DE), 20 % GOLD (4GLD.DE). Köps på samma dag som övriga. Ombalanseras till målvikt med beslut sista handelsdagen i december och affär nästa handelsdags öppning, utan band. Minsta order 500 kr gäller |
| Strategi A | Oförändrade regler och fonder, 252/63/3 %/30 %, månadsvis, körd med IBKR-kostnader på samma data |
| Världsindex | WORLD (IWDA.AS), köpt en gång. Är en fond och inget index |

## Kontroller
Alla måste klaras. Efter körningen ändras inget av detta.

| Kontroll | Krav |
|---|---|
| t-värde över T-bill, netto | ≥ 2 |
| Alfa-t mot samma universum utan signal | ≥ 2 |
| Max Drawdown | < 25 % |
| Deflated Sharpe, 32 räknade försök | ≥ 0,95 |
| All kostnad per år vid 50 000 kr, med spread och slippage | ≤ 1 % |
| Andel av rutnätet över T-bill | ≥ 67 % |
| Andel av rutnätet över samma universum utan signal | ≥ 67 % |
| t-värde över T-bill vid dubbel kostnad | ≥ 2 |
| Över T-bill i både träning och validering | > 0 |
| CAGR över fast 50/30/20 | > 0 |
| Walk-forward över T-bill | > 0 |
| Walk-forward CAGR över samma universum utan signal | > 0 |
| Andel testår över samma universum utan signal | ≥ 50 % |

**Rutnät:** lookback 126, 189, 252. Hopp 0, 21. Antal 2, 3, 4. Mäter känslighet och väljer ingen vinnare.

**Walk-forward:** fyra års träning, ett års test, 8 testår från 2014-12-01 till 2022-11-30. Högst Sharpe i träning väljs. Hela kedjan körs i samma motor med kostnader.

## Beslutsregel
- **Någon kontroll underkänd:** strategin avvisas i den här konfigurationen och justeras inte på samma data.
- **Alla kontroller godkända:** undersöks vidare. Slutprovet körs inte i det här uppdraget, och kriterierna för det låses separat.
- **Slutprovet 2023-01-01 till 2026-10-30:** används inte, oavsett utfall.

## Rättelse efter låsningen
Texten sa först "fyra fonder" i tidigare försök, vilket var fel. Två kan beläggas. Reglerna, fonderna och kontrollerna är oförändrade sedan `40203da`.
