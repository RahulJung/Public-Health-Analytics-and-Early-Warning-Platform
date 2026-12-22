"""Update the original ReportLab PDF in place and redraw figures in the original layout.

Run with an original May PDF as the optional argument, or use the original Git revision.
The 21 December 2026 ET review numbers are a fixed snapshot, independent of later refreshes.
"""
from pathlib import Path
import re
import subprocess
import sys

import fitz
import numpy as np
import pandas as pd
from PIL import Image
from matplotlib import dates as mdates
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parents[1]
PDF = 'docs/Public_Health_Analytics_Modernization_White_Paper.pdf'
REV = '7507d8704e8f2cc2dc9b15183f1d817dd0012b98'


sys.path.insert(0, str(ROOT))
from src.config import load_config
from src.geospatial import STATE_CENTROIDS


NAVY, TEAL, BLUE = '#102a43', '#2a9d8f', '#256d85'
ASSETS = ROOT / 'docs/whitepaper_assets/current'


def plot(name, width, height, bounds, title, grid='x'):
    # Explicit pixel bounds match the existing chart frames in the nine-page report.
    fig = Figure(figsize=(width/160, height/160), dpi=160)
    FigureCanvasAgg(fig)
    left, bottom, right, top = bounds
    ax = fig.add_axes([left/width, bottom/height, (right-left)/width, (top-bottom)/height])
    ax.spines[['right', 'top']].set_visible(False)
    ax.grid(axis=grid, alpha=.22)
    ax.set_title(title, fontsize=13, fontweight='bold', color=NAVY)
    return ax


def figures(df, regional):
    counts = df.groupby('syndrome').size()
    flagged = df.groupby('syndrome').any_anomaly.sum()
    groups = [
        ('records_by_syndrome', counts, 'Processed Records by Syndrome Category', 'Records', TEAL, 1280, 721, (355,91,1263,667)),
        ('anomaly_by_syndrome', flagged, 'Anomaly Flags by Syndrome Category', 'Anomaly-flagged records', BLUE, 1283, 721, (355,91,1256,667)),
        ('state_risk', regional['avg'].nlargest(12), 'State/Region Average Risk Ranking', 'Average risk score', BLUE, 1280, 704, (207,91,1263,650)),
    ]
    for name, series, title, label, color, w, h, bounds in groups:
        ax = plot(name, w, h, bounds, title)
        series = series.sort_values()
        ax.barh(series.index, series, color=color)
        ax.set_xlabel(label)
        yield name, ax

    risk = df.risk_level.value_counts().reindex(['Critical', 'High', 'Moderate', 'Low'], fill_value=0)
    ax = plot('risk_distribution',1280,632,(159,58,1263,578),'Risk Level Distribution Across Processed Records','y')
    bars = ax.bar(risk.index, risk, color=['#9b2c2c','#c05621','#b7791f',TEAL])
    ax.bar_label(bars, labels=[f'{v:,}' for v in risk], padding=1, fontsize=9, color=NAVY, fontweight='bold')
    ax.set_ylabel('Records')
    yield 'risk_distribution', ax

    hawaii = df[(df.source=='cdc_public') & (df.state=='Hawaii') &
                (df.syndrome=='Influenza-like illness')].sort_values('date')
    if hawaii.empty:
        raise ValueError('Selected CDC series unavailable')
    ax = plot('temporal_signal',1280,704,(84,105,1263,650),'Temporal Signal Example: Hawaii - Influenza-like illness','both')
    ax.plot(hawaii.date, hawaii.visit_percentage, color=BLUE, lw=2, label='Observed visit percentage')
    ax.plot(hawaii.date, hawaii.rolling_mean, '--', color=TEAL, lw=1.8, label='Rolling baseline')
    hits = hawaii[hawaii.any_anomaly]
    ax.scatter(hits.date, hits.visit_percentage, color='#9b2c2c', s=28, zorder=4, label='Anomaly flag')
    ax.set_ylabel('ED visit percentage')
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    for label in ax.get_xticklabels():
        label.set_rotation(30)
        label.set_ha('right')
    ax.legend(loc='upper left', frameon=False, fontsize=9)
    yield 'temporal_signal', ax

    quality = {
        'Completeness': df.notna().mean().mean(),
        'Valid dates': df.date.notna().mean(),
        'No duplicates': 1 - df.duplicated(['source','date','state','syndrome']).mean(),
        'Geography coverage': df.state.isin(STATE_CENTROIDS).mean(),
    }
    ax = plot('quality',1280,614,(114,58,1263,560),'Data Quality Control Indicators','y')
    bars = ax.bar(quality.keys(), [100*v for v in quality.values()], color=[TEAL,BLUE,'#588157',TEAL])
    ax.bar_label(bars, labels=[f'{v:.2%}' for v in quality.values()], padding=1, fontsize=9, color=NAVY, fontweight='bold')
    ax.set_ylabel('Percent')
    yield 'quality', ax


