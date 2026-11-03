# Robusthet hos 50/30/20

**Slutsats:** portföljen är robust som en del av ett brett område med likvärdiga portföljer, men den är inte särskild. Den har ingen trovärdig fördel över globala aktier eller 60/40. Skillnaden mellan portföljerna handlar om risknivå, och perioden gynnades kraftigt av en svag krona.

Alla siffror finns i [portfolio_robustness.md](../reports/portfolio_robustness.md). Planen låstes i commit `5e26962`, före körningen. Period 2010-12-01 till 2022-12-30, 50 000 kr, IBKR Fixed, netto och före skatt. **Slutprovet från 2023 är inte använt.**

## Utfall enligt låsta regler
| Kontroll | Resultat | Utfall |
|---|---|---|
| S1 Grannar i rutnätet | Inom 0,10 i Sharpe och 1 procentenhet i CAGR | Godkänd |
| S2 Instrument | 9 av 10 byten tappar högst 0,15 i Sharpe | Godkänd |
| S3 Startdatum | Alla 9 startår över T-bill, alla Sharpe över 0,50 | Godkänd |
| S4 Före perioden | 9,18 % mot T-bill 2,10 %, drawdown 13,1 % mot 43,6 % | Godkänd |
| Guldberoende | Sharpefall 0,05, 14,3 % av merförtjänsten | Nej |
| **Klassning** | | **Robust** |
| **Trovärdig fördel** | Alfa-t 1,45 och 1,36, intervall inkluderar noll | **Nej** |

**Testet är mildare än det ser ut.** 60/40 klarar också startdatum och perioden före med god marginal. Robust betyder här "inte beroende av en exakt vikt", inte "bättre än alternativen".

## Vikter
| Aktier \ Guld, Sharpe | 0 % | 10 % | 20 % | 30 % |
|---|---:|---:|---:|---:|
| 30 % | 0,71 | 0,77 | 0,79 | 0,78 |
| 40 % | 0,77 | 0,81 | 0,83 | 0,83 |
| 50 % | 0,80 | 0,84 | **0,85** | 0,85 |
| 60 % | 0,80 | 0,84 | 0,86 | 0,86 |
| 70 % | 0,80 | 0,83 | 0,85 | 0,85 |

- **Platt område:** med minst 40 % aktier och minst 10 % guld ligger Sharpe mellan 0,81 och 0,86. 50/30/20 är trea av 20, och skillnaderna är långt inom osäkerheten.
- **Risknivån styr:** CAGR går från 5,5 % till 10,3 % och drawdown från 11 % till 22 %, nästan enbart med aktieandelen.

## Instrument
| Byte | CAGR | Sharpe | Max Drawdown |
|---|---:|---:|---:|
| Grundfall | 8,20 % | 0,85 | 16,3 % |
| Aktier: regionmix | 8,24 % | 0,84 | 16,1 % |
| Aktier: bara USA | 9,96 % | 0,95 | 16,6 % |
| Aktier: bara Europa | 6,22 % | **0,64** | 17,7 % |
| Tyska statsobligationer | 7,77 % | 0,83 | 15,2 % |
| Företagsobligationer | 8,14 % | 0,84 | 18,0 % |
| Inflationsskyddade | 8,29 % | 0,85 | 18,0 % |
| USA:s statsobligationer | 8,63 % | 0,87 | 14,6 % |
| T-bill i SEK | 7,51 % | 0,85 | 15,9 % |
| Råvaror i stället för guld | 7,29 % | 0,72 | 18,7 % |
| Fastigheter i stället för guld | 8,33 % | 0,75 | 22,5 % |

Obligationernas typ spelar liten roll, medan aktieregionen spelar stor roll. Perioden gynnade USA kraftigt, och det går inte att räkna med framåt.

