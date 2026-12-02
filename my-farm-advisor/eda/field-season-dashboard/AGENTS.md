# Local Instructions

## Purpose

This folder owns the single-field, single-season mini-dashboard: Sentinel-2 NDVI,
daily weather, and the CDL crop-year record on one aligned figure. It writes one
PNG plus one tidy series CSV per field-year, and a merged manifest.

It does not compare fields, build farm-level posters, or touch soil, terrain,
yield, or crop classification.

## Safe edit scope

Edits stay inside `eda/field-season-dashboard/`. Do not add a `SKILL.md` here,
do not change `../../SKILL.md` identity, and do not edit sibling EDA workflows.

## Read nearby docs first

Read `GUIDE.md` for the data gates and panel semantics. For routing read
`../INDEX.md` and `../../SKILL.md`. For the runtime layout read
`../../data-pipeline/src/scripts/lib/paths.py`; for reporting-script style read
`../eda-field-comparison/AGENTS.md`.

## Local conventions

- `src/run_field_season_dashboard.py` is the only entrypoint: farm context →
  season matrix or per-field bundle → figure → series CSV → sidecar → manifest.
- `src/field_season_data.py` owns path resolution, the Sentinel scene scan, the
  boundary mask, the weather series, and the CDL lookups. It raises `SystemExit`
  with a named reason on a missing sensor or missing crop; do not add silent
  fallbacks.
- `src/field_season_figures.py` owns the one figure. Add a panel by editing the
  gridspec there, not by forking the renderer.
- `src/field_season_events.py` owns event detection and caption text. Thresholds
  are module constants (`DRY_DAY_MM`, `HEAT_C`, …); change them there and say so
  in `GUIDE.md`, never inline in the renderer.
- Captions are deterministic by design. Do not hand-edit a caption string in a
  figure or sidecar; fix the rule or the threshold.
- The farm table prefix is read off `derived/tables/*_cdl.csv`, never re-derived
  from the slug — the pipeline shortens `dekalb-demo-farm` to `dekalb_demo`.
- Never commit runtime artefacts. Render to
  `${DATA_PIPELINE_DATA_ROOT}/data-pipeline/eda/<run-name>/`. Only the three
  demo PNGs in `examples/output/` are committed.
- Rows 1–3 share one date axis. Row 4 is a CDL year lane in the same frame
  column; do not give it a fake date axis.

## Figure gate

Before committing a new or regenerated dashboard, open the PNG and check: no
empty or under-covered panel, month ticks shared down the NDVI and weather rows,
the selected CDL cell outlined outside its fill, pale crop colours darkened for
header text, and labels legible at README width. A change to the renderer
re-triggers review of all three committed examples.

## Local validation

Run `./scripts/validate.sh` from the repository root after structural changes.
For a behavioural check, render one field per demo grower and confirm the
manifest lists all three with `ndvi_scenes > 0` and a `crop` name.
