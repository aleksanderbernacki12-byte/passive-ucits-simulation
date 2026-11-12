# E17-D2: blind granskning av 60 affärer

**Granskarna fann inga falska fullbordanden, inga falska avbrott och inga fel utfall. De fann 1 affär som inte hör hemma och 2 fel tidsstämplar, varav en ligger på ett icke-bindande förslag före avtalet. K2 och K3 klaras. K4 faller: den frysta jämförelsekoden tidsmätte bara 45 av 52 affärer, och när de sju övriga mäts för hand faller K4 på båda rimliga läsningarna av "första offentliga meddelande".** Inga kurser är lästa.

Förregistrering: [E17_D2_PREREGISTRATION.md](E17_D2_PREREGISTRATION.md), punkt 5 och 6. Utslag: [edge_e17_d2_blind_resolution.toml](../config/edge_e17_d2_blind_resolution.toml). Jämförelsen: `reports/e17_d2_blind_review.json`, körd med `edge-e17-d2-blind-compare`.

## Vem som granskade, och vad det inte bevisar
- **Granskarna är tre AI-agenter ur samma modellfamilj som skrev D2 (Claude).** De är inte människor och inte fullt oberoende. De kan läsa en handling fel på samma sätt som D2 gör, och en sådan gemensam felläsning syns inte i en jämförelse.
- **Varje fall lästes av en granskare.** Ingen affär lästes två gånger, så **oenighet mellan granskarna är inte mätt**. Svaren visar olika format, till exempel ändringar som objekt eller som text, vilket tyder på olika agenter. Det säger inget om hur väl de stämmer överens.
- **Blindheten bygger på instruktionen.** Granskarna fick bara sina paket och förbjöds läsa repot, andra svar och webben. Det finns inget tekniskt lås som visar att förbudet följdes. Inget svar citerar något utanför paketen.
- **Svaren hashades och kopierades** till `reports/e17_d2_blind_answers/` före jämförelsen. Kontrollsummorna står i rapporten.
- **Utslagen är mina,** fällda mot de sparade SEC-handlingarna av samma författare som byggde B. Varje utslag har en citerad passage nedan, så att någon annan kan pröva det.

## Provet
60 affärer med frö `e17-d2-blind-20261112`: 45 som D1 kallade fullbordade och 15 andra. 53 ligger i B, 41 av dem fullbordade. Granskarna angav hög säkerhet i 42 fall, medel i 17 och låg i 1 (Palm 2007, som är utanför B).

## Rå överensstämmelse, före utslag
| Fält | Jämförda | Oense | Kommentar |
|---|---:|---:|---|
| Hör hemma | 60 | 8 | Alla 7 affärer utanför B uteslöts också av granskaren |
| Utfall | 45 | 0 | Jämförs bara när båda tar med affären |
| Kontantpris | 45 | 0 | |
| Första offentliga meddelande, högst fyra handelsdagar | 45 | 0 | |
| Första handling med pris | 45 | 3 | |

