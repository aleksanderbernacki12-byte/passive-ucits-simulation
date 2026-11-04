# Globala datakällor

**USA är enda marknad där händelser med tidsstämpel finns gratis i bulk. Kurser med försvunna bolag är det svåra, och Tiingos gratiskonto är den enda fria kandidat jag hittat som ser användbar ut från 2016.** Inga kurser är hämtade, och inget är köpt.

**Märkning.** [V] läst i källan. [S] sökreferat eller andrahandskälla. [M] från minnet. Läst 2026-11-04. Kör om med `edge-e10-audit`, se [rapporten](../reports/edge_e10_data_audit.json).

## Händelser
| Källa | Innehåll | Tid | Kostnad | Hinder |
|---|---|---|---|---|
| **SEC EDGAR index** | Alla inlämningar sedan 1994Q3 [V] | Inlämningsdag i index, exakt tid i filhuvud [M] | Gratis [V] | **Kräver angiven kontakt i varje anrop [V].** Högst 10 anrop per sekund [V] |
| **SEC insynsdata, formulär 3–5** | XML sedan 2006, med ändringar [S] | Publicerat kvartalsvis, varje inlämning har datum | Gratis | Samma |
| **SEC SC TO-I** | Offertdokument för återköp [V] | Som ovan | Gratis | Odd-lot-villkor står i löptext |
| **XBRL, SEC** | Räkenskaper [M] | Som ovan | Gratis | Inte kontrollerat |
| **FI, ESMA, blankning** | Offentliga korta positioner [M] | Oklar historik | Gratis | Inte kontrollerat |
| **Specialsitsdigest** | Öppna erbjudanden, 25+ marknader [V] | Nu, inte historik | Gratis att läsa | Sekundärkälla |

**Stopp 2026-11-04.** Ett anrop till EDGAR-index med verktygsnamn utan kontaktuppgift svarade 403, "Undeclared Automated Tool". Jag försökte inte igen med en annan identitet och använde inte din e-post. Därför är **antal avknoppningar per år inte uppmätt.** Koden kräver `SEC_USER_AGENT` från miljön och innehåller ingen kontaktuppgift.

## Kurser
| Källa | Avnoterade | Ojusterat | Kostnad | Villkor | Bedömning |
|---|---|---|---|---|---|
| **Tiingo** | Finns i listan, se nedan | Oklart, inte läst | "All accounts are free" [V]. 500 symboler per månad [S] | **Internt och personligt bruk, ingen spridning** [V] | **Kandidat.** Kräver ditt konto |
| **EODHD** | Ja för USA [S], tickerfel rapporterade [S] | Ja [V tidigare] | 19,99 dollar per månad [S] | Personlig plan finns | Kräver köp |
| **Sharadar** | Ja, från 1998 [S] | Okänt | Pris okänt | Okänt | Kräver köp |
| **Norgate** | Ja, plus indexlistor [S] | Okänt | Betald, prov två år [S] | Okänt | Kräver köp |
| **CRSP via WRDS** | Referensstandard [M] | Ja [M] | Lärosäte | Akademiskt | Kräver anknytning |
| **Yahoo** | Nej | Nej | Gratis | Saknar licens | Duger inte. Se E4 |
| **Kenneth French** | Faktorer, inte aktier | | Gratis [S] | Akademiskt bibliotek | **Används som jämförelse** |

## Prov på Tiingos lista, utan kurser
Listan är öppen och innehåller bara symboler, börs, typ och datum. 109 194 rader totalt, 16 268 noterade amerikanska aktierader.

| Slutår, noterade | 2009 | 2011 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Rader | 41 | 77 | 142 | 151 | 297 | 428 | 609 | 608 | 550 | 533 | 880 | 999 |

| Slutår, OTC | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rader | 29 | 18 | 22 | 44 | 829 | 1 441 | 980 |

- **Tolkning.** Försvunna rader är få före cirka 2015, och OTC-historiken är tunn före 2017. Det talar för **start 2016** och mot äldre test. Beslutet bygger bara på antal, inte utfall.
- **Prov på 20 avknoppningar från minnet:** 19 hittades, 1 fel typ (Time Inc klassad som fond).
- **Provet är ingen täckningsgrad.** Jag skrev listan efter att ha sett delar av filen, och valde till exempel `MNKKQ` för att jag sett den. Det visar att konkurser kan ligga under slutlig symbol, inget mer.
- **Fällor:** 739 återanvända symboler. `ADT` slutar 2020-05-01, trots att jag minns uppköp 2016, vilket kan vara blandade bolag. Historik ligger under sista symbolen, så namnbyten måste kopplas.
- **Inte kontrollerat:** själva kursserierna, justeringar och slutkurser.

## Handel från Sverige
| Punkt | Läge |
|---|---|
| Amerikanska aktier | Går att köpa på ISK enligt flera sidor [S]. Enskilda bolag måste kontrolleras i mäklarens lista |
| Amerikanska fonder och ETF:er | Stoppas vanligen av PRIIPs [S]. Stänger slutna fonder [A] |
| Courtage | Mini 0,25 %, minst 1 kr, enligt jämförelsesida [S]. Forumuppgift om högre miniminivå [S]. **Avanzas prislista gick inte att läsa** |
| Växling | 0,25 % per affär [S], alltså 0,50 % per runda |
| Utdelningsskatt | 15 % med W-8BEN [S] |
| Erbjudanden | Inget hittat om hur Avanza och Nordnet hanterar amerikanska återköp |

## Andra marknader
| Marknad | Händelsedata | Kurser | Tillgång | Bedömning |
|---|---|---|---|---|
| Kanada, SEDAR+ | Inte kontrollerat | Inte kontrollerat | Sannolikt [A] | Odd-lot förekommer [V], för få för att prioritera |
| Storbritannien, RNS | Inte fri bulk [M] | Inte kontrollerat | Fonder kan stoppas av regler [A] | Inte nu |
| Japan | TOB-data oklar | Inte kontrollerat | Oklar hos svensk mäklare | Söket gav inget. **Inte bedömt** |
| Övriga EU | Register per land | Svaga | Varierar | Samma hinder som FI |

## Vad som ska göras först
1. **Du anger en kontakt** för SEC, om du godkänner det. Det kostar inget och mäter händelserna.
2. **Du skapar ett gratiskonto** hos Tiingo, om du godkänner villkoren. Nyckeln läggs i miljön, aldrig i kod.
3. **Inget köp.** EODHD blir aktuellt först om Tiingo misslyckas och du beslutar det. Köp ska inte göras före täckningsprovet.

## Källor
[SEC, åtkomstregler](https://www.sec.gov/os/accessing-edgar-data), [SEC, insynsdata](https://SEC.gov/files/insider_transactions_readme.pdf), [Tiingo, villkor](https://www.tiingo.com/documentation), [EODHD, avnoterade](https://eodhd.com/financial-apis/delisted-stock-companies-data-2), [jämförelse av kursleverantörer](https://businessquant.com/resources/eod-stock-data-apis), [Norgate](https://concretumgroup.com/how-to-construct-a-survivorship-bias-free-database-in-norgate-using-python/), [FinBas](https://houseoffinance.se/data-center/finbas/stocks-timeseries/), [FI, allmänna handlingar](https://www.fi.se/sv/om-fi/kontakta-oss/allmanna-handlingar/), [ISK-guiden, Avanza mot Handelsbanken](https://isk-guiden.se/avanza-vs-handelsbanken/), [Specialsitsdigest](https://specialsitsdigest.com/odd-lot-tender-offers/).
