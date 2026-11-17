# Datastrategi efter E18

**Skriven 2026-11-17.** Inget är köpt, ingen strategi är byggd och inget backtest är kört. Inga sannolikheter för framgång anges. E18 är stängd som DATA-BLOCKED och lågprioriterad.

**Märkning.** [V] läst i leverantörens egen dokumentation. [S] sökreferat eller tredje part. [M] mätt i det här projektet. [A] mitt antagande.

## Rekommendation: **A. En månad Sharadar Core US Equities Bundle förtjänar att övervägas.** Den används först bara för att mäta styrka i tre frysta spärrar.
- **Pris:** cirka 69 dollar för en månad. Uppgiften lästes på Nasdaq Data Link 2026-11-05 och ska läsas om före köp.
- **Värdet:** köpet gör tre amerikanska hypoteser prövbara på riktigt: E12 insynskluster, E14 aktivist-13D och E15 kursdrift efter rapporter. Signalerna finns redan gratis från SEC. Det som saknas är kurser för bolag som försvunnit med en stabil identitet, och just det har projektet redan mätt hos Sharadar: 96,1 % av försvunna börsnoterade rörelsebolag täcks [M, E12-G2].
- **Den första användningen läser ingen signalavkastning.** Den mäter med slumpade placeboportföljer hur mycket avkastningen spretar (spårningsfel), och därmed hur liten effekt varje test kan upptäcka (MDE). Ligger MDE över kostnaden eller över en rimlig effekt stoppas hypotesen där.
- **Det här är inget köpbeslut.** Köpet kräver ditt godkännande och tre förberedelser:
    - de tre spärrarna låses i Git före köpet
    - Sharadars licens läses, inklusive vad som gäller för sparad data efter uppsägning
    - priset bekräftas

**Varför inte B eller C:**
- **B:** det finns ingen kandidat i registret som i dag går att pröva avgörande med gratis data. Alla gratisvägar har stannat på kurser för försvunna bolag, för få oberoende tillfällen eller kostnader (se tabellen nedan).
- **C:** akademisk åtkomst (CRSP, Compustat, TAQ via WRDS, FinBas) vore det bredaste lyftet. Men åtkomsten är inte bekräftad för en privat forskare, licenserna gäller akademisk forskning, och användning för egen handel är tveksam. Vägen bör utredas parallellt, men forskningen bör inte vänta på den.

## Uppgift 2: vad som stoppade varje hypotes
Bara hypoteser som stoppats av data räknas som lösbara med köp. Ekonomiskt avvisade räknas inte.
| Hypotes | Kurser för försvunna bolag | Kurser för tillfälliga instrument | Historiska köp- och säljkurser | Händelser punkt-i-tid | För låg styrka | Svag ekonomi oavsett data |
|---|---|---|---|---|---|---|
| A, B, E1, E2 (testade) | | | | | | **Ja**, avvisade på data |
| E8, E11, R1–R3, Strategi C | | | | | | **Ja**, avvisade före test |
| E9 | (U1, men sekundärt) | | (K1) | | **Ja**, 14 säsonger | **Ja**, cirka 0,38 % per år |
| R4 / indexändringar | | | | | **Ja**, cirka 7 + 7 händelser | Effekten har avtagit |
| E3 | | | | **Ja**, fondflöden | | Effekten är liten (0,05–0,08 %) |
| E4 svenska insynsköp | **Ja** (svenska) | | | **Ja**, FI:s export stoppar vid 1 000 rader | | |
| E5 nordisk PEAD | **Ja** (nordiska) | | | Förväntningar saknas | | |
| E6 svenska avknoppningar | Delvis | | | | **Ja**, cirka 50 på 24 år | |
| E10 / E13 amerikanska avknoppningar | **Ja** (E13 föll på överlevnadsglapp) | | | | **Ja**, cirka 51 effektiva | |
| E12 amerikanska insynskluster | Löst med Sharadars identitet [M] | | Spreadar antagna | | **Oklart:** MDE 3,8–6,4 % per år mot kostnad 3,1–3,9 % | Möjligen, efter första dagen [S] |
| E14 aktivist-13D | **Ja** | | | Gratis i SEC (formulärtyp) [M] | Oprövad | Oklart om något återstår efter registreringen |
| E15 PEAD ur XBRL | **Ja** | | | Gratis i SEC, men utan symbol [M] | Liknande E12, 3,6–7,6 % [M] | Driften omstridd [S] |
| E16 ändrad 10-K-text | **Ja** | | | Gratis i SEC | Oprövad | Oklart om köpsidan bär |
| E17 kontantuppköp | | | (spreadar i små mål) | **Ja**, händelser tolkade ur text föll | Klarade (MDE 2,5 %) | |
| E18 teckningsrätter | **Ja** | **Ja** | **Ja** | Gratis | | Belagda kostnader 10–30 % |

