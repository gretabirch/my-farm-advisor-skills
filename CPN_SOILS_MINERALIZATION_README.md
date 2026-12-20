# CPN Farms — Broadwater Soils & Nitrogen Mineralization README

**Grower:** CPN Farms  
**Farm:** Broadwater Farm, Nebraska  
**Fields:** BW Big (`bw-big`, NE-01, ~146.8 ac) and Steffens North (`steffens-north`, NE-02, ~123.0 ac)  
**Analysis date:** 2026-12-18  
**Scope:** SSURGO soil inventory, 2025–2026 soil lab results, weather drivers, and the SSURGO-integrated v2 N mineralization model and 2027 N budget. All generated data and analysis outputs are runtime-only under `$DATA_PIPELINE_DATA_ROOT/data-pipeline/growers/cpn-farms-grower/farms/broadwater-farm/`.

## Web pages

- Broadwater field overview: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/index.html
- BW Big soil comparison: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/soil-bw-big.html
- Steffens North soil comparison: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/soil-steffens-north.html
- Nitrogen mineralization overview: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/n-mineralization.html
- BW Big N mineralization summary: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/n-mineralization-bw-big.html
- Steffens North N mineralization summary: https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/n-mineralization-steffens-north.html
- Soil lab reports:
  - BW Big 2025 (25-321-0993): https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/25-321-0993.html
  - BW Big 2026 (26-337-0784): https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/26-337-0784.html
  - Steffens North 2025 (25-321-1044): https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/25-321-1044.html
  - Steffens North 2026 (26-337-0783): https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/26-337-0783.html

## 1. Field and soil sampling overview

