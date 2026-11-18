"""Public SEC event lists for E12-G3, E14-G1 and E15-G1. No prices. See docs/SHARADAR_GATES_PREREGISTRATION.md."""

import re

import numpy as np
import pandas as pd

E14_FORM = "SC 13D"
EPS_TAGS = ("EarningsPerShareDiluted", "EarningsPerShareBasic")
QUARTER_ORDER = {"Q1": 1, "Q2": 2, "Q3": 3, "FY": 4}


def accession_from_path(path: str) -> str:
    match = re.search(r"(\d{10}-\d{2}-\d{6})", path)
    if match is None:
        raise ValueError(f"no accession number in {path!r}")
    return match.group(1)


def header_url(path: str) -> str:
    """The .hdr.sgml header next to an EDGAR full-index path edgar/data/<cik>/<accession>.txt."""
    match = re.fullmatch(r"edgar/data/(\d+)/(\d{10}-\d{2}-\d{6})\.txt", path.strip())
    if match is None:
        raise ValueError(f"unexpected index path {path!r}")
    cik, accession = match.groups()
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{accession}.hdr.sgml"


def initial_13d_candidates(index: pd.DataFrame) -> pd.DataFrame:
    """Rows whose form is exactly 'SC 13D' (amendments are 'SC 13D/A'), one per accession."""
    rows = index[index["form"].str.strip() == E14_FORM].copy()
    rows["accession"] = rows["path"].map(accession_from_path)
    return rows.drop_duplicates("accession").reset_index(drop=True)


def parse_sec_header(text: str) -> dict[str, object]:
    """Acceptance time (EDGAR header, New York local time), subject CIK and filer CIKs."""
    accepted = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", text)
    form = re.search(r"<TYPE>([^\n<]+)", text)

    def block_ciks(tag: str) -> list[str]:
        ciks = []
        for block in re.findall(rf"<{tag}>(.*?)</{tag}>", text, re.S):
            ciks += [str(int(value)) for value in re.findall(r"<CIK>(\d+)", block)]
        return ciks

    subject = block_ciks("SUBJECT-COMPANY")
    return {
        "accepted": pd.Timestamp(pd.to_datetime(accepted.group(1), format="%Y%m%d%H%M%S")) if accepted else pd.NaT,
        "form": form.group(1).strip() if form else "",
        "subject_cik": subject[0] if len(subject) == 1 else "",
        "filer_ciks": ";".join(block_ciks("FILED-BY")),
    }


