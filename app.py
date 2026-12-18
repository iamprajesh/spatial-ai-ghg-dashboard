# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Spatial GHG Monitor — one full-screen map with a floating control panel, a slide-out insight panel and a year timeline."""
from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.parse import urlencode

import folium
import pandas as pd
import streamlit as st
from branca.element import MacroElement
from folium.plugins import SideBySideLayers
from jinja2 import Template
from streamlit_folium import st_folium

from ghg_dashboard import charts, config as C, ee_utils, export, insights, logic, reference, ui, visits
from ghg_dashboard.data import load_summaries

ROOT = Path(__file__).parent
st.set_page_config(page_title="Spatial GHG Monitor", page_icon=str(ROOT / "assets" / "logo-compact.png"),
                   layout="wide", initial_sidebar_state="collapsed")

UNIT = "kg CO₂e/ha/yr"
ALL = "All Regions"
YEARS = C.YEARS
PLAY_SECONDS = 2.0
ss = st.session_state


def plot(fig, **kw):
    return st.plotly_chart(charts.big(fig), **kw)


try:
    DARK = st.context.theme.type == "dark"
except Exception:  # older runtimes / tests
    DARK = False
charts.set_theme(DARK)


# ── Earth Engine access (unchanged connection / asset logic) ────────────────
@st.cache_resource(show_spinner="Connecting to Google Earth Engine…")
def init_ee():
    return ee_utils.initialize_ee()


@st.cache_data(ttl=3600, show_spinner="Loading national and regional summaries…")
def summaries():
    return load_summaries()


@st.cache_data(ttl=1800, show_spinner=False)
def layer_url(layer: str, year: int):
    image, vis, opacity = ee_utils.layer_spec(layer, year, summaries()["tier3"])
    return ee_utils.tile_url(image, vis), opacity


@st.cache_data(ttl=1800, show_spinner=False)
def overlay_url(kind: str):
    a = ee_utils.assets()
    if kind == "crops":
        return ee_utils.tile_url(a.aafc_mask.selfMask(), C.VIS["crops"]), .38
    return ee_utils.tile_url(ee_utils.mask_display(a.hotspots), C.VIS["hotspots"]), .62


@st.cache_data(ttl=3600, show_spinner=False)
def farm_list(): return ee_utils.list_farms()
@st.cache_data(ttl=1800, show_spinner=False)
def farm_urls(emission, priority, trajectory): return ee_utils.farm_layer_urls(emission, priority, trajectory)
@st.cache_data(ttl=3600, show_spinner=False)
def point_series(lat, lon): return ee_utils.point_series(lat, lon)
@st.cache_data(ttl=3600, show_spinner=False)
def point_sample(lat, lon, year): return ee_utils.sample_point(lat, lon, year)


try:
    init_ee()
    DATA = summaries()
except Exception as exc:
    st.error("Google Earth Engine connection or summary-asset loading failed.")
    st.code(str(exc))
    st.info("Check Streamlit Secrets [gcp_service_account], EE_PROJECT, and sharing permissions for the configured GEE assets.")
    st.stop()
NATIONAL, REGIONAL, DRIVERS, HOTSPOTS, TIER3 = (DATA[k] for k in ("national", "regional", "driver", "hotspots", "tier3"))
REGION_NAMES = [r["name"] for r in C.REGION_SPECS]
REGION_BY_NAME = {r["name"]: r for r in C.REGION_SPECS}
LABEL_TO_REGION = {insights.short_region(n): n for n in REGION_NAMES}
num = logic.to_number

for row in REGIONAL:   # canonical names + numeric fields (EE may export numbers as strings)
    logic.patch_region_name(row, {x["id"]: x["name"] for x in C.REGION_SPECS})
    if row.get("mean_emission_per_ha") is None and row.get("mean_emission") is not None:
        row["mean_emission_per_ha"] = row["mean_emission"]
    row["year"] = int(num(row.get("year"))) if num(row.get("year")) is not None else None
    row["mean_emission_per_ha"] = num(row.get("mean_emission_per_ha"))
for row in TIER3:
    row["year"] = int(num(row.get("year"))) if num(row.get("year")) is not None else None

UNC = reference.uncertainty()
REL_UNC = insights.relative_uncertainty(UNC.to_dict("records")) if not UNC.empty else None
CHECKS, NIRV = reference.validation_checks(), reference.nir_validation()

# ── State (initialised once from the URL so views are shareable) ────────────
QP = st.query_params


def _qp_int(key, default):
    try:
        v = int(QP.get(key, default))
        return v if v in YEARS else default
    except (TypeError, ValueError):
        return default


