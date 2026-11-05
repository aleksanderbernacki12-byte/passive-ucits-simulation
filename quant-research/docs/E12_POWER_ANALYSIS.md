# E12: styrka

**Det finns många händelser, men de är inte oberoende. Ett test kan upptäcka cirka 3 % per tre månader brutto om korrelationen är låg. Det kan inte säkert bekräfta en fördel nära kostnaden.** Effekter, spridning och korrelationer är antaganden. Talen nedan är villkorad styrka, alltså vad testet klarar om effekten är en viss storlek. **De är inga sannolikheter för att hitta en fördel.**

## Händelser, mätta utan avkastning
| Mått | 2006–2022 | 2016–2022 |
|---|---:|---:|
| Kluster, bas | 25 939 | 8 577 |
| Användbara | 11 059 | 4 316 |
| Bolag, användbara 2006–2022, och symboler i alla kluster 2016–2022 | 4 145 | 3 522 |
| Per år, användbara | | cirka 600 |

"Användbara" betyder pris 5–5 000 dollar, köp på minst 50 000 dollar, inte allt samma dag och pris, och inte rutin. Dessa filter beror bara på handlingarna.

## Beroende, 2016–2022
Korrelationen skalas med överlapp på 91 dagar. Den påverkar mest.

| Korrelation | Effektiva av 4 316 | Minsta effekt med 80 %, SD 30 % | Styrka vid 3 %, kostnad 1,2 % |
|---:|---:|---:|---:|
| 0 | 4 316 | 1,3 % | 97 % |
| 0,01 | 1 476 | 2,2 % | 62 % |
| 0,02 | 890 | 2,9 % | 42 % |
| 0,05 | 407 | 4,2 % | 22 % |
| 0,10 | 213 | 5,8 % | 13 % |

Effekterna avser tre månader. Små bolag i samma kraschmånad delar mycket risk, så **0,02–0,05 är rimligare än noll [A].**

## Kalendertid, mest ärligt
En månadsportfölj ger ett t-värde som inte beror på antalet händelser utan på antalet månader. Det minsta årliga alfa som hittas med 80 % chans:

| Period | Månader | SD 1,5 % | SD 2 % | SD 3 % |
|---|---:|---:|---:|---:|
| 2016–2022 | 81 | 5,7 % | 7,6 % | 11,4 % |
| 2006–2022 | 201 | 3,6 % | 4,8 % | 7,2 % |

**Fler test** höjer t-gränsen: 3 test ger 2,43 och 10 ger 2,84, alltså 15–30 % högre minsta effekt. Bara ett fåtal förutbestämda test får användas.

## Kostnad och kapital
| Punkt | Värde |
|---|---|
| Runda, stort, medel, litet | 1,2 %, 1,5 %, 2,1 % |
| Fyra rundor per år | **4,8–8,4 % per år** av kapitalet, plus kravet 1 000 kr |
| Fem positioner, tre månader | Tar 135 av 4 316 signaler, **3 %**. Fulla 95 % av tiden |
| 20 positioner | Tar 13 % |

**Följd:** ett litet konto får ett slumpmässigt litet urval. Testet ska gälla alla signaler, och genomförandet räknas separat.

## Vad som går att säga
| Utfall | Får sägas | Får inte sägas |
|---|---|---|
| Alfa nära noll, smalt intervall, 2006–2022 | Ingen fördel över cirka 4–5 % per år | Att 2 % saknas |
| Alfa nära noll, 2016–2022 | Ingen fördel över cirka 6–8 % per år | Något om kostnadsnivån |
| Signifikant | Skäl till papperslogg | Att fördelen finns efter kostnad |

**Ett nej kan alltså vara informativt** med 2006–2022, men den perioden har sämst täckning för försvunna bolag. Det är samma hinder som för kurserna.

Spårbarhet: [e12_power.json](../reports/e12_power.json) och [e12_event_counts.json](../reports/e12_event_counts.json).
