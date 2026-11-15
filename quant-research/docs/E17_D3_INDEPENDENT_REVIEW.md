# E17-D3: den blinda granskningen

**108 fall, 108 svar, 0 saknade. 18 oenigheter, samtliga avgjorda mot SEC-handlingarna. 17 avgjordes till granskarens fördel och 1 till D3:s.** D3:s regler gjorde alltså nästan alla fel som oenigheterna avslöjade. Granskarna missade inga fel som D3 hade rätt i, men det säger inget om fel som båda gjorde lika.

## Upplägg
| | |
|---|---|
| Prov | 100 universumfall och 8 uteslutna fall (frö `e17-d3-validation-20261115`), dragna bland affärer som inte lästs i D1 eller D2 |
| Försegling | D3:s svar skrevs och hashades i `b9f86fe` (`reports/e17_d3_predictions_digest.json`, sha256 `5ed3f8d2…f728`) innan paketen byggdes |
| Paket | `~/Projects/e17-d3-blind-review/cases`, utanför repot: bolagsnamn, CIK, ungefärlig period, filinglista och dokumenttext. Inget D1-, D2- eller D3-fält och inget stratum. Kontrollerat med sökning före start |
| Granskare | **Tre AI-agenter ur samma modellfamilj som D3:s författare, 36 fall var, en granskare per fall. Inte människor och inte fullt oberoende.** Instruktionen förbjöd att läsa annat än de egna fallen och att använda webben. Alla tre intygade att de följt den; det går inte att kontrollera fullt ut |
| Svar | Kopierade och hashade i `reports/e17_d3_review_answers/` |
| Utslag | `config/edge_e17_d3_resolution.toml`, med citat eller accessionsnummer för varje fall. Två bilagor (Smart & Final, Watford) hämtades från EDGAR för avgörandet |

## Överensstämmelse före utslag
| Kontroll | Överens | Oense | Inte jämförd |
|---|---:|---:|---:|
| Urval (alla 108) | 95 | 13 | 0 |
| Tid | 85 | 5 | 18 |
| Ersättning | 89 | 6 | 13 |
| Anbudsflagga | 107 | 0 | 1 |

## Utslag per kriterium
| Kriterium | Fel efter utslag | Avgjorda till D3 |
|---|---:|---:|
| T1/T2 tid | 1 tidig, 4 sena eller missade | 0 |
| C1 ersättning | 3 | 0 |
| E1 felaktigt medtagna | 9 | 1 (BioSphere) |
| E2 felaktigt uteslutna | 3 av 8 | 0 |

## Granskarnas egna svagheter
- I flera fall saknade paketet pressmeddelandet som bilaga, och granskaren valde då en senare filing. Granskarna noterade detta själva. Där det påverkade tiden hämtades bilagan för avgörandet.
- Granskarna tolkade handelssession ur SEC:s klockslag i några fall, trots att instruktionen bad om dokumentets ord. Det påverkade inte något utslag, eftersom D3:s regel för klockslag var densamma.
- **Ett fel som båda gjorde, upptäckt vid utslagen och inte räknat av koden.** CPI International (1279176, uteslutet stratum): D1-affären är Veritas rena kontantavtal ($19,50, offentligt 2010-11-26), men D3 kopplade den till Comtechs tidigare avtal med kontanter och aktier (D3-datum 2010-09-09) och uteslöt den. Granskaren tog också Comtech-avtalet, eftersom instruktionen bad om det första avtalet. Enligt händelsedefinitionen (första undertecknade avtalet om **kontant**förvärv) borde affären vara med. E2 blir då 4 av 8 i stället för 3. Koden räknar bara oenigheter, så siffran i `reports/e17_d3_review.json` står kvar på 3. Beslutet påverkas inte.
- Samma modellfamilj kan dela blinda fläckar. Fel som både D3 och granskaren gör lika syns inte i provet. Gränserna avser därför bara de fel granskningen kan se.
