# E3: datagenomförbarhet och mekanism

**Inget lönsamhetstest är kört.** Fondkurser hämtades bara för att se om de finns, och några stickprov på tillgänglighet visade rader och datum. **[V]** läst direkt. **[S]** sökreferat. **[M]** ur minnet.

## Slutsats
| Hypotes | Mekanism | Data | Bedömning |
|---|---|---|---|
| **A. Förutsägbara flöden påverkar priser** | Finns, men för liten | Flöden delvis, dagskurser blockerade | **Svag.** Beräknat cirka 0,05–0,08 %, och kan inte skiljas från att bara äga marknaden |
| **B. Fondens prissättning ger ett tidsläge** | **Stängt för aktiefonder,** eftersom kursen är okänd vid ordern | Blockerad | **Inte handelsbar i ursprunglig form.** Öppnar för E8, se nedan |

**Bättre idé som framkom:** inaktuella kurser i illikvida räntefonder (E8). Se [nästa beslut](EDGE_NEXT_RESEARCH_DECISION.md).

## Omvänd analys
| Fråga | Svar |
|---|---|
| Lönecykel | Lön runt den 25:e är allmänt känd [M]. **Ingen svensk studie hittad** om effekt på kurser |
| Månadssparande | Stort antal små order, men ingen offentlig dagsdata. Fondbolagens förening redovisar nettoflöden per månad [S] |
| Teckning och inlösen | Avanza Global: köp får kursen bankdagen efter att pengarna nått fonden. Inlösen bankdagen efter att begäran nått bolaget [V]. Kursen är okänd när ordern läggs [V] |
| Kurssättning | En gång per dag, efter brytpunkt: "fondhandel sker till okänd kurs" [V, Swedbank] |
| Brytpunkt | Varierar. Swedbank Robur svenska fonder 09:00 [S]. SPP 15:00 [S]. Beror på fondens marknader [V] |
| Likvid | Varierar per fondbolag [V] |
| Publicering | PPM: kurs 14:30–21:00 samma dag eller 08:00–11:00 nästa [V] |
| Agera före kursen? | **Bara på det som är känt före brytpunkten.** Se B |
| Flödenas betydelse | Se A |
| Bara marknadsexponering? | **För A troligen ja.** En som ändå äger marknaden får effekten utan att göra något |

## A. Flöden
**Skalan avgör.** Med multiplikatorn 1,9 från Hartzmark och Solomon (AER 2025) [S]:

`prispåverkan ≈ 1,9 × flöde till svenska aktier / börsvärde`

| Flöde | Totalt | Antagen andel till svenska aktier | Till Sverige | Prispåverkan |
|---|---:|---:|---:|---:|
| PPM i december | 54 miljarder kr (2024) [S] | 10 % | 5,4 miljarder kr | **0,08 %** |
| Stark månad i fonder | 17 miljarder kr [S] | 20 % | 3,4 miljarder kr | **0,05 %** |
| Utdelningar OMXS30, jämförelse | 256 miljarder kr [S] | 40 % återinvesterat, antagande | 102 miljarder kr | 1,5 %, över veckor |

Börsvärde 12 835 miljarder kr [S]. **Andelarna är mina antaganden och inte uppmätta,** men även en fördubbling ändrar inte slutsatsen.

- **PPM-flödet är verkligt och mekaniskt.** 47,6 miljarder kr 2022, med rebalansering av AP7 Såfa samma månad [V, Fondhandelsrapporten]. 54 miljarder kr 2024, köp från 9 december [S]. Men mest global, och bara en händelse per år. **Omöjligt att testa med styrka.**
- **Utländskt stöd:** Choi, Hong, Lou och Mukherjee, 401(k)-flöden: 15–20 punkter per aktie, preliminärt [S]. Etula m.fl. 2020 ger månadsmönster [S].
- **Förutsägbart betyder inte överavkastning.** Andra kan handla före, och utan köp och sälj till noll kostnad är 5–8 punkter inte åtkomligt.

## B. Prissättning
**Aktiefonder.** Ordern läggs före brytpunkten och får den dagens kurs, satt efter stängning. Då vet du inte priset. Det stänger klassisk "köp på gårdagens kurs". Fonder kan också ha fördröjd handel, alltså nästa dags kurs [V, PPM]. Avanza Global har den.

**Ett kvarvarande fall:** en Asien- eller Japanfond där brytpunkten ligger efter Tokyos stängning, men dagens kurs använder Tokyos stängning. Då är priset i stort sett känt. **Inte verifierat.** Jag hittade ingen fond där villkoren visar det, och verkligt värde skulle stänga det. Kräver läsning av 5–10 informationsbroschyrer och intradagsdata för att mäta effekten, vilket saknas fritt.

