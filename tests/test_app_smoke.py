"""Renders the whole Streamlit app against a mocked Earth Engine backend (both workspaces)."""
from pathlib import Path
from unittest import mock

import streamlit as st
from streamlit.testing.v1 import AppTest

from ghg_dashboard import config as C

NAMES = [s["name"] for s in C.REGION_SPECS]
NATIONAL = [{"year": y, "score": 40 + i, "total_emission_Mt_yr": 25 + i * .1, "mean_emission_intensity_kg_ha_yr": 250 + i,
             "green_pct": 30, "yellow_pct": 40, "red_pct": 30} for i, y in enumerate(C.YEARS)]
TIER3 = [{"year": y, "region_id": s["id"], "region_name": s["name"], "score": (s["id"] * 7) % 100, "total_area_Mha": .5,
          "green_pct": 30, "yellow_pct": 40, "red_pct": 30} for y in C.YEARS for s in C.REGION_SPECS]
REGIONAL = [{"year": y, "region_id": s["id"], "region_name": s["name"], "mean_emission_per_ha": 200 + s["id"] + (y - 2019)} for y in C.YEARS for s in C.REGION_SPECS]
DRIVER = [{"region_name": n, "driver_category": "Climate-driven", "climate_pct": 60, "management_pct": 40,
           "ndvi_importance": 20, "temp_importance": 15, "sm_importance": 25, "precip_importance": 10, "livestock_importance": 30} for n in NAMES[:-1]]
HOT = [{"priority_rank": 1, "severity": "High", "dominant_region": "Alberta:Central", "area_Mha": .1, "mean_emission": 300, "priority_score": 5}]
FARM = {"name": "Test Dairy", "type": "Dairy", "province": "AB", "priority": "High", "emission_class": "High",
        "trajectory": "Rising", "dominant_driver": "Climate", "mean_emission": 320.0, "lat": 52.0, "lon": -113.5}
SERIES = [{"year": y, "ndvi": .5, "temp": 4, "precip": 90, "sm": .2, "ghg": 250} for y in C.YEARS]


def _run(region=None, selected=False, summaries=None, panel=False, year=None):
    summaries = summaries or {"national": NATIONAL, "regional": REGIONAL, "driver": DRIVER, "hotspots": HOT, "tier3": TIER3}
    patches = [
        mock.patch("ghg_dashboard.ee_utils.initialize_ee", return_value="mock"),
        mock.patch("ghg_dashboard.data.load_summaries", return_value=summaries),
        mock.patch("ghg_dashboard.ee_utils.layer_spec", return_value=(None, {}, 0.8)),
        mock.patch("ghg_dashboard.ee_utils.tile_url", return_value="https://example.com/{z}/{x}/{y}"),
        mock.patch("ghg_dashboard.ee_utils.farm_layer_urls", return_value=[("High", "https://example.com/{z}/{x}/{y}")]),
        mock.patch("ghg_dashboard.ee_utils.assets", return_value=mock.MagicMock()),
        mock.patch("ghg_dashboard.ee_utils.mask_display", return_value=None),
        mock.patch("ghg_dashboard.ee_utils.point_series", return_value=SERIES),
        mock.patch("ghg_dashboard.ee_utils.sample_point", return_value={"ghg": 250, "ndvi": .5, "temp": 4, "precip": 90, "sm": .2}),
        mock.patch("ghg_dashboard.ee_utils.nearest_farm", return_value=FARM),
        mock.patch("ghg_dashboard.ee_utils.list_farms", return_value=[FARM]),
    ]
    st.cache_data.clear()   # summaries() is cached across runs in-process
    for p in patches:
        p.start()
    try:
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60)
        if selected:
            at.session_state["selected_farm"] = FARM
            at.session_state["clicked_point"] = {"lat": 52.0, "lon": -113.5}
        at.run()
        if region:
            at.selectbox(key="region").select(region).run()
        return at
    finally:
        for p in patches:
            p.stop()


def _html(at):
    return " ".join(m.value for m in at.markdown)


def _html(at):
    return " ".join(m.value for m in at.markdown)


def test_single_screen_renders():
    at = _run()
    assert not at.exception, [e.value for e in at.exception]
    html = _html(at)
    assert "agricultural emissions" in html and "What changed" in html and "Regional intelligence" in html
    assert len(at.tabs) == 0                       # one screen, no tabs
    assert at.button(key="update_map") is not None and at.button(key="play") is not None


def test_region_selection_opens_panel_with_insights():
    at = _run(region="Alberta:Central")
    assert not at.exception, [e.value for e in at.exception]
    html = _html(at)
    assert "Regional intelligence" in html and "level" in html and "Ranks" in html


def test_right_panel_and_footer_always_present():
    at = _run()
    assert not at.exception, [e.value for e in at.exception]
    html = _html(at)
    assert "Validated" in html and "P.J. Prajesh" in html and "visit" in html


def test_missing_driver_region_does_not_crash():
    at = _run(region=NAMES[-1])   # the region without a driver row
    assert not at.exception, [e.value for e in at.exception]


def test_farm_selected_view():
    at = _run(selected=True, panel=True)
    assert not at.exception, [e.value for e in at.exception]


def test_empty_assets_do_not_crash():
    at = _run(panel=True, summaries={"national": [], "regional": [], "driver": [], "hotspots": [], "tier3": []})
    assert not at.exception, [e.value for e in at.exception]
    assert "No national summary" in _html(at)
