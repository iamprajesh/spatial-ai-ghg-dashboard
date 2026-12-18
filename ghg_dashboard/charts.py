# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Plotly figures — one consistent light analytical theme (teal / navy).

Only fields that exist in the GEE summary assets are plotted; when a field is missing the figure
says so explicitly instead of drawing an empty or misleading chart.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from .logic import clean_name as _clean, to_number


def clean_name(name):
    """Display label: 'Alberta:Central' → 'Alberta · Central'."""
    return _clean(name).replace(":", " · ")

NAVY, SLATE, GRID = "#0F1B33", "#5B6B82", "#E8EDF4"
TEAL_DEEP, TEAL, TEAL_MID, TEAL_LIGHT, MINT = "#0B3D31", "#087858", "#2FA37F", "#BFE6D9", "#7CC8AE"
GOOD, WATCH, BAD, BLUE, PURPLE, AMBER = "#12A66B", "#F2A516", "#E5484D", "#3B82F6", "#7C6BC4", "#F2A516"
FONT = "Plus Jakarta Sans, system-ui, sans-serif"
HOVER_BG = "#FFFFFF"


def set_theme(dark: bool) -> None:
    """Switch chart text / grid colours for light or dark mode (call once per run, before drawing)."""
    global NAVY, SLATE, GRID, HOVER_BG
    if dark:
        NAVY, SLATE, GRID, HOVER_BG = "#E6EDF7", "#9AA9BF", "#243145", "#16202F"
    else:
        NAVY, SLATE, GRID, HOVER_BG = "#0F1B33", "#5B6B82", "#E8EDF4", "#FFFFFF"

# Unit strings used in axis titles and tooltips.
U_INT = "kg CO₂e ha⁻¹ yr⁻¹"
U_INT_PLAIN = "kg CO₂e/ha/yr"
CHART_H = 380


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _base(height: int = CHART_H, **kw) -> go.Figure:
    fig = go.Figure()
    kw.setdefault("hovermode", "closest")
    fig.update_layout(
        height=height, margin=dict(l=70, r=24, t=18, b=64),
        font=dict(family=FONT, size=14.5, color=NAVY),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5, font=dict(size=13, color=NAVY), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=HOVER_BG, bordercolor=TEAL, font=dict(size=14.5, color=NAVY, family=FONT)),
        **kw)
    fig.update_xaxes(showgrid=False, linecolor="#B9C8D0", tickcolor="#B9C8D0", tickfont=dict(color=NAVY, size=14),
                     title_font=dict(color=NAVY, size=15), title_standoff=10, automargin=True, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="#B9C8D0", tickfont=dict(color=NAVY, size=14),
                     title_font=dict(color=NAVY, size=15), title_standoff=10, automargin=True)
    return fig


def message_figure(text: str, height: int = CHART_H) -> go.Figure:
    """A clear explanation in place of an empty or misleading chart."""
    fig = _base(height)
    fig.add_annotation(text=text, x=.5, y=.5, xref="paper", yref="paper", showarrow=False, align="center",
                       font=dict(size=14, color=SLATE), bordercolor="#C9D6DD", borderwidth=1, borderpad=14, bgcolor="#F7FAFB")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def _fmt(v, d=3) -> str:
    n = to_number(v)
    return "n/a" if n is None else f"{n:,.{d}f}"


