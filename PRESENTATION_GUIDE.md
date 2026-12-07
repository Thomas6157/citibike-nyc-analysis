# Citi Bike: five-minute presentation and live demonstration

Team: Thomas Anquetin (leader), Florent Seydoux, Casmir Rey, Roy Wehbe, Basile Chabrel, Augustin Nilsson.

## Before the session

Confirm that the instructor has approved the dataset. The only working notebook is `CitiBike_Projet.ipynb`. Submit it with `Anquetin_slides.pdf` and `Anquetin_dashboard.html` on DVLC before the last lab session. Name the uploaded notebook `Anquetin_notebook.ipynb` for hand-in; keep the single working file named `CitiBike_Projet.ipynb`. Only the leader needs to submit. All six members must attend and be ready to give the demonstration and answer questions.

Keep the raw January CSVs in `data/`, install `requirements.txt`, and run the complete notebook before the session. Open the saved HTML dashboard in a browser and the notebook in Jupyter. The HTML works offline. The PDF slides are the five-minute presentation; the notebook demonstration follows it.

## Proposed six-person speaking plan

This is a speaking allocation, not a record of past individual contributions. Every member must understand the complete project and be ready for the lecturer-selected demonstration.

| Slide | Speaker | Topic | Time | Code to understand |
|---|---|---|---|---|
| 1 | Thomas Anquetin | Research question, source and multidimensional data | 35 s | `load_data`, `download_january.py` |
| 2 | Florent Seydoux | Exploration, cleaning and derived variables | 40 s | `explore_data`, `prepare_data` |
| 3 | Casmir Rey | Duration comparison and frequent patterns | 55 s | `compare_durations`, `mine_frequent_patterns` |
| 4 | Roy Wehbe | Daily history, forecasting and evaluation | 65 s | `build_daily_history.py`, `load_daily_history`, `forecast_daily_trips` |
| 5 | Basile Chabrel | Station preparation, K-means and limits | 55 s | `cluster_stations` |
| 6 | Augustin Nilsson | Dashboard, reproducibility and conclusion | 50 s | `build_dashboard`, `main`, README |

Total: **300 seconds (5 minutes)**. Rehearse including handovers. These are preparation responsibilities; the live demo follows the slides and may be assigned to any member.

For three preparation pairs, use Thomas + Florent (data), Casmir + Roy (patterns and forecasting), Basile + Augustin (space and dashboard). Keep six short speaking turns during the presentation.

## Five-minute English script

### Slide 1 — Research question (35 seconds) — Thomas Anquetin

Our project studies Citi Bike usage in New York. We ask how recorded trips differ across user groups, time and station locations, and whether past daily activity can predict the next month. We follow a data analysis pipeline: collection, exploration, preparation, four analyses and an interactive dashboard. Our dataset has temporal information, geographical coordinates and trip characteristics. Our goal is to describe recorded activity, not to measure unmet demand or identify individual users.

### Slide 2 — Dataset and preparation (40 seconds) — Florent Seydoux

We use the official January 2025 trip files for detailed analysis and daily totals from January to June for forecasting. January contains approximately 2.12 million rows and thirteen original columns. We check missing values, duplicates, date ranges and duration validity. We remove 207 departures from December. Long positive trips remain in the data, so we compare medians as well as means. Location filtering applies only to spatial analysis. The notebook explains each decision and reports the number of affected rows.

### Slide 3 — Duration and frequent patterns (55 seconds) — Casmir Rey

Our first query groups trips by membership. Casual trips last longer in this dataset: their mean duration is 14.26 minutes, compared with 9.27 for members. The medians are also different, so this is not only an effect of rare long trips. This does not prove that membership causes different behaviour. Our second query finds frequent combinations of categorical characteristics. We count all eligible trips, compress identical profiles, then enumerate combinations of up to three attributes. Support is the proportion of trips containing a combination. With a five-percent threshold, we find 109 patterns. The leading three-item pattern is member, weekday and short trip, covering 49.61 percent of trips. High frequency does not necessarily mean a strong association.

### Slide 4 — Forecasting (65 seconds) — Roy Wehbe

For forecasting, we use 151 days from January to May for training and keep all 30 days of June for testing. We fit a simple linear trend with weekday effects. We compare it with a baseline that repeats the final training week's counts by weekday. Both forecasts use only information available before June. Mean absolute error is the average absolute difference between predicted and observed daily counts. Our model achieves about 18,472 trips per day, compared with 27,590 for the baseline, a reduction of approximately 33 percent. This is a relative improvement, not 67 percent accuracy. The error remains substantial. Weather and events are omitted, and one test month does not establish performance throughout the year.

