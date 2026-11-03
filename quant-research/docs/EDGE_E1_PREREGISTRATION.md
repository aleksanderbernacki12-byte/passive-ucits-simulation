# Förregistrering: E1, ex-utdelning på ISK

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
