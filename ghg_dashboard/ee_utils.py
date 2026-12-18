# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Earth Engine helpers: authentication, raster stack, layer factory, farm queries."""

from __future__ import annotations

import json
import os
from typing import Optional

import ee

from . import config as C
from .logic import to_number

EE_SCOPES = ["https://www.googleapis.com/auth/earthengine"]


# ── Authentication ─────────────────────────────────────────────────────────
def _get_streamlit_service_account() -> Optional[dict]:
    """Read service-account credentials from Streamlit Secrets, if available."""
    try:
        import streamlit as st
    except ImportError:
        return None

    try:
        credentials = st.secrets.get("gcp_service_account")
        if credentials:
            return dict(credentials)
    except Exception:
        # Streamlit may be installed but secrets may not be configured locally.
        return None

    return None


def _get_earth_engine_project(info: Optional[dict] = None) -> str:
    """Resolve the Earth Engine Cloud project from Secrets, credentials, or config."""
    project = None

    try:
        import streamlit as st

        general = st.secrets.get("general", {})
        project = general.get("EE_PROJECT") if general else None
    except (ImportError, Exception):
        project = None

    project = (
        project
        or (info or {}).get("project_id")
        or os.environ.get("EE_PROJECT")
        or C.EE_PROJECT
    )

    if not project:
        raise RuntimeError(
            "Earth Engine project is not configured. Set EE_PROJECT in "
            "Streamlit Secrets [general], an EE_PROJECT environment variable, "
            "or config.py."
        )

    return str(project)


def initialize_ee(service_account_info: Optional[dict] = None) -> str:
    """Initialize Earth Engine and return the authentication method used.

    Authentication order:
      1. Explicit service-account dictionary passed by the caller.
      2. Streamlit Secrets section [gcp_service_account].
      3. EE_SERVICE_ACCOUNT_JSON environment variable.
      4. Google Application Default Credentials.
      5. Local Earth Engine credentials (for local development only).

    On Streamlit Community Cloud, configure a service account in
    Streamlit Secrets. Do not commit credentials or private keys to Git.
    """
    info = service_account_info

    if info is None:
        info = _get_streamlit_service_account()

    if info is None:
        raw_credentials = os.environ.get("EE_SERVICE_ACCOUNT_JSON")
        if raw_credentials:
            try:
                info = json.loads(raw_credentials)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    "EE_SERVICE_ACCOUNT_JSON is not valid JSON."
                ) from exc

    project = _get_earth_engine_project(info)

    if info:
        required_fields = ("client_email", "private_key")
        missing = [field for field in required_fields if not info.get(field)]
        if missing:
            raise RuntimeError(
                "The service-account credentials are missing: "
                + ", ".join(missing)
            )

        try:
            credentials = ee.ServiceAccountCredentials(
                info["client_email"],
                key_data=json.dumps(dict(info)),
            )
            ee.Initialize(credentials, project=project)
        except Exception as exc:
            raise RuntimeError(
                "Earth Engine service-account authentication failed. Check that "
                "the JSON key is valid, the Earth Engine API is enabled, the "
                "Cloud project is registered for Earth Engine, and the service "
                "account has access to the required Earth Engine assets."
            ) from exc

        return "service account"

    # ADC is useful for Google Cloud Run/Compute environments.
    try:
        import google.auth

        credentials, adc_project = google.auth.default(scopes=EE_SCOPES)
        ee.Initialize(credentials, project=project or adc_project)
        return "application default credentials"
    except Exception as adc_error:
        # Local interactive credentials are retained only as a development fallback.
        try:
            ee.Initialize(project=project)
            return "local credentials"
        except Exception as local_error:
            raise RuntimeError(
                "Could not authenticate with Earth Engine. Configure "
                "[gcp_service_account] in Streamlit Secrets for cloud deployment, "
                "or run 'earthengine authenticate' for local development."
            ) from local_error


