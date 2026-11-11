# E17: avbrottsrisk och tid till avslut

**Små kontantaffärer bryts sällan. Den kumulativa risken för brott är 2,1 % efter två år, mätt med konkurrerande risker och censur. Lika många, 2,1 %, blir överbjudna. Mediantiden till fullbordan är 75 dagar.** Brotten samlas i 2008 och kring 2018–2020. **En hög andel fullbordade affärer är ingen fördel,** eftersom spreaden ska betala just för den lilla risken. Inga kurser är lästa.

## Metod
- **Tid från beslutstid till utfall.** Affärer utan utfall vid censur (2022-12-31, eller tre år efter upptäckten) är censurerade.
- **Kumulativ förekomst per orsak med Aalen–Johansen:** fullbordad, bruten eller överbjuden. Andelen räknas aldrig bara bland fullbordade.
- **Kaplan–Meier** för tiden till något utfall.

## Huvudgruppen, 982 affärer
| | 90 dagar | 180 dagar | 1 år | 2 år |
|---|---:|---:|---:|---:|
| Fullbordad | 59,1 % | 86,1 % | 92,4 % | 93,5 % |
| Bruten | 0,2 % | 0,8 % | 2,0 % | **2,1 %** |
| Överbjuden | 1,7 % | 2,0 % | 2,1 % | 2,1 % |
| Ännu inte avgjord | 39,0 % | 11,1 % | 3,5 % | 2,2 % |

- **Brutna bland avgjorda:** 21 av 966 = **2,2 %** (95 %: 1,4–3,3 %).
- **Risk för brott per öppen affärsmånad:** 0,35 %, alltså 21 brott på 5 658 affärsmånader. Per kapitalår blir det 4,5 %, eftersom kapitalet roterar cirka 3,7 gånger per år.

## Tid till fullbordan
| Percentil | 10 | 25 | 50 | 75 | 90 |
|---|---:|---:|---:|---:|---:|
| Dagar | 40 | 49 | **75** | 112 | 166 |

- **Medel:** 98 dagar.
- **Bud mot fusion:** 41 % är kontantbud, som går snabbare. Fusioner kräver röstning.
- **Mot den väntade tid som anges vid tillkännagivandet** (151 affärer där tiden gick att tolka): mediantiden är 56 dagar **före**. 8 % blir sena, och 4 % blir mer än 90 dagar sena.

## Stora affärer som jämförelse, 548 stycken
- Bruten efter 2 år: 1,8 %. Överbjuden: 1,1 %.
- Mediantid till fullbordan: 99 dagar.
- **Små affärer går fortare och bryts ungefär lika ofta.** Intervallen överlappar.

## Samlade avbrott
| År | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Brott (huvudgruppen) | 0 | **6** | 2 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | **4** | 0 | **3** | 1 |

- **2008:** finansiering och kris, till exempel Reddy Ice, Cumulus, NetManage och Wilshire.
- **2017–2018:** CFIUS stoppade Lattice, MoneyGram och Xcerra.
- **2020:** covid, till exempel Stein Mart och Condor.
- **Samvariationen** mäts som överspridning av månatliga brott utöver oberoende affärer. Den ger en gemensam månadsrisk på cirka 0,1–0,2 % vid antagen förlust 15–40 %, ovanpå 0,5 % antaget marknadsbrus. **Det är litet jämfört med vad litteraturen säger om förluster i kriser** [M]. Förklaringen kan vara att få brott ger svag mätning. Brottsförlusterna vid kris är därför den största okända risken.
- **Bransch:** 21 brott spridda över 15 SIC-grupper. Flest i underhållning och media (78) och programvara (73), 3 vardera.

## Konkurrerande bud och nya priser
- **Överbjudna:** 21 (2,1 %), till exempel CKE, Dynamex, Steinway, NuPathe, Geeknet och Physicians Formula. Pep Boys 2015 blev överbjuden men räknas av regeln som fullbordad.
- **Höjt pris vid fullbordan:** 6 av 257 fullbordade affärer där slutpriset kunde läsas. Sänkt i 2. Oförändrat i 249.
- Slutpriset gick inte att läsa ur fullbordans-8-K i 667 fall. Där krävs kurser eller handläsning.

## Vad D1 inte vet
- **Förlust vid brott.** Den kräver kurser. Ett antagande på 15–40 % är just ett antagande.
- **Spreaden vid tillkännagivandet.** Den kräver kurser.
- **Om låg brottsrisk betyder att spreaden är för stor,** alltså en fördel, eller att den redan är prissatt. Det är frågan för lönsamhetstestet.

## Spårbarhet
[Analys](../reports/e17_d1_analysis.json), funktionerna `cumulative_incidence`, `kaplan_meier` och `shared_break_sd` i [merger_arb.py](../src/quant_research/edge/merger_arb.py).
