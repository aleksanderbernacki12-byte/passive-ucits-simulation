# E8: mekanismen bakom inaktuella fondkurser

**Fenomenet är väl belagt i USA, bara svagt belagt i Europa och inte uppmätt för svenska fonder. Att fondens kurs går att förutsäga betyder inte att avkastningen går att fånga.** Inget lönsamhetstest är kört.

**Källmärkning.** **[V]** läst i källan. **[S]** bara sammanfattning, sökreferat eller abstract. **[A]** eget antagande. Originalstudiens fulltext var låst (ScienceDirect och SSRN svarade 403), så för den gäller abstract och sekundära referat. Tabellerna i studien är alltså inte lästa.

## Forskningen
| Källa | Urval | Fynd | Kvalitet |
|---|---|---|---|
| Choi, Kronlund, Oh, JFE 145(2), 2022 [S] | 4 551 amerikanska räntefonder, okt 1998–sep 2020 | Utbredda inaktuella kurser. Positiv autokorrelation i dagar upp till två veckor, inget motsvarande i aktiefonder. Utspädning cirka 1,2 miljarder dollar per år. Kursen oförändrad på över 30 % av handelsdagarna. Starkast i kriser | Referentgranskad. Fulltext ej läst |
| Pirttijärvi, Aalto 2021 [V] | 254 fonder i EUR-kategorier, 20 länder inklusive Sverige, 2011–2020, Morningstar Direct | Laggkoefficient 0,127 (dag 1), 0,119 (dag 2). Summa dag 1–5: 0,266 IG, 0,363 HY. Dag 1 stiger från 0,012 till 0,252 vid hög volatilitet | **Kandidatuppsats,** ej granskad. Sverige redovisas inte separat |
| Kashyap m.fl., Chicago Booth [S] | USA | ETF-rörelser förutsäger räntefonders rörelser under stress | Bara abstract |
| Kuong, O'Donovan, Zhang 2024 [S, bilder] | USA | Inaktuella kurser ingår i förklaringen till utflöden kring förutsägbara räntesänkningar | Bilder, siffror ej lästa |
| Jin, Kacperczyk, Kahraman, Suntheim [S] | Brittiska företagsobligationsfonder | Swing pricing tar bort fördelen att vara först och minskar utflöden under stress | Referentgranskad, bara referat |
| BIS 664 och IMF 17/159 [S] | Luxemburg mot USA | Högre avkastning i normala tider, men dämpar inte utflöden under stress | Bara referat |
| Sverige | | **Ingen mätning hittad** | Se nedan |

**Omstritt.** Studier är oense om hur stor utspädningen är. Zitzewitz (2003) fann under 1 punkt för räntefonder, Greene och Hodges (2002) ingen signifikant effekt, medan Choi m.fl. fann mycket mer [S, enligt referat och uppsatsen].

**paperswithbacktest** visar en ETF-regel under samma namn, med Sharpe 0,01 efter publicering [S]. Den handlar ETF:er, inte fonder, och säger inget om mekanismen. Den används inte.

## 1. Varför kan illikvida obligationer få inaktuella värden?
- Företagsobligationer handlas sällan och över disk, så många dagar saknar avslut.
- Värderingen faller då tillbaka på indikativa kurser eller modeller. Fondbestämmelserna säger detta uttryckligen: senaste betalkurs, annars köpkurs, indikativ köpkurs från market maker eller oberoende källor [V, Cliens; Öhman].
- Choi m.fl. pekar på illikviditet och utrymme för egen bedömning [S]. Svenska exempel på samma sak:
  - Mars 2020: stora skillnader mellan prisställare och mellan indikativa kurser och faktiska avslut [V, FI-tillsyn 22].
  - Fondbolaget Spiltan: FI fann brister i värderingsprocess, metoder och rutiner, avslutat 2021-12-20 [V, FI].
  - Elva förvaltare granskades 2022: vissa riktlinjer är otydliga och flera värderingsrisker identifierades [V, FI]. Slutsatser om just företagsobligationer redovisades inte.

## 2. Hur blir det förutsägbar avkastning?
Om dagens verkliga prisrörelse kommer in i värderingen över flera dagar blir fondens avkastning autokorrelerad. Den kan också spegla medveten utjämning, och Choi m.fl. anger en ovilja att direkt visa förluster [S]. Andelsägare som köper för billigt eller säljer för dyrt tar då värde från dem som stannar [V, FI 2004:3].

## 3. Består det?
**Inte klarlagt efter 2020.** Choi m.fl. slutar i september 2020 och uppsatsen i 2020. Ingen studie hittades för 2021–2026, och inget mäter Sverige efter att swing pricing infördes. Mycket har ändrats:
- Svensk reglering av justerat fondandelsvärde gäller från 1 juli 2023 [S].
- FI har gjort värdering till tillsynsfråga sedan 2021–2022 [V].
- Fonder ska sedan 2026 välja minst två likviditetsverktyg, se [granskningen](EDGE_E8_LEGAL_OPERATIONAL_REVIEW.md).

