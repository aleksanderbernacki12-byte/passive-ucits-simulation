# Genomgång av dataleverantörer

**Läst 2026-11-04. Inget köpt, ingen inloggning, inget konto skapat.**
**[V]** läst på leverantörens eller en högskolas sida. **[S]** andrahandskälla eller sökreferat. **Okänt** betyder att jag inte kunde bekräfta det, inte att det saknas.

## Rekommendation
**Köp inget nu.** Inget experiment beror ännu på betald data. E2-T1 kan falsifieras med gratisdata. Betald data blir motiverad först om E2-T1 överlever.

**En fråga till dig kan ändra allt:** har du anknytning till ett svenskt lärosäte? Annars är FinBas och LSEG via högskola inte tillgängliga för dig, och jag bör inte anta något annat.

## Jämförelse
| Krav | FinBas | Börsdata Pro+ | LSEG via högskola | Nasdaq Nordic | EODHD | Yahoo (nuvarande) |
|---|---|---|---|---|---|---|
| Pris | "Mainly free of charge" [V, Uppsala] | Cirka 59 euro per månad [S, tredje part] | Licens via högskola [V] | HistoricalView 436 euro per månad per tillgångsslag. Nordic Equity End-of-day Enterprise 986 euro per månad [S, sökreferat av prislistan oktober 2026] | 19,99 dollar per månad [V] | Gratis |
| Vem får använda | **Svenskt akademiskt nätverk** [V] | **Privatpersoner,** eget avtal [V] | **Kurs, uppsats eller forskning** [V] | Kommersiellt, med avtal [S] | Personliga och kommersiella planer [V] | Saknar licens |
| Kommersiell forskning | **Okänt, troligen nej.** Villkorssidan gick inte att läsa | **Nej,** API får inte användas kommersiellt [V] | **Nej** vid andra lärosäten [S]. Svenska villkor måste läsas | Ja, med avtal | Kommersiell plan finns [V] | Nej |
| A/B och andra slag | Okänt, troligen | Okänt | Okänt, troligen | Ja, börsens data | Okänt | Ja, vissa |
| Ojusterade kurser | Okänt | Okänt | Okänt | Sannolikt, officiella kurser | **Ja,** `close` "as traded" [V] | **Nej,** omskalade |
| Bolagshändelser | **Ja** [V] | Okänt | Okänt | **Separat produkt** [S] | Utdelning och split, oklart för Sverige | Bristfälliga |
| Avnoterade slag | Okänt, trolig bred täckning | Okänt | Okänt | Okänt | Finns generellt [V]. Stockholm okänt. Återanvända kortnamn är en känd fälla [S] | **Nej** |
| Historiska bud och utbud | Okänt | **Sannolikt nej** | Okänt | **Ja, bästa bud och utbud vid stängning** i End-of-day [S] | Okänt, troligen nej | Nej |
| Dagsvolym | Okänt, troligen | Okänt | Okänt | **Ja** [S] | Ja [V] | Ja |
| Tidsstämplar | Okänt | **Nej,** bara slutkurser [S] | Okänt | ITCH-loggar, 30 dagar tillgängliga enligt äldre sida [S] | Okänt för Sverige | Nej |
| Indexlistor | Okänt | Okänt | Okänt | Separat | Okänt | Nej |
| API eller export | Nedladdning via inloggning [S] | **REST API,** upp till 20 års kurser [S] | Workspace och Datastream | SFTP [S] | **API** [V] | Otillförlitlig |
| Historik | Sverige från 1912 [V] | Upp till 20 år [S] | Okänt | Okänt | 30+ år [V] | Från 2000-talet |
| Lagras och delas | Okänt | **Får inte delas** [V] | Lagring kan begränsas [S] | Får inte spridas [S] | Okänt | Olämpligt att sprida |

## Enskilda bedömningar
**FinBas.** Bäst för E2 **om** du har tillgång. Innehåller slutkurser, bolagshändelser och grunddata [V]. Finansieras av Nasdaq [V]. Fälten (bud, utbud, ojusterat, avnoterat) gick inte att läsa. **Fråga SHoF:s support, utan kostnad.** Akademiskt syfte krävs, så kommersiell användning är osannolik. Att starta eget akademiskt projekt enbart för åtkomst bör inte göras.