if "init" not in ss:
    ss.year = _qp_int("y", YEARS[-1])
    ss.base = _qp_int("b", YEARS[0])
    ss.region = QP.get("r") if QP.get("r") in REGION_NAMES else ALL
    ss.layer = QP.get("l") if QP.get("l") in C.LEFT_LAYERS else "GHG Emissions"
    ss.compare = QP.get("cmp") == "1"
    ss.compare_layer = QP.get("cl") if QP.get("cl") in C.RIGHT_LAYERS else "GHG Emissions"
    ss.basemap = QP.get("bm") if QP.get("bm") in ("OpenStreetMap", "Hybrid") else "OpenStreetMap"
    ss.overlays = ["Regions"]
    ss.playing = False
    ss.map_center, ss.map_zoom, ss.fly = [51.0, -94.0], 3.75, 0
    if ss.region != ALL:
        b_ = REGION_BY_NAME[ss.region]["bounds"]
        ss.map_center, ss.map_zoom = [(b_[1] + b_[3]) / 2, (b_[0] + b_[2]) / 2], 6.5
    ss.clicked_point = None
    ss.selected_farm = None
    ss.map_nonce = 0
    ss._last_region = None
    ss._tokens = {}
    ss.init = True


def _apply_cmd():
    choice = ss.get("cmd")
    if not choice:
        return
    kind, _, val = choice.partition("|")
    if kind == "region":
        ss.region = val
    elif kind == "layer":
        ss.layer = val
    elif kind == "year":
        ss.year = int(val)
    elif kind == "all":
        ss.region = ALL
    ss.cmd = None


def _set_year_from_slider():
    ss.year = int(ss.yr_slider)


def _toggle_play():
    ss.playing = not ss.playing
    ss._tick = time.time()


def _pick_region(name):
    if name in REGION_BY_NAME:
        ss.region = name


def _on_rank():
    ev = ss.get(f"rank_{ss.region}")
    pts = ev.selection.points if ev else []
    if pts:
        cd = pts[0].get("customdata")
        cd = cd[0] if isinstance(cd, (list, tuple)) else cd
        _pick_region(cd)


def _on_trend():
    ev = ss.get(f"trend_{ss.region}_{ss.year}")
    pts = ev.selection.points if ev else []
    if pts:
        try:
            y = int(round(float(pts[0]["x"])))
            if y in YEARS:
                ss.year = y
        except (KeyError, TypeError, ValueError):
            pass


def _on_table():
    ev = ss.get(f"table_{ss.region}")
    rows = ev.selection.rows if ev else []
    order = ss.get("_table_order") or []
    if rows and rows[0] < len(order):
        _pick_region(order[rows[0]])


# ── Data accessors ──────────────────────────────────────────────────────────
def national_row(y): return next((r for r in NATIONAL if int(num(r.get("year")) or -1) == y), None)
def regional_year(y): return [r for r in REGIONAL if r.get("year") == y and r.get("region_name")]
def tier3_row(name, y): return next((r for r in TIER3 if r.get("region_name") == name and r.get("year") == y), None)


def intensity(region, y):
    if region == ALL:
        n = national_row(y)
        return num(n.get("mean_emission_intensity_kg_ha_yr")) if n else None
    return insights.series_for(REGIONAL, region).get(y)


def area_mha(region, y):
    if region == ALL:
        n = national_row(y)
        return num(n.get("area_mha")) if n else None
    own = next((r for r in regional_year(y) if r.get("region_name") == region), None)
    v = num(own.get("area_Mha")) if own else None
    if v is None:
        t = tier3_row(region, y)
        v = num(t.get("total_area_Mha")) if t else None
    return v


def fmt(v, d=1):
    return "n/a" if v is None else f"{v:,.{d}f}"


year, base, region = ss.year, ss.base, ss.region

# ── Region change (from any source) → open panel, fly the map ───────────────
if ss._last_region is not None and region != ss._last_region:
    if region != ALL:
        b = REGION_BY_NAME[region]["bounds"]
        ss.map_center, ss.map_zoom = [(b[1] + b[3]) / 2, (b[0] + b[2]) / 2], 6.5
    else:
        ss.map_center, ss.map_zoom = [51.0, -94.0], 3.75
    ss.fly += 1
ss._last_region = region

# ── Visit counter (one entry per browser session) ───────────────────────────
try:
    ADMIN_KEY = os.environ.get("ADMIN_KEY") or st.secrets.get("ADMIN_KEY", "")
except Exception:
    ADMIN_KEY = ""
if "visit_logged" not in ss:
    try:
        visits.record(visits.client_info(st.context.headers), opened=f"{ss.region} · {ss.year}")
    except Exception:
        pass
    ss.is_admin = bool(ADMIN_KEY) and QP.get("admin") == ADMIN_KEY
    ss.visit_logged = True

st.markdown(ui.css(DARK), unsafe_allow_html=True)

# ════════════════════════════ MAP (full page) ════════════════════════════════
overlays = ss.get("overlays") or []
em = ss.get("facility_emission", "All")
pr = ss.get("facility_priority", "All")
tr = ss.get("facility_trajectory", "All")
show_farms = "Facilities" in overlays
farms: list[dict] = []
if show_farms:
    try:
        farms = farm_list()
    except Exception:
        farms = []


