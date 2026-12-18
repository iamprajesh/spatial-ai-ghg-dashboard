# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plain-language insights built from the summary tables (pure Python, unit-testable)."""
from __future__ import annotations

from typing import Optional

from .logic import clean_name, score_band, to_number

DRIVER_KEYS = {
    "sm_importance": "soil moisture", "precip_importance": "precipitation", "temp_importance": "temperature",
    "ndvi_importance": "vegetation greenness (NDVI)", "livestock_importance": "livestock density",
}
PROVINCE_PREFIX = {"BC": "BC", "AB": "Alberta", "SK": "Saskatchewan", "MB": "Manitoba", "ON": "Ontario",
                   "QC": "Quebec", "NB": "New Brunswick", "NS": "Nova Scotia", "PE": "PEI", "PEI": "PEI"}


def pct_change(new, old) -> Optional[float]:
    new, old = to_number(new), to_number(old)
    if new is None or old in (None, 0):
        return None
    return (new - old) / old * 100


def direction(delta: Optional[float], eps: float = 0.05) -> str:
    """Emission decreases are good (down), increases are bad (up)."""
    if delta is None or abs(delta) < eps:
        return "flat"
    return "up" if delta > 0 else "down"


def short_region(name: str) -> str:
    return clean_name(name).replace(":", " · ")


def series_for(rows: list[dict], region: str, key: str = "mean_emission_per_ha") -> dict[int, float]:
    out = {}
    for r in rows:
        if r.get("region_name") == region and r.get("year") is not None:
            v = to_number(r.get(key))
            if v is not None:
                out[int(r["year"])] = v
    return out


def movers(regional: list[dict], names: list[str], year: int, base: int, n: int = 3) -> list[tuple[str, float]]:
    """Regions with the largest change in mean intensity between base and year, largest first."""
    res = []
    for nm in names:
        s = series_for(regional, nm)
        d = pct_change(s.get(year), s.get(base))
        if d is not None:
            res.append((nm, d))
    res.sort(key=lambda x: abs(x[1]), reverse=True)
    return res[:n]


def top_driver(driver_row: Optional[dict]) -> Optional[str]:
    if not driver_row:
        return None
    best, val = None, 0.0
    for k, label in DRIVER_KEYS.items():
        v = to_number(driver_row.get(k))
        if v is not None and v > val:
            best, val = label, v
    return best


def relative_uncertainty(unc_rows: list[dict]) -> Optional[float]:
    """Half-width of the 95% CI relative to the mean (from the Monte-Carlo CSV), as a fraction."""
    m = {str(r.get("metric")): to_number(r.get("value")) for r in unc_rows}
    mean, lo, hi = m.get("Mean emission"), m.get("CI 95% lower"), m.get("CI 95% upper")
    if not mean or lo is None or hi is None or mean <= 0:
        return None
    return (hi - lo) / 2 / mean


def headline(national: list[dict], year: int, base: int) -> Optional[dict]:
    cur = next((r for r in national if to_number(r.get("year")) == year), None)
    old = next((r for r in national if to_number(r.get("year")) == base), None)
    if not cur:
        return None
    total = to_number(cur.get("total_emission_Mt_yr"))
    delta = pct_change(total, old.get("total_emission_Mt_yr") if old else None)
    return {"total": total, "delta": delta, "dir": direction(delta),
            "intensity": to_number(cur.get("mean_emission_intensity_kg_ha_yr")),
            "area": to_number(cur.get("area_mha")), "score": to_number(cur.get("score")),
            "green": to_number(cur.get("green_pct")), "yellow": to_number(cur.get("yellow_pct")), "red": to_number(cur.get("red_pct"))}


