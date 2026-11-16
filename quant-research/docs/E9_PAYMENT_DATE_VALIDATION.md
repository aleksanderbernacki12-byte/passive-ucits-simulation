# E9-G1: validering av betalningsdagar

**Regeln "betalning tre handelsdagar efter avstämningsdagen" håller där den kan prövas: 2 fel av 34 prövbara, båda utanför vanliga kontantutdelningar. Men källkravet föll (9 av 42 saknar en daterad primärkälla med både avstämnings- och betalningsdag), punkt-i-tid-kravet föll (16 av 42) och Yahoo föll (9 fel av 37 kontrollerbara). Indragningarna 2020 går att datera (10 av 10).** Detaljer per fall: `reports/e9_g1_payment_validation.csv` och `reports/e9_g1_2020_validation.csv`.

## Upplägg
- **Ram:** Yahoos utdelningar för E1:s aktier. Ramen har 1 024 händelser i 76 aktier och är en överlevarram.
- **Prov:** 42 utdelningar, tre per år 2009–2022. Fröet `e9-g1-20261116` drog provet i `run_e9_g1_sample` innan någon källa lästes.
- **Primärkälla:** Nasdaqs nyhetsarkiv. Det är börsens egen distribution, med publiceringstid till minut. Bolagens IR-arkiv söktes inte.
- **Handelskalender:** vardagar utom svenska helgdagar. Nyårsafton, julafton och midsommarafton räknas som stängda.
- **Avgörande:** jag läste meddelandena. Utdragningen gjordes maskinellt, och varje värde kontrollerades sedan i texten.

## Resultat
| # | Kontroll | Utfall | Gräns | |
|---|---|---|---|---|
| V1 regel | Betalning = avstämning + 3 handelsdagar | **2 fel**, 32 rätt, 8 ej prövbara | ≤ 2 fel av 42 | **Klarad bokstavligt**; svag, eftersom 8 inte kunde prövas |
| V1 källa | Daterat primärmeddelande med båda datumen | **9 saknas** | ≤ 2 | **Föll** |
| V1 punkt-i-tid | Båda datumen publicerade ≥ 5 handelsdagar före betalningen | **16 fel** | ≤ 2 | **Föll** |
| V2 Yahoo | Ex-dag och belopp (efter split) inom 0,5 % | **9 fel** av 37, 5 ej kontrollerbara | ≤ 2 | **Föll** |
| V3 2020 | Daterat förslag och ändring | **10 av 10** | ≥ 9 | Klarad |
| V4 avnoterade | Täckning | Ej mätbar | — | Ej mätbar (U1 föll) |

### Regelns två fel
- **Betsson 2011.** Det var ett inlösenprogram, inte en utdelning. Pengarna kom omkring den 16 juni, fyra veckor efter Yahoos datum.
- **Lundin Mining.** Bolaget är kanadensiskt. I SEK betalas utdelningen cirka 20 dagar efter avstämningsdagen, i varje kvartalsmeddelande som hittades. Just junimeddelandet 2021 hämtades inte.

Utöver dessa följer regeln helgdagar korrekt: påsk, 1 maj, Kristi himmelsfärd och nationaldagen. Två första skenbara fel (Atlas Copco och Catena 2018) berodde på att min första kalender räknade 1 maj som handelsdag. De rättades före sammanställningen.

### Varför källkravet föll
- **Betalningsdagen publicerades inte.** Getinge 2010, Castellum 2013 och 2017 samt NCC 2022 angav bara avstämningsdag.
- **Inget meddelande med avstämningsdag finns i arkivet.** Det gäller SkiStar 2009 och 2016, Latour 2010 och Investor 2012. Bolagens IR-arkiv söktes inte.
- **Utländsk emittent:** Lundin Mining.

### Varför punkt-i-tid-kravet föll
I sju fall syntes betalningsdagen först i stämmokommunikén, fyra handelsdagar före betalningen. Det gäller Atrium Ljungberg 2011, Handelsbanken 2016, Sweco 2019, Getinge 2020, Holmen 2020, AAK 2021 och H&M 2021. Avstämningsdagen var oftast känd tidigare ur kallelsen, och regeln ger då betalningsdagen.

Med den mildare läsningen "avstämningsdag känd i tid, betalningsdag från regeln" skulle de flesta klaras. Det var inte den låsta läsningen, och resultatet räknas inte om.

### Yahoo
- **Ex-dag fel i 3 fall.** Getinge 2010 är en dag för tidigt. Betsson 2011 och Boliden 2019 är inlösen som bokförts som utdelning, och pengarna kom en månad senare.
- **Belopp fel i 7 fall.** Getinge, Intrum två gånger, Atrium Ljungberg, Castellum två gånger och MTG är justerade med andra faktorer än split, till exempel nyemission eller avknoppning.

**Yahoo duger alltså inte som källa för belopp och datum utan rättning.** Det stämmer med E1:s erfarenhet.

### 2020
Av de 76 ramaktierna hade 39 en vårutdelning 2019 men en utebliven eller mer än halverad 2020, enligt Yahoo. Av tio slumpade hade alla ett daterat förslag och en daterad återkallelse, uppskjutning eller ändring i arkivet. Ett exempel är Thule: förslaget på 7,50 kr kom 2020-02-12 och drogs tillbaka 2020-03-22. **Ett schema byggt på utbetalda utdelningar hade 2020 haft look-ahead i varannan rambolag.** Ett punkt-i-tid-schema kan i princip byggas, men bara ur text.

## De fem datumen
Förslag (bokslut eller kallelse) → beslut (stämma) → ex-dag (dagen efter stämman; avstämning två handelsdagar senare före oktober 2014, en efter) → avstämningsdag → betalning (oftast tre handelsdagar senare). Andra delbetalningar beslutas 6–9 månader i förväg. Inlösenprogram och utländska emittenter följer andra tider.