# ── Static assets ──────────────────────────────────────────────────────────
class Assets:
    """Lazily-built ee objects (must be created after initialize_ee)."""

    def __init__(self) -> None:
        self.farms = ee.FeatureCollection(C.ASSETS["farms"])
        self.aafc_mask = ee.Image(C.ASSETS["aafc_mask"]).rename("crop_mask")
        self.hotspots = ee.Image(C.ASSETS["hotspots"]).rename("hotspot_score")
        self.tier3_class_2025 = ee.Image(C.ASSETS["tier3_class_2025"]).rename("tier3_class")
        self.tier3_score_2025 = (
            ee.Image(C.ASSETS["tier3_score_2025"]).rename("tier3_score").unmask(0)
        )
        self.canada_view = ee.Geometry.Rectangle(C.CANADA_BOUNDS, None, False)


_assets: Optional[Assets] = None


def assets() -> Assets:
    global _assets
    if _assets is None:
        _assets = Assets()
    return _assets


def image_from_pattern(pattern: str, year: int, band: str) -> ee.Image:
    return ee.Image(pattern.replace("{year}", str(int(year)))).rename(band)


def annual_stack(year: int) -> dict:
    bands = {
        key: image_from_pattern(C.IMAGE_PATTERNS[key], year, key)
        for key in ("ghg", "ndvi", "temp", "precip", "sm")
    }
    bands["stack"] = bands["ghg"].addBands(
        [bands["ndvi"], bands["temp"], bands["precip"], bands["sm"]]
    )
    bands["year"] = year
    return bands


# ── Classification layers ──────────────────────────────────────────────────
def _classify(image: ee.Image, band: str, expr: str, name: str) -> ee.Image:
    return image.expression(expr).rename(name).updateMask(image.mask())


def classify_precip(s) -> ee.Image:
    return _classify(
        s["precip"],
        "precip",
        "b('precip') < 80 ? 1 : (b('precip') <= 160 ? 2 : 3)",
        "precip_condition",
    )


def classify_sm(s) -> ee.Image:
    return _classify(
        s["sm"],
        "sm",
        "b('sm') < 0.12 ? 1 : (b('sm') < 0.18 ? 2 : "
        "(b('sm') <= 0.28 ? 3 : (b('sm') <= 0.36 ? 4 : 5)))",
        "soil_moisture_condition",
    )


def classify_temp(s) -> ee.Image:
    return _classify(
        s["temp"],
        "temp",
        "b('temp') < 0 ? 1 : (b('temp') < 8 ? 2 : "
        "(b('temp') <= 18 ? 3 : (b('temp') <= 25 ? 4 : 5)))",
        "temperature_condition",
    )


def classify_ndvi(s) -> ee.Image:
    return _classify(
        s["ndvi"],
        "ndvi",
        "b('ndvi') < 0.30 ? 1 : (b('ndvi') < 0.50 ? 2 : "
        "(b('ndvi') < 0.70 ? 3 : 4))",
        "ndvi_condition",
    )


def benchmark_performance(year: int, ghg: ee.Image) -> ee.Image:
    if int(year) == 2025:
        return assets().tier3_class_2025

    thresholds = C.BENCHMARK_THRESHOLDS
    return ghg.expression(
        "b('ghg') <= green ? 1 : (b('ghg') <= red ? 2 : 3)",
        {"green": thresholds["green"], "red": thresholds["red"]},
    ).rename("tier3_class")


def bivariate_ghg_sm(s) -> ee.Image:
    ghg = s["ghg"].unitScale(
        C.VIS["ghg"]["min"], C.VIS["ghg"]["max"]
    ).clamp(0, 1)
    moisture = s["sm"].unitScale(
        C.VIS["sm"]["min"], C.VIS["sm"]["max"]
    ).clamp(0, 1)

    return ee.Image.rgb(
        ghg.multiply(255),
        moisture.multiply(255),
        ee.Image(255)
        .subtract(ghg.multiply(150))
        .subtract(moisture.multiply(80))
        .clamp(0, 255),
    ).rename(["vis-red", "vis-green", "vis-blue"])


# ── Regional benchmark painting ────────────────────────────────────────────
NUMERIC_KEYS = {
    "year",
    "region_id",
    "mean_emission",
    "intensity_change_pct",
    "total_area_Mha",
    "green_pct",
    "yellow_pct",
    "red_pct",
    "score",
    "green_threshold",
    "red_threshold",
}


