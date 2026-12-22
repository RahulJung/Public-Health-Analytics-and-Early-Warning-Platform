# Release notes

## 1.2.0 · December 21, 2026 · Eastern Time

### Three views for emergency department analytics

- **CDC ED Surveillance** shows weekly public visit percentages for COVID-19, influenza and RSV. The extraction limit increases from 50,000 to 100,000 raw rows, ordered newest first.
- **Synthetic ED Simulation** generates daily observations for eight additional syndromes through the current Eastern date.
- **Comparative Analysis** aligns the two sources over their shared dates and optionally a shared region. Each panel shows coverage, weekly flag rates and counts by syndrome.

The pipeline computes features, fits Isolation Forest and tracks risk history separately for each source. Forecasts require 20 distinct observation dates for the selected region and syndrome. A shorter history produces a warning. A model fallback keeps the same series.

### Dashboard and documentation

- Overview shows all-source totals and a source-specific snapshot. The sidebar shows controls relevant to the selected section.
- Signals offers latest results or full history, filters, sorting, paging and CSV export of all matches. The interpretation guide explains baseline, direction and flag status.
- Navigation uses lighter selected states and higher-contrast filters. The dashboard defaults to a light theme.
- Methods includes a [source architecture diagram](docs/whitepaper_assets/source_architecture.png). Whitepaper retains its continuous sections and includes the [nine-page PDF](docs/Public_Health_Analytics_Modernization_White_Paper.pdf) with six regenerated charts. The PDF reflects the December 21 extract. Daily refreshes update dashboard data independently.
- The [README](README.md) includes a [current Overview screenshot](docs/screenshots/overview-v1.2.0.png).

### Refresh and deployment

The dashboard and background worker check every five minutes. A shared lock and status file coordinate one scheduled refresh per Eastern calendar day. A failed refresh normally retries hourly. A manual refresh bypasses the daily guard. The dashboard distinguishes the two observation dates from the last successful refresh time and warns when CDC data is more than 14 days old.

The calendar follows America/New_York, including daylight saving changes. Internal timestamps remain in UTC. CDC week-ending dates remain as published.

For upgrades, rebuild both services and keep their shared data volume. A cache from the previous calendar or pooled model triggers a rebuild. See the [EC2 guide](EC2.md) for deployment and checks.

### Interpretation and testing

The default seven-observation baseline includes the current value. That bounds the absolute Z-score below the 2.5 flag threshold and limits risk scores to 80.9, below Critical. The current flags therefore come from Isolation Forest. The reported rates describe model behavior and do not establish outbreak detection accuracy.

Tests cover separate scoring, forecast selection, refresh retries, Eastern midnight, daylight saving time and synthetic history stability. Run them with `python -m pytest -q`.
