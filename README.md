# Most Popular Smash Ultimate Main, by State

An interactive D3.js map of the United States showing which *Super Smash Bros. Ultimate* character is the most popular "main" in each state, built from real tournament data pulled from the [start.gg](https://start.gg) API.

**Author:** Avenue Goldberg 
**Course:** Introduction to Information Visualization 
**Live site:** [link here]

---

## What it shows

**The map.** Each state displays the icon of the character that the most players in that state use as their main. Hover over a state to see how many players were sampled and the top five characters with their share of players. States with too little data are grayed out rather than guessed at.

**The bar chart.** Below the map, a bar chart counts how many states each character leads, sorted from most to fewest. Hover over a bar to see exactly which states that character leads.

Both views use the same filter, so the bar totals always add up to the number of states with an icon on the map.

---

## How the data was built

1. **Collect.** `collect.py` queries the start.gg GraphQL API state by state. For each state it finds recent Ultimate tournaments, then samples sets from each event and records which character each player used in each reported game.
2. **Aggregate.** `aggregate.py` turns that raw data into one small file, `states.json`:
   - Each player is assigned a **home state**: the state where at least 60% of their sampled games took place. Players without a clear home state are dropped.
   - Each player's **main** is the character they used most.
   - Each player counts **once**, so a few very active players can't decide a whole state.
3. **Visualize.** `index.html` loads `states.json` and a US map file and draws everything with D3.

---

## Design choices and limits

- **Minimum sample size.** A state needs at least 8 players with reported characters to appear on the map. Anything below that is shown in gray.
- **Reported games only.** Character data only exists when players or tournament organizers report it. Many local events don't, so some states are better represented than others.
- **Sampled, not exhaustive.** To stay within start.gg's rate limits, each state's run covers a limited number of recent tournaments, and each event contributes a limited number of sets. The results show a sample of the scene rather than a full census.
- **Where a player is counted.** Home state is inferred from where a player competes, not from a profile setting, since many players leave that blank.
- **District of Columbia** appears on the map as one of 51 regions.

---

## Run it locally

The page loads data files, so it needs a local web server (opening `index.html` directly won't work).

```
python -m http.server 8000
```

Then open **http://localhost:8000/index.html** in your browser.

## Rebuild the data (optional)

The `code/` folder contains the scripts used to generate `states.json`.

1. Get a personal API token from your start.gg developer settings.
2. Set it as an environment variable, then run the collector and the aggregator from inside `code/`:

```
# PowerShell
$env:STARTGG_TOKEN="your_token_here"
python collect.py
python aggregate.py
```

`collect.py` writes one raw file per state into a `data/` folder, and `aggregate.py` reads those files and writes `states.json`. The raw per-player files are not included in this repository because they contain players' gamer tags.

---

## Project structure

```
index.html              the visualization
states.json             aggregated results (the only data the page uses)
states-10m.json         US state shapes
d3.min.js               D3 library
topojson-client.min.js  converts the map file for D3
icons/                  character icons
code/
  collect.py            pulls data from the start.gg API
  aggregate.py          builds states.json from the raw data
```

---

## Credits

- Tournament data: [start.gg](https://start.gg) API
- Visualization: [D3.js](https://d3js.org) and [TopoJSON](https://github.com/topojson/topojson-client)
- Map shapes: [us-atlas](https://github.com/topojson/us-atlas)
-*Super Smash Bros.* and its characters are the property of Nintendo and their respective owners. Icons are used here for educational purposes only.
