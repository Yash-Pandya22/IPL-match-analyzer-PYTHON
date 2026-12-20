# IPL Match Analyzer - Version 3 (dataclasses + NumPy + extras)

Results are immutable dataclasses (`TeamRecord`, `TossResult`, `VenueResult`, `H2HResult`) with computed percentages; `Counter` and NumPy do the counting; the menu is a tuple of `(key, label, handler)` entries. Extras: toss analysis split by *bat* / *field* decision, the file can be passed with `--data`, and the report is generated from one list of `(section, item, value)` tuples so the .txt and .csv always match.

## Run
```
pip install pandas numpy matplotlib
python main.py                       # uses ./matches.csv
python main.py --data path/to/matches.csv
```

## Files
| File | Role |
|---|---|
| `main.py` | `Menu` class, argument parsing, report saving |
| `engine.py` | dataclasses, cleaning, all analyses (no printing) |
| `viz.py` | horizontal bar, exploded pie, annotated line chart |
| `constants.py` | alias dictionaries and helpers |
## Charts

Every chart is saved to the `charts/` folder (PNG) **and** shown on screen when you choose menu option **7**.
After running the program on the real `matches.csv`, drop the three PNGs into the repo and link them here, e.g. `![Wins](charts/wins_by_team.png)`.

### 1. Bar chart - Wins by each team (`charts/wins_by_team.png`)
* **What it shows:** total matches won by every franchise across all seasons (matches with no winner are excluded).
* **How to read it:** the taller (or longer) the bar, the more matches that franchise has won. Because some teams have played far more seasons than others (e.g. defunct teams such as Deccan Chargers or Kochi Tuskers Kerala), compare this with the *Win %* column of option 2 before calling a team "the best".
* **Axes:** x = team, y = number of wins (title and axis labels included).

### 2. Pie chart - Did the toss winner win the match? (`charts/toss_pie.png`)
* **What it shows:** the share of decided matches won vs lost by the team that won the toss.
* **How to read it:** a 50/50 split would mean the toss makes no difference. Anything close to 50% (for example 51-53%) means any advantage is very small; a gap of only a few percentage points over several hundred matches is weak evidence that the toss decides results.
* **Conclusion to write in your report:** quote the exact percentage printed by option 3 and say whether it is meaningfully different from 50%.

### 3. Line chart - Matches played in each season (`charts/matches_per_season.png`)
* **What it shows:** how many matches were played in every IPL season (x = season year, y = matches).
* **How to read it:** the line rises when the league added teams or matches (e.g. 8 -> 10 teams, 60 -> 74 matches) and dips in seasons with fewer teams or disruptions. It also confirms the seasons covered by your download.

## Cleaning rules (requirement 2)
* Team names: `Delhi Daredevils -> Delhi Capitals`, `Kings XI Punjab -> Punjab Kings`, `Royal Challengers Bangalore -> Royal Challengers Bengaluru`, `Rising Pune Supergiant -> Rising Pune Supergiants`, `Pune Warriors India -> Pune Warriors`.
* Venues: text after the first comma (the city) is removed and known variants are merged (e.g. `Feroz Shah Kotla` / `Arun Jaitley Stadium`, `M.Chinnaswamy Stadium` / `M Chinnaswamy Stadium`, `Sardar Patel Stadium, Motera` / `Narendra Modi Stadium`). Extend `VENUE_ALIASES` in `constants.py` if you spot more duplicates in `option 4 -> list`.
* Season: one integer year taken from the `date` column (so `2007/08` -> 2008 and `2020/21` -> 2020); falls back to the season text if the date is missing.
* Missing winner (no result / abandoned) -> kept but excluded from every win percentage. Missing Player of the Match -> `Unknown`.
* Works with both Kaggle versions of the file (2008-2020 and 2008-2024); it only needs the columns `season, team1, team2, toss_winner, toss_decision, winner, venue, player_of_match` (`date` is used when present).

## Report
Menu option **8** saves a summary: a name ending in `.txt` gives the full report, `.csv` gives a table that can be opened in Excel.

## Requirements checklist
Menu loop until exit | class + user-defined modules | lists, tuples, dicts | missing-file and invalid-input handling | file handling for the report | 3 titled charts (axis labels on bar and line).
