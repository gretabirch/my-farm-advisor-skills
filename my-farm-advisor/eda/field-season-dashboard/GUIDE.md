---
name: field-season-dashboard
description: One aligned field-season mini-dashboard per field-year - Sentinel-2 NDVI, daily NASA POWER weather, and the USDA CDL crop-year record on a shared season axis. Use when a grower asks what a single field's season looked like, or when a seasonal NDVI curve needs to be read against the weather that drove it.
version: 1.0.0
author: Boreal Bytes
tags: [eda, season, ndvi, sentinel-2, weather, cdl, dashboard, field]
---

# Workflow: field-season-dashboard

## Description

One field, one growing season, one image. The figure stacks four rows in the
same frame column:

| Row | Source | What it shows |
|---|---|---|
| NDVI | Sentinel-2 L2A, field-masked | canopy green-up, peak, and senescence per acquisition |
| Temperature | NASA POWER daily | daily min–max band, daily mean, cumulative GDD (base 10 °C) |
| Water | NASA POWER daily | daily rain bars and cumulative season rain |
| Crop year | USDA CDL | dominant crop per year with the selected season boxed |

Rows 1–3 share one date axis, so a drop in NDVI sits directly above the heat
and rain of the same week. Row 4 is annual by nature (CDL does not change within
a season), so it is drawn as one cell per year in the same frame column instead
of faking a within-season axis.

The figure also carries auto-generated season notes: the NDVI peak, the longest
dry spell shaded on the rain panel, heat days marked on the temperature panel,
the heaviest rain day labelled, and a short caption under the crop lane naming
those events and the season totals.

## When to use this workflow

- "What did IL-05 look like in 2023?" — one field, one season.
- An NDVI curve needs a weather explanation, not a second chart.
- A quick per-field card for a grower meeting, a scouting visit, or a report
  appendix.
- Checking that a CDL crop label matches the NDVI shape before any
  crop-conditioned analysis.

Do **not** use it for cross-field or cross-grower comparison — that is
[`../eda-field-comparison/`](../eda-field-comparison/GUIDE.md). Do not use it for
soil, terrain, yield, or crop classification.

## Inputs and gates

Reads the approved runtime tree only:

```
${DATA_PIPELINE_DATA_ROOT}/data-pipeline/growers/<grower>/farms/<farm>/
  fields/<field-id>/boundary/field_boundary.geojson
  fields/<field-id>/satellite/sentinel/<year>/sentinel_<YYYYMMDD>/sentinel_<YYYYMMDD>_ndvi.tif
  fields/<field-id>/weather/daily_weather.csv
  derived/tables/<farm>_<year>_cdl.csv
```

Hard gates, all fatal with a named reason:

- **Sentinel only.** NDVI comes from Sentinel-2 scene rasters. If a season has
  no usable scene in the window, the run stops; it never substitutes Landsat or
  a yearly composite.
- **CDL only.** The crop label comes from the farm CDL table for that year. A
  field-year without CDL rows stops a single-field run; in `--all-fields` mode
  that field is skipped and recorded under `skipped` in the manifest, so the
  rest of the farm still renders.
- **Boundary mask.** NDVI is masked to the field polygon before averaging, so
  headlands, roads, and the neighbouring crop do not leak into the curve.
- **Weather grid.** `daily_weather.csv` is the NASA POWER cell containing the
  field centroid — not an on-farm gauge. The caveat ships in the manifest.

## Quick start

```bash
cd <repo>
export DATA_PIPELINE_DATA_ROOT=$HOME/my-farm-advisor-runtime
PY=$DATA_PIPELINE_DATA_ROOT/data-pipeline/.venv/bin/python

# See the field x season matrix (fields with CDL rows and Sentinel scenes)
$PY my-farm-advisor/eda/field-season-dashboard/src/run_field_season_dashboard.py \
  --grower il-dekalb-grower --farm dekalb-demo-farm --list

# One field, one season
$PY my-farm-advisor/eda/field-season-dashboard/src/run_field_season_dashboard.py \
  --grower il-dekalb-grower --farm dekalb-demo-farm \
  --field IL-05 --year 2023 \
  --output-dir $DATA_PIPELINE_DATA_ROOT/data-pipeline/eda/field-season

# Every field of the farm for one season
$PY my-farm-advisor/eda/field-season-dashboard/src/run_field_season_dashboard.py \
  --grower ne-york-grower --farm york-demo-farm --all-fields --year 2021 \
  --output-dir $DATA_PIPELINE_DATA_ROOT/data-pipeline/eda/field-season
```

