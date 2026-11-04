# E2: ekonomisk spärr för dubbla aktieslag

**Status: kriterierna låsta före hämtning av A/B-kurser.** Utfallet läggs till nedan.

## Vad spärren prövar
Inte om strategin fungerar. Bara om **en rimlig avvikelse ens kan betala kostnaden** vid 50 000 och 100 000 kr. Spärren använder ingen framtida kursrörelse och ingen handelsregel.

## Låsta val
- **Mått:** `log(A/B)` mot egen median över 250 föregående dagar.
- **Bara mätbara dagar:** båda slagen handlade minst 1 miljon kronor den dagen, och båda ligger på prisnätet från E1.
- **Period:** 2010–2016. **Hämtningen stoppas vid 2016-12-30,** så 2017–2022 förblir osedd för ett eventuellt test. Från 2023 används inte.
- **Episod:** en parmånad där |avvikelsen| når kravet. Antalet oberoende handelstillfällen är troligen lägre.
- **Antagande om stängning:** hälften av avvikelsen stängs. **Inget stöd, bara ett antagande.** Det testas först om spärren släpper igenom.
- **Högst 12 cykler per år** med en position åt gången.

## Beslutsregel
| Beslut | Regel |
|---|---|
| **NO-GO** | Scenariot Optimistisk klarar inte minst 6 episoder och 1 000 kr per år vid 100 000 kr |
| **DATA-BLOCKED** | Optimistisk klarar det, men Bas gör det inte. Då avgör omätta spreadar utfallet |
| **GO** till låst test | Bas klarar det vid 50 000 eller 100 000 kr |

GO betyder bara att ett test på 2017–2022 är motiverat, och aldrig att fördelen finns.

Spärren räknar bara par där det tunnaste slaget i dag omsätter minst 1 miljon kronor per dag.

## Dagens kurser
Spreadar läses från Nasdaqs lista 2026-11-04, en ögonblicksbild. Bara spread och omsättning sparas, inga kurser. Det är kostnadsdata från perioden efter 2023 och används inte för att välja signal.

---

# Utfall, 2026-11-04

## Beslut: GO enligt låst regel, men ett svagt GO
Scenariot Bas klarade spärren: 10,7 episoder och 5 354 kr per år vid 50 000 kr, 14,3 episoder och 12 707 kr vid 100 000 kr.

**Siffrorna ska inte läsas som en väntad vinst.** Regeln jag låste räknade varje månad som ett eget tillfälle, och tog månadens högsta avvikelse. En långvarig avvikelse räknades alltså många gånger.

| Bas, hälften av avvikelsen stängs | 50 000 kr | 100 000 kr |
|---|---:|---:|
| Låst regel, varje månad räknas | 5 354 kr per år | 12 707 kr |
| Varje separat tillfälle en gång, toppvärdet i efterhand | 2 114 kr | 4 778 kr |
| Varje separat tillfälle en gång, första dagen kravet nås | **378 kr** | **981 kr** |
| Separata tillfällen per år, 6 par | 3,4 | 3,6 |

Den sista raden är närmast verklig handel, och ligger **under kravet på 1 000 kr**. Antagandet om att hälften stängs är fortfarande obevisat. Regeln ändras inte i efterhand, men GO betyder bara att ett låst test får köras. Det säger inget om att fördelen finns.

## Mekanismen
**Fakta** har källa. **Hypotes** är min tolkning.

| Fråga | Bild |
|---|---|
| Röstvärde | Röststarkt slag har normalt 1 röst mot 1/10. Rydqvist 1996: i snitt 12 % premie i Sverige [S]. **Efter 2009 ska budgivare i huvudsak betala lika för aktieslag som bara skiljer sig i röster [S],** vilket minskar värdet av att sitta på A-aktien vid ett bud |
| Uppmätt nivå 2010–2016 | Median A mot B: ERIC −2,9 %, INVE −2,3 %, VOLV 0,0 %, SKF 0,0 %, SEB +1,4 %, INDU +5,8 %. **Premien är liten och ibland negativ** |
| Likviditet | Omsättning i ögonblicksbilden: ERIC A 1,7 mot B 652 miljoner kr. SKF A 1,9 mot 299. Omvänt för SEB (A 520, C 5,6) och SHB (A 385, B 7,2). **Hypotes:** negativ premie i ERIC och INVE speglar att det illikvida slaget är billigare, inte röster |
| Ägarkoncentration | Kontrollägare håller röststarka slag långsiktigt, vilket minskar flytande utbud [M]. Inte kontrollerat per bolag |
| Utdelningsrätt | Antas lika i testade par. **Inte kontrollerat per bolag.** Måste kontrolleras i bolagsordningarna före ett test |
| Omvandling | Volvo: A till B på begäran sedan 2011, **2–3 veckor med låsta aktier** [V]. Kinnevik 2025: A till B, 1:1 [S]. Ericsson 2004: B till A under ett fönster [S]. Atlas Copco: inte bekräftat. **Hypotes:** omvandling ger A ungefär ett golv mot B, så gapet är bara delvis fritt |
| Bolagshändelser | Inlösen, avknoppningar, emissioner och ändrade rösträtter flyttar kvoten av skäl som inte är felprissättning. Filtret tar bort omskalade perioder |
| Strukturell eller tillfällig | **Går inte att avgöra här.** SEB (46 månader över kravet, 10 separata tillfällen) och INDU kan ha skiftande jämvikt |

