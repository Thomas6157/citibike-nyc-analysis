# Citi Bike NYC — usage analysis and daily forecasting

Programming for Data Science final project, ESILV.

**Question:** How do recorded Citi Bike trips vary across user groups, time and station locations, and can past daily activity predict the following month?

The project combines an explained Python notebook with an interactive, offline HTML dashboard. It uses January 2025 individual trips and January–June 2025 daily counts.

## Explore the results

Download `CitiBike_Dashboard.html` and open it in a browser. No installation or server is required for this saved dashboard. GitHub's file viewer does not execute its interactive JavaScript; download the file first.

The dashboard includes chart controls, hover details and expandable result tables for all four analyses. Each control affects its own chart only. The notebook regenerates the dashboard from the source data.

## Four analyses

| Analysis | Method | Scope |
|---|---|---|
| Trip durations | Counts, means and medians by membership | January trips |
| Frequent patterns | Exact categorical combinations, up to three items, support ≥5% | January trips |
| Daily forecasting | Linear trend + weekday effects; weekly-naive baseline | Train January–May, test June |
| Spatial clustering | K-means, five exploratory groups, approximate local kilometre coordinates | January departure stations |

### Main results

- **2,124,268** January trips remain after preparation.
- Casual trips: mean **14.26 min**, median **9.04 min**. Member trips: mean **9.27 min**, median **6.86 min**.
- The most frequent three-item pattern is membership + weekday + short duration (≤10 minutes), covering **49.61%** of eligible trips.
- Daily history: **181 days**, **20,131,078 recorded departures**.
- June forecast MAE: **18,472 trips/day**, versus **27,590** for the weekly baseline (about **33% lower** on this month).
- Spatial analysis: **2,245 station IDs** in five groups; silhouette score about **0.449**. Group numbers are arbitrary labels.

## Run the project

