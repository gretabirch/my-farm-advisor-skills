"""Loaders for the field-season dashboard.

Reads one field and one growing season out of the approved runtime tree
(``DATA_PIPELINE_DATA_ROOT/data-pipeline``) and returns the three aligned
series the dashboard draws:

  * NDVI per Sentinel acquisition, averaged over the field footprint
  * daily weather for the season window
  * CDL crop composition for the selected field-year, plus the crop lane

Nothing here writes files; ``run_field_season_dashboard.py`` owns output paths.

Source policy:
  * NDVI comes from Sentinel-2 scenes only. Each scene folder under
    ``satellite/sentinel/<year>/sentinel_<YYYYMMDD>`` carries a
    ``sentinel_<YYYYMMDD>_ndvi.tif`` written by the pipeline. A Landsat scene
    is never substituted, and a season with no Sentinel acquisitions fails
    rather than rendering an empty panel.
  * The crop for the selected field-year comes from the farm CDL tables
    (``derived/tables/<farm>_<year>_cdl.csv``). There is no fallback: a
    field-year without CDL rows is an error, because the dashboard exists to
    annotate a season with a known crop.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ACRE_M2 = 4046.8564224
STATE_ABBR = {
    "17": "IL", "18": "IN", "19": "IA", "20": "KS", "26": "MI", "27": "MN",
    "29": "MO", "31": "NE", "38": "ND", "39": "OH", "46": "SD", "55": "WI",
}
SCENE_RE = re.compile(r"^sentinel_(\d{8})$")


# --------------------------------------------------------------------------
# path resolution
# --------------------------------------------------------------------------

def pipeline_root() -> Path:
    raw = os.environ.get("DATA_PIPELINE_DATA_ROOT", "~/my-farm-advisor-runtime")
    root = Path(raw).expanduser() / "data-pipeline"
    if not root.is_dir():
        raise SystemExit(
            f"runtime pipeline tree not found at {root}\n"
            "Set DATA_PIPELINE_DATA_ROOT to the directory containing data-pipeline/."
        )
    return root


@dataclass
class FarmContext:
    """Resolved farm paths plus the field list with display labels."""

    root: Path
    grower_slug: str
    farm_slug: str
    farm_dir: Path
    state: str
    fields: pd.DataFrame = field(default_factory=pd.DataFrame)

    @property
    def table_prefix(self) -> str:
        """Prefix the pipeline used for this farm's derived tables.

        The pipeline shortens long slugs (``dekalb-demo-farm`` -> ``dekalb_demo``),
        so read the prefix off the CDL filenames instead of re-deriving it.
        """
        tables = self.farm_dir / "derived" / "tables"
        prefixes: dict[str, int] = {}
        for p in tables.glob("*_cdl.csv") if tables.is_dir() else []:
            m = re.match(r"^(.*)_\d{4}_cdl\.csv$", p.name)
            if m:
                prefixes[m.group(1)] = prefixes.get(m.group(1), 0) + 1
        if prefixes:
            return max(prefixes.items(), key=lambda kv: kv[1])[0]
        suffix = "-demo-farm" if self.farm_slug.endswith("-demo-farm") else "-farm"
        base = self.farm_slug[: -len(suffix)] if self.farm_slug.endswith(suffix) else self.farm_slug
        return base.replace("-", "_")

    @property
    def display_name(self) -> str:
        meta = self.farm_dir / "farm.json"
        if meta.exists():
            try:
                return json.loads(meta.read_text()).get("display_name") or self.farm_slug
            except json.JSONDecodeError:
                pass
        return self.farm_slug


def load_farm(grower_slug: str, farm_slug: str, root: Path | None = None) -> FarmContext:
    root = root or pipeline_root()
    farm_dir = root / "growers" / grower_slug / "farms" / farm_slug
    if not farm_dir.is_dir():
        raise SystemExit(f"farm not found: {farm_dir}")

    meta = farm_dir / "farm.json"
    state = ""
    if meta.exists():
        try:
            state = str(json.loads(meta.read_text()).get("state") or "").upper()
        except json.JSONDecodeError:
            state = ""
    if not state:
        state = grower_slug.split("-")[0].upper()

    ins = [p for p in (farm_dir / "fields").iterdir() if p.is_dir()]
    rows = []
    for d in ins:
        bnd = d / "boundary" / "field_boundary.geojson"
        area = None
        if bnd.exists():
            area = _boundary_area_acres(bnd)
        rows.append({"field_id": d.name, "field_slug": d.name, "area_acres": area,
                     "field_dir": str(d), "boundary": str(bnd)})
    fields = pd.DataFrame(rows).sort_values("area_acres", ascending=False).reset_index(drop=True)
    # label by descending area, matching the EDA subskill: NE-01 is the biggest
    fields["field_label"] = [f"{state}-{i:02d}" for i in range(1, len(fields) + 1)]
    return FarmContext(root=root, grower_slug=grower_slug, farm_slug=farm_slug,
                       farm_dir=farm_dir, state=state, fields=fields)


def _boundary_area_acres(path: Path) -> float | None:
    try:
        import geopandas as gpd

        g = gpd.read_file(path)
        return round(float(g.to_crs(6933).geometry.area.sum() / ACRE_M2), 2)
    except Exception:
        return None


def resolve_field(ctx: FarmContext, key: str) -> pd.Series:
    """Accept a field slug (``osm-...``) or a display label (``IL-05``)."""
    key = key.strip()
    hit = ctx.fields[(ctx.fields["field_slug"] == key) | (ctx.fields["field_label"] == key.upper())]
    if hit.empty and key.isdigit():  # allow --field 5
        hit = ctx.fields[ctx.fields["field_label"].str.endswith(f"-{int(key):02d}")]
    if hit.empty:
        known = ", ".join(ctx.fields["field_label"].head(6))
        raise SystemExit(f"field {key!r} not in {ctx.farm_slug}; try one of: {known}, ...")
    return hit.iloc[0]


# --------------------------------------------------------------------------
# season window
# --------------------------------------------------------------------------

def season_window(year: int, start_md: str = "04-01", end_md: str = "10-31") -> tuple[date, date]:
    """Growing-season window; defaults follow the CDL crop calendar (Apr-Oct)."""
    start = date.fromisoformat(f"{year}-{start_md}")
    end = date.fromisoformat(f"{year}-{end_md}")
    if end <= start:
        raise SystemExit(f"season end {end} is not after start {start}")
    return start, end


# --------------------------------------------------------------------------
# NDVI (Sentinel-2 only)
# --------------------------------------------------------------------------

def sentinel_scene_dates(field_dir: Path, year: int) -> list[date]:
    base = field_dir / "satellite" / "sentinel" / str(year)
    if not base.is_dir():
        return []
    out = []
    for d in sorted(base.iterdir()):
        m = SCENE_RE.match(d.name)
        if m and d.is_dir():
            out.append(date(int(m.group(1)[:4]), int(m.group(1)[4:6]), int(m.group(1)[6:])))
    return out


def _field_mean_ndvi(tif: Path, boundary: Path) -> tuple[float, float, int] | None:
    """Mask the scene to the field boundary and return mean, median, pixel count."""
    import geopandas as gpd
    import rasterio
    from rasterio.features import geometry_mask

    if not tif.exists() or not boundary.exists():
        return None
    with rasterio.open(tif) as ds:
        band = ds.read(1, masked=True)
        g = gpd.read_file(boundary)
        if g.crs and ds.crs and str(g.crs).lower() != str(ds.crs).lower():
            g = g.to_crs(ds.crs)
        mask = geometry_mask([geom.__geo_interface__ for geom in g.geometry],
                             out_shape=band.shape, transform=ds.transform,
                             invert=True, all_touched=False)
        if not mask.any():
            return None
        values = band.filled(np.nan)[mask]
        values = values[np.isfinite(values)]
        if values.size == 0:
            return None
        return float(values.mean()), float(np.median(values)), int(values.size)


def ndvi_series(field_dir: Path, boundary: Path, year: int,
                start: date, end: date) -> pd.DataFrame:
    rows, missing = [], []
    for d in sentinel_scene_dates(field_dir, year):
        if not (start <= d <= end):
            continue
        tif = field_dir / "satellite" / "sentinel" / str(year) / f"sentinel_{d:%Y%m%d}" / \
            f"sentinel_{d:%Y%m%d}_ndvi.tif"
        stats = _field_mean_ndvi(tif, boundary)
        if stats is None:
            missing.append(d.isoformat())
            continue
        mean, median, n = stats
        rows.append({"date": d, "ndvi_mean": round(mean, 4), "ndvi_median": round(median, 4),
                     "pixels": n, "source": "sentinel-2", "raster": str(tif)})
    if missing:
        print(f"  warn  {len(missing)} scene(s) without a usable NDVI raster: {', '.join(missing)}")
    if not rows:
        raise SystemExit(
            f"no Sentinel-2 NDVI scenes for {field_dir.name} in {year} "
            f"({start} to {end}); the dashboard will not substitute another sensor"
        )
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["days_after_start"] = [(d - start).days for d in df["date"]]
    return df


# --------------------------------------------------------------------------
# daily weather
# --------------------------------------------------------------------------

WEATHER_COLUMNS = ("date", "T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN", "RH2M")


def weather_series(field_dir: Path, start: date, end: date, gdd_base_c: float = 10.0) -> pd.DataFrame:
    path = field_dir / "weather" / "daily_weather.csv"
    if not path.exists():
        raise SystemExit(f"daily_weather.csv missing for {field_dir.name} ({path})")
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df = df[(df["date"] >= start) & (df["date"] <= end)].copy()
    if df.empty:
        raise SystemExit(f"daily_weather.csv for {field_dir.name} has no rows in {start}..{end}")
    df["precip_mm"] = df["PRECTOTCORR"].fillna(0.0).clip(lower=0.0)
    # Use the same series the temperature panel draws (POWER T2M) so the GDD
    # line and the daily mean line tell one story instead of two.
    df["gdd"] = (df["T2M"] - gdd_base_c).clip(lower=0.0).fillna(0.0)
    df["gdd_cum"] = df["gdd"].cumsum()
    df["precip_cum"] = df["precip_mm"].cumsum()
    return df.sort_values("date").reset_index(drop=True)


# --------------------------------------------------------------------------
# CDL crop-year
# --------------------------------------------------------------------------

def cdl_years(ctx: FarmContext) -> list[int]:
    years = []
    for p in (ctx.farm_dir / "derived" / "tables").glob(f"{ctx.table_prefix}_*_cdl.csv"):
        m = re.search(r"_(\d{4})_cdl\.csv$", p.name)
        if m:
            years.append(int(m.group(1)))
    return sorted(set(years))


def cdl_year_table(ctx: FarmContext, year: int) -> pd.DataFrame:
    path = ctx.farm_dir / "derived" / "tables" / f"{ctx.table_prefix}_{year}_cdl.csv"
    if not path.exists():
        raise SystemExit(f"CDL table missing for {year}: {path}")
    return pd.read_csv(path)


def cdl_crop_year(ctx: FarmContext, field_id: str, year: int) -> dict:
    """Crop composition for one field-year. CDL is the only accepted source."""
    table = cdl_year_table(ctx, year)
    if "field_id" not in table or table.empty:
        raise SystemExit(f"CDL table for {year} has no field_id column")
    rows = table[table["field_id"].astype(str) == str(field_id)]
    if rows.empty:
        raise SystemExit(
            f"no CDL rows for field {field_id} in {year}; the dashboard cannot "
            "label the season without a crop-year record"
        )
    rows = rows.sort_values("pct", ascending=False)
    top = rows.iloc[0]
    return {
        "year": year,
        "crop_name": str(top["crop_name"]),
        "crop_code": int(top["crop_code"]) if pd.notna(top.get("crop_code")) else None,
        "crop_pct": round(float(top["pct"]), 1),
        "composition": [
            {"crop": str(r["crop_name"]), "pct": round(float(r["pct"]), 1)}
            for _, r in rows.iterrows()
        ],
        "source": "cdl",
    }


def cdl_lane(ctx: FarmContext, field_id: str, selected_year: int) -> pd.DataFrame:
    rows = []
    for y in cdl_years(ctx):
        try:
            crop = cdl_crop_year(ctx, field_id, y)
        except SystemExit:
            continue
        rows.append({"year": y, "crop_name": crop["crop_name"], "crop_pct": crop["crop_pct"],
                     "selected": y == selected_year})
    if not rows:
        raise SystemExit(f"no CDL history for field {field_id}")
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# listing helper
# --------------------------------------------------------------------------

def available_seasons(ctx: FarmContext) -> pd.DataFrame:
    """Field x season matrix: crop from CDL, Sentinel scene count in the window."""
    rows = []
    for _, f in ctx.fields.iterrows():
        fd = Path(f["field_dir"])
        for y in cdl_years(ctx):
            try:
                crop = cdl_crop_year(ctx, f["field_slug"], y)
            except SystemExit:
                continue
            start, end = season_window(y)
            scenes = len([d for d in sentinel_scene_dates(fd, y) if start <= d <= end])
            rows.append({"field_label": f["field_label"], "field_slug": f["field_slug"],
                         "acres": f["area_acres"], "year": y, "crop": crop["crop_name"],
                         "crop_pct": crop["crop_pct"], "sentinel_scenes": scenes})
    return pd.DataFrame(rows)
