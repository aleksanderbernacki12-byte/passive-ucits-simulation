"""E10 access rules. The important ones refuse: no credential, no identity swap, no price before the gate has passed."""

import gzip
import http.client
import json
import urllib.error
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest

from quant_research.edge.e10_sources import (
    PRICE_CUTOFF,
    BudgetExhausted,
    PriceFieldsReturned,
    Response,
    SecAccessDenied,
    SecClient,
    SecError,
    SecRateLimited,
    TiingoAccessDenied,
    TiingoBudget,
    TiingoClient,
    TiingoError,
    TiingoRateLimited,
    assess_capabilities,
    classify_registration,
    discontinued_on,
    distribution_day,
    document_check,
    document_sample,
    completion_reports,
    evaluate_gate,
    event_coverage,
    html_text,
    merge_filing_pages,
    registration_documents,
    parse_submissions,
    redact_credentials,
    resolve_instrument,
    submissions_url,
    urllib_transport,
)
from quant_research.research_edge_e10 import (
    GATE_WAIT_SECONDS,
    _decide_registration,
    run_e10_gate,
    run_e10_gate_until_done,
    run_tiingo_capabilities,
)
from tests.fixtures_e10 import EIGHT_K_TEXT, SPIN_TEXT, FakeNet, letter_symbol, submissions

AGENT = {"SEC_USER_AGENT": "Researcher researcher@example.org"}
TOKEN = "secret-token-value"
TIINGO = {"TIINGO_API_TOKEN": TOKEN}


class Script:
    """Answers in order and records calls."""

    def __init__(self, *answers: Response) -> None:
        self.answers = list(answers)
        self.calls: list[tuple[str, dict[str, str]]] = []

    def __call__(self, url: str, headers: Mapping[str, str]) -> Response:
        self.calls.append((url, dict(headers)))
        return self.answers.pop(0)


def sec_client(transport: Script, slept: list[float] | None = None) -> SecClient:
    pauses = [] if slept is None else slept
    return SecClient(AGENT, transport, clock=lambda: 0.0, sleep=pauses.append)


def tiingo_client(tmp_path: Path, transport: Script, controls: frozenset[str] = frozenset()) -> TiingoClient:
    return TiingoClient(TIINGO, TiingoBudget(tmp_path / "budget.json"), controls, transport, sleep=lambda _: None)


def test_sec_requests_carry_the_declared_contact_and_are_paced() -> None:
    transport = Script(Response(200, b"a"), Response(200, b"b"))
    slept: list[float] = []
    client = sec_client(transport, slept)
    assert client.get("https://www.sec.gov/x") == b"a"
    client.get("https://www.sec.gov/y")
    assert transport.calls[0][1]["User-Agent"] == AGENT["SEC_USER_AGENT"]
    assert slept == [pytest.approx(0.2)]


def test_sec_client_needs_the_variable_before_any_request() -> None:
    with pytest.raises(ValueError, match="SEC_USER_AGENT"):
        SecClient({}, Script())


def test_sec_403_stops_at_once_and_is_never_retried() -> None:
    transport = Script(Response(403, b""))
    with pytest.raises(SecAccessDenied):
        sec_client(transport).get("https://www.sec.gov/x")
    assert len(transport.calls) == 1


def test_sec_rate_limit_backs_off_and_then_gives_up() -> None:
    transport = Script(*[Response(429, b"")] * 4)
    slept: list[float] = []
    with pytest.raises(SecRateLimited):
        sec_client(transport, slept).get("https://www.sec.gov/x")
    assert len(transport.calls) == 4
    assert [pause for pause in slept if pause >= 60.0] == [60.0, 120.0, 240.0]


def test_sec_recovers_after_one_limit() -> None:
    assert sec_client(Script(Response(503, b""), Response(200, b"ok"))).get("https://www.sec.gov/x") == b"ok"


def test_sec_other_failures_are_errors() -> None:
    with pytest.raises(SecError):
        sec_client(Script(Response(500, b""))).get("https://www.sec.gov/x")


def test_sec_client_refuses_other_hosts() -> None:
    with pytest.raises(ValueError, match="not an SEC address"):
        sec_client(Script()).get("https://example.org/x")