class ViewKeeper(MacroElement):
    """Remembers pan/zoom in the browser so reruns (year change, clicks, play) never reset the map view.
    The view is only reset when `fly` changes, i.e. when a region/facility is selected."""
    _template = Template("""{% macro script(this, kwargs) %}
(function(){var m={{this._parent.get_name()}},k='ghg_view',f='{{this.fly}}';
try{var st=JSON.parse(localStorage.getItem(k)||'null');if(st&&st.fly===f){m.setView(st.c,st.z,{animate:false});}}catch(e){}
m.on('moveend',function(){try{var c=m.getCenter();localStorage.setItem(k,JSON.stringify({c:[c.lat,c.lng],z:m.getZoom(),fly:f}));}catch(e){}});})();
{% endmacro %}""")

    def __init__(self, fly: str):
        super().__init__()
        self._name = "ViewKeeper"
        self.fly = fly


def build_map():
    m = folium.Map(location=ss.map_center, zoom_start=ss.map_zoom, tiles=None, control_scale=False, zoom_control="topright", prefer_canvas=True, zoom_snap=0.25, zoom_delta=0.5, scroll_wheel_zoom=True)
    ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    LABELS = "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"
    bm = ss.basemap
    if bm == "Hybrid":
        folium.TileLayer(tiles=ESRI, attr="Esri / Maxar", control=False).add_to(m)
    else:
        folium.TileLayer("OpenStreetMap", control=False).add_to(m)
    try:
        lurl, lop = layer_url(ss.layer, year)
        lt = folium.TileLayer(tiles=lurl, attr="Google Earth Engine", overlay=True, control=False, opacity=lop).add_to(m)
        if ss.compare:
            rurl, rop = layer_url(ss.compare_layer, base)
            rt = folium.TileLayer(tiles=rurl, attr="Google Earth Engine", overlay=True, control=False, opacity=rop).add_to(m)
            SideBySideLayers(lt, rt).add_to(m)
    except Exception as exc:
        st.toast(f"Could not load the selected GEE layer: {exc}")
    if bm == "Hybrid":
        folium.TileLayer(tiles=LABELS, attr="Esri labels", overlay=True, control=False).add_to(m)
    if "Crops" in overlays:
        u, o = overlay_url("crops")
        folium.TileLayer(tiles=u, attr="GEE", overlay=True, control=False, opacity=o).add_to(m)
    if "Hotspots" in overlays:
        u, o = overlay_url("hotspots")
        folium.TileLayer(tiles=u, attr="GEE", overlay=True, control=False, opacity=o).add_to(m)
    if show_farms:
        for _, u in farm_urls(em, pr, tr):
            folium.TileLayer(tiles=u, attr="GEE", overlay=True, control=False).add_to(m)
    if "Regions" in overlays:
        for r in C.REGION_SPECS:
            bb, nm = r["bounds"], r["name"]
            sel = nm == region
            folium.Rectangle([[bb[1], bb[0]], [bb[3], bb[2]]], color="#FFFFFF" if (sel and bm != "Clean") else ("#0F1B33" if sel and not DARK else "#087858"),
                             weight=3 if sel else 1.2, dash_array=None if sel else "4 6", fill=sel, fill_opacity=.08, interactive=False).add_to(m)
            d = insights.pct_change(intensity(nm, year), intensity(nm, base))
            cls = insights.direction(d)
            txt = "—" if d is None else ("0%" if abs(d) < .5 else f"{d:+.0f}%".replace("-", "−"))
            html = f"<div class='rg {cls} {'sel' if sel else ''}'>{txt}</div>"
            folium.Marker([(bb[1] + bb[3]) / 2, (bb[0] + bb[2]) / 2], icon=folium.DivIcon(html=html, icon_size=(62, 30), icon_anchor=(31, 15)),
                          tooltip=insights.short_region(nm)).add_to(m)
    if ss.selected_farm:
        f = ss.selected_farm
        folium.Marker([f["lat"], f["lon"]], tooltip=f["name"], icon=folium.Icon(color="green", icon="industry", prefix="fa")).add_to(m)
    if ss.clicked_point:
        folium.CircleMarker([ss.clicked_point["lat"], ss.clicked_point["lon"]], radius=7, color="#087858", weight=3, fill=True, fill_color="#FFFFFF").add_to(m)
    css = (f"<style>.leaflet-container{{background:{'#0B111B' if DARK else '#E5E9EF'}}}" ".rg{font:800 15px 'Plus Jakarta Sans',system-ui,sans-serif;text-align:center;padding:5px 0;border-radius:999px;color:#fff;background:#64748B;"
           "border:2px solid rgba(255,255,255,.85);box-shadow:0 3px 10px rgba(0,0,0,.35);cursor:pointer;transition:transform .15s}"
           ".rg:hover{transform:scale(1.15)}.rg.down{background:#12A66B}.rg.up{background:#E5484D}"
           ".rg.sel{outline:3px solid #fff;box-shadow:0 0 0 6px rgba(16,185,129,.45),0 3px 12px rgba(0,0,0,.4);transform:scale(1.12)}"
           ".leaflet-tooltip{font:700 15px 'Plus Jakarta Sans',system-ui,sans-serif;border-radius:8px;border:0;box-shadow:0 4px 14px rgba(0,0,0,.25)}"
           ".leaflet-top.leaflet-right{top:50%;transform:translateY(-50%)}.leaflet-control-zoom a{width:36px!important;height:36px!important;line-height:36px!important;font-size:20px!important}</style>")
    m.get_root().header.add_child(folium.Element(css))
    ViewKeeper(str(ss.fly)).add_to(m)
    return m


