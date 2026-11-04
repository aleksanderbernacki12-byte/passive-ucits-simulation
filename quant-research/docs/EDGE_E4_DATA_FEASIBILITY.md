# E4: data

**Registrets innehåll är bra. Åtkomsten är inte löst.** FI:s export stoppar vid 1 000 rader av cirka 169 571, och fria kurser täcker bara cirka hälften av köpen, utan avnoterade bolag. Ett rättvisande test kan inte byggas med det vi har.

**Inget avkastningstest är gjort.** Allt är mätt 2026-11-04 på ett urval, se [revisionen](../reports/edge_e4_register_audit.json) och [prisprovet](../reports/edge_e4_price_probe.json).

## Det urval som finns
En export per publiceringsår, 11 uttag med pauser. Varje uttag gav de senaste 1 000 raderna, så 11 000 rader, nästan bara **december** plus oktober–november 2026. Kommandot `edge-e4-audit` räknar om allt.

**Inget fler.** Tolv mindre uttag för ett jämnare urval över året stoppades av säkerhetsspärren i min miljö och kördes inte. Att dela upp registret i hundratals fönster för att komma förbi taket vore att kringgå gränsen, oavsett hur försiktigt det görs. **Därför är frekvenserna grova.**

## FI:s register
| Punkt | Resultat | Källa |
|---|---|---|
| Täckning | Från 3 juli 2016. Äldre finns hos FI, tillbaka till 1995, men inte i sökningen | V, FI |
| Antal | 169 571 rader. Per år 5 355 (halvår 2016) till 19 805 (2021) | V, sökning |
| Publicering | Automatisk vid mottagande. e-legitimation direkt. **Ingen granskning före** | V, FI |
| Sista anmälningsdag | Tre affärsdagar efter affären | V, FI |
| Tröskel | 20 000 euro per år sedan 4 december 2024, tidigare 5 000 [S]. **Regimbrott** | V, FI |
| Publiceringstid | Datum och klockslag till sekund | V, export |
| Affärsdag | Bara datum | V, export |
| Rättelser | Originalet ligger kvar med status Reviderad eller Makulerad, och rättelsen blir ny rad med Korrigering = Ja | V, export |
| Tid för rättelse | Senare än original i 99,3 % av 454 matchningar, median 9 timmar. Pris skiljer i 30 % | Mätt |
| Status | Aktuell 91,6 %, Reviderad 6,1 %, Makulerad 2,3 %. **Status är dagens, inte dåtidens** | Mätt |
| Köp senare ändrade | 5,1 % av de kvalificerade | Mätt |
| Dubbletter | 0,6 % exakta. Delposter är vanliga, så vi slår ihop per person, ISIN och dag | Mätt |
| Kategorier | Förvärv, avyttring, teckning, tilldelning, lösen, gåva, lån m.fl. Program flaggat | V, export |
| ISIN | Saknas på 8,1 % av raderna | Mätt |
| LEI | Saknas på cirka 7,5 % | Mätt |
| Instrumenttyp | **Tom i urvalet 2016–2017,** ifylld från 2018. Bland 2016–2017 kan aktie inte skiljas från andra instrument utan ISIN-koppling. 17 % av köpen | Mätt |
| Avnoterade bolag | Rader finns kvar i urvalet, men inte kontrollerat systematiskt | Delvis |
| Borttagning | "Uppgifter ... av personer som inte längre omfattas ... får tas bort" (lag 2016:1306, 3 §). **Inte klarlagt om det sker** | V, lag |
| Gränser | FI får stänga av utan förvarning och begränsa antal sökningar. Inga övriga villkor angivna | V, FI |
| Export | Knapp på sidan. UTF-16, semikolon | V |
| Personuppgifter | Registret är offentligt enligt lag, men innehåller namn. **Råfiler stannar lokalt och utanför Git. Kod ersätter namn med saltad nyckel, och rapporter är aggregerade** | Eget val |

**Rensningstestet gick inte att göra.** Tanken var att jämföra gamla sparade kopior av sidan med dagens radantal, men Internet Archive gick inte att nå från min miljö.

## Tidslinje för köpen, mätt
| Mått | Värde |
|---|---|
| Publicerat samma kalenderdag som affären | 37 % |
| Inom 1 / 3 / 5 / 7 / 30 dagar | 60 / 82 / 93 / 95 / 98 % |
| Publicerat före 09:00, vardag | 6,4 % |
| Under handel | 66,1 % |
| Efter 17:30, vardag | 19,4 % |
| Helg | 8,1 % |

**Regel i koden.** Handel tidigast nästa börsdags öppning, eller samma dags öppning om publicerat före 09:00. En riktig börskalender behövs före ett test, eftersom koden bara känner till vardagar.

## Signalfrekvens, grovt
Antal kvalificerade händelser i urvalet skalat med årets radantal. **Bara en storleksordning.** December är inte ett normalt år.

| År | Händelser i urval | Kluster i urval | Skalad händelse per år | Skalat kluster per år |
|---|---:|---:|---:|---:|
| 2018 | 283 | 29 | cirka 3 900 | cirka 400 |
| 2020 | 200 | 22 | cirka 3 400 | cirka 375 |
| 2022 | 339 | 41 | cirka 6 700 | cirka 800 |
| 2024 | 353 | 40 | cirka 6 400 | cirka 725 |
| 2026, okt–nov | 373 | 48 | cirka 4 900 | cirka 630 |

