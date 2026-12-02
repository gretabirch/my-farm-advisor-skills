# Field-Season Dashboard

One field, one growing season, one figure: Sentinel-2 NDVI over daily weather
over the CDL crop-year record, all on the same season axis.

![IL-05 2023 field-season dashboard](examples/output/IL-05_2023_field-season.png)

## Why it exists

A seasonal NDVI curve on its own says *what* the canopy did. It does not say
what the weather was doing at the same time. This workflow puts the two on one
date axis and anchors both to the crop the field actually grew, so a dip or a
late peak can be read against heat and rain without opening a second chart.

## Quick start

```bash
export DATA_PIPELINE_DATA_ROOT=$HOME/my-farm-advisor-runtime
$DATA_PIPELINE_DATA_ROOT/data-pipeline/.venv/bin/python \
  my-farm-advisor/eda/field-season-dashboard/src/run_field_season_dashboard.py \
  --grower il-dekalb-grower --farm dekalb-demo-farm \
  --field IL-05 --year 2023 \
  --output-dir $DATA_PIPELINE_DATA_ROOT/data-pipeline/eda/field-season
```

Use `--list` to print the field × season matrix, `--all-fields` to render the
whole farm for one season, and `--start`/`--end` to change the season window.

## Panels

| Row | Source | Reading |
|---|---|---|
| NDVI | Sentinel-2, boundary-masked field mean | green-up, peak, senescence |
| Temperature | NASA POWER daily | min–max band, mean, cumulative GDD |
| Water | NASA POWER daily | daily rain, cumulative season rain |
| Crop year | USDA CDL | dominant crop per year, selected season boxed |

The figure annotates the NDVI peak, shades the longest dry spell on the rain
panel, marks days at or above 35 °C, labels the heaviest rain day, and prints a
short generated season note (peak, dry run, heat, rain, frost, totals). The same
events and caption ship in each dashboard's JSON record.

## Contract

- Sentinel-2 only; no silent Landsat substitution.
- CDL only; a field-year with no crop record fails loudly.
- Outputs: one PNG, one merged NDVI+weather CSV, one JSON record, one merged
  `manifest.json` per output directory.
- Runtime artefacts stay under `${DATA_PIPELINE_DATA_ROOT}`. Only the three demo
  PNGs in [`examples/output/`](examples/output/) are committed.

Full usage, gates, and limits: [`GUIDE.md`](GUIDE.md).
