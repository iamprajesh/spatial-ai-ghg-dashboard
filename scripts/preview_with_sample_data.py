# SPDX-License-Identifier: AGPL-3.0-or-later
"""Preview the UI WITHOUT Earth Engine, using clearly synthetic sample data.

    streamlit run scripts/preview_with_sample_data.py

The numbers are random placeholders for layout checks only — never use them for analysis.
Map layers show the basemap only (no GEE tiles).
"""
import random
import runpy
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ghg_dashboard import config as C  # noqa: E402

rnd = random.Random(7)
NATIONAL = [{"year": y, "score": 48 + i, "total_emission_Mt_yr": 25.4 - i * .12 + rnd.random() * .3,
             "mean_emission_intensity_kg_ha_yr": 262 + rnd.random() * 20 - i, "area_mha": 95.827, "green_pct": 34 + i, "yellow_pct": 38 - i * .5,
             "red_pct": 28 - i * .5} for i, y in enumerate(C.YEARS)]
BASE = {s["id"]: 190 + s["id"] * 9 + rnd.random() * 20 for s in C.REGION_SPECS}
REGIONAL = [{"year": y, "region_id": s["id"], "region_name": s["name"], "mean_emission_per_ha": BASE[s["id"]] + (y - 2019) * rnd.uniform(-3, 4) + rnd.random() * 8,
             "total_emission_kt": 1000 + s["id"] * 50} for y in C.YEARS for s in C.REGION_SPECS]
TIER3 = [{"year": y, "region_id": s["id"], "region_name": s["name"], "score": (s["id"] * 7) % 100, "total_area_Mha": .3 + s["id"] * .11,
          "green_pct": 30 + s["id"], "yellow_pct": 40, "red_pct": 30 - s["id"]} for y in C.YEARS for s in C.REGION_SPECS]
DRIVER = [{"region_id": s["id"], "region_name": s["name"], "driver_category": "Climate-driven", "climate_pct": 55 + s["id"], "management_pct": 45 - s["id"],
           "ndvi_importance": 20 + s["id"], "temp_importance": 15, "sm_importance": 25, "precip_importance": 10, "livestock_importance": 30 - s["id"]}
          for s in C.REGION_SPECS[:-1]]   # one region deliberately missing, like the real asset
HOT = [{"priority_rank": i, "severity": ["Extreme", "High", "Medium"][i % 3], "dominant_region": C.REGION_SPECS[i]["name"], "area_Mha": .1 * i,
        "mean_emission": 300 + i, "priority_score": 5 - i * .3, "mean_gi_star": -41.2} for i in range(1, 5)]
FARM = {"name": "Sample Dairy", "type": "Dairy", "province": "AB", "priority": "High", "emission_class": "High", "trajectory": "Rising",
        "dominant_driver": "Climate", "mean_emission": 320.0, "lat": 52.0, "lon": -113.5}
SERIES = [{"year": y, "ndvi": .5 + .01 * (y - 2019), "temp": 4, "precip": 90, "sm": .2, "ghg": 250} for y in C.YEARS]
URL = "https://example.invalid/{z}/{x}/{y}"

for p in (mock.patch("ghg_dashboard.ee_utils.initialize_ee", return_value="mock"),
          mock.patch("ghg_dashboard.data.load_summaries", return_value={"national": NATIONAL, "regional": REGIONAL, "driver": DRIVER, "hotspots": HOT, "tier3": TIER3}),
          mock.patch("ghg_dashboard.ee_utils.layer_spec", return_value=(None, {}, 0.8)),
          mock.patch("ghg_dashboard.ee_utils.tile_url", return_value=URL),
          mock.patch("ghg_dashboard.ee_utils.farm_layer_urls", return_value=[("High", URL)]),
          mock.patch("ghg_dashboard.ee_utils.assets", return_value=mock.MagicMock()),
          mock.patch("ghg_dashboard.ee_utils.mask_display", return_value=None),
          mock.patch("ghg_dashboard.ee_utils.point_series", return_value=SERIES),
          mock.patch("ghg_dashboard.ee_utils.sample_point", return_value={"ghg": 250, "ndvi": .5, "temp": 4, "precip": 90, "sm": .2}),
          mock.patch("ghg_dashboard.ee_utils.nearest_farm", return_value=FARM),
          mock.patch("ghg_dashboard.ee_utils.list_farms", return_value=[FARM])):
    p.start()
runpy.run_path(str(ROOT / "app.py"), run_name="__main__")
