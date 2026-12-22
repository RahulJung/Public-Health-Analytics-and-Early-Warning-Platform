import pandas as pd

from src import pipeline
from src.forecasting import forecast_series


def series(source, n, multiplier=1):
    return pd.DataFrame({
        "source": source, "state": "Georgia", "syndrome": "Example",
        "date": pd.date_range("2026-01-01", periods=n),
        "visit_percentage": [multiplier * (i % 8 + 1) for i in range(n)],
    })


def test_pipeline_keeps_overlapping_series_independent(monkeypatch):
    cdc = series("cdc_public", 32)
    raw = pd.concat([cdc, series("synthetic", 40, 10)], ignore_index=True)
    raw.attrs["cdc_fetched"] = True
    monkeypatch.setattr(pipeline, "load_or_fetch_data", lambda force_refresh: raw)
    monkeypatch.setattr(pipeline, "save_processed_data", lambda df: None)
    full = pipeline.run_pipeline()
    assert len(full) == len(raw)
    for source, rows in full.groupby("source"):
        isolated = pipeline.clean_syndromic_data(raw[raw.source == source])
        expected = pipeline.score_source(isolated, pipeline.load_config())
        pd.testing.assert_frame_equal(rows.reset_index(drop=True), expected.reset_index(drop=True))


def test_forecast_rejects_mixed_sources_and_short_series():
    cdc = series("cdc_public", 10)
    synthetic = series("synthetic", 30)
    forecast, details = forecast_series(pd.concat([cdc, synthetic]), "Georgia", "Example")
    assert forecast.empty and "source" in details["error"]
    synthetic["state"] = "Florida"
    forecast, details = forecast_series(pd.concat([cdc, synthetic]), "Georgia", "Example")
    assert forecast.empty and "10 observations" in details["error"]
