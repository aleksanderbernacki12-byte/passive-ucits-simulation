# E17-D3: granskning av ersättning och struktur

**Anbudsflaggan är tillförlitlig (C2: 0 fel av 100). Klassningen av ersättningen är det inte: C1 föll med 3 fel av 100 (övre gräns 7,6 % mot 5 %), E1 föll med 9 felaktigt medtagna av 100 (15,2 % mot 5 %) och E2 föll med 3 felaktigt uteslutna av 8.** Felen går åt båda hållen: villkorade betalningar missas, och ofarliga ord utlöser uteslutning.

## Regeln
Priset är det belopp avtalet definierar som Merger Consideration eller Offer Price, annars det första kontantpriset per aktie. Det slutligen betalda beloppet används aldrig. Fast pris behålls, ett intervall på högst 2 % behålls med det lägre beloppet, allt annat (villkorat, CVR, earn-out, justering för nettokassa, spärrat belopp, aktier eller val) utesluts. Senare budhöjningar ändrar aldrig händelsepriset.

## Universumet
| Klass bland universum B | Antal |
|---|---:|
| Fast | 880 |
| Snävt intervall | 2 |
| Pris ej tolkat (kvar, ej handelsbart) | 13 |
| Villkorad / nettokasse-justering / aktier eller val | 4 / 3 / 3 |

| Struktur bland 880 handelsbara | Antal | Vad en svensk innehavare måste göra |
|---|---:|---|
| Fusion med röstning | 586 | Inget. Aktierna löses in kontant vid fusionen |
| Tvåstegsbud med angiven efterföljande fusion | 264 | Att lämna in är frivilligt; ej inlämnade aktier löses in kontant i fusionen |
| Bud och röstning | 19 | Inlämning kan krävas; efterföljande fusion ej bekräftad |
| Okänd | 11 | Okänt |

Om IBKR:s svenska ISK tar emot anbudsinstruktioner är fortfarande inte verifierat.

## Blindprovet
| Kriterium | Fel | Övre gräns | Gräns | Utfall |
|---|---:|---:|---:|---|
| C1 pris eller villkorad betalning | 3 av 100 | 7,6 % | 5 % | **Föll** |
| C2 anbudsflagga | 0 av 100 | 3,0 % | 8 % | Klarat |
| E1 felaktigt medtagna | 9 av 100 | 15,2 % | 5 % | **Föll** |
| E2 felaktigt uteslutna | 3 av 8 | 71 % | 25 % | **Föll** (kunde inte klaras med 8 fall) |

**C1:**
- CorePoint: $15,65 plus extra kontanter om skattefrågan med IRS löses under en reserv på $160 miljoner. Villkorat; D3 sa fast.
- Sears Hometown: $2,25 "subject to an upward adjustment" om en försäljning av Outlet-delen genomförs. Villkorat; D3 sa fast.
- Smart & Final: inget pris alls, eftersom avtalet missades (se tidsvalideringen).

**E1:**
- Inte börsnoterade (OTCQX, OTCQB, OTC Bulletin Board, OTC Pink): Diversicare, InfoLogix, Optio, InsPro, Bank of the Carolinas. Fem av nio. Dessa är **ärvda från D2:s universum B**, vars noteringsregel läste årsredovisningen.
- Aktier i ersättningen: K2 ($10,85 plus 0,1086 Jarden-aktie), Bank of the Carolinas (bara aktier).
- Villkorat: CorePoint, Sears Hometown.
- Inte en kontantaffär för stamaktien: InsPro (stamägarna får ingenting; D3 tog $5,00 från något annat), La Quinta (kontanter först efter utdelning av CorePoint-aktier; D3 tog dessutom priset efter omvänd split, $16,80 i stället för $8,40).
- Avgjort till D3:s fördel: BioSphere, där $4,38 är ett angivet kontantpris som härleds ur ett totalbelopp. Ingen fryst uteslutningsregel gäller.

**E2, falsklarm som uteslöt rena kontantaffärer:**
- Corindus: tickern "CVRS" träffade tecknet för CVR.
- Datascope: "Adjusting for Datascope's net cash position" i en mening om företagsvärde.
- Globecomm (köpare Wasserstein): "earn-out fair value adjustments" i en not om justerad EBITDA.

## Slutsats
Ordmönster skiljer inte villkorade priser ("incremental cash", "upward adjustment") från ofarliga omnämnanden ("net cash position", en ticker). En skattning ur provet: cirka 9 % av de 880 handelsbara affärerna (95 %-intervall cirka 4–16 %) hör inte hemma i universumet, och cirka 2–3 % har ett felklassat pris. Anbudsflaggan från faktiska formulär håller.