**Varför avvikelser kan vara tillfälliga (hypotes):** flöden från indexfonder och stora aktörer träffar det likvida slaget först, och det tunna slaget följer med fördröjning. **Varför de kan vara rationella:** rösträtter, likviditet och ägarändringar förändras faktiskt. **En bestående premie är inte felprissättning.** Därför mäts avvikelsen mot egen historia.

## Hur långsidigt byte fungerar
Du måste redan äga bolaget, eller vilja äga det. Du byter till det relativt billiga slaget, och tillbaka när gapet minskat. Ingen blankning och ingen hävstång.

- **Enkelt byte:** två affärer. Lönar sig bara om du ändå stannar i bolaget.
- **Full runda:** fyra affärer, två byten.
- **Från kontanter:** två affärer till.
- **Risk:** hela kapitalet i ett bolag. Med cirka 25–30 % årsvolatilitet (antagande) blir en standardavvikelse över 20 handelsdagar cirka 7–8,5 % av kapitalet, mot en väntad gapvinst under 1 %. **Risken i bolaget är långt större än gapet,** om du inte ändå vill äga det.
- **Alternativkostnad:** inga kontanter ligger stilla, men diversifieringen försvinner. Genomsnittlig avkastning är inte lägre, risken är högre.
- **Skatt:** på ISK ingen skatt per affär, och under 300 000 kr ingen schablonskatt från 2026. I en AF-depå utlöser varje byte kapitalvinstskatt, så idén passar bara ISK eller kapitalförsäkring.

## Kostnader
Scenarier:
- **Bästa:** courtagefritt, tillfällig kampanj hos Nordnet till 2027-06-30 för nya kunder. Offertspread, ingen påverkan.
- **Optimistisk:** IBKR Fixed, 0,05 % minst 49 kr, och offertspread. ISK hos IBKR finns, men handel via ISK för just dessa aktier är inte bekräftad.
- **Bas:** Nordnet Mellan, störst av offertspread och uppskattning från dagskurser 2010–2016, 5 punkters slippage, marknadspåverkan med koefficient 0,5.
- **Stress:** dubbel spread, 10 punkters slippage, koefficient 1.

**Per runda (fyra affärer) och enkelt byte vid Bas:**
| Par | Byte, 50 000 kr | Runda, 50 000 kr | Byte, 100 000 kr | Runda, 100 000 kr | Runda, Optimistisk 100 000 kr | Runda, Stress 100 000 kr |
|---|---:|---:|---:|---:|---:|---:|
| INVE | 0,70 % | 1,40 % | 0,57 % | 1,14 % | 0,44 % | 2,00 % |
| INDU | 0,81 % | 1,62 % | 0,69 % | 1,37 % | 0,43 % | 2,47 % |
| VOLV | 0,82 % | 1,64 % | 0,71 % | 1,42 % | 0,46 % | 2,56 % |
| SEB | 1,01 % | 2,01 % | 0,90 % | 1,80 % | 0,76 % | 3,33 % |
| SKF | 1,33 % | 2,66 % | 1,25 % | 2,49 % | 0,60 % | 4,71 % |
| ERIC | 1,36 % | 2,72 % | 1,28 % | 2,55 % | 1,03 % | 4,83 % |

**Spreaden väger tyngst, inte courtaget.** Vid 100 000 kr är courtaget 0,28 % av rundan. Skillnaden mellan Optimistisk och Bas är nästan helt uppskattningen av spread, så utfallet beror på något vi inte kan mäta.