def test_sec_gzip_bodies_are_unpacked() -> None:
    answer = Response(200, gzip.compress(b"plain"), {"Content-Encoding": "gzip"})
    assert sec_client(Script(answer)).get("https://www.sec.gov/x") == b"plain"


def test_submissions_url_pads_the_cik() -> None:
    assert submissions_url("320193") == "https://data.sec.gov/submissions/CIK0000320193.json"


def test_submissions_are_parsed_with_identifiers_and_former_names() -> None:
    company = parse_submissions(submissions("0000123", ["ABC"], [("8-K", "2018-01-02"), ("10-12B", "2017-01-02")]))
    assert company.cik == "123"
    assert company.tickers == ("ABC",)
    assert company.former_names == ("OLD NAME",)
    assert list(company.filings["form"]) == ["10-12B", "8-K"]


@pytest.mark.parametrize("missing", ["tickers", "formerNames", "filings"])
def test_a_changed_submissions_format_stops_the_run(missing: str) -> None:
    payload = submissions("1", ["A"], [("8-K", "2018-01-02")])
    del payload[missing]
    with pytest.raises(ValueError, match=missing):
        parse_submissions(payload)


def test_older_filing_pages_are_merged_so_early_forms_are_not_lost() -> None:
    payload = submissions("1", ["A"], [("4", "2024-01-02")])
    payload["filings"]["files"] = [{"name": "CIK0000000001-submissions-001.json"}]  # type: ignore[index]
    company = parse_submissions(payload)
    assert company.older_pages == ("CIK0000000001-submissions-001.json",)
    page = {
        "accessionNumber": ["0-1"], "filingDate": ["2017-04-04"], "form": ["8-K"], "primaryDocument": ["old.htm"],
        "items": ["2.01"],
    }
    merged = merge_filing_pages(company, [page])
    assert list(merged.filings["form"]) == ["8-K", "4"]
    assert merged.older_pages == ()


def test_discontinuation_comes_from_sec_forms_inside_the_permitted_period() -> None:
    filings = parse_submissions(
        submissions("1", [], [("8-K", "2018-01-02"), ("25-NSE", "2019-03-04"), ("15-12B", "2019-03-15")])
    ).filings
    assert discontinued_on(filings, pd.Timestamp("2017-01-01")) == pd.Timestamp("2019-03-04")
    assert discontinued_on(filings, pd.Timestamp("2019-04-01")) is None


def test_a_move_between_exchanges_is_not_a_disappearance() -> None:
    filings = parse_submissions(submissions("1", [], [("25", "2019-03-04"), ("10-Q", "2019-11-05")])).filings
    assert discontinued_on(filings, pd.Timestamp("2017-01-01")) is None


def test_a_last_report_just_after_the_delisting_form_still_counts_as_gone() -> None:
    filings = parse_submissions(submissions("1", [], [("25", "2019-03-04"), ("10-Q", "2019-03-20")])).filings
    assert discontinued_on(filings, pd.Timestamp("2017-01-01")) == pd.Timestamp("2019-03-04")


def test_discontinuation_after_the_cutoff_does_not_count() -> None:
    filings = parse_submissions(submissions("1", [], [("25", "2023-02-01")])).filings
    assert discontinued_on(filings, pd.Timestamp("2017-01-01")) is None


def test_a_spin_off_is_classified_with_its_details() -> None:
    result = classify_registration(SPIN_TEXT)
    assert result.label == "spin_off"
    assert result.symbol == "NEWC"
    assert result.exchange == "NYSE"
    assert result.ratio == "one for two"
    assert result.parent == "Parent Corp"


@pytest.mark.parametrize(
    ("text", "label"),
    [
        ("A closed-end fund registers its shares and pays pro rata distributions.", "rejected_fund"),
        ("We are a foreign private issuer. Spin-off pro rata to holders of Parent common.", "rejected_foreign"),
        ("A holding company reorganization of the group.", "rejected_holding_reorganization"),
        ("We register our common stock to trade on the Nasdaq.", "rejected_no_distribution"),
        ("We will make a pro rata payment in kind.", "review_distribution_without_spin_wording"),
        (
            "Spin-off pro rata to holders of Parent common. An initial public offering will be followed by it.",
            "review_ipo_then_distribution",
        ),
    ],
)
def test_other_registrations_are_rejected_or_sent_to_review(text: str, label: str) -> None:
    assert classify_registration(text).label == label