def refresh_images(doc, df, regional):
    # Replace only the RGB samples. Preserve each figure's original placement and mask.
    refs = dict(records_by_syndrome=7, risk_distribution=11, anomaly_by_syndrome=13,
                temporal_signal=16, state_risk=19, quality=21)
    for name, ax in figures(df, regional):
        canvas = ax.figure.canvas
        canvas.draw()
        image = Image.fromarray(np.asarray(canvas.buffer_rgba())).convert('RGB')
        ref = refs[name]
        old = fitz.Pixmap(doc, ref)
        assert image.size == (old.width, old.height), (name, image.size)
        bounds = ax.get_tightbbox(canvas.get_renderer())
        assert bounds.x0 >= 0 and bounds.x1 <= old.width and bounds.y0 >= 0 and bounds.y1 <= old.height, (name,bounds)
        doc.update_stream(ref, image.tobytes())
        image.save(ASSETS / f'{name}_current.png')
        ax.figure.clear()


def ranking_text(text, regional):
    # Table order follows peak risk. The chart ranks mean risk, as in the original.
    values = []
    for region, row in regional.sort_values(['peak', 'avg'], ascending=False).head(8).iterrows():
        values.extend([region, f'{row.avg:.1f}', f'{row.peak:.1f}', str(int(row['flags'])), str(int(row.high))])
    start = text.index('(Hawaii)')
    end = text.index('(Quantitative Evaluation)')
    cells = iter(values)
    table, count = re.subn(r'\([^()]+\)(?= Tj)', lambda m: '(' + next(cells) + ')', text[start:end])
    assert count == len(values) == 40
    return text[:start] + table + text[end:]


def update(page, text, regional):
    def change(old, new):
        nonlocal text
        assert '(' + old + ')' in text, old
        text = text.replace('(' + old + ')', '(' + new + ')')

    def paragraph(prefix, body, lines, width=490, size=9.6):
        nonlocal text
        start = text.index('(' + prefix)
        end = text.index(' ET', start)
        rows = ['']
        for word in body.split():
            line = (rows[-1] + ' ' + word).strip()
            if fitz.get_text_length(line, fontname='helv', fontsize=size) > width:
                rows.append(word)
            else:
                rows[-1] = line
        assert len(rows) <= lines, rows
        text = text[:start] + ' '.join(f'({line}) Tj T*' for line in rows) + text[end:]

    if page == 1:
        change('Public aggregate/synthetic surveillance data; 50,000 raw rows and 182,241 processed analytic records',
               'Public CDC and synthetic ED data, 4,953 CDC and 208,120 synthetic records after processing')
        change('Prepared Date', 'Updated Date')
        change('May 11, 2026', 'December 21, 2026 EST')
    if page in (2, 3, 7):
        change('182,241', '213,073')
    if page in (2, 7, 8):
        change('Current Value', '21 Dec 2026')
    if page in (2, 7):
        change('5,468', '6,393')
        change('2,396', '1,954')
    if page in (2, 8):
        change('99.58%', '99.63%')
    if page == 2:
        change('50,000', '100,000 CDC and 208,944 simulated')
        change('2022-10-01 to 2026-04-30', 'CDC from 9 May to 12 Dec 2026, simulation from 1 Jan 2023 to 21 Dec 2026')
        change('51', '52 overall, including 18 in the simulation')
        change('Rolling baselines, z-score anomaly detection, Isolation Forest scoring, and risk-ranked alert tables.',
               'Rolling baselines, separate Isolation Forest models and risk-ranked tables with full history.')
    if page == 3:
        paragraph('Loads public/synthetic', 'Fetches weekly CDC ED percentages daily and generates daily synthetic observations. A cached extract can support recovery when a request fails.', 2, 336, 7.45)
        paragraph('Runs statistical anomaly', 'Fits separate CDC and synthetic detectors. Each source has independent features, scores and forecast inputs. Comparative Analysis shows coverage and flag rates side by side.', 2, 336, 7.45)
        paragraph('A production-oriented', 'The EC2 Compose configuration pairs the Streamlit dashboard with a background refresh worker. They share a file lock and status record. An active dashboard or worker checks every five minutes for a new day in Eastern Time. Failed requests normally retry hourly. The sidebar distinguishes observation dates from the last successful fetch and warns when CDC observations are more than 14 days old. A future production system could add versioned object storage, automated quality gates, audit logging and monitored event streams.', 6)
        paragraph('The current processed', 'CDC ED Surveillance uses weekly COVID-19, influenza and RSV visit percentages averaged across available rows by region. Synthetic ED Simulation covers eight other syndromes daily. Both paths retain source labels. Figures and tables use the same December extract. CDC data alone drives the geographic ranking.', 3)
        change('0.42%', '0.37%')
    if page == 4:
        change('Figure 1. Distribution of processed analytic records by syndrome category in the current dataset.',
               'Figure 1. Distribution of processed analytic records by syndrome category in the December 2026 extract.')
        paragraph('The first model layer', 'Each region and syndrome uses up to seven observations, including the current value, for its rolling mean and sample standard deviation. This limits the absolute z-score to about 2.27, below the 2.5 threshold. The magnitude still contributes to the risk score.', 3)
        paragraph('The second model layer', 'The platform fits a separate Isolation Forest for each source. Each model uses visit percentage, rolling mean, z-score, seven-observation growth and first difference. The 3% contamination setting influences the fraction flagged. Changing the date filter selects scored observations without retraining the model.', 4)
        paragraph('The risk engine combines', 'The score combines absolute deviation, positive growth, a forest flag and recent persistence. Moderate starts at 31, High at 61 and Critical at 81. The rolling z-score bound limits the default total to 80.9 after rounding, so Critical cannot be reached with these settings.', 3)
    if page == 5:
        change('Figure 2. Risk-level distribution across the current processed surveillance dataset.',
               'Figure 2. Risk-level distribution across separately scored CDC and simulated records.')
        change('Figure 3. Anomaly flags by syndrome category.', 'Figure 3. Anomaly flags by syndrome category in the December 2026 extract.')
        paragraph('The forecasting module', 'Forecasts require 20 dates for one source, region and syndrome. The dashboard projects seven periods. Automatic selection compares holdout errors for ARIMA, smoothing and baselines. Prophet is optional.', 2)
    if page == 6:
        change('Figure 4. Example time-series signal with observed values, rolling baseline, and anomaly flags.',
               'Figure 4. Hawaii CDC influenza-like illness, observed visits, rolling baseline and flags from May to December 2026.')
        paragraph('Future synthetic data', 'The simulation generates daily ED visit counts and percentages through the current Eastern date. State effects, seasonal patterns, injected events and missing values allow controlled testing. Event labels remain in the raw simulation for evaluation. Performance on these scenarios cannot establish real-world detection accuracy.', 4)
    if page == 7:
        change('Figure 5. Average state/region risk ranking generated from processed model outputs.',
               'Figure 5. CDC regional risk, May to December 2026. The chart ranks means and the table ranks peaks.')
        text = ranking_text(text, regional)
        change('14,748', '18,729')
        change('Rows where z-score or Isolation Forest indicated unusual behavior.',
               '149 CDC and 6,244 synthetic records flagged by Isolation Forest.')
    if page == 8:
        change('12.50', '12.53')
        change('80.6', '77.6')
        change('Figure 6. Data quality control indicators for the current processed dataset.',
               'Figure 6. Quality across both sources. Geography coverage excludes the national aggregate from mapped rows.')
        change('Real-time or scheduled data refresh with monitored ingestion jobs.',
               'Extend the daily refresh with monitored ingestion jobs and real-time feeds.')
    return text