Köp kvalificerar på 38,5 % av raderna. 48 % på Nasdaq Stockholm, 28 % på First North, 9 % på Spotlight, resten mindre. Median per händelse cirka 91 000 kr, P25 29 000 kr, P75 304 000 kr.

## Priser: prov på Yahoo
100 slumpade köp-ISIN från urvalet, utan avkastning.

| Mått | Resultat |
|---|---|
| Hittas | **53 %** |
| Nasdaq Stockholm | 71 % av 49 |
| First North | 62 % av 21 |
| Spotlight | **0 av 14** |
| NGM, Nordic SME, Nordic MTF | **0 av 9** |
| 2018–2019, 2020–2022 | 62 %, 48 % |
| Yahoos kurs inom 10 % av FI:s pris | **60 %** |
| Fel med över 30 % | **23 %** |

Provet kördes medan filtret saknade 2016–2017, så etiketten "early_2016_2019" i rapporten betyder i praktiken 2018–2019. Avvikelsen är förväntad: Yahoo skalar om bakåt. **Det innebär samma problem som i E1, och därtill att bolag som försvunnit saknas.** Det är just de sämsta utfallen som faller bort.

## Minsta rimliga data
| Behov | E4-A | E4-B | E4-C | Fri källa |
|---|---|---|---|---|
| Hela registret med tider | **Ja** | Ja | Ja, plus allt sedan 2016 | **Nej, tak på 1 000.** Begäran till FI behövs |
| Justerade och ojusterade kurser | Ja | Ja | Ja | **Nej** |
| Avnoterade | **Ja** | Ja | Ja | **Nej** |
| Omsättning, historisk | Ja, för urval | **Ja, som jämförelse** | Ja | Delvis, Yahoo |
| Bud och utbud, historiskt | Bör | Bör | Bör | **Nej** |
| Totalavkastningsindex | Ja | Ja | Ja | Oklart. Placebo minskar beroendet |
| Bolagshändelser | Ja | Ja | Ja | **Nej,** Yahoo bristfälligt |
| Personförmögenhet, innehav | Nej | **Rätt mått** | Nej | **Finns inte** |

## Tänkbara källor, inget köpt
| Källa | Fördel | Hinder |
|---|---|---|
| FI, begäran om offentlig handling | Hela registret, kanske äldre | **Svar okänt.** Se utkast |
| FinBas | Bred täckning, slutkurser, bolagshändelser [V] | Svenskt akademiskt nätverk. **Du har inte svarat om anknytning** |
| Börsdata Pro+ | Privatperson, API | Kommersiellt API förbjudet. Avnoterade okänt. Ej kontrollerat vidare |
| EODHD | 19,99 dollar per månad, avnoterade generellt [V] | Sverige okänt. **Kräver ditt beslut.** Prov krävs före beslut |
| Nasdaq Nordic | Officiell källa | Cirka 436–986 euro per månad, över budget |

Se [leverantörsgenomgången](DATA_PROVIDER_DUE_DILIGENCE.md). Tabellen där har inte läst om avnoterade svenska bolag i detalj. Sökningar gav inget nytt om Börsdata och FinBas.

## Utkast till FI, ej skickat
Skickas bara om du beslutar det. Lägg till namn före utskick.

> **Till:** rapportering@fi.se
> **Ämne:** Fråga om uttag ur insynsregistret för forskning
>
> Hej,
>
> Jag gör privat, icke-kommersiell forskning om offentligt publicerade insynstransaktioner, och vill använda registret utan att belasta er tjänst. Exporten stoppar vid 1 000 rader.
>
> 1. Kan jag få hela registret från 3 juli 2016 som ett samlat uttag, med publiceringstid, status, rättelser och ursprungliga rader? Om det kräver en begäran om allmän handling gör jag gärna en sådan. Går det att få utan namn, eller med en pseudonym nyckel per person?
> 2. Vad kostar det, och finns villkor för användningen?
> 3. Har uppgifter om personer som inte längre är anmälningsskyldiga tagits bort med stöd av 3 § lagen (2016:1306)? I så fall när och i vilken omfattning?
> 4. Bevaras den ursprungliga publiceringstiden när en anmälan rättas, och gäller det även uppgifter som flyttats mellan system?
> 5. Hur kan uppgifter före juli 2016 begäras?
> 6. Varför saknas instrumenttyp i anmälningar från 2016–2017, och finns det i underlaget?
>
> Tack på förhand.
>
> Med vänlig hälsning,
> [namn]

Adressen är från [FI:s sida om registret](https://fi.se/en/our-registers/pdmr-transactions/).

## Källor
- [FI, PDMR-registret](https://fi.se/en/our-registers/pdmr-transactions/), [FI, anmälan](https://fi.se/en/markets/investors/pdmr-transactions/), [sökning](https://marknadssok.fi.se/publiceringsklient)
- [Lag 2016:1306](https://data.riksdagen.se/dokument/sfs-2016-1306.text)
- [EODHD](https://eodhd.com/financial-apis/landing-delisted/), [Nasdaq prislista](https://www.nasdaq.com/docs/other-data-products-price-list-january-2025)
