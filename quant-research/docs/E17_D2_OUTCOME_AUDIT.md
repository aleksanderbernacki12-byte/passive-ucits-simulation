# E17-D2: utfallsgranskning

**Alla 58 affärer som D1 inte kallade fullbordade, och alla 108 fullbordade affärer som det frysta sållet flaggade, är lästa mot SEC-handlingar. Av de 58 hör 30 inte hemma i universumet alls; bara 1 av 982 var genuint okänd, och den avgjordes.** D1:s största fel var inte utfallen utan urvalet: 19 av de granskade "fullbordade" affärerna var inte uppköp av bolaget som lämnade handlingen. Inga kurser är lästa. D1:s resultat är oförändrade.

Besluten per affär, med handlingsnummer, mottagningstid, citat och säkerhet, ligger i [edge_e17_d2_adjudication.toml](../config/edge_e17_d2_adjudication.toml) (166 fall) och [edge_e17_d2_rule_calls.toml](../config/edge_e17_d2_rule_calls.toml) (43 regelbeslut). Protokollet är [förregistreringen](E17_D2_PREREGISTRATION.md).

## Vem som läste, och vad det betyder
- **En läsare, samma författare som D1.** Jag kände till D1:s etiketter och många av affärerna från allmän kunskap. Besluten här är därför **inte blinda**. Det blinda provet redovisas i [den oberoende granskningen](E17_D2_INDEPENDENT_REVIEW.md).
- **Varje beslut vilar på en handling,** inte på att bolaget försvann. Där det enda beviset är en Form 25 eller Form 15 står det i filen och säkerheten är "medium" (17 fall). Tre fall har noterade motsägelser.

## De 58 icke-fullbordade: D1-etikett mot D2-beslut
| D1 | Antal | D2-beslut |
|---|---:|---|
| Brutna | 21 | 19 `terminated`. 2 ut: Cineverse är köparen, inte målet (1,50 dollar är ett golv i dess egen earnout); Highland Transcend är ett SPAC-bolag |
| Överbjudna | 21 | 17 `topped`. **2 `terminated`:** Emageon fick ett nytt avtal med AMICAS på 1,82 dollar, under 2,85, och China XD hade ingen annan budgivare alls. 2 ut: Conexant (hälften aktier), NuPathe (villkorad betalning) |
| Oavgjorda | 11 | **10 ut:** 5 delbud eller säljoptioner (Innoviva, Fundtech, Radvision, Donegal, CPA:18), 3 bud utan avtal (Craftmade, BlueLinx, Andatee), 1 SPAC (Alyst), 1 egen nyemission (Whitehawk). 1 `terminated`: China Advanced Construction |
| Ersatta | 5 | 4 ut: Palm (omkapitalisering), Elizabeth Arden (bud på 20 %), Asta (återköp), Sauer-Danfoss (bud utan avtal). 1 `terminated`: Pep Boys 2012, avbruten genom förlikning 2012-05-29 |

**Skillnad i definition mot D1:** D1 kallade varje avbrott som följdes av ett nytt avtal inom 30 dagar "överbjudet", oavsett pris. D2 kräver att den andra köparen betalar mer. Emageon är det tydliga exemplet. Dynegy är kvar som `topped` med säkerhet "medium": Icahn bjöd 5,50 mot Blackstones 4,50 inom 30 dagar, men den affären föll också i februari 2011.

## De 924 fullbordade: sållet och vad det fann
Sållet är mekaniskt och använder inte D1:s textregler. 108 affärer fick minst en flagga, alla lästes.

| Flagga | Villkor | Flaggade |
|---|---|---:|
| S1 | Fullbordan vilar bara på 8-K punkt 2.01 | 38 |
| S2 | 10-K eller 10-Q mer än 120 dagar efter utfallet | 69 |
| S3 | Mer än 365 dagar till utfall | 17 |
| S4 | 8-K punkt 1.02 mellan beslut och utfall | 45 |

