# Nästa kandidat efter E9: granskning av tre mekanismer

**Skriven 2026-11-16 efter att E9-G1 blev NO-GO.** E9:s frysta protokoll, resultat och beslut står kvar oförändrade. Ingen E9-G2 körs. Inget är köpt, ingen avkastning är läst och inget lönsamhetstest är gjort. Inga sannolikheter för framgång anges.

**Märkning.** [V] läst i källan. [S] sökreferat eller sammanfattning, inte fulltext. [M] mätt i det här projektet i dag. [A] mitt antagande.

## Beslut i korthet
| Kandidat | Utfall | Avgörande skäl |
|---|---|---|
| A. Nasdaq Nordic-meddelanden, underreaktion | **Avvisad före test** | Kategorierna saknar riktning, så signalen kräver textklassning (E17:s fel). Kurser för avnoterade svenska bolag saknas gratis [M] |
| B. Indexändringar, tvingade flöden | **Avvisad före test** | Ändringarna i OMXS30 är gratis och punkt-i-tid [M], men det finns bara cirka ett tillägg och en borttagning per år. Effekten har försvunnit i större index [S] |
| C. Teckningsrätter i svenska företrädesemissioner | **Vald som enda kandidat, villkorat** | Tvingad försäljning före ett känt slutdatum, objektiva händelser i Nasdaqs meddelanden [M], 265 + 155 emissioner 2009–2022 [M]. **Prisdata för förfallna rätter är inte bekräftade** |

**Rekommendation:** gå vidare med **E18, rabatt i teckningsrätter**, men bara genom en kort datakontroll (E18-G0). Den bekräftar en prisserie för förfallna rätter innan någon kod byggs. Om G0 faller stoppas E18, och listan innehåller då ingen tillräckligt stark kandidat.

## Fas 1: projektets felmönster
### Klassning av tidigare hypoteser
| Grupp | Hypoteser | Vad som avgjorde |
|---|---|---|
| 1. Ekonomiskt avvisade, prövade mot data | Strategi A, Strategi B, E1, E2 | Låsta tester utan nettofördel |
| 2. Avvisade på metod | E17 (D3), E10-T1, E13-listprov | Händelser ur text gick inte att återskapa punkt-i-tid (E17). För få händelser enligt egen spärr (E10). Överlevnadsglapp (E13) |
| 3. Datablockerade | E3, E4, E5, E10, E12 (kurser), E15 | Kurser för försvunna bolag, FI:s exportgräns, avsaknad av fria flöden |
| 4. För svag statistisk styrka | E9, E12-G2, E13, E6 | 14 säsonger (E9). MDE 3,8–8,3 % per år mot kostnad (E12). Cirka 51 effektiva händelser (E13) |
| 5. Avvisade före test på tillgång eller kostnad | E8, E11, R1–R4, Strategi C | Swing pricing och skada på andra andelsägare (E8). Källskatt (E11). Terminer (R1), blankning (R2), daglig kostnad (R3), avtagande och data (R4) |
| 6. Fortfarande oprövade | E6, E7, E14, E16 | Bara registrerade idéer. Tre av dem har samma kursblockering för enskilda aktier |

### Återkommande mekanismer
1. **Kurser för bolag som inte finns kvar.** Det har stoppat varje hypotes om enskilda aktier (E4, E5, E12, E13, E15). Yahoo ger 404 för avnoterade svenska bolag, till exempel Kungsleden och Meda [M].
2. **Händelser som måste tolkas ur text.** E17 föll på det trots fasta regler.
3. **För få oberoende tillfällen.** Det gäller mekanismer på marknadsnivå (E9) och sällsynta händelser (E6, E13).
4. **Effekten är mindre än kostnaden.** Det gäller E1, E8, E9:s E1-kontroll, E12 och R3.
5. **Blockeringen upptäcktes sent.** Flera veckors arbete på E12 och E17 gick åt innan datahindret var mätt.

