from pathlib import Path
import pandas as pd
import requests
from .config import ROOT_DIR, load_config
from .synthetic_data import generate_synthetic_syndromic_data, save_synthetic_syndromic_data


def fetch_cdc_data(api_url: str, max_records: int = 50000, app_token: str = "") -> pd.DataFrame:
    """Fetch public CDC NSSP ED trajectory records from the Socrata API."""
    #     # 1. Add optional Socrata app token when configured.
    # 2. Page through the API until max_records is reached or no more rows are returned.
    # 3. Return all records as a dataframe for cleaning.
    headers = {}
    if app_token:
        headers["X-App-Token"] = app_token

    records = []
    limit = 50000
    offset = 0

    while len(records) < max_records:
        params = {"$limit": min(limit, max_records - len(records)), "$offset": offset, "$order": "week_end DESC, :id ASC"}
        response = requests.get(api_url, params=params, headers=headers, timeout=60)
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        records.extend(batch)
        offset += len(batch)
        if len(batch) < limit:
            break

    return pd.DataFrame(records)


def load_or_fetch_data(force_refresh: bool = False) -> pd.DataFrame:
    cfg = load_config()["data"]
    raw_path = ROOT_DIR / cfg["raw_path"]
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    fresh = False
    source = "cdc_public"
    if force_refresh or not raw_path.exists():
        try:
            df = fetch_cdc_data(cfg["cdc_api_url"], int(cfg.get("max_records", 50000)),
                                cfg.get("app_token", ""))
            from .data_cleaning import clean_syndromic_data
            if clean_syndromic_data(df).empty:
                raise ValueError("No usable CDC observations.")
            temporary = raw_path.with_suffix(".tmp")
            df.to_csv(temporary, index=False)
            temporary.replace(raw_path)
            fresh = True
        except (requests.RequestException, ValueError):
            sample = ROOT_DIR / "data/raw/sample_syndromic_data.csv"
            if raw_path.exists():
                df = pd.read_csv(raw_path, low_memory=False)
            elif sample.exists():
                df = pd.read_csv(sample)
                source = "sample"
            else:
                raise
    else:
        df = pd.read_csv(raw_path, low_memory=False)

    df["source"] = source
    if cfg.get("include_synthetic", False):
        synthetic_path = ROOT_DIR / cfg.get("synthetic_path", "data/raw/synthetic_syndromic_surveillance.csv")
        synthetic = generate_synthetic_syndromic_data()
        save_synthetic_syndromic_data(synthetic, synthetic_path)
        df = pd.concat([df, synthetic], ignore_index=True, sort=False)
    df.attrs["cdc_fetched"] = fresh
    return df


if __name__ == "__main__":
    # Run a direct ingestion smoke test and print sample rows/shape.
    data = load_or_fetch_data(force_refresh=True)
    print(data.head())
    print(data.shape)