def test_every_symbol_in_the_text_is_kept_because_the_parent_is_often_named_first() -> None:
    text = 'Parent trades under the ticker symbol "LB." We will list under the symbol "VSCO" and the spin-off is pro rata.'
    assert classify_registration(text).symbols == ("LB", "VSCO")


def test_a_real_spin_off_that_mentions_funds_stays_a_spin_off() -> None:
    text = "A closed-end fund holds our debt. The spin-off is a pro rata distribution to holders of Parent common."
    assert classify_registration(text).label == "spin_off"


@pytest.mark.parametrize(("text", "exchange"), [("listed on the NYSE", "NYSE"), ("listed on NASDAQ", "NASDAQ")])
def test_exchanges_are_found_in_short_and_upper_case_forms(text: str, exchange: str) -> None:
    assert classify_registration(text).exchange == exchange


def test_the_earliest_event_date_counts_only_on_a_completion_report() -> None:
    text = "Date of Report (Date of earliest event reported): April 3, 2017 Item 2.01 Completion of Disposition"
    assert distribution_day(text) is None
    assert distribution_day(text, completion_report=True) == pd.Timestamp("2017-04-03")


def test_the_distribution_day_is_read_from_the_report() -> None:
    assert distribution_day(EIGHT_K_TEXT) == pd.Timestamp("2017-04-03")
    assert distribution_day("Item 8.01. Other events on April 3, 2017.") is None


def test_the_usual_8k_wording_with_the_date_first_is_read() -> None:
    text = "On August 2, 2021, L Brands, Inc. completed the previously announced spin-off of Victoria's Secret & Co."
    assert distribution_day(text) == pd.Timestamp("2021-08-02")


def test_a_completion_sentence_wins_over_an_earlier_record_date() -> None:
    text = "The distribution was made to holders on July 22, 2021. On August 2, 2021, Parent completed the separation."
    assert distribution_day(text) == pd.Timestamp("2021-08-02")


def test_a_past_tense_distribution_sentence_is_read() -> None:
    text = "In connection with the Separation, Merck distributed (the “Distribution”) on June 2, 2021, on a pro rata basis."
    assert distribution_day(text) == pd.Timestamp("2021-06-02")


def test_the_day_an_agreement_was_signed_is_not_the_distribution_day() -> None:
    text = "Separation and Distribution On May 20, 2021, Newco and Parent entered into an agreement. It has no date yet."
    assert distribution_day(text) is None


def test_html_is_reduced_to_text_before_classification() -> None:
    html = "<p>list under the symbol &#8220;<b>ABC</b>&#8221; on the New&nbsp;York Stock Exchange</p><style>x{}</style>"
    text = html_text(html)
    assert classify_registration(text).symbol == "ABC"
    assert "<" not in text


def test_registration_documents_are_the_main_form_and_the_information_statement() -> None:
    items = [
        {"name": "0001-index.html", "size": ""},
        {"name": "0001.txt", "size": ""},
        {"name": "logo.jpg", "size": "16349"},
        {"name": "form10.htm", "size": "85220"},
        {"name": "ex10-1.htm", "size": "500"},
        {"name": "x9_ex99-1.htm", "size": "4200182"},
    ]
    assert registration_documents(items) == ["form10.htm", "x9_ex99-1.htm"]


def test_a_filing_without_a_named_exhibit_falls_back_to_its_largest_text_document() -> None:
    items = [{"name": "a.htm", "size": "10"}, {"name": "b.htm", "size": "900"}, {"name": "c.pdf", "size": "9999"}]
    assert registration_documents(items) == ["b.htm"]


def test_completion_reports_are_read_first() -> None:
    company = parse_submissions(
        submissions("1", [], [("8-K", "2017-04-01"), ("8-K", "2017-04-04"), ("8-K", "2017-04-05")], ["8.01", "2.01,9.01", "7.01"])
    )
    assert list(completion_reports(company.filings, pd.Timestamp("2017-01-01"))["filed"])[0] == pd.Timestamp("2017-04-04")