### Hårda krav och preferenser
| Krav | Hårt eller preferens | Skäl |
|---|---|---|
| Signalen är känd före ordern, med tidsstämpel | **Hårt** | Annars är testet ogiltigt |
| Kurser för alla bolag som var valbara vid händelsen, eller uppmätt täckning med en gräns för biasen | **Hårt** | Mönster 1 |
| Händelsens identitet, tid och villkor kommer ur strukturerade börs- eller myndighetsposter | **Hårt** för identitet och tid. Siffror ur text (teckningskurs, kvot) tillåts bara om de kan kontrolleras mot priser | Mönster 2. Ett felaktigt villkor ger orimlig paritet och syns därför |
| MDE under rimlig effekt, med verkliga antal, före data | **Hårt** | Mönster 3 |
| Kostnaden räknas före data, och väntad bruttoeffekt ska överstiga den klart | **Hårt** | Mönster 4 |
| Bara köp, handelsbart i ISK eller kapitalförsäkring | **Hårt** för 50 000–100 000 kr | R1 och R2. Ingen blankning i ISK |
| Datakontroll (G0) högst cirka en dag, innan någon pipeline byggs | **Hårt arbetssätt** | Mönster 5 |
| Gratis data | **Preferens** | Ett litet, avgränsat köp är acceptabelt om det tar bort ett avgörande hinder och användaren godkänner det |
| Svensk marknad | Preferens | Kostnad och skatt är enklast i SEK, men USA är inte uteslutet |

## Fas 2–5: de tre kandidaterna
### A. Underreaktion på Nasdaq Nordic-meddelanden
**Mekanism.** Investerare kan reagera långsamt på information i bolagsmeddelanden, särskilt i små bolag. Det är en tolkning av allmän forskning om drift efter nyheter, inte ett svenskt fynd [A].

**Datakontroll [M]:**
- Nyhetsarkivet (api.news.eu.nasdaq.com) svarar fritt och ger publiceringstid per meddelande.
- Kategorierna väljs av emittenten. I ett prov på 200 meddelanden från Main Market sedan 2019 var de vanligaste "Investor News" (47), "Interim report" (43), "Changes in company's own shares" (29), "Other information…" (29) och "Inside information" (22). **Ingen kategori har en riktning.** Ett "Inside information"-meddelande kan vara en vinstvarning eller en storaffär.
- Avnoterade bolags meddelanden finns kvar (Kungsleden), men Yahoo ger 404 för KLED.ST och MEDA-A.ST.

**Ekonomi.** Ingen förhandsstorlek kan ges utan riktning. Rapporter med överraskning kräver analytikerförväntningar, som inte är fria, eller siffror tolkade ur text. Kostnaden för små svenska bolag är spread plus courtage, cirka 0,5–2 % per runda [A].

**Starkaste motargument.** Riktningen måste läsas ur text. Det är precis E17:s fel, nu på svenska och med fria formuleringar. Antalet meddelanden är stort, men den effektiva urvalsstorleken avgörs av hur många som kan få riktning utan tolkning, och det är nästan inga. Även med riktning kvarstår kurserna för avnoterade bolag (E4 och E5).

**Utfall: avvisad före test.** Tidsstämplarna löser inte överlevnadsbias.

### B. Indexändringar och tvingade flöden
**Mekanism.** Indexfonder måste köpa tillagda och sälja borttagna aktier vid ett känt datum. Om arbitragörerna inte tar hela trycket kan borttagna aktier återhämta sig efteråt, och köpsidan går att handla i ISK.

**Datakontroll [M]:**
- Nasdaqs halvårsöversyner av OMXS30 finns i nyhetsarkivet utan avbrott från december 2009 till maj 2026, med publiceringstid. Sedan 2020 publiceras de kl. 18 efter stängning.
- Tillägg och borttagningar står i klartext med kortnamn. **R4:s datakarl stämmer alltså inte för OMXS30:** historiken är gratis. Vikter kräver abonnemang (Global Index Watch).
- Jag läste 29 av 34 översyner. 20 gav ingen ändring. Ordinarie tillägg är 7 (ALIV, HEXA, EVO, SINCH, SBB, NIBE, SAAB), och minst 6 borttagningar syns (NOKIA, LUPE, FING, SSAB A, SECU B, SKA B). Juni 2025 tillförde 6 bolag efter en metodändring, och det är en engångshändelse.
- Fem översyner 2013-12 till 2015-12 är inte lästa.

**Ekonomi:**
- **Antal:** cirka 7 tillägg och 7 borttagningar i forskningsperioden 2009–2022. Med en avkastningsspridning per händelse på 3–4 % över 5 dagar i storbolag [A] blir standardfelet 1,1–1,5 % och MDE cirka 3–4 %.
- **Publicerade storlekar:** studentuppsatser för OMXS30 finner ingen signifikant effekt vid tillkännagivandet, eller ett kort tryck som går tillbaka inom fem dagar [S].
- **Större index:** S&P 500-effekten föll från cirka 7 % på 1990-talet till under 1 % efter 2010 [S, Greenwood och Sammon, JF 2025].
- **Bredare urval:** MSCI, STOXX och FTSE ger fler händelser, men historiska listor är inte bekräftade gratis. Mindre bolag som togs bort och senare avnoterades saknar kurser hos Yahoo, vilket är mönster 1.

