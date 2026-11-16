# E9-G1: kostnader och genomförande

**E1 föll: förväntad nettoalfa cirka 0,38 % per år vid 100 000 kr och −0,18 % vid 50 000 kr, mot gränsen 1,0 %. K1 föll: spreaden för XACT OMXS30 finns inte i officiell dokumentation som jag hittat, och Avanzas prislista gick bara att läsa som sökutdrag.**

## Underlag
| Post | Värde | Källa |
|---|---|---|
| Courtage, Avanza Medium | 0,069 %, lägst 69 kr | avanza.se prislista, sökutdrag [S]. Sidan renderas med JavaScript och kunde inte läsas direkt |
| Courtage, Avanza Small / Mini | 0,15 %, lägst 39 kr / 0,25 %, lägst 1 kr | Samma [S] |
| Årsavgift XACT OMXS30 | 0,10 % | Nordnet produktsida [S]; faktabladet inte läst |
| Spread i XACT OMXS30 | **Inte dokumenterad** | Inget officiellt underlag hittat. Antagen 0,05 % per runda [A] |
| Indexfond som alternativ | Inget courtage | Fondbestämmelser om täta byten inte lästa |

## Kostnad per runda
| Kapital | Courtage (2 × 69 kr) | Spread [A] | Totalt |
|---|---:|---:|---:|
| 50 000 kr | 0,276 % | 0,05 % | **0,326 %** |
| 100 000 kr | 0,138 % | 0,05 % | **0,188 %** |

## Netto, centralt antagande
Fyra rundor per år [förregistrerat]. Brutto 8 × 0,141 % = 1,13 % per år på kapitalet.

| Kapital | Netto per år | Kronor |
|---|---:|---:|
| 50 000 kr | 1,13 − 4 × 0,326 = **−0,18 %** | −90 kr |
| 100 000 kr | 1,13 − 4 × 0,188 = **0,38 %** | 380 kr |

(I `reports/e9_g1_data.json` är fältet `net_sek_50k` räknat med 100 000-kostnaden och är därför fel för 50 000 kr. Raden ovan gäller.)

**För att E1 ska klaras** krävs ett brutto på cirka 1,75 % per år vid 100 000 kr, alltså 0,22 % per signaldag. Det motsvarar en effekt 1,6 gånger studiens amerikanska koefficient vid central koncentration.

## Genomförbarhet i ISK
- **Handel:** ETF:en handlas på Nasdaq Stockholm och kan köpas i ISK.
- **Slutauktion:** en order i slutauktionen ger stängningskurs.
- **Courtagefritt:** Avanzas Start-klass, courtagefritt upp till 50 000 kr investerat enligt sökutdrag [S], skulle ta bort courtaget vid 50 000 kr. Villkoren är tillfälliga och inte förregistrerade.
- **Skatt:** schablonskatten i ISK påverkas inte av antalet affärer.
- **Huvudproblemet:** effekten är liten i förhållande till varje runda.