def test_a_later_spin_off_by_the_same_company_is_not_its_own_date() -> None:
    company = parse_submissions(
        submissions("1", [], [("8-K", "2016-07-05"), ("8-K", "2020-10-09")], ["5.02", "2.01"])
    )
    assert list(completion_reports(company.filings, pd.Timestamp("2016-06-01"))["filed"]) == [pd.Timestamp("2016-07-05")]


def listing() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ticker": ["ABC", "ABC", "NEWQ", "FND"],
            "exchange": ["NYSE", "NASDAQ", "PINK", "NMFQS"],
            "assetType": ["Stock", "Stock", "Stock", "Mutual Fund"],
            "startDate": ["2005-01-03", "2019-03-01", "2016-10-03", "2019-03-01"],
            "endDate": ["2012-01-03", "2022-12-30", "2021-03-16", "2022-12-30"],
        }
    )


def test_a_reused_ticker_resolves_only_to_the_row_that_fits_the_event() -> None:
    match = resolve_instrument(listing(), ("ABC",), pd.Timestamp("2019-03-04"))
    assert match is not None and match.exchange == "NASDAQ"


def test_an_old_company_with_the_same_ticker_does_not_match() -> None:
    assert resolve_instrument(listing(), ("ABC",), pd.Timestamp("2010-06-01")) is None


def test_a_renamed_company_is_found_through_its_sec_ticker() -> None:
    match = resolve_instrument(listing(), ("OLD", "NEWQ"), pd.Timestamp("2016-10-01"))
    assert match is not None and match.ticker == "NEWQ"


def test_a_bankrupt_share_is_found_under_its_q_suffix() -> None:
    match = resolve_instrument(listing(), ("NEW",), pd.Timestamp("2016-10-01"))
    assert match is not None and match.ticker == "NEWQ"


@pytest.mark.parametrize(
    "text",
    ['trade under the ticker "ABC"', 'trade under the symbol, "ABC"', "under the symbol \u201cABC.\u201d"],
)
def test_common_ways_of_writing_a_symbol_are_read(text: str) -> None:
    assert classify_registration(text).symbols == ("ABC",)


def test_funds_never_match_an_event() -> None:
    assert resolve_instrument(listing(), ("FND",), pd.Timestamp("2019-03-04")) is None


def test_tiingo_needs_a_token_before_any_request(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="TIINGO_API_TOKEN"):
        TiingoClient({}, TiingoBudget(tmp_path / "b.json"), transport=Script())


def test_the_token_stays_out_of_addresses_errors_and_the_budget(tmp_path: Path) -> None:
    transport = Script(Response(401, b""))
    client = tiingo_client(tmp_path, transport)
    with pytest.raises(TiingoAccessDenied) as error:
        client.metadata("ABC")
    assert TOKEN not in str(error.value)
    assert TOKEN not in repr(client)
    assert TOKEN not in transport.calls[0][0]
    assert transport.calls[0][1]["Authorization"] == f"Token {TOKEN}"
    assert TOKEN not in (tmp_path / "budget.json").read_text()


def test_tiingo_rate_limit_stops_without_a_retry(tmp_path: Path) -> None:
    transport = Script(Response(429, b""))
    with pytest.raises(TiingoRateLimited):
        tiingo_client(tmp_path, transport).metadata("ABC")
    assert len(transport.calls) == 1


def test_tiingo_server_errors_retry_and_then_fail(tmp_path: Path) -> None:
    transport = Script(*[Response(500, b"")] * 3)
    with pytest.raises(TiingoError):
        tiingo_client(tmp_path, transport).metadata("ABC")
    assert len(transport.calls) == 3


def test_an_unknown_ticker_is_missing_and_not_an_empty_success(tmp_path: Path) -> None:
    assert tiingo_client(tmp_path, Script(Response(404, b""))).metadata("ABC") is None


