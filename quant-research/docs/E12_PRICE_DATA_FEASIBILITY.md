# E12: kursdata

**Kursdata håller inte i dag. Försvunna bolags symboler saknas i 16–22 % av fallen 2016–2022, mot 2–3 % för bolag som finns kvar. Det är tydlig överlevarbias. Det frysta provet föll också.** Inga kurser har hämtats, och Tiingo-nyckeln är inte bytt.

## Fryst prov
Regeln frystes i Git före räkningen: 12 händelser per period och status, totalt 96. Status kommer från SEC:s handlingar.

| Mått | Utfall | Gräns |
|---|---:|---:|
| Alla | 81 % | 90 % |
| Kvar | 90 % | |
| Försvunna | 73 % | 85 % |
| Skillnad | **17 punkter** | 10 |
| **Spärren** | **Faller** | |

Per period föll försvunna bolag till 50 % 2006–2010, men låg på 75–83 % senare.

## Alla händelser, efterhand
Den här mätningen förklarar provet men ersätter det inte. Händelser som går att använda enligt handlingarna:

| Period | Bolag kvar hos SEC i dag | Täckt, med dagens symbol som alias | Försvunna | Täckt |
|---|---:|---:|---:|---:|
| 2006–2010 | 1 568 | 94 % | 2 627 | **49 %** |
| 2011–2015 | 1 659 | 95 % | 1 831 | 74 % |
| 2016–2019 | 1 612 | 97 % | 1 077 | **78 %** |
| 2020–2022 | 1 587 | 98 % | 598 | **84 %** |

"Försvunna" betyder att bolaget saknas i SEC:s lista över dagens symboler. Gruppen innehåller också bolag utan symbol.

## Exakta hinder
1. **Ingen stabil identitet.** Tiingo identifierar bara med symbol [V, dokumentation]. SEC har bara dagens symboler. Ett försvunnet bolag kan inte kopplas om symbolen bytts, till exempel `TBK` som blivit `TBBK`.
2. **Försvunna bolag saknas.** La Jolla, `LJPC`, köptes 2022 och har ingen rad alls.
3. **Återanvända symboler.** En träff kan vara fel bolag. Kan bara kontrolleras med namn från metadata, och det kräver nyckeln.
4. **Ingen avnoteringsavkastning.** Sista kursen kan sakna konkursförlusten.
5. **Inga historiska bud och utbud.** Bara skattningar från högsta och lägsta kurs.
6. **CUSIP** finns inte i Form 4, och CUSIP-data är licensierad [M].
7. **Gratistaket** är 500 symboler i månaden. Alla kluster 2016–2022 har 3 522 symboler, de användbara färre. Det tar alltså upp till sju månader.
8. **Nyckeln är inte bytt.**

## Vad som löser det
| Väg | Löser | Kostnad |
|---|---|---|
| Byta nyckel, kontrollera namn och serier | Punkt 3 och 8. **Inte punkt 1–2** | Gratis |
| CRSP via högskoleanknytning | Alla. CIK går att länka [M] | Anknytning |
| Betald källa med stabil identitet, som Sharadar eller EODHD | Troligen 1–3 [S] | Köp, ditt beslut. Inget köpt |
| Begränsa till bolag som finns kvar | Inget, **det är överlevarbias** | Förbjudet |

Spårbarhet: [fryst prov](../reports/e12_listing_gate.json), [alla händelser](../reports/e12_listing_census.json). Symbollistans sha256 är `478cd0ce62f37d0adfc086204d7a78001744063757f3619a53b9703f684c6fee`.
