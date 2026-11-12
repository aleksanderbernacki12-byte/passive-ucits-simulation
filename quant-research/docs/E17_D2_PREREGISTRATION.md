# E17-D2: förregistrering

**Fryst 2026-11-12, innan någon ny klassning, handbedömning eller sökning efter tillkännagivanden har gjorts.** Maskinläsbar version: [edge_e17_d2.toml](../config/edge_e17_d2.toml).

**Frågan:** går universumet av små amerikanska kontantuppköp att återskapa tillräckligt säkert ur SEC-handlingar för att bära ett senare lönsamhetstest?

**Vad D2 inte gör:**
- Läser ingen kurs och räknar ingen avkastning.
- Köper inga data.
- Ändrar inte E17-D1. D1 står kvar som 5 av 6 spärrar klarade och spärr 2 fallen. D1:s spärrar räknas inte om.
- Ändrar inte D1:s utfallsregel. Ingen regel justeras alltså mot de fall som handbedöms.

## Utgångsläge, kontrollerat före frysningen
- `load_events` vid commit `0979ed1` ger 4 922 episoder och **982 huvudaffärer: 924 fullbordade, 21 brutna, 21 överbjudna, 5 ersatta och 11 oavgjorda.** Det stämmer med `reports/e17_d1_analysis.json`.
- 613 tester och `mypy --strict` är gröna. `verify_closure.py` ger inga avvikelser, men den täcker inte E17.

## Vad jag redan vet, och som därför inte är blint
- **D1:s lista över de 16 oavgjorda och ersatta affärerna,** med preliminära slutsatser.
- **D1:s handprov på 30,** med 2 felaktigt medtagna affärer, 1 fel utfall och 3 sena tillkännagivanden.
- **D1:s efterhandsräkning,** som antyder att spärr 2 skulle klaras efter rensning (cirka 0,5 % oavgjorda).

Följden är att **K1 nedan inte är ett blint test.** De kriterier vars utfall jag inte känner är K2–K6. Beslutet kräver dem också.

## 1. Regler för vilka affärer som hör hemma
Reglerna körs med kod på alla 982 affärer. De läser bara handlingar som fanns vid beslutstiden och inget utfallsfält.

| Fråga | Behandling |
|---|---|
| SPAC-bolag | **Ut.** SIC 6770 i SEC:s bolagsdata, eller "blank check" eller "special purpose acquisition" i tillkännagivandet |
| Delbud, minibud, återköpsbud, omkapitalisering | **Ut.** Bud på "up to" ett angivet antal eller en andel av aktierna, self-tender, issuer tender, Dutch auction, recapitalization. En top-up-option räknas inte |
| Blandad ersättning | **Ut.** D1:s mönster, plus "half in stock", "partly in stock", en angiven procentandel i aktier eller resten kontant |
| Villkorad betalning | **Ut.** Contingent payment, contingent right, earn-out, escrow eller holdback inom 200 tecken före eller 500 efter kontantpriset |
| Inte noterad | **Ut.** Senaste årsredovisningen före beslutstiden säger att det saknas marknad eller börsnotering, och tillkännagivandet saknar börssymbol |
| Kontantbud under ett undertecknat avtal | **Med,** märkt |
| Fusion med röstning | **Med,** märkt |
| Bud från kontrollägare, going private | **Med** om det finns ett undertecknat avtal, märkt |
| Konkurrerande bud | Det första avtalet behåller sin händelse. Ett senare avtal med en annan köpare är en egen händelse om det uppfyller reglerna |

**Kända svagheter i reglerna, sagda i förväg:**
- SIC-koden i SEC:s bolagsdata är dagens, inte den vid beslutstiden.
- Reglerna är skrivna utan att prövas mot verkliga handlingar. Hur väl de träffar mäts av det blinda provet (K3).

## 2. Utfallskategorier
| Kategori | Innebörd | För en innehavare |
|---|---|---|
| `completed_as_agreed` | Den ursprungliga köparen betalade det tillkännagivna priset | Gynnsamt |
| `completed_revised` | Samma köpare slutförde till ändrat pris, även genom ett nytt avtal | Gynnsamt eller ogynnsamt beroende på priset, som anges |
| `topped` | Avtalet upphörde för att en annan köpare bjöd mer. Det anges om den affären slutfördes | Gynnsamt. **Räknas aldrig som brott** |
| `terminated` | Avtalet eller budet upphörde utan ersättande affär inom 30 dagar | Ogynnsamt |
| `pending_at_censor` | Avtalet gällde fortfarande 2022-12-31 | Öppet |
| `unknown` | SEC-handlingarna avgör inte saken | Okänt |

**Oavgjorda affärer:** `unknown` och `pending_at_censor` stannar i universumet och räknas som oavgjorda i K1. De tas aldrig bort. Brottsandelen redovisas också med alla oavgjorda räknade som brutna respektive fullbordade.

## 3. Handbedömning
- **Omfång:** alla 58 affärer som D1 inte kallar fullbordade, och varje fullbordad affär som sållet nedan flaggar.
- **Per fall antecknas:** handlingarnas nummer, SEC:s mottagningstid, citerad passage, säkerhet (hög, medel, låg) och kvarstående motsägelser.
- **En fullbordan kräver en handling som säger det.** Att bolaget slutar rapportera räcker inte.

**Sållet över de 924 fullbordade** är mekaniskt och använder inte D1:s textregler. En flagga betyder bara handläsning.

| Flagga | Villkor |
|---|---|
| S1 | Fullbordan vilar bara på 8-K punkt 2.01: ingen punkt 3.01 eller 5.01 i samma handling och ingen Form 25 eller 15 inom 60 dagar efter |
| S2 | Målbolaget lämnade 10-K eller 10-Q mer än 120 dagar efter utfallstiden |
| S3 | Mer än 365 dagar från beslut till utfall |
| S4 | En 8-K punkt 1.02 ligger mellan beslutet och utfallstiden |