| Item | BW Big | Steffens North |
|---|---|---|
| Field slug | `bw-big` | `steffens-north` |
| Area (SSURGO clip) | 146.8 ac | 123.0 ac |
| Surface samples | 0–8 in, four positions: NW, NE, SE, SW | 0–8 in, four positions: NW, NE, SE, SW |
| 2025 lab report | [25-321-0993](https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/25-321-0993.html) (2025-11-19) | [25-321-1044](https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/25-321-1044.html) (2025-11-19) |
| 2026 lab report | [26-337-0784](https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/26-337-0784.html) (2026-12-07) | [26-337-0783](https://toolbox-decrease-months-cell.trycloudflare.com/westcoagtech/reports/26-337-0783.html) (2026-12-07) |
| 2025 subsoil core | 8–24 in | 8–24 in |
| 2026 subsoil core | 8–36 in | 8–36 in |

- Sample positions are labeled NW / NE / SE / SW; no GPS coordinates were supplied.
- The 2026 subsoil core went deeper than the 2025 core (8–36 in vs 8–24 in), so subsoil nitrate values are not directly comparable across years without depth adjustment. Surface 0–8 in nitrate is directly comparable.

## 2. SSURGO soil inventory (0–20 cm / 0–8 in topsoil)

SSURGO map-unit polygons were clipped to each field boundary and dissolved by `mukey` before area-weighting. Physical properties below are area-weighted 0–20 cm topsoil values; SSURGO chemistry is shown only for comparison because the N model uses recent lab chemistry.

| Property | BW Big | Steffens North |
|---|---:|---:|
| Map units / area | 11 / 146.8 ac | 5 / 123.0 ac |
| Area-dominant soil | Alice (well drained) | Valent (excessively drained) |
| Texture class | Sandy loam | Loamy sand |
| Sand / silt / clay | 71.6% / 18.4% / 10.0% | 87.4% / 7.4% / 5.3% |
| Bulk density | 1.489 g/cm³ | 1.567 g/cm³ |
| AWC | 0.149 in/in (1.19 in in 0–8 in) | 0.075 in/in (0.60 in in 0–8 in) |
| Drainage | 69.5% well drained; 30.1% excessively or somewhat excessively drained | 84.8% excessively drained |
| SSURGO OM / pH / CEC | 1.56% / 7.30 / 9.7 meq/100g | 0.93% / 7.19 / 4.4 meq/100g |
| Dominant soil series by area | Alice 72.9 ac (49.7%), Valent 25.6 ac (17.4%), Dailey 21.3 ac (14.5%), Otero 17.8 ac (12.1%), Glenberg 8.7 ac (5.9%), Yockey 0.5 ac (0.4%) | Valent 97.9 ac (79.6%), Jayem 18.0 ac (14.7%), Dailey 7.0 ac (5.7%) |

### Map-unit detail

| Field | Mukey | Soil series / map-unit name | Area (ac) | AWC (in/in) | Sand (%) | Drainage |
|---|---|---|---:|---:|---:|---|
| BW Big | 1692568 | Alice fine sandy loam, 0–3% | 30.1 | 0.170 | 66.5 | Well drained |
| BW Big | 1692569 | Alice fine sandy loam, 3–6% | 20.0 | 0.170 | 66.5 | Well drained |
| BW Big | 1692570 | Alice fine sandy loam, 6–9%, eroded | 22.8 | 0.170 | 66.5 | Well drained |
| BW Big | 1692599 | Dailey loamy fine sand, 0–3% | 12.8 | 0.100 | 79.9 | Somewhat excessively drained |
| BW Big | 1692613 | Glenberg very fine sandy loam, 0–2% | 8.7 | 0.180 | 62.0 | Well drained |
| BW Big | 1692644 | Otero loamy very fine sand, 0–6% | 1.3 | 0.152 | 76.8 | Well drained |
| BW Big | 1692646 | Otero very fine sandy loam, 0–3% | 16.5 | 0.200 | 63.3 | Well drained |
| BW Big | 1692670 | Valent loamy fine sand, 3–9% | 24.9 | 0.075 | 90.5 | Excessively drained |
| BW Big | 1692681 | Yockey very fine sandy loam, channeled | 0.5 | 0.200 | 60.9 | Somewhat poorly drained |
| BW Big | 2920798 | Valent loamy sand, 0–3% | 0.7 | 0.070 | 82.0 | Excessively drained |
| BW Big | 3030782 | Dailey loamy fine sand, 3–9% | 8.4 | 0.100 | 79.9 | Somewhat excessively drained |
| Steffens North | 1692599 | Dailey loamy fine sand, 0–3% | 7.0 | 0.100 | 79.9 | Somewhat excessively drained |
| Steffens North | 1692620 | Jayem loamy fine sand, 3–6% | 18.0 | 0.092 | 81.5 | Well drained |
| Steffens North | 1692666 | Valent fine sand, 3–9% | 24.5 | 0.070 | 94.7 | Excessively drained |
| Steffens North | 2738689 | Valent fine sand, rolling | 29.2 | 0.070 | 95.0 | Excessively drained |
| Steffens North | 2920798 | Valent loamy sand, 0–3% | 44.2 | 0.070 | 82.0 | Excessively drained |

SSURGO values are survey map-unit estimates, not direct field measurements. The clipped polygons are survey geometry, and area-weighted properties are model inputs rather than in-field measurements.

## 3. Soil lab results, 2025 → 2026

Field means from four surface samples (0–8 in) per field and year unless noted.

| Variable | BW Big 2025 | BW Big 2026 | Steffens North 2025 | Steffens North 2026 |
|---|---:|---:|---:|---:|
| Organic matter (%) | 1.30 | 1.20 | 1.025 | 0.975 |
| pH (1:1) | 8.15 | 8.30 | 7.88 | 7.83 |
| CEC (meq/100g) | 10.97 | 10.30 | 8.53 | 7.75 |
| P1 (ppm) | 97.0 | 103.3 | 58.8 | 53.3 |
| P2 (ppm) | 132.8 | 202.3 | 109.3 | 119.0 |
| K (ppm) | 615.8 | 641.5 | 231.5 | 234.0 |
| Mg (ppm) | 214.8 | 197.3 | 155.0 | 140.0 |
| Ca (ppm) | 1489.8 | 1373.3 | 1303.3 | 1175.0 |
| S (ppm) | 11.75 | 10.25 | 8.25 | 7.00 |
| Cu (ppm) | 0.38 | 0.35 | 0.33 | 0.33 |
| B (ppm) | 0.60 | 0.62 | 0.30 | 0.38 |
| Zn (ppm) | 3.20 | 2.58 | 2.95 | 2.55 |
| Mn (ppm) | 1.00 | 1.00 | 1.00 | 1.00 |
| Fe (ppm) | 3.75 | 4.50 | 4.50 | 5.00 |
| Surface NO3-N (0–8 in, ppm) | 20.75 | 24.0 | 8.5 | 13.25 |
| Surface NO3-N (0–8 in, lb/ac) | 50.0 | 57.5 | 20.5 | 31.5 |
| Subsoil NO3-N (lb/ac)* | 79.25 | 151.25 | 24.0 | 54.5 |
| Soluble salts (mmhos/cm) | 0.45 | 0.33 | 0.22 | 0.20 |

\*Subsoil depth differs by year: 8–24 in in 2025, 8–36 in in 2026.

### Lab ratings and interpretation

- **Organic matter is very low (VL) and declining** on both fields: BW Big 1.30% → 1.20%; Steffens North 1.02% → 0.97%. CEC also declined (10.97 → 10.30; 8.53 → 7.75 meq/100g).
- **P1, K, and Mg are very high (VH)** in every position and year; soluble salts are low (0.2–0.4 mmhos/cm), so salinity is not a limitation.
- **pH is alkaline** (8.15–8.30 on BW Big; 7.83–7.88 on Steffens North); lab excess-lime rating is `L` at all positions. High pH creates surface-urea volatilization risk.
- **S, Zn, Mn, Fe, Cu, and B are low/very low or declining.** S fell 11.75 → 10.25 and 8.25 → 7.00 ppm; Zn fell 3.20 → 2.58 and 2.95 → 2.55 ppm; Mn is 1 ppm (VL) everywhere; Fe is 3.75–5.00 ppm (VL); B is 0.60–0.62 ppm (L) on BW Big and 0.30–0.38 ppm (L/VL) on Steffens North. These are chronic secondary fertility constraints rather than a short-term N pool.

## 4. Nitrogen mineralization model (v2, SSURGO-integrated)

### Method and assumptions

1. **Organic N pool (0–8 in):**
   - Soil mass = 8 in × 43,560 ft²/ac × area-weighted SSURGO bulk density.
     - BW Big: ~2.70 million lb soil/ac at 1.489 g/cm³.
     - Steffens North: ~2.84 million lb soil/ac at 1.567 g/cm³.
   - Organic N = soil mass × lab OM% × 0.05 (assumed 5% N in soil organic matter).
2. **Annual mineralization rate:**
   - Base rate = 2.0% of organic N per year (range 1.5–2.5%).
   - Texture/drainage modifier: **1.00 on BW Big** (sandy loam, well drained); **0.90 on Steffens North** (loamy sand, excessively drained, AWC only 0.60 in in 0–8 in). Central Steffens North rate = 1.8% (range 1.35–2.25%).
   - Weather is not an explicit rate multiplier in v2; the rate range spans weather-driven variation.
3. **Residue credit:** 2026 was corn-on-corn on both fields, so net residue N credit = **0 lb N/ac** (assumed range −10 to +15 lb/ac in v1; central budget uses 0).
4. **Residual nitrate credit (separate from mineralization):**
   - Measured fall profile nitrate = surface 0–8 in + subsoil core (8–36 in in 2026).
   - BW Big (well-drained sandy loam): **55%** carryover credit (range 35–75%).
   - Steffens North (excessively drained loamy sand): **40%** carryover credit (range 25–60%) to reflect higher leaching risk.
5. **Chemistry vs physical inputs:** recent lab OM, pH, and CEC are used for soil chemistry; SSURGO supplies physical properties (bulk density, texture, AWC, drainage).

### Predicted mineralization, field means

| Field | Sample date | Lab OM (%) | SSURGO BD (g/cm³) | Organic N pool (lb N/ac) | Central rate | Mineralized N, central (lb N/ac) | Range (lb N/ac) | Position range (lb N/ac) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| BW Big | 2025-11-19 | 1.30 | 1.489 | 1,755.2 | 2.0% | 35.1 | 26.3–43.9 | 24.3–40.5 |
| BW Big | 2026-12-07 | 1.20 | 1.489 | 1,620.2 | 2.0% | **32.4** | 24.3–40.5 | 27.0–40.5 |
| Steffens North | 2025-11-19 | 1.025 | 1.567 | 1,456.3 | 1.8% | 26.2 | 19.7–32.8 | 23.0–30.7 |
| Steffens North | 2026-12-07 | 0.975 | 1.567 | 1,385.3 | 1.8% | **24.9** | 18.7–31.2 | 20.5–28.1 |

Year over year, predicted mineralization fell 2.7 lb N/ac (−7.7%) on BW Big and 1.3 lb N/ac (−5.0%) on Steffens North, tracking declining lab OM.

### 2026 position detail

| Field | Position | OM (%) | Organic N (lb/ac) | Mineralized N, central (lb/ac) | Range (lb/ac) | Profile NO3-N (lb/ac) |
|---|---|---:|---:|---:|---:|---:|
| BW Big | NW | 1.5 | 2,025.2 | 40.5 | 30.4–50.6 | 181 |
| BW Big | NE | 1.0 | 1,350.1 | 27.0 | 20.3–33.8 | 157 |
| BW Big | SE | 1.1 | 1,485.2 | 29.7 | 22.3–37.1 | 242 |
| BW Big | SW | 1.2 | 1,620.2 | 32.4 | 24.3–40.5 | 255 |
| Steffens North | NW | 0.8 | 1,136.6 | 20.5 | 15.3–25.6 | 73 |
| Steffens North | NE | 1.0 | 1,420.8 | 25.6 | 19.2–32.0 | 134 |
| Steffens North | SE | 1.0 | 1,420.8 | 25.6 | 19.2–32.0 | 68 |
| Steffens North | SW | 1.1 | 1,562.9 | 28.1 | 21.1–35.2 | 69 |

### 2027 N budget toward a 200 bu/ac corn yield goal

Total N requirement assumed **180 lb N/ac**.

| Budget component | BW Big | Steffens North |
|---|---:|---:|
| N requirement (200 bu/ac goal) | 180.0 | 180.0 |
| Predicted mineralization (central) | 32.4 | 24.9 |
| Mineralization range | 24.3–40.5 | 18.7–31.2 |
| Corn-on-corn residue credit | 0.0 | 0.0 |
| Fall 2026 profile NO3-N (0–36 in) | 208.8 | 86.0 |
| Carryover fraction | 55% | 40% |
| Residual nitrate credit | 114.8 | 34.4 |
| **Total native N supply** | **147.2** | **59.3** |
| Native supply share of 180 lb/ac | 81.8% | 32.9% |
| **Remaining fertilizer N need (central)** | **32.8** | **120.7** |
| Fertilizer N need range | 0–92.6 | 82.2–149.8 |
| Mineralization share of 180 lb/ac | 18.0% | 13.8% |

### Nitrogen interpretation

- **BW Big** has the stronger native N position: higher mineralization (32.4 vs 24.9 lb N/ac) and a much larger fall profile nitrate pool (208.8 vs 86.0 lb N/ac). With 55% carryover credit, the central 2027 fertilizer need is only 32.8 lb N/ac. Do not credit the full profile without allowing for leaching and the deeper 2026 sampling depth; the low-supply case leaves up to 92.6 lb N/ac.
- **Steffens North** is the more N-vulnerable field: lower OM, lower mineralization, smaller residual nitrate pool, coarse loamy sand, and only 40% carryover credit. The central 2027 fertilizer need is 120.7 lb N/ac (range 82.2–149.8 lb N/ac).
- On both high-pH calcareous soils, **protect applied N from volatilization and leaching**: incorporate or inject urea, split applications, and consider a urease and/or nitrification inhibitor rather than relying on surface-broadcast urea.
- Mineralization alone covers only ~14–18% of the modeled 180 lb N/ac requirement. N is a plausible co-limiter on Steffens North alongside water/heat stress; on BW Big, the large residual nitrate supply makes N a lower priority than water/heat stress, though high-pH management risk remains.

## 5. Weather drivers of mineralization

NASA POWER daily gridded weather (both fields share the same grid values). May–Sep summary:

| Metric | 2024 | 2025 | 2026 | 2025 → 2026 |
|---|---:|---:|---:|---:|
| Precipitation, May–Sep (mm) | 226.3 | 345.0 | 344.4 | −0.6 mm (−0.2%) |
| Precipitation, May–Jun (mm) | 106.6 | 195.4 | 129.7 | −65.7 mm (−33.6%) |
| Precipitation, Jul–Aug (mm) | 113.3 | 106.2 | 147.2 | +41.0 mm (+38.6%) |
| GDD base 10, May–Sep | 1,801 | 1,708 | 1,893 | +185 (+10.8%) |
| Mean temperature, May–Sep (°C) | 21.74 | 21.16 | 22.30 | +1.14 |
| Mean Tmax, Jul–Aug (°C) | 32.93 | 33.07 | 34.42 | +1.35 |
| Days Tmax ≥35°C, May–Sep | 29 | 35 | 37 | +2 |
| Days Tmax ≥35°C, Jul–Aug | 21 | 29 | 33 | +4 |
| Mean RH, May–Sep (%) | 46.7 | 52.4 | 49.1 | −3.3 |
| Mean VPD, May–Sep (kPa) | 1.47 | 1.31 | 1.46 | +0.15 (+11.4%) |
| Max dry spell (<1 mm), May–Sep (days) | 24 | 10 | 10 | 0 |
| Max dry spell (<1 mm), May–Jun (days) | 6 | 6 | 10 | +4 |

**Interpretation:** 2026 was warmer and more evaporative than 2025 — higher GDD, higher Jul–Aug Tmax, more ≥35°C days, and higher VPD — while total May–Sep rain was nearly identical. The rain distribution shifted sharply: May–Jun rain fell ~34% while Jul–Aug rain rose ~39%. On low-AWC, coarse soils this limits early-season microbial turnover and makes any mineralized or residual nitrate vulnerable to leaching when late rain arrives. Because v2 does not apply an explicit weather multiplier, these patterns inform choosing within the mineralization-rate range rather than changing the central model rate: the central-to-lower end of the range is more defensible in a hot, dry early season on Steffens North.

## 6. Caveats and data gaps

- **Model assumptions:** 5% N in organic matter, base 2.0% annual mineralization rate, 0.90 coarse/excessive-drainage modifier on Steffens North, and drainage-based nitrate carryover fractions (55% / 40%) are assumptions, not locally calibrated constants. The model is not calibrated to measured N uptake or applied N.
- **Missing management records:** no applied N, manure, irrigation, planting, hybrid, or 2024 crop records were available. The budget assumes a 200 bu/ac yield goal and 180 lb N/ac total requirement; it does not verify actual field N status.
- **SSURGO is a survey product:** map-unit polygons and attributes are estimates, not direct field measurements. SSURGO chemistry differs from recent lab chemistry; lab OM/pH/CEC are used in the N model and SSURGO supplies physical properties.
- **Subsoil nitrate depth change:** 2025 sampled 8–24 in; 2026 sampled 8–36 in. Profile nitrate totals (2025 vs 2026) are not directly comparable without a depth adjustment. Surface 0–8 in nitrate is comparable.
- **Weather source:** NASA POWER gridded weather, not an on-farm gauge; both fields share essentially the same grid weather.
- **Lab sample locations:** positions are compass labels only (NW/NE/SE/SW); no GPS coordinates, so position-to-map-unit linkage is approximate.
- **No calibration to in-season soil nitrate:** fall residual nitrate is a snapshot; overwinter leaching, denitrification, and spring mineralization are not measured.

## 7. Data coverage and inputs

This assignment uses the same three field-scale input families as the earlier Hodge Lawson field-season walkthrough: Sentinel-2 NDVI scenes clipped to each field boundary, daily NASA POWER weather at the field centroid, and USDA CDL crop history from the farm's derived tables.

| Input | Runtime paths | Coverage |
|---|---|---|
| Field boundaries | `boundary/field_boundaries.geojson`; `fields/bw-big/boundary/field_boundary.geojson`; `fields/steffens-north/boundary/field_boundary.geojson` | Both Broadwater fields, EPSG:4326 |
| Sentinel-2 L2A NDVI | `fields/<slug>/satellite/sentinel/<YYYY>/sentinel_<YYYYMMDD>/sentinel_<YYYYMMDD>_ndvi.tif` (plus clipped red, NIR, SCL at 10 m) | **2021–2026** for both fields. 2021, 2022, 2024, 2025: 9 scenes each, full Mar–Nov coverage. 2023: 24 clear scenes, full Mar–Nov coverage. 2026: 7 scenes, May–Nov only (Mar–Apr missing); one empty 2026 scene directory is excluded from the manifest. Manifest coverage was repaired for every field/year. |
| NASA POWER daily weather | `fields/<slug>/weather/daily_weather.csv`; `derived/tables/broadwater_weather_2021_2026.csv`; N model daily summaries `derived/nitrogen/<slug>_weather_2024_2026.csv` | Daily **2021-01-01 to 2026-12-31** (2,191 rows per field). Variables: `T2M`, `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, `ALLSKY_SFC_SW_DWN`, `RH2M`, `WS10M`, sampled at each field centroid on the shared NASA POWER grid. |
| USDA CDL crop history | `derived/tables/broadwater_2019_cdl.csv` … `broadwater_2023_cdl.csv`; `broadwater_crop_rotation.csv`; `broadwater_cdl_2019_2023_full_composition.csv` | **2019–2023** five-year window for both fields. Latest eligible CDL year is 2023 under the 2026 program data rule (external data public by 2026-02-01); shared CDL rasters for 2019–2025 are cached, but 2024–2025 are not used for this analysis. |

- **Coarse rotation summary:** BW Big is Alfalfa → Alfalfa → Alfalfa → Alfalfa → Sugarbeets (2019–2023); Steffens North is Sugarbeets → Corn → Corn → Corn → Sugarbeets (2019–2023). The 2026 N budget assumes corn-on-corn on both fields based on supplied management context, not the CDL rotation prediction.
- **Web soil maps:** the BW Big and Steffens North soil comparison pages show SSURGO map units clipped to the field boundary over an Esri World Imagery satellite basemap (Esri, Maxar, Earthstar Geographics) with the WestCo logo in the header. Imagery is visual context only and is not a model input.

## 8. Runtime inputs and outputs

Base path:

```text
$DATA_PIPELINE_DATA_ROOT/data-pipeline/growers/cpn-farms-grower/farms/broadwater-farm/
```

Field soil and sample inputs:

- `boundary/field_boundaries.geojson`
- `fields/bw-big/boundary/field_boundary.geojson`
- `fields/bw-big/soil/ssurgo_soil_types.geojson`
- `fields/bw-big/soil/ssurgo_summary.csv`
- `fields/bw-big/soil/ssurgo_full.csv`
- `fields/steffens-north/boundary/field_boundary.geojson`
- `fields/steffens-north/soil/ssurgo_soil_types.geojson`
- `fields/steffens-north/soil/ssurgo_summary.csv`
- `fields/steffens-north/soil/ssurgo_full.csv`
- `soil/samples/raw/2025_soils_lab_report.csv`
- `soil/samples/raw/2026_soils_lab_report.csv`
- `soil/samples/manifest.json`
- `derived/tables/broadwater_soil_samples_summary.csv`
- `derived/tables/broadwater-farm_ssurgo_restrictions.csv`
- `derived/tables/broadwater_fields_soil.csv`
- `derived/tables/broadwater_full_ssurgo.csv`
- `derived/tables/broadwater_ssurgo_summary.csv`

Nitrogen mineralization outputs (`derived/nitrogen/`):

- `n_mineralization_report.md` — full v2 methods, tables, and caveats
- `n_mineralization_model_v2.py` — reproducible v2 model script
- `n_mineralization_summary.csv` — field/year mineralization summary
- `n_mineralization_by_position.csv` — position-level detail
- `n_budget_2027.csv` — 2027 N budget by field
- `ssurgo_topsoil_area_weighted.csv` — area-weighted SSURGO physical inputs
- `ssurgo_model_inputs.json` — model input parameters
- `growing_season_weather_2024_2026.csv` — seasonal weather summary
- `bw-big_weather_2024_2026.csv` and `steffens-north_weather_2024_2026.csv` — daily weather

Supporting soil/weather tables (`derived/yield_limiting_factors/`):

- `soil_lab_trends_2025_2026.csv`
- `soil_lab_by_position.csv`
- `soil_lab_ratings.csv`
- `ssurgo_mapunit_topsoil_properties.csv`
- `weather_season_summary.csv`

All generated data, model outputs, and web pages are runtime artifacts and are not committed to the skill repository.
