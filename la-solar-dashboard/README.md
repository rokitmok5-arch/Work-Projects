# Los Angeles solar dashboard: sun angle and solar output by month

An interactive dashboard showing how estimated rooftop solar output in Los Angeles rises and falls with the height of the noon sun, and how much steeper panel tilts could help in the off-peak months (October–March).

**[Open the interactive dashboard](https://rokitmok5-arch.github.io/Work-Projects/la-solar-dashboard/)**

[![Dashboard with six charts of sun angle, solar output and panel tilt by month](dashboard.png)](https://rokitmok5-arch.github.io/Work-Projects/la-solar-dashboard/)

## What's on the dashboard

| Chart | What it shows |
|---|---|
| Noon sun angle by month | Average sun height at solar noon; green above 55°, red at or below |
| Hours of high sun per day | Hours with the sun more than 30° up; green above 7.0 hours |
| Estimated solar output by month | Los Angeles County output in GWh; green above 9.0% of the year |
| Solar output per day | Average day's output (year-average day = 100); green above 110 |
| Sun angle vs solar output | One dot per month with a line of best fit (r = 0.97) |
| Simulated energy gain from steeper panels | Extra sunlight at 34° and 50° tilts vs a 20° tilt, October–March |

March and October are yellow and February and November orange in all four bar charts.

## Files

- `index.html` – the dashboard as a self-contained web page, with its data and chart library built in. Download it and open it in any browser, or use the link above.
- `claude-dashboard.html` – the version that runs inside Claude's dashboard runtime. `index.html` is built from it.
- `dashboard.png` – the picture shown above.
- `data/monthly_sun_and_solar.json` – one row per month: noon sun angle, hours of high sun, daylight hours, estimated output and output per day.
- `data/tilt_simulation_offpeak.json` – tilt simulation results for October–March, with 5th–95th percentile ranges and each month's best tilt.
- `scripts/build_dashboard_data.py` – builds the monthly file.
- `scripts/build_tilt_simulation.py` – runs the tilt simulation (2,000 runs).
- `scripts/build_standalone.py` – builds `index.html` from `claude-dashboard.html` and the data files.
- `scripts/d3.min.js` – the [D3](https://d3js.org) 7.9.0 chart library (ISC license), built into `index.html`.

Each data file also carries the code that produced it in its `meta` field.

## Data and method

- **Solar potential:** [LA Energy Atlas 2016](https://www.kaggle.com/datasets/josephko/la-energy-atlas-2016) by Joseph Ko on Kaggle (`solar_pot`, 2010).
- **Hourly and monthly pattern:** CAISO Daily Renewables Watch hourly solar PV, 2013–2017 ([California Renewable Production 2010–2018](https://www.kaggle.com/datasets/cheedcheed/california-renewable-production-20102018) by Sid Ghodke on Kaggle), adjusted for capacity growth and applied to Los Angeles County's yearly total. Days missing from the CAISO file are left out, not filled.
- **Sun angles:** standard solar-position formulas for Los Angeles (34.05° N), 2010, checked against [Griffith Observatory's noon sun heights](https://griffithobservatory.lacity.gov/explore/observing-the-sky/whats-in-the-sky/the-sun/).
- **Tilt simulation:** clear-sky sunlight from standard formulas, with 100 random days of 15–20% cloud cover in October–March, repeated 2,000 times.

## Limits

- Output figures are estimates, not metered data, and cover 12 monthly points for Los Angeles County only.
- The tilt simulation measures sunlight reaching the panel, not electricity produced, and does not show summer losses from a fixed steep tilt.

## Rebuilding

```
python scripts/build_dashboard_data.py la_solar_hourly_profile_by_geo.csv data/monthly_sun_and_solar.json
python scripts/build_tilt_simulation.py data/tilt_simulation_offpeak.json
python scripts/build_standalone.py claude-dashboard.html data scripts/d3.min.js index.html
```

The first script needs `la_solar_hourly_profile_by_geo.csv` (about 10 MB), which is not included here. The first two need Python with pandas and numpy.
