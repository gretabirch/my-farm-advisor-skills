"""Static renderer for the field-season mini-dashboard.

One figure per field-year. Three stacked panels share the same season window
(``x`` = date), so the NDVI response can be read straight down against the
weather that drove it:

  row 1  NDVI per Sentinel-2 acquisition (field mean, boundary-masked)
  row 2  air temperature band + daily mean, with cumulative GDD
  row 3  daily precipitation, with cumulative precipitation
  row 4  CDL crop-year lane (dominant crop per year, selected year boxed)

Rows 1-3 share a date axis one-to-one. Row 4 is an annual record, so it is
drawn as one cell per CDL year in the same frame column rather than pretending
crops change within the season.

No map is drawn here: this dashboard is about the shape of a season, not the
shape of the field.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

# Okabe-Ito survives greyscale printing and colour-vision deficiency.
INK = "#111827"
MUTED = "#6B7280"
GRID = "#D1D5DB"
NDVI_GREEN = "#2E7D32"
TEMP_MEAN = "#B2182B"
TEMP_BAND = "#F4A582"
GDD_LINE = "#4D4D4D"
PRECIP_BAR = "#4292C6"
PRECIP_CUM = "#08519C"

# Official-ish CDL class colours. Unknown codes fall back to a stable hash so a
# crop never changes colour between two runs.
CROP_COLORS = {
    "Corn": "#FFD300",
    "Soybeans": "#267000",
    "Winter Wheat": "#A57000",
    "Spring Wheat": "#D7B500",
    "Durum Wheat": "#896054",
    "Barley": "#E2007C",
    "Oats": "#A05989",
    "Sorghum": "#FF9E0A",
    "Cotton": "#FF2626",
    "Rice": "#00A8E2",
    "Alfalfa": "#FFA8BB",
    "Other Hay/Non Alfalfa": "#B5CC72",
    "Grass/Pasture": "#E8FFBF",
    "Fallow/Idle Cropland": "#BFBF77",
    "Developed/Open Space": "#999999",
    "Water": "#3333FF",
    "Woodland": "#7A9A01",
    "Deciduous Forest": "#008000",
    "Evergreen Forest": "#006600",
    "Shrubland": "#C6D69E",
    "Wetlands": "#7FA9CF",
}
FALLBACK_COLORS = ["#8C6D31", "#B58900", "#6B7A8F", "#A05195", "#5F7F4F"]


def crop_color(name: str) -> str:
    if name in CROP_COLORS:
        return CROP_COLORS[name]
    # Stable across processes: Python's str hash is salted, so sum bytes.
    idx = sum(name.encode("utf-8")) % len(FALLBACK_COLORS)
    return FALLBACK_COLORS[idx]


def readable_ink(hex_color: str) -> str:
    """Black or white text, whichever contrasts with the crop swatch."""
    r, g, b = (int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "#111827" if luminance > 0.55 else "#FFFFFF"


def heading_ink(hex_color: str) -> str:
    """Darkened crop colour for text on white, so pale CDL classes stay legible."""
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    scale = 0.55 if luminance > 0.6 else 0.8
    return "#%02X%02X%02X" % (int(r * scale), int(g * scale), int(b * scale))


def setup_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 200,
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.titleweight": "bold",
            "axes.labelsize": 9,
            "axes.edgecolor": "#374151",
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.5,
            "grid.alpha": 0.7,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "legend.frameon": False,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.bbox": "tight",
        }
    )


def _month_ticks(ax, start, end) -> None:
    ax.set_xlim(pd.Timestamp(start), pd.Timestamp(end))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.tick_params(axis="x", length=3, width=0.7)


def _panel_title(ax, text: str) -> None:
    ax.set_title(text, loc="left", fontsize=9.5, color=INK, pad=4)


def _thin(ax) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def render_dashboard(
    *,
    path: Path,
    farm_name: str,
    field_label: str,
    field_slug: str,
    acres: float | None,
    year: int,
    start,
    end,
    ndvi: pd.DataFrame,
    weather: pd.DataFrame,
    crop: dict,
    lane: pd.DataFrame,
    season_events: dict,
    caption: list[str],
) -> None:
    setup_style()

    fig = plt.figure(figsize=(13.2, 10.6))
    grid = fig.add_gridspec(
        5,
        1,
        height_ratios=[3.1, 1.9, 1.4, 1.0, 0.62],
        hspace=0.34,
        left=0.075,
        right=0.925,
        top=0.86,
        bottom=0.045,
    )
    ax_ndvi = fig.add_subplot(grid[0])
    ax_temp = fig.add_subplot(grid[1], sharex=ax_ndvi)
    ax_precip = fig.add_subplot(grid[2], sharex=ax_ndvi)
    ax_crop = fig.add_subplot(grid[3])
    ax_caption = fig.add_subplot(grid[4])
    ax_caption.axis("off")

    # ---------------------------------------------------------------- header
    fig.text(
        0.075,
        0.955,
        f"{field_label} · {year} growing season",
        fontsize=18,
        fontweight="bold",
        color=INK,
        va="top",
    )
    sub_bits = [farm_name, field_slug]
    if acres:
        sub_bits.append(f"{acres:,.0f} ac")
    sub_bits.append(f"{start:%d %b} – {end:%d %b %Y}")
    fig.text(0.075, 0.912, "  ·  ".join(sub_bits), fontsize=9.5, color=MUTED, va="top")

    dominant_pct = crop.get("crop_pct")
    fig.text(
        0.925,
        0.955,
        f"CDL {year}: {crop['crop_name']}" + (f" ({dominant_pct:.1f}% of pixels)" if dominant_pct else ""),
        fontsize=11,
        fontweight="bold",
        color=heading_ink(crop_color(crop["crop_name"])),
        ha="right",
        va="top",
    )
    fig.text(
        0.925,
        0.925,
        f"{len(ndvi)} Sentinel-2 scenes  ·  {len(weather)} weather days",
        fontsize=9,
        color=MUTED,
        ha="right",
        va="top",
    )

    # ------------------------------------------------------------------ NDVI
    dts = pd.to_datetime(ndvi["date"])
    ax_ndvi.plot(dts, ndvi["ndvi_mean"], color=NDVI_GREEN, lw=1.6, zorder=3)
    sizes = np.clip(ndvi["pixels"].to_numpy() / 60.0, 22, 90)
    ax_ndvi.scatter(dts, ndvi["ndvi_mean"], s=sizes, color=NDVI_GREEN, edgecolor="white",
                    linewidth=0.8, zorder=4)
    if "ndvi_median" in ndvi:
        ax_ndvi.plot(dts, ndvi["ndvi_median"], color=NDVI_GREEN, lw=1, ls="--",
                     alpha=0.55, zorder=2)

    peak_i = int(np.argmax(ndvi["ndvi_mean"].to_numpy()))
    peak_date = dts.iloc[peak_i]
    peak_val = float(ndvi["ndvi_mean"].iloc[peak_i])
    ax_ndvi.annotate(
        f"peak {peak_val:.2f}\n{peak_date:%d %b}",
        xy=(peak_date, peak_val),
        xytext=(8, 10),
        textcoords="offset points",
        fontsize=8,
        color=INK,
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
    )
    ax_ndvi.set_ylim(0, 1)
    ax_ndvi.set_ylabel("NDVI\n(field mean)")
    _panel_title(ax_ndvi, "Vegetation response — Sentinel-2 NDVI, masked to the field boundary")
    ax_ndvi.legend(
        handles=[
            Line2D([0], [0], color=NDVI_GREEN, lw=1.6, marker="o", ms=4, label="scene mean"),
            Line2D([0], [0], color=NDVI_GREEN, lw=1, ls="--", alpha=0.7, label="scene median"),
        ],
        loc="lower right",
        ncol=2,
    )
    _thin(ax_ndvi)
    ax_ndvi.tick_params(labelbottom=False)

    # ------------------------------------------------------- temperature + GDD
    wdates = pd.to_datetime(weather["date"])
    ax_temp.fill_between(wdates, weather["T2M_MIN"], weather["T2M_MAX"], color=TEMP_BAND,
                         alpha=0.45, lw=0, label="daily min–max")
    ax_temp.plot(wdates, weather["T2M"], color=TEMP_MEAN, lw=1.2, label="daily mean")
    ax_temp.axhline(0, color="#9CA3AF", lw=0.7, ls=":")
    ax_temp.set_ylabel("Air temp\n(°C)")
    _panel_title(ax_temp, "Temperature and heat accumulation — NASA POWER daily weather")
    _thin(ax_temp)
    ax_temp.tick_params(labelbottom=False)

    ax_gdd = ax_temp.twinx()
    ax_gdd.plot(wdates, weather["gdd_cum"], color=GDD_LINE, lw=1.4, ls="-", label="cumulative GDD")
    ax_gdd.set_ylabel("Cumulative GDD\n(°C·day, base 10 °C)", color=GDD_LINE)
    ax_gdd.tick_params(axis="y", colors=GDD_LINE)
    ax_gdd.spines["top"].set_visible(False)
    ax_gdd.yaxis.set_major_locator(MaxNLocator(nbins=4))
    gdd_total = float(weather["gdd_cum"].iloc[-1])
    ax_gdd.set_ylim(0, max(gdd_total * 1.12, 100))
    heat = season_events.get("heat")
    heat_bit = ""
    if heat:
        heat_bit = f"{heat['days']} day" + ("" if heat["days"] == 1 else "s") + " ≥35 °C · "
    _panel_title(
        ax_temp,
        f"Temperature and heat accumulation — {heat_bit}season GDD {gdd_total:,.0f} °C·day (base 10 °C)",
    )
    handles = [
        Patch(facecolor=TEMP_BAND, alpha=0.55, label="daily min–max"),
        Line2D([0], [0], color=TEMP_MEAN, lw=1.2, label="daily mean"),
        Line2D([0], [0], color=GDD_LINE, lw=1.4, label="cumulative GDD"),
    ]
    if heat:
        handles.append(
            Line2D([0], [0], marker="v", linestyle="none", markerfacecolor="#7F0000",
                   markeredgecolor="none", markersize=5, label="days ≥35 °C")
        )
    ax_temp.legend(handles=handles, loc="upper left", ncol=4)

    # ------------------------------------------------------------- precip
    ax_precip.bar(wdates, weather["precip_mm"], width=0.85, color=PRECIP_BAR, alpha=0.85,
                  linewidth=0, label="daily precipitation")
    ax_precip.set_ylabel("Rain\n(mm/day)")
    _thin(ax_precip)
    ax_precip.tick_params(labelbottom=False)
    rain_total = float(weather["precip_cum"].iloc[-1])
    _panel_title(ax_precip, f"Water — daily precipitation (season total {rain_total:,.0f} mm)")
    ax_cum = ax_precip.twinx()
    ax_cum.plot(wdates, weather["precip_cum"], color=PRECIP_CUM, lw=1.3, label="cumulative precipitation")
    ax_cum.set_ylabel("Cumulative\n(mm)", color=PRECIP_CUM)
    ax_cum.tick_params(axis="y", colors=PRECIP_CUM)
    ax_cum.spines["top"].set_visible(False)
    ax_cum.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax_cum.set_ylim(0, max(rain_total * 1.12, 10))
    ax_precip.legend(
        handles=[
            Patch(facecolor=PRECIP_BAR, alpha=0.85, label="daily precipitation"),
            Line2D([0], [0], color=PRECIP_CUM, lw=1.3, label="cumulative precipitation"),
        ],
        loc="upper left",
        ncol=2,
    )
    _month_ticks(ax_precip, start, end)
    ax_precip.set_xlabel(f"{year} season (shared axis for NDVI and weather)")

    # ------------------------------------------------- seasonal annotations
    # Only events that actually cleared a threshold get ink; the caption below
    # repeats them in words for anyone reading the figure at thumbnail size.
    dry = season_events.get("dry_spell")
    if dry:
        dry_start = pd.Timestamp(dry["start"])
        dry_end = pd.Timestamp(dry["end"])
        ax_precip.axvspan(dry_start, dry_end, color="#E8D3A9", alpha=0.55, lw=0, zorder=0)
        span_center = dry_start + (dry_end - dry_start) / 2
        # Park the label at the bottom of the span: a dry spell has no bars
        # there, while the cumulative line is high, so nothing is covered.
        ax_precip.annotate(
            f"{dry['days']}-day dry spell",
            xy=(span_center, 0.04),
            xycoords=("data", "axes fraction"),
            ha="center",
            va="bottom",
            fontsize=7.5,
            color="#8A6D3B",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.8),
        )

    heat = season_events.get("heat")
    if heat:
        hot_mask = weather["T2M_MAX"] >= 35.0
        if hot_mask.any():
            hot_dates = pd.to_datetime(weather.loc[hot_mask, "date"])
            ax_temp.scatter(hot_dates, weather.loc[hot_mask, "T2M_MAX"], marker="v", s=22,
                            color="#7F0000", zorder=5, linewidths=0)

    heavy = season_events.get("heavy_rain")
    if heavy:
        hx = pd.Timestamp(heavy["date"])
        frac = (hx - pd.Timestamp(start)).days / max((pd.Timestamp(end) - pd.Timestamp(start)).days, 1)
        ha, dx = ("left", 3) if frac < 0.05 else ("right", -3) if frac > 0.95 else ("center", 0)
        ax_precip.annotate(
            f"{heavy['mm']:.0f} mm",
            xy=(hx, heavy["mm"]),
            xytext=(dx, 4),
            textcoords="offset points",
            ha=ha,
            va="bottom",
            fontsize=7.5,
            color=PRECIP_CUM,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.75),
        )
        ax_precip.margins(y=0.14)

    # ----------------------------------------------------------- CDL lane
    ax_crop.set_ylim(-0.06, 1.02)
    ax_crop.set_xlim(-0.6, len(lane) - 0.4)
    ax_crop.axis("off")
    lane = lane.sort_values("year").reset_index(drop=True)
    for i, row in lane.iterrows():
        selected = bool(row["selected"])
        color = crop_color(row["crop_name"])
        if selected:
            # Outline sits outside the swatch so it stays visible on a dark crop
            # colour instead of disappearing into the fill.
            ax_crop.add_patch(
                plt.Rectangle((i - 0.46, 0.14), 0.92, 0.70, facecolor="none",
                              edgecolor=INK, linewidth=2.4, zorder=3)
            )
        ax_crop.add_patch(
            plt.Rectangle(
                (i - 0.42, 0.18),
                0.84,
                0.62,
                facecolor=color,
                edgecolor="none" if selected else "#9CA3AF",
                linewidth=0.8,
                alpha=1.0 if selected else 0.55,
                zorder=2,
            )
        )
        ax_crop.text(i, 0.49, f"{row['crop_name']}", ha="center", va="center",
                     fontsize=8.5, fontweight="bold" if selected else "normal",
                     color=readable_ink(color), zorder=3)
        ax_crop.text(i, 0.07, str(int(row["year"])), ha="center", va="center", fontsize=8,
                     color=INK if selected else MUTED, fontweight="bold" if selected else "normal")
        if selected:
            ax_crop.text(i, 0.90, "SELECTED SEASON", ha="center", va="bottom", fontsize=7,
                         color=INK, fontweight="bold")
    ax_crop.text(-0.55, 0.90, "CDL crop year", ha="left", va="bottom", fontsize=8.5,
                 color=INK, fontweight="bold")

    composition = " · ".join(f"{c['crop']} {c['pct']:.1f}%" for c in crop.get("composition", []))
    if composition:
        fig.text(0.075, 0.016, f"{year} CDL composition: {composition}", fontsize=7.5, color=MUTED)
    fig.text(
        0.925,
        0.016,
        "NDVI: Sentinel-2 · Weather: NASA POWER · Crop: USDA CDL",
        fontsize=7.5,
        color=MUTED,
        ha="right",
    )

    if caption:
        ax_caption.text(
            0.0,
            0.98,
            "Season notes — " + "\n".join(caption),
            transform=ax_caption.transAxes,
            ha="left",
            va="top",
            fontsize=8.4,
            color="#374151",
            linespacing=1.45,
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor="white")
    plt.close(fig)