# ── Spatial Explorer: regional emission trend ───────────────────────────────
def emission_trend(series: list[tuple[int, float]], unit_axis: str, unit_plain: str, year: int, compare_year: int,
                   label: str, height: int = 360) -> go.Figure:
    """Smooth area/line trend with the reporting and comparison years highlighted."""
    pts = [(int(y), float(v)) for y, v in series if v is not None]
    if len(pts) < 2:
        return message_figure("A trend needs at least two years of data for this selection.", height)
    xs, ys = zip(*sorted(pts))
    lo, hi = min(ys), max(ys)
    pad = max((hi - lo) * 0.25, abs(hi) * 0.02, 1e-6)
    fig = _base(height, hovermode="x unified")
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers", name=label,
                             line=dict(color=TEAL, width=3.5, shape="spline", smoothing=.8),
                             marker=dict(size=9, color="#fff", line=dict(width=2.5, color=TEAL)),
                             fill="tozeroy", fillcolor=_rgba(TEAL, .13),
                             hovertemplate=f"<b>%{{y:,.3f}}</b> {unit_plain}<extra></extra>"))
    lookup = dict(pts)
    if compare_year in lookup:
        fig.add_trace(go.Scatter(x=[compare_year], y=[lookup[compare_year]], mode="markers", name=f"Comparison {compare_year}",
                                 marker=dict(size=13, color=SLATE, symbol="diamond", line=dict(width=2, color="#fff")), hoverinfo="skip"))
    if year in lookup:
        fig.add_trace(go.Scatter(x=[year], y=[lookup[year]], mode="markers+text", name=f"Reporting {year}",
                                 marker=dict(size=14, color=TEAL, line=dict(width=3, color="#fff")),
                                 text=[f"{year}: {lookup[year]:,.3f}"], textposition="top center",
                                 textfont=dict(size=13, color="#fff", family=FONT), hoverinfo="skip", cliponaxis=False))
        fig.add_annotation(x=year, y=lookup[year], text=f"<b>{year}: {lookup[year]:,.3f}</b>", showarrow=True, arrowhead=0, arrowcolor=TEAL,
                           ax=-48, ay=-36, bgcolor=TEAL, font=dict(color="#fff", size=13), borderpad=5, bordercolor=TEAL)
        fig.data[-1].update(text=None, mode="markers")
    fig.update_layout(showlegend=False, margin=dict(l=82, r=24, t=34, b=64),
                      xaxis=dict(title="Year", dtick=1, tickformat="d", range=[xs[0] - .35, xs[-1] + .35]),
                      yaxis=dict(title=f"Mean emission ({unit_axis})", range=[lo - pad, hi + pad * 1.9], tickformat=",.3f"))
    return fig


# ── Research Observatory ────────────────────────────────────────────────────
def benchmark_donut(green: float | None, yellow: float | None, red: float | None, centre_top: str, centre_bottom: str,
                    height: int = 270) -> go.Figure:
    vals = [to_number(green), to_number(yellow), to_number(red)]
    if any(v is None for v in vals) or sum(vals) <= 0:
        return message_figure("Benchmark-zone shares (green_pct, yellow_pct, red_pct) are not available for this year.", height)
    fig = _base(height, showlegend=False)
    fig.add_trace(go.Pie(labels=["Good (≤ green threshold)", "Watch", "Priority (> red threshold)"], values=vals, hole=.66, sort=False,
                         marker=dict(colors=[TEAL, "#F2C14E", BAD], line=dict(color="#fff", width=3)), textinfo="none", direction="clockwise",
                         hovertemplate="<b>%{label}</b><br>%{value:,.3f}% of mapped agricultural area<extra></extra>"))
    fig.update_layout(margin=dict(l=8, r=8, t=8, b=8))
    fig.add_annotation(text=f"<b style='font-size:26px'>{centre_top}</b><br><span style='font-size:12px;color:{SLATE}'>{centre_bottom}</span>",
                       x=.5, y=.5, showarrow=False, font=dict(color=NAVY, family=FONT))
    return fig


def composition_donut(labels: list[str], values: list[float], colors: list[str], centre_top: str, centre_bottom: str,
                      unit: str, height: int = 280) -> go.Figure:
    """Generic donut for a composition whose parts and unit come from real data."""
    if not values or sum(values) <= 0:
        return message_figure("No composition data is available for this selection.", height)
    fig = _base(height, showlegend=False)
    fig.add_trace(go.Pie(labels=labels, values=values, hole=.66, sort=False, marker=dict(colors=colors, line=dict(color="#fff", width=3)),
                         textinfo="none", direction="clockwise",
                         hovertemplate=f"<b>%{{label}}</b><br>%{{value:,.3f}} {unit}<br>%{{percent}}<extra></extra>"))
    fig.update_layout(margin=dict(l=8, r=8, t=8, b=8))
    fig.add_annotation(text=f"<b style='font-size:28px'>{centre_top}</b><br><span style='font-size:13px;color:{SLATE}'>{centre_bottom}</span>",
                       x=.5, y=.5, showarrow=False, font=dict(color=NAVY, family=FONT))
    return fig


