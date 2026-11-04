# Beslut om nästa forskning

**Uppdatering 2026-11-04:** E8 har prövats och avvisats som handelsregel före backtest. Se [E8-beslutet](EDGE_E8_DECISION.md). Texten nedan är kvar oförändrad som historik, och siffran om 35 stängda fonder ersätts av FI:s 45.

**E2 är avvisad, E3 är svag och datablockerad. Nästa steg är att göra en ny mekanism, E8, testbar: inaktuella kurser i svenska räntefonder.** Det steget är dokument och datatillgång. Ingen backtest körs förrän förutsättningarna är klara och planen låst.

## Dina frågor
| Fråga | Svar |
|---|---|
| Ger E2 inkrementell avkastning från signalen? | **Nej.** −0,31 % före kostnad, under slumpade ingångar |
| Klarar någon positiv avkastning kostnaden? | **Nej,** i huvudfallet. Bäst brutto: det tunna slaget, +0,51 %, men −0,12 % netto även med optimistiska kostnader. Kontanter ger positivt absolut tack vare börsen, inte signalen |
| Är beviset trovärdigt med få händelser? | **Som nej: ja, för den här regeln.** Som generellt nej mot A/B-gap: nej. 14 oberoende kluster |
| Går E3 med fri data? | **Inte för timing.** Dagliga kurser finns bara från 2022 fritt. Flöden finns månadsvis |
| Vilken mekanism är starkast? | **Av E2 och E3:** E3:s flöden är verkliga, men för små. E2:s är svag. **Starkast nu:** E8 |
| Billigaste informativa experiment? | Läsning av villkor och fråga till Fondbolagen om data, sedan E8-T1 |
| Finns skäl att gå utanför svenska aktier och fonder? | **Ja, som princip.** Se nedan |

## Varför mönstret ser ut som det gör
Nio avvisade signaler, varav två mekanismstyrda (E1 och E2), har inte visat en fördel. E3 är inte testad. **Mönster:** överallt konkurrerar vi på pris och snabbhet, och vi förlorar på kostnaden. En liten investerare bör inte jaga det proffs också kan se.

**Våra verkliga strukturella fördelar är få:**
1. **Daglig handel i fonder utan courtage och utan spread.** Proffs har ofta sämre villkor eller mandat.
2. **ISK:** ingen skatt per affär. E1 visade att det inte räcker just vid ex-dagen.
3. **Liten storlek:** vi flyttar inte priser.
4. **Inget mandat:** vi tvingas inte följa index eller redovisa kvartal.

**E8 är den första idén som bygger på fördel 1.**

## E8: inaktuella kurser i räntefonder
**Mekanism.** Företagsobligationer handlas sällan, så fonden värderar på gamla eller modellerade priser. När marknaden rört sig släpar kursen. Då blir fondens kurs förutsägbar, och den som agerar först tjänar på bekostnad av kvarvarande andelsägare.

| Fråga | Svar |
|---|---|
| Vem skapar läget? | Fondens värdering, mekaniskt |
| Vem står på andra sidan? | Kvarvarande andelsägare, som späds ut |
| Varför lämnas det kvar? | Liten kapacitet, fonder har ofta ingen avgift, och stora aktörer kan inte flytta snabbt utan att synas |
| Varför kan vi utnyttja det? | Inga avgifter, små belopp, och kursen behöver inte vara känd |
| Vad utlöser det? | Rörelser i närliggande marknad, eller fondens egen senaste avkastning |
| Vad falsifierar? | Ingen autokorrelation i veckoavkastning, eller att den försvinner efter faktisk likvidtid |

**Stöd.** Choi, Kronlund och Oh (JFE 2022): utbrett inaktuellt pris i obligationsfonder, förutsägbart över dagar och veckor, särskilt i kriser [S]. Chalmers, Edelen och Kadlec: autokorrelation i fondkurser, "wildcard option" [S]. **Sverige:** Marknaden är liten med begränsad likviditet [S, Riksbanken]. Cirka 35 fonder stängde i mars 2020 eftersom priser inte kunde sättas tillförlitligt [S, FI, Bloomberg]. FI har granskat värdering av illikvida tillgångar [S].

**Mot.** Blume och Keim: förutsägbarheten beror inte främst på inaktuella priser [S], om aktiefonder. Swing pricing och bättre värdering kan ha tagit bort den. **Svenskt stöd för handel finns inte.**

**Tre allvarliga hinder:**
1. **Stängning.** Mars 2020 gick det inte att ta sig ut. Den värsta dagen är också den dag strategin vill agera.
2. **Likvid och fördröjning.** Om ett byte tar flera dagar kan fördelen vara borta.
3. **Etik och villkor.** Vinsten tas från andra sparare. Fonder kan neka handel, och användaren bör ta ställning till om det är acceptabelt **innan** något byggs.

## Vad som krävs för att testa E8
Allt före data om avkastning:
1. **Fråga Fondbolagens förening** om dagliga kurser för forskning. Inget köp utan ditt beslut.
2. **Läs villkor för 10–20 fonder:** brytpunkt, likvid, swing pricing, frekvent handel.
3. **Bestäm jämförelse:** samma fondbolags kortränta eller att ha ägt fonden hela tiden.
4. **Lås plan och urval,** med fonder som stängts och försvunnit, annars blir det överlevarbias.
5. **Lås krav:** autokorrelation efter faktisk fördröjning och utan mars 2020.

**Första test, E8-T1:** veckovis autokorrelation, sedan regel med verklig likvidtid. Kräver cirka 2014–2022. **2023 och senare reserveras.** Veckodata från Avanza täcker bara tre år och är inte tillräcklig eller klarlagd.

## Övriga kandidater
| Idé | Bedömning |
|---|---|
| Utdelningstryck (E9, Hartzmark och Solomon) | Starkt stöd internationellt, 13 punkter på de största dagarna [S]. Svenska utdelningar är koncentrerade och stora. **För litet mot våra kostnader, men kan prövas med courtagefria fonder om fördröjning kan klaras.** Idé |
| Asien-fonder med känt pris | Kräver att villkor visar öppningen. Billigt att kontrollera medan E8 läses |
| Fler A/B-regler | **Nej,** inte på denna data |
| Tunna A-slag | Bara med bud och utbud |

## Utanför svenska aktier och fonder
**Ja, men bara under villkor.** Vi har inget skäl att begränsa oss till Sverige, men inget skäl att gå ut bara för att söka nytt. En ny marknad motiverar test först om alla följande gäller:
1. **En namngiven aktör** handlar av tvång eller regel.
2. **En strukturell anledning** till att proffs inte tar vinsten: kapacitet, mandat eller drift.
3. **Vår kostnad är klart lägre** än effekten före test.
4. **Fri eller avtalad data** finns, utan överlevarbias.
5. **Något är handelsbart inom ISK** eller annat tillåtet konto.

Exempel som kan prövas mot listan: illikvida globala obligationsfonder, UCITS-fonder med skilda brytpunkter, svenska kreditfonder. Ingen är utvärderad här.

## Beslut som behövs från dig
1. **Accepterar du E8 etiskt?** Vinsten tas från fondens andra sparare. Det är inte förbjudet såvitt jag ser, men inte rättsligt granskat, och jag rekommenderar att du bestämmer det före något annat.
2. **Får jag förbereda en fråga till Fondbolagens förening?** Du skulle skicka den, eller godkänna att den skickas.
3. **Läsa villkor för 10–20 räntefonder?** Gratis, jag rekommenderar det.
