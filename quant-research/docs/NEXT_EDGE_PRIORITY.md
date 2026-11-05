# Nästa prioritet

> **2026-11-05:** procenten nedan är okalibrerade bedömningar och används inte längre som beslutsunderlag. Se [E12 eller PEAD](E12_VS_PEAD_DECISION.md).

**Rekommendation: byt Tiingo-nyckeln och kör datumsteget, skicka mejlet till FI, och skriv sedan ett förregistreringsförslag för E12, amerikanska insynskluster. Inget är startat.** E12 kommer sannolikt att ge ett tydligt nej. Det är ändå mer värt än ett E13-resultat som sannolikt inte säger något. Chansen att något av alternativen ger en handlingsbar fördel är låg, så passivt förblir grundläget.

**Status på siffrorna:** bara formulärantalen är mätta. Övriga indata är **mina bedömningar i intervall** och rangordningen är en strukturerad åsikt. Ingen backtest har körts. Avgörandemåttet och känslighetskörningarna lades till efter att jag sett första rangordningen, eftersom den bara belönade möjlig vinst, och antalet för E13 rättades från 56 till 51.

## Mätt, SEC 2019
| Formulär | Rader |
|---|---:|
| Form 4 | 364 713 |
| 8-K | 66 427 |
| SC 13D, första och ändringar | 2 220 och 7 596 |
| 10-K | 6 923 |
| DEFM14A | 221 |
| SC TO-I och SC TO-T | 465 och 88 |
| 10-12B och 10-12G | 36 och 100 |

SEC har också kvartalsfiler för Form 3, 4 och 5 sedan 2006 och för XBRL sedan 2009 [V]. Bara sidbeskrivningen är läst. Att XBRL-filen har rätt tidsstämpel är inte bekräftat.

## Två mått som säger olika saker
**Tydligt svar:** 95 %-intervallet ligger helt över kostnaden, eller helt under kostnad plus 3 % netto per år.

| Kandidat | Tydligt svar | Varav nej | Datachans | Timmar | Tydliga svar per 100 h |
|---|---:|---:|---:|---:|---:|
| PEAD från XBRL | 93 % | 92 % | 65 % | 60 | 1,01 |
| **E12 insynskluster, USA** | **78 %** | **77 %** | **70 %** | **75** | **0,73** |
| Textförändring i 10-K | 81 % | 80 % | 70 % | 90 | 0,63 |
| Fusionsarbitrage, små affärer | 87 % | 83 % | 55 % | 150 | 0,32 |
| Aktivist-13D | 35 % | 32 % | 65 % | 75 | 0,31 |
| **E13** | **16 %** | **12 %** | 65 % | 45 | **0,23** |
| E4-A | 54 % | 46 % | **15 %** | 60 | 0,14 |

E13 har lägst chans till tydligt svar även om alla data fungerar. Det gäller också om kravet ändras till 1,5 % eller 6 % netto, men per timme ligger E4-A lägre på båda nivåerna och fusionsarbitrage lägre vid 6 %.

**Väntat värde om en fördel finns:** chans × storlek per timme. Andel av 20 000 dragningar där kandidaten kommer först:

| Kandidat | Grundfall | E13 högst 9 % | Alla datasteg lyckas |
|---|---:|---:|---:|
| E13 | 48 % | 19 % | 27 % |
| E4-A | 24 % | 36 % | **59 %** |
| Aktivist-13D | 17 % | 27 % | 8 % |
| Fusionsarbitrage | 6 % | 11 % | 4 % |
| PEAD | 4 % | 6 % | 2 % |
| E12 | 1 % | 1 % | 0 % |
| Textförändring | 0 % | 0 % | 0 % |

E13:s plats här kommer från att jag tillät 13,4 %, alltså samma påstående som testet knappt kan avgöra.

## Varför E12 före PEAD?
PEAD vinner måttet, men skillnaden ligger inom mina bedömningar. Detta avgjorde, och det är min bedömning:
- **E12 svarar på två frågor:** om signalen finns kvar i USA, och om E4-A är värt jobbet med FI och kursdata. PEAD svarar bara på sin egen.
- **PEAD har sämre tidpunkt:** 10-Q kommer ofta långt efter resultatsläppet, så driften kan vara borta innan signalen syns [A].
- **E12 kan låna frysta regler** från E4-A, så det finns mindre utrymme för val.

**Mot E12:** färskt arbete fann nära noll efter 2017 [V, blogg och abstract]. Kostnaden är cirka 1,9 % per affär, och ett nej gäller USA, inte Sverige. Gratistakets 500 symboler per månad gör att körningen tar flera månader, eller kräver ett slumpurval.

## Ordning
| Steg | Vem | Kostnad | Vad det ger |
|---|---|---|---|
| 1. Byt Tiingo-nyckeln | Du | Några minuter | Krävs för alla USA-alternativ |
| 2. `edge-e13-series` | Jag | Cirka 30 anrop | Svar på om försvunna bolags serier håller |
| 3. Mejla FI om E4-A | Du | Några minuter | **Högsta värde per minut:** hela värdet av E4-A hänger på dataluckan |
| 4. Förslag E12, bara text | Jag, efter ditt ja | Några timmar | Frysta regler före kurser |
| 5. Köra E12 | Separat beslut | 50–100 timmar | Antagligen ett tydligt nej |

Om steg 2 faller stoppas E12 på samma sätt. Då återstår köpt data, eller passivt.

## Ärlig förväntan
Bästa chans att något ger ett tydligt ja ligger kring 1–9 % per experiment, enligt mina egna intervall. Att tidigare hypoteser avvisats eller blockerats visar inte att fördel saknas, men det är ett gott skäl att inte satsa pengar innan något klarat ett fryst test. **Passivt är fortsatt det rimliga läget för pengarna.**

## Spårbarhet
[e13_priority.json](../reports/e13_priority.json), [indata](../config/edge_e13_priority.toml), kommando `edge-e13-priority`. Tidigare underlag: [global karta](GLOBAL_EDGE_OPPORTUNITY_MAP.md). Aktivistkällor: [Brav m.fl.](https://business.columbia.edu/sites/default/files-efs/pubfiles/4132/jiang_activism.pdf), [Harvard Law om övertaganden](https://corpgov.law.harvard.edu/2007/12/11/hedge-fund-investor-activism-and-takeovers/). SEC: [insynsdata](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets), [XBRL-data](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets).
