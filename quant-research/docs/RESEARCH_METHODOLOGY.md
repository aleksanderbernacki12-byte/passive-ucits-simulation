# Forskningsmetod

## Perioder
| Period | Datum | Användning |
|---|---|---|
| Träning | 2010-12-01 till 2018-12-31 | Forskning |
| Validering | 2019-01-01 till 2022-12-31 | Forskning |
| Slutprov | 2023-01-01 till 2026-10-30 | Oanvänt, och bara en körning |

**Slutprovet är inte helt rent.** Kursrörelserna är kända från tidigare projekt i samma repo och från allmän kännedom. Det enda helt oberoende testet är data efter att reglerna låsts, i pappersläge.

## Hur ett försök går till
1. Universum, parametrar och kriterier skrivs i `config/` före körning.
2. En baslinje väljs i förväg. Parameterrutnätet mäter känslighet och väljer ingen vinnare.
3. Alla körningar loggas i `experiments/registry.jsonl`, även misslyckade.
4. En avvisad strategi justeras inte på samma data.

## Steg 1: obligatoriska kontroller
Från `config/research.toml`, fastställda före första körningen på riktig data. Alla måste klaras.

| Kontroll | Krav |
|---|---|
| t-värde över T-bill, netto | ≥ 2,0 |
| Alfa-t mot samma portfölj utan signal | ≥ 2,0 |
| Max Drawdown | < 25 % |
| Deflated Sharpe | ≥ 0,95 |
| Kostnad per år av kapitalet | ≤ 1 % |
| Andel parameterval över T-bill | ≥ 67 % |
| t-värde vid dubbel kostnad | ≥ 2,0 |
| Över T-bill i träning och validering | > 0 i båda |

På 12,1 år motsvarar t = 2 en Sharpe på cirka 0,58. Om en strategis verkliga Sharpe är lägre kommer den ofta att avvisas, även om den har en svag fördel. Det är ett medvetet val.

**Svagheter i kontrollerna:** Deflated Sharpe räknar bara rutnätets val och inte tidigare projekt, och valen liknar varandra. Kravet är därför svagt, och t-värdena väger tyngre.

**Nya kriterier före slutprovet:** ska läggas till innan det körs. Minst positiv avkastning över T-bill och Max Drawdown under 25 %. Med knappt fyra års data kan slutprovet bara avslöja fel, inte bevisa en edge.

## Kontroller för Strategi B
Strategi B har egna, strängare kontroller, låsta i `STRATEGY_B_PREREGISTRATION.md`. Skillnaden är att kostnaden räknar med spread och slippage, och att jämförelser mot 50/30/20 och walk-forward ingår.

## Steg 2: viktad jämförelse
Används bara om minst två strategier klarar steg 1, och är inte implementerad än. Föreslagna vikter är rimliga, med en invändning: risk-justerad avkastning och nedsiderisk överlappar. Normaliseringen ska bestämmas före resultaten. Att vinna rankningen betyder inte att en strategi passar för riktiga pengar.

## Nyckeltal
- **Sharpe och Sortino:** dagligen över T-bill, faktor 252.
- **T-bill:** Riksbankens 3-månadersränta, föregående dags värde, faktiska dagar / 365.
- **CAGR:** faktiska kalenderdagar / 365,25.
- **Alfa:** månadsvis OLS mot jämförelseportföljen.
- **Portfölj mot positioner:** Profit Factor och vinstandel avser avslutade positioner, resten kontot.
- **Bootstrap:** block om 12 månader, med fast slumpfrö.

## Kända metodval
Baslinjen är inte optimerad, och kontanter ger ingen ränta som standard eftersom det inte är säkert att ett konto ger någon. Fallet med ränta redovisas separat.
