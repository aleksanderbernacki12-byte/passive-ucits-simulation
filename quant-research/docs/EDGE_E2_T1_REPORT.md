# E2-T1: forskningsrapport

**E2 är avvisad i testad konfiguration.** 7 av 8 krav underkändes. Bytet mellan aktieslag tillförde inget, inte ens före kostnad. Testet kördes en gång, och inga trösklar har justerats.

## Resultatet på ett ställe
Fall O: ägaren av ett bolag byter från det dyra slaget och tillbaka. 2017–2022, 100 000 kr, 35 episoder i 8 par.

| Del, medel per episod | Avkastning | Vad det är |
|---|---:|---|
| Absolut, i slaget man bytte till | **+3,75 %** | **Ser bra ut, men är nästan bara marknad** |
| Hemmaslaget samma dagar | +4,05 % | Vad man hade fått genom att inte göra något |
| Marknad samma dagar | +3,30 % | Generell rörelse |
| Bolaget utöver marknad | +0,76 % | Bolagsspecifikt |
| **Relativ, före kostnad** | **−0,31 %** | **Det bytet tillförde** |
| Varav gapstängning | −0,19 % | Gapet stängde inte i snitt |
| Varav utdelning och avrundning | −0,12 % | |
| Netto, courtagefritt | −0,71 % | |
| Netto, Optimistisk | −0,91 % | |
| **Netto, Bas** | **−1,86 %** | Huvudmått, t −4,54 |
| Netto, Stress | −3,13 % | |

**Lärdomen:** ett test på absolut avkastning hade sett lönsamt ut. Den som byter hade tjänat 3,75 % per gång, men förlorat på bytet jämfört med att sitta still.

## Krav
| Kod | Krav | Utfall | Klarat |
|---|---|---:|---|
| R1 | Minst 10 episoder, 3 par | 35, 8 | Ja |
| R2 | Netto Optimistisk positiv | −0,91 % | Nej |
| R3 | Netto Bas positiv, t ≥ 2 | −1,86 %, t −4,54 | Nej |
| R4 | Median stängning minst hälften | 42 % | Nej |
| R5 | Minst 1 000 kr per år | −1 265 kr per parår | Nej |
| R6 | Positiv med 2 dagars fördröjning | −1,94 % | Nej |
| R7 | Inte beroende av ett par | Inget par positivt netto Bas | Nej |
| R8 | Över slumpade ingångar | −0,31 % mot 95:e percentilen +0,45 %. 65 % av slumpdragningarna var bättre | Nej |

## Övriga mått
| Mått | Värde |
|---|---:|
| Nettoavkastning, Bas, per parår | −1,27 % per år |
| Maximal nedgång, genomsnittlig ägare | 8,1 % av kapitalet, av kostnader och förluster på byten |
| Maximal nedgång, sämsta par (SSAB, EPI) | 17 % |
| Tid i det andra slaget | 8,1 % av pardagarna |
| Median innehav | 26 handelsdagar |
| Slut genom gapstängning, tid, periodslut | 24, 10, 1 |
| Vunna episoder, brutto | 57 % |
| Vunna episoder, netto Bas | 31 % |
| Median brutto | +0,24 % |
| Beta, relativ avkastning mot marknad | −0,12 (korrelation −0,41) |
| Inställda signaler | 1 |
| Episoder som inte överlappar i tid | **14** av 35 |

**Exponering:** bytet är nästan marknadsneutralt, som tänkt. Den svagt negativa betan betyder att det slag som köptes rörde sig något mindre än det sålda när börsen steg.

## Statistisk osäkerhet
- **Brutto:** 95 % intervall per episod −1,19 % till +0,48 %, t per år −1,08.
- **Netto Bas:** −2,73 % till −1,08 %.
- **Kostnaden utesluts vid Bas.** Kan vi utesluta allt? Nej: övre gränsen brutto +0,48 % ligger precis över billigaste Optimistisk-runda (0,43 %). **Vid frikostigast antaganden kan en mycket liten vinst i enstaka par inte uteslutas,** men den vore cirka 50 kr per 100 000 kr-cykel.
- **Få händelser:** 14 oberoende kluster på 6 år. Fem år har 2–12 episoder, och 2018 har ingen. Resultatet säger nej för den här regeln, inte för varje tänkbar A/B-regel.

## Per par och år
| Par | Episoder | Brutto | Netto Optimistisk | Netto Bas |
|---|---:|---:|---:|---:|
| SEB | 10 | +0,83 % | +0,07 % | −0,89 % |
| SSAB | 8 | −0,70 % | −1,19 % | −2,02 % |
| INDU | 5 | +0,83 % | +0,41 % | −0,51 % |
| EPI | 3 | −4,45 % | −4,91 % | −5,53 % |
| ERIC | 3 | −1,36 % | −2,39 % | −3,67 % |
| ATCO | 2 | +1,45 % | +1,02 % | −0,02 % |
| SCA | 2 | −0,62 % | −1,32 % | −2,73 % |
| INVE | 2 | −0,92 % | −1,36 % | −2,10 % |

