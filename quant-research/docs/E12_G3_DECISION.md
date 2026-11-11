# E12-G3: beslut

## E12 REMAINS LOW-PRIORITY

**En kalibrering skulle kunna avgöra om ett test vore informativt. Den kan inte göras med gratis data, och den kan inte ge något GO.** Den riktiga kalibreringen kräver samma köpta aktiedata som själva testet. E12-G3 är därför inte motiverad som ett eget steg. Studien är utformad nedan, så att den kan köras billigt om data ändå köps för ett annat syfte.

Inga data är köpta, inga avkastningar lästa och inga gränser från E12-G2 ändrade.

## Regeln, låst innan siffrorna räknades
Från [edge_e12_review.toml](../config/edge_e12_review.toml) (`80a95d8`):

| Villkor | Utfall | Uppfyllt |
|---|---|---|
| Stopp om minsta centrala värde ligger över 5 % | Minsta centrala är 3,8 % | Inget stopp |
| Onödigt om största värdet i hela rutnätet är högst 5 % | Största är 7,9 % | Inte onödigt |
| **1. Det centrala spannet korsar 5 %** | 3,8–6,4 % | **Ja** |
| **2. Den avgörande parametern går att skatta med gratis data, utan E12-bolagen** | Nej, se nedan | **Nej** |
| 3. Ett godkänt utfall kräver sedan högst cirka 100 dollar och 100 timmar | Cirka 69–138 dollar och 80–130 timmar | Gränsfall |
| 4. E12 slår bästa alternativet i kostnad och tydlighet | Nej, se [prioriteringen](NEXT_RESEARCH_PRIORITY.md) | **Nej** |

## Varför villkor 2 faller
Avgörande är ρ, alltså hur mycket samvariation som blir kvar mellan positionerna sedan jämförelseportföljen dragits bort. Det beror på E12-bolagens egna lutningar: fallna aktier, banker och små bolag.
- **Ken Frenchs datafiler är gratis.** De ger avkastning för breda portföljer sorterade på storlek, momentum och bransch, men bara en nedre gräns för ρ. De fångar inte vad som är speciellt för just de aktier som insynspersoner köper. Momentumlutningen kräver dessutom kurser före signalen.
- **Det trovärdiga sättet** är placeboportföljer: slumpade aktier utan E12-signal, matchade på storlek, bransch och månad, med samma antal per månad. Det kräver kurser per aktie, alltså samma Sharadar-köp som testet.
- **En nedre gräns kan bara stoppa E12, aldrig godkänna det.** Den är billig, cirka 4–8 timmar, men kan inte ändra beslutet åt det håll som skulle kosta pengar.

## Den avgränsade studien, om data ändå köps
Inte körd. Ska förregistreras före körning.

| Del | Fastställt i förväg |
|---|---|
| Data | Sharadar SEP, och DAILY om den ingår i paketet [A], under samma månad som köps för E17 eller annat. Faktorer från Ken French, gratis |
| Jämförelse | Placeboportföljer utan någon E12-signal inom ±12 månader. Matchade på storleksgrupp, SIC-branschgrupp med två siffror och kalendermånad. Exakt det antal positioner E12 har varje månad |
| Utfallsvariabel | Månatlig residual mot Carhart med fyra faktorer, 2006–2022. **Ingen E12-aktie ingår** |
| Skattning | σ_m som standardavvikelse för residualserien. Osäkerhet via block-bootstrap med 12-månadersblock och 2 000 dragningar. Autokorrelation redovisas |
| Rapportering | Hela fördelningen av σ_m över 200 placeboportföljer, inte det bästa utfallet |
| Beslut | Ett test räknas som informativt endast om 80 % övre gräns för σ_m ≤ 1,82 %. Då klarar G2:s frysta design 5 % |

## Vad som återstår även om studien godkänns
- **Om alfan finns.** Närmaste nya studie (Zhao 2026, [V] sammanfattning) finner ingen alfa efter första dagen, och det är just det E12 skulle handla.
- **Spreadarna,** som är den största kostnadsposten, 2,3 % per år, och bara antagna.
- **Kursserierna:** skarvar (CCE, PNK), avnoteringsavkastning och dagligt börsvärde för storleksmatchning.
- **Det egna utfallet med 8–10 aktier** har cirka 4,3–4,8 % residual per månad. Även verklig alfa ger då ett mycket osäkert eget resultat.

## Vad som skulle ändra beslutet
- **Sharadar-data köps ändå för ett annat experiment.** Då kostar studien bara arbetstid, cirka 20–30 timmar.
- **En ny publicerad studie** finner alfa efter första dagen för amerikanska insynskluster 2010 eller senare.

## Spårbarhet
[Kostnadsgranskning](E12_EXECUTION_COST_REVIEW.md), [styrkegranskning](E12_POWER_MODEL_AUDIT.md), [prioritering](NEXT_RESEARCH_PRIORITY.md).