def test_hourly_budget_stops_before_the_request(tmp_path: Path) -> None:
    now = datetime(2026, 11, 4, tzinfo=UTC)
    budget = TiingoBudget(tmp_path / "b.json", clock=lambda: now)
    for _ in range(50):
        budget.spend("ABC")
    with pytest.raises(BudgetExhausted, match="hourly"):
        budget.spend("ABC")


def test_budget_survives_a_restart_and_the_hour_passing(tmp_path: Path) -> None:
    moments = [datetime(2026, 11, 4, tzinfo=UTC)]
    path = tmp_path / "b.json"
    budget = TiingoBudget(path, clock=lambda: moments[0])
    for _ in range(50):
        budget.spend("ABC")
    reopened = TiingoBudget(path, clock=lambda: moments[0])
    with pytest.raises(BudgetExhausted):
        reopened.spend("ABC")
    moments[0] += timedelta(hours=1, seconds=1)
    reopened.spend("ABC")


def test_monthly_symbol_budget_allows_known_symbols_only(tmp_path: Path) -> None:
    path = tmp_path / "b.json"
    state = {"month": "2026-11", "symbols": [str(n) for n in range(500)], "bytes": 0, "requests": []}
    path.write_text(json.dumps(state))
    budget = TiingoBudget(path, clock=lambda: datetime(2026, 11, 4, tzinfo=UTC))
    budget.spend("7")
    with pytest.raises(BudgetExhausted, match="symbol"):
        budget.spend("NEW")


def test_session_dates_ask_for_dates_only_and_stop_at_the_cutoff(tmp_path: Path) -> None:
    transport = Script(Response(200, json.dumps([{"date": "2017-04-03T00:00:00.000Z"}]).encode()))
    days = tiingo_client(tmp_path, transport).session_dates("ABC", pd.Timestamp("2017-04-03"), pd.Timestamp("2025-01-01"))
    assert days is not None and list(days) == [pd.Timestamp("2017-04-03")]
    assert "columns=date" in transport.calls[0][0]
    assert f"endDate={PRICE_CUTOFF:%Y-%m-%d}" in transport.calls[0][0]


def test_session_dates_refuse_a_response_holding_prices(tmp_path: Path) -> None:
    body = json.dumps([{"date": "2017-04-03", "close": 10.0}]).encode()
    with pytest.raises(PriceFieldsReturned) as error:
        tiingo_client(tmp_path, Script(Response(200, body))).session_dates("ABC", PRICE_CUTOFF, PRICE_CUTOFF)
    assert "10.0" not in str(error.value)


def test_prices_are_refused_for_anything_but_controls(tmp_path: Path) -> None:
    transport = Script()
    client = tiingo_client(tmp_path, transport, frozenset({"AAPL"}))
    with pytest.raises(PermissionError):
        client.control_prices("NEWC", pd.Timestamp("2017-01-01"), pd.Timestamp("2017-02-01"))
    assert transport.calls == []


def test_control_prices_stop_at_the_cutoff(tmp_path: Path) -> None:
    client = tiingo_client(tmp_path, Script(), frozenset({"AAPL"}))
    with pytest.raises(ValueError, match="last permitted"):
        client.control_prices("AAPL", pd.Timestamp("2023-01-02"), pd.Timestamp("2023-02-01"))


def control_frame(split: float = 1.0, cash: float = 0.0, adjusted: float = 10.0) -> pd.DataFrame:
    return pd.DataFrame({"close": [10.0], "adjClose": [adjusted], "splitFactor": [split], "divCash": [cash]})


def test_capabilities_recognise_splits_spin_factors_and_delisted_history() -> None:
    answers = assess_capabilities(
        {"split": control_frame(split=4.0, adjusted=2.5), "spin_parent": control_frame(cash=1.0), "delisted": control_frame()}
    )
    assert all(answers.values())


def test_capabilities_stay_unknown_when_a_control_gives_nothing() -> None:
    answers = assess_capabilities({"split": None, "spin_parent": pd.DataFrame(), "delisted": None})
    assert set(answers.values()) == {None}


def test_capabilities_report_a_spin_off_that_leaves_no_trace() -> None:
    assert assess_capabilities({"spin_parent": control_frame()})["spin_off_shown_as_factor_or_cash"] is False


