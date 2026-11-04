# Nästa steg i Edge Discovery

**Uppdaterat 2026-11-04:** kostnadsspärren för E2 är klar. Se [beslutet om nästa experiment](EDGE_NEXT_EXPERIMENT_DECISION.md), som gäller före texten nedan.

**Ingen handelsbar fördel är hittad. Ingenting är klart för riktiga pengar eller pappershandel.**

## Högst värde: E2, dubbla aktieslag, men räkna kostnaden först
1. **Kostnadsräkning utan kursdata.** Ett byte tur och retur är fyra affärer: minst 0,55 % i courtage vid 50 000 kr, plus spread i A-aktien. Skriv ned vilket gap som krävs innan något testas. Om kravet är orimligt avslutas E2 utan test.
2. **Prisnätsfiltret ingår från start,** eftersom båda aktieslagen rör omskalade kurser.
3. **Samtidighet.** Slutkurser från olika tidpunkter i en tunn A-aktie skapar skenbar vändning. Testa med en dags fördröjning som huvudfall.
4. **Lås urval, regel och kriterier i Git före kursdata för paren,** som i E1.

## Datavägar med högt värde
| Steg | Varför | Kostnad |
|---|---|---|
| Historiska riktiga kurser via högskolebibliotek (Finbas, LSEG) eller Börsdata | Löser omskalning och bolag som saknas, och låter E1 prövas på hela börsen | Tillgång eller avgift. **Ditt beslut** |
| Egen löpande insamling av slutkurser, öppningskurser och X-dagar från 2027 | Skapar en riktig framtida testperiod | Låg, kräver tålamod |
| Fondhistorik och fondvillkor för E3 | Enda idén med strukturell kostnadsfördel | Låg. Ingen handel krävs för att läsa villkoren |

## Vad som inte bör göras
- Inte justera E1 på samma data: inte fler filter, inga nya perioder.
- Inte hämta 2023–2026 för E1.
- Inte använda `.ST`-kurser från Yahoo utan prisnätsfiltret.
- Inte handla E7. Det är en obekräftad observation.

## Beslut som är dina
1. Ska projektet få tillgång till betald eller högskolebaserad historik? Det är det steg som mest ökar vad som går att testa.
2. Ska E2 köras, givet att kostnadsräkningen kan avsluta den direkt?
3. Vill du fortsätta? Resultatet hittills: åtta avvisade signaler och ingen handelsbar fördel. Det utesluter inte att en finns, men det höjer kraven på nästa idé.
