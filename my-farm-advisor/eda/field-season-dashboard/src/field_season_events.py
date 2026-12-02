"""Deterministic seasonal-event detection and caption generation.

The dashboard is descriptive: no model, no threshold tuned per field. Every
sentence it prints comes from one of the rules below, so two runs on the same
inputs produce the same caption and a reader can audit the claim.

Events detected inside the selected season window:

  * NDVI peak (the scene maximum, already marked on the plot)
  * longest rain-free run (daily rain < 1 mm), at least 10 days
  * heat days (daily TMAX >= 35 °C) and the hottest day
  * heaviest rain day, when it reaches 15 mm
  * last spring frost and first autumn frost (TMIN <= 0 °C)

Thresholds are agronomic rules of thumb for the US Corn Belt, not universal
truths; they are named here so a reader can disagree with the cut-off rather
than with a black box.
"""

from __future__ import annotations

from datetime import date

import pandas as pd

DRY_DAY_MM = 1.0
DRY_MIN_DAYS = 10
HEAT_C = 35.0
HEAVY_RAIN_MM = 15.0
FROST_C = 0.0


def _runs(mask: list[bool]) -> list[tuple[int, int]]:
    """Return (start_index, length) for every consecutive True run."""
    runs: list[tuple[int, int]] = []
    start = None
    for i, flag in enumerate(mask):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            runs.append((start, i - start))
            start = None
    if start is not None:
        runs.append((start, len(mask) - start))
    return runs


def _d(value) -> str:
    return pd.Timestamp(value).date().isoformat()


def derive_events(weather: pd.DataFrame, ndvi: pd.DataFrame) -> dict:
    """Extract named seasonal events from the aligned weather/NDVI series."""
    w = weather.sort_values("date").reset_index(drop=True)
    events: dict = {}

    peak_idx = int(ndvi["ndvi_mean"].to_numpy().argmax())
    events["ndvi_peak"] = {
        "date": str(pd.Timestamp(ndvi["date"].iloc[peak_idx]).date()),
        "value": round(float(ndvi["ndvi_mean"].iloc[peak_idx]), 3),
    }
    # Green-up = first scene at or above a third of the peak, a conservative
    # "canopy is established" marker rather than a fixed NDVI threshold.
    threshold = events["ndvi_peak"]["value"] / 3.0
    green = ndvi[ndvi["ndvi_mean"] >= threshold]
    events["green_up"] = (
        {"date": str(pd.Timestamp(green["date"].iloc[0]).date()),
         "value": round(float(green["ndvi_mean"].iloc[0]), 3)}
        if not green.empty else None
    )

    rain = w["precip_mm"].fillna(0.0).to_numpy()
    dates = w["date"].tolist()

    # Longest rain-free run. A run of 1 mm days is still "rain-free" in the
    # agronomic sense; the caption quotes the total so the cut-off is visible.
    runs = _runs([r < DRY_DAY_MM for r in rain])
    if runs:
        start, length = max(runs, key=lambda item: item[1])
        if length >= DRY_MIN_DAYS:
            events["dry_spell"] = {
                "start": _d(dates[start]),
                "end": _d(dates[start + length - 1]),
                "days": int(length),
                "rain_mm": round(float(rain[start : start + length].sum()), 1),
            }

    tmax = w["T2M_MAX"].to_numpy()
    hot = [float(t) >= HEAT_C for t in tmax]
    if any(hot):
        hottest = int(pd.Series(tmax).idxmax())
        hot_runs = _runs(hot)
        longest = max(hot_runs, key=lambda item: item[1]) if hot_runs else None
        events["heat"] = {
            "days": int(sum(hot)),
            "max_c": round(float(tmax[hottest]), 1),
            "max_date": _d(dates[hottest]),
            "longest_run": int(longest[1]) if longest else 0,
            "run_start": _d(dates[longest[0]]) if longest else None,
            "run_end": _d(dates[longest[0] + longest[1] - 1]) if longest else None,
        }

    heaviest = int(pd.Series(rain).idxmax())
    if float(rain[heaviest]) >= HEAVY_RAIN_MM:
        events["heavy_rain"] = {"date": _d(dates[heaviest]), "mm": round(float(rain[heaviest]), 1)}

    tmin = w["T2M_MIN"].to_numpy()
    years = {pd.Timestamp(d).year for d in dates}
    year = min(years)
    spring_cut = date(year, 7, 1)
    fall_start = date(year, 8, 1)
    spring = [d for d, t in zip(dates, tmin) if float(t) <= FROST_C and pd.Timestamp(d).date() < spring_cut]
    fall = [d for d, t in zip(dates, tmin) if float(t) <= FROST_C and pd.Timestamp(d).date() >= fall_start]
    if spring or fall:
        events["frost"] = {
            "last_spring": _d(spring[-1]) if spring else None,
            "first_fall": _d(fall[0]) if fall else None,
        }

    return events


def caption_lines(events: dict, crop: dict, weather: pd.DataFrame, limit: int = 165) -> list[str]:
    """Short generated captions for the figure footer and the manifest.

    Order follows the season: canopy, water, heat, extreme rain, frost, totals.
    Every clause is suppressed when its event is absent, so a wet, cool season
    gets a short caption instead of a padded one.
    """
    clauses: list[str] = []
    peak = events.get("ndvi_peak")
    if peak:
        clauses.append(f"Canopy peaked at {peak['value']:.2f} NDVI on {_pretty(peak['date'])}.")

    dry = events.get("dry_spell")
    if dry:
        clauses.append(
            f"{dry['days']}-day run under 1 mm/day, {_pretty(dry['start'])} to {_pretty(dry['end'])} "
            f"({dry['rain_mm']:.1f} mm total)."
        )

    heat = events.get("heat")
    if heat:
        days = f"{heat['days']} day" + ("" if heat["days"] == 1 else "s")
        clause = f"{days} at or above {HEAT_C:.0f} °C, hottest {heat['max_c']:.1f} °C on {_pretty(heat['max_date'])}"
        if heat["longest_run"] >= 3:
            clause += f"; {heat['longest_run']}-day hot spell from {_pretty(heat['run_start'])}"
        clauses.append(clause + ".")

    heavy = events.get("heavy_rain")
    if heavy:
        clauses.append(f"Heaviest rain {heavy['mm']:.1f} mm on {_pretty(heavy['date'])}.")

    frost = events.get("frost")
    if frost and frost.get("last_spring"):
        clauses.append(f"Last frost {_pretty(frost['last_spring'])}.")
    if frost and frost.get("first_fall"):
        clauses.append(f"First autumn frost {_pretty(frost['first_fall'])}.")

    gdd = float(weather["gdd_cum"].iloc[-1])
    rain_total = float(weather["precip_cum"].iloc[-1])
    clauses.append(f"Season totals {gdd:,.0f} GDD and {rain_total:,.0f} mm rain.")

    # Wrap into at most two lines at the figure width; the caption is prose,
    # not a table, so a hard character budget beats a layout surprise.
    lines: list[str] = []
    current = ""
    for clause in clauses:
        candidate = f"{current} {clause}".strip()
        if len(candidate) <= limit or not current:
            current = candidate
        else:
            lines.append(current)
            current = clause
    if current:
        lines.append(current)
    return lines


_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _pretty(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {_MONTHS[d.month - 1]}"