def test_capability_run_writes_answers_and_no_prices(tmp_path: Path) -> None:
    (tmp_path / "config").mkdir()
    (tmp_path / "reports").mkdir()
    controls = """[control.split]\nticker = "AAPL"\nstart = "2020-08-20"\nend = "2020-09-10"\n"""
    (tmp_path / "config" / "edge_e10.toml").write_text(controls)
    body = json.dumps([{"close": 123.45, "adjClose": 30.0, "splitFactor": 4.0, "divCash": 0.0}]).encode()
    run_tiingo_capabilities(tmp_path, tmp_path / "gate", TIINGO, Script(Response(200, body)))
    written = (tmp_path / "reports" / "edge_e10_tiingo_capabilities.json").read_text()
    assert "123.45" not in written
    assert TOKEN not in written


CALENDAR = pd.bdate_range("2017-04-03", "2019-06-03")
DAY = pd.Timestamp("2017-04-03")


def covered(**changes: object) -> dict[str, object]:
    values: dict[str, object] = {
        "start": CALENDAR[0], "end": CALENDAR[-1], "sessions": CALENDAR, "calendar": CALENDAR, "day": DAY, "exit_day": None,
    }
    values.update(changes)
    return event_coverage(**values)  # type: ignore[arg-type]


def test_a_full_series_counts_as_covered() -> None:
    assert covered()["priced"] is True


def test_a_symbol_without_dates_is_not_covered() -> None:
    assert covered(start=None)["priced"] is False


def test_metadata_without_sessions_is_not_covered() -> None:
    assert covered(sessions=None)["reason"] == "no sessions delivered"


def test_a_series_with_holes_is_not_covered() -> None:
    assert covered(sessions=CALENDAR[:100])["priced"] is False


def test_a_series_from_another_company_is_not_covered() -> None:
    assert covered(start=pd.Timestamp("2010-01-04"))["reason"] == "start does not fit the event"


def test_a_delisted_share_counts_only_when_the_series_reaches_its_exit() -> None:
    assert covered(exit_day=pd.Timestamp("2019-06-03"))["exited_priced"] is True
    assert covered(exit_day=pd.Timestamp("2021-01-04"))["exited_priced"] is False


def test_a_series_continuing_over_the_counter_after_delisting_reaches_its_exit() -> None:
    assert covered(exit_day=pd.Timestamp("2018-06-01"))["exited_priced"] is True


def test_when_issued_gaps_before_the_distribution_do_not_count_as_holes() -> None:
    regular = CALENDAR[CALENDAR >= pd.Timestamp("2017-05-01")]
    sessions = CALENDAR[:3].append(regular)
    result = covered(sessions=sessions, day=pd.Timestamp("2017-05-01"))
    assert result["priced"] is True


def test_a_series_that_stops_at_the_when_issued_days_is_not_covered() -> None:
    assert covered(sessions=CALENDAR[:3], day=pd.Timestamp("2017-05-01"))["priced"] is False


def test_document_check_keeps_differences() -> None:
    row = {
        "sec_symbols": ["ABC"], "ticker": "XYZ", "vendor_start": pd.Timestamp("2018-01-02"),
        "distribution_day": pd.Timestamp("2017-04-03"),
    }
    assert len(document_check(row)) == 2


def test_when_issued_trading_before_the_distribution_is_not_a_difference() -> None:
    row = {
        "sec_symbols": ["ABC"], "ticker": "ABC", "vendor_start": pd.Timestamp("2021-05-14"),
        "distribution_day": pd.Timestamp("2021-06-02"),
    }
    assert document_check(row) == []


def test_the_document_sample_is_fixed_and_independent_of_input_order() -> None:
    events = pd.DataFrame({"cik": [str(n) for n in range(100)]})
    first = document_sample(events)
    assert len(first) == 20
    assert list(first["cik"]) == list(document_sample(events.sample(frac=1.0, random_state=1))["cik"])


def gate_frame(events: int = 200, priced: int = 190, exited: int = 40, exited_priced: int = 36) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "priced": [n < priced for n in range(events)],
            "exited": [n < exited for n in range(events)],
            "exited_priced": [n < exited_priced for n in range(events)],
        }
    )