def regional_bars(rows: list[dict], compare_rows: list[dict], year: int, compare_year: int, focus: str, height: int = CHART_H) -> go.Figure:
    df = pd.DataFrame(rows)
    if df.empty or "mean_emission_per_ha" not in df.columns:
        return message_figure("No regional mean-emission records were returned for this year.", height)
    df["mean_emission_per_ha"] = pd.to_numeric(df["mean_emission_per_ha"], errors="coerce")
    df = df.dropna(subset=["mean_emission_per_ha"]).sort_values("mean_emission_per_ha", ascending=False)
    if df.empty:
        return message_figure("Regional mean-emission values are empty for this year.", height)
    cmp_map = {r.get("region_name"): to_number(r.get("mean_emission_per_ha")) for r in compare_rows}
    df["label"] = df["region_name"].map(clean_name)
    df["cmp"] = df["region_name"].map(cmp_map)
    lo, hi = df["mean_emission_per_ha"].min(), df["mean_emission_per_ha"].max()
    span = (hi - lo) or 1.0
    shades = [TEAL_LIGHT, TEAL_MID, TEAL, TEAL_DEEP]
    colors = []
    for v, nm in zip(df["mean_emission_per_ha"], df["region_name"]):
        t = (v - lo) / span
        c = shades[min(int(t * (len(shades) - .001)), len(shades) - 1)]
        colors.append(c)
    line_colors = [NAVY if (focus != "All Regions" and nm == focus) else "rgba(0,0,0,0)" for nm in df["region_name"]]
    hover = []
    for _, r in df.iterrows():
        cv = r["cmp"]
        if cv is not None and cv == cv and cv != 0:
            d = (r["mean_emission_per_ha"] - cv) / cv * 100
            hover.append(f"{compare_year}: {cv:,.3f} {U_INT_PLAIN}<br>Change: {d:+.3f}%")
        else:
            hover.append(f"{compare_year}: n/a")
    fig = _base(height)
    fig.add_trace(go.Bar(x=df["mean_emission_per_ha"], y=df["label"], orientation="h", customdata=hover,
                         marker=dict(color=colors, line=dict(color=line_colors, width=2.5)),
                         text=[f"{v:,.3f}" for v in df["mean_emission_per_ha"]], textposition="outside", cliponaxis=False,
                         textfont=dict(size=14, color=NAVY),
                         hovertemplate=f"<b>%{{y}}</b><br>{year}: <b>%{{x:,.3f}}</b> {U_INT_PLAIN}<br>%{{customdata}}<extra></extra>"))
    fig.update_layout(bargap=.32, showlegend=False, margin=dict(l=10, r=64, t=14, b=60))
    fig.update_xaxes(title=f"Mean emission ({U_INT})", showgrid=True, gridcolor=GRID, range=[0, hi * 1.16], tickformat=",.0f")
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=14, color=NAVY))
    return fig


DRIVER_KEYS = [("ndvi_importance", "NDVI"), ("sm_importance", "Soil moisture"), ("temp_importance", "Temperature"),
               ("precip_importance", "Precipitation"), ("livestock_importance", "Livestock")]


