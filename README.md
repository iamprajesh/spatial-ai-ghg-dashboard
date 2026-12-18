<p align="center">
  <img src="assets/brand-primary.png" width="112" alt="Spatial GHG Monitor logo">
</p>

<h1 align="center">Spatial GHG Monitor</h1>

<p align="center">
  <strong>Satellite · Emissions · Analytics</strong><br>
  An interactive geospatial platform for exploring greenhouse-gas emissions and environmental conditions across Canadian agricultural regions.
</p>

<p align="center">
  <img src="assets/logo-spatial-explorer.png" height="34" alt="Spatial Explorer">
  &nbsp;&nbsp;
  <img src="assets/logo-observatory.png" height="34" alt="Research Observatory">
</p>

## Overview

Spatial GHG Monitor is a Streamlit application powered by Google Earth Engine (GEE). It brings satellite-derived greenhouse-gas layers, environmental covariates, regional summaries and facility information into one interactive research interface.

The app is a single full-screen experience (no tabs):

- **Map fills the page.** A floating glass panel (left) holds search, layer, region, basemap, overlays, compare-swipe and facility filters.
- **Story-first.** The headline card shows the national total, change vs the baseline year, a one-line summary and a "what changed" strip.
- **Linked everywhere.** Click a region pill on the map, a bar, a table row, or use search (Ctrl/⌘+K): the map, side panel, charts and table all follow. Click a point on the trend chart or drag the year slider (or press Play) to change the year for the map and charts together.
- **Slide-out insight panel.** Plain-language insight cards, trend with 95% uncertainty band, ranking, sortable table with sparklines, drivers, benchmark zones, hotspots, facility/point inspection, and a Data sources & trust section.
- **Share & export.** The URL always reflects year, region, layer and map view; *Share* shows it. *Export* downloads a one-page PNG or PDF brief.
- **Dark mode & mobile.** Follows the system theme (or ⋮ → Settings → Theme); on phones controls become a bottom sheet and details a full-width sheet.

New modules: `ghg_dashboard/insights.py` (insight text), `ghg_dashboard/export.py` (PNG/PDF brief). Earth Engine, data and config code are unchanged.

## 2. Research Observatory — three analytical panels

| Panel | Content |
| --- | --- |
| **National GHG Performance** | Total national emissions (Mt/yr) with change vs the comparison year; a toggle switches the donut between the **share of agricultural area in each benchmark zone** (from GEE) and the **livestock gas split — enteric CH₄ / manure CH₄ / manure N₂O — from the National Inventory Report reference table** (`data/`, 2019–2022 only, with model coverage %). |
| **Regional Comparison** | Sorted horizontal bars of mean emission per region for the reporting year, teal sequential palette, selected region outlined, hover shows the comparison-year value and change. |
| **Drivers of Emission Change** | Ranked bars of driver-model feature importance (NDVI, soil moisture, temperature, precipitation, livestock) plus a climate-vs-management attribution bar, for the selected region or the mean across regions. |

Below the panels, a *Detailed analyses* section keeps the remaining analyses: national trends, benchmark distribution heat-map, multi-region time series, hotspot priorities, facility intelligence, point inspection and **Validation & uncertainty** (model checks, NIR agreement, Monte-Carlo summary from `data/*.csv`).

### Data-integrity rules used by the charts

- Only fields present in the GEE assets are plotted; nothing is estimated or back-filled. A missing field produces an explanatory message instead of an empty chart.
- The GEE assets contain **no CH₄ / N₂O / CO₂ split**; the gas-split view uses the bundled NIR reference CSV and is labelled as such.
- The driver asset holds attribution shares and feature importances, not additive emission contributions that reconcile to the year-to-year change, so **no waterfall chart** is drawn.
- Emission intensity is shown in **kg CO₂e ha⁻¹ yr⁻¹** (the asset unit); national totals in **Mt/yr**. Numbers are shown to three decimals.
- `regional_summary` totals are displayed only as exported (see `docs/data_validation_findings.md` for known unit and coverage questions).

## Interface

- Light interface: cool off-white page (`#F2F5FA`), white rounded cards with layered shadows, navy-gradient panel headers (`#0F2A55 → #16507A`), emerald (`#10B981`) accent for active states and key values, ink text, slate secondary text. Larger type scale (16.5 px base, 20 px panel titles), airy 24–26 px panel padding, hover lift and fade-in on cards.
- Colour tokens live at the top of `ghg_dashboard/ui.py` and `ghg_dashboard/charts.py`; the Spatial Explorer map is 820 px tall.
- Manrope throughout; all dropdowns, popovers and multiselect tags are forced to light backgrounds with dark text.
- Theme defaults live in `.streamlit/config.toml`; component styling in `ghg_dashboard/ui.py`; chart styling in `ghg_dashboard/charts.py`.
- Responsive: three-column layouts stack below ~1100 px; filters stack below ~760 px.