**Illikvida räntefonder.** Här behöver investeraren inte känna priset. Om värderingen släpar kan avkastningen förutsägas över dagar och veckor [S, Choi, Kronlund och Oh, JFE 2022]. Då spelar okänd kurs mindre roll. **Det är därför E8 är intressantare.**

## Datakällor
| Källa | Innehåll | Täckning | Licens | Tidsstämplar och revideringar | Bedömning |
|---|---|---|---|---|---|
| Fondbolagens förening, NAV-databas | Cirka 3 800 fonder, 140 bolag [V] | Historik okänd | **Avtal, distributörer.** Pris okänt. info@fondbolagen.se | Överföring två gånger dagligen. Inga versioner kända | **Bäst. Fråga dem** |
| Yahoo, `0P…ST` | Dagliga kurser | **Bara från mars 2022** (Avanza Zero, Avanza Global, kontrollerat) | Oklar | Ingen | Otillräcklig |
| Avanza, öppet gränssnitt | **Månadsvis** från 2006, **veckovis** tre år (kontrollerat) | Oklar för dagligt | **Villkor inte lästa.** Odokumenterat. Används inte för forskning innan villkoren är klara | Ingen | Kan räcka för en grov kontroll, inte för timing |
| Fondbolagens månadsstatistik | Nettoflöden per fondtyp [S] | Månad, flera år | Publik, PDF | Publiceringsdag finns | Bra för A, inte för timing |
| Pensionsmyndigheten, Fondhandelsrapport | Nettohandel per kategori, största fonder [V] | Månatlig. Bekräftat 2022–2023 | Publik | Datum | Bra för PPM |
| Morningstar, YCharts | Kurser och historik | Inte kontrollerat | Troligen betalt eller begränsat | Okänt | Okänt |

**Revideringar:** kurser kan ändras i efterhand [V, PPM punkt 4.7]. Inga av de fria källorna visar versioner, så kurser som senare rättats syns som om de alltid varit rätt. Gäller mest de illikvida fonder där det betyder mest.

## Förutsättningar innan E3 får förregistreras
1. Dagliga kurser från 2014 eller tidigare, med klar licens.
2. Brytpunkt, kursdag, likviddagar och avgifter för varje fond, från broschyr.
3. Fondernas villkor om frekvent handel. Avanza Globals bestämmelser (2023) saknar en sådan regel [V]. Andra kan ha den.
4. Uttalad mätning av mekanismen, inte bara månadsmönster.
5. Jämförelse mot att ha ägt fonden hela tiden, efter fördröjning.

## Källor
[Avanza Global, fondbestämmelser](https://www.lawinsider.com/sv/contracts/dS35I8TkFnQ), [Swedbank om brytpunkter](https://www.swedbank.se/privat/spara-och-placera/fonder/fondskolan/bryttidpunkter.html), [PPM Bilaga B](https://www.pensionsmyndigheten.se/content/dam/pensionsmyndigheten/blanketter---broschyrer---faktablad/f%C3%B6r-fondbolag/Bilaga%20B%20Handel%20i%20fonder%204.0.pdf), [Fondhandelsrapport december 2022](https://www.pensionsmyndigheten.se/content/dam/pensionsmyndigheten/blanketter---broschyrer---faktablad/statistik/premiepension/fonddata/Fondhandelsrapport%20december%202022.pdf), [Placera om PPM 2024](https://www.placera.se/placera/redaktionellt/2024/12/03/pensionsmyndigheten-54-miljarder-kronor-till-premiepensionen.html), [Fondbolagen, NAV-rapportering](https://www.fondbolagen.se/en/about-us/reporting-navs), [SPP om bryttider](https://www.sppfonder.se/globalassets/storebrand-fonder/dokument/fondhandelser/kundbrev_andrade_bryttider_180802.pdf), [Hartzmark och Solomon, AER 2025](https://econpapers.repec.org/RePEc:aea:aecrev:v:115:y:2025:i:9:p:3171-3213), [Choi m.fl., 401(k)](https://aeaweb.org/conference/2022/preliminary/paper/iQikdBKZ), [Ekonomifakta](https://www.ekonomifakta.se/sakomraden/finansiell-ekonomi/finansiella-tillgangar/aktieformogenhet_1211098.html), [efn om utdelningar](https://efn.se/borsjattarna-som-delar-ut-mest-pengar-till-aktieagarna).