**Minsta avvikelse som krävs vid 100 000 kr:**
| Par | Optimistisk, full stängning | Optimistisk, hälften | Bas, full stängning | Bas, hälften | Stress, hälften |
|---|---:|---:|---:|---:|---:|
| INVE | 0,44 % | 0,87 % | 1,14 % | 2,28 % | 4,01 % |
| INDU | 0,43 % | 0,86 % | 1,37 % | 2,74 % | 4,94 % |
| VOLV | 0,46 % | 0,92 % | 1,42 % | 2,83 % | 5,11 % |
| SEB | 0,76 % | 1,52 % | 1,80 % | 3,61 % | 6,66 % |
| SKF | 0,60 % | 1,20 % | 2,49 % | 4,99 % | 9,42 % |
| ERIC | 1,03 % | 2,06 % | 2,55 % | 5,11 % | 9,67 % |

## Hur stor del av gapet måste stängas?
Vid 2010–2016:s avvikelser, 100 000 kr. Över 100 % betyder att även full stängning förlorar.

| Par | Vanlig avvikelse, p50 | Bas | p90 | Bas | p99 | Bas | Optimistisk, p90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| INVE | 0,41 % | 278 % | 1,14 % | 100 % | 2,24 % | 51 % | 38 % |
| INDU | 1,35 % | 101 % | 3,67 % | 37 % | 7,46 % | 18 % | 12 % |
| VOLV | 0,39 % | 363 % | 2,46 % | 58 % | 3,50 % | 40 % | 19 % |
| SEB | 2,16 % | 83 % | 5,91 % | 31 % | 8,71 % | 21 % | 13 % |
| SKF | 0,24 % | 1 028 % | 0,71 % | 350 % | 1,80 % | 139 % | 84 % |
| ERIC | 1,30 % | 197 % | 4,45 % | 57 % | 11,32 % | 23 % | 23 % |

**Tolkning:** en vanlig dag går det aldrig, med ett undantag vid SEB. Bara ovanliga avvikelser, ungefär de största 10 %, ger utrymme, och då i bara 4–5 par. SKF kan i princip uteslutas. Stängningens storlek är inte mätt, den är just det ett test ska mäta.

## Orderstorlek
Bas, med billigaste Nordnet-klass för varje order:

| Runda | 10 000 kr | 25 000 kr | 50 000 kr | 100 000 kr | 200 000 kr |
|---|---:|---:|---:|---:|---:|
| INVE | 1,82 % | 1,46 % | 1,40 % | 1,14 % | 1,09 % |
| VOLV | 2,01 % | 1,67 % | 1,64 % | 1,42 % | 1,41 % |
| INDU | 2,02 % | 1,67 % | 1,62 % | 1,37 % | 1,34 % |
| SEB | 2,38 % | 2,04 % | 2,01 % | 1,80 % | 1,82 % |
| ERIC | 3,02 % | 2,71 % | 2,72 % | 2,55 % | 2,63 % |

Kostnaden faller knappt över 100 000 kr, eftersom marknadspåverkan då växer. En order om 50 000 kr motsvarar 2,9 % av dagsomsättningen i ERIC A och 2,7 % i SKF A, så **de tunna slagen är inte fritt handelsbara ens för oss.**

## Vad som inte kunde mätas
- **Bara 6 av 30 par mättes.** 14 hade tillräcklig omsättning i dag. 8 av dem föll bort eftersom kurserna är omskalade eller saknas. Atlas Copco, Handelsbanken, SCA, SSAB, Kinnevik, NCC, Epiroc och Essity ingår alltså inte.
- **Spreadar från en enda ögonblicksbild,** efter stängning 2026-11-04. Spreaden i slutauktionen kan vara annan. Dagens spread är troligen lägre än 2010–2016.
- **Dagskursuppskattning av spread är brusig,** och avgör Bas i flera par.
- **Slutkurser kan vara från olika tider** i ett tunt slag. Det skapar skenbara gap, trots kravet på 1 miljon kronor i omsättning. Därför kan avvikelserna vara överskattade.
- **Marknadspåverkan är ett antagande.**
- **Stängning är ett antagande.**

## Kontroller
- 18 riktade tester av kostnadsformler och mått, se [test_edge_e2.py](../tests/test_edge_e2.py). Ett räkneexempel är handräknat från prislistan.
- Separat räkning av kolumnen Bas 100 000 kr gav samma tal.
- Inga kursdata efter 2016 finns i snapshoten.

Fullständiga tal: [edge_e2_gate.md](../reports/edge_e2_gate.md), [granskningen](../reports/edge_e2_gate_scrutiny.json), [orderstorlek](../reports/edge_e2_order_sensitivity.json).
