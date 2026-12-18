#!/usr/bin/env python3
"""Inspect configured dashboard table assets in Google Earth Engine.

Run after configuring Earth Engine authentication and EE_PROJECT:
    python scripts/inspect_ee_assets.py

This script reads only a small sample of each table; it does not modify assets.
"""
from __future__ import annotations
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ee
from ghg_dashboard import config as C


def inspect(label: str, asset_id: str) -> dict:
    print(f"\n=== {label}: {asset_id} ===")
    fc = ee.FeatureCollection(asset_id)
    count = fc.size().getInfo()
    sample = fc.limit(5).getInfo().get("features", [])
    properties = sorted((sample[0].get("properties") or {}).keys()) if sample else []
    result = {"label": label, "asset_id": asset_id, "feature_count": count,
              "property_names": properties,
              "sample_records": [f.get("properties", {}) for f in sample]}
    print(json.dumps(result, indent=2, default=str))
    return result


def main() -> None:
    project = os.environ.get("EE_PROJECT", C.EE_PROJECT)
    try:
        ee.Initialize(project=project)
    except Exception as exc:
        raise SystemExit("Earth Engine authentication/initialization failed. Configure ADC or run `earthengine authenticate` locally, then retry.\n" + str(exc))
    keys = ("national", "regional", "driver", "tier3", "hotspot_priorities")
    report = [inspect(key, C.ASSETS[key]) for key in keys]
    out = ROOT / "ee_asset_inspection.json"
    out.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print(f"\nSaved inspection report: {out}")

if __name__ == "__main__":
    main()