## Guld
| Mått | 50/30/20 | Proportionellt utan guld | Guld till T-bill |
|---|---:|---:|---:|
| CAGR | 8,20 % | 8,66 % | 7,05 % |
| Sharpe | 0,85 | 0,81 | 0,81 |
| Max Drawdown | 16,3 % | 19,1 % | 15,4 % |

- **Vinsten:** guld stod för 15 250 kr av 79 558 kr, 19,2 % med 20 % av vikten. Världsfonden stod för 74,4 %, obligationerna 7,4 %, courtage och växling −1,0 %.
- **Effekten:** guld sänkte avkastningen jämfört med en portfölj utan guld, höjde Sharpe något och minskade drawdown.
- **Mycket periodberoende:** i SEK −2,4 % per år 2010–2014, +5,7 % 2014–2018 och +13,9 % 2018–2022. Enskilt föll guld 36 %.
- **Före perioden var det större:** 2005–2010 gav guldet 9,18 % mot 5,82 % och drawdown 13,1 % mot 21,9 %. Sharpefallet utan guld är 0,18 där, över gränsen. Den låsta regeln gäller huvudperioden, så klassningen ändras inte, men slutsatsen "inte guldberoende" gäller bara den perioden.

## Valuta
Det största fyndet i granskningen.

| Portfölj | CAGR faktisk | Med fast EUR/SEK | Effekt |
|---|---:|---:|---:|
| 50/30/20 | 8,20 % | 6,55 % | 1,65 procentenheter |
| Globala aktier | 12,12 % | 10,31 % | 1,81 procentenheter |
| 60/40 | 8,39 % | 6,79 % | 1,60 procentenheter |

- **Kronan försvagades:** EUR/SEK 9,14 till 11,13 (+1,65 % per år), USD/SEK 6,99 till 10,44 (+3,38 % per år).
- **Effekten är en nedre gräns:** världsfonden och guldet har stor USD-koppling, som inte tas bort när EUR/SEK fryses.
- **Obligationerna i SEK är till stor del en valutaposition:** korrelation 0,70 mot EUR/SEK. De gav 1,07 % i EUR och 2,74 % i SEK.
- **Tydligaste regimskillnaden:** 16,4 % per år i månader med svag krona och −0,4 % i månader med stark krona. Globala aktier gav 13,8 % och 10,1 %.

En framtid där kronan står still eller stärks skulle ge väsentligt lägre avkastning än historien.

## Ombalansering och kostnader
| Regel | CAGR | Sharpe | Max Drawdown | Order |
|---|---:|---:|---:|---:|
| Aldrig | 8,92 % | 0,81 | 20,8 % | 6 |
| Årligen, december | 8,20 % | 0,85 | 16,3 % | 24 |
| Årligen, juni | 8,20 % | 0,84 | 16,8 % | 37 |
| Halvårsvis | 8,16 % | 0,84 | 16,4 % | 46 |
| Kvartalsvis | 8,03 % | 0,83 | 16,3 % | 89 |
| Månadsvis | 7,72 % | 0,79 | 17,0 % | 183 |
| Månadskontroll med band 25 % | 8,49 % | 0,84 | 17,7 % | 12 |

Årligt eller med band räcker. Tätare ombalansering gav bara högre kostnad. **Kostnaden är inte avgörande för en så låg omsättning:** 0,10 % per år, CAGR 8,31 % utan kostnad och 7,96 % vid tredubbel. Kapital 25 000–100 000 kr ger 8,14–8,26 %.

## Marknadslägen
| Stressperiod | 50/30/20 | Globala aktier | 60/40 |
|---|---:|---:|---:|
| Eurokris 2011 | +0,9 % | −8,2 % | −2,8 % |
| Guldfall 2013 | +9,7 % | +26,7 % | +18,1 % |
| Kina och olja 2015–2016 | −2,0 % | −10,4 % | −5,6 % |
| Slutet av 2018 | −4,5 % | −12,2 % | −7,1 % |
| Covid 2020 | −13,6 % | −29,6 % | −17,0 % |
| Aktier och räntor 2022 | −2,2 % | −6,1 % | −6,9 % |

