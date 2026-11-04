# E8: datagenomförbarhet

**Det går inte att göra ett rent test med fri data.** Fria dagskurser finns från mars 2022. Perioden med dagens villkor, från 2023, är reserverad, och perioden före saknar fri data och hade andra villkor.

Stickprovet 2026-11-04 läste bara första datum, sista datum och antal rader. Ingen avkastning räknades ut, inget sparades, och inget i reservperioden har använts för att välja något.

## Vad finns?
| Behov | Fri källa | Status |
|---|---|---|
| **Daglig NAV** | Yahoo: Lannebo High Yield A 2022-03-08, Sustainable Corporate Bond A 2022-03-08, Spiltan Räntefond Sverige 2022-03-07, Evli Nordic Corporate Bond A 2022-03-07, Carnegie 3 NOK 2022-03-08 [V]. Övriga namn gav ingen träff i sökningen | **Bara från 2022.** Oklar licens, och inget överlevarskydd |
| | Nordnet: maskinell hämtning uttryckligen förbjuden [V] | **Används inte** |
| | Avanza: villkor för gränssnittet ej hittade | **Används inte** |
| | Fondbolagens NAV-center: cirka 3 800 fonder, avtal för distributörer och rapportörer [S]. Forskare nämns inte, historikdjup och pris ej angivna [V] | **Okänt.** Se frågan nedan |
| | Morningstar Direct: användes i Aalto-uppsatsen [V] | **Betald,** inget köps |
| | Fondbolagens egna webbplatser | Inte verifierat |
| **Tidsstämplar för publicering** | Ingen | **Saknas.** Måste antas |
| **Historiska villkor** | Aktuella broschyrer. Vissa äldre ligger kvar, och kundbrev anger ändringar [V] | **Ofullständigt** |
| **Oberoende marknadsdata** | Riksbankens räntor. Dagliga SEK-kreditspreadar: Solactive SEK IG och NOMX Credit SEK finns, men åtkomst är inte bekräftad [S]. Nordic Bond Pricing är kommersiell [S] | **Saknas fritt** |
| **Stängningar** | FI: 45 fonder, ingen lista [V]. Enstaka besked från bolag [V] | **Ingen datamängd** |
| **Teckning- och inlösenkostnad** | Broschyrer [V] | Finns för nuläget |
| **Faktisk swing** | Bara högsta nivå [V]. Tröskel och utfall publiceras inte | **Saknas** |
| **Policyändringar** | FI 2021-12, lag 2023-07-01, lag 2026:908 [V, S] | Kända för branschen, inte per fond |
| **Innehav** | FI, kvartalsfiler från 2018 Q4, ingen licens angiven. Bara senaste version visas, och specialfonder ingår inte [V, S] | **Finns,** men kvartalsvis |

**Dagens uppgifter återskapar inte historien.** Dagens broschyr säger inte vad som gällde 2019, och dagens publiceringstid säger inte när kursen var känd då. Yahoos kursserie är dessutom från en enda ögonblicksbild, och fonder som lagts ned kan saknas.

## Varför ett test inte är rent
| Period | Fri data | Villkor | Problem |
|---|---|---|---|
| Före 2022 | Nej | Inget justerat NAV i svenska fonder före FI:s besked december 2021 | Fel regim och betald data |
| Mars–december 2022 | Ja, om fonden finns | Övergång | Bara 10 månader, med en räntechock |
| 2023 och senare | Ja | Närmast dagens | **Reserverad.** Skulle också förbruka slutprovet för ett fenomen vi redan har skäl att avvisa |

**En swingad kursserie är dessutom förorenad.** En nedjustering följs av en återgång, och det syns som omvänd autokorrelation. Vi kan inte rensa bort den, eftersom utfallet inte publiceras.

## Vad en mätning skulle kunna visa
Den enda frågan med fri data är: **finns autokorrelation i svenska räntefonder i mars–december 2022?** Det är beskrivande och inget lönsamhetstest, men bara på ett urval med överlevarbias och i en ovanlig period. **Jag rekommenderar inte att göra den nu.** Den ändrar inte beslutet: även ett starkt utfall löser varken swing, stängning eller villkor.

## Utkast till Fondbolagens förening, ej skickat
Skickas bara om du beslutar det. Lägg till namn före eventuellt utskick.

> **Till:** info@fondbolagen.se
> **Ämne:** Fråga om historiska fondkurser och dokumentation för forskning
>
> Hej,
>
> Jag bedriver privat, icke-kommersiell forskning om prissättning i svenska räntefonder. Jag har tre frågor:
>
> 1. **Historiska NAV-kurser.** Går det att få dagliga NAV-kurser för svenska räntefonder från NAV-centret för forskning, och i så fall hur långt tillbaka, med vilken licens och till vilken kostnad? Ingår fonder som har lagts ned eller gått samman, och finns tidpunkten för när varje kurs rapporterades?
> 2. **Värdering.** Har föreningen offentliga riktlinjer eller vägledningar för värdering av räntebärande instrument med låg likviditet, och för tillämpning av justerat fondandelsvärde? Finns uppgifter om när fonder har infört det?
> 3. **Stängningar.** Finns en offentlig förteckning över fonder som senarelade handel våren 2020, med datum?
>
> Jag köper inget i detta skede och vill bara förstå vad som finns. Tack på förhand.
>
> Med vänlig hälsning,
> [namn]

Adressen kommer från [föreningens sida om NAV-rapportering](https://fondbolagen.se/en/about-us/reporting-navs/).

## Källor
- [NAV-center](https://fondbolagen.se/om-oss/rapportering-av-nav-kurser/)
- [FI, fondinnehav per kvartal](https://www.fi.se/sv/vara-register/fondinnehav-per-kvartal/)
- [Nordnet om skrapning](https://www.nordnet.se/faq/ovrigt/regler-foer-scraping-och-automatisk-datainsamling)
- [Solactive SEK IG](https://www.etfstrategy.com/solactive-launches-sek-ig-credit-index-family-48595/), [NOMX Credit SEK](https://inv.institutionalinvestor.com/article/2bszjquci62sqgqnpfc3k/innovation/nasdaq-unveils-swedish-bond-indexes)
- [Nordic Bond Pricing](https://www.thewealthmosaic.com/vendors/nordic-bond-pricing/)