## Data and Google Earth Engine

The application reads image layers and summary FeatureCollections from a GEE asset folder.

Default asset root:

```text
projects/ee-iamprajesh17/assets/spatial_ai_ghg
```

The asset root can be changed with the `GHG_ASSET_ROOT` environment variable. The GEE project can be set with `EE_PROJECT`.

The application expects the configured image layers and summary collections, including national, regional, driver, facility, hotspot and benchmark-related data. The exact assets used by each view are defined in `ghg_dashboard/config.py`.

**Important:** The application code does not upload, create or update GEE assets. Required assets must already exist in Earth Engine and be readable by the authenticated account.

## Run locally

Requirements: Python 3.10 or later (Streamlit 1.68+), a Google Earth Engine-enabled Google Cloud project, and read access to the configured assets.

```bash
git clone <repository-url>
cd <repository-folder>

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
earthengine authenticate
streamlit run app.py
```

If needed, set the project and asset root before starting the app:

```bash
# macOS / Linux
export EE_PROJECT="your-ee-project"
export GHG_ASSET_ROOT="projects/your-ee-project/assets/your_asset_folder"
```

On Windows PowerShell:

```powershell
$env:EE_PROJECT="your-ee-project"
$env:GHG_ASSET_ROOT="projects/your-ee-project/assets/your_asset_folder"
```

## Earth Engine authentication

The identity used by the application must be registered for Earth Engine and have read access to the configured assets.

For local development, authenticate with the Earth Engine CLI:

```bash
earthengine authenticate
```

For hosted deployments, configure credentials using the hosting provider's secret-management facility. Do not commit service-account JSON keys, private keys, access tokens or local secrets to this repository.

For Streamlit Community Cloud, add the service-account credentials in the app's Secrets settings using the `[gcp_service_account]` configuration expected by the application. Ensure the service account has Earth Engine access and Reader permission on the required assets.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository.
3. Set the branch to `main` and the main file path to `app.py`.
4. Add the required Earth Engine credentials in the app's Secrets settings.
5. Confirm that the service account can read all configured GEE assets.
6. Deploy and check both workspaces, map layers and analytical charts.

The live application also depends on the availability and schema of the configured GEE assets. A successful Streamlit deployment alone does not confirm that every data layer or chart has valid records.

## Project structure

```text
.
├── app.py
├── ghg_dashboard/
│   ├── config.py       # GEE assets, years, regions, layers and legends
│   ├── ee_utils.py     # Earth Engine authentication and data access
│   ├── data.py         # Summary data loading
│   ├── logic.py        # Benchmark and decision logic
│   ├── charts.py       # Plotly visualisations (light analytical theme)
│   └── ui.py           # Visual system (CSS), header, panel titles, KPIs, map legends
├── assets/             # Application branding and imagery
├── data/               # Static reference tables (NIR comparison, validation, uncertainty)
├── gee/                # Earth Engine Code Editor implementation
├── tests/              # Automated tests
├── scripts/            # GEE asset inspection + preview with synthetic sample data
├── .streamlit/         # Light theme / server defaults
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── CITATION.cff
└── LICENSE
```

## Preview the layout without Earth Engine

```bash
streamlit run scripts/preview_with_sample_data.py
```

This uses clearly synthetic numbers and no GEE tiles — for checking layout only.

## Tests

Install the development dependencies and run:

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Research use and citation

If you use this software in research, presentations or derivative work, please cite the project using the metadata in [`CITATION.cff`](CITATION.cff).

## Author

**P.J. Prajesh**

## Licence

Copyright © 2026 P.J. Prajesh.

This project is licensed under the **GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later)**. See [`LICENSE`](LICENSE) for the complete licence terms.

## Visit counter and visitor log

Each new browser session is recorded once in a small SQLite database (`visits/visits.db`, override with the `VISITS_DB` environment variable): time (UTC), IP address, browser, language, referrer and the view it opened. The footer shows total visits and unique visitors (same IP + browser). The detailed log is private: set `ADMIN_KEY` (env var or Streamlit secret), then open the app with `?admin=<your key>` to get a **Visitor log** button with a CSV download. On Streamlit Community Cloud the file is wiped when the app restarts, so point `VISITS_DB` at persistent storage if you need long-term history. Because IP addresses are personal data, keep the "visits are logged" notice in the footer.
