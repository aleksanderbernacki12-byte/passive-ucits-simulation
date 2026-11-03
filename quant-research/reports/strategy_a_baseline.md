# Strategi A: Baslinje, tidsseriemomentum

**Data:** REAL MARKET DATA. **Snapshot:** `20261103T155101`.
**Period:** 2010-12-01 till 2022-12-30. Slutprovet är inte använt.
**Kod:** `c6db8500e271ad5b`. Figurerna är nettosiffror i SEK efter modellerade handelskostnader, före skatt.

## Utfall i obligatoriska kontroller

**Avvisad: minst en kontroll underkändes.**

| Kontroll | Värde | Utfall |
|---|---:|---|
| t-värde över T-bill | 1.6489 | **Underkänd** |
| Alfa-t mot samma portfölj utan signal | -0.7851 | **Underkänd** |
| Max Drawdown | 0.1531 | Godkänd |
| Deflated Sharpe | 0.9712 | Godkänd |
| Courtage och växling per år av kapitalet | 0.0085 | Godkänd |
| Andel parameterval över T-bill | 1.0000 | Godkänd |
| t-värde vid dubbel kostnad | 1.0936 | **Underkänd** |
| Över T-bill i träningsperioden | 0.0333 | Godkänd |
| Över T-bill i valideringsperioden | 0.0448 | Godkänd |

## Jämförelse

| Mått | Strategi A | Samma portfölj utan signal | Enbart världsindex |
|---|---:|---:|---:|
| Slutvärde (SEK) | 77 436 | 97 452 | 201 222 |
| CAGR | 3.69 % | 5.67 % | 12.13 % |
| Volatilitet | 7.89 % | 9.27 % | 15.84 % |
| Sharpe över T-bill | 0.47 | 0.61 | 0.78 |
| Sortino | 0.67 | 0.87 | 1.10 |
| Max Drawdown | 15.31 % | 17.09 % | 29.94 % |
| Calmar | 0.24 | 0.33 | 0.41 |
| Längsta tid under topp (dagar) | 1100 | 888 | 564 |
| Snittexponering | 71.42 % | 92.56 % | 99.81 % |
| Avkastning per exponering | 5.17 % | 6.13 % | 12.16 % |
| Order | 179 | 87 | 2 |
| Avslutade positioner | 51 | 5 | 1 |
| Vinstandel per position | 47.06 % | 100.00 % | 100.00 % |
| Snitt per position | 2.32 % | 20.70 % | 303.32 % |
| Profit Factor | 2.84 | inf | inf |
| Omsättning per år | 98.04 % | 25.91 % | 9.27 % |
| Kostnader totalt (SEK) | 6 348 | 3 004 | 141 |
| Courtage och växling per år av kapitalet | 0.85 % | 0.35 % | 0.01 % |
| Spread och slippage totalt (SEK) | 1 899 | 552 | 251 |
| All kostnad per år av kapitalet | 1.10 % | 0.42 % | 0.03 % |
| t-värde över T-bill | 1.65 | 2.15 | 2.74 |

Mot samma portfölj utan signal: alfa -0.65 % per år, alfa-t -0.79, beta 0.76.
Sharpe, 90 % blockbootstrap: 0.04 till 1.18. Deflated Sharpe: 0.971 med 9 parameterval.

## Delperioder

| Period | Över T-bill per år | Sharpe | t-värde | Max Drawdown |
|---|---:|---:|---:|---:|
| Träning | 3.33 % | 0.43 | 1.22 | 15.31 % |
| Validering | 4.48 % | 0.55 | 1.12 | 15.20 % |

## Parameterkänslighet

Ingen vinnare väljs här.

| Lookback | Risk per tillgång | Över T-bill per år | Sharpe | Max Drawdown |
|---:|---:|---:|---:|---:|
| 126 | 2.00 % | 3.00 % | 0.52 | 11.11 % |
| 126 | 3.00 % | 4.03 % | 0.53 | 13.98 % |
| 126 | 4.00 % | 4.62 % | 0.53 | 17.09 % |
| 189 | 2.00 % | 2.82 % | 0.45 | 13.99 % |
| 189 | 3.00 % | 3.73 % | 0.45 | 17.50 % |
| 189 | 4.00 % | 4.19 % | 0.47 | 18.33 % |
| 252 | 2.00 % | 2.72 % | 0.46 | 12.06 % |
| 252 | 3.00 % | 3.71 % | 0.47 | 15.31 % |
| 252 | 4.00 % | 4.44 % | 0.50 | 17.42 % |

## Kostnadsstress

| Kostnad | CAGR | Sharpe | t-värde | Kostnad per år |
|---:|---:|---:|---:|---:|
| 0 x | 4.86 % | 0.61 | 2.14 | 0.00 % |
| 1 x | 3.69 % | 0.47 | 1.65 | 0.85 % |
| 2 x | 2.37 % | 0.31 | 1.09 | 1.87 % |
| 3 x | 0.97 % | 0.14 | 0.48 | 2.97 % |

## Kapital och kostnadsprofil

| Fall | CAGR | Sharpe | Kostnad per år | Avvisade order |
|---|---:|---:|---:|---:|
| 25 000 SEK | 3.01 % | 0.39 | 1.64 % | 5 |
| 100 000 SEK | 4.06 % | 0.52 | 0.47 % | 4 |
| Profil `api_flat_fee` | 3.69 % | 0.47 | 0.85 % | 3 |
| Profil `manual_low_percentage` | 3.52 % | 0.45 | 0.98 % | 3 |
| Kontanter ger T-bill-ränta | 3.79 % | 0.48 | 0.86 % | 3 |

## Så ska resultatet läsas

- En baslinje är ingen validering, och slutprovet återstår.
- Deflated Sharpe räknar bara parametervalen här, som liknar varandra, och inte tidigare projekts försök. Den är därför en övre gräns för hur starkt beviset är.
- Historiken är redan känd från tidigare projekt, så perioden är inte helt oberoende.
- Kostnadskontrollen är låst till courtage och växling. Räknat med spread och slippage är kostnaden högre, se raden "All kostnad" och `docs/AUDIT.md`.
- Kostnadsprofilen `api_flat_fee` är frusen för den här körningen. De verifierade IBKR-kostnaderna finns i `docs/IBKR_COSTS.md`.