## Utslag på de elva oenigheterna
| Fall | Affär | Fält | Granskaren | Handlingarna | Utslag |
|---|---|---|---|---|---|
| 1 | Landry's 2008 | Urval | Ute: Fertittas osignerade bud på $23,50 kom först | Avtal undertecknat 2008-06-16 till $21,00. Kontrollägares going private är med under ett undertecknat avtal | B står |
| 3 | China XD 2020 | Urval | Ute: icke-bindande förslag på $1,10 först | Avtal 2020-06-15 till $1,20, så affären hör hemma. **Men B:s beslutstid ligger på förslaget** (se nedan) | B står i urvalet, fel tid |
| 15 | Cbeyond 2014 | Urval | Ute: pris $9,97–10,00 | "between $9.97 and $10.00 depending on the number of shares … outstanding". Fast totalbelopp, varken aktier, villkorad betalning eller delbud | B står |
| 19 | China Advanced Construction 2011 | Urval | Ute: osignerat bud först | Avtal 2011-10-24 till samma $2,65 | B står |
| 21 | Hutchinson 2015 | Urval | Ute: inte ett fast pris | "base consideration of US$3.62 per share, plus additional consideration of up to US$0.38 per share, depending on the level of cash". Villkorad betalning i sak. Den frysta ordlistan missade formuleringen | **Granskaren har rätt** |
| 42 | Harbin Electric 2011 | Urval | Ute: icke-bindande bud oktober 2010 | Avtal 2011-06-20 till $24,00 | B står |
| 45 | Optical Communication Products 2007 | Urval | Ute: Oplinks bud på $1,50 utan avtal | Principavtal till $1,65 i juni, undertecknat 2007-06-20 | B står |
| 48 | EMC Insurance 2019 | Urval | Ute: EMCC:s förslag på $30,00 | Avtal 2019-05-09 till $36,00 | B står |
| 5 | Allied Defense 2010 | Handling | 8-K 06:19:42 | B:s DEFA14A 06:17:48 är tidigare och anger priset | B står |
| 39 | Pioneer 2007 | Handling | DEFA14A 2007-05-21 16:41 | "calls for Olin to pay $35.00 in cash for each outstanding share". B:s handling kom dagen efter | **Granskaren har rätt.** En handelsdag sent |
| 56 | Bojangles' 2018 | Handling | DEFA14A 08:06:11 | Den sparade texten anger inget pris. Pressmeddelandet med $16,10 ligger i B:s 8-K 08:08:06. Samma öppning | B står |

**Det gemensamma mönstret:** sex av de åtta urvalsoenigheterna gäller samma sak. Ett offentligt kontantförslag utan avtal föregick det undertecknade avtalet, ofta från en kontrollägare. Granskarens fråga gällde "första transaktionen där någon erbjuder eller avtalar", och svarsfältet `signed_agreement_at_first_announcement` blev då falskt. D2:s regel (förregistreringen, punkt 1 och 4) tar med affären från det undertecknade avtalet. Utslagen följer D2:s regel. Ingen regel ändrades.

## Det som efterfrågades
| Kontroll | Resultat | Fall |
|---|---|---|
| Falska fullbordanden | **0 av 41** fullbordade i B (0 av 40 utan Hutchinson). Ensidig övre 95 %-gräns 8,6 % (8,8 %) | |
| Falska avbrott | **0 av 12** brutna eller överbjudna i B. Granskaren gav samma utfall även i de tre där den uteslöt affären | |
| Missade ändringar | **0.** Priset stämde i 45 av 45. Ändringarna som granskarna listade är förlängningar, avgiftsändringar eller konkurrerande bud, och alla stämmer med B:s kategori | |
| Fel affärstyp | **4 av 53** har B:s anbudsflagga trots att de är fusioner med röstning, utan SC TO-T eller SC 14D9 bland handlingarna. Flaggan ärvdes från D1 och påverkar varken urval eller utfall, men väl tidslinjen i ett test. Dessutom 1 villkorad betalning som räknats som fast pris | Condor, Cumulus, Pioneer, Bojangles'; Hutchinson |
| Fel tillkännagivandedatum | **2.** Pioneer en handelsdag sent. China XD 26 handelsdagar för tidigt, på ett icke-bindande förslag till $1,10 medan B anger avtalspriset $1,20 | Pioneer, China XD |
| Pris känt först efteråt | **2.** Hutchinsons B-pris $4,00 är det som betalades vid stängningen, inte det som var känt vid beslutet ($3,62–4,00). Cbeyonds $10,00 är övre gränsen av $9,97–10,00 | Hutchinson, Cbeyond |
| Oavgjorda fall | **0 i B.** Granskarna gav inget `unknown` eller `pending` för någon B-affär. Av de 7 utanför B gav de `unknown` i 5 | |
| Oenighet mellan granskarna | **Inte mätt,** varje fall hade en granskare | |

