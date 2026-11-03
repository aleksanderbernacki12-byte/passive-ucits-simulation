# Granskning av forskningsinriktningen

**Status:** rekommendationen godkändes av användaren 2026-11-03, och strategiforskningen är pausad. Se [PROJECT_HANDOVER.md](../PROJECT_HANDOVER.md).

**Rekommendation: pausa strategiforskningen (D). Gör bara ett begränsat, avslutande steg för en passiv lösning (en del av A), utan fortsatt plattformsbygge.** Inget i materialet motiverar automatiserad handel med 50 000–100 000 kr. Det är ett giltigt forskningsresultat.

**Oberoende:** samma författare har skrivit kod, plan och den här granskningen. Separat kod kontrollerar räkningarna, men ingen utomstående har granskat antaganden eller slutsatser. Texten är forskning och ingen personlig rådgivning.

## 1. Är 50/30/20 robust eller främst ett gynnsamt urval?
**Båda delvis.** Enligt låsta regler är den robust, men regeln visar bara att den inte beror på en exakt vikt. Den ligger i ett brett område där Sharpe är 0,81–0,86, så det finns inget särskilt med just dessa vikter. Vikterna valdes i efterhand, och nivån 8,2 % kommer till stor del från en period med starka aktier, framför allt USA, och en svag krona. Själva avkastningsnivån bör alltså inte tas för förväntad.

## 2. Hur mycket beror på guld?
**I huvudperioden måttligt: 19,2 % av vinsten med 20 % av vikten, Sharpe 0,05 högre, drawdown 2,8 procentenheter lägre, men CAGR 0,46 procentenheter lägre än utan guld.** Guld gav diversifiering snarare än avkastning. Bidraget är starkt periodberoende: −2,4 % per år 2010–2014 och +13,9 % 2018–2022. 2005–2010 var effekten betydligt större. Det finns ingen tillförlitlig grund för att guldets framtida avkastning blir hög.

## 3. Hur känslig är den för marknadslägen?
**Mest för kronan, sedan för aktier.** Med fast EUR/SEK försvinner minst 1,65 procentenheter per år. Månader med svag krona gav 16,4 % på årsbasis och med stark krona −0,4 %. Den fångade 44 % av nedgångarna i globala aktier och drygt hälften av uppgångarna. Ombalansering, kostnader, kapital och instrumenttyp spelar liten roll. Perioden saknar lång inflation och innehåller inget aktiefall som 2008.

## 4. Finns en trovärdig fördel över enklare passiva alternativ?
**Nej.** Globala aktier gav 3,92 procentenheter mer per år med nästan dubbel drawdown. 60/40 gav 0,19 mer per år med Sharpe 0,80 mot 0,85. Alfa-t är 1,45 och 1,36, och alla intervall inkluderar noll. Portföljen slog 60/40 i 38 % av 5-årsfönstren. Det går inte att skilja dem åt med tillgänglig data.

**Valet mellan passiva portföljer är ett val av risknivå.** Det avgörs av vilken nedgång man tål, inte av statistiken här.

## 5. Vad innebär kapitalets storlek?
| Kapital | 1 procentenhet per år | Realtidsdata, andel per år | ISK-skatt 2026, utan annat sparande |
|---|---:|---:|---:|
| 25 000 kr | 250 kr | 8,6 % | 0 från 2026 |
| 50 000 kr | 500 kr | 4,3 % | 0 från 2026 |
| 100 000 kr | 1 000 kr | 2,1 % | 0 från 2026 |
| 300 000 kr | 3 000 kr | 0,7 % | Vid gränsen |
| 1 000 000 kr | 10 000 kr | 0,2 % | 0,7 % |

- **En fördel är värd lite i kronor.** Även en verklig fördel på 1 procentenhet ger 500–1 000 kr per år. Ingen sådan fördel har hittats.
- **Sparandet väger mycket tyngre.** Med 50 000 kr i start, 5 % avkastning och 2 000 kr per månad i tio år: 240 000 kr sparat, 100 000 kr marknadsavkastning, och 24 000 kr från en extra procentenhet.
- **Minimicourtage straffar små köp.** Hos IBKR kostar 1 000 kr per månad i tre fonder 10 % av varje köp, och 0,98 % vid köp en gång per år. En fond och en gång per kvartal ger 1,25 %.
- **Hela andelar begränsar antalet fonder.** Med 50 000 kr hamnar 3,4 % i kontanter med tre fonder och 8,5 % med 13 fonder.
- **Vänta inte för länge med att köpa.** 2 000 kr per månad gav bättre utfall med kvartalsvisa köp än årliga, 617 903 kr mot 602 156 kr, trots högre kostnad. Det beror på en stigande marknad och är inget generellt bevis.

## 6. Investering, handel eller mer forskning?
**Investering, enkelt genomfört. Inte handel. Mer forskning bara om något nytt tillkommer.**

