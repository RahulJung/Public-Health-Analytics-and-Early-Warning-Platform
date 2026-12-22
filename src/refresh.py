"""Coordinate scheduled and manual refreshes across Streamlit sessions and workers."""
import json
import logging
import time
from datetime import datetime, timedelta, timezone

from filelock import FileLock

from .config import ROOT_DIR, load_config
from .timekeeping import EASTERN, reporting_date


def run_pipeline(force_refresh):
    # Do not load the training stack for a dashboard cache hit.
    from .pipeline import run_pipeline as build_snapshot
    return build_snapshot(force_refresh=force_refresh)


def refresh_if_due(force=False):
    path = ROOT_DIR / load_config()["data"]["processed_path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    status_path = path.with_suffix(".refresh.json")
    with FileLock(str(path) + ".lock"):
        status = json.loads(status_path.read_text()) if status_path.exists() else {}
        now = datetime.now(timezone.utc)
        # Rebuild legacy snapshots whose model was fitted on pooled data.
        independent = status.get("scoring") == "per-source-v1"
        if independent and status.get("calendar") == EASTERN.key and not force and path.exists() and status.get("attempt"):
            last = datetime.fromisoformat(status["attempt"])
            if reporting_date(last) == reporting_date(now) and (
                status["ok"] or now - last < timedelta(hours=1)
            ):
                return status

        status.update(attempt=now.isoformat(), ok=False)
        try:
            result = run_pipeline(force_refresh=True)
            status["scoring"] = "per-source-v1"
            status["calendar"] = EASTERN.key
            if result.attrs["cdc_fetched"]:
                status.update(ok=True, success=datetime.now(timezone.utc).isoformat())
        except Exception:
            logging.exception("Refresh failed")
            if not independent or not path.exists():
                raise
        temporary = status_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(status))
        temporary.replace(status_path)
        return status


if __name__ == "__main__":
    while True:
        try:
            refresh_if_due()
        except Exception:
            logging.exception("No usable dataset yet")
            time.sleep(3600)
        else:
            time.sleep(300)