| År | Episoder | Brutto | Netto Bas |
|---|---:|---:|---:|
| 2017 | 2 | +0,17 % | −1,56 % |
| 2019 | 3 | −2,15 % | −3,47 % |
| 2020 | 12 | +0,52 % | −1,05 % |
| 2021 | 10 | −0,98 % | −2,72 % |
| 2022 | 8 | −0,14 % | −1,45 % |

SEB, INDU och ATCO är brutto positiva med små tal. **Det är efterhandsiakttagelser och inget nytt urval.** VOLV, ESSITY och SKF hade användbara dagar men ingen signal. KINV, NCC och SHB hade under 110 användbara dagar eftersom kurserna är omskalade.

## Känslighet
| Fall | Episoder | Brutto | Netto Optimistisk | Netto Bas |
|---|---:|---:|---:|---:|
| Huvudfall, 1 dag | 35 | −0,31 % | −0,91 % | −1,86 % |
| 2 dagars fördröjning | 32 | −0,40 % | −1,01 % | −1,94 % |
| 5 dagars fördröjning | 29 | −0,42 % | −1,03 % | −1,97 % |
| 50 000 kr | 28 | −0,05 % | −0,85 % | −1,83 % |
| **Äger det tunna slaget** | 71 | **+0,51 %** | −0,12 % | −1,17 % |

**Slutkurser:** median 16 % av avvikelsen försvann redan dagen efter signalen. Det stöder att en del av gapen är brus i slutkursen, men är inte hela förklaringen. Fördröjning ändrar lite.

**Den tunna raden:** ägaren av det tunna slaget får +0,51 % före kostnad, men fortfarande förlust efter. Kan vara en verklig vändning, kan vara studsar mellan köp- och säljkurs. **Inte bekräftat och inte motiverat att gå vidare utan bud och utbud.**

## Fall C: start i kontanter, redovisas bara
Köper det billiga slaget i vilket par som helst, en position åt gången, Bas.

| Mått | Värde |
|---|---:|
| Episoder | 36 |
| Brutto absolut, per episod | +1,37 % |
| Netto absolut, per episod | +0,65 % |
| **Mot samma bolags andra slag** | **+0,59 %,** t per år 2,56 |
| Mot marknaden | +0,57 % |
| Beta mot marknaden | 1,16 |
| Tid investerad | 70 % |
| Maximal nedgång | **36,5 %** |
| Årlig avkastning | **3,59 %** |
| Marknaden samma period, utan utdelning | 8,13 % |

**Det här är inte stöd för E2.** Positionen är nästan helt aktierisk, med större nedgång och lägre avkastning än marknaden. De +0,59 % mot samma bolag kan bara utnyttjas av någon som äger det dyra slaget, och där äter kostnaden det. Det är inget arbitrage.

## Motbevisning
| Invändning | Prövning |
|---|---|
| Kodfel | Separat stdlib-räkning, `audit/check_edge_e2_t1.py`: samma medel, skillnad 0 |
| Fel marknadsexponering | Bytet har beta −0,12, och samma bolag är jämförelsen |
| Överlevarbias | Listan bygger på bolag som är likvida 2026. Det kan inte förklara ett negativt utfall, men gör eventuella positiva tal för höga |
| Yahoos kurser | Prisnätsfilter. Bolagshändelser kontrollerades inte för hand, och utdelningar antas rätta |
| Slutkurser från olika tider | Fördröjning, och delvis synligt i återgången |
| Svagaste antagandet | **Kravet på avvikelse sätts av en kostnad som bygger på 2026 års spreadar.** Ett lägre krav hade gett fler och mindre episoder, vilket inte har testats och inte får testas på denna data |

**Avvikelser från planen:** ett ord rättades i texten efter frysningen utan ändrad betydelse ("Andra Bas-kostnaden"). Typfel i koden rättades före körning. Inget påverkar reglerna.

## Oberoende
Se [förregistreringen](EDGE_E2_T1_PREREGISTRATION.md). Kvoterna var osedda, men parlistan bygger på 2026 års omsättning. **Testet är inte fullt oberoende,** och ingen utomstående har granskat det. **2023 och senare är inte använda.**

## Reproducera
```bash
.venv/bin/quant-research --root . edge-e2-t1 E2T1-20261104T001846   # lägger till en rad i loggen
python3 audit/check_edge_e2_t1.py
```