Python 3.11 or 3.12 is recommended for this project. Use a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python download_january.py
.venv\Scripts\python -m jupyterlab
```

On macOS/Linux, use `.venv/bin/python` instead of `.venv\Scripts\python`.

Open `CitiBike_Projet.ipynb` from the repository root, select the virtual-environment kernel, and run all cells in order. `main()` runs all four analyses, generates `CitiBike_Dashboard.html` and displays it; it also refreshes the identical `Anquetin_dashboard.html` submission copy. Open the HTML file directly if your notebook viewer blocks embedded frames.

The January archive is large (approximately 400 MB); extraction, loading and analysis require additional disk space and RAM. Keep every January CSV part together. Do not upload these raw files to GitHub.

If you already have the January files, skip the download command and copy all three `202501-citibike-tripdata_*.csv` files into `data/`.

## Data and reproducibility

Source: [official Citi Bike system data](https://citibikenyc.com/system-data), with monthly archives from the [trip data directory](https://s3.amazonaws.com/tripdata/index.html).

The repository contains a compact daily-count CSV and its monthly audit. Rebuilding them is optional:

```powershell
.venv\Scripts\python build_daily_history.py
```

This downloads all six monthly archives into `cache/`, then writes the daily CSV and audit into `data/`. It downloads several GB and takes substantially longer than using the included aggregates. If interrupted, rerun it to complete all six months before using the partially written CSV.

**Daily count definition:** distinct ride IDs within each archive month, grouped by recorded local start date. Invalid start timestamps and departures outside the archive's calendar month are excluded. No duration or location filter is applied. Cross-month records appearing only in a different archive may be excluded by this rule.

January detail cleaning is separate: remove duplicate ride IDs, missing timestamps, departures outside January, and non-positive durations. Long trips are retained. Spatial analysis additionally requires a start-station ID and plausible NYC-area coordinates. See the notebook for definitions, row counts and calculation details.

## Files

| File | Purpose |
|---|---|
| `CitiBike_Projet.ipynb` | Complete analysis, explanations and dashboard generation |
| `CitiBike_Dashboard.html` | Ready-to-open interactive results |
| `requirements.txt` | Python dependencies |
| `download_january.py` | Download and extract January trip files |
| `build_daily_history.py` | Reproduce daily counts from six monthly archives |
| `data/daily_trips_2025_H1.csv` | 181 daily totals |
| `data/monthly_audit.json` | Source-row and exclusion counts by month |
| `.gitignore` | Exclude raw archives, trip files and local environments |
| `Anquetin_dashboard.html` | Dashboard copy for DVLC submission |
| `Anquetin_slides.pdf` | Six slides for the five-minute presentation |
| `PRESENTATION_GUIDE.md` | English script, live demo and Q&A preparation |
| `build_slides.py` | Rebuild PDF slides from the executed notebook and daily CSV |
| `sync_project.ps1` | Copy tracked repository files to the course folder with backups and SHA-256 verification; optionally push |

Rebuild the slides after updating the executed working notebook with `python build_slides.py`.

Validated environment: Python 3.12.10, pandas 3.1.1, NumPy 2.5.5, scikit-learn 1.9.1,
Matplotlib 3.11.2 and Plotly 7.1.0. The dependency ranges allow other versions;
exact chart appearance and cluster labels can vary.

## Limitations

Recorded trips are not unique users or unmet demand. Results are descriptive, not causal. Frequent-pattern support does not measure unusual association. Forecasting uses one chronological test month, no weather or holiday inputs, and cannot establish annual seasonality. Five spatial clusters are an exploratory choice, not the five boroughs; straight-line distances ignore bridges and travel routes. Software versions can slightly change numerical results or cluster labels.

## Team and submission

- Team leader: **Thomas Anquetin**.
- Team members: **Florent Seydoux, Casmir Rey, Roy Wehbe, Basile Chabrel, Augustin Nilsson**.
- `CitiBike_Projet.ipynb` is the only project notebook. Submit it with `Anquetin_slides.pdf` and `Anquetin_dashboard.html` on DVLC before the last lab session.
- The assignment requests a leader-surname notebook filename. For DVLC, name the uploaded notebook `Anquetin_notebook.ipynb`. Keep `CitiBike_Projet.ipynb` as the only working notebook in this repository.
- `PRESENTATION_GUIDE.md` contains a five-minute English script, demonstration steps and questions for all members.
- Confirm instructor approval of the dataset and ensure all six members attend and can demonstrate the project.
- The supplied daily counts are derived from the same Citi Bike source, not a second external dataset for the optional bonus.

## Data usage

The raw data is provided by Citi Bike and remains subject to its published data-use terms. This repository does not grant additional rights to that dataset. No repository-wide open-source license has been selected by the team yet.

## Assignment checklist

- Real temporal, spatial and analytical data; instructor approval must be confirmed by the team.
- Exploration (2 points), four analyses (7), dashboard (2), public GitHub repository (1), presentation/demo/Q&A (8).
- The PDF says "three queries" once, but its breakdown and dashboard requirement specify four: grouping, frequent patterns, forecasting and spatial clustering.
- Each method is a documented function called by `main()`; each indicator has a Markdown definition and interpretation.
- Three to six members are allowed. All six must attend and be ready for the lecturer-selected demonstration.
- Five-minute slides, followed by the notebook demonstration and questions. One DVLC submission by the leader before the final lab.
- Hand-in names: `Anquetin_notebook.ipynb`, `Anquetin_slides.pdf`, `Anquetin_dashboard.html`. A separate dashboard file is optional, but evidence that it works is required to avoid the stated penalty.
- No separate written report, PowerPoint source or external-dataset bonus is required. The optional second-dataset bonus is not claimed.

## Keeping the course folder synchronized

The repository is the reviewed version. `sync_project.ps1` copies every tracked project file into the course folder and verifies its SHA-256 hash. It backs up replaced files outside both folders and does not delete extra local files or copy `.git`, raw archives, environments or credentials. The raw January CSVs and `.venv` intentionally remain local.

Run the script from your authenticated PowerShell with the course folder passed as `-ProjectPath`. Add `-Push` to publish the committed changes after copying. If you edit the course notebook afterwards, bring those changes back into the repository before repeating this one-way synchronization.

Presentation roles and durations are proposals for the oral, not claims about who historically authored each part. See `PRESENTATION_GUIDE.md`.
