# E8: beslut

**E8 som handelsregel är avvisad före backtest.** Den avvisas på utförande och ekonomi, och är även blockerad av villkor och etik. Det är inte ett statistiskt nej: **inaktuella kurser kan mycket väl finnas i svenska fonder.** Svaret är att den fördelen inte går att ta på ett godtagbart sätt för en privatperson.

**Oberoende.** Samma författare har gjort hela genomgången. Koefficienterna kommer från en kandidatuppsats om EUR-fonder, och originalstudien är inte läst i fulltext. Kalkylen är ett resonemang med stöd av källor, inte en mätning.

## Svar på dina frågor
| # | Fråga | Svar |
|---|---|---|
| 1 | Är inaktuella kurser belagda i relevanta fonder? | **USA ja. Europa svagt, genom en kandidatuppsats. Sverige inte uppmätt,** bara indirekta tecken från FI och mars 2020 |
| 2 | Går signalen att se före den bindande ordern? | **Ja, som fondens kurs för T−1** eller, om publiceringen är sen, T−2. Historiska tidsstämplar saknas |
| 3 | Går avkastningen att fånga till en utförbar kurs? | **Bara delvis.** Handelsdagens rörelse ligger i ingångskursen, så den starkaste laggen försvinner. I de lägen signalen är stor kan swing eller stängning slå till |
| 4 | Är fondvillkoren förenliga? | **Nej i Carnegie. Olöst i de svenska fonderna.** Tystnad är inte tillstånd |
| 5 | Motiverar nettoavkastningen riskerna? | **Nej,** se nedan |
| 6 | Redo, blockerad eller avvisad? | **Avvisad som handelsregel.** Mätning av fenomenet är datablockerad och inte motiverad |
| 7 | Vilken mekanism härnäst? | **E4, insiderköp, genom en kostnads- och dataspärr.** Se nedan |

## Specifikation före backtest
| Punkt | Innehåll |
|---|---|
| Informationskälla | Fondens egen senaste avkastning, känd före brytpunkten |
| Innehav | 2–5 bankdagar |
| Utförande | Lämna fonden före förväntat fall, återvänd efter. Eller vänta i kontanter och köp efter uppgång |
| Kostnad | Ingen avgift i de lästa fonderna, men förlorad bärkraft, eventuell swing på 1–2 %, samt skuldränta om köp sker före likvid |
| Bunden tid | 1–3 likviddagar, längre vid köp via bankgiro |
| Likviditetsrisk | Stängning, grind, senarelagd inlösen, sidoficka |
| Jämförelse | **Samma fond och samma andelsklass ägd hela tiden, efter avgift** |
| Falsifiering | Fångad koefficient från lagg 2 eller senare, med 95 % övre gräns under den som krävs för break-even vid faktisk swing. Även: ingen effekt utanför våren 2020 |

## Varför nej före test
**1. Den största delen är inte åtkomlig.** Laggen på en dag är 0,252 i oroliga lägen. Den ligger i ingångskursen.

**2. I normala tider är det för lite.** Vid 0,3 % fall blir resultatet +11 till −20 kr på 100 000 kr, före osäkerhet. Dagliga rörelser i kreditfonder är normalt ännu mindre [A].

**3. När det är stort slår skyddet till.** Ett fall på 1 % ger +129 till +145 kr utan swing, men −355 till −371 kr med 0,5 % swing. Med swing på 0,5 % krävs ett dagsfall på 2,6–3,2 %, eller 4,7–4,9 % med koefficienterna för lugna dagar. Även med en mer än dubbelt så stor koefficient krävs 1,1 %.

**4. Fonder utan swing har andra hinder.** Stängning, villkor och troligen större skada på andra sparare, eftersom inget skyddar dem.

**5. Skalan är liten.** Även 5 lyckade tillfällen om året ger bara cirka 700 kr, och det förutsätter lägen som sällan samspelar. Risken är en stängd fond när marknaden faller.

