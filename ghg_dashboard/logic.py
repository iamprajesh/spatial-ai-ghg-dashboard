# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Pure-Python helpers (no Earth Engine / Streamlit imports) so they can be unit-tested."""
from __future__ import annotations

from typing import Any, Optional

GOOD_MIN = 66
WATCH_MIN = 33

BAND_COLORS = {"Good": "#34D399", "Watch": "#F5B83D", "Priority Action": "#F2605C"}


def to_number(v: Any) -> Optional[float]:
    """Return a float, or None for empty / non-numeric / NaN values."""
    if v is None or v == "":
        return None
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return None if n != n else n


def score_band(score: float) -> str:
    if score >= GOOD_MIN:
        return "Good"
    if score >= WATCH_MIN:
        return "Watch"
    return "Priority Action"


def score_color(score: float) -> str:
    return BAND_COLORS[score_band(score)]


def clean_name(name: Optional[str]) -> str:
    return (name or "").replace("_", " ")


def patch_region_name(row: dict, lookup: dict) -> dict:
    """Canonicalize region labels against the configured region IDs.

    CSV exports may contain underscore labels while the app uses colon labels.
    Region ID is the stable key, so prefer it whenever it maps successfully.
    """
    region_id = row.get("region_id")
    if region_id not in (None, ""):
        try:
            canonical = lookup.get(int(float(region_id)))
            if canonical:
                row["region_name"] = canonical
                return row
        except (TypeError, ValueError):
            pass
    name = row.get("region_name")
    if name:
        normalized = str(name).strip().replace("_", ":", 1)
        # Region labels in config use a colon after the province; preserve any
        # remaining underscores as spaces in the descriptive part.
        if ":" in normalized:
            province, detail = normalized.split(":", 1)
            normalized = f"{province}:{detail.replace('_', ' ')}"
        row["region_name"] = normalized
    return row


def benchmark_mix(rows: list[dict]) -> tuple[dict, list[dict]]:
    """Count regions per band and return a ranked (high->low) list of {name, score}."""
    counts = {"good": 0, "watch": 0, "priority": 0}
    ranked = []
    for r in rows:
        score = to_number(r.get("score"))
        if score is None:
            continue
        name = clean_name(r.get("region_name")) or f"Region {r.get('region_id')}"
        ranked.append({"name": name, "score": score})
        band = score_band(score)
        counts["good" if band == "Good" else "watch" if band == "Watch" else "priority"] += 1
    ranked.sort(key=lambda x: x["score"], reverse=True)
    return counts, ranked


def dominant_band(counts: dict) -> str:
    dom = "good"
    if counts["watch"] >= counts["good"] and counts["watch"] >= counts["priority"]:
        dom = "watch"
    if counts["priority"] >= counts["good"] and counts["priority"] >= counts["watch"]:
        dom = "priority"
    return dom


BAND_SUMMARY = {
    "good": ("Good", "Most regions are performing in the Good band."),
    "watch": ("Watch", "Most regions are in the Watch band and need closer monitoring."),
    "priority": ("Priority Action", "Priority Action regions dominate the current year."),
}


def driver_note(ratio: float) -> str:
    if ratio > 0.6:
        return "Climate conditions dominate: weather variability (NDVI, temp, precip, SM) is the primary emission control."
    if ratio > 0.4:
        return "Co-equal drivers: climate and livestock management contribute roughly equally."
    return "Management-dominated: livestock density is the primary lever for emission reduction."


def emission_class_color(cls: Optional[str]) -> str:
    return {"High": "#F2605C", "Medium-High": "#FB923C", "Medium-Low": "#F5B83D"}.get(cls or "", "#34D399")


def severity_color(sev: Optional[str]) -> str:
    return {"Extreme": "#E879F9", "High": "#F2605C", "Medium": "#FB923C"}.get(sev or "", "#34D399")


def decision_recommendation(farm: Optional[dict], region_row: Optional[dict],
                            driver: Optional[dict], region_name: Optional[str]) -> dict:
    """Return {status, title, message, detail, level}. level: success | warning | error."""
    status, level = "Watch", "warning"
    message = "Monitor current conditions and compare benchmark movement before prioritizing intervention."
    next_step = "Review regional benchmark trend, driver mix, and farm-level outliers."

    if farm and farm.get("name"):
        cls = farm.get("emission_class") or "Unknown"
        priority = farm.get("priority") or "Unknown"
        trajectory = farm.get("trajectory") or "Unknown"
        dom = farm.get("dominant_driver") or (driver.get("driver_category") if driver else None) or "local drivers"
        if priority == "High" or cls == "High" or trajectory == "Rising":
            status, level = "Priority Action", "error"
            message = "Emissions or trend indicators point to elevated mitigation priority."
            next_step = "Review manure timing, drainage risk, feed/livestock intensity, and local mitigation planning."
        elif priority == "Low" and trajectory == "Declining":
            status, level = "Good", "success"
            message = "Current facility indicators are comparatively strong."
            next_step = "Maintain monitoring and document practices supporting the declining trajectory."
        return {"status": status, "level": level, "title": f"{status}: {farm['name']}",
                "message": message, "detail": f"Driver context: {dom}. Next step: {next_step}"}

    if region_row and region_name and region_name != "All Regions":
        score = to_number(region_row.get("score")) or 0.0
        if score >= GOOD_MIN:
            status, level = "Good", "success"
            message = "Regional benchmark score is in the Good band."
            next_step = "Protect high-performing areas and monitor farms with rising trajectories."
        elif score < WATCH_MIN:
            status, level = "Priority Action", "error"
            message = "Regional benchmark score is below the priority threshold."
            next_step = "Prioritize high-emission farms and validate climate-management drivers before intervention planning."
        detail = f"Benchmark score: {score:.3f} / 100."
        if driver:
            detail += f" Dominant driver group: {driver.get('driver_category') or 'Mixed'}."
        return {"status": status, "level": level, "title": f"{status}: {clean_name(region_name)}",
                "message": message, "detail": f"{detail} {next_step}"}

    return {"status": status, "level": level, "title": "Decision recommendation",
            "message": message, "detail": next_step}
