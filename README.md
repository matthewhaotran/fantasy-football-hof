# Fantasy Football Hall of Fame

Hall of Fame site for the league that started as **The Dark League Rises** (ESPN, 2012) and is now **The Gridiron Throne** (Yahoo).
Live at https://fantasyfootball.matthew-tran.com

- `public/`: the static site Vercel serves (`index.html` + `data.js`)
- `source/raw.txt`: final standings per Yahoo season (2013–2025)
- `source/brackets.txt`: playoff results per Yahoo season
- `source/build.py`: 2012 ESPN data, the 2026 live standings, career stats and superlatives
- `source/app.html`: page template

Update after a season: add the season to `raw.txt` and `brackets.txt` (and refresh the 2026 block in `build.py`), then run
`python3 source/make_site.py` and push. Vercel deploys from `main`.