def regional_benchmark_image(
    year: int, prop: str, tier3_rows: list[dict]
) -> ee.Image:
    from .logic import score_band

    specs = {spec["id"]: spec for spec in C.REGION_SPECS}
    features = []

    for row in tier3_rows:
        if to_number(row.get("year")) != float(year):
            continue
        if to_number(row.get("score")) is None:
            continue

        region_id = to_number(row.get("region_id"))
        spec = specs.get(int(region_id)) if region_id is not None else None
        if not spec:
            continue

        score = float(row["score"])
        band = score_band(score)
        status_class = {"Good": 1, "Watch": 2, "Priority Action": 3}[band]
        properties = {
            "region_id": spec["id"],
            "score": score,
            "benchmark_status_class": status_class,
        }
        features.append(
            ee.Feature(
                ee.Geometry.Rectangle(spec["bounds"], None, False),
                properties,
            )
        )

    if not features:
        return ee.Image(0).selfMask().rename(prop)

    feature_collection = ee.FeatureCollection(features).filter(
        ee.Filter.notNull([prop])
    )
    return ee.Image().float().paint(feature_collection, prop)


# ── Display masking & layer factory ────────────────────────────────────────
def mask_display(img: ee.Image) -> ee.Image:
    return img.updateMask(assets().aafc_mask.selfMask()).clip(assets().canada_view)


def layer_spec(choice: str, year: int, tier3_rows: list[dict]):
    """Return (ee.Image, vis_params, opacity) for a dropdown choice."""
    stack = annual_stack(year)

    simple_layers = {
        "GHG Emissions": ("ghg", "ghg"),
        "NDVI": ("ndvi", "ndvi"),
        "Surface Temperature": ("temp", "temp"),
        "Precipitation": ("precip", "precip"),
        "Soil Moisture": ("sm", "sm"),
    }

    if choice in simple_layers:
        key, vis_key = simple_layers[choice]
        return mask_display(stack[key]), C.VIS[vis_key], 0.85

    condition_layers = {
        "Precipitation Condition": (classify_precip, "precip_condition"),
        "Soil Moisture Condition": (classify_sm, "sm_condition"),
        "Temperature Condition": (classify_temp, "temp_condition"),
        "NDVI Condition": (classify_ndvi, "ndvi_condition"),
    }

    if choice in condition_layers:
        classify_function, vis_key = condition_layers[choice]
        return (
            mask_display(classify_function(stack)).selfMask(),
            C.VIS[vis_key],
            0.85,
        )

    if choice == "Benchmark Performance":
        return (
            benchmark_performance(year, stack["ghg"]).selfMask(),
            C.VIS["benchmark"],
            0.85,
        )

    if choice == "Regional Benchmark Status":
        image = regional_benchmark_image(
            year, "benchmark_status_class", tier3_rows
        ).selfMask()
        return image, C.VIS["benchmark"], 0.8

    if choice == "Regional Benchmark Score":
        image = regional_benchmark_image(year, "score", tier3_rows).selfMask()
        return image, C.VIS["benchmark_score"], 0.8

    if choice == "Benchmark Score (2025)":
        return (
            mask_display(assets().tier3_score_2025),
            C.VIS["benchmark_score"],
            0.85,
        )

    return mask_display(bivariate_ghg_sm(stack)), {}, 0.85


def tile_url(image: ee.Image, vis: dict) -> str:
    return image.getMapId(vis)["tile_fetcher"].url_format


# ── Farms ──────────────────────────────────────────────────────────────────
def filtered_farms(
    emission: str = "All",
    priority: str = "All",
    trajectory: str = "All",
) -> ee.FeatureCollection:
    fields = C.FARM_FIELDS
    collection = assets().farms

    if emission != "All":
        collection = collection.filter(
            ee.Filter.eq(fields["emission_class"], emission)
        )
    if priority != "All":
        collection = collection.filter(ee.Filter.eq(fields["priority"], priority))
    if trajectory != "All":
        collection = collection.filter(
            ee.Filter.eq(fields["trajectory"], trajectory)
        )

    return collection


def farm_layer_urls(
    emission: str, priority: str, trajectory: str
) -> list[tuple[str, str]]:
    collection = filtered_farms(emission, priority, trajectory)
    output = []

    for class_name, color, label in C.FARM_CLASS_STYLES:
        styled = (
            collection.filter(
                ee.Filter.eq(C.FARM_FIELDS["emission_class"], class_name)
            )
            .style(color=color, fillColor=color, pointSize=8, width=1)
        )
        output.append((label, tile_url(styled, {})))

    return output


