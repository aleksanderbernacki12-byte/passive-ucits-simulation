# Förregistrering: E1, ex-utdelning på ISK

**Utfall: avvisad, se [rapporten](EDGE_E1_REPORT.md).**

**Låst i Git före första hämtningen av svenska aktiekurser.** Inga kurser, ex-dagsavkastningar eller stickprov av utfall för dessa aktier har setts i projektet. Jag har däremot läst studierna i [kartläggningen](EDGE_DISCOVERY_LANDSCAPE.md), där en svensk uppsats visar en positiv effekt. Planen är alltså inte oberoende av den.

Exakta värden finns i `config/edge_e1.toml`. Vid skillnad gäller filen.

## Hypotes
Svenska aktier faller i snitt mindre än utdelningen på ex-dagen, eftersom en stor del av ägarna betalar kupongskatt. Den som äger över ex-dagen på ISK får hela utdelningen utan separat skatt.

**Vad som måste vara sant för stöd:** effekten täcker kostnaden, växer med utdelningsnivån, saknas på falska datum och är inte driven av enstaka affärer.

## Universum
- Lista på svenska bolag i konfigurationen, frysta före data. Ett aktieslag per bolag, det jag bedömer som mest likvida.
- Utländska bolag är uteslutna, eftersom mekanismen och skatten är annorlunda.
- Listan är satt med kunskap om vilka som finns i dag. Tre avnoterade finns med för att visa bortfallet, och de saknas troligen.

## Händelse och filter
- **Händelse:** datum med utdelning i Yahoo. `t` är ex-dagen och `t−1` föregående handelsdag i samma aktie.
- **Filter, med data till och med `t−2`:** D/P minst 2 %, median för omsättning över 60 dagar minst 20 miljoner kronor, minst 60 dagars historik.
- **Tas bort före analys:** split på `t` eller `t−1`, eller D/P över 25 %. Antalen redovisas.
- **Inga kapade utfall.** Inga extremvärden tas bort i huvudtestet.

## Utförande
- Köp i slutauktionen `t−1`, sälj i slutauktionen `t`, och få utdelningen. Väntan på utbetalning kostar inget i räkningen.
- **Brutto:** `R = (C_t + D − C_{t−1}) / C_{t−1}`.
- **Marknad:** lika vikt av alla andra aktier i listan med total avkastning samma dag, utan aktier med ex-dag den dagen.
- **Överavkastning:** `AR = R − m`.

## Kostnad
Position 50 000 kr. Courtage enligt Nordnet Mellan: 69 kr per sida, 0,138 %.

| Fall | Spread och auktion per sida | Runda |
|---|---:|---:|
| Bas | 0,10 % | 0,476 % |
| Stress | 0,25 % | 0,776 % |

Spreaden är ett antagande, eftersom historisk spread saknas. Skatt: ingen, under fribeloppet. Historiskt courtage var högre, så basen är snäll bakåt.

## Jämförelse och period
- **Jämförelse:** överavkastning mot marknad enligt ovan. Inte jämförd mot passiv portfölj, eftersom affären bara är ute i marknaden en natt per position.
- **Forskningsperiod:** ex-dagar 2010-01-01 till 2022-12-30. **Hämtningen stoppas vid 2022-12-30**, så senare kurser finns inte i snapshoten.
- **Statistik:** årsgrupperad. Medel per år, sedan t över år. Enskilda händelser samma säsong är inte oberoende.

## Låsta kriterier
Alla måste klaras. Tidigare spår har testat många signaler, så t ≥ 3 krävs för effekten före kostnad.

| Kod | Kriterium |
|---|---|
| D1 | Minst 30 aktier och 200 händelser |
| D2 | Minst 95 % av 20 slumpade ex-datum stämmer mot annan källa, valda med låst frö |
| G1 | Brutto-AR positiv, t ≥ 3 |
| G2 | Netto-AR bas positiv, t ≥ 2 |
| G3 | Netto-AR stress positiv |
| G4 | Netto bas positiv både 2010–2016 och 2017–2022 |
| G5 | Netto bas positiv minst 70 % av åren |
| G6 | Brutto-AR växer med D/P: lutning positiv, t ≥ 2 |
| G7 | Median drop-off-kvot under 1 |
| G8 | Falska datum, 5 dagar före och efter: `|t|` < 2 och `|medel|` högst hälften av brutto-AR |
| G9 | Netto bas positiv utan bästa 1 % av händelserna, och utan bästa aktien |
| G10 | 100 000 kr, högst 2 samtidiga positioner om 50 000 kr: minst 1 000 kr per år i snitt och drawdown högst 15 % |

