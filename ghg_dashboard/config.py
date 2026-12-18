# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Static configuration: asset paths, palettes, regions and legend specs."""
import os

SOURCE_URL = os.environ.get("SOURCE_URL", "")   # AGPL §13: link to the source of the running version
EE_PROJECT = os.environ.get("EE_PROJECT", "ee-iamprajesh17")
ASSET_ROOT = os.environ.get(
    "GHG_ASSET_ROOT", "projects/ee-iamprajesh17/assets/spatial_ai_ghg"
)

CANADA_BOUNDS = [-141.0, 41.0, -52.0, 84.0]          # lon_min, lat_min, lon_max, lat_max
CANADA_CENTER = [62.5, -96.5]                         # lat, lon
YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
ANALYSIS_SCALE = 1000
FARM_SEARCH_RADIUS_M = 5000
BENCHMARK_THRESHOLDS = {"green": 235.90868, "red": 303.18542}

ASSETS = {
    "farms": f"{ASSET_ROOT}/farms_named",
    "aafc_mask": f"{ASSET_ROOT}/aafc_agriculture_mask",
    "hotspots": f"{ASSET_ROOT}/hotspots_gi_star",
    "tier3_class_2025": f"{ASSET_ROOT}/tier3_classification_2025",
    "tier3_score_2025": f"{ASSET_ROOT}/tier3_score_2025",
    "national": f"{ASSET_ROOT}/national_summary",
    "regional": f"{ASSET_ROOT}/regional_summary",
    "driver": f"{ASSET_ROOT}/driver_regional_summary",
    "hotspot_priorities": f"{ASSET_ROOT}/hotspot_priorities",
    "tier3": f"{ASSET_ROOT}/tier3_regional_summary",
}

IMAGE_PATTERNS = {
    "ghg": f"{ASSET_ROOT}/emission_{{year}}",
    "ndvi": f"{ASSET_ROOT}/ndvi_{{year}}",
    "temp": f"{ASSET_ROOT}/temp_{{year}}",
    "precip": f"{ASSET_ROOT}/precip_{{year}}",
    "sm": f"{ASSET_ROOT}/sm_{{year}}",
}

FARM_FIELDS = {
    "name": "facility_name",
    "type": "farm_type",
    "province": "province",
    "priority": "priority",
    "emission_class": "emission_class",
    "trajectory": "emission_trajectory",
    "dominant_driver": "dominant_driver",
    "mean_emission": "mean_emission_kg_ha_yr",
}

VIS = {
    "ghg": {"min": 150, "max": 410, "palette": ["#1f4e79", "#66c2a5", "#ffe08a", "#f47c48", "#8c1d18"]},
    "ndvi": {"min": 0.1, "max": 0.9, "palette": ["#8c510a", "#d8b365", "#f6e8c3", "#5ab66f", "#1b7837"]},
    "temp": {"min": -5, "max": 30, "palette": ["#313695", "#74add1", "#ffffbf", "#f46d43", "#a50026"]},
    "precip": {"min": 20, "max": 220, "palette": ["#8c510a", "#d8b365", "#f6e8c3", "#80cdc1", "#35978f", "#01665e"]},
    "sm": {"min": 0.08, "max": 0.38, "palette": ["#7f3b08", "#b35806", "#f1a340", "#f7f7f7", "#74add1", "#2166ac"]},
    "hotspots": {"min": -43, "max": -40, "palette": ["#4d004b", "#810f7c", "#88419d", "#8c6bb1", "#bfd3e6"]},
    "crops": {"min": 0, "max": 1, "palette": ["#d1fa5a"]},
    "benchmark": {"min": 1, "max": 3, "palette": ["#2a9d8f", "#e9c46a", "#d62828"]},
    "benchmark_score": {"min": 0, "max": 100, "palette": ["#d62828", "#f4a261", "#e9c46a", "#90be6d", "#2a9d8f"]},
    "precip_condition": {"min": 1, "max": 3, "palette": ["#d73027", "#fee08b", "#4575b4"]},
    "sm_condition": {"min": 1, "max": 5, "palette": ["#8c510a", "#bf812d", "#dfc27d", "#80cdc1", "#01665e"]},
    "temp_condition": {"min": 1, "max": 5, "palette": ["#2c7bb6", "#74add1", "#ffffbf", "#fdae61", "#d7191c"]},
    "ndvi_condition": {"min": 1, "max": 4, "palette": ["#8c510a", "#dfc27d", "#80cdc1", "#018571"]},
}

