# E9-G1: marknadsuniversum

**U1 föll. Ingen fri källa ger, för hela Stockholmsbörsen inklusive senare avnoterade bolag, både historiskt marknadsvärde eller antal aktier och beslutade kontantutdelningar med betalningsdag.** Marknaden byts inte ut mot OMXS30-bolag eller överlevare, enligt förregistreringen.

## Tre alternativ
| Alternativ | Vad det är | Bedömning |
|---|---|---|
| Hela Nasdaq Stockholm Main Market | Den marknad som genererar flödet. Rätt nämnare för betalningsavkastningen | **Valt som universum.** Data saknas gratis (nedan) |
| Brett svenskt index (OMXSPI) | Omfattar alla aktier på Stockholmsbörsen och har historik från 2008-11-17 [M] | Bra mått på avkastning, men ger inte betalningsflöden; indexets ex-justering får inte användas för det |
| OMXS30 | 30 mest omsatta aktier. Handelsbart via ETF | **Instrumentet, inte marknaden.** Att räkna flödet bara från OMXS30-bolag vore en smalare ersättning |

## Kandidatkällor, prövade 2026-11-16
| Källa | Listning punkt-i-tid | Antal aktier / marknadsvärde | Utdelning med betalningsdag | Avnoterade |
|---|---|---|---|---|
| api.nasdaq.com/nordic | Bara dagens bolag | Bara i dag | Nej | Nej |
| indexes.nasdaqomx.com, fria sidor | Nej | Vikter och bolagshändelser kräver abonnemang [M] | Nej | — |
| Nasdaqs nyhetsarkiv (api.news.eu.nasdaq.com) | Kan inte bläddras djupt per marknad; per bolag från 2005–2009 [M] | Nej | **Ja, i text per bolag** | Bara om namnet är känt |
| Yahoo chart | Bara bolag som finns kvar | Nej | Ex-dag och belopp, ingen betalningsdag | Nej |
| Euroclear Sweden, offentliga sidor | Nej | Nej | Ingen samlad lista [S] | — |
| Finansinspektionens register | Nej | Nej | Nej [A, registren gäller insyn, blankning och prospekt] | — |

**Det som saknas** är en tabell per bolag och år med antal aktier, plus beslutade utdelningar med avstämnings- och betalningsdag, för alla noterade bolag. Nyhetsarkivet räcker för att *kontrollera* ett urval men inte för att *bygga* universumet: det kräver textklassning av tusentals meddelanden, och E17 visade att det inte går att göra punkt-i-tid med fasta regler.

**Konkret lösning, inte tillåten nu:** FinBas (Swedish House of Finance) har svenska kurser, antal aktier och utdelningar inklusive avnoterade bolag men kräver anknytning till ett lärosäte. Kommersiella källor (till exempel Börsdata, FactSet) är köp.

## Täckning av avnoterade (V4)
Kan inte mätas utan en U1-källa. Ramen för valideringen, E1:s 76 aktier med utdelningar, innehåller bara överlevare.

## Hur stor del av marknaden OMXS30-bolagen står för
Kan inte beräknas gratis, eftersom marknadsvärde per bolag och år saknas. Därför finns ingen förregistrerad smalare reservdesign.
