# Public Syndromic Surveillance Platform

The dashboard and reviewer guide call this project **Public Syndromic Surveillance Platform**. The repository and white paper use **Public Health Analytics and Early Warning Platform** for the same project.

Which states warrant a closer look when the share of emergency department (ED) visits rises? Review public CDC observations, test the same workflow on generated scenarios and compare how often each model flags unusual activity.

#### Link to the platform: [Open the live dashboard](http://18.222.197.233:8083/)
#### GitHub Repo : [GitHub repository](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform)
#### Public Reviewer Guide: [v1.2.0 reviewer guide (Word)](docs/Public_Health_Platforms_Reviewer_Guide.docx)
#### Local Installation Guide: [v1.2.0 installation guide (Word)](docs/Early-Warning-v1.2.0-Local-Guide.docx)
#### Technical Whitepaper: [Technical white paper (PDF)](docs/Public_Health_Analytics_Modernization_White_Paper.pdf)

> [!IMPORTANT]
> The shared demonstration runs over public HTTP. Use public aggregates or synthetic examples only. Never enter patient information, confidential records or credentials. Some actions are restricted and the address may change.

## [v1.2.0](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/releases/tag/v1.2.0)

**[Download the v1.2.0 source ZIP](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/archive/refs/tags/v1.2.0.zip)** · [Release notes](RELEASE_NOTES.md) · [Full changelog since v1.1.0](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/compare/v1.1.0...v1.2.0)

CDC and synthetic observations now have separate models, forecasts and freshness dates. A third view compares their results. The automatic refresh follows the Eastern calendar, including daylight saving time.

## Live demonstration

