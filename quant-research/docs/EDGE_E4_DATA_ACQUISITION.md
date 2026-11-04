# E4: så skaffar vi datan

**E4-A kräver två leveranser: hela FI-registret och kurser med försvunna bolag. Den billigaste vägen är ett mejl till FI om registret, och sedan FinBas om du har anknytning till ett svenskt lärosäte.** Inget är skickat eller köpt. E4-A är fortsatt blockerad, inte avvisad, och ingen kortare testversion byggs.

**Märkning.** [V] läst i källan. [S] sökreferat eller andrahandskälla. [A] antagande. Läst 2026-11-04.

## Fält som krävs
| Fält | Varför | I FI:s export? | Får saknas? |
|---|---|---|---|
| Unik rad-id | Kopplar rättelse till original | **Nej, måste härledas om FI inte har det** | Nej, men kan härledas och redovisas |
| Publiceringstid, till sekund | Signalen får inte starta tidigare | Ja | Nej |
| Transaktionsdatum | Fönster på 30 dagar | Ja | Nej |
| Emittent, LEI | Kluster per bolag | Ja, LEI saknas på cirka 7,5 % | LEI kan ersättas med namn |
| Person eller pseudonym nyckel | Två **olika** personer | Ja | Nej. Pseudonym räcker |
| Närstående, befattning | Närstående räknas till personen | Ja | Befattning kan saknas |
| Karaktär, instrumenttyp, ISIN | Bara köp av aktier | Ja, typ tom 2016–2017, ISIN saknas på 8,1 % | Saknad typ flaggas |
| Korrigering, förstagångsrapport, program | Filtrerar köp | Ja | Nej |
| Volym, enhet, pris, valuta, handelsplats | Storlek och urval | Ja | Nej |
| Dagens status | **Bara som känslighet, aldrig som filter** | Ja | Ja |
| Borttagna personer | Mäter eventuell rensning | Nej | Nej, måste besvaras av FI |

**Kurser, per ISIN och börsdag:** ojusterad öppning och stängning, volym, justeringsfaktor, noteringsstatus och slutvärde vid avnotering (budpris eller konkursutfall). Dessutom börskalender och totalavkastningsindex.

## Vad som var känt då och vad som är rättat i efterhand
| Uppgift | Känd vid publicering? | Regel |
|---|---|---|
| Originalradens innehåll | Ja | Används från sin publiceringstid |
| Rättelsens innehåll | Först när rättelsen publiceras | Egen rad med egen tid. Skriver aldrig över originalet |
| Status Reviderad eller Makulerad | Nej, dagens läge | Filtrerar aldrig huvudtestet |
| Personer som tagits bort sedan dess | Syntes då, saknas nu | Omfattningen måste redovisas av FI. Annars kan överlevarfel finnas i registret |
| Publiceringstid i en leverans | Oklart | **Måste vara originaltiden.** Om FI bara har senaste tiden blir testet blockerat |

## Vägar
| Väg | Vad den ger | Kostnad | Hinder | Beslut |
|---|---|---|---|---|
| **FI, allmän handling** | Hela registret, kanske äldre rader | Läsning är gratis, kopior kan kosta [S, FI]. Pris för datafil okänt | Svar okänt. Utlämning kan begränsas av personuppgifter | **Gör först** |
| **Riksarkivet** | FI:s handlingar 1991–2012 [S, FI] | Okänd | Inte MAR-format, inte i huvudtestet | Inte nu |
| **FinBas, SHoF** | Slutkurser, bolagshändelser, grunddata [V] | Gratis för behöriga | SSE och svenskt akademiskt nätverk via SWAMID [V]. Avnoterade och ojusterade fält inte bekräftade. **Eget akademiskt projekt enbart för åtkomst bör inte göras** | Bara om du har verklig anknytning |
| **Modular Finance, Monitor** | Bearbetad FI-data [S] | Okänd | Företagsprodukt. Historik och tider okända | Fråga bara om FI säger nej |
| **tic.io** | FI-dataset, behörighet krävs [S] | Okänd | Inte kontrollerat | Fråga bara om FI säger nej |
| **2iQ, LSEG** | Global insynsdata [S] | Offert | Troligen över budget | Inte nu |
| **EODHD** | Kurser, 19,99 dollar per månad [S] | **Köp kräver ditt beslut** | Stockholm och avnoterade obekräftade | Prov före beslut, inte nu |
| **Nasdaq Nordic** | Officiella kurser, bud och utbud [S] | 436–986 euro per månad [S] | Över budget | Nej |
| **Internet Archive** | Gamla sidor för att testa rensning | Gratis | Inte nåbart från min miljö. Sparar inte hela registret | Kan du testa, men räcker inte som källa |
| **Inofficiella registerbibliotek** | Samma export | Gratis | Bygger på sökningen. **Används inte för att kringgå taket** | Nej |

**Daglig export framåt** ligger under taket, men är inte klarlagd med FI. Den startas inte utan svar och ditt beslut.

## Utkast till FI, ej skickat
Ersätter tidigare utkast. Enligt FI går begäran till finansinspektionen@fi.se [S, FI]. Du får normalt vara anonym, men ett namn underlättar en fråga om villkor.

> **Ämne:** Begäran om allmän handling: insynsregistret som datafil
>
> Hej,
>
> Jag gör privat forskning om offentligt publicerade insynstransaktioner och vill inte belasta er söktjänst, vars export stoppar vid 1 000 rader.
>
> 1. Kan jag få samtliga uppgifter sedan 3 juli 2016 som datafil, med ursprunglig publiceringstid, status, rättelser och ursprungliga rader? Går det utan namn, med pseudonym nyckel per person?
> 2. Vad kostar det, och finns villkor för användningen?
> 3. Har uppgifter tagits bort med stöd av 3 § lagen (2016:1306)? När och i vilken omfattning?
> 4. Finns ett unikt id per anmälan, och kopplas rättelser till originalet?
> 5. Bevaras den ursprungliga publiceringstiden vid rättelser och flytt mellan system?
> 6. Varför saknas instrumenttyp i anmälningar från 2016–2017, och finns uppgiften i underlaget?
> 7. Är det förenligt med era villkor att spara en daglig export framåt?
>
> Tack på förhand.

## Inläsning och kontroller
`validate_register_delivery` och `validate_price_delivery` i [insider.py](../src/quant_research/edge/insider.py) körs på varje leverans. De rapporterar fel och **fyller aldrig i något**.

| Register, stoppar vid | Kurser, stoppar vid |
|---|---|
| Saknade kolumner | Saknade kolumner |
| Exakt 1 000 rader, troligt tak | Köpta ISIN utan kurser |
| Dubbletter av id | **Inga avnoterade alls** |
| Publiceringstider utan klockslag | Avnoterade utan slutvärde |
| Publicering före affärsdag | Dubbletter av instrument och dag |
| Rättelse utan original, eller inte senare än originalet | Priser som inte är positiva |

## Öppna frågor
- Spreadar utanför stora bolag är fortsatt antaganden.
- En leverans kan klara kontrollerna och ändå sakna personer. Bara FI kan svara på rensningen.
