import json
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

from src import data_ingestion, refresh
from src.timekeeping import EASTERN, display_refresh, reporting_date
from src.data_cleaning import clean_syndromic_data
from src.synthetic_data import generate_synthetic_syndromic_data


def test_synthetic_dates_extend_without_rewriting_history():
    today = datetime.now(EASTERN).date()
    options = dict(start_date=str(today - timedelta(days=3)), states=["Georgia", "Alabama"])
    before = generate_synthetic_syndromic_data(**options, end_date=str(today - timedelta(days=1)))
    current = generate_synthetic_syndromic_data(**options)
    assert current.date.max() == str(today)
    pd.testing.assert_frame_equal(before, current.iloc[:len(before)])


def test_failed_fetch_keeps_cached_cdc_separate(tmp_path, monkeypatch):
    raw = tmp_path / "cdc.csv"
    pd.DataFrame([dict(week_end="2025-01-04", geography="Georgia",
                       percent_visits_covid=3)]).to_csv(raw, index=False)
    monkeypatch.setattr(data_ingestion, "load_config", lambda: {"data": {
        "raw_path": str(raw), "cdc_api_url": "test", "include_synthetic": True,
        "synthetic_path": str(tmp_path / "synthetic.csv")}})
    monkeypatch.setattr(data_ingestion, "generate_synthetic_syndromic_data",
                        lambda: generate_synthetic_syndromic_data(
                            start_date="2025-01-05", end_date="2025-01-06", missing_rate=0))

    def offline(*args):
        raise requests.Timeout()

    monkeypatch.setattr(data_ingestion, "fetch_cdc_data", offline)
    data = data_ingestion.load_or_fetch_data(force_refresh=True)
    assert not data.attrs["cdc_fetched"]
    dates = clean_syndromic_data(data).groupby("source").date.max()
    assert dates["cdc_public"] == pd.Timestamp("2025-01-04")
    assert dates["synthetic"] == pd.Timestamp("2025-01-06")


def test_daily_refresh_manual_override_and_retry(tmp_path, monkeypatch):
    path = tmp_path / "data.csv"
    monkeypatch.setattr(refresh, "load_config", lambda: {"data": {"processed_path": str(path)}})
    calls = []

    def pipeline(force_refresh):
        calls.append(force_refresh)
        path.touch()
        result = pd.DataFrame()
        result.attrs["cdc_fetched"] = len(calls) != 2
        return result

    monkeypatch.setattr(refresh, "run_pipeline", pipeline)
    first = refresh.refresh_if_due()
    assert refresh.refresh_if_due() == first
    failed = refresh.refresh_if_due(force=True)
    assert not failed["ok"] and failed["success"] == first["success"]
    assert refresh.refresh_if_due() == failed
    status = path.with_suffix(".refresh.json")
    failed["attempt"] = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    status.write_text(json.dumps(failed))
    recovered = refresh.refresh_if_due()
    assert recovered["ok"]
    recovered["attempt"] = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    status.write_text(json.dumps(recovered))
    assert refresh.refresh_if_due()["ok"]
    assert calls == [True] * 4


def test_eastern_clock_and_dst():
    # UTC midnight is still the previous evening in New York.
    assert display_refresh("2026-12-22T00:16:13+00:00") == "2026-12-21 19:16 EST"
    assert display_refresh("2026-07-22T00:16:13+00:00") == "2026-07-21 20:16 EDT"
    assert display_refresh("2026-11-01T05:30:00+00:00").endswith("01:30 EDT")
    assert display_refresh("2026-11-01T06:30:00+00:00").endswith("01:30 EST")
    assert str(reporting_date(datetime.fromisoformat("2026-12-22T04:59:00+00:00"))) == "2026-12-21"


def test_refresh_rolls_over_at_eastern_midnight(tmp_path, monkeypatch):
    path = tmp_path / "daily.csv"
    monkeypatch.setattr(refresh, "load_config", lambda: {"data": {"processed_path": str(path)}})
    calls = []

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromisoformat(cls.current).astimezone(tz)

    def pipeline(force_refresh):
        calls.append(Clock.current)
        path.touch()
        result = pd.DataFrame()
        result.attrs["cdc_fetched"] = True
        return result

    monkeypatch.setattr(refresh, "datetime", Clock)
    monkeypatch.setattr(refresh, "run_pipeline", pipeline)
    for day, midnight in [("2026-07-22", 4), ("2026-12-22", 5)]:
        calls.clear()
        for hour in (0, midnight - 1, midnight, midnight + 1):
            Clock.current = f"{day}T{hour:02}:00:00+00:00"
            assert refresh.refresh_if_due()["attempt"].endswith("+00:00")
        assert calls == [f"{day}T00:00:00+00:00", f"{day}T{midnight:02}:00:00+00:00"]