**Börsdata Pro+.** Praktiskt men otillräckligt för E2. Saknar intradag och troligen bud och utbud. Det kommersiella förbudet gäller API. **Olämpligt om forskningen ska bli affärsverksamhet.**

**LSEG via högskola.** Innehållsmässigt sannolikt starkt, men licensen gäller kurs, uppsats eller forskning, och i Uppsala med begränsat antal licenser [V]. Kräver anknytning.

**Nasdaq Nordic.** Den enda källa jag sett som bekräftat innehåller slutbud och slututbud. **Klart dyrast:** 986 euro per månad, med antagen kurs 11 kr cirka 11 000 kr, alltså 11–22 % av kapitalet varje månad. **Bara rimlig om något redan fungerar och kapitalet är större.** Den tidigare siffran 1 144 euro i [datagenomförbarheten](EDGE_DATA_FEASIBILITY.md) kommer från ett sökreferat av samma typ, och stämmer inte med oktober 2026-listans 436 euro. **Sidorna svarade inte vid direkt läsning, så fråga datasales@nasdaq.com innan något tal används.** Webbgränssnittet saknar äldre historik i testet.

**EODHD.** Billigaste kandidat för **ojusterade kurser,** som skulle ersätta prisnätsfiltret och kanske låta E1 prövas på fler bolag. **Inga bud och utbud.** Stockholm, A/B-slag och avnoterade bolag är obekräftade. Kort prov kan övervägas om E2-T1 eller en ny körning av E1 kräver det.

## Är slutkurser tillräckliga för E2?
**Inte för att bekräfta, men för att förkasta.**
- **Förkasta:** om gapet inte täcker kostnaden ens med optimistiska antaganden räcker slutkurser.
- **Bekräfta:** nej. Två slutkurser kan vara från olika tider, och spreaden är det som avgör.
- **Bud och utbud:** avgörande för bekräftelse.
- **Bolagshändelser:** avgörande redan nu, se E1:s datafel.

## Minsta datamängd
**Steg 1, nästa experiment, gratis:** Yahoo-slutkurser och volym för A och B 2017–2022, prisnätsfilter, lista över bolagshändelser för paren ur Skatteverkets aktiehistorik för hand.

**Steg 2, bara om steg 1 överlever:** ojusterad slutkurs, bästa bud och utbud vid stängning, volym och bolagshändelser, för högst 14 par 2017–2022. Alternativ i ordning:
1. FinBas, om du har tillgång och fälten finns.
2. **Egen framåtblickande loggning av bud och utbud.** Gratis och utan köp, men tar månader. Villkoren för Nasdaqs sida måste läsas först.
3. Nasdaq, engångsuttag om det går. Be om offert. **Köp kräver ditt uttryckliga beslut.**

## Källor
[FinBas](https://houseoffinance.se/data-center/finbas/), [SHoF support](https://support.data.houseoffinance.se/), [Uppsala universitetsbibliotek](https://libguides.ub.uu.se/nek/ekonomisk_data), [Börsdata API](https://borsdata.se/en/info/api/api_page), [Börsdata Excel](https://www.borsdata.se/en/info/api/excelplugin), [prisjämförelse, tredje part](https://www.findmymoat.com/vs/b-rsdata-vs-world-bank-open-data-data-worldbank-org), [Nasdaq prislista](https://www.nasdaq.com/docs/data/Nasdaq-European-Other-Markets-Data-Products-Price-List-October-2026), [Nasdaq End-of-day](https://www.nasdaq.com/solutions/nasdaq-nordic-end-of-day-reports), [Nasdaq HistoricalView](https://www.nasdaq.com/solutions/data/nasdaq-nordic-baltic-historicalview), [EODHD priser](https://eodhd.com/pricing), [EODHD EOD-API](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes), [EODHD avnoterade](https://eodhd.com/financial-apis/delisted-stock-companies-data-2), [GWU om LSEG](https://libguides.gwu.edu/lsegworkspace), [Warwick om LSEG](https://warwick.libguides.com/buseco/workspace).
