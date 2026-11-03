# Plan för granskning av 50/30/20

**Låst före första körningen.** Alla värden finns i `config/portfolio_robustness.toml`. Jag känner redan till några resultat: 8,18 % CAGR och Sharpe 0,85 för 50/30/20, 12,13 % för världsindex och 5,69 % för 13-fondersportföljen. Planen är alltså inte förutsättningslös.

**Portföljen är en kandidat vald i efterhand, inte en godkänd strategi.** Inget rutnät väljer en vinnare. Slutprovet från 2023 används inte.

## Grundfall
50 000 kr, IBKR Fixed, hela andelar, beslut sista handelsdagen i december, affär nästa handelsdags öppning, inget band, minsta order 500 kr, högst 10 % av dagens volym. Period 2010-12-01 till 2022-12-30.

## Frågor och exakta test
| Fråga | Test |
|---|---|
| Vikter | Aktier 30–70 %, guld 0–30 % i steg om 10, resten obligationer. 20 punkter |
| Instrument | Tio byten, en del i taget |
| Startdatum | Start varje december 2010–2018, slut 2022-12-30. Rullande 5 år |
| Guld | Fyra motfaktiska portföljer och uppdelning av vinsten i kronor per fond |
| Valuta | Samma körning med EUR/SEK fryst på startkursen |
| Ombalansering | Sju regler från aldrig till månadsvis |
| Kostnader | 0–3 gånger, 25 000–100 000 kr, tre avgiftsprofiler |
| Risk | Drawdown, Sortino, månadsförlust, sämsta 12 månader, CVaR 5 %, nedsidefångst |
| Regimer | Tre lika delperioder, sex stressperioder, månader med aktier upp eller ned, stigande eller fallande T-bill, svag eller stark krona, guld upp eller ned |
| Datakvalitet | Fylld till stängning, obligationsbyte vid svag EUNH-likviditet, jämförelse mot USA-noterade fonder 2011–2022 |
| Före perioden | 2005-01 till 2010-11 med USA-noterade fonder omräknade till SEK, som täcker 2008 |

## Jämförelser
| Jämförelse | Vad den testar |
|---|---|
| Globala aktier, 100 % WORLD | Gav obligationer och guld något utöver den enklaste portföljen? |
| 60/40 WORLD och EUNH | Tillför guldet något utöver en konventionell portfölj? |
| 60/40 WORLD och T-bill i SEK | Behövs valutarisken i obligationerna? Räntan är en proxy utan fondavgift |
| Lika delar WORLD, EUNH, guld | Beror resultatet på just de här vikterna? |
| Världsindex plus T-bill på samma volatilitet | Är Sharpe bättre än enbart aktier och kontanter, vid samma risk? |
| T-bill och 0 % | Vad en riskfri placering hade gett, med och utan ränta på kontot |

## Beslutsregler
**Robust struktur kräver alla fyra:**
- **S1, grannar:** alla fyra grannar i rutnätet ligger inom 0,10 i Sharpe och 1 procentenhet i CAGR.
- **S2, instrument:** minst 75 % av bytena tappar högst 0,15 i Sharpe.
- **S3, start:** alla startår slår T-bill, och minst 75 % har Sharpe över 0,50.
- **S4, före perioden:** CAGR över T-bill och drawdown under global aktie 2005–2010.

**Guldberoende** om något av detta gäller:
- Sharpe faller mer än 0,15 när guldet fördelas proportionellt på övriga fonder.
- Mer än en tredjedel av avkastningen över T-bill försvinner när guldet ersätts med T-bill.

**Klassning:**
| Utfall | Klass |
|---|---|
| Alla fyra, inte guldberoende | Robust |
| Alla fyra, guldberoende | Robust som region, men beror på guld och därmed på perioden |
| Minst två underkända | Främst ett gynnsamt historiskt urval |
| En underkänd | Delvis robust |

**Trovärdig fördel över enklare passiva alternativ kräver allt detta, mot både global aktie och 60/40:**
- Alfa-t minst 2.
- 90-procentigt bootstrapintervall för Sharpeskillnaden över noll.
- Bättre Sharpe i båda delarna av perioden, 2010-12 till 2018-12 och 2019-01 till 2022-12.

Jag ändrar inte dessa regler efter resultaten.

## Skatt
Skatt beräknas med varje års egna regler och visas på två sätt: betald utifrån eller tagen ur portföljen. 2011 är skattefritt, eftersom ISK infördes 2012. 2026 års fribelopp tillämpas inte på historiken. Skatten för 2022 förfaller 2023 och redovisas som skuld vid periodens slut, utan någon marknadsdata från 2023.
