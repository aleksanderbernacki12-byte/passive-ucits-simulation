# Strategi B: utvärdering, cross-sectional momentum på ETF:er

**Data:** REAL MARKET DATA. **Snapshot:** `20261103T190013`. **Kod:** `006bbb58cce655c3`.
**Period:** 2010-12-01 till 2022-12-30. Slutprovet är inte använt. Nettosiffror i SEK efter modellerade IBKR-kostnader, före skatt.

**Avvisad: minst en låst kontroll underkändes.**

| Kontroll | Krav | Värde | Utfall |
|---|---|---:|---|
| t-värde över T-bill | ≥ 2 | 1,34 | **Underkänd** |
| Alfa-t mot samma universum utan signal | ≥ 2 | -0,52 | **Underkänd** |
| Max Drawdown | < 25 % | 26,66 % | **Underkänd** |
| Deflated Sharpe, 32 försök | ≥ 0,95 | 0,74 | **Underkänd** |
| All kostnad per år, 50 000 kr | ≤ 1 % | 0,95 % | Godkänd |
| Parameterval över T-bill | ≥ 67 % | 100,00 % | Godkänd |
| Parameterval över samma universum utan signal | ≥ 67 % | 72,22 % | Godkänd |
| t-värde vid dubbel kostnad | ≥ 2 | 1,08 | **Underkänd** |
| Över T-bill per år, träning | > 0 | 2,98 % | Godkänd |
| Över T-bill per år, validering | > 0 | 10,03 % | Godkänd |
| CAGR över fast 50/30/20 | > 0 | -3,49 % | **Underkänd** |
| Walk-forward över T-bill per år | > 0 | 8,43 % | Godkänd |
| Walk-forward CAGR över utan signal | > 0 | 0,91 % | Godkänd |
| Testår över utan signal | ≥ 50 % | 62,50 % | Godkänd |

## Jämförelse, hela utvecklingsperioden

| Mått | Strategi B | Samma universum utan signal | Fast 50/30/20 | Strategi A | Världsindex |
|---|---:|---:|---:|---:|---:|
| Slutvärde (kr) | 87 206 | 97 348 | 129 558 | 76 950 | 201 160 |
| CAGR | 4,69 % | 5,69 % | 8,18 % | 3,63 % | 12,13 % |
| Volatilitet | 13,90 % | 9,79 % | 9,37 % | 7,95 % | 15,84 % |
| Sharpe över T-bill | 0,38 | 0,59 | 0,85 | 0,46 | 0,78 |
| t-värde över T-bill | 1,34 | 2,06 | 3,00 | 1,61 | 2,73 |
| Max Drawdown | 26,66 % | 18,15 % | 16,31 % | 16,88 % | 29,94 % |
| Längsta tid under topp (dagar) | 1 115 | 576 | 451 | 1 115 | 564 |
| Snittexponering | 98,74 % | 95,45 % | 95,76 % | 71,39 % | 99,80 % |
| Order | 119 | 46 | 24 | 180 | 2 |
| Omsättning per år | 153,02 % | 10,02 % | 10,21 % | 98,10 % | 9,27 % |
| Courtage och växling (kr) | 4 157 | 1 428 | 757 | 5 617 | 203 |
| Spread och slippage (kr) | 2 999 | 218 | 242 | 1 891 | 251 |
| All kostnad per år | 0,95 % | 0,19 % | 0,10 % | 1,01 % | 0,03 % |

Mot samma universum utan signal: alfa -1,02 % per år, t -0,52, beta 1,10.
Mot fast 50/30/20: alfa -2,93 % per år, t -1,38, beta 1,02.
Sharpe, 90 % blockbootstrap: -0,01 till 1,04. Aktiv Sharpe mot utan signal: -0,57 till 0,39.
Deflated Sharpe räknar 32 försök men bygger på spridningen i ett rutnät med liknande val, så den är en övre gräns.

## Delperioder

