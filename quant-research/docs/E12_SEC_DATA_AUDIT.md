# E12: SEC:s insynsdata

**SEC:s kvartalsfiler räcker för att hitta signalen och datera den säkert. De räcker inte ensamma för klockslag, exakta priser eller rutinplaner före 2023.** Klockslaget hämtas från originalen på EDGAR. Ingen kurs har hämtats.

## Källa
- [SEC, Insider Transactions Data Sets](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) och dess readme, lästa 2026-11-05. Data från XML-delen av Form 3, 4 och 5, "as filed", 2006 och framåt, kvartalsvis.
- **SEC:s förbehåll:** ingen garanti för riktighet, möjliga fel vid extraktion, inte all metadata, och ingen ersättning för själva handlingarna.
- **Kvartalsgräns:** handlingar efter 17.30 sista arbetsdagen hamnar i nästa kvartal. Därför läses alla kvartal tillsammans.
- **Hämtat:** 68 kvartal, 2006q1–2022q4, med `SEC_USER_AGENT` och högst 5 anrop per sekund. **Inget från 2023 eller senare,** som är slutprovet. Råfilerna sparas inte, bara kvalificerade rader och en hash per kvartal i [manifestet](../reports/e12_ingest_manifest.json).

## Fält
| Behov | Fält | Läge |
|---|---|---|
| Accessionsnummer | `ACCESSION_NUMBER` | Finns. Unik per handling, 67 537 av 67 537 i 2019q1 |
| Bolag | `ISSUERCIK`, `ISSUERNAME`, `ISSUERTRADINGSYMBOL` | Finns. **Symbolen är den som angavs då,** en stor fördel |
| Rapporterande person | `RPTOWNERCIK` | Finns. Stabil per person, se nedan |
| Affärsdag | `TRANS_DATE` | Finns, dag |
| Publicering | `FILING_DATE` | **Bara dag, inget klockslag** |
| Typ av affär | `TRANS_CODE`, `TRANS_ACQUIRED_DISP_CD` | Finns. `P` är köp på marknaden eller privat |
| Värdepapper | `SECURITY_TITLE` | Fritext. Kräver mönster |
| Antal | `TRANS_SHARES` | Finns, två decimaler |
| Pris | `TRANS_PRICEPERSHARE` | **Avrundat till två decimaler.** 27 av 88 kontrollerade handlingar hade fler decimaler i originalet |
| Direkt eller indirekt | `DIRECT_INDIRECT_OWNERSHIP` | Finns |
| Rättelser | `DOCUMENT_TYPE` 4/A, `DATE_OF_ORIG_SUB` | Finns. Datum för originalet, men **inte dess accessionsnummer** |
| Roll | `RPTOWNER_RELATIONSHIP`, `RPTOWNER_TITLE` | Finns, men värdena är ihopskrivna, till exempel `DirectorOther` |
| 10b5-1-plan | `AFF10B5ONE` | **Bara 2023 och framåt,** utanför forskningsperioden. Tidigare bara fritext i fotnoter |
| Klockslag | Saknas | Finns i originalet som `ACCEPTANCE-DATETIME` |
| Sekundprecision | Saknas | Finns i originalet |

## Kvalificerade köp
| Steg | Rader 2006–2022 |
|---|---:|
| Alla transaktioner | 6 241 071 |
| Kod P | 776 654 |
| Form 4 eller 4/A | 759 174 |
| Förvärv, pris och antal över 0 | 741 799 |
| Stamaktier | 706 827 |
| **Utan plan-, emission- eller gåvofotnot** | **614 988** |
| Befattningshavare eller styrelseledamot | 447 700 |
| Användbar symbol | **441 551** |

**Kod P räcker inte.** I 2019q1 kom 6 125 av 12 808 P-rader från ett enda bolag, Hyster-Yale, vars familjeägare köper genom 10b5-1-planer. Fotnoter visade också privata placeringar och återinvesteringsplaner. Filtren och deras skäl finns i [signaldefinitionen](../config/edge_e12_signal.toml), som frystes före all räkning.

## Två rättelser före räkning
- **Titelmönstret:** `unit` och `note` hade fångat ord som "Community". Rättat innan någon räkning gjordes.
- **Ingen rättelse efter räkning.** Varianterna i [räkningen](../reports/e12_event_counts.json) visar känslighet, inte val.
