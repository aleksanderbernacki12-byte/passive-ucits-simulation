# Sharadar: licensfrågor

**Läst 2026-11-17 på sharadar.com/terms.** Jag är inte jurist. Olösta frågor behandlas försiktigt, alltså som inte tillåtna, tills Sharadar svarat skriftligt.

## Vad villkoren säger
| Avsnitt | Innehåll [V] | Följd för projektet |
|---|---|---|
| §2 Personligt bruk | Bara fysiska personer för personligt bruk. Förbjudet bland annat: professionell forskning och analys, handel eller investering för andras räkning, konsultarbete | Egen handel med eget kapital nämns inte. **Olöst, fråga 1** |
| §4 Vidareförmedling | Data och tillgång får inte överlåtas, göras tillgänglig, publiceras eller delas. Härledd data som tillåter rekonstruktion får inte delas | Rådata får aldrig nå en extern AI-tjänst. **Fråga 2** |
| §6 Källhänvisning | Krävs bara när data visas publikt. Inte för research outputs, backtestresultat, modeller, sammanfattande statistik eller handelsloggar | Ingen publicering planeras |
| **§8 Konfidentialitet** | Slutsatser från test eller utvärdering av tjänsten eller datan, om värde, användbarhet, lämplighet eller andra egenskaper, får inte publiceras eller lämnas till någon utomstående person eller organisation utan Sharadars skriftliga godkännande | **C1–C3 (täckning, justeringar, avnoteringar) är sådana slutsatser.** De stannar i licenskontot tills Sharadar godkänner något annat. **Fråga 3** |
| §9 Återbetalning | Betalda avgifter återbetalas inte vid uppsägning | Säg upp direkt efter köpet |
| §10 Avslut | Alla kopior (nedladdningar, bulkfiler, cachar, utdrag) raderas inom 30 dagar. Intyg på begäran. Research outputs som inte kan återskapa datan får sparas | Raderingen följer runbooken |

**Försiktig tolkning tills svar finns:**
- Claude får bara se forskningsfälten (σ_m, MDE, P1).
- C1–C3 och slutsatser om datakvalitet stannar i licenskontot, och visas inte heller i Git.
- Handel med riktiga pengar baserad på datan görs inte förrän fråga 1 är besvarad med ja.

## Mejl att skicka från ditt eget konto (skickas inte automatiskt)
> **Subject:** Personal-use licence: own-account trading, AI-assisted local analysis, and data retention
>
> Hello,
>
> I am considering a one-month Prices (full history) subscription under your Personal Use License Terms, as a private individual, for my own research. Before purchasing I would like written confirmation on six points:
>
> 1. **Own-account trading.** Is it within personal use to make investment decisions, including rule-based (systematic) trading, for my own account and with my own capital only, informed by research on Sharadar data? I would not trade or advise for anyone else.
> 2. **AI-assisted code, local data.** May I process the data with analysis scripts that I wrote with help from an AI coding assistant (Anthropic's Claude Code), provided that the licensed data stays on my own computer, in a separate user account the assistant cannot read, and no raw or reconstructable Sharadar data is ever sent to the AI service?
> 3. **Aggregate outputs and Section 8.** May I share aggregate, non-reconstructive research outputs with that AI assistant for my private analysis? For example: residual-volatility estimates of randomised portfolios, minimum-detectable-effect figures, and backtest summary statistics. Separately, do coverage percentages, corporate-action check pass rates or delisting checks count as "conclusions … related to the value, usability or fitness for purpose" under Section 8? If so, may I share them, for private use only, with that AI assistant, which I understand to be an outside entity?
> 4. **Retention after a monthly subscription.** When a monthly plan ends, does the 30-day deletion period in Section 10 start at the end of the paid month? May I keep (a) aggregate research outputs, summary statistics and trade logs, and (b) a list of SEC CIK numbers with dates used to define my events, without any Sharadar identifiers or prices?
> 5. **Billing.** Does a monthly plan renew automatically, and does access continue until the end of the paid month after cancelling? Does the full-history Prices plan include complete bulk files for SEP, ACTIONS and TICKERS?
> 6. **Identifiers and codes.** The TICKERS table has no CIK column. Does `secfilings` always contain the SEC CIK (as `CIK=` in the URL), including for delisted companies? What are the exact `category` values for US common stock and the exact `action` codes for splits, cash dividends, spinoffs and delistings, and what does `value` mean for splits (old/new or new/old) and spinoffs? Is there a free sample that includes TICKERS and ACTIONS?
>
> Thank you,
> [your name]

## Status
| Fråga | Status |
|---|---|
| 1. Egen handel | **Olöst.** Troligen tillåten, men villkoren nämner den inte |
| 2. AI och lokal data | **Olöst.** Behandlas som tillåten bara när rådata aldrig lämnar licenskontot |
| 3. Samlade resultat och §8 | **Olöst.** Forskningsfält exporteras. Utvärderingsfält bara med godkännande (`--section-8-approval`) |
| 4. Radering och lagring | **Delvis.** 30 dagar och tillåtna research outputs står i §10. Startdatum och CIK-listan är olösta |
| 5. Fakturering | **Olöst** |
| 6. CIK, kategorier och åtgärdskoder | **Olöst.** CIK i `secfilings` är ett krav för koppling. Provas också med schemakontrollen på det fria provet |