| Period och mått | Strategi B | Samma universum utan signal | Fast 50/30/20 | Strategi A | Världsindex |
|---|---:|---:|---:|---:|---:|
| Träning: över T-bill per år | 2,98 % | 5,09 % | 7,10 % | 3,22 % | 11,21 % |
| Träning: Sharpe | 0,22 | 0,53 | 0,80 | 0,41 | 0,76 |
| Träning: Max Drawdown | 26,66 % | 16,10 % | 11,01 % | 16,88 % | 21,13 % |
| Validering: över T-bill per år | 10,03 % | 7,13 % | 9,86 % | 4,55 % | 14,68 % |
| Validering: Sharpe | 0,71 | 0,69 | 0,96 | 0,56 | 0,82 |
| Validering: Max Drawdown | 22,41 % | 18,15 % | 16,31 % | 15,30 % | 29,94 % |

## Walk-forward

Parametrar väljs på fyra års träning och används på nästa år. Hela kedjan körs i samma motor.

| Testår | Vald lookback / hopp / antal | Strategi | Utan signal | Fast 50/30/20 |
|---|---|---:|---:|---:|
| 2014-12-01 till 2015-11-30 | 189 / 21 / 3 | 8,67 % | 8,43 % | 10,70 % |
| 2015-12-01 till 2016-11-30 | 252 / 0 / 4 | -4,32 % | 7,54 % | 9,59 % |
| 2016-12-01 till 2017-11-30 | 126 / 0 / 4 | 9,90 % | 7,09 % | 6,02 % |
| 2017-12-01 till 2018-11-30 | 189 / 0 / 4 | -0,28 % | 3,88 % | 6,62 % |
| 2018-12-01 till 2019-11-30 | 126 / 0 / 3 | 19,20 % | 13,21 % | 18,45 % |
| 2019-12-01 till 2020-11-30 | 126 / 0 / 4 | -5,10 % | -1,05 % | 2,44 % |
| 2020-12-01 till 2021-11-30 | 189 / 0 / 3 | 18,40 % | 14,11 % | 16,43 % |
| 2021-12-01 till 2022-11-30 | 189 / 0 / 3 | 17,20 % | 0,74 % | 1,38 % |

| Mått utanför träning | Walk-forward | Låst baslinje | Utan signal | Fast 50/30/20 | Strategi A | Världsindex |
|---|---:|---:|---:|---:|---:|---:|
| Slutvärde (kr) | 88 691 | 75 392 | 82 982 | 98 347 | 66 212 | 126 154 |
| CAGR | 7,54 % | 5,35 % | 6,63 % | 8,81 % | 3,57 % | 12,36 % |
| Volatilitet | 13,94 % | 14,55 % | 10,09 % | 9,79 % | 8,34 % | 16,68 % |
| Sharpe över T-bill | 0,61 | 0,45 | 0,71 | 0,93 | 0,49 | 0,79 |
| t-värde över T-bill | 1,73 | 1,27 | 2,01 | 2,65 | 1,40 | 2,25 |
| Max Drawdown | 23,67 % | 27,52 % | 17,83 % | 16,32 % | 15,39 % | 29,88 % |
| All kostnad per år | 1,12 % | 1,00 % | 0,25 % | 0,12 % | 1,00 % | 0,05 % |

Walk-forward mot utan signal: alfa 0,78 % per år, t 0,33.

## Parameterstabilitet

Rutnätet mäter känslighet. Ingen vinnare väljs här.