## K2, K3 och K4
| # | Gräns | Utfall | Klarad |
|---|---|---|---|
| K2 | 0 falska fullbordanden bland blinda fullbordade i B, alla sållningsflaggor handlästa | 0 av 41. Alla 108 flaggade lästa ([revisionen](E17_D2_OUTCOME_AUDIT.md)) | **Ja.** Svag styrka, gränsen utesluter bara felandelar över cirka 9 % |
| K3 | Högst 2 av 60 fel utfall och högst 3 av 60 urvalsfel i B, efter utslag | 0 fel utfall, 1 urvalsfel (Hutchinson) | **Ja** |
| K4 | Ingen beslutstid före första offentliga meddelande, högst 5 % mer än fyra handelsdagar efter | Koden: 0 av 45. För hand, alla 52 B-affärer: se nedan | **Nej** |

### Varför K4 faller trots att koden säger klarad
Den frysta jämförelsen (`compare_case`) mäter tiden bara när både granskaren och B tar med affären. Förregistreringen säger att K4 gäller provets affärer i B (`K4_timing` i `config/edge_e17_d2.toml`). Efter utslagen ligger 52 av provets affärer i B, och sju av dem tidsmätte koden aldrig. De mäts här för hand mot granskarens datum, med samma funktion för handelsdagar:

| Fall | Affär | Granskarens första offentliga | B:s beslutstid | Handelsdagar |
|---|---|---|---|---:|
| 1 | Landry's | 2008-01-28, osignerat bud | 2008-06-16, avtal | 97 |
| 3 | China XD | 2020-05-08, icke-bindande förslag | 2020-05-08, samma förslag | 0 |
| 15 | Cbeyond | 2014-04-21 | 2014-04-21 | 0 |
| 19 | China Advanced Construction | 2011-07-26, osignerat bud | 2011-10-24, avtal | 63 |
| 42 | Harbin Electric | 2010-10-11, icke-bindande bud | 2011-06-20, avtal | 174 |
| 45 | Optical Communication Products | 2007-04-23, bud utan avtal | 2007-06-20, avtal | 41 |
| 48 | EMC Insurance | 2018-11-16, förslag | 2019-05-09, avtal | 117 |

Två läsningar av "första offentliga meddelande" är möjliga, och K4 faller på båda:
- **Händelsen är det undertecknade avtalet,** som förregistreringens punkt 4 definierar. Då ligger fem av sju i tid. Men China XD:s beslutstid 2020-05-08 ligger före avtalets offentliggörande 2020-06-15. Gränsen tillåter inget sådant fall.
- **Ett offentligt kontantbud räcker.** Då ligger China XD i tid, men fem affärer ligger mer än fyra handelsdagar sent: 5 av 52, alltså 9,6 % mot gränsen 5 %.

Att K4 fortfarande står som `passed: true` i `reports/e17_d2_blind_review.json` beror på kodens täckning, inte på handlingarna. Koden ändrades inte efter att svaren lästs. Handräkningen ovan går före, och avvikelsen står i [beslutsloggen](DECISION_LOG.md).

## Vad det betyder för B utanför provet
Bedömning, inte mätning:
- **Förslag före avtal är vanligt i going private-affärer.** Provet har sex på 53. Marknaden kände då till ett kontantpris i månader innan avtalet. Ett inträde vid avtalet är en annan affär än ett inträde vid förslaget, och spreaden vid avtalet kan vara mycket mindre än vid förslaget. Tidsregeln kan dessutom flytta beslutstiden till förslaget, som i China XD. [Tidsrapporten](E17_D2_ANNOUNCEMENT_TIMING.md) hittade 10 sådana misstänkta flyttar bland 34 långa.
- **Den villkorade betalningen hos Hutchinson** var formulerad som "additional consideration … depending on". Ordlistan fångar inte det. Ett fall på 53 tyder på några till i B, men intervallet är brett.
- **Anbudsflaggan** var fel i 4 av 53. Den får inte användas för tid till stängning utan ny kontroll.

Inget av detta har rättats i B. En rättelse vore en ny regel, och den ska förregistreras före körning.