**Starkaste motargument.** Indexarbitrage är en av de mest konkurrensutsatta handelsstrategierna. Det publicerade svenska trycket är litet och kortvarigt, och antalet händelser i Sverige räcker inte för ett test.

**Utfall: avvisad före test, R4 kvarstår.** Datadelen av R4:s motivering gäller inte OMXS30, men antalet händelser och avtagandet räcker för att avvisa.

### C. Teckningsrätter i svenska företrädesemissioner (registreras som E18)
**Vem tvingas handla:**
- Aktieägare som inte vill eller kan betala för nya aktier måste sälja sina teckningsrätter före sista handelsdagen. Annars förfaller rätterna utan värde [V, emittenternas villkor via sök].
- Utländska ägare som inte får delta, till exempel i USA, får ofta sina rätter sålda av förvaltaren [A, ska kontrolleras i G0 mot prospekt].
- Ouppmärksamma småsparare säljer sent eller inte alls.
- Säljtrycket hamnar i ett kort fönster av 7–10 handelsdagar i ett tunt instrument.

**Varför priset kan avvika:** den naturliga arbitragen är att köpa rätten och blanka aktien. Det kräver lån av aktien, som är dyrt eller omöjligt i små svenska bolag. Placera noterar att rätter ofta faller mot slutet av handelsperioden [S, praktikerkommentar, inte forskning]. Det finns studier om felprissatta rätter i Malaysia och Singapore [S], men ingen granskad svensk studie hittades.

**Hur en småsparare deltar, bara med köp:**
1. Köp rätten när den handlas under paritet.
2. Teckna aktier, vilket går i ISK hos Avanza och Nordnet [A]. För IBKR är det inte bekräftat.
3. Sälj betalda tecknade aktier (BTA) eller aktier när de går att sälja, om cirka 5–10 handelsdagar.

Vinsten är rabatten mot paritet plus aktiens rörelse under innehavet. **Det är inte arbitrage,** eftersom aktierisken inte kan säkras i ISK.

**Datakontroll [M]:**
- Nasdaq Stockholms börsmeddelanden "Listing of subscription rights and paid subscription shares of X" ger kortnamn, ISIN, orderboks-ID och första och sista handelsdag för både rätten och BTA:n. Ett exempel är Cantargia, juni 2026: CANTA TR, orderboks-ID 517511, handel 8–17 juni.
- Antal 2009–2022: **265 vanliga teckningsrätter på Main Market** och **155 på First North** (bara 2020–2022 i den här formen). Uniträtter med teckningsoptioner räknas separat och utesluts, eftersom paritet då kräver optionsvärdering. Antal per år finns i `reports/next_candidate_rights_counts.json`. Rådata ligger i `data/raw/NEXTCAND/` (gitignorerad), sha256 `3c7b0f98…7cdad`.
- **Priser:** Yahoo ger 404 för förfallna rätter (CANTA-TR.ST, CANTA-BTA.ST). Yahoo känner ORX-TR.ST men har inga kurser trots tre handelsdagar, så Yahoo duger inte ens framåt.
- Nasdaqs instrumentsökning (api.nasdaq.com/api/nordic/search) hittar bara dagens instrument.
- Ett försök att hämta historik för orderboks-ID 517511 via Nasdaqs nedladdningsadress **stoppades av min behörighetskontroll** och kördes inte. **Om förfallna orderböcker har historik är alltså inte bekräftat.**