def test_gate_passes_only_on_all_frozen_limits_and_stops() -> None:
    assert evaluate_gate(gate_frame(), 20, 18, 0).status == "passed_stop_before_returns"
    assert evaluate_gate(gate_frame(events=149, priced=149), 20, 20, 0).status == "data_blocked"
    assert evaluate_gate(gate_frame(priced=179), 20, 20, 0).status == "data_blocked"
    assert evaluate_gate(gate_frame(exited_priced=33), 20, 20, 0).status == "data_blocked"
    assert evaluate_gate(gate_frame(), 20, 17, 0).status == "data_blocked"
    assert evaluate_gate(gate_frame(), 19, 19, 0).status == "data_blocked"


def test_unresolved_cases_block_a_pass_until_they_are_read() -> None:
    assert evaluate_gate(gate_frame(), 20, 20, 1).status == "needs_review"


def test_gate_refuses_input_holding_prices() -> None:
    with pytest.raises(ValueError, match="price columns"):
        evaluate_gate(gate_frame().assign(adjClose=1.0), 20, 20, 0)


def gate_root(tmp_path: Path, companies: int) -> Path:
    (tmp_path / "reports").mkdir()
    folder = tmp_path / "data" / "raw" / "E10TI-1"
    folder.mkdir(parents=True)
    rows = ["ticker,exchange,assetType,priceCurrency,startDate,endDate"]
    rows += [f"{letter_symbol(n)},NYSE,Stock,USD,2017-04-03,2022-12-30" for n in range(companies)]
    (folder / "supported_tickers.csv").write_text("\n".join(rows) + "\n")
    return tmp_path


