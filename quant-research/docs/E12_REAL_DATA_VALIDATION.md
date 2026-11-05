# E12: kontroll mot riktiga handlingar

**88 av 88 slumpade handlingar stämmer med originalen på EDGAR för formulär, dag, bolag, symbol, ägare och rader. Bulkfilens publiceringsdag var alltid samma dag som SEC tog emot handlingen. Klockslaget går att återskapa.** Kontrollen omfattar bara metadata och poster, inga kurser.

## Urval
Fryst frö `E12-reconcile-20261105`, fyra perioder från 2006 till 2022. Per period ingick 12 vanliga handlingar, 5 gemensamma och 5 rättelser, alltså 88 totalt. Varje handling hämtades som komplett textfil från EDGAR. Se [avstämningen](../reports/e12_reconciliation.json).

## Resultat
| Kontroll | Stämmer |
|---|---:|
| Formulär | 88 av 88 |
| Inlämningsdag | 88 av 88 |
| Bolagets CIK | 88 av 88 |
| Symbol | 88 av 88 |
| Ägare | 88 av 88 |
| Rader, med avrundat pris | 88 av 88 |
| Rader, med exakt pris | 61 av 88 |
| Klockslag finns i originalet | 88 av 88 |
| SEC:s mottagningsdag = bulkens dag | **88 av 88** |
| Mottagen dagen efter bulkens dag | 0 |

**Den första jämförelsen fann bara 58 av 88.** Felsökning visade att bulkfilen avrundar priset, till exempel 10,014 till 10,01. Jämförelsen tål nu avrundning, och skillnaden redovisas.

## Klockslag, ET
| Mottagen | Andel |
|---|---:|
| Före öppning | 6 av 88 |
| Under handel | 36 av 88 |
| Efter stängning, före 17.30 | 28 av 88 |
| 17.30–22.00 | 18 av 88 |

**Regel:** tidigaste order är öppningen första börsdagen efter `FILING_DATE`. Den kräver inget klockslag och kan aldrig ligga för tidigt, eftersom mottagningsdagen aldrig var senare än bulkens dag. Priset är att 42 av 88 hade kunnat handlas samma dag. Hela reaktionen den dagen går alltså förlorad, se [mekanismen](E12_MECHANISM.md).

## De åtta kontrollpunkterna
| # | Kontroll | Hur | Utfall |
|---|---|---|---|
| 1 | Rätt handling | Accessionsnummer mot original | Klarar |
| 2 | Affärstyp | Kod, förvärv, titel, fotnot. Riktiga fall i tester: Hyster-Yale och privat placering bortfiltrerade | Klarar, men **fotnotfilter är fritext** |
| 3 | Publiceringstid | Bulkdag mot original | Klarar för dag. Klockslag bara från original |
| 4 | Rättelser | Raden räknas från första handling som visade den. Riktigt fall: Kingsway 4/A | Klarar för identiska rader. **En ändrad rad räknas som ny** från sin dag |
| 5 | Dubbletter | En rad per transaktion, aldrig per ägare | Klarar |
| 6 | Unik person | `RPTOWNERCIK`. 17 av 38 377 par i 2019q1 har samma namn och olika CIK, mest fonder | Godtagbart |
| 7 | Bolag | `ISSUERCIK` | Klarar |
| 8 | Flera ägare | Gemensam handling eller identisk affär ger ett beslut. Riktigt fall: tre identiska Hess-rader blir inget kluster | Klarar för det mätbara |

## Opålitligt eller saknas
- **Pris:** avrundat. Dessutom 38 händelser med pris över 5 000 dollar och 43 över 500 miljoner dollar, som är skrivfel. De filtreras bort.
- **Symbol:** fritext med varianter som `(CHFC)`, `PBCE.OB` och `NYSE: ABC`. 231 symboler används av flera bolag, och 729 bolag har flera symboler.
- **Släktingar:** 13 av 313 bolag med minst två köpare i 2019q1 har köpare som delar efternamn. Det slås inte ihop, men redovisas.
- **10b5-1:** bara fotnoter före 2023.
- **Rättelse utan identisk rad:** går inte att koppla säkert till originalet.
- **Testfall:** minimerade riktiga rader från 2019q1 och en riktig rättelse från 2008, utan namn och adresser. SEC:s data är offentliga.