**Ekonomi:**
| Storhet | Uppskattning | Grund |
|---|---|---|
| Bruttoeffekt | **Okänd.** Ska mätas som samtidig rabatt mot paritet, utan framtida avkastning | Ingen svensk studie. Ett enstaka exempel (Allgon, Affärsvärlden) är utvalt och bevisar inget [S] |
| Omsättning | En runda per emission: köp rätt, teckna, sälj BTA eller aktie | Konstruktion |
| Kostnad per runda | 1–5 %: courtage 2 × 0,25 % vid cirka 10 000 kr, spread i rätten 1–3 %, spread i BTA eller aktie 0,3–2 % | [A]. Ska mätas i G1 |
| Minsta lönsamma nettoeffekt | Rabatt på minst 2× kostnaden, i praktiken cirka 3–6 % före aktierisken | [A], samma logik som E9:s E1-kontroll |
| Kapital och likviditet | 5 000–20 000 kr per emission. Om rätternas omsättning räcker i små bolag ska G1 mäta | [A] |
| Oberoende händelser | 265 på Main Market 2009–2022. Emissionerna samlas i vågor (2020, 2022), men aktierisken efter marknadsjustering är i huvudsak bolagsspecifik | [M] för antal, [A] för beroendet |
| Styrka för innehavsavkastningen | Med en spridning per händelse på 7–16 % blir standardfelet 0,4–1,0 % och MDE cirka 1,2–2,8 % | [A]. Spridningen antas från småbolags dagsvolatilitet 3–5 % under 5–10 dagar |
| Styrka för rabatten | Mäts samtidigt, utan avkastningsbrus. Bara prisfel och inaktuella kurser ger osäkerhet | Konstruktion |
| Punkt-i-tid | Händelse och datum kommer ur börsmeddelanden med tidsstämpel [M]. Teckningskurs och kvot kommer ur emittentens meddelande och kontrolleras mot paritet | [M] och [A] |
| Kostnad och tid för ett avgörande svar | G0 under en dag. G1 cirka 2–3 dagar om data finns gratis. Annars ett datapris att avgöra | [A] |

**Starkaste motargumenten:**
1. **Rabatten är ersättning, inte felprissättning.** Den betalar för lånekostnad och för aktiens risk. En köpare i ISK bär aktierisken och kan förlora på drift efter emissionen. Svar: G1 mäter bara rabatten. Driften kan bara avgöras i ett senare, förregistrerat lönsamhetstest.
2. **Skenbar rabatt.** Rättens senaste avslut kan vara gammalt jämfört med aktiens stängningskurs, så en rabatt i stängningskurser kan vara ett mätfel. Svar: G1 kräver samtidiga priser eller köp- och säljkurser, och redovisar andelen inaktuella kurser.
3. **Professionella aktörer stänger stora rabatter** i likvida Main Market-emissioner. Det som återstår kan finnas där spreaden äter upp det. Svar: G1 mäter rabatten mot säljkursen och delar upp efter likviditet.
4. **För få handelsbara händelser** efter likviditetsfilter. Svar: G1 räknar dem.
5. **Bolag som senare avnoteras** saknar kurser hos Yahoo. Svar: G0 kräver en källa som täcker förfallna och avnoterade orderböcker. Innehavet är kort, så det som behövs är priser inom fönstret, inte framtida överlevnad.
6. **Effekten är redan borta.** Det går inte att avgöra utan data. Ingen publicerad nedgång är känd, men det beror på att ingen svensk studie hittades, inte på att effekten är bekräftad.

## Fas 6: beslut, E18
1. **Hypotes.** I svenska företrädesemissioner med vanliga teckningsrätter handlas rätten under de sista dagarna under paritet mot aktien med mer än kostnaden för en runda. Det beror på tvingad och ouppmärksam försäljning före förfall och på att blankning saknas. Köp av rätten, teckning och försäljning av BTA eller aktie ger en positiv marknadsjusterad nettoavkastning.
2. **Varför den kan bestå.** Arbitragen kräver lån av småbolagsaktier. Fönstret är kort och instrumentet tunt. Kapaciteten är för liten för fonder.
3. **Tidigaste handel.** Signalen räknas på priser som är kända vid beslutet: rättens och aktiens kurser vid samma tidpunkt dag *t*. Ordern läggs tidigast dag *t+1* eller i en senare auktion samma dag, aldrig på det pris som gav signalen. Teckning sker innan teckningstiden går ut.
4. **Minsta historiska datamängd.** För varje emission behövs dagliga priser, och helst köp- och säljkurser, för rätt, aktie och BTA från rättens första handelsdag till cirka 15 dagar efter teckningstidens slut. Därtill teckningskurs och kvot ur emittentens meddelande. Main Market 2009–2022, 265 emissioner.
5. **Väntat antal oberoende händelser.** Cirka 265 på Main Market och 155 på First North, före likviditetsfilter. Antalet efter filter avgörs i G1.
6. **Preliminär styrka.** Själva rabatten mäts utan avkastningsbrus. Innehavsavkastningen har MDE 1,2–2,8 % med alla 265 [A]. Den måste sjunka under den förväntade nettorabatten, annars är det NO-GO.
7. **Kostnader.** 1–5 % per runda [A]. Courtage enligt Avanza och Nordnet minimiklass, och IBKR om rätterna går att handla där. Spreadar mäts i G1.
8. **Första kontroll, E18-G0, gratis, högst en dag och utan avkastning.** Dra 30 emissioner från Main Market 2010–2022 med ett fast frö. Minst 10 av dem ska gälla bolag som sedan avnoterats. Gränserna nedan låses i Git innan någon pris hämtas.
    - **D1 källa:** dagliga priser för rätt, aktie och BTA finns i en fri källa för minst 27 av 30, inklusive de avnoterade.
    - **D2 villkor:** teckningskurs och kvot finns i ett börs- eller emittentmeddelande daterat före rättens första handelsdag, för minst 27 av 30.
    - **D3 kontroll:** paritet räknad med villkoren ligger inom ±50 % av rättens pris första handelsdagen, för minst 27 av 30. Det fångar fel i villkoren, inte rabatten.
    - **D4 förvaltarförsäljning:** prospektet anger om ej behöriga ägares rätter säljs, kontrollerat i 5 av 30.
    - **Vad G0 inte läser:** inget pris efter rättens sista handelsdag, och ingen rabattstatistik. G0 räknar bara täckning och villkor.
