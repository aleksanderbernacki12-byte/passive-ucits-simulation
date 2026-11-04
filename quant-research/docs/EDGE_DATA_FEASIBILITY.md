# Datagenomförbarhet

Kontrollerat 2026-11-04 med riktiga anrop där det anges. Hämtningarna öppnade inga avkastningar.

| Behov | Källa | Läge |
|---|---|---|
| Dagskurser svenska aktier | Yahoo, oklar licens, lokal användning | **Finns.** `VOLV-B.ST`, `VOLV-A.ST`, `INVE-A.ST` svarar för 2005–2006 |
| Avnoterade svenska bolag | Yahoo | **Saknas.** `SWMA.ST`, `MEDA-A.ST`, `SCV-B.ST` ger "Not Found" |
| Utdelning och ex-datum | Yahoo | **Finns, med verkliga fel.** Falska rader för inlösen och fel belopp. Se nedan |
| Historiska indexlistor | Ingen fri kontrollerad källa hittad | **Saknas** |
| Tidsstämplade resultat, Sverige | Inte hittat fritt. Uppsatser använder LSEG | **Saknas** |
| Förväntningar vid tidpunkten | I/B/E/S eller liknande, betald | **Saknas, och får inte härledas ur reviderade data** |
| Bud och utbud historiskt | Inte fritt | **Saknas.** Spread måste antas och stressas |
| Intradag | Inte fritt | **Saknas** |
| Företagshändelser | Yahoo för utdelning och split. Emissioner och avknoppningar hanteras oklart | **Delvis** |
| Börskalender | Härleds ur handelsdagar | Godtagbart för historik. Inte för framåttest |
| Insynshandel | FI, CSV-export med publiceringstid | **Finns**, kontrollerat. Innehåller personnamn, som inte ska sparas i repot |
| Blankning | FI publicerar över 0,5 % dagligen [S] | Sannolikt, inte kontrollerat |
| Stooq | Kräver att webbläsare löser en beräkningsspärr | **Används inte.** Spärren kringgås inte |
| Nasdaq Nordic, webbgränssnitt | Dagliga kurser i närtid, ingen data för 2016 i testet. Betald historik, 436–986 euro per månad beroende på produkt, se [genomgången](DATA_PROVIDER_DUE_DILIGENCE.md) [S] | **Ingen fri historik** |
| Mäklare | Nordnets prislista läst | Courtage bekräftat. Slutauktion på ISK inte bekräftat med mäklaren |

## Konsekvens per kandidat
| Kandidat | Datalåsning | Bedömning |
|---|---|---|
| **E1 Ex-utdelning** | Korta fönster gör överlevarbias mindre skadlig, men inte borta | **Genomförbar**, med stickprov på datum |
| **E2 Dubbla aktieslag** | Priser finns. Samtidighet och spread saknas | Genomförbar med stor försiktighet |
| **E3 Betalningscykel via fonder** | Fondkurser och tidsregler saknas | Datablockerad till fondhistorik finns |
| Insyn | Register finns, avnoterade kurser saknas | Delvis |
| PEAD och revideringar | Saknar förväntningar | **Blockerad** |
| Index | Saknar listor | **Blockerad** |
| Småbolag generellt | Saknar avnoterade | **Blockerad** |

## Överlevarbias i E1
Vi kan inte handla bolag som senare försvann, och de finns inte i datan. Fönstret är en dag, och överlevnad många år senare säger lite om just ex-dagens rörelse. Det är ett argument och inget bevis:
- Effekten kan vara annorlunda i bolag som senare gick dåligt.
- Listan är satt med kunskap om vilka bolag som finns i dag.
- Bolag som saknas redovisas i rapporten.

## Billigare legitima alternativ om något stoppar
- **Prospektiv insamling:** från nu kan datum, utdelning och slutkurser samlas säsong för säsong. Säsongen 2027 är ett verkligt nytt prov.
- **Börsdata eller LSEG via högskola:** betald eller villkorad. Köps inte utan ditt beslut.

## Datafel som hittades i Yahoo
Hittade före körningen, utan att någon ex-dagsavkastning räknats.

| Fel | Exempel | Effekt om det inte upptäcks | Åtgärd |
|---|---|---|---|
| Kurser omskalade för avknoppning eller emission, utdelning inte | SCA före Essity: 18 % i direktavkastning, verkligt cirka 2 %. 325 händelser föll bort | Stor skenbar vinst | Prisnätsfilter |
| Inlösen som utdelning | Betsson 2018-04-20 finns inte | Skenbar vinst | Betsson borttagen |
| Fel belopp | Ratos 2017: 4,00 mot 2,00 kr | Skenbar vinst | Ratos borttagen, topp 20 kontrolleras |
| Avnoterade bolag saknas | Swedish Match, Meda, Scania, ICA, NYFOSA:s ticker, m.fl. | Överlevarbias | Redovisas |

**Lärdom för alla kommande svenska aktietester:** Yahoos `close` är inte säkert det pris som handlades. Även tidigare mönster i `.ST`-data bör läsas med det här i minne. A och B använde fonder och berörs inte av just det här felet.

