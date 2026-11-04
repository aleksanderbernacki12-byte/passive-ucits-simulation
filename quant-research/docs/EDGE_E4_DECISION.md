# E4: beslut

**E4-A, kluster av insynsköp, är den enda hypotes som förtjänar ett förregistrerat experiment. Experimentet kan inte köras i dag.** Två hinder: hela registret är inte tillgängligt, och kurser utan överlevarbias saknas. Inget avkastningstest är gjort.

**Oberoende.** Samma författare har gjort hela genomgången. Rangordningen är en bedömning, inte en beräkning.

**Datavägar och reviderat utkast till FI:** se [EDGE_E4_DATA_ACQUISITION.md](EDGE_E4_DATA_ACQUISITION.md).

## Svaret på huvudfrågan
| Fråga | Svar |
|---|---|
| Går signalen att se efter publicering? | **Ja.** Publiceringstid till sekund. Rättelser syns som egna rader. Kluster kan dateras när andra personen blir offentlig |
| Går det att handla? | **Ja, på Nasdaq Stockholm.** 66 % publiceras under handel och 19 % efter stängning, så nästa öppning är realistisk |
| Med realistiska kostnader? | **Krav cirka 0,9–1,6 % per affär, tre månader,** i likvida och medelstora bolag. First North och tunna bolag faller med våra antaganden |
| Finns en fördel? | **Okänt.** Stödet efter publicering är svagt och delvis motsägande |

## Rangordning
1 är svagast och 5 starkast. Inte en beräkning.

| Kriterium | E4-A kluster | E4-B stora köp | E4-C opportunistiska |
|---|---:|---:|---:|
| Ekonomisk mekanism | 4 | 3 | 4 |
| Empiriskt stöd | 3 | 1 | 3 |
| Datakvalitet | 4 | 1 | 2 |
| Tidsstämpel | 5 | 5 | 3 |
| Kostnad | 3 | 3 | 3 |
| Kapital | 3 | 3 | 3 |
| Sannolik uthållighet | 2 | 2 | 2 |
| Oberoende falsifierbarhet | 4 | 2 | 2 |
| **Summa** | **28** | **20** | **22** |

- **E4-A:** kan definieras med bara registret, utan godtycklig tröskel och utan flera års historik. Svaghet: ny blogganalys ser inget efter 2017, och signalen är allmänt känd.
- **E4-C:** starkast i litteraturen men svag i Sverige. Kräver tre års historik per person, ger klassning först från 2020, och skadas om personer tagits bort. **Vänta.**
- **E4-B:** rätt jämförelse finns inte. Varje tröskel skulle vara godtycklig. **Avvisad för nu,** inte på utfall utan för att hypotesen inte går att formulera rent.

## Blockerare
| # | Hinder | Exakt problem | Väg framåt |
|---|---|---|---|
| 1 | **Register** | Export stoppar vid 1 000 rader av 169 571. Uppdelning för att komma runt taket görs inte | Fråga FI, utkast finns i [datagenomgången](EDGE_E4_DATA_FEASIBILITY.md) |
| 2 | **Kurser** | Yahoo hittar 53 %, ingen på Spotlight, 23 % fel nivå, inga avnoterade | FinBas vid anknytning, eller betalt efter prov och ditt beslut |
| 3 | **Bolagshändelser** | Bristfälliga | Samma som 2 |
| 4 | **Bud och utbud** | Inte fritt historiskt | Kan ersättas av spreadskattning och stress |
| 5 | **Borttagna personer** | Inte klarlagt | Fråga 3 till FI |

**Om FI säger nej till uttag finns ingen laglig genväg** som jag tänker bygga. Då är historiskt test blockerat.

## Alternativ väg: framåtblickande logg
Om FI säger nej går det att spara registret **framåt:** en export per dag, under taket, plus slutkurs samma dag. Den är tidsriktig av sig själv, helt oberoende av allt vi sett, och kostar inget.

- **Nackdel:** grovt 100–250 händelser per år efter filter. Standardavvikelse cirka 25 % per affär [A] ger cirka 625 oberoende händelser för att upptäcka 2 %, så **tre år eller mer,** och händelser är inte oberoende.
- **Skäl emot:** kräver schemalagd körning, och kursen behöver en källa med tillåtna villkor. Startas inte utan ditt beslut. Det är inte klart om FI anser daglig export godtagbar, så frågan bör ställas.