**Mönster:**
- Den största enskilda flaskhalsen är **kurser för försvunna bolag med stabil identitet**. Den stoppar E4, E5, E10, E13, E14, E15 och E16.
- För **USA** finns en billig lösning som redan är delvis prövad (Sharadar).
- För **Sverige** finns ingen bekräftad billig lösning.
- Köp- och säljkurser bakåt i tiden och tillfälliga instrument är dyra överallt, och gäller främst E18.

## Uppgift 3: källor
| Källa | Försvunna bolag | Bolagshändelser och id | Köp- och säljkurs, volym | Punkt-i-tid | Tillfälliga instrument | Djup | Pris | Licens | Privat forskare |
|---|---|---|---|---|---|---|---|---|---|
| **Sharadar (Nasdaq Data Link)**, USA | **Ja**, 96,1 % av försvunna rörelsebolag i provet [M] | ACTIONS, permaticker, CIK via TICKERS [M]. Flyttar historik till efterträdares CIK och skarvar återanvända symboler [M] | Volym ja, köp- och säljkurs nej [A] | Fundamenta med datum per rapport [S] | Nej | Kurser från 1997 [S] | Prices 39 dollar per månad, Bundle 69 dollar per månad eller 499 per år [S, läst 2026-11-05] | Personlig licens. Vad som gäller för sparad data efter uppsägning är **oläst** | Ja |
| **Norgate**, USA, Kanada, Australien | Ja, i Platinum och Diamond [V] | Ja [S] | Volym ja, köp- och säljkurs nej [A] | Historiska indexmedlemmar [S] | Nej | Platinum från 1990, Diamond från 1950 [V] | Platinum 630 dollar per år, eller 346,50 för sex månader [V] | Data via deras program och prenumeration [A] | Ja |
| **EODHD**, global | Säger att försvunna bolag finns kvar [V], men täckningen per börs är obekräftad, och Stockholm är inte nämnt | Svagare identitet än Sharadar [M, E12] | Volym [A] | — | Nej | 30+ år [V] | 19,99 dollar per månad [V] | Personlig licens; villkoren inte lästa | Ja |
| **Börsdata**, Norden | **Okänt**, dokumentationen nämner inget [V] | — | — | — | Nej | 20 år kurser [V] | Pro+, pris inte bekräftat [S] | **Användning direkt eller indirekt i vinstdrivande syfte är förbjuden** [S, villkor]. Olämplig för handel | Ja, efter 6 månaders medlemskap för API [S] |
| **Nasdaq HistoricalView**, Norden | Ja (order- och avslutsdata) [V] | Orderboks-ID | **Ja**, fullt orderdjup [V] | Ja | **Ja** | Äldre filer via säljavdelningen [V] | Från 436 euro per tillgångsslag, utan offert [S] | Internt bruk [S] | Ja, men dyr och tung |
| **FinBas** (SHoF), Sverige | Hela historiken sedan 1912 [V]. Rätter är odokumenterade | Bolagshändelser [V] | Okänt | — | Okänt | 1912– [V] | Gratis med åtkomst | Akademisk | **Kräver SWAMID**, alltså anställd eller student vid svenskt lärosäte [V] |
| **CRSP/Compustat/TAQ** (WRDS), USA | Ja, standard [A] | PERMNO | **Ja (TAQ)** | Ja | Delvis | Från 1926 | Via lärosäte | Akademisk | Kräver anknytning |