Autokorrelationen kan alltså vara mindre nu. Ett justerat fondandelsvärde förändrar också själva kursserien, så en mätning måste skilja fonder och perioder åt.

## 4. Hur motverkar förvaltare och tillsyn utspädning?
| Verktyg | Exempel | Effekt på E8 |
|---|---|---|
| Framåtprissättning | "Kurs okänd" vid ordern i alla lästa dokument [V] | Tar bort handel till känd kurs |
| Swing pricing | Lannebo HY högst 2 %, Sustainable Corporate Bond högst 1 % [V]. SEB högst 1 % [V]. Carnegie normalt högst 2 %, undantagsvis 5 % [V] | Drabbar den som handlar med flödet |
| Senareläggning | 45 svenska fonder våren 2020, ofta någon dag, ibland länge [V, FI] | Stänger utgången just när signalen är stark |
| Inlösengrind | Carnegie: 10 % av fonden per dag [V] | Sprider ut försäljningen |
| Avstängning för market timing | Carnegie förbehåller sig rätten att avvisa [V] | Kan stoppa strategin |
| Oberoende prissättning | Nordic Bond Pricing används i Norge, inte fastställt för Sverige [S] | Kan minska felet |

**Rättelse.** Tidigare dokument angav "cirka 35 fonder" från Bloomberg. FI:s tillsynsrapport anger **45 fonder**, och den uppgiften gäller nu.

## 5. Systematiskt sparande mot market timing
| | Systematiskt sparande | Market timing |
|---|---|---|
| Innehavstid | Lång, oberoende av fondens kursläge | Kort, styrd av felet i kursen |
| Motpart | Marknaden | **Kvarvarande andelsägare** |
| Definition | | "Kortsiktig handel i syfte att utnyttja felprissättningar" [V, FI 2004:3]. Systematisk teckning och inlösen på kort tid genom att utnyttja "imperfections or deficiencies" i NAV-beräkningen [V, CSSF 04/146 via Carnegie] |

**E8:s regel faller rakt in i definitionen.** Kort innehav, styrt av att NAV släpar. Det går inte att kalla det sparande med en annan etikett.

## 6. Har en investerare utan blankning och belåning en verklig fördel?
**Delvis, men mindre än det först såg ut.**
- **För:** ingen courtage eller spread, och små belopp. En stor aktör syns tydligare i flödena.
- **Mot:** kapitalet ligger bara i fonden eller på kontot. Vinsten kommer av att ligga utanför fonden under förväntade fall, och av att köpa före förväntade uppgångar. Då går bärkraft förlorad, och du måste ha likvid innan du kan köpa igen.
- **Mot:** i de lägen signalen är stor kan fonden vara stängd, swingad eller båda. Se [tidslinjerna](EDGE_E8_EXECUTION_TIMELINES.md).

## Vad som är akademiskt och vad som gäller svenska fonder
| Påstående | Status |
|---|---|
| Räntefonders NAV är ofta inaktuella i USA | Belagt, referentgranskat |
| Samma sak i europeiska EUR-fonder | Stöd från en kandidatuppsats |
| Samma sak i svenska kreditfonder | **Sannolikt men ej uppmätt.** Indirekta tecken finns |
| Det består efter 2023 | **Okänt** |
| Det går att handla för en svensk privatperson med vinst | **Inget stöd,** se [beslutet](EDGE_E8_DECISION.md) |

## Källor
- [Choi, Kronlund, Oh, abstract](https://econpapers.repec.org/RePEc:eee:jfinec:v:145:y:2022:i:2:p:296-317)
- [Pirttijärvi 2021, Aalto](https://aaltodoc.aalto.fi/bitstreams/3444bec6-8440-4427-9d7b-ad3a2ddffa66/download)
- [Chicago Booth, Kashyap](https://www.chicagobooth.edu/research/fama-miller/finance-research/funding/2021-22/factset-corporate-bond-mutual-funds)
- [Kuong m.fl., bilder 2024](https://www.fmg.ac.uk/sites/default/files/2024-07/Kuong_slides_2406_Paul-Wolley.pdf)
- [BIS 664](https://www.bis.org/publ/work664.pdf), [IMF 17/159](https://www.imf.org/~/media/Files/Publications/WP/2017/wp17159.ashx)
- [FI-tillsyn 22, 2021-06-08](https://www.fi.se/contentassets/f8eb29346d25474cb5f3651f0748cb2c/fi-tillsyn-22-likviditetsriskhantering-fonder.pdf)
- [FI 2004:3, sen fondhandel och market timing](https://fi.se/contentassets/40a4d0a318264f9da98a5c97b258a159/2004_3.pdf)
- [FI om Spiltan, 2021](https://www.fi.se/sv/publicerat/granskningar/undersokningar/undersokningar-lista/2021/undersokning-om-vardering/), [FI om värdering, 2022-12-29](https://www.fi.se/sv/publicerat/nyheter/2022/fi-avslutar-analys-av-fondforvaltares-vardering-av-sina-innehav/)
- [CSSF 04/146](https://www.cssf.lu/wp-content/uploads/cssf04_146.pdf)
