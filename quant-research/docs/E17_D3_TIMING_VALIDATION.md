# E17-D3: tidsvalidering

**T1 föll och T2 föll. 1 av 100 provfall fick en genomförbar öppning cirka 32 handelsdagar före det verkliga offentliggörandet, och 5 av 100 har tidsfel (övre 95 %-gräns 10,2 % mot 5 %).** Reglerna kan därmed inte användas för ett lönsamhetstest: en tidig signal är look-ahead och snedvrider avkastningen åt det gynnsamma hållet.

Förregistrering: [E17_D3_PREREGISTRATION.md](E17_D3_PREREGISTRATION.md), fryst i `bfdeb33`. Förutsägelser förseglade i `b9f86fe` (`reports/e17_d3_predictions_digest.json`) innan något paket byggdes. Jämförelse: `reports/e17_d3_review.json`. Utslag: `config/edge_e17_d3_resolution.toml`.

## Händelsen
Det första offentliggörandet av ett undertecknat, definitivt avtal om kontantförvärv av bolagets stamaktier. Ett förslag, en intresseanmälan eller ett bud utan avtal blir aldrig händelsen. D3 tar det tidigaste av SEC:s mottagningstid för den första kvalificerande filingen, pressmeddelandets datumrad, ett pressmeddelandedatum i bilageförteckningen och en daterad mening om offentliggörandet i bakgrundsavsnittet.

## Hela universumet (982 affärer, 14 724 SEC-anrop)
| | Antal |
|---|---:|
| Tid fastställd | 936 |
| Tid oavgjord | 46 (varav 2 i D3-universumet) |
| Källa bland 880 handelsbara: SEC-mottagning | 797 |
| Källa: datum i bilageförteckning | 66 |
| Källa: bakgrundsavsnitt | 17 |
| Exakt tid / bara datum / datum med session | 808 / 76 / 8 (i universum B) |
| Handelsbara med offentligt förslag före avtalet | 101 |

## Blindprovet, 100 universumfall
| Tidskontroll | Antal |
|---|---:|
| Överens | 85 |
| Inte jämförd (granskaren uteslöt affären, se E1) | 10 |
| Oense, avgjort mot handlingarna | 5, alla till granskarens fördel |

| Fall | D3 | Verifierat | Fel |
|---|---|---|---|
| Frozen Food Express (39273) | 2013-05-29 öppning, från bakgrunden | 8-K 2013-07-15 09:02, öppning samma dag | **Tidig, cirka 32 handelsdagar.** Meningen "unable to enter into a tender and voting agreement prior to public announcement of a definitive agreement" beskriver förhandlingar, inte ett offentliggörande. Spärren "inte före undertecknandet" verkade inte, eftersom D3 inte fann något undertecknandedatum |
| Smart & Final (1563407) | Oavgjord, ingen kvalificerande filing | SC TO-C 2019-04-16 17:26 med pressmeddelande $6,50 som bilaga, öppning 2019-04-17 | Missat avtal. Bilagan till en filing där bolaget är föremål lästes inte |
| SMART Modular (1326973) | 2011-04-28 öppning | DEFA14A 2011-04-26 08:30 med avtal och $9,25 | 2 handelsdagar sen |
| PeopleSupport (1289001) | 2008-08-18 öppning, PREM14A | DEFA14A 2008-08-04 08:19 med avtal och $12,25 | 10 handelsdagar sen |
| Watford (1601669) | 2020-10-14 öppning | 8-K 2020-10-09 08:39, bilaga `exhibit991-october9.htm` med $31,10 | 3 handelsdagar sen. Bilagans filnamn fångades inte |

| Kriterium | Resultat | Gräns | Utfall |
|---|---|---|---|
| T1 tidiga signaler | 1 av 100 | 0 | **Föll** |
| T2 tidsfel | 5 av 100, övre gräns 10,2 % | < 5 % (högst 1) | **Föll** |
| U1 oavgjort i universumet | 1,7 % | ≤ 5 % | Klarat |
| U2 provfall utan verifierad öppning | 0 | ≤ 5 | Klarat |

## Vad felen säger
- **Bakgrundsavsnittet är den farliga källan.** 1 av 3 provfall med bakgrund som källa var tidigt. 17 handelsbara affärer i universumet bygger på den källan. Ett datum ur förhandlingshistoriken kan inte skiljas från ett offentliggörande med ordmönster.
- **Sena signaler kommer från bilagor som inte läses.** Tre av fyra sena eller missade fall hade priset i ett pressmeddelande som bilaga till en tidig filing, eller i en DEFA14A som D3 inte kvalificerade. Sena signaler gör ett lönsamhetstest försiktigt men tappar affärer och förskjuter inträdet efter den största kursrörelsen.
- **Inget av detta får rättas på det här provet.** En ny version av reglerna måste prövas på nya, olästa affärer.

Granskarna är tre AI-agenter ur samma modellfamilj, inte människor och inte fullt oberoende. Varje oenighet avgjordes av mig mot handlingarna; två bilagor hämtades från EDGAR för avgörandet.