with st.container(key="mapstage"):
    result = st_folium(build_map(), key=f"map_{ss.map_nonce}", height=900, use_container_width=True,
                       returned_objects=["last_clicked", "last_object_clicked", "last_object_clicked_tooltip"])

if result:
    tip, obj, click = result.get("last_object_clicked_tooltip"), result.get("last_object_clicked"), result.get("last_clicked")
    tok_obj = (tip, round(obj["lat"], 6), round(obj["lng"], 6)) if (tip and obj) else None
    tok_click = (round(click["lat"], 6), round(click["lng"], 6)) if click else None
    if tok_obj and tok_obj != ss._tokens.get("obj"):
        ss._tokens["obj"], ss._tokens["click"] = tok_obj, tok_click
        if tip in LABEL_TO_REGION:
            ss.region = LABEL_TO_REGION[tip]
            st.rerun()
    elif tok_click and tok_click != ss._tokens.get("click"):
        ss._tokens["click"] = tok_click
        ss.clicked_point = {"lat": click["lat"], "lon": click["lng"]}
        try:
            ss.selected_farm = ee_utils.nearest_farm(click["lat"], click["lng"], em, pr, tr)
        except Exception:
            ss.selected_farm = None
        st.rerun()

# ════════════════════════════ FLOATING CONTROLS ══════════════════════════════
with st.container(key="glass"):
    st.markdown(ui.brand(), unsafe_allow_html=True)
    with st.container(key="cmdbox"):
        opts = ["all|"] + [f"region|{n}" for n in REGION_NAMES] + [f"layer|{n}" for n in C.LEFT_LAYERS] + [f"year|{y}" for y in YEARS]

        def _fmt_cmd(o):
            k, _, v = o.partition("|")
            return {"all": "🇨🇦  Canada — all regions", "region": f"📍  {insights.short_region(v)}", "layer": f"🗺  Layer: {v}", "year": f"📅  Year {v}"}[k]
        st.selectbox("Go to", opts, index=None, key="cmd", format_func=_fmt_cmd, on_change=_apply_cmd, label_visibility="collapsed",
                     placeholder="Search regions, layers, years…")
    st.selectbox("Layer", C.LEFT_LAYERS, key="layer")
    st.selectbox("Region", [ALL] + REGION_NAMES, key="region", format_func=lambda n: "Canada — all regions" if n == ALL else insights.short_region(n))
    st.segmented_control("Basemap", ["OpenStreetMap", "Hybrid"], key="basemap")
    st.pills("Overlays", ["Regions", "Crops", "Hotspots", "Facilities"], selection_mode="multi", key="overlays")
    st.toggle("Compare with baseline (swipe)", key="compare")
    if ss.compare:
        st.selectbox("Compare layer", C.RIGHT_LAYERS, key="compare_layer")
    st.selectbox("Baseline year (for “vs” changes)", YEARS, key="base")
    with st.expander("Facility filters & lookup"):
        st.selectbox("Emission class", ["All", "Low", "Medium-Low", "Medium-High", "High"], key="facility_emission")
        st.selectbox("Priority", ["All", "Low", "Medium", "High"], key="facility_priority")
        st.selectbox("Trajectory", ["All", "Declining", "Stable", "Rising"], key="facility_trajectory")
        if farms:
            prov = st.selectbox("Province", ["All provinces"] + sorted({str(x.get("province")) for x in farms if x.get("province")}), key="facility_province")
            subset = [x for x in farms if (prov == "All provinces" or x.get("province") == prov) and (em == "All" or x.get("emission_class") == em)
                      and (pr == "All" or x.get("priority") == pr) and (tr == "All" or x.get("trajectory") == tr)]
            if subset:
                ix = st.selectbox("Find facility", range(len(subset)), format_func=lambda i: f"{subset[i]['name']} · {subset[i]['province']}", key="facility_picker")
                if st.button("Locate facility", key="locate_facility", width="stretch"):
                    ss.selected_farm = subset[ix]
                    ss.map_center, ss.map_zoom = [subset[ix]["lat"], subset[ix]["lon"]], 10
                    ss.fly += 1
                    st.rerun()
        else:
            st.caption("Turn on the **Facilities** overlay to search and locate facilities.")
    if st.button("Refresh map tiles", icon=":material/refresh:", key="update_map", width="stretch"):
        for fn in (layer_url, overlay_url, farm_urls):
            fn.clear()
        ss.map_nonce += 1
        st.rerun()
    st.markdown("<div class='about'><b>How to use</b><br>• Click a region pill on the map, a bar, or a table row — everything updates.<br>"
                "• Drag the year slider or press Play to animate 2019–2025.<br>• Press Ctrl/⌘ + K to search regions, layers and years.<br>"
                "• Pills show the change vs the baseline year (green = lower emissions, red = higher).</div>", unsafe_allow_html=True)

