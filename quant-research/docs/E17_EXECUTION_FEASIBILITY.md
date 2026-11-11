# E17: genomförbarhet för 50 000 och 100 000 kronor

**Det finns alltid tillräckligt många öppna affärer för 8–10 positioner: median 30, minst 14 under 2007–2021. Med IBKR blir handelskostnaden cirka 2 % av kapitalet per år, med ett spann på 1,2–4,0 %.** En bruten affär kostar cirka 2,5–3,1 % av kapitalet, om förlusten antas vara 25 %. Om lönsamheten går inte att säga något utan kurser. Inga order, inga konton och inga köp.

Märkning: **[V]** läst eller uppmätt, **[S]** andrahand, **[A]** antagande.

## Kapital och positioner, från uppmätta varaktigheter
| | 50 000 kr | 100 000 kr |
|---|---:|---:|
| Positioner, största andel per affär | 8, 12,5 % | 10, 10 % |
| Belopp per position | 6 250 kr (cirka 625 dollar) | 10 000 kr (cirka 1 000 dollar) |
| Månader med färre öppna affärer än positioner | 0 % [V] | 0 % [V] |
| Kapitalutnyttjande | cirka 100 % | cirka 100 % |
| Nya affärer per år | cirka 29 | cirka 37 |
| Genomsnittligt innehav | 100 dagar [V] | 100 dagar [V] |
| Förlust av en bruten affär vid L = 25 % [A] | 3,1 % av kapitalet | 2,5 % av kapitalet |

**Koncentration:** med 8–10 positioner kan två brott samma månad kosta 5–6 % av kapitalet. Brotten samlades 2008, 2018 och 2020 (se [avbrottsrisk](E17_FAILURE_RISK.md)).

## Kostnad per affär
En **fullbordad kontantfusion har ingen försäljning.** Aktierna löses in mot kontanter, så kostnaden är köpet plus växling av likviden. En **bruten affär säljs.** Ett **kontantbud** kräver att man anmäler aktierna, eller säljer på börsen före slutdagen.

| Post | Värde | Källa |
|---|---|---|
| IBKR Fixed, minst 1 dollar per order | 0,10–0,16 % av en position på 625–1 000 dollar | [S] |
| Valutaväxling, automatiskt | upp till 0,03 % per växling | [S] |
| Halv spread | 0,1 / 0,3 / 0,8 % (lågt, centralt, högt) | [A] |
| Slippage | 0,05 % | [A] |
| Försäljning vid brott | samma kostnader, med 2,2 % sannolikhet | [V] för andelen |

| | Per affär, centralt | Per år, andel av kapitalet |
|---|---:|---:|
| 50 000 kr | 0,58 % | **2,1 %** (lågt 1,4 %, högt 4,0 %) |
| 100 000 kr | 0,52 % | **1,9 %** (lågt 1,2 %, högt 3,8 %) |

Det är lägre än i E12, eftersom ingen försäljning sker vid fullbordan och innehavet är något längre.

## Fusion mot kontantbud
| | Fusion med röstning (59 %) | Kontantbud (41 %) |
|---|---|---|
| Hur man får betalt | Automatiskt när fusionen genomförs, via betalagenten och mäklaren | Man måste **anmäla aktierna i tid**. Vid ett tvåstegsbud enligt §251(h) får den som inte anmäler samma kontanter vid den efterföljande fusionen, men senare |
| Hos IBKR | Inget att göra | Anmälan i Client Portal, senast **kl. 12.00 New York-tid dagen före sista dag**, med exakt antal aktier [S]. Sena anmälningar hanteras om möjligt |
| Risk | Datum glider | Missad anmälan ger likvid först vid fusionen, eller ingen om fusionen inte genomförs |

## Avveckling och kapitalbindning
- **T+1 från 2024-05-28, tidigare T+2** [V, SEC]. Kontanter från en fusion kommer normalt inom några handelsdagar [A].
- Kapitalet är bundet från köpet till utbetalningen: median 75 dagar, 90 % inom 166 dagar [V]. Ränta under tiden ingår i ett framtida test.

## Konto och instrument för en svensk investerare
| Fråga | Svar |
|---|---|
| ISK hos IBKR | Finns sedan september 2025 [S]. Licensfrågan är inte utredd, se [E12-kostnaden](E12_EXECUTION_COST_REVIEW.md) |
| Amerikanska aktier i ISK | Ja, enligt IBKR [S] |
| **Anmälan till kontantbud inom ISK hos IBKR** | **Inte verifierad. Ska inte antas.** Om det inte går måste man sälja före slutdagen eller vänta på den efterföljande fusionen |
| Dollar inom ISK | Inte verifierat. Automatisk växling är huvudfallet |
| Nordnet och Avanza | Courtage 0,25 % och växling 0,25 % per riktning ger cirka 2–3 gånger IBKR:s kostnad [S]. OTC-mål är uteslutna |
| Källskatt | Inte relevant för kontantlikvid. Utdelningar under innehavet beskattas med 15 % med blanketten W-8BEN [A] |

## Vad ett lönsamhetstest måste jämföra
Spreaden vid inträdet ska jämföras mot:
1. sannolikhetsvägd förlust vid brott,
2. kostnaderna ovan,
3. kapitalbindning till ränta,
4. marknadsrisk som är större i nedgångar.

Förlusten vid brott är **inte** uppmätt i D1. Varken 25 % eller någon annan siffra här är verifierad.

## Spårbarhet
[Beräkning](../reports/e17_execution.json), körning `edge-e17-execution`. Avgifter från [E12-kostnaden](E12_EXECUTION_COST_REVIEW.md).
