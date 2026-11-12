import json
from pathlib import Path
from typing import Any

from quant_research.edge.e17_blind import apply_resolution, compare_case, file_digest, reviewer_eligible, run_blind_compare, summarise

NY = "America/New_York"


def answer(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "case": 1, "deal_found": True, "buyer": "Parent", "deal_type": "merger_under_agreement", "signed_agreement_at_first_announcement": True,
        "cash_price_at_first_announcement": 12.5, "all_cash_fixed_price": True, "listed_exchange": "Nasdaq", "first_public_date": "2014-02-19",
        "first_public_source": "press release", "first_public_time_note": "before open", "first_sec_filing_with_price": "0001193125-14-000001 accepted 2014-02-19 07:05",
        "outcome": "completed_as_agreed", "outcome_date": "2014-05-01", "outcome_source": "8-K", "amendments": [], "confidence": "high", "notes": "", "final_price": None,
    }
    return base | overrides


def row(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {"event_id": "1|2014-02-01", "d1_outcome": "completed", "in_b": True, "rule_exclusion": None, "hand_exclusion": None, "category": "completed_as_agreed", "decision_time": "2014-02-19 07:05:00-05:00"}
    return base | overrides


def test_reviewer_facts_pass_through_the_frozen_rules() -> None:
    assert reviewer_eligible(answer())
    assert not reviewer_eligible(answer(deal_type="tender_without_agreement"))
    assert not reviewer_eligible(answer(all_cash_fixed_price=False))
    assert not reviewer_eligible(answer(listed_exchange="OTC / pink sheets"))
    assert not reviewer_eligible(answer(deal_found=False))
    assert reviewer_eligible(answer(deal_type="tender_under_agreement", listed_exchange="unknown"))


def test_full_agreement_case() -> None:
    out = compare_case(answer(), row(), 12.5, "0001193125-14-000001")
    assert out["agree"] == {"eligibility": True, "outcome": True, "price": True, "first_public": True, "first_filing": True}
    assert out["sessions_after_first_public"] == 0 and not out["false_completion_claim"]


def test_outcome_and_price_are_compared_only_when_both_sides_keep_the_deal() -> None:
    out = compare_case(answer(deal_type="company_is_buyer", deal_found=True), row(), 12.5, "x")
    assert out["agree"]["eligibility"] is False and out["agree"]["outcome"] is None and out["agree"]["price"] is None
    out = compare_case(answer(), row(in_b=False, hand_exclusion="spac", category="unknown"), 12.5, "x")
    assert out["agree"]["eligibility"] is False and out["agree"]["outcome"] is None


def test_a_reviewer_termination_against_a_b_completion_is_a_false_completion_claim() -> None:
    out = compare_case(answer(outcome="terminated"), row(), 12.5, "0001193125-14-000001")
    assert out["false_completion_claim"] and out["agree"]["outcome"] is False
    out = compare_case(answer(outcome="pending_at_2022_end"), row(category="pending_at_censor"), 12.5, "0001193125-14-000001")
    assert out["agree"]["outcome"] is True


def test_timing_fields() -> None:
    late = compare_case(answer(first_public_date="2014-02-10"), row(), 12.5, "0001193125-14-000001")
    assert late["sessions_after_first_public"] == 6 and late["agree"]["first_public"] is False
    before = compare_case(answer(first_public_date="2014-02-20"), row(), 12.5, "0001193125-14-000001")
    assert before["decision_before_first_public"] and before["agree"]["first_public"] is False
    unknown = compare_case(answer(first_public_date="unknown"), row(), 12.5, "0001193125-14-000001")
    assert unknown["agree"]["first_public"] is None


def test_resolution_counts_only_settled_disagreements_as_errors() -> None:
    cases = [
        {"event_id": "a", "agree": {"eligibility": True, "outcome": False, "price": None, "first_public": True, "first_filing": True}},
        {"event_id": "b", "agree": {"eligibility": False, "outcome": None, "price": None, "first_public": None, "first_filing": None}},
    ]
    settled = apply_resolution(cases, {"a": {"outcome": "reviewer"}})
    assert settled["d2_errors"] == {"outcome": 1} and settled["unsettled"] == {"eligibility": 1}
    settled = apply_resolution(cases, {"a": {"outcome": "d2"}, "b": {"eligibility": "d2"}})
    assert settled["d2_errors"] == {} and settled["unsettled"] == {}


def test_summary_criteria() -> None:
    rules = {"outcome_errors_max": 2, "eligibility_errors_max": 3}
    good = [{"case": 1} | compare_case(answer(), row(), 12.5, "0001193125-14-000001")]
    summary = summarise(good, {}, rules)
    assert summary["K2_false_completions"]["passed"] and summary["K3_accuracy"]["passed"] and summary["K4_timing"]["passed"]
    bad = [{"case": 1} | compare_case(answer(outcome="terminated", first_public_date="2014-02-10"), row(), 12.5, "0001193125-14-000001")]
    summary = summarise(bad, {}, rules)
    assert not summary["K2_false_completions"]["passed"] and not summary["K3_accuracy"]["passed"] and not summary["K4_timing"]["passed"]
    assert summary["K3_accuracy"]["unsettled"] == {"outcome": 1, "first_public": 1}
    summary = summarise(bad, {"1|2014-02-01": {"outcome": "d2", "first_public": "d2"}}, rules)
    assert summary["K2_false_completions"]["passed"] and summary["K3_accuracy"]["passed"] and summary["K4_timing"]["passed"]
    summary = summarise(bad, {"1|2014-02-01": {"outcome": "reviewer", "first_public": "reviewer"}}, rules)
    assert summary["K2_false_completions"]["confirmed"] == ["1|2014-02-01"] and not summary["K4_timing"]["passed"]


def test_run_records_digests_copies_answers_and_lists_missing_cases(tmp_path: Path) -> None:
    (tmp_path / "reports").mkdir()
    answers = tmp_path / "answers"
    answers.mkdir()
    (answers / "case_01.json").write_text(json.dumps(answer()))
    key = [{"case": 1, "event_id": "1|2014-02-01"}, {"case": 2, "event_id": "2|2014-02-01"}]
    universe = {"1|2014-02-01": row(), "2|2014-02-01": row(event_id="2|2014-02-01")}
    payload = run_blind_compare(tmp_path, answers, key, universe, {"1|2014-02-01": 12.5, "2|2014-02-01": 1.0}, {"1|2014-02-01": "0001193125-14-000001", "2|2014-02-01": "y"}, tmp_path / "none.toml", tmp_path / "copy")
    assert payload["digests"] == {"case_01.json": file_digest(answers / "case_01.json")}
    assert payload["missing_cases"] == [2] and (tmp_path / "copy" / "case_01.json").exists()
    assert json.loads((tmp_path / "reports" / "e17_d2_blind_review.json").read_text())["summary"]["cases"] == 1