def driver_importance(drivers: list[dict], scope_label: str, height: int = 300) -> go.Figure:
    """Ranked horizontal bars of model feature importance (%). Mean across regions when several rows are given."""
    df = pd.DataFrame(drivers)
    have = [(k, lab) for k, lab in DRIVER_KEYS if k in df.columns and pd.to_numeric(df[k], errors="coerce").notna().any()]
    if df.empty or not have:
        return message_figure("The driver asset has no importance fields for this selection.", height)
    data = sorted(((lab, float(pd.to_numeric(df[k], errors="coerce").mean())) for k, lab in have), key=lambda x: x[1], reverse=True)
    n = len(df)
    avg_note = f"mean of {n} regions" if n > 1 else "selected region"
    shades = [TEAL_DEEP, TEAL, TEAL_MID, TEAL_LIGHT, "#D3F0E8"]
    fig = _base(height)
    fig.add_trace(go.Bar(x=[d[1] for d in data], y=[d[0] for d in data], orientation="h",
                         marker=dict(color=shades[:len(data)]), text=[f"{d[1]:,.1f}%" for d in data], textposition="outside", cliponaxis=False,
                         textfont=dict(size=13, color=NAVY),
                         hovertemplate=f"<b>%{{y}}</b><br>Importance: <b>%{{x:,.3f}} %</b><br>{avg_note} · {scope_label}<extra></extra>"))
    top = max(d[1] for d in data)
    fig.update_layout(showlegend=False, bargap=.32, margin=dict(l=10, r=40, t=10, b=30))
    fig.update_xaxes(title=None, showgrid=True, gridcolor=GRID, range=[0, top * 1.25], nticks=4, tickangle=0, ticksuffix="%")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def climate_vs_management(rows: list[dict], height: int = 150, scope_label: str = "") -> go.Figure:
    """Single stacked 100 % bar: share of attribution to climate vs management."""
    df = pd.DataFrame(rows)
    for col in ("climate_pct", "management_pct"):
        df[col] = pd.to_numeric(df[col], errors="coerce") if col in df.columns else pd.Series(dtype="float64")
    df = df.dropna(subset=["climate_pct", "management_pct"])
    if df.empty:
        return message_figure("Climate / management attribution (climate_pct, management_pct) is not available for this selection.", height)
    c, m = float(df["climate_pct"].mean()), float(df["management_pct"].mean())
    fig = _base(height)
    for name, val, col in (("Climate", c, BLUE), ("Management", m, TEAL)):
        fig.add_trace(go.Bar(x=[val], y=[scope_label or "Attribution"], orientation="h", name=name, marker_color=col,
                             text=[f"{name if name == 'Climate' else 'Mgmt'} {val:.0f}%"], textposition="inside", insidetextanchor="middle", textfont=dict(color="#fff", size=13),
                             hovertemplate=f"<b>{name}</b>: %{{x:,.1f}} %<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=.15, margin=dict(l=10, r=14, t=6, b=14),
                      showlegend=False)
    fig.update_xaxes(title=None, range=[0, 100], showgrid=False, visible=False)
    fig.update_yaxes(visible=False)
    return fig


# ── Extended analyses (tabs) ────────────────────────────────────────────────
def national_trajectory(national: list[dict], height: int = 340) -> go.Figure:
    df = pd.DataFrame(national)
    need = {"year", "total_emission_Mt_yr", "mean_emission_intensity_kg_ha_yr"}
    if df.empty or not need.issubset(df.columns):
        return message_figure("National summary lacks total_emission_Mt_yr / mean_emission_intensity_kg_ha_yr.", height)
    fig = _base(height, hovermode="x unified")
    fig.add_trace(go.Scatter(x=df["year"], y=df["total_emission_Mt_yr"], name="Total emissions (Mt/yr)", mode="lines+markers",
                             line=dict(color=TEAL_DEEP, width=3, shape="spline"), marker=dict(size=8, color="#fff", line=dict(width=2.5, color=TEAL_DEEP)),
                             fill="tozeroy", fillcolor=_rgba(TEAL_DEEP, .07), hovertemplate="<b>%{y:,.3f}</b> Mt/yr"))
    fig.add_trace(go.Scatter(x=df["year"], y=df["mean_emission_intensity_kg_ha_yr"], name=f"Mean intensity ({U_INT_PLAIN})", mode="lines+markers",
                             line=dict(color=TEAL, width=3, shape="spline", dash="dot"), marker=dict(size=8, color="#fff", line=dict(width=2.5, color=TEAL)),
                             yaxis="y2", hovertemplate=f"<b>%{{y:,.3f}}</b> {U_INT_PLAIN}"))
    fig.update_layout(margin=dict(l=76, r=84, t=18, b=76), xaxis=dict(title="Year", dtick=1, tickformat="d"),
                      yaxis=dict(title="Total emissions (Mt/yr)", rangemode="tozero", tickformat=",.3f"),
                      yaxis2=dict(title=dict(text=f"Mean intensity ({U_INT})", font=dict(color=NAVY, size=13.5)), overlaying="y", side="right",
                                  showgrid=False, tickfont=dict(color=NAVY, size=14), tickformat=",.0f"))
    return fig


ENV_SERIES = [("ndvi", "NDVI · vegetation index", TEAL, "NDVI (index)", "index"),
              ("temp", "Surface temperature", AMBER, "Temperature (°C)", "°C"),
              ("precip", "Precipitation", BLUE, "Precipitation (mm)", "mm"),
              ("sm", "Soil moisture", PURPLE, "Soil moisture (m³ m⁻³)", "m³/m³"),
              ("ghg", "GHG emissions", BAD, f"GHG emissions ({U_INT})", U_INT_PLAIN)]


def env_series(rows: list[dict], key: str) -> go.Figure:
    _, title, color, axis, unit = next(s for s in ENV_SERIES if s[0] == key)
    df = pd.DataFrame(rows).sort_values("year")
    fig = _base(280)
    fig.add_trace(go.Scatter(x=df["year"], y=df[key], mode="lines+markers", line=dict(color=color, width=3, shape="spline"),
                             marker=dict(size=8, color="#fff", line=dict(width=2.5, color=color)), fill="tozeroy", fillcolor=_rgba(color, .1),
                             hovertemplate=f"<b>%{{x}}</b>: %{{y:,.3f}} {unit}<extra></extra>"))
    fig.update_layout(title=dict(text=f"<b>{title}</b>", x=0, font=dict(size=14.5, color=NAVY)), showlegend=False, margin=dict(l=76, r=20, t=44, b=56),
                      xaxis=dict(title="Year", dtick=1, tickformat="d"), yaxis=dict(title=axis, tickformat=",.3f"))
    return fig


PALETTE = [TEAL, TEAL_DEEP, BLUE, AMBER, PURPLE, BAD, "#38A3C8", "#C97B2D", "#8FA3AD", "#2E7D5B"]


def region_trends(rows: list[dict], regions: list[str], metric: str, label: str, height: int = 380) -> go.Figure:
    df = pd.DataFrame(rows)
    for col in ("region_name", "year", metric):
        if col not in df.columns:
            df[col] = pd.Series(dtype="object")
    if df.empty or not regions or not df["region_name"].notna().any():
        return message_figure("No regional records with a usable region_name were returned by the asset.", height)
    df[metric] = pd.to_numeric(df[metric], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[df["region_name"].isin(regions) & df[metric].notna() & df["year"].notna()]
    fig = _base(height, hovermode="x unified")
    for i, name in enumerate(regions):
        d = df[df["region_name"] == name].sort_values("year")
        if d.empty:
            continue
        fig.add_trace(go.Scatter(x=d["year"], y=d[metric], name=clean_name(name), mode="lines+markers",
                                 line=dict(color=PALETTE[i % len(PALETTE)], width=3, shape="spline"),
                                 marker=dict(size=7, color="#fff", line=dict(width=2.2, color=PALETTE[i % len(PALETTE)])),
                                 hovertemplate="<b>%{y:,.3f}</b>"))
    if not fig.data:
        return message_figure("No records match the selected regions and metric for this asset.", height)
    fig.update_layout(margin=dict(l=80, r=24, t=18, b=100), xaxis=dict(title="Year", dtick=1, tickformat="d"),
                      yaxis=dict(title=label, tickformat=",.3f"), legend=dict(y=-0.28))
    return fig


def benchmark_heatmap(rows: list[dict]) -> go.Figure | None:
    """Area share (%) in each benchmark zone by region; None when the required fields are missing."""
    df = pd.DataFrame(rows)
    cols = ["green_pct", "yellow_pct", "red_pct"]
    if df.empty or "region_name" not in df.columns or not all(c in df.columns for c in cols):
        return None
    df = df.copy()
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=cols)
    if df.empty:
        return None
    ABBR = {"Alberta": "AB", "Saskatchewan": "SK", "Manitoba": "MB", "Ontario": "ON", "Quebec": "QC", "New Brunswick": "NB", "Nova Scotia": "NS", "PEI": "PEI", "BC": "BC"}

    def short(n: str) -> str:
        prov, _, rest = str(n).partition(":")
        return f"{ABBR.get(prov, prov)} · {rest}" if rest else str(n)
    labels = df["region_name"].map(short)
    fig = _base(max(300, 30 * len(df) + 110), barmode="stack")
    for col, name, color in (("green_pct", "Good", GOOD), ("yellow_pct", "Watch", WATCH), ("red_pct", "Priority", BAD)):
        fig.add_trace(go.Bar(y=labels, x=df[col], name=name, orientation="h", marker=dict(color=color), text=[f"{v:.0f}" if v >= 8 else "" for v in df[col]],
                             textposition="inside", insidetextanchor="middle", textfont=dict(size=12, color="#FFFFFF"),
                             hovertemplate="<b>%{y}</b><br>" + name + ": %{x:,.1f}% of regional area<extra></extra>"))
    fig.update_layout(margin=dict(l=10, r=10, t=36, b=30), bargap=.25, legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, font=dict(size=12)))
    fig.update_xaxes(title=None, range=[0, 100], ticksuffix="%", showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=12), automargin=True)
    return fig


