# Förregistrering: E2-T1, byte mellan aktieslag

**Låst i Git före första hämtningen av A/B-kurser för 2017–2022.** Exakta värden finns i `config/edge_e2_t1.toml`. Vid skillnad gäller filen.

## Kritisk granskning av det tidigare förslaget
Förslaget i [beslutsdokumentet](EDGE_NEXT_EXPERIMENT_DECISION.md) var bristfälligt på tre sätt. Felen hittades före test.

| Brist | Varför det är fel | Rättning |
|---|---|---|
| Båda riktningarna räknades (`|avvikelse|`) | Äger du redan det billiga slaget finns inget att göra, och blankning är inte möjlig. **Spärrens tal var alltså för höga** | Bara när slaget du äger är dyrt |
| Startläget var oklart | "Köp det billiga slaget" blandar två olika affärer, med två olika risker | Två fall, aldrig sammanblandade. Se nedan |
| Rotation mellan bolag med en position | Att flytta mellan bolag är att sälja ett bolag och köpa ett annat. Det tillför bolagsrisk och kan inte tillskrivas signalen | Rotation är inte huvudfall |

Forskningsfrågan är densamma. Mätningen och populationen är ändrade. Avvisningskrav 4 är också skärpt, eftersom affären görs av en ägare av ett bolag.

## Sex olika avkastningar
| Mått | Definition | Vad det säger |
|---|---|---|
| Absolut | Totalavkastning i det köpta slaget | Mest aktiemarknad och bolag. **Inte signalen** |
| Relativ | Köpt slag minus det andra slaget, samma dagar | Skillnaden mellan slagen |
| Gapstängning | `avvikelse in − avvikelse ut`, i log | Delen av den relativa som är prisrörelse. Rest är utdelningsskillnad |
| Marknad | Lika viktat av universums hemmaslag samma dagar | Generell rörelse |
| Netto mot att sitta kvar | Relativ minus kostnad för fyra affärer | **Huvudmåttet** |
| Mot riskmatchat jämförelseobjekt | Samma bolag, andra slaget, samma dagar | Samma bolag ger samma marknads- och bolagsrisk. Bättre än ett index |

## Kan gapstängning mätas utan en lång-kort-position?
**Ja, men bara för den som redan äger bolaget.** Den som äger A och byter till B och tillbaka behåller bolagsexponeringen hela tiden. Vinsten mot att ha suttit kvar är exakt skillnaden mellan slagen. Marknaden tar ut sig själv, utan blankning.

**Den som startar med kontanter kan inte få samma sak.** Hen får också marknad och bolag, med risk som är långt större än gapet. Gapet går att mäta i efterhand, men inte att handla isolerat.

**Det är inte arbitrage.** Båda är risktagande, kurser kan röra sig mot positionen, och affären kan inte låsas.

## Två startlägen
### Fall O, huvudfall: ägaren
- Äger bolaget under hela perioden, i sitt **hemmaslag**.
- **Hemmaslag:** det mest omsatta enligt ögonblicksbilden 2026-11-04.
- Byter till det andra slaget när hemmaslaget är dyrt, och tillbaka vid utgång.
- **Fyra affärer per cykel.**
- Alla krav gäller det här fallet.

### Fall C, sekundärt: start i kontanter
- Köper det billiga slaget, i vilket par och riktning som helst. En position åt gången. Säljer vid utgång.
- **Två affärer per cykel.** Kontanter utan ränta annars.
- Jämförs mot det andra slaget samma dagar och mot marknaden. **Redovisas, men kan inte ge stöd för E2.**

## Frysta val
**Par och hemmaslag:**
| Bolag | Hemmaslag | Andra |
|---|---|---|
| ATCO | A | B |
| EPI | A | B |
| ERIC | B | A |
| ESSITY | B | A |
| INDU | C | A |
| INVE | B | A |
| KINV | B | A |
| NCC | B | A |
| SCA | B | A |
| SEB | A | C |
| SKF | B | A |
| SSAB | B | A |
| SHB | A | B |
| VOLV | B | A |

**Signal.** `avvikelse(t) = log(hemma/andra)` mot median över 250 föregående användbara dagar. Signal när avvikelsen är minst `2 × runda(Bas)` för paret. Andra Bas-kostnaden, inte den optimistiska, sätter kravet. Bara när avvikelsen tidigare legat under kravet efter en utgång, så att samma gap inte räknas igen.

