# E12: kostnad, portfölj och dataköp

> **2026-11-10: den frysta CIK-spärren föll.** Inget köp på den spärren. Se [utfallet](#cik-spärren-2026-11-10). Texten nedan står kvar som den skrevs.

**Köp inget nu. Det avgörande steget är gratis: med ditt eget gratiskonto hos Nasdaq Data Link går Sharadars metadata att koppla via CIK, och då syns om de försvunna bolagen finns. Först om den frysta CIK-spärren klarar sig är ett köp på 39–69 dollar för en månad motiverat.** E12 är fortfarande DATA-BLOCKED, och förregistreringen är ett utkast. Inga kurser eller avkastningar är lästa.

Märkning: **[V]** läst i källan i dag, **[S]** andrahand, **[M]** minne, **[A]** antagande.

## 1. Årskostnaden 4,8–8,4 %
Formeln är `trade_cost` i [spinoff.py](../src/quant_research/edge/spinoff.py), som E10 använde:

> Runda = 2 × (courtage + växling + halv spread + slippage)

| Del, per ben | Värde | Grund |
|---|---:|---|
| Courtage | 0,25 %, minst 1 kr | Nordnets Mini [V för svensk lista], tillämpat på USA [A]. Avanza 0,25 % [S] |
| Valutaväxling | 0,25 % | Avanza och Nordnet [S] |
| Slippage | 0,05 % | [A] |
| Halv spread, stort bolag | 0,05 % | [A] |
| Halv spread, medelstort | 0,20 % | [A] |
| Halv spread, litet | 0,50 % | [A] |
| Halv spread, mikrobolag | 1,50 % | [A] |

| Segment | Runda | × 4 rundor per år | Plus krav 1 000 kr, 50 000 kr | Plus krav, 100 000 kr |
|---|---:|---:|---:|---:|
| Stort | 1,2 % | **4,8 %** | 6,8 % | 5,8 % |
| Medelstort | 1,5 % | **6,0 %** | 8,0 % | 7,0 % |
| Litet | 2,1 % | **8,4 %** | 10,4 % | 9,4 % |
| Mikro | 4,1 % | 16,4 % | 18,4 % | 17,4 % |

**Antaganden bakom "4 rundor":** 91 dagars innehav, och kapitalet är investerat 98 % av tiden enligt simuleringen nedan. Courtagets minimum spelar ingen roll över 400 kr per order.

**Mäklarens roll.** Med IBKR, cirka 0,005 dollar per aktie och minst 1 dollar per order [M, prissidan nekade läsning] samt växling 0,03 % [V i IBKR_COSTS], blir rundan för ett stort bolag cirka 0,4 % och 1,6 % per år. **Valet av mäklare påverkar mer än valet av data.** IBKR-uppgiften måste läsas i källan före något beslut.

**Utanför formeln:**
- ISK-skatten, eftersom den gäller passivt också.
- Källskatt på utdelning, som är liten över tre månader.
- Avgifter på amerikanska försäljningar, som är små [M].

## Datakostnad, separat
Detta är en engångskostnad för forskningen. Den belastar inte handeln.

| Källa | Paket | Pris [V, 2026-11-05] | Cirka kr [A, 10,5 kr per dollar och 11,3 per euro] |
|---|---|---|---:|
| Sharadar | Prices, 10 år | 19 dollar per månad, 199 per år | 200 per månad |
| Sharadar | Prices, full historik från 1997 | 39 dollar per månad, 299 per år | 410 per månad |
| Sharadar | Bundle, full historik, även insynsdata | 69 dollar per månad, 499 per år | 725 per månad |
| EODHD | Historian, 30 år | 19,99 euro per månad, 199,90 per år | 225 per månad |

**En månad räcker** om villkoren tillåter att data behålls för forskning efter uppsägning. Det är **inte kontrollerat**. Av kapitalet motsvarar en månad Bundle 0,7–1,5 %.

## 2. Genomförbar portfölj
| Regel | 50 000 kr | 100 000 kr |
|---|---|---|
| Platser | 8 | 10 |
| Position | 6 250 kr, lika vikt vid köp | 10 000 kr |
| Urval | Signaler med pris 5–5 000 dollar, köp på minst 50 000 dollar, inte samma dag och pris, inte rutin | Samma |
| Hoppa över | Färre än 10 hela aktier, vilket gäller 10 % av signalerna | Samma, 4 % av signalerna |
| Samtidiga signaler | **Först in vid ledig plats.** Samma dag avgör en hashordning av CIK och datum med fryst frö. Ingen rangordning efter storlek, eftersom det vore en annan hypotes | Samma |
| Köp | Öppning första börsdagen efter `FILING_DATE` | Samma |
| Innehav | 63 börsdagar, sälj vid öppning dag 64. Avnoterat: sista kurs | Samma |
| Byte | Inget innehav byts mot en ny signal | Samma |
| Ledigt kapital | Kontanter på ISK, ränta 0 i testet. Känslighet: statsskuldväxlar | Samma |

**Uppmätt från riktiga signaldatum 2016–2022, cirka 640 användbara signaler per år:**

| Platser | Tagna | Andel av signaler | Affärer per år | Investerat i snitt |
|---:|---:|---:|---:|---:|
| 5 | 135 | 3,1 % | 20 | 98,5 % |
| 8 | 216 | 5,0 % | 32 | 98,4 % |
| 10 | 270 | 6,3 % | 40 | 98,3 % |
| 20 | 540 | 12,5 % | 80 | 98,1 % |

71 % av signaldagarna har flera signaler, som mest 53 samma dag. **Portföljen blir ett i praktiken slumpmässigt urval av cirka 5 % av signalerna,** och den får hög egen spridning. Hypotesen prövas därför på alla signaler. Kontot är bara en genomförbarhetskontroll.

## 3. Den missade första dagen
| Studie | Ingång | Fönster | Resultat | Gäller vår ingång? |
|---|---|---|---|---|
| Kang, Kim och Wang 2018 [S] | Oklart i referatet, troligen affärs- eller rapportdag | 21 och 90 börsdagar | 3,8 % för kluster mot 2 % för enskilda, sedan 2,5 % skillnad | **Nej, ingår dag 0–1** |
| Alldredge och Blank 2019 [S] | Efter klusterköp | Nästa månad | Över 2 % | Troligen inte |
| Zhao 2026 [V, abstract] | Publicering | Dag 1 och 29 dagar | Dag 1 till 4,13 % i en grupp. Drift 29 dagar t 1,70. **Portfölj som hoppar över dag 1: ingen signifikant alfa** | **Närmast vår,** men 2018–2024, 30–500 miljoner dollar och utan kostnad |

**Vår ingång** är öppningen dagen efter `FILING_DATE`:
- **Under handel, 41 % i avstämningen:** reaktionen sker samma dag, och vi köper nästa dag.
- **Efter stängning, 52 %:** reaktionen sker över natten, och vi köper på öppningskursen efter gapet.
- **Före öppning, 7 %:** vi köper dagen efter, och missar alltså en hel handelsdag.

**Följd:**
- Hypotesen gäller **drift efter första reaktionen,** inte reaktionen.
- Litteraturens tal är för höga för oss och kan inte användas som förväntad effekt.
- Det närmaste beviset pekar mot noll.
- **Effekten måste vara minst cirka 1,5–2 % per kvartal brutto efter dag 1** för att täcka kostnaden. Det har ingen läst studie visat för perioden efter 2010.

## 4. Sharadar och EODHD

### Sharadar, prövat
- **Dokumentation och schema [V]:** `permaticker` är en "unik och oföränderlig identifierare". Tabellen har också `cusips`, `figi`, `isdelisted`, `firstpricedate`, `lastpricedate`, `relatedtickers` och `secfilings`, som innehåller CIK.
- **`ACTIONS` [V]:** täcker symbolbyten, avnotering och skäl, köpare, avknoppningar och splittar. **Ingen avnoteringsavkastning.**
- **Priser [V]:** ojusterade och justerade för split, utdelning och avknoppning, från december 1997. "Aktiva och avnoterade."
- **`TICKERS`** är märkt `premium:false` hos Nasdaq Data Link. `ACTIONS` kräver betalning.
- **Öppet prov:** testnyckeln gav `TICKERS` för valfria symboler. `ACTIONS` gav 403 utom för AAPL. Det respekterades, och inga kurser hämtades.

**Utfall för det frysta provet, uppslag på symbol, metadata och kontroll av CIK:**

| Grupp | Rader | Rätt CIK funnen | Täcker signaldagen |
|---|---:|---:|---:|
| Noterade | 48 | 39 | 38 |
| Försvunna | 48 | 27 | 27 |
| Saknades hos Tiingo | 18 | 5 | 5 |

**Det här underskattar Sharadar.** Ett uppslag på symbol hittar bara bolagets senaste symbol. TBK heter nu TBBK, så det fanns ingen träff. Rätt koppling är via CIK på hela tabellen, vilket kräver nyckel. **Under fyra symboler ligger ett annat bolag än vårt,** till exempel WRK och CUK. Tiingo, som bara har symbolen, kan alltså ha räknat fel bolag som täckt.

Av de 18 som saknades hos Tiingo hittades AUSA, EDAC, HPOL, WTNY och LJPC med rätt CIK, avnoterade och med prisdatum. Övriga 13 kunde inte prövas med symbol. Flera är OTC-bolag, som `.OB`.

### EODHD, bara dokumentation
- **Avnoterade [V]:** listas med `delisted=1`. Historiken finns till avnoteringen, men före 2018 bara dagskurser.
- **Symbolbyten [V]:** finns i `symbol-change-history`, bara i USA.
- **Identitet [V]:** ISIN "om tillgängligt". Tjänsten för CIK och CUSIP nämns men beskrivs inte. Återanvända symboler hanteras med ändelsen `_old` [S].
- **Prov:** demonyckeln gav AAPL men 403 för LJPC och listan. Gratisplanen har 20 anrop per dag och ett års historik. **Gick inte att pröva på de saknade bolagen.**
- **Svagare än Sharadar** för identitet över tid.

## 5. Kvarstående brister och vad ett köp möjliggör
| Brist | Efter Sharadar-köp |
|---|---|
| Identitet över tid | Löst med `permaticker` och CIK, om CIK-spärren klarar sig |
| Symbolbyten och återanvändning | Löst i princip. Tredje part rapporterar enstaka omnamnade avnoterade utan `ACTIONS`-rad [S] |
| Avnoteringsavkastning | **Kvar.** Måste modelleras, till exempel −30 % vid avnotering på grund av svaga resultat [M, Shumway] |
| Historiska spreadar | **Kvar.** Skattas från högsta och lägsta kurs |
| OTC-bolag | Okänt, eftersom flera saknade är OTC |
| Storleksjämförelse | Börsvärde finns troligen bara i Bundle [A] |
| Avkastning dag 1 | Kan mätas, men handlas inte |

**Ett köp möjliggör ett konkret test:** E12-T1, fryst innan data laddas ned.
- **Prövning:** kalendertidsalfa för alla användbara signaler, köpta vid öppning dagen efter och hållna 63 dagar, mot storleksmatchade jämförelser och enskilda köp.
- **Perioder:** 2006–2015 för utforskning och 2016–2022 för prövning, enligt utkastet.
- **Styrka:** minsta upptäckbara alfa är 3,6–4,8 % per år över hela perioden, och 5,7–7,6 % för 2016–2022.
- **Slutsats som ett nej ger:** att en fördel över cirka 5–8 % per år saknas. Det avslutar E12 och säger något om E4-A.

## Beslut
**Fortsatt datainsamling är värd det i det gratis steget. Ett köp är värt det först efter detta steg.**

| Steg | Kostnad | Avgör |
|---|---|---|
| 1. Du skapar ett gratiskonto hos Nasdaq Data Link och lägger nyckeln i miljöfilen. Jag ser aldrig värdet | 0 kr | CIK-täckning för alla 25 939 händelser och den frysta CIK-spärren |
| 2. Om spärren klarar sig: läs villkoren för personligt bruk och kvarhållning | 0 kr | Om en månad räcker |
| 3. Ditt beslut: Sharadar Bundle, en månad | Cirka 725 kr | Testet ovan |
| 4. Om spärren faller | | E12 och PEAD blockerade. Passivt eller E4-A |

**Skäl:**
- **För:** kostnaden är liten jämfört med de 60–100 timmar som ett test tar. Ett nej skulle avgöra en hypotes som går att handla för ett litet konto.
- **Emot:** närmaste studie finner ingen alfa efter dag 1. Våra kostnader är 4,8–8,4 % per år med Nordnet eller Avanza. **Ett ja är alltså osannolikt utifrån det vi läst,** men det är en bedömning och ingen sannolikhet.
- **Viktigast att reda ut innan pengar läggs:** courtaget för amerikanska aktier hos din mäklare. Det kan ändra kostnadsspärren mer än data.

## CIK-spärren, 2026-11-10
**Föll på alla tre gränser.** Sharadars `TICKERS` hämtades med din nyckel, 74 554 rader och bara metadata. Inga kurser och inga avkastningar. Nyckeln skickades bara i ett anropshuvud och finns inte i någon fil i projektet.

| Mått | Utfall | Gräns |
|---|---:|---:|
| Alla, 96 händelser | 84,4 % | 90 % |
| Kvar på börsen, 48 | 91,7 % | |
| Försvunna, 48 | **77,1 %** | 85 % |
| Skillnad | **14,6 punkter** | högst 10 |

Per period föll alla fyra. Sämst var 2006–2010 och 2016–2019, med 67 % för försvunna bolag. Bara 2020–2022 klarade gränsen för försvunna. CIK-kopplingen ger 14 bolag som Tiingo saknade, men missar 11 som Tiingo hade. Symbolprovet räknade alltså delvis fel bolag.

### Varför de 15 missarna saknas
Det här är en diagnos gjord **efter** utfallet.

| Orsak | Bolag | Antal |
|---|---|---:|
| Samma bolag med ny CIK efter fusion eller flytt av säte | WRK, CASI. CUK är Carnival plc, som Sharadar knyter till Carnival Corp | 3 |
| Fonder och BDC i fondtabellen `SFP`, som spärren inte läser | KYN, GMZ, MCX. **Rättat 2026-11-10: MCX var McorpCX, ett OTC-bolag, inte en fond.** Se [identitetsgranskningen](E12_G2_IDENTITY_AUDIT.md) | 3 |
| Kurser börjar för sent | FMBH, från 2014 | 1 |
| Saknas helt, mest OTC och mycket små bolag | CVBT, PBCE.OB, JUVF två gånger, BORT, GTMM.OB, LCDX, TRNF | 8 |

### Känslighet, inte utfall
| Ändring i efterhand | Alla | Försvunna | Skillnad | Klarar |
|---|---:|---:|---:|---|
| Ingen, fryst | 84,4 % | 77,1 % | 14,6 | Nej |
| Rätta identiteten | 87,5 % | 81,3 % | 12,5 | Nej |
| Identitet plus fondtabellen | 90,6 % | 87,5 % | 6,2 | Ja |
| Identitet, fonder struken ur provet | 90,3 % | 86,7 % | 7,1 | Ja |

**Att ändringar i efterhand får spärren att klara sig är inte ett godkännande.** Det krävs två val, och båda gjordes efter att jag sett vilka bolag som saknades. Kärnan står kvar: åtta saknade bolag, nästan alla små OTC-bolag. Det är just där en insynseffekt bör vara störst.

I hela mängden täcks användbara händelser från bolag som inte längre finns i SEC:s aktuella lista till 88–94 %, mot 92–96 % för de som finns kvar. Även den mätningen saknar rättad identitet.

### Beslut
**E12 förblir DATA-BLOCKED. Köp inget på den här spärren.** En ny spärr kan prövas utan kostnad, eftersom metadata redan ligger lokalt:
- **Regler frysta före dragning:** identitet via namn och symbolhistorik när CIK byts, fonder och BDC uteslutna ur urvalet, och OTC-bolag behandlade på samma sätt i spärr och test.
- **Nytt urval:** nytt frö, dragen ur användbara händelser. De 96 kända händelserna får inte återanvändas.
- Den frysta CIK-spärren och symbolspärren ändras inte.

Om den nya spärren klarar sig är frågan om köp öppen igen. Courtaget för amerikanska aktier hos din mäklare avgör fortfarande mer än valet av data.

## Spårbarhet
- [CIK-spärrens utfall](../reports/e12_cik_gate.json), körning `edge-e12-cik-gate`. Rå metadata ligger utanför Git.
- [Sharadars metadataprov](../reports/e12_sharadar_sample_probe.json), skript [e12_vendor_probe.py](../audit/e12_vendor_probe.py). Råsvaren ligger utanför Git.
- [Fryst CIK-spärr](../config/edge_e12_vendor_gate.toml). Den frysta symbolspärren är oförändrad.
- Källor: [Sharadar priser](https://sharadar.com/subscribe), [Sharadar tickers](https://sharadar.com/docs/tickers), [Sharadar actions](https://sharadar.com/docs/actions), [Sharadar prisdata](https://sharadar.com/prices), [EODHD avnoterade](https://eodhd.com/financial-apis/delisted-stock-companies-data), [EODHD priser](https://eodhd.com/pricing), [Zhao 2026](https://arxiv.org/abs/2602.06198), [Kang m.fl. via IBKR](https://www.interactivebrokers.com/campus/traders-insight/securities/stocks/what-corporate-insider-buying-can-tell-investors-evidence-from-academic-research/), [Alldredge och Blank](https://ideas.repec.org/a/bla/jfnres/v42y2019i2p331-360.html).
