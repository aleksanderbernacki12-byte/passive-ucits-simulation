import pandas as pd

from quant_research.edge.e17_d3 import (
    agreement_disclosure,
    background_events,
    background_section,
    clopper_pearson_upper,
    consideration,
    dateline,
    deal_structure,
    executable_after_date,
    executed_date,
    max_errors_for,
    proposal_terms,
    qualifies,
)

NY = "America/New_York"
SIGNED = "ACME, Inc. today announced that it has entered into a definitive merger agreement under which Parent will acquire Acme for $12.50 per share in cash."
PROPOSAL = (
    "ACME Announces Receipt of Non-Binding Going Private Proposal. HARBIN, China, May 8, 2020 /PRNewswire/ -- the Board has received a preliminary and non-binding proposal "
    "to acquire all outstanding shares for US$1.10 per share in cash. We would promptly enter into discussions regarding a merger agreement and enter into a definitive agreement."
)


def test_a_signed_agreement_qualifies_and_a_proposal_does_not() -> None:
    assert qualifies(SIGNED)
    assert not qualifies(PROPOSAL)
    assert not qualifies("Parent will enter into a merger agreement to acquire Acme for $12.50 per share in cash.")
    assert qualifies("Pursuant to the Agreement and Plan of Merger, dated as of June 19, 2007, holders will receive $1.65 per share in cash.")


def test_proposal_terms_record_price_and_binding() -> None:
    terms = proposal_terms(PROPOSAL, "8-K")
    assert terms == {"price": 1.1, "binding": False}
    assert proposal_terms(SIGNED, "8-K") is None
    hostile = proposal_terms("Bidder has commenced a tender offer to acquire all outstanding shares of Acme at $9.00 per share in cash.", "SC TO-T")
    assert hostile == {"price": 9.0, "binding": True}


def test_consideration_classes() -> None:
    assert consideration(SIGNED) == {"price": 12.5, "price_high": 12.5, "class": "fixed"}
    hutchinson = "entered into a definitive merger agreement for base consideration of US$3.62 per share, plus additional consideration of up to US$0.38 per share, depending on the level of cash."
    assert consideration(hutchinson)["class"] == "contingent"
    cbeyond = "have entered into a definitive agreement. Cbeyond stockholders will receive between $9.97 and $10.00 per share in cash."
    narrow = consideration(cbeyond)
    assert narrow["class"] == "bounded_range" and narrow["price"] == 9.97 and narrow["price_high"] == 10.0
    assert consideration("entered into a merger agreement. Holders receive between $9.00 and $10.00 per share in cash.")["class"] == "range_wide"
    assert consideration("entered into a merger agreement: $5.00 per share in cash and 0.5 shares of Parent common stock.")["class"] == "mixed_or_election"
    assert consideration("entered into a merger agreement: $5.00 per share in cash plus one contingent value right.")["class"] == "contingent"
    assert consideration("entered into a merger agreement: $5.00 per share in cash, of which $0.20 will be placed in escrow.")["class"] == "escrow_or_holdback"
    assert consideration("entered into a merger agreement: $5.00 per share in cash, subject to adjustment based on closing net working capital.")["class"] == "economic_adjustment"
    assert consideration("entered into a merger agreement with Parent.")["class"] == "price_unparsed"


def test_dates_dateline_and_execution() -> None:
    assert dateline(PROPOSAL) == pd.Timestamp("2020-05-08")
    assert dateline("FREMONT, Calif. & WOODLAND HILLS, Calif., Jun 20, 2007 – Oplink Communications") == pd.Timestamp("2007-06-20")
    assert dateline("The meeting on June 3, 2007 was adjourned.") is None
    assert executed_date("the Agreement and Plan of Merger, dated as of June 19, 2007, by and among") == pd.Timestamp("2007-06-19")
    assert executed_date("On May 20, 2007, Pioneer entered into an Agreement and Plan of Merger with Olin") == pd.Timestamp("2007-05-20")


def test_background_events_and_section() -> None:
    proxy = "TABLE OF CONTENTS Background of the Merger 12 ... Background of the Merger On November 16, 2018, EMCC filed a Schedule 13D and issued a press release announcing the going-private proposal. On May 8, 2019, the parties executed the merger agreement. On May 9, 2019, before the opening of trading, the parties issued a joint press release announcing the merger agreement."
    section = background_section(proxy)
    assert section.startswith("On November 16")
    kinds = [(event["date"], event["kind"], event["session"]) for event in background_events(section)]
    assert kinds == [("2018-11-16", "public_proposal", "unknown"), ("2019-05-08", "executed", "unknown"), ("2019-05-09", "agreement_release", "before_open")]


