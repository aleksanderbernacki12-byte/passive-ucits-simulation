# E17-D3: forskningsbeslut

## Beslut: **NO-GO**

Den frysta beslutsregeln ger NO-GO, eftersom **T1 föll**: ett provfall fick en signal cirka 32 handelsdagar före det verkliga offentliggörandet. Dessutom föll T2, C1, E1 och E2, alltså fem av nio kriterier. Inget gränsvärde ändrades och ingen regel justerades efter att svaren lästs. Inga kurser lästes, inga data köptes, inget konto rördes och ingen avkastning räknades.

Vad beslutet betyder: **de fria SEC-handlingarna, tolkade med fasta regler, räcker inte för att återskapa genomförbara beslutstider och rena kontantvillkor med den precision ett lönsamhetstest kräver.** Det säger ingenting om huruvida strategin själv har en premie.

## Kriterierna
| # | Kriterium | Resultat | Gräns | Utfall |
|---|---|---|---|---|
| T1 | Tidiga signaler | 1 av 100 | 0 | **Föll** |
| T2 | Tidsfel | 5 av 100, övre 10,2 % | < 5 % | **Föll** |
| C1 | Ersättning | 3 av 100, övre 7,6 % | < 5 % | **Föll** |
| C2 | Anbudsflagga | 0 av 100, övre 3,0 % | < 8 % | Klarat |
| E1 | Felaktigt medtagna | 9 av 100, övre 15,2 % | < 5 % | **Föll** |
| E2 | Felaktigt uteslutna | 3 av 8 (4 av 8 med ett gemensamt fel), övre 71 % | < 25 % | **Föll**; kunde inte klaras med 8 fall |
| U1 | Oavgjort i universumet | 1,7 % | ≤ 5 % | Klarat |
| U2 | Provfall utan verifierad öppning | 0 | ≤ 5 | Klarat |
| P1 | Styrka | MDE 2,5 %, median 17,5 öppna | ≤ 3 %, ≥ 10 | Klarat |

Detaljer: [tidsvalidering](E17_D3_TIMING_VALIDATION.md), [ersättning och struktur](E17_D3_CONSIDERATION_AUDIT.md), [granskningen](E17_D3_INDEPENDENT_REVIEW.md). K4-rättelsen för D2: [E17_D2_K4_CORRECTION.md](E17_D2_K4_CORRECTION.md); D2 står kvar som fallen.

## Genomförbarhet (fas 7)
| | Värde |
|---|---|
| Handelsbara enligt D3 | 880 av 982 |
| Skattat verkligt handelsbara, efter E1-felandelen 9 % (95 %-intervall cirka 4–16 %) | cirka 800 (cirka 740–845) |
| Offentliggörandets källa | 797 exakt SEC-tid, 66 bilagedatum, 17 bakgrundsavsnitt. Bakgrunden gav 1 tidig av 3 i provet |
| Affärsfrekvens | 28–117 per år, median 17,5 öppna per månad (cirka 16 efter E1-skattningen) |
| Reviderad styrka | Central MDE 2,5 %, cirka 2,6 % med färre affärer. Styrkan är inte problemet |
| Tidsbias | Cirka 1 % tidiga (övre 4,7 %), alltså upp till cirka 40 affärer med look-ahead som skulle blåsa upp avkastningen. Cirka 4 % sena eller missade, som tappar affärer och förskjuter inträdet |

## Kvarvarande osäkerhet som kan ogiltigförklara ett framtida lönsamhetsresultat
1. **Look-ahead i tiden.** Med 1 tidig av 100 kan upp till cirka 5 % av affärerna ha ett inträde före offentliggörandet, och de skulle fånga hela budpremien.
2. **Fel affärer i universumet.** Cirka 9 % är OTC-aktier, aktieaffärer eller villkorade priser. OTC-aktier har andra spreadar och likviditet; villkorade priser gör spreaden fel.
3. **Fel som både regler och granskare gör.** Granskarna är AI ur samma modellfamilj. CPI International visar att gemensamma fel finns och inte räknas.
4. **Utfallen kommer från D2** och valideras inte om här. D2:s K2 och K3 klarades, men på 60 fall.
5. **Kursdata, spreadar och anbud i ISK** är fortfarande inte prövade alls.

## D4?
**Rekommenderas inte.** Regeln säger att en D4 bara föreslås om det namngivna hindret har en realistisk lösning som kan ändra beslutet. Felen sitter på fyra ställen samtidigt: bakgrundsdatum, bilagor som inte läses, noteringsstatus och ordval för villkorade priser. Varje varv hittills (D1, D2, D3) har avslöjat nya felsätt. Att klara gränserna kräver verkliga felandelar runt 1 %, mot observerade 5–9 %. Det finns 546 olästa universumaffärer, så ett nytt prov vore möjligt, men sannolikheten att ett nytt regelvarv når dit är låg.

Två vägar skulle kunna ändra läget, och båda är användarens beslut, inte en rekommendation:
- **Handverifiering av hela universumet**, cirka 880 affärer à 10–15 minuter, alltså 150–220 timmar, med blind kontroll på ett urval.
- **En köpt databas med punkt-i-tid-data för uppköp** (tid för offentliggörande, villkor, notering). Det är ett köp och kräver ett uttryckligt beslut.

Utan något av dem stannar E17 här.

**Registerstatus:** E17 sätts till `rejected` med D3-utfallet `no_go_t1_failed`. Avslaget gäller genomförbarheten med fria SEC-data och fasta regler, inte strategins premie. E17 kan bara återupptas genom ett uttryckligt beslut om en av de två vägarna ovan.