def build():
    original = (Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else
                subprocess.check_output(['git', 'show', f'{REV}:{PDF}'], cwd=ROOT))
    doc = fitz.open(stream=original, filetype='pdf')
    cfg = load_config()['data']
    df = pd.read_csv(ROOT / cfg['processed_path'], parse_dates=['date'])
    assert df.groupby('source').date.max().dt.strftime('%Y-%m-%d').to_dict() == {
        'cdc_public': '2026-12-12', 'synthetic': '2026-12-21',
    }
    # Stop before mixing a later extract with this edition's dated summary.
    assert df.source.value_counts().to_dict() == {'cdc_public': 4953, 'synthetic': 208120}
    assert df.risk_level.value_counts().to_dict() == {'Low': 192390, 'Moderate': 18729, 'High': 1954}
    assert df.groupby('source').any_anomaly.sum().to_dict() == {'cdc_public': 149, 'synthetic': 6244}
    assert round(df.risk_score.mean(), 2) == 12.53 and df.risk_score.max() == 77.6
    assert round(df.notna().mean().mean()*100, 2) == 99.63
    cdc = df[(df.source == 'cdc_public') & df.state.isin(STATE_CENTROIDS)]
    regional = cdc.assign(high=cdc.risk_level.isin(['High', 'Critical'])).groupby('state').agg(
        avg=('risk_score', 'mean'), peak=('risk_score', 'max'), flags=('any_anomaly', 'sum'), high=('high','sum'))
    refresh_images(doc, df, regional)
    for i, page in enumerate(doc, 1):
        if i == 9:
            continue
        ref = page.get_contents()[0]
        doc.update_stream(ref, update(i, doc.xref_stream(ref).decode('latin1'), regional).encode('latin1'))
        if i == 5:
            # The original third forecast line was a separate overlay.
            overlay = page.get_contents()[-1]
            line = 'A short series produces a warning. Fallback models use the same series and never substitute another source.'
            updated = re.sub(rb'<[0-9a-fA-F]+>', b'<' + line.encode().hex().encode() + b'>', doc.xref_stream(overlay))
            doc.update_stream(overlay, updated)
    doc.set_metadata({**doc.metadata, "modDate": "D:20261221201037-05'00'"})
    (ROOT / PDF).write_bytes(doc.tobytes(deflate=True))


if __name__ == '__main__':
    build()
