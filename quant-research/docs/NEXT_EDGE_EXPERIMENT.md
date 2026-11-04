# Nästa experiment: E10-T1

**Valet är E10-T1, amerikanska avknoppningar. Protokollet fryses här, före alla kurser. Det är inte körbart förrän du godkänt två gratissteg, och det körs bara om täckningsspärren klaras.** Inget utfall är sett, och inget ger skäl att vänta sig vinst.

## Varför just denna
- **Bättre data än E4-A:** händelser finns gratis i bulk, och kurser med försvunna bolag har en fri kandidat. E4-A saknar båda.
- **Litet kostnadsproblem:** ett års innehav, så en runda per år. Bästa skyddet vi haft mot det som fällde E1 och E2.
- **Passar kapitalet:** ingen fart och ingen blankning.
- **Motskäl:** blandat stöd, med motstöd 2010–2019. Mekanismen är välkänd. Täckningen är obevisad.

## Vad som inte är rent
| Punkt | Läge |
|---|---|
| Period | **Ingen del ses som orörd.** Marknadshistorien är känd, och jag har läst sammanfattningar av utfall |
| Slutprovet från 2023 | Följer projektets regel: **hämtas och används inte.** Kurser stoppas vid 2022-12-30 |
| 21 dagars väntan | Motiverad av tvingad försäljning. **Jag hade läst Credit Suisses 27 dagar när jag valde.** Inte blint |
| Startår 2016 | Valt på radantal i Tiingos lista, inte utfall |
| Ren validering | Bara framåt, efter ett eventuellt positivt resultat |

## Protokoll E10-T1, fryst
| Punkt | Regel |
|---|---|
| Hypotes | Dotterbolag i amerikanska avknoppningar, köpta efter den första försäljningsvågen, ger positiv riskjusterad nettoavkastning under ett år |
| Händelser | Första 10-12B per CIK (`first_registrations`). Text ska ange utdelning av aktier till moderbolagets ägare. **Klassas innan kurser hämtas,** med en lista över varje avvisning |
| Tas bort | 10-12G, utländska emittenter, holdingomstruktureringar, fonder. Börsintroduktion med senare utdelning räknas från första reguljära handelsdag efter utdelningen |
| Universum | Första reguljära handelsdag på NYSE, Nasdaq eller AMEX, från 2016-01-01 till 2021-11-30 |
| Prisdata | Tiingo till och med 2022-12-30, justerat för avkastning och ojusterat för likviditet |
| Köp | Stängning, session 21 efter första (`holding_window`). Första dagen används aldrig |
| Filter vid köp | Kurs minst 1 dollar. Ordern högst 1 % av medianomsättning under de 20 sessionerna före. Inget annat |
| Försäljning | Stängning, 252 sessioner senare |
| Försvinnande | Sista kurs i huvudfallet. Stress: −30 % på sista kursen om orsaken inte är ett kontant bud (Shumway [M]) |
| Portfölj för test | Månadsvis, lika viktad över alla öppna innehav |
| Jämförelse 1 | Alfa mot Fama-French 5 faktorer plus momentum, Kenneth French, Newey-West med 6 laggar |
| Jämförelse 2 | Totalavkastning för IWM och SPY |
| Kostnad | `trade_cost`: Mini 0,25 %, växling 0,25 % per ben, slippage 0,05 %. Halv spread per bolag: Corwin-Schultz på de 20 sessionerna före, minst 0,05 %. Stress: spread × 2 |
| Valuta | Testet görs i dollar. SEK redovisas bara |
| Kapital | 50 000 och 100 000 kr, 5 platser, först till kvarn. Missade signaler redovisas |
| Skatt | Utdelning minus 15 %. ISK-skatt ingår inte i test, eftersom den inte beror på affär |
| Andra tider | Köp vid session 1 och 42 redovisas, och kan inte ge stöd |
| Moderbolag | Inte med |

## Spärr före avkastning
`coverage_gate`, körs på lista och kursdatum, **utan att avkastning beräknas:**

1. Minst 150 klassade händelser.
2. Minst 90 % har kursserie vid rätt datum.
3. Minst 85 % av de bolag som försvunnit före 2022-12-30 har serie fram till försvinnandet. Bolagsstatus tas från SEC-formulär.
4. Slumpvis kontroll av 20 händelser mot SEC-handlingar: minst 18 stämmer i symbol och datum.

**Klaras inte spärren stoppas E10 som datablockerad.** Inga kurser analyseras för att rädda den, och nästa steg blir EODHD-prov eller lärosätesdata, efter ditt beslut.

## Krav för att gå vidare, alla
1. Brutto månadsalfa över 0, med t minst 2,0.
2. Netto alfa, efter kostnaden ovan, minst **2,0 % per år vid 50 000 kr och 1,0 % vid 100 000 kr.** Det motsvarar 1 000 kr per år. Se [kostnadsrapporten](../reports/edge_e10_data_audit.json).
3. Netto över både IWM och SPY.
4. Positivt netto i minst 60 % av startåren.
5. Positivt brutto i båda delperioderna, start 2016–2018 och 2019–2021.
6. Klarar borttagning av bästa startåret och de 5 bästa händelserna.
7. Klarar stress på spread och försvinnanden.
8. Simulerade platser ger minst 1 000 kr per år netto vid 100 000 kr.

**Resultat:** alla klaras: **inte en fördel,** bara skäl till en framåtblickande papperslogg. Något krav missas: **E10 avvisas,** och kriterierna ändras inte. Styrkan räcker bara för stora effekter, så ett nej betyder inte att effekten är noll. Händelser i samma kvartal är inte oberoende.

## Det som behövs från dig
| Steg | Vad | Kostnad |
|---|---|---|
| 1 | Godkänn en kontaktuppgift till SEC, och lägg den i `SEC_USER_AGENT` | Gratis |
| 2 | Skapa ett gratiskonto hos Tiingo, och läs villkoren: internt och personligt bruk, ingen spridning | Gratis |
| 3 | Bekräfta att forskningen är personlig. **Vid kommersiellt syfte räcker inte kontot** | |

Jag kör sedan klassningen och spärren, och stannar där innan någon avkastning beräknas. Testkoden skrivs efter spärren och granskas mot detta protokoll.

## Om du inte vill
Då finns ingen kandidat med starkare data än E4-A. Mest ekonomiskt är ändå **mejlet till FI,** se [E4:s datavägar](EDGE_E4_DATA_ACQUISITION.md). Passivt är fortsatt ett fullt rimligt val.