def test_executable_open_rules() -> None:
    assert executable_after_date(pd.Timestamp("2019-05-09"), "before_open") == pd.Timestamp("2019-05-09 09:30", tz=NY)
    assert executable_after_date(pd.Timestamp("2019-05-09"), "unknown") == pd.Timestamp("2019-05-10 09:30", tz=NY)
    assert executable_after_date(pd.Timestamp("2019-05-11"), "before_open") == pd.Timestamp("2019-05-13 09:30", tz=NY)


def test_disclosure_prefers_the_earliest_verified_release() -> None:
    sec_only = agreement_disclosure(pd.Timestamp("2020-06-15 07:45:22", tz=NY), SIGNED, [], None)
    assert sec_only["status"] == "resolved" and sec_only["disclosure_source"] == "sec_acceptance" and sec_only["executable_open"] == str(pd.Timestamp("2020-06-15 09:30", tz=NY))
    earlier = "PARIS, May 4, 2015 -- Acme has entered into a definitive merger agreement for $12.50 per share in cash."
    dated = agreement_disclosure(pd.Timestamp("2015-05-06 17:00", tz=NY), earlier, [], None)
    assert dated["disclosure_source"] == "dateline" and dated["precision"] == "date_only" and dated["executable_open"] == str(pd.Timestamp("2015-05-05 09:30", tz=NY))
    events = [{"date": "2015-05-04", "kind": "agreement_release", "session": "before_open", "text": ""}]
    session = agreement_disclosure(pd.Timestamp("2015-05-06 17:00", tz=NY), SIGNED, events, None)
    assert session["disclosure_source"] == "background" and session["executable_open"] == str(pd.Timestamp("2015-05-04 09:30", tz=NY))
    contradiction = agreement_disclosure(pd.Timestamp("2015-05-06 17:00", tz=NY), SIGNED, [], pd.Timestamp("2015-05-08"))
    assert contradiction["status"] == "unresolved" and contradiction["reason"] == "executed_after_disclosure"


def test_a_release_before_execution_is_not_taken_as_the_disclosure() -> None:
    events = [{"date": "2015-04-01", "kind": "agreement_release", "session": "unknown", "text": ""}]
    out = agreement_disclosure(pd.Timestamp("2015-05-06 17:00", tz=NY), SIGNED, events, pd.Timestamp("2015-05-05"))
    assert out["disclosure_source"] == "sec_acceptance"


def test_structure_from_forms_not_from_text() -> None:
    merger = deal_structure(["DEFA14A", "PREM14A", "DEFM14A", "8-K"], "the tender offer rules do not apply; special meeting of stockholders", "")
    assert merger["structure"] == "statutory_merger" and not merger["tender"] and merger["holder_action"] == "none_cash_out_by_merger"
    tender = deal_structure(["SC TO-C", "SC TO-T", "SC 14D9"], "Parent will commence a tender offer", "the merger will be effected under Section 251(h)")
    assert tender["structure"] == "two_step_tender" and tender["announced_structure"] == "tender" and tender["holder_action"] == "tender_optional_back_end_cash_out"
    assert deal_structure(["SC TO-T"], "", "")["holder_action"] == "tender_needed_back_end_unconfirmed"
    assert deal_structure(["8-K"], "a tender offer", "")["structure"] == "unknown"


def test_clopper_pearson_and_allowed_errors() -> None:
    assert abs(clopper_pearson_upper(0, 100) - 0.0295) < 0.0005
    assert abs(clopper_pearson_upper(1, 100) - 0.0466) < 0.0005
    assert abs(clopper_pearson_upper(3, 100) - 0.0757) < 0.0005
    assert max_errors_for(100, 0.05) == 1 and max_errors_for(100, 0.08) == 3 and max_errors_for(59, 0.05) == 0 and max_errors_for(50, 0.05) == -1


def test_a_financing_agreement_and_par_values_are_not_the_deal() -> None:
    notes = "Item 1.01 Pioneer entered into a Purchase Agreement dated March 20, 2007 with CIBC to sell notes, convertible at an initial conversion price of approximately $35.31 per share."
    assert not qualifies(notes)
    from quant_research.edge.e17_d3 import deal_price

    tender = "each share of common stock, par value $0.01 per share, for $14.00 per share, net to the seller in cash. Parent has entered into a merger agreement to acquire the Company."
    assert deal_price(tender) == 14.0 and qualifies(tender)
    hutchinson = "has entered into a definitive merger agreement to acquire HTI, par value $0.01 per share, for base consideration of US$3.62 per share, plus additional consideration of up to US$0.38 per share."
    assert consideration(hutchinson)["class"] == "contingent" and consideration(hutchinson)["price"] == 3.62