def summary_sentence(h: dict, year: int, base: int) -> str:
    if not h or h.get("total") is None:
        return "No national summary is available for this year."
    d = h.get("delta")
    trend = "" if d is None else f" That is {abs(d):.1f}% {'lower' if d < 0 else 'higher'} than {base}." if abs(d) >= 0.05 else f" That is unchanged from {base}."
    zones = {"Good": h.get("green"), "Watch": h.get("yellow"), "Priority": h.get("red")}
    zones = {k: v for k, v in zones.items() if v is not None}
    zone = f" Most mapped farmland sits in the {max(zones, key=zones.get)} band." if zones else ""
    inten = f" Average intensity is {h['intensity']:.0f} kg CO₂e per hectare." if h.get("intensity") else ""
    return f"Satellite-modelled agricultural emissions in {year}.{trend}{inten}{zone}"


def region_insights(region: str, year: int, base: int, regional: list[dict], tier3: list[dict],
                    drivers: list[dict], hotspots: list[dict], farms: Optional[list[dict]] = None) -> list[dict]:
    """Short notes: [{'tone': 'good'|'bad'|'flat'|'info', 'text': str}]."""
    notes: list[dict] = []
    label = short_region(region)
    s = series_for(regional, region)
    cur, old = s.get(year), s.get(base)
    d = pct_change(cur, old)
    drv = next((r for r in drivers if r.get("region_name") == region), None)
    why = top_driver(drv)
    if d is not None:
        dr = direction(d)
        word = "below" if d < 0 else "above"
        tone = {"down": "good", "up": "bad", "flat": "flat"}[dr]
        if dr == "flat":
            txt = f"{label} is essentially unchanged from its {base} level ({cur:.0f} kg CO₂e/ha/yr)."
        else:
            txt = f"{label} is {abs(d):.0f}% {word} its {base} level ({cur:.0f} vs {old:.0f} kg CO₂e/ha/yr)."
        if why:
            txt += f" The model's strongest driver here is {why}."
        notes.append({"tone": tone, "text": txt})
    elif cur is not None:
        notes.append({"tone": "info", "text": f"{label} averages {cur:.0f} kg CO₂e/ha/yr in {year}; no {base} value to compare."})
    else:
        notes.append({"tone": "info", "text": f"No emission record for {label} in {year}."})
    # ranking
    vals = {nm: series_for(regional, nm).get(year) for nm in {r.get("region_name") for r in regional if r.get("region_name")}}
    vals = {k: v for k, v in vals.items() if v is not None}
    if cur is not None and region in vals and len(vals) > 2:
        rank = 1 + sum(1 for v in vals.values() if v > cur)
        notes.append({"tone": "info", "text": f"Ranks {rank} of {len(vals)} regions for emission intensity (1 = highest)."})
    t3 = next((r for r in tier3 if r.get("region_name") == region and to_number(r.get("year")) == year), None)
    sc = to_number(t3.get("score")) if t3 else None
    if sc is not None:
        b = score_band(sc)
        notes.append({"tone": {"Good": "good", "Watch": "flat", "Priority Action": "bad"}[b],
                      "text": f"Benchmark score {sc:.0f}/100 — {b}."})
    hot = [h for h in hotspots if h.get("dominant_region") == region]
    if hot:
        h = sorted(hot, key=lambda x: to_number(x.get("priority_rank")) or 99)[0]
        notes.append({"tone": "bad", "text": f"Hotspot priority #{int(to_number(h.get('priority_rank')) or 0)} ({h.get('severity') or 'n/a'} severity) is centred in this region."})
    if farms:
        prov = region.split(":")[0]
        mine = [f for f in farms if PROVINCE_PREFIX.get(str(f.get("province")), str(f.get("province"))) == prov]
        if mine:
            hi = sum(1 for f in mine if f.get("priority") == "High")
            rising = sum(1 for f in mine if f.get("trajectory") == "Rising")
            notes.append({"tone": "bad" if hi else "info", "text": f"{len(mine)} listed facilities in {prov}: {hi} high priority, {rising} with a rising trajectory."})
    return notes


def national_insights(h: dict, mv: list[tuple[str, float]], base: int) -> list[dict]:
    notes = []
    for nm, d in mv:
        notes.append({"tone": "good" if d < 0 else "bad", "text": f"{short_region(nm)} moved {d:+.0f}% since {base}."})
    return notes