## Utkast till protokoll E4-A-T1, inte fryst
Fryses i en egen commit **efter** att datan är känd men **före** någon avkastning beräknas. Får ändras till dess, och varje ändring loggas.

| Punkt | Regel |
|---|---|
| Signal | Minst två olika personer i ledande ställning med kvalificerade köp i samma bolag, affärsdagar inom 30 kalenderdagar. Närstående räknas till personen |
| Kvalificerat köp | Förvärv, aktie, första rapport, inte aktieprogram, inte utanför handelsplats, antal, SEK, pris över noll. **Dagens status används inte.** Rättelser syns först vid sin publicering |
| Instrument 2016–2017 | Bara om ISIN kan kopplas till aktie. Annars ur urvalet, och andelen redovisas |
| Färska affärer | Affären högst 7 kalenderdagar gammal vid publicering. Högst en signal per bolag per 90 dagar |
| Signaltid | När andra personen blir offentlig |
| Köp | Nästa börsdags öppning, eller samma dags öppning om publicerat före 09:00. Kräver börskalender |
| Försäljning | Stängning efter 63 börsdagar, en enda horisont. 126 redovisas bara |
| Universum | Nasdaq Stockholm huvudlista. Order högst 1 % av 60 dagars genomsnittlig omsättning, mätt före signal. Avnoterade med, uppköp till budpris, konkurs till noll |
| Tröskel | Personens köp under kalenderåret minst motsvarande 20 000 euro, för samma regel före och efter 4 december 2024 |
| Kapital | 50 000 och 100 000 kr. 5 och 10 positioner, först till kvarn, signal utan plats redovisas som missad |
| Jämförelse 1 | **Samma bolag, placebo:** slumpade dagar utan signal, samma kalenderkvartal, 1 000 dragningar med fast frö |
| Jämförelse 2 | Totalavkastningsindex för hela marknaden |
| Jämförelse 3 | Enskilda köp, utan kluster |
| Kostnad | Från spärren, med stress på spread × 2 |
| Period | **Huvudsaklig 2018–2022.** 2016–2017 bara om instrumentfrågan löses |
| Senare data | **2023 och framåt ses inte som orört.** Portföljresultat och marknadsläge därifrån är kända. Används som andra prov, med den begränsningen öppet angiven, och kan inte ensamt ge stöd |

**Krav för att gå vidare, alla:**
1. Minst 300 signaler och minst 5 år.
2. Bruttoöveravkastning mot placebo över 95:e percentilen.
3. Nettoöveravkastning över 0 i Bas, per affär, efter kostnad vid 100 000 kr.
4. Årsgrupperad t minst 2,0 mot placebo.
5. Positiv medelavkastning, netto, i minst 60 % av åren.
6. Klusterköp bättre än enskilda köp.
7. Överlever utan bästa året.
8. Överlever en dags fördröjning.
9. Minst 1 000 kr per år netto vid 100 000 kr.

**Kommer vi att använda dagens status för stöd?** Nej. Ett test utan makulerade rader redovisas bara som känslighet.

## Övriga idéer
| Väg | Bedömning |
|---|---|
| **E4-A,** efter svar från FI | **Rekommenderas** |
| E9, utdelningstryck | Lokal data finns, men få säsonger och låg styrka. Andrahandsval, om FI säger nej och du inte vill vänta på loggen |
| Passivt | **Fortsatt fullt rimligt.** Tio idéer har inte gett något |

## Beslut som behövs från dig
1. **Får frågan till FI skickas?** Jag rekommenderar ja, med ditt namn. Den kostar inget och avgör E4.
2. **Har du anknytning till ett svenskt lärosäte?** Den öppna frågan avgör FinBas, som är den bästa källan för kurser utan överlevarbias.
3. **Om FI säger nej: starta framåtblickande logg, byta till E9 eller stanna?** Behöver inte avgöras nu.

## Underlag
- [Litteratur](EDGE_E4_LITERATURE.md)
- [Mekanism](EDGE_E4_MECHANISM.md)
- [Data, med utkast till FI](EDGE_E4_DATA_FEASIBILITY.md)
- [Kostnadsspärr](EDGE_E4_COST_GATE.md)