**6. Ett rent test saknas.** Se [datagenomgången](EDGE_E8_DATA_FEASIBILITY.md). Att förbruka 2023 och senare på detta vore slöseri.

**Vad som talar emot beslutet.** Koefficienterna är inte svenska. Swing fungerar bara över en tröskel, så små affärer på lugna dagar träffas inte. Svenska fonder med dålig värdering kan vara betydligt mer förutsägbara än EUR-fonder. Det är därför punkt 2 och 4 väger lika tungt som 3. **Ett nytt beslut kräver något nytt:** till exempel uppmätt svensk koefficient efter 2023 tillsammans med skriftligt besked från fondbolag om att regeln är tillåten, och en lösning på skadan på andra. Den sista punkten är svår att se.

## Vart riktas idén om?
**En legitim variant är inte en edge:** att äga kredit som långsiktig riskpremie. Det kräver ingen signal, och avkastningen betalar för kredit- och likviditetsrisk. Det ska jämföras med ränta utan kreditrisk och är ett allokeringsval. Inget är testat här.

**Tre praktiska lärdomar för den som äger räntefonder:**
1. **Utjämnad kurs gör att risken ser mindre ut.** Bedöm kreditfonder på månadsavkastning och på våren 2020, inte på daglig volatilitet.
2. **Fonder med justerat fondandelsvärde skyddar den som stannar.** Det är en kvalitet att titta efter vid långsiktigt ägande.
3. **Stängning kan drabba även fondandelsfonder.** Likviditet för behov under kort tid ska inte ligga i kreditfonder.

## Nästa mekanism
**Rekommendation: E4, insiderköp från FI:s register, som en spärr för data och kostnad före varje avkastningstest.**

| Kandidat | Motpart | Data | Händelser | Bedömning |
|---|---|---|---|---|
| **E4, insiderköp** | Marknaden som säljer. Inga kvarvarande andelsägare späds ut | FI:s register med publiceringstid. Risk att uppgifter tas bort, avnoterade kurser saknas | Många | **Rekommenderas.** Offentlig information, tid känd, inget avtalsproblem |
| E9, utdelningstryck | Marknaden | Dividender finns lokalt, få säsonger | En säsong per år | **Andra plats.** Låg statistisk styrka, och E3 pekade på samma problem |
| E6, avknoppningar | De som tvingas ut | Få, cirka 50 på 24 år | Få | Svår att falsifiera |
| E7, över natten | Marknaden | Finns | Många | Ligger nära E1, som föll |
| Att stanna vid passivt | | | | **Fullt legitimt.** Tio avvisade idéer är ett svar i sig |

**E4 har också svagheter.** Kostnaden i små bolag kan äta upp effekten, svenska studier är inte genomgångna här, och andra kan också läsa registret. Därför kommer spärren först.

**Spärrens innehåll, inte startad:** hur komplett registret är bakåt, hur mycket som tagits bort, hur stora handelsbara bolag täcks, avnoterade kurser, och om förväntad effekt överstiger kostnad vid 100 000 kr.

## Beslut som behövs från dig
1. **Godkänner du att E8 avslutas?** Jag rekommenderar det.
2. **Ska frågan till Fondbolagens förening skickas?** Jag rekommenderar nej just nu, eftersom svaret inte ändrar beslutet. Den ligger färdig i [datagenomgången](EDGE_E8_DATA_FEASIBILITY.md).
3. **Ska E4-spärren startas,** eller vill du stanna vid passivt? Jag rekommenderar spärren om du vill fortsätta, eftersom den kostar lite och inte förbrukar avkastningsdata.

## Underlag
- [Mekanism](EDGE_E8_MECHANISM.md)
- [Fondvillkor](EDGE_E8_FUND_TERMS.md)
- [Tidslinjer](EDGE_E8_EXECUTION_TIMELINES.md)
- [Data](EDGE_E8_DATA_FEASIBILITY.md)
- [Juridik och drift](EDGE_E8_LEGAL_OPERATIONAL_REVIEW.md)
- [Break-even-tabell](../reports/edge_e8_economics.md)
