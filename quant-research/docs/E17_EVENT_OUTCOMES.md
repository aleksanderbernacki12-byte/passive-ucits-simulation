# E17: utfall och tidsriktiga vyer

**Utfallen av de 982 huvudaffärerna går att följa i SEC-handlingar:**

| Utfall | Antal |
|---|---:|
| Fullbordade | 924 |
| Överbjudna | 21 |
| Brutna | 21 |
| Ersatta av ett nytt avtal | 5 |
| Oavgjorda | 11 |

**Men den automatiska klassningen är inte tillräckligt säker för ett lönsamhetstest.** Den hittar 18 av 21 handbedömda brott, och i handprovet var 1 av 30 utfall fel. Tidsstämplarna läcker aldrig information, men tillkännagivandet hittas ibland för sent. Inga kurser är lästa.

## Två vyer
| Vy | Innehåll | Kod |
|---|---|---|
| **Forskarens** | Tillkännagivande, avtalsändringar med SEC:s mottagningstid, utfall, slutpris och tidpunkt för fullbordan eller avbrott | `event_history`, `retrospective_view` |
| **Investerarens vid tid t** | Bara tillkännagivanden mottagna senast t, med fält ur en fast lista. **Inga utfall, inga ändringar, inget slutpris** | `decision_view`, `DECISION_FIELDS` |

**Tester som visar att inget läcker** ([test_edge_e17.py](../tests/test_edge_e17.py)):
- En prishöjning efter t syns inte i vyn.
- Inget utfallsfält finns i vyn vid något datum mellan december 2015 och december 2016.
- `DECISION_FIELDS` saknar alla utfallsfält.
- Ett utfallsfält som felaktigt läggs på en tillkännagivanderad når ändå inte vyn.

## Tidsstämplar
- **SEC:s JSON anger UTC med Z, inte New York-tid.** Kontrollerat mot SEC:s indexsida: 12:25:59Z för Auspex 2015-03-30 är 08:25:59 i New York. Det testas.
- **Inträde:** nästa öppning på NYSE efter mottagandet. Helgdagar enligt NYSE:s regler, inklusive Långfredag, Juneteenth från 2022 och stängningarna 2012 (orkanen Sandy) och 2018 (Bush). Testat, inklusive att 2021-12-31 var en handelsdag.
- **Handprov på 30:**
  - Ingen beslutstid låg före pressmeddelandet.
  - 3 av 30 kom mer än fyra handelsdagar efter det: OpenTV, Zale och The Pantry. Det första tillkännagivandet hittades inte, utan en senare handling. **Det är försiktigt men kostar spreadens första rörelse.**
- **Datumraden i texten för alla 969 tillkännagivanden med datum:** median 1 handelsdag, 62 (6,4 %) mer än fyra dagar. 10 hamnar före datumraden. Datumraden i långa proxyhandlingar är ofta ett annat datum, så det måttet är bara beskrivande.

## Regel för utfall och hur den rättades
Den första regeln läste villkorsformuleringar som avbrott ("upon termination of the merger agreement"). Därför byggdes en handbedömd mängd på 51 brutna och överbjudna fall ([handbeslut](../config/edge_e17_outcome_hand_labels.toml)).

| Version | Överens med handbeslut | Brott hittade | Falska brott |
|---|---:|---:|---:|
| Första regeln | 31 av 50 | — | flera |
| Bara faktiska uppsägningar, under rubriken Item 1.02 | 39 av 49 | 17 av 22 | 0 |
| Plus regler för nytt avtal och allmänna uppsägningsord | **45 av 49** | **18 av 21** | **0** |

**Viktigt om valideringen:**
- **Den är inte oberoende.** Regeln justerades mot samma fall.
- **Fyra handbeslut rättades** när regeln och jag var oense. Jag läste då hela texten: Aeroflex, RAE och Neff var överbjudna, och Dynegy fick ett nytt avtal med Icahn inom 30 dagar. En sådan rättelse gynnar regeln.
- **Det oberoende måttet är handprovet,** med 1 fel av 30 (Emmis).

**Kvarvarande kända fel:**
- Emmis och Pep Boys 2012 är brutna men räknas som fullbordade eller ersatta.
- China XD räknas som överbjuden.
- Gateways fullbordan dateras till en annan tillgångsförsäljning.

## Oavgjorda och ersatta, 16 affärer
| Grupp | Affärer | Slutsats |
|---|---|---|
| Utanför definitionen | Innoviva/GSK och Fundtech (delbud), Radvision, Donegal, Asta Funding, Palm 2007 (omkapitalisering), Alyst (SPAC), CPA:18 (minibud, icke-noterad) | Borde inte vara med |
| Kan avgöras för hand | BlueLinx (för låg anslutning, bruten), China Advanced Construction (bruten), Pep Boys 2012 (bruten) | Regeln missar dem |
| Oklara utan att läsa handlingarna | Craftmade, Sauer-Danfoss, Andatee, Elizabeth Arden 2014, Whitehawk | Kräver handläsning |

## Missade avbrott i upptäckten
Fulltextsökning efter avslutade fusionsavtal i 8-K med punkt 1.02 för de seedade åren 2008, 2014 och 2016:
- **118 handlingar.**
- **6 av 6 uppsägningar av kontantaffärer med noterade mål finns i upptäckten.**
- **47 handlingar saknades i upptäckten, och alla ligger utanför E17.** De gällde köparsidan, aktieaffärer, SPAC-bolag, OTC-bolag eller något annat än en fusion ([beslut per handling](../config/edge_e17_recall_calls.toml)). Atmel–Dialog var kontanter plus aktier.

## Spårbarhet
- [Analys](../reports/e17_d1_analysis.json), [mätning av missade avbrott](../reports/e17_recall_audit.json), [handprov](../config/edge_e17_hand_review.toml), [blad för handprovet](../audit/e17_hand_sheet.py)
- Varje utfall har nummer och tid för den handling som avgjorde det.