def e14_events(headers: pd.DataFrame, first: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    """Initial 13D with exactly one subject that is not also a filer, accepted inside the period."""
    frame = headers[(headers["form"] == E14_FORM) & (headers["subject_cik"] != "") & headers["accepted"].notna()].copy()
    self_filed = frame.apply(lambda row: row["subject_cik"] in str(row["filer_ciks"]).split(";"), axis=1) if len(frame) else pd.Series(dtype=bool)
    frame = frame[~self_filed] if len(frame) else frame
    frame = frame[(frame["accepted"] >= first) & (frame["accepted"] <= last)]
    return frame.rename(columns={"subject_cik": "cik"})[["cik", "accepted", "filer_ciks"]].reset_index(drop=True)


def first_reported_eps(submissions: pd.DataFrame, numbers: pd.DataFrame) -> pd.DataFrame:
    """EPS for each filing's own fiscal period as first reported: the earliest accepted 10-Q/10-K giving it.

    Quarterly filings need a 1-quarter value; 10-K rows keep the 4-quarter value (fiscal Q4 is derived later).
    Diluted EPS is used, basic only when diluted is absent. Rows with segments or a co-registrant are ignored."""
    subs = submissions[submissions["form"].isin(["10-Q", "10-K"])][["adsh", "cik", "form", "period", "fy", "fp", "accepted"]].copy()
    nums = numbers[numbers["tag"].isin(EPS_TAGS) & (numbers["uom"] == "USD")].copy()
    for column in ("segments", "coreg"):
        if column in nums:
            nums = nums[nums[column].fillna("").astype(str) == ""]
    merged = nums.merge(subs, on="adsh")
    merged = merged[merged["ddate"].astype(str) == merged["period"].astype(str)]
    wanted_quarters = np.where(merged["form"] == "10-K", 4, 1)
    merged = merged[merged["qtrs"].astype(int) == wanted_quarters]
    merged["preference"] = merged["tag"].map({"EarningsPerShareDiluted": 0, "EarningsPerShareBasic": 1})
    merged["accepted"] = pd.to_datetime(merged["accepted"])
    merged = merged.sort_values(["adsh", "preference"]).drop_duplicates("adsh")
    merged = merged.sort_values("accepted").drop_duplicates(["cik", "fy", "fp"])
    merged["cik"] = merged["cik"].astype(str)
    return merged[["cik", "fy", "fp", "form", "accepted", "value"]].rename(columns={"value": "eps"}).reset_index(drop=True)


def quarterly_eps(first_reported: pd.DataFrame) -> pd.DataFrame:
    """One EPS per fiscal quarter; Q4 = full year minus Q1-Q3 (all first reported), only when all three exist."""
    frame = first_reported.copy()
    frame["fy"] = pd.to_numeric(frame["fy"], errors="coerce")
    frame = frame[frame["fy"].notna() & frame["fp"].notna()].copy()  # no fiscal year or period: cannot be placed in a quarter
    frame["fy"] = frame["fy"].astype(int)
    quarters = frame[frame["fp"].isin(["Q1", "Q2", "Q3"])]
    annual = frame[frame["fp"] == "FY"]
    rows = [quarters[["cik", "fy", "fp", "accepted", "eps"]]]
    if len(annual):
        nine = quarters.groupby(["cik", "fy"]).agg(eps=("eps", "sum"), count=("eps", "size")).reset_index()
        q4 = annual.merge(nine, on=["cik", "fy"], suffixes=("", "_nine"))
        q4 = q4[q4["count"] == 3]
        q4 = q4.assign(eps=q4["eps"] - q4["eps_nine"], fp="FY")[["cik", "fy", "fp", "accepted", "eps"]]
        rows.append(q4)
    out = pd.concat(rows, ignore_index=True)
    out["order"] = out["fy"] * 4 + out["fp"].map(QUARTER_ORDER)
    return out.sort_values(["cik", "order"]).reset_index(drop=True)


def standardized_surprise(quarterly: pd.DataFrame, history: int) -> pd.DataFrame:
    """SUE = (EPS_q - EPS_q-4) / sd of the previous `history` seasonal changes; all `history` quarters must exist."""
    out = []
    for _, firm in quarterly.groupby("cik", sort=False):
        series = firm.set_index("order")
        eps = series["eps"]
        change = (eps - eps.reindex(eps.index - 4).to_numpy()).dropna()
        for order in change.index:
            previous = change.reindex(range(order - history, order))
            if previous.notna().sum() < history:
                continue
            spread = float(previous.std(ddof=1))
            if spread <= 0.0 or not np.isfinite(spread):
                continue
            row = series.loc[order]
            out.append({"cik": row["cik"], "accepted": row["accepted"], "sue": float(change[order]) / spread})
    return pd.DataFrame(out, columns=["cik", "accepted", "sue"])


def top_decile_trailing(surprises: pd.DataFrame, months: int) -> pd.DataFrame:
    """Select events whose SUE is at or above the 90th percentile of all SUEs accepted in the previous `months` calendar
    months (strictly before the event's month). Pre-data amendment: a same-month decile would use later filings."""
    frame = surprises.sort_values("accepted").copy()
    frame["month"] = pd.DatetimeIndex(frame["accepted"]).to_period("M")
    thresholds = {}
    for month in frame["month"].unique():
        window = frame[(frame["month"] < month) & (frame["month"] >= month - months)]
        thresholds[month] = float(window["sue"].quantile(0.9)) if len(window) >= 50 else np.nan
    frame["threshold"] = frame["month"].map(thresholds)
    return frame[frame["sue"] >= frame["threshold"]].drop(columns=["month"]).reset_index(drop=True)