def test_reached_or_announced_definitive_agreement_and_exhibit_release_dates() -> None:
    assert qualifies("OLIN TO ACQUIRE PIONEER. Olin and Pioneer announced today that they have reached a definitive agreement under which Olin will acquire Pioneer for $35.00 in cash for each outstanding share.")
    assert qualifies("Acme today announced a definitive merger agreement under which Parent will acquire Acme for $8.00 per share in cash.")
    assert qualifies("Acme has agreed to be acquired by Parent for $8.00 per share in cash.")
    assert not qualifies("Acme has agreed in principle to be acquired by Parent for $8.00 per share in cash.")
    filing = "Item 1.01 entered into an Agreement and Plan of Merger to be acquired for $2.50 in cash for each share. Exhibit 99.1 Press Release issued by the Registrant on February 3, 2011 announcing the Merger."
    out = agreement_disclosure(pd.Timestamp("2011-02-09 16:31", tz=NY), filing, [], None)
    assert out["disclosure_source"] == "exhibit_description" and out["executable_open"] == str(pd.Timestamp("2011-02-04 09:30", tz=NY))


def test_defined_merger_consideration_wins_over_other_amounts() -> None:
    from quant_research.edge.e17_d3 import deal_price

    cifc = "entered into a definitive merger agreement. Shareholders will receive $11.46 in cash per share, of which $11.36 is the merger consideration. Each share will be converted into the right to receive $11.36 in cash (the “ Merger Consideration ”), without interest."
    assert deal_price(cifc) == 11.36
    condor = "holders of 6.25% Series E Preferred Stock would receive US$10.00 per share. Each share converts into an amount in cash equal to $11.10 (the “Company Merger Consideration”)."
    assert deal_price(condor) == 11.1
    cafepress = "shares of the Company's common stock, $0.0001 par value, at a price of $1.48 per share in cash, without interest. Parent has entered into a merger agreement to acquire the Company."
    assert deal_price(cafepress) == 1.48
    assert deal_price("Shareholders to Receive up to US$4.00 in Cash per Share: base consideration of US$3.62 per share") == 3.62


def test_rate_amounts_and_defined_additional_consideration() -> None:
    from quant_research.edge.e17_d3 import deal_price

    main = "Item 1.01 entered into a merger agreement to acquire HTI. Each share is converted into the right to receive: • $3.62 in cash, without interest, plus • up to $0.38 in cash (the “Additional Consideration”). The Additional Consideration will equal approximately $0.01 per share for each $0.5 million of net cash."
    assert deal_price("The amount will equal approximately US$0.01 per share for each US$500,000 of net cash. Base consideration of US$3.62 per share.") == 3.62
    assert consideration(main)["class"] == "contingent" and consideration(main)["price"] == 3.62