### Automation är inte samma sak som signal
- **Signalens värde** är extra avkastning. Sju hypoteser är prövade och avvisade, så det värdet är inte visat.
- **Automationens värde** är disciplin, lägre tid och färre misstag. För 50/30/20 handlar det om cirka 2 order per år, eller 1 per år med band. Det går på minuter, och en kalenderpåminnelse eller ett stående sparande ger disciplinen.
- **Automation kräver mycket:** finansierat IBKR Pro-konto, ett API vars funktion på ISK inte är bekräftad, underhåll och övervakning, och risk för driftfel med riktiga pengar.

Det ursprungliga målet var automatiserad handel. Det är ett medel och kan inte vara ett skäl att behålla inriktningen.

### Mer komplext gav inte mer
Med samma data, samma motor och IBKR:s kostnader. Universum skiljer sig, så jämförelsen är inte exakt.

| Portfölj | Regler | Order på 12 år | All kostnad per år | CAGR från kapitalet | Sharpe | Max Drawdown |
|---|---|---:|---:|---:|---:|---:|
| Globala aktier | En fond | 7 | 0,04 % | 12,12 % | 0,78 | 29,6 % |
| 60/40 | Två fonder, årligen | 19 | 0,08 % | 8,39 % | 0,80 | 18,5 % |
| 50/30/20 | Tre fonder, årligen | 24 | 0,10 % | 8,20 % | 0,85 | 16,3 % |
| 13 fonder lika vikt | Utan signal | 46 | 0,19 % | 5,67 % | 0,59 | 18,2 % |
| Strategi B | Rangordning | 119 | 0,95 % | 4,71 % | 0,38 | 26,7 % |
| Strategi A | Trend och volatilitet | 180 | 1,01 % | 3,63 % | 0,46 | 16,9 % |

Fler regler gav högre kostnad och sämre utfall i varje steg. Det bevisar inte att enkelt alltid är bäst. Det visar att komplexiteten här inte betalat sig, och att bevisbördan ligger på den som lägger till regler.

### Alternativen
| Alternativ | Bedömning | Skäl |
|---|---|---|
| **D. Pausa strategiforskning** | **Rekommenderas** | Sju avvisade signaler. Historiken är förbrukad. Ny testning på samma data ökar risken för falska fynd |
| **A. Lågomsättning, passivt** | **Rimligt som avslutande steg** | Kostnad 0,10 % per år och robust, men utan bevisad fördel mellan portföljer. Behöver ingen ny plattform eller forskning, bara ett val och ett genomförande |
| **B. Mer avancerad riskstyrning** | Avråds | Riskstyrning med signal är redan avvisad i A och `multi-asset-research`. Enkel diversifiering minskade redan drawdown. Hela andelar begränsar precisionen med små belopp |
| **C. Ny aktiv strategifamilj** | Avråds nu | Saknar förhandsmotiverad hypotes och data utan överlevarbias. Fördelen måste först täcka cirka 1–3 % per år i kostnad, och varje procentenhet därutöver ger bara 500–1 000 kr |

### Vad som skulle motivera att återuppta forskning
Minst ett av dessa:
- **Ny data:** överlevarfri aktiedata, eller annan verkligt ny information.
- **En specifik hypotes** med ekonomisk motivering, där väntad fördel före kostnad klart överstiger kostnaden vid verkligt kapital. Den ska låsas före test.
- **Större kapital:** fasta kostnader som realtidsdata hamnar under 0,25 % först vid cirka 860 000 kr.
- **Nya handelsvillkor:** till exempel bekräftade låga avgifter, eller avgiftsfria ETF:er via API på ISK.

### Slutprovet
**Behåll det orört.** Ingen strategi har kvalificerat sig, och knappt fyra år kan inte skilja de passiva portföljerna åt. Det har värde bara för en framtida, verkligt ny hypotes, och är redan delvis känt från tidigare rapporter.

## Antaganden som bör ifrågasättas
1. **"IBKR som referensmäklare".** Valet motiverades av automation. Utan automation bör det prövas igen: en indexfond utan courtage, med månadssparande och bråkdelar, kan vara billigare för små belopp. Det är inte testat här och kräver egna kontroller av fonder och avgifter.
2. **"Vi behöver en plattform".** Plattformen var värdefull: den stoppade dåliga idéer till låg kostnad. Men den behöver inte byggas ut utan en ny hypotes.
3. **"Fler fonder ger bättre diversifiering".** Med 13 fonder blev både kostnad och avkastning sämre här, och Sharpe var lägre än med två eller tre.
4. **"Historisk avkastning kan användas i planeringen".** 8–12 % hade starkt stöd av kronan och av USA. En försiktigare planering ligger närmare scenarierna på 2–5 %.

## Rekommenderade nästa steg
1. **Pausa utvecklingen av nya strategier och av automatisk orderläggning.**
2. **Besluta din risknivå:** hur stor nedgång du tål, i kronor. Det är det viktigaste valet som återstår, och det är ditt.
3. **Om du vill implementera:** jämför kostnaden hos 2–3 mäklare för just det sparande du tänker göra, inklusive indexfonder.
4. **Kontrollera ditt sammanlagda sparande** mot 300 000 kr, eftersom det avgör skatten.
5. **Skicka IBKR-frågorna bara om du fortfarande vill använda IBKR.**
6. **Lägg forskningen i viloläge,** med villkoren ovan som krav för att starta igen.
