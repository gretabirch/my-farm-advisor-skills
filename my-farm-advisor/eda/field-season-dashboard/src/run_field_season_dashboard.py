#!/usr/bin/env python3
"""Render one aligned field-season mini-dashboard per field-year.

Three data sources, one season window, one figure:

  * Sentinel-2 NDVI, field-mean per acquisition, masked to the boundary
  * NASA POWER daily weather (temperature, precipitation, cumulative GDD)
  * USDA CDL crop-year tables (dominant crop, composition, rotation lane)

The point is vertical alignment: every NDVI reading sits directly above the
temperature, rain, and crop record for the same day. That makes the seasonal
story readable without a second chart, a second tab, or a second sensor.

    python src/run_field_season_dashboard.py \
        --grower il-dekalb-grower --farm dekalb-demo-farm \
        --field IL-05 --year 2023 \
        --output-dir "$DATA_PIPELINE_DATA_ROOT/data-pipeline/eda/field-season"

Use ``--list`` to print the field x season matrix before choosing, and
``--all-fields`` to render every field of the farm for one season.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import field_season_data as data
import field_season_events as events_mod
import field_season_figures as figures

STORY = (
    "Read top to bottom on the same date axis: Sentinel-2 NDVI shows when the "
    "canopy builds and senesces, the temperature band and cumulative GDD show "
    "the heat that drove it, and daily rain shows the water supply. The CDL "
    "lane names the crop the season belongs to and the rotation it sits in."
)
CAVEAT = (
    "NDVI is a boundary-masked field mean from Sentinel-2 only; it is not a "
    "yield estimate and gaps are acquisition gaps, not crop stress. Small "
    "fields resolve to few 10 m pixels, so a scene-level jump can be a "
    "mixed-pixel or cloud-edge effect rather than a real growth spurt. Weather "
    "is the NASA POWER 0.5° x 0.625° grid cell containing the field centroid, "
    "not an on-farm gauge. CDL is an annual 30 m classification, so the crop is "
    "constant across the season and a field-year with a split signature shows "
    "both crops in the composition line."
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--grower", help="grower slug, e.g. il-dekalb-grower")
    p.add_argument("--farm", help="farm slug, e.g. dekalb-demo-farm")
    p.add_argument("--field", help="field label (IL-05) or field slug (osm-...)")
    p.add_argument("--year", type=int, help="growing season / CDL year")
    p.add_argument("--start", default="04-01", help="season start month-day (default 04-01)")
    p.add_argument("--end", default="10-31", help="season end month-day (default 10-31)")
    p.add_argument("--all-fields", action="store_true", help="render every field of the farm for --year")
    p.add_argument("--list", action="store_true", help="print the field x season matrix and exit")
    p.add_argument("--output-dir", help="output directory (default: <runtime>/data-pipeline/eda/field-season)")
    p.add_argument("--dpi", type=int, default=200, help="figure DPI (default 200)")
    return p.parse_args(argv)


def default_output_dir(root: Path) -> Path:
    return root / "eda" / "field-season"


def print_matrix(ctx: data.FarmContext) -> None:
    matrix = data.available_seasons(ctx)
    if matrix.empty:
        raise SystemExit(f"no field-year rows with both CDL and Sentinel data for {ctx.farm_slug}")
    print(f"\n{ctx.farm_slug} — {ctx.display_name} ({ctx.state})")
    print(f"  {len(ctx.fields)} fields, CDL years {', '.join(str(y) for y in data.cdl_years(ctx))}")
    print(f"  {'field':8} {'acres':>7}  {'year':4}  {'crop':18} {'cdl%':>5}  {'s2 scenes':>9}")
    for _, r in matrix.iterrows():
        print(
            f"  {r['field_label']:8} {r['acres']:7.1f}  {int(r['year']):4}  "
            f"{r['crop']:18} {r['crop_pct']:5.1f}  {int(r['sentinel_scenes']):9d}"
        )
    print()


def build_one(ctx: data.FarmContext, field_row: pd.Series, year: int,
              start_md: str, end_md: str) -> dict:
    start, end = data.season_window(year, start_md, end_md)
    field_dir = Path(field_row["field_dir"])
    boundary = Path(field_row["boundary"])

    ndvi = data.ndvi_series(field_dir, boundary, year, start, end)
    weather = data.weather_series(field_dir, start, end)
    crop = data.cdl_crop_year(ctx, str(field_row["field_slug"]), year)
    lane = data.cdl_lane(ctx, str(field_row["field_slug"]), year)

    peak = ndvi.loc[ndvi["ndvi_mean"].idxmax()]
    series = pd.merge(
        ndvi[["date", "ndvi_mean", "ndvi_median", "pixels", "source"]],
        weather[["date", "T2M", "T2M_MAX", "T2M_MIN", "precip_mm", "gdd", "gdd_cum", "precip_cum"]],
        on="date",
        how="outer",
    ).sort_values("date")
    series["date"] = pd.to_datetime(series["date"]).dt.date

    return {
        "start": start,
        "end": end,
        "ndvi": ndvi,
        "weather": weather,
        "crop": crop,
        "lane": lane,
        "series": series,
        "record": {
            "field_label": field_row["field_label"],
            "field_slug": field_row["field_slug"],
            "acres": field_row.get("area_acres"),
            "year": year,
            "season": {"start": start.isoformat(), "end": end.isoformat()},
            "crop": crop["crop_name"],
            "crop_code": crop.get("crop_code"),
            "crop_pct": crop.get("crop_pct"),
            "crop_composition": crop.get("composition", []),
            "ndvi_scenes": int(len(ndvi)),
            "ndvi_peak": {"date": str(peak["date"]), "value": round(float(peak["ndvi_mean"]), 4),
                          "source": "sentinel-2"},
            "weather_days": int(len(weather)),
            "gdd_total": round(float(weather["gdd_cum"].iloc[-1]), 1),
            "precip_total_mm": round(float(weather["precip_cum"].iloc[-1]), 1),
            "sensors": {"ndvi": "sentinel-2", "weather": "nasa-power", "crop": "usda-cdl"},
        },
    }


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    root = data.pipeline_root()

    if not args.grower or not args.farm:
        raise SystemExit("--grower and --farm are required (try --list after naming both)")
    ctx = data.load_farm(args.grower, args.farm, root)

    if args.list:
        print_matrix(ctx)
        return 0

    if args.year is None:
        raise SystemExit("--year is required")
    if args.year not in data.cdl_years(ctx):
        raise SystemExit(
            f"no CDL table for {args.year} in {ctx.farm_slug}; available: "
            f"{', '.join(str(y) for y in data.cdl_years(ctx))}"
        )

    skipped: list[dict] = []
    if args.all_fields:
        targets = []
        for _, r in ctx.fields.iterrows():
            try:
                data.cdl_crop_year(ctx, str(r["field_slug"]), args.year)
            except SystemExit as exc:
                skipped.append({"field_label": r["field_label"], "year": args.year,
                                "reason": str(exc).splitlines()[0]})
                print(f"  skip   {r['field_label']}: {str(exc).splitlines()[0]}", flush=True)
                continue
            targets.append(r)
    elif args.field:
        targets = [data.resolve_field(ctx, args.field)]
    else:
        raise SystemExit("choose a field with --field, or pass --all-fields")

    out_dir = Path(args.output_dir).expanduser() if args.output_dir else default_output_dir(root)
    fig_dir = out_dir / "figures"
    table_dir = out_dir / "tables"
    fig_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    dashboards = []
    for field_row in targets:
        label = field_row["field_label"]
        print(f"  render {label} ({field_row['field_slug']}) {args.year}", flush=True)
        try:
            bundle = build_one(ctx, field_row, args.year, args.start, args.end)
        except SystemExit as exc:
            if not args.all_fields:
                raise
            skipped.append({"field_label": label, "year": args.year, "reason": str(exc).splitlines()[0]})
            print(f"  skip   {label}: {str(exc).splitlines()[0]}", flush=True)
            continue
        record = bundle["record"]
        season_events = events_mod.derive_events(bundle["weather"], bundle["ndvi"])
        caption = events_mod.caption_lines(season_events, bundle["crop"], bundle["weather"])
        record["events"] = season_events
        record["caption"] = " ".join(caption)

        stem = f"{label}_{args.year}_field-season"
        fig_path = fig_dir / f"{stem}.png"
        series_path = table_dir / f"{stem}_series.csv"
        sidecar_path = out_dir / "dashboards" / f"{stem}.json"
        sidecar_path.parent.mkdir(parents=True, exist_ok=True)

        figures.render_dashboard(
            path=fig_path,
            farm_name=ctx.display_name,
            field_label=label,
            field_slug=field_row["field_slug"],
            acres=field_row.get("area_acres"),
            year=args.year,
            start=bundle["start"],
            end=bundle["end"],
            ndvi=bundle["ndvi"],
            weather=bundle["weather"],
            crop=bundle["crop"],
            lane=bundle["lane"],
            season_events=season_events,
            caption=caption,
        )
        bundle["series"].to_csv(series_path, index=False)

        record["figure"] = str(fig_path.relative_to(out_dir))
        record["series_table"] = str(series_path.relative_to(out_dir))
        record["story"] = STORY
        record["caveat"] = CAVEAT
        sidecar_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        dashboards.append(record)

    rendered = len(dashboards)
    manifest_path = out_dir / "manifest.json"
    existing: list[dict] = []
    existing_skipped: list[dict] = []
    if manifest_path.exists():
        try:
            previous = json.loads(manifest_path.read_text(encoding="utf-8"))
            existing = previous.get("dashboards", [])
            existing_skipped = previous.get("skipped", [])
        except json.JSONDecodeError:
            existing, existing_skipped = [], []

    def key(rec: dict) -> tuple:
        return (rec.get("farm"), rec.get("field_label"), rec.get("year"))

    merged = {key(r): r for r in existing if r.get("farm")}
    for rec in dashboards:
        rec["farm"] = ctx.farm_slug
        merged[(ctx.farm_slug, rec["field_label"], rec["year"])] = rec
    dashboards = sorted(merged.values(), key=lambda r: (str(r.get("farm")), str(r.get("field_label")), r.get("year", 0)))

    # A skip belongs to the farm that produced it and disappears if that
    # field-year is rendered successfully on a later run.
    merged_skips = {key(r): r for r in existing_skipped if r.get("farm")}
    for rec in skipped:
        rec["farm"] = ctx.farm_slug
        merged_skips[(ctx.farm_slug, rec["field_label"], rec["year"])] = rec
    for rec in dashboards:
        merged_skips.pop(key(rec), None)
    skipped = sorted(merged_skips.values(), key=lambda r: (str(r.get("farm")), str(r.get("field_label")), r.get("year", 0)))

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "runtime_root": str(root),
        "grower": ctx.grower_slug,
        "farm": ctx.farm_slug,
        "farm_name": ctx.display_name,
        "state": ctx.state,
        "season_window": {"start_md": args.start, "end_md": args.end},
        "sources": {
            "ndvi": "Sentinel-2 L2A NDVI rasters under fields/<id>/satellite/sentinel/<year>/",
            "weather": "fields/<id>/weather/daily_weather.csv (NASA POWER)",
            "crop": "derived/tables/<farm>_<year>_cdl.csv (USDA CDL)",
        },
        "maturity": "pilot: Sentinel-2 only, single season, no yield or soil layers",
        "contains_multiple_farms": len({r.get("farm") for r in dashboards}) > 1,
        "skipped": skipped,
        "figure_contract": (
            "rows 1-3 share one date axis; row 4 is a CDL year lane in the same "
            "frame column; NDVI is boundary-masked; weather is the containing "
            "POWER grid cell; crop colours follow the CDL class palette"
        ),
        "dashboards": dashboards,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"\n{rendered} dashboard(s) rendered -> {out_dir}")
    if skipped:
        print(f"  {len(skipped)} field(s) skipped (see manifest.json 'skipped')")
    print(f"  manifest now lists {len(dashboards)} dashboard(s), {len(dashboards)} PNG(s) and CSV(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
