# Strategi B: forskningsrapport

**Beslut: avvisa strategi B i den här konfigurationen.** Den slog varken samma fonder utan signal eller en fast 50/30/20-portfölj. Inget tyder på en nettofördel som är värd kostnaden och risken. Slutprovet från 2023 är inte använt.

Alla siffror kommer från [strategy_b_evaluation.md](../reports/strategy_b_evaluation.md), körd en gång efter att planen låstes i commit `40203da`. Perioden är 2010-12-01 till 2022-12-30, 50 000 kr, netto i SEK efter modellerade IBKR-kostnader och före skatt.

## Jämförelse
| Mått | Strategi B | Samma fonder utan signal | Fast 50/30/20 | Strategi A | Världsindex |
|---|---:|---:|---:|---:|---:|
| Slutvärde | 87 206 kr | 97 348 kr | 129 558 kr | 76 950 kr | 201 160 kr |
| CAGR | 4,69 % | 5,69 % | 8,18 % | 3,63 % | 12,13 % |
| Sharpe | 0,38 | 0,59 | 0,85 | 0,46 | 0,78 |
| Max Drawdown | 26,7 % | 18,2 % | 16,3 % | 16,9 % | 29,9 % |
| All kostnad per år | 0,95 % | 0,19 % | 0,10 % | 1,01 % | 0,03 % |
| Omsättning per år | 153 % | 10 % | 10 % | 98 % | 9 % |

50/30/20 och världsindex är jämförelser och inga godkända strategier. Vikterna valdes med kunskap om historien, och perioden var ovanligt bra för aktier och guld.

## 1. Är strategin korrekt implementerad?
**Tekniskt ja, så långt det går att kontrollera. Oberoende granskad är den inte.**
- **Separat bokföring:** egen kod utan projektets moduler gav samma slutvärde, kostnader och antal order för sju körningar, med skillnad under ett öre.
- **Look-ahead:** förvanskade framtida kurser ändrade inget tidigare.
- **Slutprovet:** förvanskade kurser i slutprovet ändrade inget. Inga affärer efter 2022-12-30.
- **Volymtak och bokföring:** inga affärer över taket. Penningflödet stämmer på öret.
- **Tester:** 152 gröna, `mypy --strict` rent på källkod och tester, ren installation godkänd.
- **Avsiktliga fel:** 22 lades in och 7 överlevde först. De ledde till nya tester, och alla fångas nu. Inget av dem var ett fel i koden.
- **Statistik:** metoderna följer planen. Samma författare skrev dock motor, revision och rapport, så ett missförstånd av en regel fångas inte.

## 2. Skapar den mervärde utöver en passiv portfölj?
**Nej.**
- **Mot samma fonder utan signal:** alfa −1,02 % per år, t −0,52, krav 2. 90-procentigt intervall för aktiv Sharpe: −0,57 till 0,39.
- **Före kostnad:** CAGR 5,84 %, alfa-t 0,10. Signalen saknar alltså tydlig fördel redan innan avgifterna.
- **Mot 50/30/20:** 3,49 procentenheter sämre per år, med större drawdown.
- **Sex av 14 kontroller underkända:** t-värde 1,34, alfa-t −0,52, drawdown 26,7 %, Deflated Sharpe 0,74, t-värde vid dubbel kostnad 1,08 och avkastning mot 50/30/20.

**Det som talar för strategin:**
- **Baslinjen hade otur med sitt parameterval.** Den ligger tredje lägst av 18. 13 av 18 val slog samma fonder utan signal, och 4 nådde t ≥ 2. Att byta till ett av dem nu vore just den efterhandsoptimering som planen förbjuder.
- **Walk-forward var bättre:** 7,54 % mot 6,63 % utan signal, över 2014-12 till 2022-11, med 5 av 8 år bättre. Men alfa-t var 0,33, och fördelen hänger på det sista året. Utan det är siffrorna 6,22 % mot 7,49 %.
- **Parameterkänsligheten är ett varningstecken:** 252 dagar utan hopp gav 7,25 %, med hopp 4,69 %. En så liten ändring ger 2,6 procentenheter, vilket mest liknar brus.