`--field` accepts a display label (`IL-05`) or the field slug (`osm-...`), and a
bare number (`5`). `--start`/`--end` override the season window (default
`04-01`..`10-31`, the CDL crop calendar). `--dpi` defaults to 200.

## Outputs

```
<output-dir>/
  figures/<LABEL>_<YEAR>_field-season.png
  tables/<LABEL>_<YEAR>_field-season_series.csv   NDVI + weather merged on date
  dashboards/<LABEL>_<YEAR>_field-season.json     one record per dashboard
  manifest.json                                   merged index + story + caveat
```

`manifest.json` is the hand-off contract. Each dashboard record carries the
crop and its composition, NDVI peak date/value, scene and weather-day counts,
season GDD and rain totals, sensor provenance, the detected `events`, the
generated `caption`, and the figure path. Re-running one field updates that
record in place; other fields in the same output directory are kept.
`--all-fields` also records any field-year it had to skip in a top-level
`skipped` list, with the reason.

## Generated notes

`src/field_season_events.py` derives the events and the caption; the rules are
plain thresholds, stated in the file and repeated here:

| Event | Rule | Where it appears |
|---|---|---|
| NDVI peak | max scene mean | peak label + caption |
| dry spell | longest run with < 1 mm/day, ≥ 10 days | shaded span + caption |
| heat days | TMAX ≥ 35 °C | triangles + count in the temperature title |
| heaviest rain | max day, when ≥ 15 mm | bar label + caption |
| frost | TMIN ≤ 0 °C | caption only |

Captions are deterministic: same inputs, same sentence. No model writes them,
so a claim in the caption can always be traced back to the series and the rule
that produced it.

## Reading the panels

- **NDVI** is a fixed 0–1 axis so fields are comparable at a glance. A gap in
  the curve is a gap in acquisitions, not a crop failure.
- **Cumulative GDD** uses `T2M − 10 °C`, floored at zero, so it integrates the
  same daily-mean series the panel draws.
- **Rain** is `PRECTOTCORR` clipped at zero; the running total is the season
  supply, not plant-available water.
- **A split CDL signature** (e.g. Soybeans 52 % / Corn 46 %) is worth surfacing,
  not smoothing: the NDVI curve then mixes two canopies and the caveat says so.
- **The dry-spell band** is meteorological (`< 1 mm/day`), not a soil-moisture or
  crop-stress measurement; the caption quotes the run length and its total rain.
- **Heat triangles** mark days whose maximum reached 35 °C; the count is a
  threshold tally, not a stress index.

## Figure gate

Before committing a regenerated dashboard, open the PNG and check: no empty
panel, NDVI and weather rows share month ticks, the CDL box is visible on dark
crop colours, the crop name in the header is legible on white (pale CDL classes
are darkened for text), event labels do not sit on top of data or run past their
panel edge, and the labels are readable at README width. Any change to the
renderer re-triggers review of the three committed examples.

## Examples

[`examples/output/`](examples/output/) holds three committed dashboards, one per
demo grower:

- `IL-05_2023_field-season.png` — Illinois, soybeans, 7 scenes
- `IA-03_2022_field-season.png` — Iowa, split grass/corn signature
- `NE-07_2021_field-season.png` — Nebraska, small field, high peak NDVI

## Limits

- Sentinel-2 only, single season. No Landsat gap-fill, no harmonised multi-sensor
  series, no cloud-score screening beyond what the pipeline already wrote.
- Weather is one POWER cell per field; two fields in the same cell share weather.
- CDL is an annual 30 m class, not a within-season crop record.
- No yield, soil, terrain, or management layers.