# ═════════════════════════════ STORY CARD ════════════════════════════════════
h = insights.headline(NATIONAL, year, base)
with st.container(key="story"):
    if region == ALL:
        if h and h["total"] is not None:
            mv = insights.movers(REGIONAL, REGION_NAMES, year, base, 2)
            st.markdown(ui.story("Canada · agricultural emissions", year, f"{h['total']:.1f}", "Mt CO₂e", ui.delta_chip(h["delta"], base, h["dir"]),
                                 insights.summary_sentence(h, year, base), [(insights.short_region(n), d) for n, d in mv]), unsafe_allow_html=True)
        else:
            st.markdown(ui.empty(f"No national summary for {year}."), unsafe_allow_html=True)
    else:
        cur, old = intensity(region, year), intensity(region, base)
        d = insights.pct_change(cur, old)
        notes = insights.region_insights(region, year, base, REGIONAL, TIER3, DRIVERS, HOTSPOTS, farms)
        st.markdown(ui.story(insights.short_region(region), year, fmt(cur, 0), UNIT, ui.delta_chip(d, base, insights.direction(d)),
                             notes[0]["text"] if notes else "", []), unsafe_allow_html=True)

# ═════════════════════════════ TIMELINE DOCK ═════════════════════════════════
with st.container(key="dock"):
    d1, d2 = st.columns([1, 6], vertical_alignment="center")
    with d1:
        st.button("Pause" if ss.playing else "Play", icon=":material/pause:" if ss.playing else ":material/play_arrow:", key="play",
                  on_click=_toggle_play, type="primary", width="stretch")
    with d2:
        ss.yr_slider = year
        st.select_slider("Year", options=YEARS, key="yr_slider", on_change=_set_year_from_slider, label_visibility="collapsed")


with st.container(key="legend"):
    st.markdown(ui.legend([(ss.layer, f"LEFT · {year}" if ss.compare else str(year))] + ([(ss.compare_layer, f"RIGHT · {base}")] if ss.compare else [])), unsafe_allow_html=True)


@st.fragment(run_every=PLAY_SECONDS if ss.playing else None)
def _player():
    if ss.playing and time.time() - ss.get("_tick", 0) >= PLAY_SECONDS * .9:
        ss._tick = time.time()
        if ss.year < YEARS[-1]:
            ss.year += 1
        else:
            ss.playing = False
        st.rerun()


_player()

# ═════════════════════════════ TOP BAR (share / export / details) ════════════
view = {"y": ss.year, "b": ss.base, "l": ss.layer, "bm": ss.basemap}
if ss.region != ALL:
    view["r"] = ss.region
if ss.compare:
    view["cmp"], view["cl"] = "1", ss.compare_layer
for k in list(QP.keys()):
    if k not in view:
        del QP[k]
for k, v in view.items():
    if str(QP.get(k)) != str(v):
        QP[k] = str(v)


def _brief(fmt_: str) -> bytes:
    scope = "Canada" if region == ALL else insights.short_region(region)
    ser = [(y, intensity(region, y)) for y in YEARS if intensity(region, y) is not None]
    bars = [(insights.short_region(r["region_name"]), r["mean_emission_per_ha"]) for r in regional_year(year) if r.get("mean_emission_per_ha") is not None]
    if region == ALL and h and h["total"] is not None:
        big, dtxt, ddir, summ = f"{h['total']:.1f} Mt CO₂e", ("" if h["delta"] is None else f"{h['delta']:+.1f}% vs {base}"), h["dir"], insights.summary_sentence(h, year, base)
        nts = [n["text"] for n in insights.national_insights(h, insights.movers(REGIONAL, REGION_NAMES, year, base), base)]
    else:
        cur = intensity(region, year)
        d = insights.pct_change(cur, intensity(region, base))
        big, dtxt, ddir = f"{fmt(cur, 0)} {UNIT}", ("" if d is None else f"{d:+.1f}% vs {base}"), insights.direction(d)
        nts = [n["text"] for n in insights.region_insights(region, year, base, REGIONAL, TIER3, DRIVERS, HOTSPOTS)]
        summ = nts[0] if nts else ""
    src = ("Source: Spatial GHG Monitor — satellite-derived estimates (Google Earth Engine summary assets). Shaded band: national Monte-Carlo 95% CI"
           + (f" (±{REL_UNC * 100:.0f}%)" if REL_UNC else "") + f". Generated {time.strftime('%Y-%m-%d')}.")
    return export.build_brief(f"{scope} · {year}", big, dtxt, ddir, summ, ser, REL_UNC, bars, None if region == ALL else insights.short_region(region), nts, src, fmt_)


