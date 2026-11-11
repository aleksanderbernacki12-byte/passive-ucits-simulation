# E12: granskning av styrkemodellen

**E12-G2:s minsta upptäckbara alfa på 8,3 % byggde på 3 % månadsstandardavvikelse. Den siffran var aldrig kopplad till någon definierad serie.** En strukturell modell med de verkliga positionsantalen ger 3,8–6,4 % per år med G2:s frysta design, för centrala antaganden och hela perioden 2006–2022. Hela rutnätet ger 2,9–7,9 %. Spannet korsar gränsen 5 %. Avgörande är hur mycket kvarvarande samvariation portföljen har mot sitt jämförelseindex, och det mäts inte här. Ingen avkastning för E12 är läst.

Antagandena låstes i [edge_e12_review.toml](../config/edge_e12_review.toml) (`80a95d8`) innan någon siffra räknades. G2:s gränser är oförändrade.

## Vad som granskades
| Punkt | Fynd |
|---|---|
| **Vilken alfa** | Hittills odefinierad. **Nu:** månadsavkastning för en likaviktad kalenderportfölj av alla köpbara signaler, var och en hållen 91 dagar, minus dess jämförelseportfölj. Årstal betyder 12 gånger månadsvärdet |
| **Enheter** | Formeln (t + 0,84) · σ / √T · 12 är rätt. σ är per månad, T är antal månader och 12 ger årstal. Med G2:s värden återskapas 8,2 % (204 månader) |
| **Antal tidsobservationer** | 204 månader med positioner 2006–2022, men bara **84** för 2016–2022 |
| **Överlappande innehav** | Hanteras av kalenderportföljen: varje månad räknas en gång. I snitt finns 201 positioner, minst 18. Det effektiva antalet, 1/E[1/N], är **159** |
| **Signaler i klump** | Signalerna samlas efter rapporter, så antalet varierar mellan månader. Det ingår genom de verkliga antalen per månad. Gemensamma rörelser ingår som en korrelation mellan positionernas residualer |
| **Autokorrelation** | Prövad som AR(1) 0,1 i den gemensamma delen. Formeln, som blåser upp hela serien, är försiktig: simulerad styrka blir 85–87 % i stället för 80 % |
| **Flera test** | G2 använde Bonferroni för 3 test, ensidigt från t = 2,0, alltså t = 2,43. Alternativ: ett primärt test, tvåsidigt t = 1,96 eller ensidigt t = 1,645 |
| **Testval** | Ensidigt t-test på kalenderportföljens medelvärde, med eller utan Newey–West (3 lags). Båda ger samma styrka inom ±2 procentenheter i simuleringen |
| **Gäller 3 % rätt serie?** | **Bara om jämförelseportföljen passar dåligt.** Med 13 % idiosynkratisk volatilitet kräver 3 % en kvarvarande parvis korrelation på cirka 0,047. Det är rimligt bara om jämförelsen enbart matchar storlek och missar momentum, bransch och värde. Insynspersoner köper fallna aktier, och banker är vanliga |
| **Delad period i utkastet** | Förregistreringsutkastet testar bara 2016–2022. Då blir minsta alfa **6,0–10,0 %** (centralt). Bara ett test över hela perioden kan nå 5 % |

## Modell
Månadens residual för portföljen: σ_m = σ_i · √(ρ + (1 − ρ) · E[1/N]).
- σ_i är aktiernas idiosynkratiska volatilitet per månad.
- ρ är den genomsnittliga parvisa korrelationen mellan residualerna, alltså det som jämförelsen inte tar bort.
- N är antalet positioner i månaden, från verkliga signaldatum gånger andelen köpbara (0,94).

**Småbolagsindex används inte som ersättning.** Indexets volatilitet säger inget om residualen mot en jämförelse.

## Minsta upptäckbara alfa per år, 2006–2022
Frozen = G2:s design med tre test. Kolumnerna "tvåsidigt" och "ensidigt" visar ett enda test.

| σ_i | ρ | AR | σ_m | Fryst | Ett test, tvåsidigt | Ett test, ensidigt |
|---:|---:|---:|---:|---:|---:|---:|
| 10 % | 0,005 | 0 | 1,06 % | 2,9 % | 2,5 % | 2,2 % |
| 13 % | 0,005 | 0 | 1,38 % | **3,8 %** | 3,3 % | 2,9 % |
| 13 % | 0,01 | 0 | 1,66 % | **4,6 %** | 3,9 % | 3,5 % |
| 13 % | 0,01 | 0,1 | 1,66 % | 5,0 % | 4,3 % | 3,8 % |
| 13 % | 0,02 | 0 | 2,10 % | **5,8 %** | 5,0 % | 4,4 % |
| 13 % | 0,02 | 0,1 | 2,10 % | 6,4 % | 5,5 % | 4,9 % |
| 16 % | 0,02 | 0,1 | 2,59 % | 7,9 % | 6,7 % | 6,0 % |
| G2:s antagande | | | 3,00 % | 8,2 % | | |

**För att den frysta designen ska nå 5 % krävs σ_m ≤ 1,82 % per månad.** Det motsvarar ρ ≤ cirka 0,013 vid σ_i 13 %.

## Oberoende kontroll med simulering
2 000 syntetiska serier per punkt med frö 20261111 och de verkliga antalen per månad, utan någon avkastning från E12. Styrkan mäts vid det analytiska värdet.

| ρ | AR | Analytiskt | Styrka, vanligt t | Styrka, Newey–West |
|---:|---:|---:|---:|---:|
| 0,005 | 0 | 3,8 % | 81 % | 79 % |
| 0,01 | 0 | 4,6 % | 79 % | 80 % |
| 0,02 | 0 | 5,8 % | 80 % | 81 % |
| 0,005–0,02 | 0,1 | 4,2–6,4 % | 85–87 % | 83–86 % |

Formeln stämmer utan autokorrelation. Med autokorrelation är den något försiktig.

## Vad testet inte säger
- **Den handlade portföljen är mycket brusigare.** Med 8–10 aktier blir residualen cirka **4,3–4,8 % per månad** vid σ_i 13 % och ρ 0,01, mot cirka 1,7 % för alla signaler. Även en verklig alfa på 5 % per år skulle ge ett mycket osäkert eget utfall för en privat investerare.
- **Gränsen 5 % kom från den gamla kostnaden.** Med IBKR ligger kostnaden på cirka 3–4 % (se [kostnadsgranskningen](E12_EXECUTION_COST_REVIEW.md)). Ett nej som ska utesluta lönsamma effekter behöver då ett lägre värde än 5 %. Jag ändrar inte G2:s gräns, men noterar att den nu är generös snarare än sträng.

## Spårbarhet
[Styrkerapport](../reports/e12_power_audit.json), körning `edge-e12-power-audit`, kod [e12_review.py](../src/quant_research/edge/e12_review.py).