REGION_SPECS = [
    {"id": 1, "name": "BC:Fraser Valley", "bounds": [-123.0, 49.0, -121.5, 49.5]},
    {"id": 2, "name": "BC:Vancouver Island", "bounds": [-125.3, 48.3, -123.4, 50.0]},
    {"id": 3, "name": "Alberta:Central", "bounds": [-114.5, 51.0, -112.5, 53.0]},
    {"id": 4, "name": "Alberta:Southern", "bounds": [-114.0, 49.5, -112.0, 51.0]},
    {"id": 5, "name": "Saskatchewan:Central", "bounds": [-107.0, 50.5, -104.0, 52.5]},
    {"id": 6, "name": "Manitoba:Interlake", "bounds": [-98.0, 50.0, -96.0, 52.0]},
    {"id": 7, "name": "Manitoba:Eastern", "bounds": [-97.5, 49.0, -95.5, 50.5]},
    {"id": 8, "name": "Ontario:Southern", "bounds": [-83.0, 42.0, -79.0, 44.5]},
    {"id": 9, "name": "Ontario:Eastern", "bounds": [-78.0, 43.5, -74.5, 45.5]},
    {"id": 10, "name": "Quebec:St Lawrence Valley", "bounds": [-73.0, 45.0, -70.0, 47.5]},
    {"id": 11, "name": "Quebec:Eastern Townships", "bounds": [-72.5, 45.0, -70.5, 46.0]},
    {"id": 12, "name": "New Brunswick:Central", "bounds": [-67.5, 45.5, -65.5, 47.0]},
    {"id": 13, "name": "Nova Scotia:Annapolis Valley", "bounds": [-65.5, 44.5, -64.0, 45.5]},
    {"id": 14, "name": "PEI:Central", "bounds": [-63.5, 46.0, -62.5, 46.5]},
]

LEFT_LAYERS = [
    "GHG Emissions", "NDVI", "Surface Temperature", "Precipitation", "Soil Moisture",
    "NDVI Condition", "Temperature Condition", "Precipitation Condition", "Soil Moisture Condition",
    "Regional Benchmark Status", "Regional Benchmark Score",
    "Benchmark Performance", "Benchmark Score (2025)", "Bivariate GHG x SM",
]
RIGHT_LAYERS = ["Soil Moisture", "Precipitation", "Regional Benchmark Status", "Regional Benchmark Score",
                "Benchmark Performance", "GHG Emissions", "NDVI", "Surface Temperature",
                "NDVI Condition", "Temperature Condition", "Precipitation Condition",
                "Soil Moisture Condition", "Benchmark Score (2025)", "Bivariate GHG x SM"]

_BENCH = [("#2a9d8f", "Good"), ("#e9c46a", "Watch"), ("#d62828", "Priority Action")]

LEGEND_SPECS = {
    "GHG Emissions": {"type": "continuous", "title": "GHG Emissions", "unit": "kg CO2e/ha/yr", "labels": ["Low", "Moderate", "High"], "vis": VIS["ghg"]},
    "NDVI": {"type": "continuous", "title": "NDVI", "unit": "index", "labels": ["Poor", "Moderate", "Healthy"], "vis": VIS["ndvi"]},
    "Surface Temperature": {"type": "continuous", "title": "Temperature", "unit": "°C", "labels": ["Cold", "Normal", "Hot"], "vis": VIS["temp"]},
    "Precipitation": {"type": "continuous", "title": "Precipitation", "unit": "mm", "labels": ["Dry", "Normal", "Wet"], "vis": VIS["precip"]},
    "Soil Moisture": {"type": "continuous", "title": "Soil Moisture", "unit": "m³/m³", "labels": ["Very Dry", "Normal", "Wet"], "vis": VIS["sm"]},
    "Regional Benchmark Score": {"type": "continuous", "title": "Regional Score", "unit": "0-100", "labels": ["Priority", "Watch", "Good"], "vis": VIS["benchmark_score"]},
    "Benchmark Score (2025)": {"type": "continuous", "title": "Pixel Score 2025", "unit": "0-100", "labels": ["Priority", "Watch", "Good"], "vis": VIS["benchmark_score"]},
    "Benchmark Performance": {"type": "categorical", "title": "Benchmark", "entries": _BENCH},
    "Regional Benchmark Status": {"type": "categorical", "title": "Regional Benchmark", "entries": _BENCH},
    "Precipitation Condition": {"type": "categorical", "title": "Precipitation Condition", "entries": [("#d73027", "Dry"), ("#fee08b", "Normal"), ("#4575b4", "Wet")]},
    "Soil Moisture Condition": {"type": "categorical", "title": "Soil Moisture Condition", "entries": [("#8c510a", "Very Dry"), ("#bf812d", "Dry"), ("#dfc27d", "Normal"), ("#80cdc1", "Wet"), ("#01665e", "Very Wet")]},
    "Temperature Condition": {"type": "categorical", "title": "Temperature Condition", "entries": [("#2c7bb6", "Very Cold"), ("#74add1", "Cold"), ("#ffffbf", "Normal"), ("#fdae61", "Warm"), ("#d7191c", "Hot")]},
    "NDVI Condition": {"type": "categorical", "title": "NDVI Condition", "entries": [("#8c510a", "Poor"), ("#dfc27d", "Moderate"), ("#80cdc1", "Healthy"), ("#018571", "Excellent")]},
    "Bivariate GHG x SM": {"type": "categorical", "title": "Bivariate GHG x Soil Moisture", "entries": [("#2f4f8f", "Lower GHG / drier"), ("#8f8f70", "Mixed"), ("#ff6f40", "Higher GHG / wetter")]},
}

FARM_CLASS_STYLES = [
    ("High", "#d62828", "High emission farms"),
    ("Medium-High", "#f77f00", "Medium-High emission farms"),
    ("Medium-Low", "#fcbf49", "Medium-Low emission farms"),
    ("Low", "#2a9d8f", "Low emission farms"),
]