- **Nedsida:** Max Drawdown 16,3 %, sämsta månad −3,9 %, sämsta 12 månader −4,4 %. Fångade 44 % av nedgången i globala aktier, 60/40 fångade 63 %.
- **Priset:** i 98 månader med uppgång fick portföljen 18,8 % på årsbasis mot 32,9 %.
- **Utan de bästa åren:** 7,06 % utan bästa året och 5,70 % utan de två bästa.
- **Startdatum:** CAGR 7,8–9,5 % för alla starter. Drawdown alltid cirka 16,3 %, eftersom covid ingår i alla.
- **Rullande 5 år:** 7,3–11,8 % per år. Över T-bill i alla fönster, över 60/40 i 38 % och över globala aktier i 2 %.

**Perioden saknar en lång fas med stigande räntor eller hög inflation, utom 2022.** Bara tiden före 2010 innehåller ett aktiefall i klass med 2008.

## Mot enklare alternativ
| Jämförelse och vad den testar | CAGR | Sharpe | Max Drawdown | Alfa-t för 50/30/20 | Sharpeskillnad, 90 % |
|---|---:|---:|---:|---:|---:|
| **50/30/20** | 8,20 % | 0,85 | 16,3 % | | |
| Globala aktier: gav övriga delar något? | 12,12 % | 0,78 | 29,6 % | 1,45 | −0,22 till 0,33 |
| 60/40: tillför guldet något? | 8,39 % | 0,80 | 18,5 % | 1,36 | −0,15 till 0,27 |
| 60/40 med T-bill: behövs valutarisken? | 7,56 % | 0,78 | 18,3 % | 1,54 | −0,23 till 0,32 |
| Lika tredjedelar: spelar vikten roll? | 7,09 % | 0,80 | 13,0 % | 2,07 | −0,05 till 0,40 |
| Aktier plus T-bill, samma volatilitet | 7,51 % | 0,78 | 18,3 % | 1,54 | −0,23 till 0,32 |
| T-bill: riskfritt alternativ | 0,17 % | – | 3,1 % | | |

Kravet på trovärdig fördel var alfa-t minst 2, intervall över noll och bättre Sharpe i båda delperioderna, mot både globala aktier och 60/40. Inget av kraven för 60/40 klarades: alfa-t 1,36, intervallet inkluderar noll och Sharpe var 0,03 lägre i träningen.

**Hur länge krävs för att avgöra det?** Sharpeskillnaden mot 60/40 är 0,05, med ett standardfel på cirka 0,13 över 12 år. För ett t-värde på 2 skulle det, förenklat, krävas cirka 300 år. Ingen tillgänglig data kan skilja dessa portföljer åt, och ett slutprov på knappt fyra år kan det definitivt inte.

## Datakvalitet
- **Källa:** Yahoo utan licens. Korrelation 0,96 och 0,98 mot USA-noterade fonder med samma exponering, men spårningsskillnad cirka 3,3 % per år. Det är två datakällor från samma leverantör och täcker olika index, så det är en grov kontroll.
- **Öppningskurser:** fylld till stängningskurs blir CAGR 8,17 %, så det spelar ingen roll här.
- **EUNH:** 10,5 % av dagarna saknar volym. Byte till tyska statsobligationer gav liknande Sharpe.
- **Före perioden:** USA-noterade fonder i USD omräknade till SEK, en förenklad modell med 10 punkter per sida. Dessa fonder är inte investeringsbara här, och metoden är en annan än huvudkörningens.
- **Urval:** alla fonder lever i dag och valdes i efterhand. Vikterna 50/30/20 valdes med kunskap om historien.
- **Saknas:** inflationsdata, svensk obligationsfond i samma motor och perioder med verkligt annorlunda regimer.
