# E17-D1: förregistrering

**Frågan:** finns en tillräckligt stor, historiskt observerbar och köpbar mängd små amerikanska kontantuppköp för att ett lönsamhetstest ska vara värt att göra? Inget lönsamhetstest görs i D1. Inga kurser och inga avkastningar läses.

Låst i [edge_e17_d1.toml](../config/edge_e17_d1.toml) innan något utfall lästes. Inga handlingar om fullbordan eller avbrott hade hämtats före frysningen. Jag hade sett en kvartalsindex för 2015 med antalet formulär per typ, men inga utfall.

## Period
| Del | Val | Skäl |
|---|---|---|
| Tillkännagivanden | 2007-01-01 till 2021-12-31 | Med 2008–2009, där avbrotten väntas samlas. Moderna regler för kontantbud |
| Utfall | Observeras till och med 2022-12-31 | Inget daterat 2023 eller senare läses. Slutprovet förblir orört |
| Ej avgjorda vid censur | Censurerade | Ingår i varaktighetsskattningar som censurerade, aldrig som fullbordade |

## Upptäckt
Målbolag som själva lämnar `PREM14A`, `DEFM14A`, `PREM14C`, `DEFM14C`, `SC 14D9` eller `SC14D9C`, enligt SEC:s kvartalsindex.
- **Svaghet:** en affär som spricker innan målbolaget lämnar något av dessa missas.
- **Mätning av svagheten:** fulltextsökning efter avslutade fusionsavtal i 8-K, i tre slumpade år. Sökningen används bara för att mäta hur mycket upptäckten missar, aldrig för att lägga till affärer i efterhand.

## Tillkännagivande och beslutstid
- **Tillkännagivande:** det första av målbolagets `8-K` (punkt 1.01, 7.01 eller 8.01), `DEFA14A`, `SC14D9C` eller `425` inom 180 dagar före upptäcktsformuläret, där texten nämner ett fusionsavtal eller ett bud under ett sådant och ett kontant pris per aktie.
- **Beslutstid:** SEC:s mottagningstid för den handlingen.
- **Inträde:** nästa öppning på NYSE efter beslutstiden.
- **Försiktigheten:** ett pressmeddelande kan komma före SEC-handlingen. Vi handlar aldrig före SEC-tiden. Det kostar ibland en del av spreadrörelsen, men läcker aldrig.

## Universum, bara från information vid beslutstiden
| Krav | Regel |
|---|---|
| Avtal | Undertecknat fusionsavtal, eller bud under ett sådant. Förslag, avsiktsförklaringar och fientliga bud utan avtal ingår inte |
| Ersättning | Ett enda kontantbelopp per aktie. Aktier, bytesförhållande, val mellan ersättningar och villkorade tillägg (CVR) ingår inte |
| Notering | Symbol eller noteringsmening för NYSE, NYSE American eller Nasdaq |
| Storlek | Pris gånger antal aktier på omslaget till sista 10-K eller 10-Q före beslutstiden. **Huvudgrupp 25 miljoner–1 miljard dollar.** Större affärer är en jämförelsegrupp utan egna spärrar |
| Uteslutet | Konkurs eller försäljning enligt §363, registrerade fonder |
| Registreras, utesluts inte | Finansieringsvillkor, myndighetsgodkännanden, väntad tid till slut, uppköp där ledning eller huvudägare tar bolaget privat |
| Bud mot fusion | Båda ingår och märks. Tvåstegsaffärer räknas som bud |

## Utfall, bara i forskarens vy
| Utfall | Regel |
|---|---|
| Fullbordad | 8-K punkt 2.01, 3.01 eller 5.01, eller Form 25, 25-NSE, 15-12B eller 15-12G, utan avbrott före |
| Avbruten | 8-K punkt 1.02, eller ett budtillägg om avbrott eller återkallelse, före fullbordan |
| Överbjuden | Avbrott följt inom 30 dagar av avtal med annan köpare, eller avbrott med hänvisning till ett bättre bud |
| Bruten | Avbruten men inte överbjuden |
| Pågående | Inget av ovanstående vid censur. Censurerad |

## Två vyer
- **Forskarens vy:** hela historiken, med tidsstämpel på varje händelse.
- **Investerarens vy vid tid t:** bara uppgifter vars källa mottogs senast t. **Inga** utfall, inga senare prisändringar, inga senare myndighetsbeslut och inget ur senare tillägg.
- **Automatiska tester** visar att ingen framtida uppgift kan nå investerarens vy.

## Spärrar
Formlerna är låsta här. Uppmätta storheter kommer från D1. Antagna storheter är märkta, varieras och behandlas aldrig som uppmätta.

| # | Spärr | Formel och gräns | Ursprung |
|---|---|---|---|
| 1 och 7 | Antal och styrka | Minsta upptäckbara nettoalfa ≤ 3 % per år, med 80 % styrka och t = 2. σ_m² = gemensam² + affär² · E[1/N_t]. N_t är uppmätt antal öppna affärer per månad | 3 %: projektets definition av en värd fördel. t = 2: projektets standard |
| | Affärsrisk | affär² = h(1−h) · L² + brus². h är uppmätt månatlig risk för brott. L antas vara 0,15, 0,25 eller 0,40 [A]. Brus antas vara 1–3 % per månad [A] | |
| | Gemensam risk | L · √(överspridning av brott per månad) plus 0,5 % marknadsbrus [A] | Brott som samlas i tid mäts |
| | Godkänt | Centralt antagande (L 0,25, brus 2 %) klarar gränsen. Pessimistiska hörn som faller redovisas som bräcklighet | |
| 2 | Fullständiga utfall | Andelen oklara utfall, och felet i brottsandelen från missade avbrott, är var för sig högst halva bredden av 95 % Wilson-intervallet för brottsandelen | Statistisk osäkerhet sätter toleransen |
| 3 | Data | Sharadars metadata på värdepappersnivå täcker kurser från beslutsdagen till utfallet plus 21 dagar. Minst 90 % totalt och 90 % för brutna affärer, och skillnaden mot fullbordade högst 5 punkter | E12-G2 |
| 4 | Tidsstämplar | Handprov på 30: ingen beslutstid före pressmeddelandet. Högst 10 % mer än fyra arbetsdagar efter det | 8-K-fristen. 10 % enligt E12-G2:s tolerans |
| 5 | Kapital | Median antal öppna huvudaffärer per månad ≥ antal platser: 8 vid 50 000 kr, 10 vid 100 000 kr | E12:s platser |
| 6 | Nedsida | 95 % halvbredd för den årliga väntade brottsförlusten p·L, med uppmätt p och antal brott och antagen spridning i L på 0,15, ska vara ≤ 3 % per år | Värd fördel |

**Om en spärr faller sänks den inte.** Om studien saknar styrka står det i rapporten.

## Vad D1 inte gör
- Läser ingen kurs och ingen avkastning.
- Påstår ingenting om förlust vid brott. L är ett antagande tills kurser finns.
- Bevisar ingen fördel. En hög andel fullbordade affärer är ingen fördel.
