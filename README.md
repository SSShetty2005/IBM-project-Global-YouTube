# 📊 YouTube Giants — Data Analysis Report

A full end-to-end data analysis project on the world's **873 most-subscribed YouTube channels**, built as part of an MCA academic submission. The project covers data diagnosis, cleaning, statistical analysis, 12+ visualisations, key insights, and an interactive AI chat powered by the Groq LLM — all packaged into a self-contained dark-themed HTML report and a Streamlit dashboard.

---

## 🗂️ Project Structure

```
IBM project/
├── Data.csv                  # Raw dataset (995 rows × 28 columns)
├── diagnose.py               # Step 1 — Raw data quality audit
├── diagnose_results.json     # Output of diagnose.py (incl. KPIs section)
├── analysis.py               # Step 2 — Cleaning, stats, charts, insights
├── analysis_results.json     # Output of analysis.py (base64 charts + all data)
├── build_report.py           # Step 3 — Renders analysis_results.json → report.html
├── report.html               # Final standalone HTML report (open in browser)
└── app.py                    # Streamlit dashboard (alternative interactive UI)
```

---

## 📋 Dataset

| Property | Value |
|---|---|
| Source | [Kaggle — Global YouTube Statistics](https://www.kaggle.com/datasets/mashlyn/) |
| Raw rows | 995 |
| Clean rows | 873 (after dropping rows missing core fields) |
| Columns | 28 |
| Coverage | 49 countries, 18 categories, 14 channel types |

**Column types:** 21 numerical · 5 categorical · 2 unique/ID

---

## ⚙️ How to Run

### Prerequisites

```bash
pip install pandas numpy matplotlib scipy streamlit
```

> Python 3.8+ required. `scipy` is needed for KDE curves and statistical tests.

---

### Step 1 — Diagnose the raw data

```bash
python diagnose.py
```

Reads `Data.csv`, runs 15 quality checks, and writes results to `diagnose_results.json`.  
Checks include: missing values, duplicates, non-numeric values, outliers (IQR), negative values, invalid years, non-ASCII names, and more.  
A `kpis` section is included at the end of the JSON with high-level data quality metrics.

---

### Step 2 — Run the analysis

```bash
python analysis.py
```

Reads `Data.csv`, performs 10 cleaning steps, generates descriptive statistics, produces **12 main charts + 15 distribution charts + 2 correlation charts**, computes 5 deep statistical insights (Pearson r, binomial tests, chi-square, Spearman trend), and writes everything to `analysis_results.json`.

> ⚠️ This step encodes all charts as base64 PNGs inside the JSON file. It may take 30–60 seconds to complete.

---

### Step 3 — Build the HTML report

```bash
python build_report.py
```

Reads `analysis_results.json` and renders a fully self-contained `report.html` with all charts, tables, and insights embedded inline. No server needed — just open the file in a browser.

---

### Option B — Run the Streamlit dashboard

```bash
streamlit run app.py
```

Opens an interactive multi-page dashboard at `http://localhost:8501` with the same data, charts, and insights presented as Streamlit pages with sidebar navigation.

---

### Open the HTML Report

```
report.html   ← open directly in any modern browser (Chrome / Firefox / Edge)
```

No server, no dependencies — the entire report is self-contained.

---

## 🧹 Data Cleaning (10 Steps)

| # | Check | Result |
|---|---|---|
| 1 | String `"nan"` literals | ✓ Clean — 0 found |
| 2 | Non-numeric values in numeric columns | ✓ Clean — 0 found |
| 3 | Duplicate rows | ✓ Clean — 0 found |
| 4 | Leading/trailing whitespace | ✓ Clean — 0 found |
| 5 | Non-ASCII channel names | ◉ Noted — 99 kept (valid international names) |
| 6 | Invalid `created_year` (outside 2005–2023) | ✔ Fixed — 1 row set to NaN |
| 7 | Rows missing core fields | ✔ Fixed — 122 rows dropped (995 → 873) |
| 8 | Remaining NaN in non-core columns | ◉ Noted — retained as optional |
| 9 | Statistical outliers (IQR method) | ◉ Noted — 413 flagged, kept (genuine top channels) |
| 10 | Negative values in positive-only columns | ✓ Clean — 0 found |

---

## 📊 Charts Generated

**Main Charts (12)**
- Top 10 channels by subscribers and by total video views
- Category share (100% stacked bar)
- Top 10 and Top 20 countries by channel count
- Subscribers vs Video Views scatter
- Avg highest yearly earnings by category
- Channels created per year (peak annotated)
- Channel type distribution
- World map bubble chart (channel count per country)
- Uploads vs Video Views log–log scatter (coloured by category)
- Subscribers by category — box plots ordered by median

**Distribution Charts (15)** — histogram + KDE + boxplot for every numeric column, grouped into: Engagement · Earnings · Activity · Timeline · Country Context

**Correlation Charts (2)** — full Pearson heatmap + top-15 strongest correlations bar chart + 6 scatter plots for top pairs

---

## 💡 Key Insights (5 Statistical Findings)

| Rank | Finding | Evidence |
|---|---|---|
| ★ 1 | **Views predict earnings better than subscribers** | r(views, earnings) = 0.58 vs r(subs, earnings) = 0.44 |
| 2 | **US dominance is statistically disproportionate** | 35.9% of channels from 1 of 49 countries; p < 0.001 (binomial test) |
| 3 | **Entertainment dominates — but categories are unequal** | χ² test: p < 0.001; Entertainment = 24.4% |
| 4 | **Most subscribers ≠ top earner** | T-Series leads in subs; highest earner ~$163M/yr is a different channel |
| 5 | **Peak launch year was 2014 — the window is narrowing** | 94 channels; Spearman ρ = −1.0 post-peak trend |

---

## 🤖 AI Analysis Capability

The HTML report includes a built-in **AI chat interface** (in the `🤖 AI Analysis` nav section).

- Powered by **Groq LLM** (`llama3-8b-8192`)
- Reader enters their own Groq API key (free at [console.groq.com](https://console.groq.com))
- The API key is used **only in-browser** — never stored or sent anywhere except Groq's API
- A system prompt pre-loads all key dataset facts so the model answers accurately
- 7 suggested questions to get started
- Full multi-turn conversation with typing indicator and clear button

---

## 📈 KPIs (from `diagnose_results.json`)

| KPI | Value |
|---|---|
| Total records | 995 |
| Overall completeness | 93.47% |
| Duplicate rows | 0 |
| Columns with missing data | 18 |
| Most missing column | `subscribers_for_last_30_days` (33.87%) |
| Total outlier flags | 456 |
| Most outlier-prone column | `uploads` (132 flagged) |
| Unique countries | 49 |
| Channels missing country | 12.26% |
| Non-ASCII channel names | 9.95% |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| `pandas` | Data loading, cleaning, and aggregation |
| `numpy` | Numerical operations |
| `matplotlib` | All chart generation |
| `scipy` | KDE curves, Pearson r, binomial test, chi-square, Spearman |
| `streamlit` | Interactive dashboard (`app.py`) |
| `Groq API` | LLM-powered chat in the HTML report |
| Vanilla HTML/CSS/JS | Self-contained report (`report.html`) |

---

## 👩‍🎓 Student Details

| Field | Value |
|---|---|
| Name | Sinchana Shetty |
| Roll No. | 26250200 |
| Branch | MCA |
| Year | 1st Year |
| College | St. Aloysius |
| Date | 19/12/2026 |

---

## 📄 License

This project is submitted for academic purposes. The dataset is sourced from Kaggle and is subject to its original license terms.
