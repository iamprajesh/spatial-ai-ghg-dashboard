# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Loads the pre-computed summary tables from Earth Engine table assets."""
from __future__ import annotations

import ee

from . import config as C
from .logic import patch_region_name, to_number

REGION_LOOKUP = {s["id"]: s["name"] for s in C.REGION_SPECS}


def _rows(asset: str) -> list[dict]:
    return [f["properties"] for f in ee.FeatureCollection(asset).getInfo()["features"]]


def _with_year(rows: list[dict]) -> list[dict]:
    for r in rows:
        y = to_number(r.get("year"))
        r["year"] = int(y) if y is not None else None
    return sorted(rows, key=lambda r: r["year"] or 0)


def load_summaries() -> dict:
    patch = lambda rows: [patch_region_name(r, REGION_LOOKUP) for r in rows]  # noqa: E731
    return {
        "national": _with_year(_rows(C.ASSETS["national"])),
        "regional": patch(_with_year(_rows(C.ASSETS["regional"]))),
        "driver": patch(_rows(C.ASSETS["driver"])),
        "hotspots": _rows(C.ASSETS["hotspot_priorities"]),
        "tier3": patch(_with_year(_rows(C.ASSETS["tier3"]))),
    }