Allow about 13 minutes after setup for the three exercises on page 4 of the [reviewer guide](docs/Public_Health_Platforms_Reviewer_Guide.docx). The exercises cover source comparisons, forecasts and both assistants. For a quick tour, try these checks in the [dashboard](http://18.222.197.233:8083/).

| Analysis view | What to try | What to check |
|---|---|---|
| CDC ED Surveillance | Open **Signals** and select a region and syndrome. Switch to **Full history**. | Compare the latest weekly percentage with its baseline and preceding weeks. |
| Synthetic ED Simulation | Open **Forecasts** and choose a series with at least 20 dates. | Identify where daily generated observations end and projections begin. |
| Comparative Analysis | Select a region available in both sources. | Compare coverage and weekly flag shares over the common dates. The two sources track different syndromes. |

![CDC ED Surveillance overview with record counts and the latest flagged signals](docs/screenshots/overview-v1.2.0.png)

[See every tab and the other two views](#screenshots)

## Contents

- [Research question and scope](#research-question-and-scope) · [Dashboard tabs](#current-application-tabs) · [Screenshots](#screenshots)
- [Data and refresh](#data-and-refresh) · [Architecture](#system-architecture) · [Models and analytics](#models-and-analytics) · [Technical whitepaper](#technical-whitepaper)
- [Local setup](#how-to-run) · [Testing](#testing) · [AWS deployment](#aws-deployment) · [Documentation](#documentation)
- [Evaluation](#evaluation-and-benchmarking) · [Limitations](#limitations) · [Future work](#future-work-and-research-directions) · [Related research](#related-research-and-development) · [References and license](#references-and-license)

## Research question and scope

When the share of emergency department visits for a syndrome changes, which states warrant review first, and how sensitive is that ranking to missing reports or model choice?

### Public health significance

A large percentage increase can start from a very small baseline. In **Signals**, compare the observed share with its baseline, then check reporting coverage and neighboring periods before interpreting the ranking. Use public aggregates to examine observed patterns and synthetic examples to test known changes. This independent research project does not issue official alerts.

## Current Application Tabs

Choose **CDC ED Surveillance** for public weekly observations or **Synthetic ED Simulation** for generated daily records. Each source has its own rolling features, Isolation Forest fit, persistence history, risk rankings and forecast inputs. Date filters select previously scored observations. Forecasts use the selected time range and require 20 distinct dates for the exact region and syndrome.

**Comparative Analysis** displays coverage, flags and weekly flag shares side by side over the overlapping date range. Choose a shared region to narrow both panels. The sources cover different syndromes, so differences in flag rates cannot establish model accuracy or disease prevalence.

The sidebar shows controls for the active section only. Region and syndrome selections in Models apply to its forecast panel. The table shows results across regions.

| Tab | Purpose |
|---|---|
| Overview | Explains the platform and shows record counts and the latest flagged signals. |
| Signals | Shows priority state/syndrome signals, observed values, baselines, deviations, anomaly scores, risk scores, risk levels, and review notes. |
| Models | Explains the model stack, feature outputs, anomaly logic, risk scoring, and model output interpretation. |
| Ask a Question | RAG-based public health query assistant for plain-language questions about data, signals, charts, methods, and limitations. |
| Policy Brief | RAG-based briefing assistant for leadership-style summaries, review priorities, governance caveats, and planning context. |
| Geography | Shows state-level risk rankings, primary risk drivers, geospatial prioritization, and map-based risk review. |
| Forecasts | Shows observed trends, anomaly context, short-term forecasts, model metrics, and limitations. |
| Data Quality | Reviews completeness, missingness, duplicates, coverage, and data boundaries. |
| Methods | Documents ingestion, cleaning, features, anomaly detection, forecasting, risk scoring, NLP, RAG, and synthetic HL7 concepts. |
| Whitepaper | Research-paper style explanation of the problem, architecture, models, LLM/RAG design, evaluation, governance, limitations, and repository evidence. |

## Screenshots

These local v1.2.0 captures show the two additional views and all ten tabs shared by CDC and simulation. The tab examples use CDC data. Live values change with each refresh.

<details>
<summary>Synthetic ED Simulation</summary>

Check the simulation notice and the date of the last generated observation.

![Synthetic ED Simulation — Check the simulation notice and the date of the last generated observation.](docs/screenshots/synthetic-ed-simulation-v1.2.0.png)

</details>

<details>
<summary>Comparative Analysis</summary>

Compare coverage and signal counts for the shared reporting window.

![Comparative Analysis — Compare coverage and signal counts for the shared reporting window.](docs/screenshots/comparative-analysis-v1.2.0.png)

</details>

<details>
<summary>Overview</summary>

Read the platform totals separately from the selected source’s latest signal snapshot.

![Overview — Read the platform totals separately from the selected source’s latest signal snapshot.](docs/screenshots/overview-v1.2.0.png)

</details>

<details>
<summary>Signals</summary>

Compare an observation with its baseline and inspect the filters for reviewing earlier dates.

![Signals — Compare an observation with its baseline and inspect the filters for reviewing earlier dates.](docs/screenshots/signals-v1.2.0.png)

</details>

<details>
<summary>Geography</summary>

Find the syndrome driving each region’s highest latest score.

![Geography — Find the syndrome driving each region’s highest latest score.](docs/screenshots/geography-v1.2.0.png)
![Geography — Find the syndrome driving each region’s highest latest score.](docs/screenshots/geography-v1.2.1.png)

</details>

<details>
<summary>Forecasts</summary>

Check the selected series and model before reading the projected trend.

![Forecasts — Check the selected series and model before reading the projected trend.](docs/screenshots/forecasts-v1.2.0.png)
![Forecasts — Check the selected series and model before reading the projected trend.](docs/screenshots/forecasts-v1.2.1.png)

</details>

<details>
<summary>Data Quality</summary>

Check coverage and missing values before interpreting changes.

![Data Quality — Check coverage and missing values before interpreting changes.](docs/screenshots/data-quality-v1.2.0.png)

</details>

<details>
<summary>Ask a Question</summary>

Explore the suggested questions for the selected source.

![Ask a Question — Explore the suggested questions for the selected source.](docs/screenshots/ask-a-question-v1.2.0.png)

</details>

<details>
<summary>Policy Brief</summary>

Review the inputs for a briefing on priority signals.

![Policy Brief — Review the inputs for a briefing on priority signals.](docs/screenshots/policy-brief-v1.2.0.png)

</details>

<details>
<summary>Models</summary>

Trace how a baseline and anomaly indicators contribute to a risk score.

![Models — Trace how a baseline and anomaly indicators contribute to a risk score.](docs/screenshots/models-v1.2.0.png)
![Models — Trace how a baseline and anomaly indicators contribute to a risk score.](docs/screenshots/models-v1.2.1.png)

</details>

<details>
<summary>Methods</summary>

Follow the workflow from source data to analyst review.

![Methods — Follow the workflow from source data to analyst review.](docs/screenshots/methods-v1.2.0.png)

</details>

<details>
<summary>Whitepaper</summary>

Read the technical report or download the dated PDF.

![Whitepaper — Read the technical report or download the dated PDF.](docs/screenshots/whitepaper-v1.2.0.png)

</details>

In **Signals**, switch between the latest observation for each series and full history. Filter by region, syndrome, risk or flag status. The CSV includes all matching rows. Overview instead counts flags on one latest date. Geography displays each region’s highest latest syndrome score.

## Data and refresh

The processed dataset is stored at:

```text
data/processed/cdc_nssp_ed_trajectories_processed.csv
```

### Automatic refresh and data freshness

The dashboard checks for a new day in Eastern Time on startup and every five minutes while open. The reporting calendar uses `America/New_York` and adjusts automatically for daylight saving time. Refresh logs keep UTC timestamps. CDC week-ending dates stay as published. The EC2 Compose refresh service also runs without an open browser. For unattended local updates, run `python -m src.refresh` alongside Streamlit. The processes share a file lock and refresh status in the processed data directory.

Each daily run requests the newest CDC records up to `data.max_records` and generates synthetic observations through today. Use **Fetch / Refresh CDC Data** to force an immediate retry. After a failed request the app uses available cached data, retains the last successful CDC refresh time and retries hourly.

The sidebar shows the latest usable dates across all records. A warning appears when CDC observations are more than `data.cdc_stale_days` days old (default 14). The Overview shows all-source totals and a separate snapshot for the selected source and period.

### Dated local extract

The successful refresh on **21 December 2026 at 8:10 PM EST** produced 213,073 analytical records. One record represents a source, region, syndrome and date. Later refreshes can revise the figures.

| Measure | CDC ED Surveillance | Synthetic ED Simulation |
| --- | ---: | ---: |
| Input rows | 100,000 | 208,944 |
| Observation period | 9 May – 12 Dec 2026 | 1 Jan 2023 – 21 Dec 2026 |
| Regions | 52 | 18 |
| Syndromes | 3 | 8 |
| Scored rows | 4,953 | 208,120 |
| Flagged rows | 149 | 6,244 |
| High priority | 125 | 1,829 |
| Critical priority | 0 | 0 |

The [CDC NSSP dataset](https://data.cdc.gov/api/views/rdmq-nq56) provides weekly COVID-19, influenza and RSV visit percentages. The platform takes an unweighted mean of available reporting rows per geography, condition and date. It cannot derive a visit-weighted state estimate from percentages alone. The newest-first raw limit can truncate the earliest reporting week.

The simulation covers gastrointestinal illness, heat-related illness, suspected opioid overdose, mental health crisis, suicide-related behavior, firearm injury, rash and fever syndrome and neurological symptoms. The default seed is 42. Event labels remain in the raw simulation for later evaluation.

## System Architecture

![Independent CDC and synthetic analytics feeding a shared comparison view](docs/whitepaper_assets/source_architecture.png)

The [pipeline](src/pipeline.py) cleans and groups rows by source before computing temporal features, fitting a detector and calculating persistence. It writes both labeled outputs to one processed file. Forecasts run on demand within a source. The comparison view aligns observation windows and displays separate weekly flag percentages through Saturday. It never fits a pooled detector.

The [refresh coordinator](src/refresh.py) uses a shared lock and a status file. The [EC2 Compose definition](compose.ec2.yaml) describes a Streamlit service and worker with shared storage. See [deployment notes](EC2.md) for the separate release process.

## Models and Analytics

### Signal Detection

Each region and syndrome has a rolling mean and sample standard deviation over at most seven observations, including the current row. At least three observations are needed. The Z-score equals the current value minus the rolling mean, divided by that standard deviation. Seven-observation growth compares with the value seven rows earlier. The feature called trend acceleration is a first difference.

**Threshold limitation.** For an inclusive sample of size n, the absolute Z-score cannot exceed (n − 1) / √n. At seven observations this is 2.268, below the default threshold of 2.5. All flags in the dated run came from Isolation Forest. The signed Z-score still describes direction and its magnitude contributes to risk scoring. The forest uses a 3% contamination setting, so similar flag rates across sources do not establish equal accuracy.

### Risk Scoring

The [scoring function](src/risk_scoring.py) combines four components for each state and syndrome. It rounds the sum to one decimal place and limits it to 0–100.

| Component | Calculation | Maximum points |
|---|---|---:|
| Deviation | 7 times the absolute rolling z-score | 35 |
| Growth | 0.25 times positive percentage growth relative to seven observations earlier | 25 |
| Isolation Forest | Add 25 when the model flags the observation | 25 |
| Persistence | 15 times the fraction of seven observations flagged by either detector, counting the current observation and using seven as the denominator even with shorter histories | 15 |

With these defaults the highest possible rounded score is 80.9, so Critical is unreachable. The implementation in src/risk_scoring.py sets the weights and cutoffs directly. A score below 31 is Low. Moderate starts at 31, High at 61 and Critical at 81. For example, an absolute z-score of 2, growth of 40%, an Isolation Forest flag and three flagged observations in the last seven yield **55.4 (Moderate)**. This is a review priority. It does not estimate the probability of an outbreak.

The [feature calculations](src/feature_engineering.py) include the current observation in the rolling baseline. A sharp decline can add deviation points even though growth contributes zero. Seven observations can span more than seven calendar days. Check the dates and direction of change before acting on the rank.

[Isolation Forest](src/anomaly_detection.py) uses visit share, rolling mean, z-score, growth and trend acceleration. The pipeline fits 200 trees with random seed 42 and skips model flagging when fewer than 20 rows are available.

### Forecasting

The selected region and syndrome must have at least 20 distinct observed dates from one source. The dashboard requests seven periods, usually weeks for CDC or days for simulations. A short series produces a warning. A failed model may fall back to another model on the same series.

Automatic selection compares successful ARIMA, exponential smoothing, moving average, last-value and drift forecasts. It minimizes holdout MAE and uses sMAPE for ties. Prophet is a manual option. The dashboard also reports RMSE and WMAPE.

Interpolation precedes the split, and holdout errors also drive model selection. A projection may extend a pre-holdout fit. Check the last training date before interpreting the first projected value.

### RAG and LLM Assistant Design

The application includes two retrieval-augmented assistant workflows:

- Query Assistant
- Policy Briefing Assistant

The assistants retrieve from:

- local project documentation
- model summaries
- data dictionary
- public health use-case notes
- live surveillance snapshot generated from the currently loaded dataset

Optional LLM generation sends the question and retrieved context to an external service when enabled with a valid `OPENAI_API_KEY`. Use only public or fabricated inputs. The current default is:

```text
gpt-4.1-mini
```

If no API key is available, the assistant falls back to retrieval-only responses based on the top matching local context.

Assistant outputs are constrained to:

- plain-language explanation
- retrieved evidence
- analyst review steps
- caveats and responsible-use boundary

The assistants are not designed to provide medical advice, diagnosis, treatment guidance, official directives, or autonomous response instructions.

## Technical Whitepaper

The [technical whitepaper](docs/Public_Health_Analytics_Modernization_White_Paper.pdf) retains the original nine-page layout. All [six charts](docs/whitepaper_assets/current/) and the accompanying tables use the local extract from 21 December 2026 ET. The Hawaii influenza trend and regional rankings use only CDC data. The regional chart ranks average scores, while the table ranks maximum scores. Both exclude the national aggregate. The other charts summarize processed records from the two independently scored sources.

Open **Whitepaper** for the twelve-section discussion and PDF download. See **Methods** for the [source architecture diagram](docs/whitepaper_assets/source_architecture.png).

To reproduce this edition with its dated processed CSV, install the dashboard requirements plus PyMuPDF, Matplotlib and Pillow. Run `python scripts/build_whitepaper.py` with the original Git revision available or supply the original May PDF as the first argument. The builder checks the dated totals before plotting to prevent a later refresh from silently mixing different extracts. The PDF is a dated report and does not change on daily dashboard refresh.

## How to Run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Optional: create a local `.env` file for LLM-backed RAG generation:

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
```

Run the dashboard:

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Then open the local Streamlit URL shown in the terminal, usually:

```text
http://127.0.0.1:8501
```

## Repository Structure

```text
app.py                         Streamlit application
config.yaml                    Data and model configuration
src/                           Ingestion, cleaning, features, models, RAG, geospatial, HL7, and visualization modules
data/raw/                      Raw public and synthetic source files
data/processed/                Processed analytic surveillance dataset
docs/screenshots/              Historical interface examples
docs/whitepaper_assets/        Charts and figures generated for documentation
reports/data_dictionary.md     Data fields and processing definitions
reports/model_summary.md       Model and analytics documentation
reports/public_health_use_cases.md
tests/                         Unit tests
```

## Key Source Files

| File | Purpose |
|---|---|
| `src/data_ingestion.py` | Loads public CDC data, cached raw files, and synthetic syndrome data. |
| `src/data_cleaning.py` | Transforms raw surveillance-style extracts into standardized analytic records. |
| `src/feature_engineering.py` | Creates lag, rolling baseline, z-score, percent change, and acceleration features. |
| `src/anomaly_detection.py` | Implements z-score and Isolation Forest anomaly detection. |
| `src/risk_scoring.py` | Converts model outputs into interpretable risk scores and levels. |
| `src/forecasting.py` | Supports short-term forecasting, auto model selection, and fallback projections. |
| `src/geospatial.py` | Prepares state-level data for map-based risk review and primary risk-driver identification. |
| `src/rag_assistant.py` | Supports grounded question answering over app data and documentation. |
| `src/synthetic_data.py` | Generates synthetic syndrome time-series data for validation coverage. |
| `src/hl7_generator.py` | Provides synthetic HL7-style data generation concepts for testing. |
| `app.py` | Implements the Streamlit user interface, tabs, metrics, charts, tables, assistants, and whitepaper. |

## Testing

Run all local tests, including source isolation, forecast selection and refresh recovery.

```bash
python -m pytest -q
```

For a manual check, open the same region in both source views, confirm their syndrome choices differ and select a forecast window with fewer than 20 dates. The app should explain the missing forecast. Compare the same region within the overlapping window in Comparative Analysis. These checks address software behavior. Event detection accuracy requires a separate labeled evaluation.

## AWS deployment

Follow the [EC2 deployment guide](EC2.md) to rebuild the dashboard and refresh worker together. Preserve the shared data volume across upgrades. Verify both services and compare **Last Successful Refresh** with the two observation dates. Each source can have a different latest date after a successful run.

## Documentation

The [v1.2.0 installation guide (Word)](docs/Early-Warning-v1.2.0-Local-Guide.docx) covers Windows, macOS and Linux setup, testing and troubleshooting.

Key documentation files:

- `reports/model_summary.md`
- `reports/data_dictionary.md`
- `reports/public_health_use_cases.md`
- `docs/Public_Health_Analytics_Modernization_White_Paper.pdf`
- `docs/modernizing_public_health_surveillance_with_ai_medium_article.txt`
- `docs/PROJECT_DOCUMENTATION_INDEX.md`

## Implementation Evidence

This repository demonstrates:

- end-to-end public health surveillance ETL
- synthetic validation data generation
- feature engineering for state/syndrome time series
- interpretable anomaly detection
- unsupervised anomaly detection
- risk scoring and risk-level assignment
- short-term forecasting and model comparison
- geospatial prioritization
- data quality review
- RAG-based query and briefing assistants
- in-app technical whitepaper
- reproducible tests
- professional Streamlit application design

## Responsible-Use Boundary

This platform supports research, demonstration, and technical evaluation only. It does not provide medical advice, clinical diagnosis, confirmed outbreak detection, official public health guidance, or operational response instructions.

Outputs are intended to support human analyst review. Model thresholds, risk scores, forecasts, and assistant responses require validation, calibration, monitoring, and expert interpretation before any operational use.

## Evaluation and benchmarking

The following comparisons are proposed tests. Record the data snapshot, source, reporting frequency, model settings and commit for each run.

| Question | Evaluation method |
|---|---|
| Does Isolation Forest add useful alerts? | On labeled synthetic events, compare z-score alone, Isolation Forest alone and the combined ranking at a fixed alert budget. Report precision, recall and delay to the first matching alert. |
| How much does coverage affect ranking? | Remove selected reporting periods and measure how many of the top ten state and syndrome pairs remain in the top ten. |
| Does forecasting improve on a simple baseline? | At successive historical cutoffs, compare each model with carrying forward the last observed value. Report mean absolute error by horizon and syndrome on held-out observations. |

Fit models only on records available at each cutoff. Report public and synthetic results separately. Public observations without verified event labels cannot establish outbreak detection accuracy.

## Limitations

- The dataset uses public aggregate and synthetic data, not live operational surveillance feeds.
- The application does not use patient-level records or protected health information.
- Synthetic data improves testing breadth but does not prove real-world model performance.
- Anomaly detection may flag noise, reporting artifacts, seasonal changes, or synthetic events.
- Forecasting quality varies by state, syndrome, history length, and volatility.
- RAG responses depend on retrieved project context and should be reviewed by humans.
- The system is not affiliated with, endorsed by, or operated by HHS, CDC, WHO, NSSP, BioSense, ESSENCE, or any government agency.

## Future work and research directions

First, compare rankings across reporting frequencies and measure how missing observations change alert persistence. Then test whether analyst feedback improves prioritization on a later, held-out period. Additional development goals include the following.

- County-level or jurisdiction-level risk views
- HL7/FHIR ingestion patterns
- API-based alert publishing
- Analyst feedback and alert disposition workflow
- Model monitoring and drift detection
- Additional public health syndrome categories
- Ontology-aware retrieval using public health and clinical vocabularies
- Privacy-preserving synthetic data simulation
- Authenticated deployment with audit logging and role-based access

## Related research and development

These projects explore complementary stages of public health surveillance. Each runs independently. The links describe research topics and do not imply a shared data feed.

| Companion project | What to explore |
|---|---|
| [HL7 Intelligence Pipeline](https://github.com/RahulJung/HL7-Intelligence-Pipeline) | Validate synthetic HL7 messages and trace failed submissions before interpreting facility counts. |
| [AI-Assisted Public Health Surveillance Platform](https://github.com/RahulJung/AI-Assisted-Public-Health-Surveillance-Platform) | Compare competing explanations for simulated alerts using model flags, reporting delays and source excerpts. |

## References and license

- CDC National Syndromic Surveillance Program: https://www.cdc.gov/nssp/
- HHS Emergency Preparedness and Response: https://www.hhs.gov/programs/emergency-preparedness/index.html
- WHO Public Health Surveillance: https://www.who.int/westernpacific/menu/mega-menu/emergencies/surveillance
- WHO Epidemic Intelligence from Open Sources: https://www.who.int/initiatives/eios

Released under the [MIT License](LICENSE).