**Användbar dag.** Båda slagen minst 1 miljon kronor i omsättning den dagen, och minst 95 % av 20 föregående slutkurser på prisnätet i båda.

**Utförande.** Slutkurs **en handelsdag efter signalen**, i båda slagen. Saknas handel väntar affären högst 5 dagar, annars ställs episoden in och räknas som inställd. **En slutkursavvikelse är inte en handelsbar arbitrage.** Fördröjningen är skydd mot slutkurser från olika tider.

**Utgång.** Avvikelsen högst hälften av det utförda ingångsvärdet, med en dags fördröjning. Senast efter 60 handelsdagar. Öppen position vid periodens slut stängs då.

**Storlek.** Hela kapitalet i ett bolag, 100 000 kr som huvudfall, 50 000 kr sekundärt. Separata körningar, eftersom kravet beror på kapitalet.

**Kostnad.** Scenarier från spärren. Spreadar frysta: störst av dagens offert och skattning från 2010–2016. EPI och ESSITY saknar historia, så där används dubbla offerten. Bas: Nordnet Mellan, 5 punkter, påverkan 0,5. Optimistisk: IBKR Fixed, offert, ingen påverkan. Stress: dubbel spread, 10 punkter, påverkan 1.

**Skatt.** ISK, ingen per affär.

**Dataexklusioner.** Kurser utanför prisnätet ger ingen signal. Bolagshändelser under innehavet hanteras inte separat, så Yahoos data antas samma för båda slagen. **Ingen manuell kontroll av bolagshändelser görs,** vilket är en ändring mot förslaget, eftersom den skulle ta långt tid och prisnätet täcker omskalning. Extremvärden tas inte bort.

**Jämförelse.** Samma bolag, andra slaget. Slumpad ingång, se nedan.

## Avvisningskrav, fall O, 100 000 kr
Alla måste klaras för "provisoriskt stödd". **R1 underkänd ger "otillräckligt", och E2 räknas då inte som bekräftad.**

| Kod | Krav |
|---|---|
| R1 | Minst 10 episoder i minst 3 par |
| R2 | Netto per episod positivt med **Optimistisk** |
| R3 | Netto per episod positivt med **Bas**, t ≥ 2, grupperat per kalenderår |
| R4 | Median för stängt gap minst hälften, mellan utförd in och utförd ut |
| R5 | Minst 1 000 kr per år med Bas, räknat per användbart parår |
| R6 | Netto Bas positivt också med **2 dagars fördröjning** |
| R7 | Inget par står för över hälften av den positiva vinsten, och netto Bas positivt utan bästa paret och utan bästa episoden |
| R8 | Brutto över 95:e percentilen av 1 000 slumpade ingångar med samma antal och längd per par |

## Oberoende
**Testet är inte helt oberoende.**
| Fråga | Svar |
|---|---|
| Har A/B-kvoter 2017–2022 setts? | **Nej.** Ingen snapshot i repot har båda slagen efter 2016. E1 har ett slag per bolag till 2022, och fonder saknar parens aktier |
| Har andra uppgifter från perioden använts? | **Ja, indirekt.** E1:s tabell över prisnätet visade när kurser var omskalade 2017–2022 för ett slag per bolag. E1:s utfall gäller samma bolags ex-dagar |
| Har data efter perioden använts? | **Ja.** Parlistan och hemmaslagen bygger på omsättning 2026, och kravet på spreadar från 2026. Bolag som försvunnit eller blivit illikvida ingår inte. **Det är framåtblickande urval.** Inte val efter utfall, men överlevarbias |
| Har 2010–2016 påverkat? | Ja, avsiktligt: fönster, kravets form och spreadskattning |
| Allmän kunskap? | Författaren vet ungefär vad som hände på börsen, men inte kvoterna |

**Slutprovet från 2023 används inte.** Hämtningen stoppas vid 2022-12-30. Ingen utomstående har granskat planen.

## Efter körning
Ett underkänt krav avvisar testad konfiguration. Inga justeringar av trösklar. Klarade krav ger bara provisoriskt stöd, och bud och utbud krävs för att bekräfta. **Ingenting här kan bevisa arbitrage.**

## Sekundärt och känsligt, ändrar inget beslut
Fall C, 50 000 kr, omvänt hemmaslag, fördröjning 5 dagar, Stress, återgång dagen efter signalen, kluster av episoder som överlappar i tid.