**Drop-off-kvot:** `(C_{t−1}·(1+m) − C_t) / D`.

## Beslut
- **Någon G underkänd:** E1 avvisas i testad konfiguration. Ingen justering på samma data.
- **D1 eller D2 underkänd:** datablockerad, inget utfall tolkas.
- **Alla klarade:** "provisoriskt stödd", inte en bekräftad fördel. Sedan kontroll på 2023–2026, med låsta krav i nytt beslut, och prospektiv pappersföljning säsongen 2027.

## Känslighet
Rapporteras men ändrar inget beslut: position 100 000 kr, försäljning i öppningen, D/P från 0 %, omsättning 50 miljoner kronor, regression mot marknaden, per år.

## Slutprov och prospektivt prov
- **2023–2026** är inte helt rent: marknadens historia är känd, men ex-dagsutfall för listan är osedda. Den används bara efter klarade kriterier.
- **Säsongen 2027** är det enda verkligt nya provet.

## Oberoende kontroll
En separat stdlib-omräkning från råfilerna ska stämma. Tester visar att framtida kurser inte ändrar filter. Ingen utomstående har granskat planen.

## Tillägg före körning, 2026-11-04
Låst efter datahämtning men **innan någon ex-dagsavkastning räknats eller setts**. Jag har sett datum, utdelningsbelopp, kursnivåer och direktavkastning, eftersom kontrollerna kräver det.

**Vad som hittades:**
1. **Falska utdelningar.** Stickprovet D2 gav 19 av 20. Betssons rad 2018-04-20 finns inte i verkligheten: Betsson delar ut via inlösen, med ex-dag 16 maj enligt Skatteverket.
2. **Omskalade kurser.** Yahoo skalar om äldre kurser vid avknoppningar och emissioner men inte utdelningen. SCA visar 18 % direktavkastning 2010, verkligt cirka 2 %. Med en skala på 0,8 blir felet 0,75 procentenheter på en utdelning på 3 %, alltså samma storlek som effekten vi letar efter.

**Tillägg:**
- **A1:** `BETS-B.ST` tas bort helt.
- **A2:** En händelse räknas bara om minst 95 % av slutkurserna under 20 handelsdagar till och med `t−2` ligger på ett prisnät om 0,001 kr. Riktiga affärer ligger på nätet, omskalade kurser inte. Kontrollen använder bara data före beslutet.
- **A3:** Alla händelser med D/P minst 7 % efter filtret kontrolleras mot annan källa före körning. Fel rättas bort och redovisas.

**Kvarvarande risk:** en omskalning med jämn faktor kan ligga kvar på nätet. Inlösen under andra namn kan finnas kvar. Därför rapporteras händelser med nästan inget kursfall som känslighet.

**Bieffekt:** filtret tar bort äldre händelser i bolag med senare avknoppningar. Urvalet styrs av bolagshändelser och inte av utfall, men kan skilja sig från marknaden i övrigt.

**Filtret av visas också som känslighet,** så att datafelets storlek blir synlig.

**Utfall av kontrollerna, fortfarande före körning:**
- **D2:** 19 av 20 datum stämmer, exakt på gränsen 95 %. Fem av dem är härledda ur avstämningsdag. Se `config/edge_e1_date_check.toml`.
- **A3:** 6 av 7 stora utdelningar stämmer: Clas Ohlson 2018, Swedbank 2019 och 2022, SSAB 2022, Volvo 2022 och Tele2 2022.
- **A4, nytt:** `RATO-B.ST` tas bort helt. Yahoo visar 4,00 kr 2017 mot beslutade 2,00 kr, och 0,50 kr 2019. Datumet stämde, så ett datumprov räcker inte.
- **A5, nytt:** Efter körningen kontrolleras de 20 händelser som tjänade mest, både datum och belopp, mot annan källa. Felaktiga händelser tas bort och resultatet redovisas både före och efter. Beslutet baseras på det rättade resultatet, och felen kan bara sänka det.

**Inte kontrollerat:** beloppen i händelser under 7 % utom i stickprovet. Ett okänt antal fel kan finnas kvar, åt båda håll.