### Slide 5 — Spatial clustering (55 seconds) — Basile Chabrel

For the spatial query, we represent each station ID by its median recorded coordinates. We exclude trips without a usable station location or outside a broad New York-area rectangle. We convert the coordinates into approximate local kilometres and apply K-means to 2,245 stations. Each station has equal weight. We use five exploratory groups and obtain a silhouette score of approximately 0.449. The map describes geographical proximity; it does not identify the five boroughs or an optimal number of neighbourhoods. Straight-line distances ignore rivers and bridges. Group labels are arbitrary, and station activity alone cannot justify recommendations about bike shortages.

### Slide 6 — Dashboard and conclusion (50 seconds) — Augustin Nilsson

The main function runs all analyses and generates a self-contained Plotly HTML dashboard. It presents duration comparisons, frequent patterns, June forecasts and station groups. Controls change each chart independently; they do not train new models. The repository includes the executed notebook, results, compact daily data and scripts for downloading and rebuilding the source data. We conclude that recorded usage differs across membership groups and locations, and that trend and weekday effects improve on our weekly baseline for June. Further work could add weather and evaluate more test periods. All team members are prepared to explain and demonstrate the complete pipeline.

## Notebook demonstration

1. Show the research question, team names and source links at the top of the notebook.
2. Show `DATA_DIR = Path("data")` and the input files. Explain that large raw CSVs are downloaded separately.
3. Show the exploration and cleaning outputs: 13 columns, missing-value checks and 207 removed departures.
4. Open one function and explain its inputs, output and method. Show that `main()` calls the pipeline and dashboard builder.
5. Show the chronological forecast split and error comparison. Explain why random splitting would be inappropriate here.
6. Open the HTML: switch the duration statistic, select a pattern size, hover a bar, toggle a forecast series and select a station group.
7. Expand a result table and relate its values to the notebook.

If asked to rerun, use the local environment with the January CSVs already downloaded. The saved notebook outputs and HTML also document the completed execution. Do not promise a full run takes a fixed amount of time: it depends on the computer.

## Questions every team member should be able to answer

| Question | Answer |
|---|---|
| Why is the dataset multidimensional? | Dates represent time, station coordinates represent space, and membership, bike type and duration describe the trip. |
| Why keep trips longer than two hours? | Duration alone does not establish an error. We flag these trips and report robust medians alongside means. |
| Is a trip count a user count? | No. One person can take multiple trips; users are not identified here. |
| Is the pattern algorithm Apriori? | No. It is exact enumeration over a small categorical feature space, using weighted counts of identical profiles. |
| What does 49.61% support mean? | 49.61% of eligible January trips contain all three attributes in the itemset. |
| Why not add pattern percentages? | Itemsets overlap: a trip can satisfy several patterns. |
| Is forecasting leaking June data? | Training uses January-May values only. Future calendar dates are known; June counts are used only to score forecasts. |
| What is the weekly baseline? | Repeat the last seven observed training days, matched to each future weekday. |
| Why report MAE and RMSE? | Both measure forecast error in trips per day. RMSE penalizes large errors more strongly. |
| Why five clusters? | It is an explicitly exploratory setting, not a validated optimum. Comparing several values of K would strengthen it. |
| What is silhouette? | A measure of within-cluster cohesion versus separation from other clusters, ranging from -1 to 1. |
| Why convert coordinates? | A degree of longitude and a degree of latitude have different physical lengths. Local kilometres make distances more meaningful. |
| Does the HTML need a server? | No. Plotly JavaScript is bundled; the saved charts work offline. |
| What is the main limitation? | A limited period and descriptive data; no weather, availability or causal identification. |
| Does six months qualify as a second dataset? | No. They come from the same Citi Bike source; no external-dataset bonus is claimed. |

## Final hand-in check

- Instructor dataset approval confirmed by the team.
- Six names spelled correctly in notebook, dashboard, README and slides.
- Notebook runs from top to bottom with no errors and retains its outputs.
- Slide PDF opens and contains six pages; rehearse within five minutes.
- Dashboard opens locally and all four controls work.
- GitHub contains the final committed files; no raw archives or virtual environment.
- All six members know the entire pipeline and attend the session.