def _share_export():
    c1, c2 = st.columns(2, gap="small")
    with c1:
        with st.popover("Share", icon=":material/link:", width="stretch"):
            try:
                base_url = st.context.url.split("?")[0]
            except Exception:
                base_url = ""
            st.caption("Copy this link — it restores the year, region, layer and basemap.")
            st.code(f"{base_url}?{urlencode(view)}", language=None)
    with c2:
        with st.popover("Export", icon=":material/download:", width="stretch"):
            st.caption("One-page brief of the current view.")
            fn = f"ghg-{region.replace(':', '-').replace(' ', '')}-{year}"
            st.download_button("PNG image", data=lambda: _brief("png"), file_name=f"{fn}.png", mime="image/png", key="dl_png", icon=":material/image:", width="stretch")
            st.download_button("PDF report", data=lambda: _brief("pdf"), file_name=f"{fn}.pdf", mime="application/pdf", key="dl_pdf", icon=":material/picture_as_pdf:", width="stretch")


# ═════════════════════════════ SLIDE-OUT PANEL ═══════════════════════════════
with st.container(key="side"):
    scope_label = "Canada — all regions" if region == ALL else insights.short_region(region)
    band_html = ""
    if region != ALL:
        t3r = tier3_row(region, year)
        sc = num(t3r.get("score")) if t3r else None
        if sc is not None:
            bnd = logic.score_band(sc)
            band_html = ui.badge(bnd, ui.band_color(bnd))
    st.markdown(f"<div class='shead'><div class='eyebrow'>Regional intelligence · {year}</div><h2>{scope_label} {band_html}</h2></div>", unsafe_allow_html=True)
    _share_export()

    # Trust strip
    n_pass = int((CHECKS["status"].astype(str).str.lower() == "pass").sum()) if not CHECKS.empty else 0
    n_chk = len(CHECKS)
    r_val = next((str(r.value) for r in NIRV.itertuples() if str(r.metric) == "Pearson R"), None) if not NIRV.empty else None
    trust_txt = (f"Validated · {n_pass}/{n_chk} checks pass" if n_chk else "Validation data not found") + (f" · r = {r_val} vs NIR" if r_val else "")
    st.markdown(f"<span class='trust {'warn' if n_pass < n_chk or not n_chk else ''}'>{ui.icon('shield', 14)} {trust_txt}</span>", unsafe_allow_html=True)

    cur, old = intensity(region, year), intensity(region, base)
    d = insights.pct_change(cur, old)
    ar = area_mha(region, year)
    dtone = insights.direction(d)
    st.markdown(ui.stats([("Intensity", fmt(cur, 0), UNIT, ""), (f"vs {base}", "n/a" if d is None else f"{d:+.1f}%".replace("-", "−"), "", dtone),
                          ("Area", fmt(ar, 1), "Mha", "")]), unsafe_allow_html=True)

    st.markdown(ui.section("Insights"), unsafe_allow_html=True)
    if region == ALL:
        notes = insights.national_insights(h or {}, insights.movers(REGIONAL, REGION_NAMES, year, base, 4), base)
        if h:
            notes.insert(0, {"tone": "info", "text": insights.summary_sentence(h, year, base)})
    else:
        notes = insights.region_insights(region, year, base, REGIONAL, TIER3, DRIVERS, HOTSPOTS, farms)
    st.markdown("".join(ui.insight(n["tone"], n["text"]) for n in notes) or ui.empty("No insight available."), unsafe_allow_html=True)

    st.markdown(ui.section(f"Trend {YEARS[0]}–{YEARS[-1]} · click a point to jump to that year"), unsafe_allow_html=True)
    ser = [(y, intensity(region, y)) for y in YEARS]
    plot(charts.trend_band(ser, REL_UNC, year, base, scope_label), key=f"trend_{region}_{year}", on_select=_on_trend,
                    selection_mode="points", config={"displayModeBar": False})
    st.markdown(f"<div class='note'>Dotted line = {base} level. Shaded band = 95% uncertainty from the national Monte-Carlo run"
                + (f" (±{REL_UNC * 100:.0f}%)" if REL_UNC else "") + "; applied to regions as an approximation.</div>", unsafe_allow_html=True)

    st.markdown(ui.section(f"Regions · {year} · click a bar or a table row"), unsafe_allow_html=True)
    yr_rows = regional_year(year)
    if yr_rows:
        plot(charts.rank_bars(yr_rows, regional_year(base), region), key=f"rank_{region}", on_select=_on_rank,
                        selection_mode="points", config={"displayModeBar": False})
        st.markdown("<div class='note'>Bar colour = change vs baseline (green lower, red higher). Label = % change.</div>", unsafe_allow_html=True)
        recs = []
        for nm in REGION_NAMES:
            c_ = intensity(nm, year)
            if c_ is None:
                continue
            t3r = tier3_row(nm, year)
            sc = num(t3r.get("score")) if t3r else None
            recs.append({"name": nm, "Region": insights.short_region(nm), "Intensity": c_, "Δ %": insights.pct_change(c_, intensity(nm, base)),
                         "Score": sc, "Band": logic.score_band(sc) if sc is not None else "—",
                         "Trend": [intensity(nm, y) or 0 for y in YEARS]})
        recs.sort(key=lambda r: r["Intensity"], reverse=True)
        ss._table_order = [r["name"] for r in recs]
        df = pd.DataFrame(recs).drop(columns="name")
        sel_default = {"selection": {"rows": [ss._table_order.index(region)], "columns": [], "cells": []}} if region in ss._table_order else None
        st.dataframe(df, hide_index=True, key=f"table_{region}", on_select=_on_table, selection_mode="single-row", selection_default=sel_default,
                     column_config={"Intensity": st.column_config.NumberColumn(format="%.0f"), "Δ %": st.column_config.NumberColumn(format="%+.1f%%"),
                                    "Score": st.column_config.NumberColumn(format="%.0f"),
                                    "Trend": st.column_config.LineChartColumn(f"{YEARS[0]}–{YEARS[-1]}")})
    else:
        st.markdown(ui.empty(f"No regional records for {year}."), unsafe_allow_html=True)

    drv = [r for r in DRIVERS if region == ALL or r.get("region_name") == region]
    with st.expander("Drivers of change", expanded=region != ALL):
        if drv:
            plot(charts.driver_importance(drv, scope_label, height=240), config={"displayModeBar": False})
            plot(charts.climate_vs_management(drv, height=70, scope_label=scope_label), config={"displayModeBar": False})
            st.caption("Bars: model feature importance (%). Blue/green bar: climate vs management share of attributed variation. Not additive contributions to year-to-year change.")
        else:
            st.markdown(ui.empty(f"No driver record for {scope_label}."), unsafe_allow_html=True)
        attr = reference.attribution()
        if not attr.empty:
            st.caption("National SHAP ranking: " + " · ".join(f"{r.feature} {r.contribution_pct:.0f}%" for r in attr.itertuples()))

    with st.expander("Benchmark zones"):
        nat = national_row(year)
        if region == ALL and nat:
            plot(charts.benchmark_donut(nat.get("green_pct"), nat.get("yellow_pct"), nat.get("red_pct"), fmt(num(nat.get("score")), 0), "Score / 100"),
                            config={"displayModeBar": False})
        rows_ = [r for r in TIER3 if r.get("year") == year and (region == ALL or r.get("region_name") == region)]
        fig = charts.benchmark_heatmap(rows_) if rows_ else None
        if fig is not None:
            plot(fig, config={"displayModeBar": False})
        elif region != ALL or not nat:
            st.markdown(ui.empty("No benchmark rows for this selection."), unsafe_allow_html=True)

    with st.expander("Hotspot priorities"):
        hs = [x for x in HOTSPOTS if region == ALL or x.get("dominant_region") == region]
        if hs:
            for x in sorted(hs, key=lambda x: num(x.get("priority_rank")) or 9999)[:10]:
                st.markdown(ui.hotspot_row(f"{num(x.get('priority_rank')) or 0:.0f}", x.get("severity") or "Unknown", insights.short_region(x.get("dominant_region") or "Unknown"),
                                           f"Area {fmt(num(x.get('area_Mha')), 2)} Mha · mean {fmt(num(x.get('mean_emission')), 0)} {UNIT} · score {fmt(num(x.get('priority_score')), 2)}"),
                            unsafe_allow_html=True)
        else:
            st.markdown(ui.empty("No hotspot records for this selection."), unsafe_allow_html=True)

    with st.expander("Selected location & facility", expanded=bool(ss.clicked_point or ss.selected_farm)):
        if ss.selected_farm:
            f = ss.selected_farm
            st.markdown(f"**{f['name']}** · {f.get('province', '')} · {f.get('type', '')}")
            st.write(f"Mean emission **{fmt(f.get('mean_emission'), 0)}** {UNIT} · priority **{f.get('priority', 'n/a')}** · trend **{f.get('trajectory', 'n/a')}**")
            rec = logic.decision_recommendation(f, None, None, None)
            st.markdown(ui.insight({"error": "bad", "success": "good"}.get(rec["level"], "flat"), f"{rec['message']} {rec['detail']}"), unsafe_allow_html=True)
            try:
                sf = [r for r in point_series(f["lat"], f["lon"]) if r.get("ndvi") is not None]
                if sf:
                    for k in ("ndvi", "sm"):
                        plot(charts.env_series(sf, k), config={"displayModeBar": False})
            except Exception as exc:
                st.caption(f"Facility time series unavailable: {exc}")
        if ss.clicked_point:
            lat, lon = ss.clicked_point["lat"], ss.clicked_point["lon"]
            st.caption(f"Map point {lat:.3f}°, {lon:.3f}°")
            for y_ in (year, base):
                try:
                    p = point_sample(round(lat, 5), round(lon, 5), y_)
                    st.write(f"**{y_}** · GHG {fmt(num(p.get('ghg')), 0)} {UNIT} · NDVI {fmt(num(p.get('ndvi')), 2)} · soil moisture {fmt(num(p.get('sm')), 2)}")
                except Exception as exc:
                    st.caption(f"Point sample unavailable for {y_}: {exc}")
        if not (ss.clicked_point or ss.selected_farm):
            st.caption("Click anywhere on the map, or turn on Facilities and locate one, to inspect it here.")

    with st.expander("Data sources & trust"):
        if not CHECKS.empty:
            st.markdown("".join(ui.status_chip(f"{r.check}: {r.result:,.2f} ({r.threshold}) · {r.status}", str(r.status).lower() == "pass") for r in CHECKS.itertuples()), unsafe_allow_html=True)
        if not NIRV.empty:
            st.markdown(ui.stat_cards([(str(r.metric), str(r.value), "") for r in NIRV.itertuples()]), unsafe_allow_html=True)
        nir = reference.nir_comparison()
        if not nir.empty:
            row_ = nir[nir["year"] == year]
            row_ = row_.iloc[0] if not row_.empty else nir.iloc[-1]
            st.markdown(ui.insight("flat", f"The satellite model total ({row_['your_total_mt']:.1f} Mt in {int(row_['year'])}) covers about {row_['model_coverage_pct']:.0f}% "
                                           f"of the National Inventory Report livestock figure ({row_['total_livestock_mt']:.1f} Mt); the two are different scopes, not a like-for-like match."), unsafe_allow_html=True)
        if not UNC.empty:
            st.markdown(ui.stat_cards([(str(r.metric), f"{float(r.value):,.1f}", str(r.unit)) for r in UNC.head(6).itertuples()]), unsafe_allow_html=True)
        st.markdown("<div class='note'><b>Sources</b>: Google Earth Engine summary assets (national, regional, tier-3 benchmark, drivers, hotspots); bundled reference CSVs in <code>data/</code> "
                    "(validation, NIR comparison, Monte-Carlo uncertainty). Regional tables cover a subset of agricultural area, so regions do not sum to the national figure. "
                    "See <code>docs/data_validation_findings.md</code> for known caveats.</div>", unsafe_allow_html=True)
        st.caption("© 2026 P.J. Prajesh · Spatial GHG Monitor · AGPL-3.0-or-later")