# ── Single-screen redesign ──────────────────────────────────────────────────
def trend_band(series: list[tuple[int, float]], rel_unc: float | None, year: int, base_year: int, label: str, height: int = 250) -> go.Figure:
    """Trend line with a shaded uncertainty band; click a point to jump to that year."""
    pts = sorted((int(y), float(v)) for y, v in series if v is not None)
    if len(pts) < 2:
        return message_figure("A trend needs at least two years of data.", height)
    xs, ys = zip(*pts)
    fig = _base(height, hovermode="closest", clickmode="event+select")
    if rel_unc:
        fig.add_trace(go.Scatter(x=list(xs) + list(xs)[::-1], y=[v * (1 + rel_unc) for v in ys] + [v * (1 - rel_unc) for v in ys][::-1],
                                 fill="toself", fillcolor=_rgba(TEAL, .16), mode="none", hoverinfo="skip", name="95% CI", showlegend=False,
                                 selected=dict(marker=dict(opacity=0)), unselected=dict(marker=dict(opacity=0))))
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers", name=label, showlegend=False,
                             line=dict(color=TEAL, width=3, shape="spline", smoothing=.6),
                             marker=dict(size=[15 if x == year else 9 for x in xs], color=[TEAL if x == year else HOVER_BG for x in xs], line=dict(width=2.5, color=TEAL)),
                             selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
                             hovertemplate="<b>%{x}</b> · %{y:,.1f} " + U_INT_PLAIN + "<extra></extra>"))
    base = dict(pts).get(base_year)
    if base is not None:
        fig.add_hline(y=base, line=dict(color=SLATE, width=1, dash="dot"), annotation_text=f"{base_year} level", annotation_position="bottom right",
                      annotation_font=dict(size=11, color=SLATE))
    lo, hi = min(ys) * (1 - (rel_unc or 0)), max(ys) * (1 + (rel_unc or 0))
    pad = (hi - lo) * .08 or 1
    fig.update_layout(margin=dict(l=52, r=12, t=8, b=34), xaxis=dict(dtick=1, tickformat="d", range=[xs[0] - .3, xs[-1] + .3], title=None),
                      yaxis=dict(range=[lo - pad, hi + pad], title=None, tickformat=",.0f"))
    return fig