Ingen uppgift om att en funktion "inkluderar" försvunna instrument har antagits utan stöd. Där dokumentationen tiger står "okänt".

## Uppgift 4: forskningsvärde per alternativ
| Alternativ | Kostnad | Hypoteser som blir prövbara | Hinder som återstår | Styrka | Genomförande | Insats |
|---|---|---|---|---|---|---|
| **Sharadar Bundle, 1 månad** | Cirka 69 dollar (cirka 750 kr), möjligen 2 månader | **E12-G3, E14, E15.** E13 får data men stannar på styrka. E16 tekniskt, men köpsidan är oklar | Kostnader i små amerikanska bolag (3–4 % per år med IBKR [M]), 15 % källskatt på utdelningar, publicerad nedgång för PEAD | MDE 3,6–7,6 % per år enligt tidigare modeller [M]. **Det är den första frågan köpet ska avgöra** | IBKR ISK finns sedan september 2025 [S]. Aktierna går att handla, men spreadarna är antagna | Cirka 20–30 timmar för E12-G3 [M, plan], plus cirka 30–60 timmar för E14 och E15 [A] |
| Norgate Platinum | 346,50 dollar för 6 månader | Samma som Sharadar, med längre historik (1990–) | Ingen koppling till SEC:s CIK, så identiteten måste byggas om [A]. Data bara via deras program | Längre historik ger fler år | Samma | Mer integrationsarbete än Sharadar |
| EODHD Historian | 19,99 dollar per månad | Eventuellt samma, om täckningen av försvunna bolag håller | Identiteten var svagare redan i E12 | — | — | Täckningen måste prövas först |
| Börsdata Pro+ | Okänt | E4 och E5 bara om försvunna bolag ingår, vilket är okänt | **Villkoren förbjuder vinstdrivande användning** | — | — | — |
| Nasdaq HistoricalView | Minst 436 euro, utan offert | E18 och svenska spreadar | E18:s belagda kostnader | — | — | Stor |
| Akademisk åtkomst | Tid, eventuellt en kurs | E4, E5, E6, E12–E16, plus TAQ för spreadar | Licens för akademiskt bruk, användning för egen handel tveksam. Oklart om det går | Bäst | — | Lång startsträcka |

## Konkret väg för alternativ A, när du beslutar
1. **Före köpet, gratis:**
    - läs Sharadars licens med ditt gratiskonto, särskilt om data får sparas efter uppsägning
    - bekräfta priset
    - lås de tre spärrarna i Git: E12-G3 (placebo-spårningsfel och MDE), E14-G1 (styrka) och E15-G1 (styrka)
    - ingen av spärrarna läser signalavkastning
2. **Köpmånaden:** hämta SEP, ACTIONS, TICKERS och SF2 för 2006–2022 en gång. Spara kontrollsummor, och spara data bara om licensen tillåter det.
3. **Stopp per hypotes:** MDE över den centrala rimliga effekten eller över rundkostnaden betyder NO-GO före varje lönsamhetstest. Lönsamhetstester förregistreras separat.
4. **Slutprovet från 2023** används inte för utveckling.

## Svensk data, parallellt och utan kostnad
Två mejl som du själv kan skicka, om du vill:
- **Börsdata:** ingår försvunna bolag i API:t, och gäller förbudet mot vinstdrivande användning en privatperson som forskar för egen handel?
- **Swedish House of Finance:** får en enskild person tillgång till FinBas, till exempel som student på en fristående kurs, och tillåter licensen användning för egen förvaltning?

Ingen svensk hypotes bör prövas innan något av svaren är ja.
