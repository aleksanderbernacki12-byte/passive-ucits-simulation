# E9-G1: statistisk styrka

**P1 föll. Den minsta upptäckbara överavkastningen per signaldag är 0,34 % med 14 år och 0,52 % med de 7 prövningsåren. Den rimliga centrala effekten är 0,14 %, alltså 2,4 gånger för liten.** Inte ens det mest gynnsamma antagandet (β 60, koncentration 0,7) ger mer än 0,20 %. Ingen avkastning i mars–juni har räknats.

## Upplägg, låst i `4b6ee27`
| Del | Val | Skäl |
|---|---|---|
| Oberoende enhet | Säsongsåret: 14 år 2009–2022, 7 i prövningshalvan | Utbetalningarna samlas i en vår per år; dagar inom samma säsong delar marknadsläge |
| Statistik | Per år: medel på K = 8 signaldagar minus medel på övriga 77 dagar i mars–juni; t-test över år, df 13 | Tar hand om vårens säsongsmönster och klustring över år |
| Variansskattning | Dagliga logavkastningar för OMXSPI i juli–februari 2009–2022 (2 366 dagar) | Förutbestämda kontrollmånader, inga signaldagar |
| Beroende | AR(1) och variansförhållande över 10 dagar | Seriekorrelation och klustrad volatilitet |
| Korskontroll | Blockbootstrap, block om 10 dagar, 4 000 dragningar, 14 eller 7 pseudosäsonger om 85 dagar | Kontrollerar formeln utan normalitetsantagande |
| Rimlig effekt | β × årlig utdelningsavkastning × koncentrationsandel / K | β i procent per enhet betalningsavkastning, från studien |

## Resultat
| Mått | Värde |
|---|---:|
| σ per dag, kontrollmånader | 1,127 % |
| AR(1) | 0,002 |
| Variansförhållande (10) | 0,91 (≈ oberoende; formeln använder 1) |
| MDE, 14 år, analytisk / bootstrap | **0,339 % / 0,341 %** |
| MDE, 7 år, analytisk / bootstrap | 0,531 % / 0,520 % |
| Årlig utdelningsavkastning (OMXSGI − OMXSPI), medel 2009–2022 | 3,76 % (1,7 % 2020, 5,6 % 2009) |

| Rimlig effekt per signaldag | Koncentration 0,3 | 0,5 | 0,7 |
|---|---:|---:|---:|
| β 30 (internationellt) | 0,04 % | 0,07 % | 0,10 % |
| β 60 (USA) | 0,09 % | **0,14 %** | 0,20 % |

Den årliga utdelningsavkastningen är en planeringsstorlek byggd på bruttoindex minus prisindex för helår. Den används aldrig som daglig signal.

## Varför ett annat K inte räddar testet
MDE avtar ungefär som 1/√K, medan effekten per dag avtar som 1/K när samma årsflöde sprids på fler dagar. Färre dagar hjälper lite: K = 3 ger MDE omkring 0,55 % mot en effekt på 0,38 %, alltså fortfarande för lite. Det ändrar inte det låsta testet.

## Fyra lager
| Lager | Svar |
|---|---|
| 1. Upptäckbar? | **Nej** vid rimliga storlekar. En effekt måste vara cirka 2,4 gånger studiens amerikanska koefficient för att synas med 80 % sannolikhet |
| 2. Bruttoeffekt | Cirka 1,1 % per år på det kapital som hålls under signaldagarna (8 × 0,14 %), centralt |
| 3. Netto | Se [kostnadsgenomgången](E9_EXECUTION_COST_REVIEW.md): cirka 0,4 % per år vid 100 000 kr, negativt vid 50 000 kr |
| 4. Kronor | Cirka 380 kr per år vid 100 000 kr, centralt och före skatt, som i ISK är schablon |

**Ett statistiskt nej här falsifierar inte mekanismen.** Det betyder att 14 svenska säsonger inte kan skilja en effekt av studiens storlek från brus.