def rank_bars(rows: list[dict], base_rows: list[dict], focus: str, height: int = 380) -> go.Figure:
    """Horizontal bars of regional intensity; colour = change vs base year. Click a bar to select its region."""
    base = {r.get("region_name"): to_number(r.get("mean_emission_per_ha")) for r in base_rows}
    data = [(r["region_name"], to_number(r.get("mean_emission_per_ha"))) for r in rows if to_number(r.get("mean_emission_per_ha")) is not None]
    if not data:
        return message_figure("No regional records for this year.", height)
    data.sort(key=lambda x: x[1])
    names = [d[0] for d in data]
    deltas = [((v - base[n]) / base[n] * 100) if base.get(n) else None for n, v in data]
    colors = [SLATE if d is None else (GOOD if d < -0.05 else BAD if d > 0.05 else "#94A3B8") for d in deltas]
    fig = _base(height, hovermode="closest", clickmode="event+select")
    fig.add_trace(go.Bar(y=[clean_name(n) for n in names], x=[d[1] for d in data], orientation="h", customdata=names,
                         marker=dict(color=colors, line=dict(color=[NAVY if n == focus else "rgba(0,0,0,0)" for n in names], width=[2.5 if n == focus else 0 for n in names]),
                                     opacity=1), selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
                         text=["" if d is None else ("0%" if abs(d) < .5 else f"{d:+.0f}%".replace("-", "−")) for d in deltas], textposition="outside", textfont=dict(size=11, color=NAVY), cliponaxis=False,
                         hovertemplate="<b>%{y}</b><br>%{x:,.1f} " + U_INT_PLAIN + "<extra></extra>"))
    fig.update_layout(margin=dict(l=8, r=40, t=6, b=24), bargap=.28, xaxis=dict(title=None, tickformat=",.0f"), yaxis=dict(title=None, tickfont=dict(size=11.5)))
    return fig


def big(fig: go.Figure, k: float = 1.08) -> go.Figure:
    """Scale every font size in a figure (for readability on large screens)."""
    def walk(o):
        if isinstance(o, dict):
            for key, v in o.items():
                if key.endswith("font") and isinstance(v, dict) and isinstance(v.get("size"), (int, float)):
                    v["size"] = round(v["size"] * k, 1)
                walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)
    d = fig.to_plotly_json()
    d["layout"].setdefault("font", {})
    d["layout"]["font"]["size"] = round(d["layout"]["font"].get("size", 14) * k, 1)
    walk(d)
    return go.Figure(d)
