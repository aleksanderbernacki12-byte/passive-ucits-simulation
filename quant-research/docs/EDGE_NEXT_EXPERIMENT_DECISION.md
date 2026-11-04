# Beslut om nästa experiment

**Ersatt.** E2-T1 kördes med rättad logik och avvisades. Se [rapporten](EDGE_E2_T1_REPORT.md) och [nästa beslut](EDGE_NEXT_RESEARCH_DECISION.md).

**Nästa experiment: E2-T1, ett låst test av dubbla aktieslag på osedda 2017–2022.** Inte för att E2 var högst rankad, utan för att det är billigast att falsifiera nu, och det enda alternativet med färdig data. Det är också svagt: testet har låg statistisk kraft, och väntad nytta är låg.

## Jämförelse, utan nya backtester
| | E2 dubbla slag | E3 flödescykler via fonder | E4 insynsköp | E6 avknoppningar |
|---|---|---|---|---|
| **Minsta data** | A/B-slutkurser 2017–2022, bolagshändelser. Bud och utbud bara för bekräftelse | Dagliga fondkurser 2010+, brytpunkter, likviddagar, fondvillkor | FI-registret, kurser inklusive avnoterade småbolag | Händelselista, kurser för moder- och dotterbolag |
| **Trolig kostnad** | Noll nu | Noll om kurser kan läsas fritt. **Yahoo har bara från mars 2022** (kontrollerat: Avanza Zero, Avanza Global) | Register noll, kurser troligen betalda | Noll till låg, mycket handarbete |
| **Offentlig tidpunkt** | Kurser i realtid | Kalendern är känd. Kursen är okänd vid order | Enligt MAR inom tre arbetsdagar [M]. FI visar publiceringstid [V] | Bolaget meddelar långt i förväg [M] |
| **Största hinder** | Spread i tunna slag, och få separata tillfällen, cirka 3,5 per år | **Fördröjning:** köp och inlösen får kurs dagen efter bankdag, och kursen är okänd [V, Avanza Global]. Bort från marknaden större delen av månaden | Bara köp kan handlas, och där är svenskt stöd svagast [S]. **FI får ta bort uppgifter om personer som inte längre omfattas** [V, lag 2016:1306], så registret är inte säkert fullständigt bakåt | Cirka 50 händelser på 24 år i Norden [S], horisont upp till 36 månader. **Svårt att skilja från slump** |
| **Observationer** | Cirka 20–25 separata på 6 år | Cirka 150+ månader | Hundratals, men klustrade och bias | Cirka 50 |
| **Kostnad per affär** | 1,1–2,7 % runda | **Ingen courtage eller försäljningsavgift** [V, Avanza Global] | 0,3–0,5 % plus spread i småbolag | 0,3–0,5 % en gång |
| **Klart nu?** | **Ja** | Nej, datablockerad | Nej | Nej |

## Är något billigare eller mer informativt än E2?
- **Billigare: nej.** E2 kan köras direkt utan kostnad.
- **Mer informativt: troligen E3,** om fondkurser finns. Ungefär sex till sju gånger fler observationer, ingen courtage, och enda idén där vi har en verklig kostnadsfördel mot proffs. Men fördröjningen kan också tömma den, och effekten saknar svenskt stöd.
- **Billigaste steg för E3,** gratis: hitta fondkurser från Avanza eller fondbolagens sidor och läs fondvillkor. Inget test. Fondbestämmelserna för Avanza Global från 2023 har ingen regel mot frekvent handel [V], men det behöver bekräftas för alla kandidater. **Det är en rimlig parallell uppgift, och om kurserna finns bör E3 prövas före en eventuell betalning för E2.**
- **E4:** vänta. Överlevarbias och raderingsrisk kräver bättre data, och stödet för köp är svagt.
- **E6:** utgår som testkandidat tills fler händelser finns. Det går inte att falsifiera i rimlig tid.

## Experimentet E2-T1
**Hypotes.** Avvikelser i `log(A/B)` från egen historia stänger så mycket att en långsidig innehavare av bolaget tjänar på att byta till det billiga slaget och tillbaka, efter kostnad.

**Vad som ska låsas i Git före data:**
- **Data:** slutkurser 2016–2022 från Yahoo. Mätning 2017–2022, **ej sedd.** Stoppas 2022-12-30.
- **Universum:** de 14 paren med tillräcklig omsättning i offertlistan. Kravet per dag: båda slagen minst 1 miljon kronor och prisnätsfiltret. Bolagshändelser kontrolleras för hand i förväg.
- **Signal:** |avvikelse| mot median över 250 dagar är minst `2 × runda(Bas)` för paret.
- **Position:** det billiga slaget, köpt till slutkurs **en handelsdag efter** signalen. Det skyddar mot slutkurser från olika tider.
- **Utgång:** |avvikelse| högst halva ingångsvärdet, med en dags fördröjning, eller senast efter 60 handelsdagar. En position åt gången. Nästa cykel väljs efter störst avvikelse.
- **Avkastning:** totalavkastning billigt slag minus dyrt slag under innehavet, alltså vad bytet tillförde jämfört med att sitta kvar. Utdelningar räknas per slag.
- **Kostnader:** Optimistisk, Bas och Stress från spärren.

**Falsifiering. Något av följande avvisar E2:**
1. Medel per cykel netto av **Optimistisk** är högst 0.
2. Netto av **Bas** är högst 0, eller t under 2 per år grupperat.
3. Mediangapet som stänger understiger hälften.
4. Mindre än 1 000 kr per år vid 100 000 kr med Bas.
5. Vinsten försvinner med två dagars fördröjning, vilket tyder på slutkursbrus.
6. Vinsten kommer från ett par eller färre än tio cykler.
7. Slumpade ingångar med samma antal och längd ger samma resultat.

**Vid klarat test:** bara provisoriskt stöd. Bud och utbud krävs då för att bekräfta, och därefter ett framåttest. **2023 och senare används inte.**

**Statistisk kraft:** liten. Bara ett tydligt negativt eller tydligt positivt utfall säger något. Testet kan vara ofullständigt, och det sägs öppet i förväg.

## Beslut som behövs från dig
1. Har du anknytning till ett svenskt lärosäte? Det avgör FinBas och LSEG.
2. Ska E2-T1 köras? Jag rekommenderar det, eftersom det är gratis. **Förvänta dig inte mycket: per tillfälle ser nyttan ut att vara nära kravet på 1 000 kr.**
3. Ska jag parallellt leta fondkurser för E3? Jag rekommenderar det.
