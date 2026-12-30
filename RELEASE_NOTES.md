# Release notes

## 1.2.0 · December 21, 2026 · Eastern Time

**[Download the v1.2.0 source ZIP](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/archive/refs/tags/v1.2.0.zip)** · [Compare all changes since v1.1.0](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/compare/v1.1.0...v1.2.0)

### December 30 update · Dashboard name and local setup

The v1.2.0 source ZIP and [live dashboard](http://18.222.197.233:8083/) use **Public Health Analytics and Early Warning Platform**. The update changes the dashboard title, documentation and screenshots. The analytics and forecasting code is unchanged.

If you downloaded the ZIP before this update, download it again and extract it to a new folder. Follow the [installation guide](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/blob/v1.2.0/docs/Early-Warning-v1.2.0-Local-Guide.docx) and [reviewer guide](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/blob/v1.2.0/docs/Public_Health_Platforms_Reviewer_Guide.docx). The [original December 21 source](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/archive/f8008f87f74f5078169ae5921657ca6592378b39.zip) remains available for reproducibility.

### Three views for emergency department analytics

- **CDC ED Surveillance** shows weekly public visit percentages for COVID-19, influenza and RSV. The extraction limit increases from 50,000 to 100,000 raw rows, ordered newest first.
- **Synthetic ED Simulation** generates daily observations for eight additional syndromes through the current Eastern date.
- **Comparative Analysis** aligns the two sources over their shared dates and optionally a shared region. Each panel shows coverage, weekly flag rates and counts by syndrome.

The pipeline computes features, fits Isolation Forest and tracks risk history separately for each source. Forecasts require 20 distinct observation dates for the selected region and syndrome. A shorter history produces a warning. A model fallback keeps the same series.

### Data integrity and reporting

- CDC requests use a stable secondary sort for pagination. The pipeline validates incoming records before replacing the raw cache and writes processed output through a temporary file. When a CDC request fails, the dashboard can reuse cached records or distinguish a bundled sample by its source.
- Synthetic generation preserves earlier observations when extending the date range. Generated visit dates, including the default for synthetic HL7 messages, follow Eastern Time.
- The December 21 local extract contains 4,953 scored CDC observations through December 12 and 208,120 synthetic observations through December 21. These counts describe region, syndrome and date combinations, not individual visits.
- The question assistant includes the source in its context. Comparison charts align weekly summaries through Saturday. Date filters preserve the original scores.

### Dashboard and documentation

- Overview shows all-source totals and a source-specific snapshot. The sidebar shows controls relevant to the selected section.
- Signals offers latest results or full history, filters, sorting, paging and CSV export of all matches. The interpretation guide explains baseline, direction and flag status.
- Navigation uses lighter selected states and higher-contrast filters. The dashboard defaults to a light theme.
- Methods includes a [source architecture diagram](docs/whitepaper_assets/source_architecture.png). Whitepaper retains its continuous sections and includes the [nine-page PDF](docs/Public_Health_Analytics_Modernization_White_Paper.pdf) with six regenerated charts. The PDF reflects the December 21 extract. Daily refreshes update dashboard data independently.
- The [README gallery](README.md#screenshots) shows all three views and ten dashboard tabs. The live walkthrough, [reviewer guide](docs/Public_Health_Platforms_Reviewer_Guide.docx), research scope, scoring examples, benchmark discussion and related projects support independent review. The [v1.1.0 local guide](docs/Early-Warning-v1.1.0-Local-Guide.docx) remains available for earlier installations.
- The [whitepaper build script](scripts/build_whitepaper.py) regenerates six charts covering record volume, quality, regional risk, risk distribution, anomalies by syndrome and the signal timeline.

### Refresh and deployment

The dashboard and background worker check every five minutes. A shared lock and status file coordinate one scheduled refresh per Eastern calendar day. A failed refresh normally retries hourly. A manual refresh bypasses the daily guard. The dashboard distinguishes the two observation dates from the last successful refresh time and warns when CDC data is more than 14 days old.

The calendar follows America/New_York, including daylight saving changes. Internal timestamps remain in UTC. CDC week-ending dates remain as published.

For upgrades, rebuild both services and keep their shared data volume. A cache from the previous calendar or pooled model triggers a rebuild. See the [EC2 guide](EC2.md) for deployment and checks.

### Runtime and compatibility

- Navigation styling supports both the local and production Streamlit radio controls. The dashboard shares one cached data snapshot across sessions and loads forecasting dependencies on demand.
- EC2 Compose sets a 700 MiB dashboard memory limit and a 1,400 MiB combined memory and swap limit. The worker can refresh the shared volume while no browser is connected.
- Local installs require Streamlit 1.41 or later. Install the updated requirements for file locking and time zone support. The container build excludes local runtime files.

### Interpretation and testing

The default seven-observation baseline includes the current value. That bounds the absolute Z-score below the 2.5 flag threshold and limits risk scores to 80.9, below Critical. The current flags therefore come from Isolation Forest. The reported rates describe model behavior and do not establish outbreak detection accuracy.

Tests cover separate scoring, forecast selection, refresh retries, Eastern midnight, daylight saving time and synthetic history stability. Run them with `python -m pytest -q`.

All 18 automated tests passed. EC2 checks covered the three views, a byte-for-byte comparison of the downloaded PDF and an automatic worker refresh at 8:17 PM EST on December 21. Tests simulated winter and summer midnight transitions and duplicate refresh attempts using isolated state.