def _farm_to_dict(feature: dict) -> dict:
    properties = feature.get("properties", {})
    fields = C.FARM_FIELDS
    longitude, latitude = feature["geometry"]["coordinates"][:2]

    return {
        "name": properties.get(fields["name"]) or "Unknown farm",
        "type": properties.get(fields["type"]) or "N/A",
        "province": properties.get(fields["province"]) or "N/A",
        "priority": properties.get(fields["priority"]),
        "emission_class": properties.get(fields["emission_class"]),
        "trajectory": properties.get(fields["trajectory"]),
        "dominant_driver": properties.get(fields["dominant_driver"]),
        "mean_emission": to_number(properties.get(fields["mean_emission"])),
        "lat": latitude,
        "lon": longitude,
    }


def nearest_farm(
    lat: float,
    lon: float,
    emission: str = "All",
    priority: str = "All",
    trajectory: str = "All",
) -> Optional[dict]:
    point = ee.Geometry.Point([lon, lat])
    collection = (
        filtered_farms(emission, priority, trajectory)
        .filterBounds(point.buffer(C.FARM_SEARCH_RADIUS_M))
        .map(lambda feature: feature.set(
            "distance_m", feature.geometry().distance(point)
        ))
        .filter(ee.Filter.lte("distance_m", C.FARM_SEARCH_RADIUS_M))
        .sort("distance_m")
        .limit(1)
    )

    features = collection.getInfo().get("features", [])
    return _farm_to_dict(features[0]) if features else None


def search_farm(
    query: str,
    emission: str = "All",
    priority: str = "All",
    trajectory: str = "All",
) -> Optional[dict]:
    fields = C.FARM_FIELDS
    collection = filtered_farms(emission, priority, trajectory).filter(
        ee.Filter.Or(
            ee.Filter.stringContains(fields["name"], query),
            ee.Filter.stringContains(fields["province"], query),
        )
    ).limit(1)

    features = collection.getInfo().get("features", [])
    return _farm_to_dict(features[0]) if features else None


# ── Point sampling ─────────────────────────────────────────────────────────
def point_series(lat: float, lon: float) -> list[dict]:
    """Return NDVI, temperature, precipitation, soil moisture and GHG by year."""
    point = ee.Geometry.Point([lon, lat])

    def sample(year: int) -> ee.Feature:
        bands = image_from_pattern(
            C.IMAGE_PATTERNS["ndvi"], year, "ndvi"
        )
        for key in ("temp", "precip", "sm", "ghg"):
            bands = bands.addBands(
                image_from_pattern(C.IMAGE_PATTERNS[key], year, key)
            )

        values = bands.reduceRegion(
            ee.Reducer.first(),
            point,
            C.ANALYSIS_SCALE,
            maxPixels=1e13,
        )
        return ee.Feature(None, values).set("year", year)

    collection = ee.FeatureCollection([sample(year) for year in C.YEARS])
    return [
        feature["properties"]
        for feature in collection.getInfo()["features"]
    ]


def sample_point(lat: float, lon: float, year: int) -> dict:
    point = ee.Geometry.Point([lon, lat])
    return (
        annual_stack(year)["stack"]
        .reduceRegion(
            ee.Reducer.first(),
            point,
            C.ANALYSIS_SCALE,
            maxPixels=1e13,
        )
        .getInfo()
        or {}
    )


def list_farms() -> list[dict]:
    """Return farm attributes and coordinates for the searchable dropdown."""
    fields = C.FARM_FIELDS
    columns = [
        fields["name"],
        fields["type"],
        fields["province"],
        fields["priority"],
        fields["emission_class"],
        fields["trajectory"],
        fields["dominant_driver"],
        fields["mean_emission"],
    ]

    features = assets().farms.select(columns).getInfo().get("features", [])
    farms = [
        _farm_to_dict(feature)
        for feature in features
        if feature.get("geometry")
    ]
    return sorted(
        farms,
        key=lambda farm: (str(farm["province"]), str(farm["name"])),
    )