**Det avgörande:** inget av de 18 valen slog 50/30/20 eller världsindex. Bästa val gav 7,57 %, före korrigering för att det valts i efterhand.

## 3. Hur stor är kostnadskänsligheten?
**Stor, men kostnaden är inte huvudproblemet.** Varje extra kostnadsnivå tar cirka 1,1 procentenheter CAGR.

| Fall | CAGR | All kostnad per år |
|---|---:|---:|
| Noll kostnad | 5,84 % | 0 % |
| Basfall | 4,69 % | 0,95 % |
| Dubbel kostnad | 3,60 % | 1,96 % |
| Tredubbel kostnad | 2,44 % | 3,06 % |
| 25 000 kr | 4,33 % | 1,43 % |
| 100 000 kr | 5,10 % | 0,72 % |
| Tiered, Xetra | 4,97 % | 0,83 % |
| Månadsvisa beslut | 3,72 % | 1,74 % |

Totalt kostade strategin 7 155 kr, mot 1 646 kr utan signal och 999 kr för 50/30/20. Kvartalsvisa beslut valdes för kostnadens skull, och månadsvisa blev mycket sämre.

## 4. Är den realistisk att automatisera med under 100 000 kr?
**Tekniskt troligen, men det saknas skäl att göra det.** Cirka 10 order per år med medianvärde 20 000 kr klarar IBKR:s minimicourtage och kravet på hela andelar. Sedan återstår obesvarade frågor:
- **Pappersläge kräver ett finansierat konto,** enligt IBKR. Det går alltså inte att testa utan att först sätta in pengar.
- **API och pappersläge på ISK** är inte bekräftade, och inte heller att fonderna får ligga på ISK.
- **Realtidsdata** skulle kosta cirka 4 % per år på 50 000 kr, om den behövs.

Se [IBKR_COSTS.md](IBKR_COSTS.md).

## 5. Behålla, avvisa eller undersöka vidare?
**Avvisa.** Planen är låst och ska inte justeras på samma data. Parameterresultaten är inget skäl att fortsätta, eftersom de inte klarar jämförelsen mot 50/30/20. Slutprovet används inte, eftersom inget har kvalificerat sig till det.

## 6. Vad bör prioriteras härnäst?
Sju signalhypoteser har nu avvisats, och den här historiken är förbrukad för fler försök. **Min rekommendation är att sluta leta signaler på den här datan och i stället undersöka den enkla fasta portföljen på samma nivå av noggrannhet:**
1. **Få svar från IBKR** på de sex frågorna i `IBKR_COSTS.md`. Allt praktiskt hänger på om fonderna får ligga på ISK.
2. **Lägg in ISK-skatt** i plattformen, eftersom nettot efter skatt är det som spelar roll.
3. **Testa hur känslig 50/30/20 är för vikterna, fonderna och startdatum.** Syftet är att se hur beroende resultatet är av guld och av perioden, inte att hitta bästa vikt.
4. **Lås en plan för en passiv portfölj** och kör därefter slutprovet en gång.
5. **Stäng Strategi C.** Veckovis handel skulle kosta cirka 20 % per år på 50 000 kr, så en implementation är inte motiverad.

## Vad resultatet inte visar
- Att momentum inte finns. Tolv år, 13 fonder och små konton säger bara att den inte gav någon försvarbar fördel här.
- Att 50/30/20 eller världsindex fungerar framåt. De har inte klarat något låst test.
- Något om skatt. Alla siffror är före ISK-schablon.

## Antaganden som inte är verifierade
Spread och slippage är egna uppskattningar. Dagens prislista används på hela historien. Data kommer från Yahoo utan licens. Fonderna finns kvar i dag och valdes i efterhand, och författaren kände till historien. Detaljer finns i [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).