def budgetless(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("quant_research.edge.e10_sources.REQUESTS_PER_HOUR", 100_000)
    monkeypatch.setattr("quant_research.edge.e10_sources.REQUESTS_PER_DAY", 100_000)


def test_a_budget_stop_waits_and_then_finishes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = gate_root(tmp_path, 160)
    net = FakeNet(160)
    waits: list[float] = []

    def passes_time(seconds: float) -> None:
        waits.append(seconds)
        if seconds >= GATE_WAIT_SECONDS:
            budgetless(monkeypatch)

    result = run_e10_gate_until_done(root, "E10TI-1", {**AGENT, **TIINGO}, net, net, passes_time)
    assert result["status"] == "passed_stop_before_returns"
    assert GATE_WAIT_SECONDS in waits


def test_an_exhibit_only_amendment_falls_back_to_the_version_with_the_statement(tmp_path: Path) -> None:
    class Versions(FakeNet):
        def __call__(self, url: str, headers: Mapping[str, str]) -> Response:
            self.calls.append(url)
            if url.endswith("000000000016000002/index.json"):
                return Response(200, json.dumps({"directory": {"item": [{"name": "form10a.htm", "size": "9"}]}}).encode())
            if url.endswith("form10a.htm"):
                return Response(200, b"<p>Exhibits only</p>")
            return super().__call__(url, headers)

    net = Versions(1)
    rows = pd.DataFrame(
        {
            "form": ["10-12B", "10-12B/A"],
            "company": ["COMPANY", "COMPANY"],
            "cik": ["1000000", "1000000"],
            "filed": pd.to_datetime(["2016-11-01", "2016-12-01"]),
            "path": ["edgar/data/1000000/0000000000-16-000001.txt", "edgar/data/1000000/0000000000-16-000002.txt"],
        }
    )
    client = SecClient(AGENT, net, clock=lambda: 0.0, sleep=lambda _: None)
    assert _decide_registration(client, tmp_path, "1000000", rows)["label"] == "event"


def test_the_whole_gate_passes_on_fixtures_and_never_requests_a_price(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    budgetless(monkeypatch)
    net = FakeNet(160)
    root = gate_root(tmp_path, 160)
    result = run_e10_gate(root, "E10TI-1", {**AGENT, **TIINGO}, net, net, sleep=lambda _: None)
    assert result["status"] == "passed_stop_before_returns"
    assert result["events"] == 160
    assert result["exited"] == 32
    assert result["exited_priced_share"] == 1.0
    assert result["stopped_before_returns"] is True
    price_calls = [call for call in net.calls if "/prices" in call]
    assert price_calls and all("columns=date" in call for call in price_calls)


def test_the_gate_blocks_when_delisted_series_stop_short(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    budgetless(monkeypatch)
    net = FakeNet(160, tiingo_exit_ok=False)
    result = run_e10_gate(gate_root(tmp_path, 160), "E10TI-1", {**AGENT, **TIINGO}, net, net, sleep=lambda _: None)
    assert result["status"] == "data_blocked"
    assert result["exited_priced_share"] == 0.0


def test_too_few_events_block_the_gate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    budgetless(monkeypatch)
    net = FakeNet(40)
    result = run_e10_gate(gate_root(tmp_path, 40), "E10TI-1", {**AGENT, **TIINGO}, net, net, sleep=lambda _: None)
    assert result["status"] == "data_blocked"


def test_a_stopped_run_resumes_from_its_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = gate_root(tmp_path, 160)
    net = FakeNet(160)
    with pytest.raises(BudgetExhausted):
        run_e10_gate(root, "E10TI-1", {**AGENT, **TIINGO}, net, net, sleep=lambda _: None)
    first_round = len(net.calls)
    budgetless(monkeypatch)
    resumed = FakeNet(160)
    assert run_e10_gate(root, "E10TI-1", {**AGENT, **TIINGO}, resumed, resumed, sleep=lambda _: None)["events"] == 160
    assert first_round > 0
    assert not any("form.idx" in call for call in resumed.calls)


def test_the_gate_report_holds_no_token_or_contact(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    budgetless(monkeypatch)
    net = FakeNet(160)
    run_e10_gate(gate_root(tmp_path, 160), "E10TI-1", {**AGENT, **TIINGO}, net, net, sleep=lambda _: None)
    written = (tmp_path / "reports" / "edge_e10_gate.json").read_text()
    assert TOKEN not in written
    assert "researcher@example.org" not in written


def test_the_gate_stops_without_credentials(tmp_path: Path) -> None:
    net = FakeNet(1)
    with pytest.raises(ValueError, match="SEC_USER_AGENT"):
        run_e10_gate(gate_root(tmp_path, 1), "E10TI-1", TIINGO, net, net)
    with pytest.raises(ValueError, match="TIINGO_API_TOKEN"):
        run_e10_gate(tmp_path, "E10TI-1", AGENT, net, net)
    assert net.calls == []


def test_redaction_removes_credentials_from_any_text() -> None:
    message = f"failed with {TOKEN} for researcher@example.org at {'a' * 40}"
    cleaned = redact_credentials(message, {**AGENT, **TIINGO})
    assert TOKEN not in cleaned
    assert "researcher@example.org" not in cleaned
    assert "a" * 40 not in cleaned
    assert cleaned.count("[hidden]") == 3


def test_redaction_ignores_empty_variables() -> None:
    assert redact_credentials("plain", {"TIINGO_API_TOKEN": "", "SEC_USER_AGENT": ""}) == "plain"


def test_a_token_in_an_address_is_refused_before_the_request(tmp_path: Path) -> None:
    transport = Script()
    client = tiingo_client(tmp_path, transport)
    with pytest.raises(ValueError, match="address holds the token") as error:
        client.metadata(TOKEN)
    assert TOKEN not in str(error.value)
    assert transport.calls == []


def test_sec_errors_never_hold_the_declared_contact() -> None:
    with pytest.raises(SecAccessDenied) as error:
        sec_client(Script(Response(403, b""))).get("https://www.sec.gov/x")
    assert "researcher@example.org" not in str(error.value)


@pytest.mark.parametrize(
    "failure",
    [TimeoutError("read timed out"), urllib.error.URLError("no route"), ConnectionResetError("reset"), http.client.IncompleteRead(b"")],
)
def test_a_network_failure_reads_as_a_temporary_service_failure(
    monkeypatch: pytest.MonkeyPatch, failure: Exception
) -> None:
    def fails(*_: object, **__: object) -> None:
        raise failure

    monkeypatch.setattr("urllib.request.urlopen", fails)
    assert urllib_transport("https://www.sec.gov/x", {}).status == 503