# Ctrl/⌘+K focuses the command search
st.html("""<script>(function(){const d=window.parent&&window.parent.document||document;if(window.__ghgK)return;window.__ghgK=1;
d.addEventListener('keydown',function(e){if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();const i=d.querySelector('.st-key-cmdbox input');if(i)i.focus();}});})();</script>""",
        unsafe_allow_javascript=True)

# ═════════════════════════════ FOOTER (copyright + visits) ═══════════════════
n_visits, n_unique = visits.totals()
with st.container(key="footer"):
    st.markdown(f"© 2026 P.J. Prajesh · Spatial GHG Monitor · AGPL-3.0-or-later &nbsp;·&nbsp; 👁 <b>{n_visits:,}</b> {'visit' if n_visits == 1 else 'visits'} · <b>{n_unique:,}</b> unique {'visitor' if n_unique == 1 else 'visitors'} "
                "&nbsp;·&nbsp; <span title='Each visit logs time, IP address and browser for usage statistics.'>visits are logged</span>", unsafe_allow_html=True)
if ss.get("is_admin"):
    with st.container(key="admin"):
        with st.popover("Visitor log", icon=":material/groups:"):
            log = visits.log()
            st.caption(f"{n_visits:,} visits · {n_unique:,} unique visitors (unique = same IP + browser). Newest first.")
            st.dataframe(log, hide_index=True, height=360)
            st.download_button("Download CSV", data=log.to_csv(index=False), file_name="visitor-log.csv", mime="text/csv")
