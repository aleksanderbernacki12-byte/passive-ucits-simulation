# E17-D2: första tillkännagivandet

**Den frysta regeln letade efter en tidigare handling från målbolaget i alla 982 affärer. 164 affärer fick en tidigare beslutstid, varav 143 i universum B. I 79 av dem låg den tidigare handlingen samma dag. 30 flyttades 1–4 handelsdagar och 34 mer än fyra.** Två av D1:s tre sena fall i handprovet rättades (OpenTV och Zale), medan The Pantry inte gjorde det. SEC:s mottagningstid är alltid beslutstiden; ett pressmeddelandes datum används bara för att mäta. Om beslutstiden ligger före eller efter det första offentliga meddelandet avgör det blinda provet (K4) nedan.

Regeln är fryst i [förregistreringen](E17_D2_PREREGISTRATION.md), punkt 4, och körs med `edge-e17-d2-timing`. Den hämtade 2 366 handlingar från SEC och gav inga fel.

## Vad regeln gör
- Den läser målbolagets handlingar under de 45 dagarna före D1:s beslutstid: 8-K med alla punkter och EX-99-bilagor, DEFA14A, SC TO-C, SC14D9C, SC 14D9, SC TO-T, PREM14A och DEFM14A.
- Den tidigaste handlingen som anger ett kontantpris tillsammans med avtal eller kontantbud, eller som visar D1-priset tillsammans med ett avtal, blir den nya beslutstiden.
- Inträde sker vid nästa öppning på NYSE efter den.
- Den flyttar aldrig en beslutstid senare och läser aldrig något efter D1:s beslutstid. Det testas.

## Resultat i B
| Vinst mot D1 | Affärer | Kommentar |
|---|---:|---|
| Samma dag | 79 | Oftast SC TO-C eller DEFA14A som lämnades minuter till timmar före D1:s handling. 77 av dem byter inträdesöppning |
| 1–4 handelsdagar | 30 | |
| 5–10 handelsdagar | 10 | Mest kontantbud (SC TO-T) som föregick målbolagets svar |
| Mer än 10 | 24 | Bland annat American Community Properties (31), State Investors (27), China XD (25), Sealy (21) |
| Ingen ändring | 762 | |

**Formulär för den tidigare handlingen** (alla 164): SC TO-C 67, 8-K 41, DEFA14A 31, SC TO-T 14, SC14D9C 11.

**Tid på dygnet för B:s beslutstider:** 397 efter stängning, 349 före öppning, 159 under handelstid och 0 på helger (EDGAR tar inte emot på helger). Det betyder att **inträdet nästan alltid sker vid öppningen efter ett tillkännagivande som marknaden redan har hunnit läsa**. En spread mätt vid den öppningen är den man realistiskt kunde ha fått.

## Kända brister i regeln
- **En del flyttar går till en handling före det undertecknade avtalet.** Av de 34 flyttar som vinner mer än fyra dagar saknar 10 en tydlig avtalsformulering i den tidigare handlingen, enligt ett grovt textmönster. Exempel: PYR Energy flyttades till Samsons avsiktsförklaring om ett bud, och China XD till ett icke-bindande förslag på 1,10 dollar. Beslutstiden ligger då före det tillkännagivande som universumet beskriver. Ett inträde där är ett annat spel, en satsning på att ett förslag blir ett avtal. Regeln förregistrerades med den svagheten, som ärvdes från D1:s villkor om att ett bud räcker, och har inte ändrats i efterhand.
- **Köparens egna handlingar och nyhetstjänster läses inte.** Ett pressmeddelande som köparen lämnade under eget CIK, eller som bara gick ut via nyhetsbyrå, syns inte. Det blinda provet mäter hur ofta det spelar roll.
- **Ett fall i stickprovet förblev sent:** The Pantry, där Couche-Tards affär tillkännagavs i december 2014 men den första målbolagshandlingen med pris i fönstret var proxyn i januari.

## Jämförelse med det första offentliga meddelandet (K4)
*Fylls i när det blinda provet är jämfört. Gränsen är fryst: ingen beslutstid före det första offentliga meddelandet, och högst 5 % mer än fyra handelsdagar efter.*

## Behövs en senare inträdesregel?
Bedömning, inte mätning: en regel som väntar till nästa öppning efter SEC:s mottagningstid är redan försiktig om den inte flyttas till något som föregår avtalet. Det enda som skulle tala för en ännu senare regel är om kurstest visar att spreaden stänger mellan pressmeddelandet och den första SEC-handlingen. Det kan inte mätas utan kurser. **Ingen historisk strategi har ändrats.**
