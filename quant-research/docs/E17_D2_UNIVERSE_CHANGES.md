# E17-D2: universum A och B

**Universum A är D1:s 982 affärer, oförändrat. Universum B är 905 affärer: 77 borttagna, 24 omklassade, 143 med tidigare beslutstid. Brottsandelen stiger från 2,2 % till 3,0 %, eftersom rensningen tog bort fler skenbart fullbordade affärer än brutna och hittade sex avbrott som D1 kallade fullbordade.** Ingen oavgjord affär är kvar i B efter handläsningen. Inga kurser är lästa.

Varje rad i B finns i [e17_d2_universe_b.jsonl](../reports/e17_d2_universe_b.jsonl), varje ändring i [e17_d2_universe_changes.json](../reports/e17_d2_universe_changes.json), sammanställningen i [e17_d2_universe.json](../reports/e17_d2_universe.json).

## A mot B
| | A (D1) | B (D2) |
|---|---:|---:|
| Affärer | 982 | 905 |
| Fullbordade till avtalat pris | 924 | 845 |
| Fullbordade till ändrat pris | räknades inte | 11 |
| Överbjudna | 21 | 22 |
| Brutna | 21 | 27 |
| Ersatta | 5 | 0 (kategorin finns inte i D2) |
| Oavgjorda eller okända | 11 | **0** |
| Brottsandel bland avgjorda | 2,2 % (1,4–3,3) | **3,0 % (2,1–4,3)** |
| Affärer per år, 2015–2021 | 31–65 | 28–60, medel 45 |

Den 1 av 982 som var genuint oklar efter D1 (Craftmade) visade sig vara ett bud utan avtal och togs bort; den räknas som borttagen, inte som avgjord.

## De 77 borttagna
| Skäl | Antal | Av dem genom fryst regel |
|---|---:|---:|
| Inte ett kontantuppköp av bolaget som lämnade handlingen | 20 | 0 |
| SPAC | 16 | 7 |
| Delbud, återköp, säljoption, omkapitalisering | 15 | 14 |
| Bud utan undertecknat avtal | 12 | 10 |
| Villkorad betalning | 8 | 8 |
| Inte noterad | 3 | 2 |
| Blandad ersättning | 2 | 2 |
| Pris som intervall | 1 | 0 |
| **Summa** | **77** | **43** |

| Borttagna efter D1-etikett | Antal | Andel av etiketten |
|---|---:|---:|
| Fullbordade | 59 | 6,4 % |
| Brutna | 2 | 9,5 % |
| Överbjudna | 2 | 9,5 % |
| Oavgjorda | 10 | 91 % |
| Ersatta | 4 | 80 % |

## De 24 omklassade
| Från D1 | Till D2 | Antal | Affärer |
|---|---|---:|---|
| Fullbordad | Bruten | 4 | Myers 2007, Emmis 2010, Sigma Designs 2018, Front Yard 2020 |
| Fullbordad | Överbjuden | 5 | AMICAS, Industrial Distribution Group, Alaska Communications, Pep Boys 2015, Versant |
| Överbjuden | Bruten | 2 | Emageon (nytt avtal till lägre pris), China XD (ingen annan budgivare) |
| Oavgjord | Bruten | 1 | China Advanced Construction |
| Ersatt | Bruten | 1 | Pep Boys 2012 |
| Fullbordad | Fullbordad till ändrat pris | 11 | 6 handlästa (4 höjda, 2 sänkta) och 5 där D1:s egen slutprisläsning avviker från det tillkännagivna, däribland inVentivs räntetillägg |

Dessutom har 13 fullbordade affärer fått rättat datum utan ändrad kategori.

## Urvalsbias från rensningen
Handläsningen var asymmetrisk: alla 58 icke-fullbordade lästes men bara 108 av 924 fullbordade. Om rensningen tog bort proportionellt fler av det ena slaget blir brottsandelen i B skev. Tre mått:

| Mått | Värde |
|---|---|
| Brottsandel i B | 2,98 % |
| Samma, med de 34 handborttagna återlagda med det utfall deras bud fick | 3,20 % |
| Skillnad | 0,22 punkter, mot gränsen 1,12 punkter (K5). **Klarar** |
| Brottsandel om bara de 43 regelborttagna tas bort | mäts av samma körning: handborttagningarna ändrar andelen med 0,2 punkter |

**Varför andelen steg:** 6 nya brott kom från D1:s fullbordade och överbjudna, 2 från oavgjorda och ersatta, och 2 D1-brott föll bort. Nämnaren krympte med 61 skenbart fullbordade. Ingen av ändringarna gjordes med hänsyn till vad den gör med andelen, men de gjordes med D1-etiketten synlig.

**Det som inte går att utesluta:** bland de 816 oflaggade fullbordade kan det finnas fler affärer av slaget "inte ett uppköp av bolaget", eftersom den kategorin saknar fryst regel och bara hittades genom sållet. Sådana affärer har inget utfall för en innehavare och skulle i ett kurstest ge nollavkastning eller brus, inte en skenbar vinst. Det blinda provets 45 fullbordade är den enda mätningen av hur vanliga de är.

## Beslutstider i B
143 av B:s 905 affärer fick en tidigare beslutstid genom [tidsstämpelregeln](E17_D2_ANNOUNCEMENT_TIMING.md). 79 av dem gäller en tidigare handling samma dag, 30 vinner 1–4 handelsdagar och 34 vinner mer än 4. Ingen beslutstid flyttades senare. Fälten i B som rör beslutet (tid, inträde, pris, bud eller fusion, urval) beror inte på något utfall, vilket testas i [test_edge_e17_d2.py](../tests/test_edge_e17_d2.py).

## Vad B inte är
- **Inte ett handelsuniversum.** Det är byggt med facit om vilka affärer som fanns och hur de slutade, och säger inget om spreaden eller förlusten vid brott.
- **Inte färdigvaliderat.** B:s etiketter är en läsares. Det blinda provet avgör K2–K4.
- **Inte en omräkning av D1.** D1:s spärr 2 står kvar som fallen.