Om fler än 120 flaggas läses alla med S4 eller med både S1 och S2, plus ett slumpprov på 60 av resten (frö `e17-d2-screen-20261112`).

## 4. Första offentliga tillkännagivandet
- **Regel:** den tidigaste handlingen från målbolaget under de 45 dagarna före D1:s beslutstid som anger ett kontantpris tillsammans med ett undertecknat avtal eller ett kontantbud. Formulär: 8-K med vilken punkt som helst, DEFA14A, SC TO-C, SC14D9C, SC 14D9, SC TO-T, PREM14A och DEFM14A. Både huvuddokument och EX-99-bilagor läses.
- **Beslutstid i D2:** SEC:s mottagningstid för den handlingen. Inträde vid nästa öppning på NYSE.
- **Ett pressmeddelandes datum används aldrig som beslutstid.** Det används bara för att mäta hur sent regeln ligger.
- **Det som mäts:** antal handelsdagar från första offentliga meddelande till beslutstiden, och andelen mottagna efter stängning, före öppning och på helger.
- **Känd gräns:** köparens egna handlingar och nyhetstjänster läses inte systematiskt. Den blinda granskaren letar efter tidigare offentliggörande i de handlingar som finns.

## 5. Blint granskningsprov
| | |
|---|---|
| Frö | `e17-d2-blind-20261112` |
| Fullbordade enligt D1 | 45, utan de 30 i D1:s handprov och utan alla som nämns i D1:s handbeslut |
| Inte fullbordade enligt D1 | 15, ur alla 58 |
| Granskare | Separata AI-agenter ur samma modellfamilj. **De är inte människor och inte fullt oberoende** |
| Vad granskaren får | Ett paket per affär: bolagsnamn, CIK, listan över handlingar med formulär, punkter och tider, och dokumenttext. Inget D1-utfall, inget handbeslut, ingen beslutstid |
| Vad granskaren avgör | Hör affären hemma och varför, affärstyp, kontantpris, första offentliga meddelande med källa, utfallskategori, utfallsdatum, ändringar, säkerhet |
| Frysning | Svaren skrivs till fil och får en kontrollsumma innan något jämförs |

## 6. Kriterier, låsta här
| # | Kriterium | Gräns | Ursprung |
|---|---|---|---|
| K1 | Fullständiga utfall | Oavgjorda (`pending_at_censor` plus `unknown`) bland B-affärer före 2021 är högst halva bredden av 95 % Wilson-intervallet för brottsandelen i B | Samma formel som D1:s spärr 2. Återanvänd för att skälet är statistiskt, inte för att den klaras |
| K2 | Falska fullbordanden | 0 falska fullbordanden bland de blinda fullbordade som är kvar i B, och alla flaggor handlästa enligt punkt 3. Den ensidiga övre 95 %-gränsen redovisas | D1 hittade 1 av 30 |
| K3 | Klassningens träffsäkerhet | Efter att varje oenighet avgjorts mot handlingarna: högst 2 av 60 fel utfall och högst 3 av 60 fel i urvalet i B. Rå överensstämmelse redovisas | Ungefär hälften av D1:s felandelar |
| K4 | Tidsstämplar | Ingen beslutstid före första offentliga meddelande. Högst 5 % mer än fyra handelsdagar efter det | Hälften av D1:s 10 %, eftersom D1 klarade exakt på gränsen |
| K5 | Urvalsbias | Reglerna körs med kod på alla 982. Brottsandelen i B med och utan borttagningar som bara gjorts för hand skiljer sig med högst halvbredden i K1 | Handläsningen gäller mest icke-fullbordade och kan annars snedvrida |
| K6 | Kurser för brutna affärer | Sharadars sparade metadata täcker minst 90 % av B:s avbrutna affärer till 21 dagar efter utfallet. Bara datum läses | D1:s spärr 3 |
| K7 | Kapital | Median öppna B-affärer per månad minst 8 och 10. Affärer per år och samlade brott redovisas | D1:s spärr 5 |

**K2 har svag styrka, och det sägs nu:** 45 fall utan fel utesluter bara en felandel över cirka 6,4 %. En felandel på 2 % bland 900 fullbordade vore 18 dolda brott, alltså lika många som de kända. Sållet är tänkt att fånga dem. Provet kan bara visa om sållet missar grovt.

## 7. Beslutsregel
| Beslut | Villkor |
|---|---|
| **GO TO PRICE-DATA REVIEW** | K1–K7 klaras alla. Det ger en köpgranskning, aldrig ett köp eller ett avkastningstest |
| **FURTHER DATA VALIDATION REQUIRED** | K1 klaras men något av K2, K3, K4 eller K5 faller |
| **NO-GO** | K1 faller (E17 blir datablockerad på utfallskvalitet, som D1-beslutet angav), eller K6 eller K7 faller |

Beslutet ska dessutom säga om ett senare lönsamhetstest kan besvara en ekonomiskt meningsfull fråga. Det är en bedömning och märks som en sådan.

## 8. Två dataset
- **A:** D1:s universum, oförändrat.
- **B:** D2:s rättade universum. Varje borttagen, tillagd eller omklassad affär får händelse-id, gammal och ny klass, skäl, SEC-belägg och om ändringen rör urvalet eller bara utfallet.

## Avvikelser
Varje avvikelse från det här dokumentet skrivs i [beslutsloggen](DECISION_LOG.md) och i slutrapporten, med skäl och med vad den kan ha påverkat.