def _row(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {"event_id": "1|2014-02-01", "d2_in_b": True, "timing_status": "resolved", "executable_open": str(pd.Timestamp("2014-02-20 09:30", tz=NY)), "consideration": {"class": "fixed", "price": 12.5}, "structure": "statutory_merger", "tender": False}
    return base | overrides


def _answer(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "case": 1, "deal_found": True, "definitive_agreement_executed": True, "agreement_executed_date": "2014-02-18", "agreement_first_public_date": "2014-02-19",
        "agreement_first_public_session": "after_close", "first_sec_filing_with_agreement": {"accession": "x", "acceptance_time": "2014-02-19 17:05:00-05:00"},
        "earliest_public_proposal": None, "consideration_type": "fixed", "cash_price_low": 12.5, "cash_price_high": 12.5, "structure": "statutory_merger",
        "back_end_merger_for_untendered_shares": "unknown", "exclusion_reason": "none", "listed_exchange": "Nasdaq", "confidence": "high", "notes": "",
    }
    return base | overrides


def test_compare_agreeing_case_and_each_error_type() -> None:
    from quant_research.edge.e17_d3 import compare_d3_case

    ok = compare_d3_case(_answer(), _row(), "tradable")
    assert ok["checks"] == {"eligibility": "agree", "timing": "agree", "consideration": "agree", "tender": "agree"}
    early = compare_d3_case(_answer(agreement_first_public_date="2014-02-20", first_sec_filing_with_agreement={"acceptance_time": "2014-02-20 17:00:00-05:00"}), _row(), "tradable")
    assert early["timing_error"] == "early" and early["checks"]["timing"] == "disagree"
    late = compare_d3_case(_answer(agreement_first_public_date="2014-02-14", first_sec_filing_with_agreement={}), _row(), "tradable")
    assert late["timing_error"] == "late" and late["sessions_late"] == 2  # 2014-02-17 was a NYSE holiday
    one_day = compare_d3_case(_answer(agreement_first_public_date="2014-02-19", agreement_first_public_session="before_open", first_sec_filing_with_agreement={}), _row(), "tradable")
    assert one_day["checks"]["timing"] == "agree" and one_day["sessions_late"] == 1
    missed = compare_d3_case(_answer(), _row(timing_status="unresolved"), "unresolved_timing")
    assert missed["timing_error"] == "missed_agreement"
    none = compare_d3_case(_answer(definitive_agreement_executed=False, exclusion_reason="no_definitive_agreement"), _row(), "tradable")
    assert none["timing_error"] == "timed_without_agreement" and none["checks"]["eligibility"] == "disagree"
    price = compare_d3_case(_answer(cash_price_low=12.0, cash_price_high=12.0), _row(), "tradable")
    assert price["checks"]["consideration"] == "disagree"
    contingent = compare_d3_case(_answer(consideration_type="base_plus_contingent"), _row(), "tradable")
    assert contingent["contingent_misclassified"] and contingent["checks"]["consideration"] == "disagree" and contingent["checks"]["eligibility"] == "disagree"
    tender = compare_d3_case(_answer(structure="two_step_tender"), _row(), "tradable")
    assert tender["checks"]["tender"] == "disagree"
    missing = compare_d3_case(None, _row(), "tradable")
    assert missing["answer_missing"] and set(missing["checks"].values()) == {"missing"}


def test_reviewer_keeps_through_frozen_rules() -> None:
    from quant_research.edge.e17_d3 import reviewer_keeps

    assert reviewer_keeps(_answer())
    assert reviewer_keeps(_answer(consideration_type="narrow_range", cash_price_low=9.97, cash_price_high=10.0))
    assert not reviewer_keeps(_answer(consideration_type="narrow_range", cash_price_low=9.0, cash_price_high=10.0))
    assert not reviewer_keeps(_answer(listed_exchange="OTC/pink sheets"))
    assert not reviewer_keeps(_answer(definitive_agreement_executed="unknown"))


def _cases(errors: dict[str, int], n: int = 100) -> list[dict[str, object]]:
    from quant_research.edge.e17_d3 import compare_d3_case

    out: list[dict[str, object]] = []
    for number in range(n):
        answer = _answer()
        if number < errors.get("late", 0):
            answer = _answer(agreement_first_public_date="2014-02-10", first_sec_filing_with_agreement={})
        out.append({"case": number, "stratum": "universe"} | compare_d3_case(answer, _row(event_id=f"{number}|x"), "tradable"))
    for number in range(20):
        out.append({"case": 100 + number, "stratum": "excluded"} | compare_d3_case(_answer(exclusion_reason="spac"), _row(event_id=f"e{number}|x", d2_in_b=False), "excluded_d2"))
    return out


def test_criteria_and_decision_rule() -> None:
    import tomllib
    from pathlib import Path

    from quant_research.edge.e17_d3 import d3_criteria, d3_decision

    frozen = tomllib.loads(Path("config/edge_e17_d3.toml").read_text())
    clean = d3_criteria(_cases({}), {}, frozen, 0.02, 0.024, 18)
    assert all(item["passed"] for item in clean.values()) and d3_decision(clean, None) == "GO TO PRICE-DATA REVIEW"
    one = d3_criteria(_cases({"late": 1}), {}, frozen, 0.02, 0.024, 18)
    assert one["T2_timing_errors"]["passed"] and one["T2_timing_errors"]["count"] == 1
    two = d3_criteria(_cases({"late": 2}), {}, frozen, 0.02, 0.024, 18)
    assert not two["T2_timing_errors"]["passed"] and d3_decision(two, None) == "NO-GO" and d3_decision(two, "named obstacle") == "DATA-BLOCKED"
    settled = d3_criteria(_cases({"late": 2}), {"0|x": {"timing": "d3"}, "1|x": {"timing": "d3"}}, frozen, 0.02, 0.024, 18)
    assert settled["T2_timing_errors"]["passed"]
    weak = d3_criteria(_cases({}), {}, frozen, 0.02, 0.035, 18)
    assert d3_decision(weak, "anything") == "NO-GO"


def test_sample_skips_read_deals_and_hides_strata() -> None:
    from quant_research.research_edge_e17_d3 import draw_sample

    rows = [{"event_id": f"{n}|x", "d2_in_b": n % 5 != 0, "timing_status": "resolved", "consideration": {"class": "fixed"}} for n in range(300)]
    read = {"1|x", "2|x"}
    key = draw_sample(rows, read, "seed", 100, 20)
    ids = [entry["event_id"] for entry in key]
    assert len(key) == 120 and not set(ids) & read and len(set(ids)) == 120
    assert sum(entry["stratum"] == "excluded" for entry in key) == 20
    assert draw_sample(rows, read, "seed", 100, 20) == key and [entry["case"] for entry in key] == list(range(1, 121))
