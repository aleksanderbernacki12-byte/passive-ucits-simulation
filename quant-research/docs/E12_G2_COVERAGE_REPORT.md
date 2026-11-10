# E12-G2: täckning och bias

**Spärren klaras. För börsnoterade rörelsebolag täcker Sharadars metadata 96,1 % av de försvunna bolagen och 98,6 % av dem som finns kvar. Skillnaden är 2,6 punkter, med 95 % intervall −0,6 till 6,1.** Resultatet håller också med enbart den frysta regeln, utan handbeslut. Konkursbolag täcks i 31 av 32 fall. Inga kurser och inga avkastningar är lästa. Metadata visar inte att serierna är fullständiga.

## Population och bortfall
| Steg | Signaler | Andel av P0 | Skäl |
|---|---:|---:|---|
| P0, alla kluster 2006-01-01 till 2022-09-15 | 25 939 | 100 % | |
| Rutinköp | −843 | 3,3 % | Signalregel |
| Pris under 5 dollar | −7 769 | 30,0 % | Ekonomiskt golv, fanns i E12 före leverantör |
| Under 50 000 dollar, samma pris samma dag, orimliga värden | −6 268 | 24,2 % | Signalregel |
| **P1, användbara** | **11 059** | **42,6 %** | |
| Fonder i P1, skattat 4,0 % (19 av 480) | cirka −440 | | Hypotesen gäller rörelsebolag |
| OTC i P1, viktat 2,1 % (0,7–3,5) | cirka −220 | | Köpbarhet för svensk privatperson |
| **Huvuduniversum, skattat** | **cirka 10 400** | **cirka 40 %** | |

**Bortfallet görs av signalens egna filter, inte av täckningen.** Av 80 slumpade händelser under 5 dollar var 69 börsnoterade, och 67 av dem täcks (97 %). Under prisgolvet finns alltså inte de svårtäckta bolagen, utan billiga börsaktier som täcks lika bra. OTC-bolagen är få när priset är minst 5 dollar.

## Huvudresultat
Börsnoterade rörelsebolag, 451 händelser från 451 bolag.

| Mått | Utfall | 95 % | Gräns | Klarar |
|---|---:|---|---|---|
| Försvunna bolag | 220/229 = **96,1 %** | 92,7–97,9 | minst 90, nedre minst 85 | Ja |
| Bolag kvar | 219/222 = 98,6 % | 96,1–99,5 | | |
| Skillnad | **2,6 punkter** | −0,6 till 6,1 | högst 5, övre högst 10 | Ja |
| Alla, viktat mot populationen | 97,5 % | 96,0–99,0 | minst 90 | Ja |
| OTC-andel av rörelsebolag | 2,1 % | 0,7–3,5 | högst 25 | Ja |
| Oklar handelsplats efter handläsning | 0 % | | högst 10 | Ja |

### Utan handbeslut, bara den frysta regeln
Försvunna bolag 95,8 % (205/214, nedre 92,2), skillnad 2,7 punkter (övre 6,5), OTC 5,0 % och oklart 5,8 %. **Spärren klaras också så.** Handbesluten flyttar mest börsbolag från OTC till huvuduniversumet och påverkar inte utfallet.

### Per period
| Period | Kvar | Försvunna |
|---|---:|---:|
| 2006–2010 | 49/51 | 56/57 |
| 2011–2015 | 55/56 | 53/56 |
| 2016–2019 | 57/57 | 54/58 |
| 2020–2022 | 58/58 | 57/58 |

### Per storlek, fritt flytande värde från årsredovisningen före signalen
| Grupp | Täckt | Nedre 95 % |
|---|---:|---:|
| Minst 700 miljoner dollar | 171/175 = 97,7 % | 94,3 |
| 75–700 miljoner | 143/147 = 97,3 % | 93,2 |
| Under 75 miljoner | 77/79 = 97,5 % | 91,2 |
| Okänt, ingen rapport eller ingen siffra | 48/50 = 96,0 % | 86,5 |

**Likviditet kan inte mätas utan volym.** Fritt flytande värde är det historiskt giltiga mått som finns. Inga illikvida bolag är borttagna, och det gör spärren strängare.

### Försvunna bolag per avslutsorsak
SEC-regeln från E13, beräknad efter kopplingen och därför bara beskrivande.

| Orsak | Täckt |
|---|---:|
| Konkurs | 31/32 |
| Avnoterad av annat skäl | 25/26 |
| Uppköpt | 136/141 |
| Inget avslutsformulär, men borta ur SEC:s lista | 28/30 |

### Utanför huvuduniversumet
| Grupp | Täckt | Kommentar |
|---|---:|---|
| OTC, användbara | 2/10 | Sharadar har i praktiken ingen OTC-historik |
| Fonder | 0/19 | Inte stamaktier i Sharadar |
| BDC, i huvuduniversumet | 12/12 | |
| Under 5 dollar, alla | 69/80 | |
| Under 5 dollar, börsnoterade | 67/69 | |

## Vad resultatet inte betyder
- **Att det inte finns någon överlevnadsbias.** Skillnaden är liten, men intervallet tillåter upp till 6 punkter. OTC-bolagen är uteslutna av köpbarhetsskäl, inte bevisat opåverkade.
- **Att serierna är kompletta.** Det kräver kurser. Skarvade serier (CCE, PNK) och avnoteringsavkastning måste kontrolleras efter ett köp.
- **Att storleksjämförelser är möjliga.** Börsvärde per dag för jämförelsebolag finns inte här.

## Avvikelser från förregistreringen
1. **Stavningen `10KSB`** tillagd före kopplingen.
2. **Handläsning av alla OTC-klassningar,** eftersom regeln om tom 12(b)-rad visade sig fel. Den frysta handregeln täckte bara oklara fall. Båda utfallen redovisas, och båda klarar spärren.
3. **En exakt ticker före en relaterad,** efter kopplingen. Ändringen gör regeln strängare och sänkte täckningen med 2 händelser.

## Spårbarhet
- [Täckning](../reports/e12_g2_coverage.json), körning `edge-e12-g2-coverage`
- [Urval](../reports/e12_g2_sample.json), [klassning](../reports/e12_g2_classification.json), [avslutsorsaker](../reports/e12_g2_exit_classes.json)
- Frysning `8a448d6`, urval `1d0a8a3`, klassning och handbeslut `f31250a`, alla före kopplingen mot Sharadar