| Lookback | Hopp | Antal | CAGR | Sharpe | Max Drawdown | All kostnad per år |
|---:|---:|---:|---:|---:|---:|---:|
| 126 | 0 | 2 | 3,74 % | 0,30 | 29,31 % | 1,39 % |
| 126 | 0 | 3 | 5,64 % | 0,45 | 24,39 % | 1,24 % |
| 126 | 0 | 4 | 5,88 % | 0,49 | 26,03 % | 1,27 % |
| 126 | 21 | 2 | 6,63 % | 0,49 | 26,98 % | 1,19 % |
| 126 | 21 | 3 | 7,13 % | 0,56 | 23,07 % | 1,16 % |
| 126 | 21 | 4 | 7,40 % | 0,60 | 24,17 % | 1,15 % |
| 189 | 0 | 2 | 6,24 % | 0,49 | 21,60 % | 0,97 % |
| 189 | 0 | 3 | 7,24 % | 0,58 | 23,82 % | 0,88 % |
| 189 | 0 | 4 | 7,57 % | 0,62 | 20,07 % | 0,90 % |
| 189 | 21 | 2 | 6,30 % | 0,47 | 31,09 % | 0,94 % |
| 189 | 21 | 3 | 6,96 % | 0,56 | 26,77 % | 0,87 % |
| 189 | 21 | 4 | 5,80 % | 0,48 | 25,72 % | 0,90 % |
| 252 | 0 | 2 | 5,48 % | 0,42 | 31,94 % | 0,89 % |
| 252 | 0 | 3 | 7,25 % | 0,58 | 22,86 % | 0,77 % |
| 252 | 0 | 4 | 6,60 % | 0,55 | 21,46 % | 0,80 % |
| 252 | 21 | 2 | 3,33 % | 0,28 | 29,56 % | 1,04 % |
| 252 | 21 | 3 | 4,69 % | 0,38 | 26,66 % | 0,95 % |
| 252 | 21 | 4 | 5,94 % | 0,48 | 25,12 % | 0,80 % |

## Kostnadskänslighet

| Kostnad | CAGR | Sharpe | t-värde | Alfa-t mot utan signal | All kostnad per år |
|---:|---:|---:|---:|---:|---:|
| 0 x | 5,84 % | 0,46 | 1,61 | 0,10 | 0,00 % |
| 1 x | 4,69 % | 0,38 | 1,34 | -0,52 | 0,95 % |
| 2 x | 3,60 % | 0,31 | 1,08 | -1,07 | 1,96 % |
| 3 x | 2,44 % | 0,23 | 0,80 | -1,66 | 3,06 % |

| Fall | CAGR | Sharpe | All kostnad per år | Order | Avvisade order |
|---|---:|---:|---:|---:|---:|
| 25 000 kr | 4,33 % | 0,36 | 1,43 % | 118 | 0 |
| 100 000 kr | 5,10 % | 0,41 | 0,72 % | 121 | 0 |
| Profil `fixed` | 4,69 % | 0,38 | 0,95 % | 119 | 0 |
| Profil `tiered_xetra` | 4,97 % | 0,40 | 0,83 % | 119 | 0 |
| Profil `tiered_euronext` | 4,91 % | 0,40 | 0,88 % | 119 | 0 |
| Månadsvisa beslut | 3,72 % | 0,32 | 1,74 % | 214 | 2 |
| Fylld till stängningskurs | 4,78 % | 0,39 | 0,95 % | 119 | 0 |

## Tid i varje fond

| Fond | Andel av dagarna |
|---|---:|
| US (IUSA.DE) | 57,87 % |
| EUROPE_SMALL (EXSE.DE) | 35,06 % |
| GOLD (4GLD.DE) | 33,86 % |
| PROPERTY (IQQ6.DE) | 30,69 % |
| US_TREASURY (IUSM.DE) | 29,69 % |
| ASIA_EX_JAPAN (IQQF.DE) | 29,05 % |
| JAPAN (IQQJ.DE) | 20,78 % |
| EUROPE (EXSA.DE) | 20,68 % |
| EM (EUNM.DE) | 18,68 % |
| COMMODITIES (EXXY.DE) | 13,25 % |
| GERMAN_GOVT (EXHA.DE) | 6,14 % |
| EURO_CORP (EUN5.DE) | 4,14 % |
| EURO_INFLATION (IBCI.DE) | 0,00 % |