9. **Stoppvillkor:**
    - **G0 faller** (ingen fri källa för förfallna och avnoterade orderböcker): E18 blir `data_blocked`. Då prissätts en datakälla och användaren beslutar. Inget köp utan beslut.
    - **G1** (förregistreras efter G0) mäter rabatten mot säljkurs de tre sista handelsdagarna, efter likviditetsfilter, och läser inte innehavsavkastning. NO-GO om medianrabatten för handelsbara händelser understiger 2× uppmätt rundkostnad, om färre än 100 händelser klarar filtret, eller om mer än 20 % av rabatterna bygger på inaktuella priser.
    - **Lönsamhetstest:** bara efter G1, förregistrerat, på 2009–2022. Slutprovet från 2023 används inte för utveckling.
10. **Insats och senare datakostnad:**
    - G0 under en dag.
    - G1 2–3 dagar, med en liten parser för villkor som kontrolleras mot paritet. Ingen stor pipeline.
    - Om ingen fri källa finns: Nasdaqs egen historik (Nasdaq Global Data Services) eller en nordisk leverantör. Priset är inte undersökt, och inget köps utan beslut.
    - FinBas kräver anknytning till ett lärosäte, och det är inte bekräftat att den täcker rätter.

**Användarbeslut som krävs före G0:**
- Får jag hämta historik för förfallna orderböcker från Nasdaqs publika prisadress? Min behörighetskontroll stoppade försöket, så det behöver ditt godkännande eller en behörighetsregel.
- Alternativt öppnar du en förfallen rätt på nasdaq.com och ser om historik visas.

## Om G0 faller
Då innehåller listan ingen tillräckligt stark kandidat. Den förmåga som skulle vidga urvalet mest är **en överlevnadsfri nordisk prisdatabas med förfallna instrument** (FinBas via lärosäte, eller en köpt källa). Den löser mönster 1 för E4, E5, E6 och E18 på en gång. Det är ett datakapacitetsbeslut, inte ett nytt experiment.

## Källor
- [Greenwood och Sammon, The Disappearing Index Effect (SSRN)](https://papers.ssrn.com/abstract=4294297), [JF 2025 via RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:80:y:2025:i:2:p:657-698)
- Svenska uppsatser om OMXS30: [Lund](https://lup.lub.lu.se/student-papers/record/8987640/file/8987641.pdf), [Göteborg](https://gupea.ub.gu.se/server/api/core/bitstreams/0b648e49-f901-46b6-a85c-30a62db4fa39/content), [uppsatser.se](https://www.uppsatser.se/uppsats/64679084aa/)
- Teckningsrätter: [Placera](https://www.placera.se/comment/jag-har-fatt-teckningsratter-vad-gor-jag-2020-08-12), [Affärsvärlden om Allgon](https://affarsvarlden.se/artikel/ratt-till-rabatt-i-allgon-6921039), [Nordnet](https://www.nordnet.se/info/komplexa-investeringsprodukter/teckningsratter-unitratter-teckningsoptioner), [Malaysia (IDEAS)](https://ideas.repec.org/a/taf/apfiec/v20y2010i22p1751-1760.html)
- Nasdaq-meddelanden: api.news.eu.nasdaq.com och view.news.eu.nasdaq.com, hämtade 2026-11-16 [M]