| D2-beslut för de 108 | Antal | Kommentar |
|---|---:|---|
| `completed_as_agreed` | 49 | 13 av dem hade **fel fullbordansdatum** i D1, oftast en annan punkt 2.01 (tillgångsköp, kreditavtal) före den verkliga fusionen. Många S2 beror på att bolaget fortsatte rapportera för registrerade obligationer |
| `completed_revised` | 6 | Pris höjt: EnergySolutions 3,75→4,15, American Greetings 18,20→19,00, Landry's 2009 14,75→24,50, Great Wolf 5,00→7,85. Sänkt: Fieldstone 5,53→4,00, Tower 3,00→2,50 |
| **`terminated`** | **4** | **Myers 2007, Emmis 2010, Sigma Designs 2018, Front Yard 2020.** D1 läste en senare, orelaterad punkt 2.01 som fullbordan |
| **`topped`** | **5** | **AMICAS, Industrial Distribution Group, Alaska Communications, Pep Boys 2015, Versant.** Det första avtalet sades upp för ett högre bud, som sedan fullbordades. D1 såg bara fullbordan |
| Ut ur universumet | 44 | 19 inte ett uppköp av bolaget (köparsidan, proxybakgrund, egna emissioner), 11 SPAC, 5 delbud, 5 bud utan avtal, 2 onoterade, 1 blandad, 1 pris som intervall (CTC Media 1,77–2,19) |

**Sållet träffade rätt:** alla 9 felklassade fullbordanden låg i S1, S2 eller S4. Av de 816 oflaggade fullbordade affärerna har ingen handlästs i D2; 15 togs bort av reglerna (6 villkorade betalningar, 3 utan avtal, 3 SPAC, 2 delbud, 1 onoterad). Det blinda provet drar 45 ur hela gruppen fullbordade och är den enda kontrollen av de oflaggade.

## Reglerna som kördes på alla 982
Reglerna frystes före körningen och körs med kod på tillkännagivandets text, SIC-koden och senaste årsredovisningen, utan något utfallsfält.

| Regel | Flaggor | Bekräftade | Varför skillnaden |
|---|---:|---:|---|
| SPAC | 7 | 7 | SIC 6770 |
| Delbud, återköp, omkapitalisering | 24 | 14 | "recapitalizations" i köparens självbeskrivning och "recapitalization" i röstningsavtal är standardtext |
| Blandad ersättning | 2 | 2 | |
| Villkorad betalning | 9 | 8 | Del Taco: escrow i en annan mening |
| Inte noterad | 80 | 2 | **Mönstret var fel skrivet.** "Prior to our IPO there was no public market" och "no public market for our Class B" träffade 61 noterade bolag. Bara 19 flaggor var i presens, och bara 2 gällde bolagets egna stamaktier |
| Inget undertecknat avtal | 38 | 10 | Pressmeddelanden som skriver "definitive agreement" utan D1:s ordval |

**Avvikelse från förregistreringen, med skäl:** protokollet lät reglerna ta bort affärer direkt. Eftersom not-listed-mönstret uppenbart träffade boilerplate bekräftades i stället varje flagga mot passagen i tillkännagivandet, utan att något utfall lästes, och bara bekräftade flaggor tar bort en affär. Avtalskontrollen stod i protokollets urvalsregler men saknades i koden och lades till. Koden tillåter inte en borttagning som koden inte flaggat ([test](../tests/test_edge_e17_d2.py)). Ingen affär lades till; bara flaggor föll bort.

**Skäl utanför den frysta listan:** 20 affärer togs bort för hand som "inte ett kontantuppköp av bolaget" och 1 för "pris som intervall". Ingen av dem står i protokollets regellista. De är D1-fel i universumbygget, inte gränsfall, men borttagningen gjordes efter att D1-etiketten var känd och nämns därför som en avvikelse. Deras verkan på brottsandelen mäts i [universumändringarna](E17_D2_UNIVERSE_CHANGES.md).

## Vad D1:s utfallsregel egentligen klarade
Mätt på de 166 lästa fallen, som inte är ett slumpprov:
- **Falska fullbordanden:** 9 av 108 flaggade. Mekanismen är alltid densamma: en 8-K med punkt 2.01 eller 5.01 som gäller något annat än fusionen.
- **Felaktigt datum:** 13 fullbordanden daterades fel, oftast för tidigt. Det påverkar kapitalbindning och spreadmätning i ett framtida test.
- **Missade avbrott bland de 58:** 4 (Emmis och Pep Boys 2012 kända från D1, plus Emageon och China XD genom D2:s striktare definition av överbjuden).
- **Oavgjorda som inte var oavgjorda:** 10 av 11 hörde inte hemma i universumet. Spärr 2 i D1 föll alltså mest på urvalsfel, inte på okända utfall. Det är inte en omräkning av D1.

## Spårbarhet
[Handbeslut](../config/edge_e17_d2_adjudication.toml), [regelbeslut](../config/edge_e17_d2_rule_calls.toml), regelkörning `edge-e17-d2-rules` och såll `edge-e17-d2-screen` i [research_edge_e17_d2.py](../src/quant_research/research_edge_e17_d2.py). Råfilerna `rules.jsonl` och `screen.jsonl` ligger i `data/raw/E17SEC/d2/`, utanför Git.
