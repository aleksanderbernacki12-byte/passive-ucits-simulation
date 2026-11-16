# E18: nästa beslut efter F1

## Rekommendation: **C. Behåll E18 som DATA-BLOCKED och lågprioriterad**
Skriven 2026-11-17 efter [E18-F1](E18_F1_ECONOMIC_FEASIBILITY.md). Inga köp, inga order, ingen bevakning.

## Skäl
1. **Ingen auktoriserad automatisk källa** för samtidiga köp- och säljkurser:
    - api.nasdaq.com förbjuder alla robotar.
    - Nordnet förbjuder skrapning.
    - Avanza kräver skriftligt tillstånd.
    - Ett urval kan bara samlas manuellt eller köpas.
2. **Bara två vanliga emissioner handlas just nu.** Ett urval på 10–15 tar 6–10 veckor.
3. **De belagda kostnaderna är höga i förhållande till en okänd rabatt:**
    - 10–30 % spread i rätter med öreskurs, på grund av minsta prissteg
    - BTA:er utan avslut
    - kapital bundet i flera veckor med full aktierisk i ofta kapitalsvaga emittenter
4. **Ingen publicerad svensk studie** visar att rabatterna är stora nog. Utan det motiverar inget en offert på historisk data.

## Varför inte A eller B
- **A, offert på historisk data:** en offert är ofarlig, men ett köp kan inte motiveras förrän något visar att rabatten mot säljkurs överstiger spreaden. Det finns inget sådant belägg i dag.
- **B, begränsad framåtriktad observation:** möjlig bara som din egen manuella observation för personligt bruk, enligt proceduren i F1. Det är ett rimligt sätt att få ett första belägg billigt, men kostar 6–10 veckors uppmärksamhet och ger ingen statistisk prövning. Jag kan inte göra den automatiskt utan att bryta mot källornas villkor. **Om du själv vill observera 10–15 emissioner är B ett försvarbart alternativ till C.**

## Villkor för att återuppta E18
Minst ett av:
- manuella observationer där medianrabatten mot säljkurs klart överstiger spreaden plus en marginal för aktierisken
- en skriftlig dataöverenskommelse eller ett dokumenterat API med tillåten automatisk åtkomst
- FinBas via lärosäte, med bekräftad täckning av rätter och BTA

## Öppen fråga om efterlevnad
E18-G0 hämtade från api.nasdaq.com innan robots.txt var kontrollerad. Rådatan ligger bara lokalt och gitignorerat i `data/raw/E18/` och `data/raw/NEXTCAND/`.
- **Ditt beslut:** ska den lokala cachen raderas? Jag raderar ingenting utan att fråga.
- **Från och med nu:** inga anrop dit utan bekräftat tillstånd.
