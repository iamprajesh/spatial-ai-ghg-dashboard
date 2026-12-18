# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Visual system for the single-screen map UI: light/dark tokens, glass panels and small HTML components.

NOTE: every snippet is built as a single line — Markdown treats indented lines as code blocks.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

from . import config as C

ASSETS = Path(__file__).resolve().parents[1] / "assets"
TEAL = "#087858"
GOOD, WATCH, BAD = "#12A66B", "#F2A516", "#E5484D"
SIDE_W = 440
LEFT_W = 340

TOKENS = {
    "light": dict(bg="#F2F4F3", text="#14241F", mute="#5B6B82", line="rgba(15,27,51,.10)", glass="rgba(255,255,255,.88)",
                  solid="#FFFFFF", chip="rgba(15,27,51,.05)", shadow="0 10px 40px rgba(15,27,51,.18)"),
    "dark": dict(bg="#0B111B", text="#E6EDF7", mute="#9AA9BF", line="rgba(255,255,255,.10)", glass="rgba(17,25,38,.74)",
                 solid="#141D2B", chip="rgba(255,255,255,.06)", shadow="0 10px 40px rgba(0,0,0,.55)"),
}

ICONS = {
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5z"/><path d="m3 13 9 5 9-5"/><path d="m3 17.5 9 5 9-5" opacity=".55"/>',
    "leaf": '<path d="M5 19C5 9 11 4 20 4c0 9-5 15-15 15z"/><path d="M5 19c3-5 6-8 10-10"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
}


def icon(name: str, size: int = 18, color: str = "currentColor") -> str:
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='{color}' "
            f"stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round' style='flex:none'>{ICONS[name]}</svg>")


@lru_cache(maxsize=4)
def _b64(name: str) -> str:
    return base64.b64encode((ASSETS / name).read_bytes()).decode()


def css(dark: bool) -> str:
    t = TOKENS["dark" if dark else "light"]
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{{--bg:{t['bg']};--tx:{t['text']};--mute:{t['mute']};--line:{t['line']};--glass:{t['glass']};--solid:{t['solid']};--chip:{t['chip']};--shadow:{t['shadow']};
  --teal:{TEAL};--good:{GOOD};--bad:{BAD};--watch:{WATCH};
  --g:.75rem;--foot:2.8rem;--lw:clamp(15rem,17vw,26rem);--rw:clamp(19rem,23vw,34rem);
  --mw:calc(100vw - var(--lw) - var(--rw) - 4*var(--g));--mc:calc(var(--lw) + 2*var(--g) + var(--mw)/2)}}
/* Scales with the screen: ~18.6px on a laptop, ~21px at 1080p, ~25px on 1440p/4K */
html{{font-size:clamp(17px,.6vw + 10px,26px)!important}}
html,body,.stApp,.stApp button,.stApp input,.stApp textarea{{font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif!important}}
.stApp{{background:var(--bg)!important;overflow:hidden}}
[data-testid="stSidebar"],[data-testid="collapsedControl"],footer,.stAppDeployButton,header[data-testid="stHeader"],[data-testid="stToolbar"]{{display:none!important}}
.block-container{{padding:0!important;max-width:none!important}}

/* ── Three panels: left info/controls · centre map · right regional intelligence ── */
.st-key-glass,.st-key-side,.st-key-mapstage,.st-key-story,.st-key-dock,.st-key-legend{{position:fixed;color:var(--tx)}}
.st-key-glass,.st-key-side{{top:var(--g);bottom:var(--foot);background:var(--solid);border:1px solid var(--line);border-radius:.9rem;box-shadow:var(--shadow);overflow-y:auto;overflow-x:hidden;z-index:60}}
.st-key-glass{{left:var(--g);width:var(--lw);padding:1.1rem 1.1rem .8rem;gap:.7rem!important}}
.st-key-side{{right:var(--g);width:var(--rw);padding:0 0 1.2rem;gap:.8rem!important}}
.st-key-side>div{{padding:0 1.2rem}}
.st-key-mapstage{{width:auto!important;height:auto!important;left:calc(var(--lw) + 2*var(--g));right:calc(var(--rw) + 2*var(--g));top:var(--g);bottom:var(--foot);z-index:1;border-radius:.9rem;overflow:hidden;
  border:1px solid var(--line);box-shadow:var(--shadow)}}
.st-key-mapstage div,.st-key-mapstage iframe{{width:100%!important;max-width:100%!important;height:100%!important;min-height:0!important;display:block;border:0;margin:0;padding:0}}
.st-key-story,.st-key-dock,.st-key-legend{{left:var(--mc);transform:translateX(-50%);z-index:70;background:var(--glass);backdrop-filter:blur(18px) saturate(1.4);-webkit-backdrop-filter:blur(18px) saturate(1.4);
  border:1px solid var(--line);border-radius:1.1rem;box-shadow:var(--shadow);height:auto!important}}
.st-key-story{{top:calc(var(--g) + .8rem);width:min(34rem,calc(var(--mw) - 2rem));padding:.5rem 1rem .5rem;text-align:center}}
.st-key-dock{{bottom:calc(var(--foot) + 1rem);width:min(38rem,calc(var(--mw) - 2rem));padding:.7rem 1.3rem .3rem}}
.st-key-legend{{bottom:calc(var(--foot) + 6.4rem);width:max-content;max-width:calc(var(--mw) - 2rem);padding:.6rem 1.1rem}}
.st-key-glass p,.st-key-side p,.st-key-glass label,.st-key-side label,.st-key-side li{{color:var(--tx)}}
.st-key-glass [data-testid="stMarkdownContainer"],.st-key-side [data-testid="stMarkdownContainer"],.st-key-story [data-testid="stMarkdownContainer"]{{margin-bottom:0!important}}
.st-key-footer{{position:fixed;left:0;right:0;bottom:0;height:var(--foot);z-index:80;display:flex;align-items:center;justify-content:center;text-align:center;color:var(--mute);font-size:.82rem;font-weight:600}}
.st-key-footer [data-testid="stMarkdownContainer"]{{text-align:center;width:100%}} .st-key-footer>div,.st-key-footer [data-testid="stElementContainer"]{{width:100%}} .st-key-footer *{{color:var(--mute)}} .st-key-footer a{{color:var(--teal)!important;text-decoration:none}}
.st-key-admin{{position:fixed;right:calc(var(--g) + 1rem);bottom:.2rem;width:auto!important;z-index:90}}

/* ── Typography pieces ── */
.brand{{display:flex;align-items:center;gap:.7rem}}
.brand img{{width:2.6rem;height:2.6rem;object-fit:contain}}
.brand b{{font-size:1.2rem;font-weight:800;letter-spacing:-.01em;color:var(--tx);line-height:1.15;display:block}}
.brand span{{display:block;font-size:.72rem;color:var(--mute);font-weight:700;letter-spacing:.06em;line-height:1.3;margin-top:.2rem}}
.about{{font-size:.9rem;line-height:1.55;color:var(--mute);font-weight:500}}
.eyebrow{{font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--teal)}}
.hero{{display:flex;align-items:center;justify-content:center;gap:.7rem;flex-wrap:wrap;margin:0 0 .2rem}}
.hero .n{{font-size:2.1rem;font-weight:800;letter-spacing:-.03em;line-height:1;color:var(--tx)}}
.hero .n small{{font-size:.85rem;font-weight:700;color:var(--mute);margin-left:.4rem;letter-spacing:0}}
.delta{{display:inline-flex;align-items:center;gap:.3rem;font-weight:800;font-size:.85rem;padding:.2rem .6rem;border-radius:999px}}
.delta.down{{background:rgba(18,166,107,.15);color:var(--good)}} .delta.up{{background:rgba(229,72,77,.15);color:var(--bad)}} .delta.flat{{background:var(--chip);color:var(--mute)}}
.sum{{font-size:.95rem;line-height:1.5;color:var(--mute);font-weight:500;margin:.2rem 0 .5rem}}
.strip{{display:flex;gap:.35rem;flex-wrap:wrap;align-items:center;justify-content:center;margin-top:.2rem}}
.strip .lab{{font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}}
.pill{{display:inline-flex;gap:.3rem;align-items:center;font-size:.76rem;font-weight:700;padding:.15rem .55rem;border-radius:999px;background:var(--chip);color:var(--tx)}}
.pill.down{{color:var(--good)}} .pill.up{{color:var(--bad)}}
.ptitle{{display:flex;align-items:center;gap:.5rem;font-size:.78rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--mute);margin:.9rem 0 .4rem}}
.shead{{padding:1.2rem 0 .3rem!important;display:flex;flex-direction:column;gap:.35rem}}
.shead h2{{font-size:1.6rem;font-weight:800;letter-spacing:-.02em;margin:0;color:var(--tx);line-height:1.2}}
.badge{{display:inline-block;font-size:.8rem;font-weight:800;padding:.2rem .65rem;border-radius:999px;color:#fff;vertical-align:middle;margin-left:.4rem}}
.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:.55rem}}
.stat{{background:var(--chip);border-radius:.9rem;padding:.65rem .8rem}}
.stat .l{{font-size:.7rem;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--mute)}}
.stat .v{{font-size:1.45rem;font-weight:800;color:var(--tx);letter-spacing:-.02em;line-height:1.25}} .stat .v small{{font-size:.72rem;color:var(--mute);font-weight:700}}
.stat .v.up{{color:var(--bad)}} .stat .v.down{{color:var(--good)}}
.insight{{display:flex;gap:.6rem;padding:.7rem .85rem;border-radius:.9rem;background:var(--chip);font-size:.95rem;line-height:1.5;color:var(--tx);margin-bottom:.5rem;border-left:.28rem solid var(--mute)}}
.insight.good{{border-left-color:var(--good)}} .insight.bad{{border-left-color:var(--bad)}} .insight.info{{border-left-color:var(--teal)}} .insight.flat{{border-left-color:var(--watch)}}
.trust{{display:inline-flex;gap:.4rem;align-items:center;font-size:.85rem;font-weight:800;padding:.3rem .7rem;border-radius:999px;background:rgba(18,166,107,.14);color:var(--good)}}
.trust.warn{{background:rgba(242,165,22,.16);color:var(--watch)}}
.note{{font-size:.82rem;line-height:1.5;color:var(--mute)}}
.empty{{padding:.9rem;border:1px dashed var(--line);border-radius:.8rem;color:var(--mute);font-size:.9rem}}
.hot{{display:flex;gap:.6rem;padding:.5rem 0;border-bottom:1px solid var(--line);font-size:.92rem;color:var(--tx)}} .hot .rk{{font-weight:800;color:var(--teal)}}
.vgrid{{display:grid;grid-template-columns:repeat(2,1fr);gap:.5rem}} .vcard{{background:var(--chip);border-radius:.8rem;padding:.55rem .7rem}}
.vcard .l{{font-size:.7rem;font-weight:700;color:var(--mute);text-transform:uppercase;letter-spacing:.05em}} .vcard .v{{font-weight:800;font-size:1.1rem;color:var(--tx)}} .vcard .u{{font-size:.75rem;color:var(--mute)}}
.chip{{display:inline-block;margin:0 .4rem .4rem 0;font-size:.82rem;font-weight:700;padding:.25rem .65rem;border-radius:999px}}
.chip.pass{{background:rgba(18,166,107,.15);color:var(--good)}} .chip.warn{{background:rgba(242,165,22,.18);color:var(--watch)}}
.legend{{display:flex;gap:2rem;align-items:flex-start;justify-content:center}}
.legend .lt{{font-size:.95rem;font-weight:800;color:var(--tx)}} .legend .lt small{{font-weight:600;color:var(--mute);font-size:.78rem}}
.legend .lh{{font-size:.68rem;font-weight:800;letter-spacing:.1em;color:var(--teal)}}
.legend .bar{{height:.7rem;border-radius:.4rem;margin:.4rem 0 .2rem;min-width:13rem}}
.legend .lr{{display:flex;justify-content:space-between;font-size:.78rem;font-weight:700;color:var(--tx)}} .legend .lr.m{{color:var(--mute);font-weight:600}}
.legend .cat{{display:flex;gap:.5rem;align-items:center;margin:.2rem 0;font-size:.85rem;font-weight:600;color:var(--tx)}} .legend .cat i{{width:.8rem;height:.8rem;border-radius:.2rem;display:inline-block}}

/* ── Widget polish ── */
.st-key-glass [data-testid="stWidgetLabel"] p,.st-key-side [data-testid="stWidgetLabel"] p{{font-size:.82rem!important;font-weight:700!important;color:var(--mute)!important}}
.st-key-glass [data-baseweb="select"] div,.st-key-glass [data-baseweb="select"] input{{font-size:1rem}}
.stApp button[kind="primary"]{{background:var(--teal)!important;border-color:var(--teal)!important;color:#fff!important;border-radius:.8rem!important;font-weight:700!important}}
.stApp button[kind="secondary"],.stApp button[kind="tertiary"]{{border-radius:.8rem!important;font-weight:700!important}}
.st-key-dock [data-testid="stHorizontalBlock"]{{align-items:center;gap:1rem;flex-direction:row!important;flex-wrap:nowrap!important}}
.st-key-dock [data-testid="stColumn"]:last-child{{flex:1 1 auto!important;min-width:0!important;width:auto!important}}
.st-key-dock [data-testid="stSlider"]{{padding:0 .4rem}}
.st-key-dock [data-testid="stColumn"]:first-child{{flex:0 0 8rem!important;min-width:8rem!important}}
.st-key-side::-webkit-scrollbar,.st-key-glass::-webkit-scrollbar{{width:.4rem}} .st-key-side::-webkit-scrollbar-thumb,.st-key-glass::-webkit-scrollbar-thumb{{background:var(--line);border-radius:.4rem}}

/* ── Phones / small tablets: panels stack and the page scrolls ── */
@media (max-width:900px){{
  .stApp{{overflow:auto}}
  .st-key-glass,.st-key-side,.st-key-mapstage,.st-key-story,.st-key-dock,.st-key-legend{{position:relative;left:auto;right:auto;top:auto;bottom:auto;transform:none;width:auto;margin:.5rem;max-height:none}}
  .st-key-mapstage{{height:62vh!important}} .st-key-legend{{width:auto}} .legend{{flex-wrap:wrap;gap:1rem}}
  .st-key-footer{{position:relative;height:auto;padding:.8rem}}
  .hero .n{{font-size:2.3rem}}
}}
@media print{{.st-key-glass,.st-key-dock{{display:none!important}}}}
</style>
"""


def brand() -> str:
    return (f"<div class='brand'><img src='data:image/png;base64,{_b64('logo-compact.png')}' alt=''>"
            "<div><b>Spatial GHG Monitor</b><span>SATELLITE · EMISSIONS · CANADA</span></div></div>")


def delta_chip(delta, base: int, direction: str) -> str:
    if delta is None:
        return ""
    arrow = {"up": "▲", "down": "▼"}.get(direction, "■")
    return f"<span class='delta {direction}'>{arrow} {abs(delta):.1f}% vs {base}</span>"


def story(scope: str, year: int, big: str, unit: str, chip: str, summary: str, movers: list[tuple[str, float]]) -> str:
    pills = "".join(f"<span class='pill {'down' if d < 0 else 'up'}'>{escape(n)} {f"{d:+.0f}%".replace("-", "−")}</span>" for n, d in movers)
    strip = f"<div class='strip'><span class='lab'>What changed</span>{pills}</div>" if pills else ""
    return (f"<div class='eyebrow'>{escape(scope)} · {year}</div><div class='hero'><div class='n'>{big}<small>{unit}</small></div>{chip}</div>"
            f"{strip}")


def insight(tone: str, text: str) -> str:
    return f"<div class='insight {tone}'>{escape(text)}</div>"


def stats(items: list[tuple[str, str, str, str]]) -> str:
    """items: (label, value, unit, tone)."""
    return "<div class='stats'>" + "".join(f"<div class='stat'><div class='l'>{escape(l)}</div><div class='v {t}'>{v}<small> {escape(u)}</small></div></div>" for l, v, u, t in items) + "</div>"


def section(text: str) -> str:
    return f"<div class='ptitle'>{escape(text)}</div>"


def empty(message: str) -> str:
    return f"<div class='empty'>{escape(message)}</div>"


def badge(text: str, color: str) -> str:
    return f"<span class='badge' style='background:{color}'>{escape(str(text))}</span>"


def band_color(band: str) -> str:
    return {"Good": GOOD, "Watch": WATCH, "Priority Action": BAD}.get(band, "#64748B")


def stat_cards(items: list[tuple[str, str, str]]) -> str:
    return "<div class='vgrid'>" + "".join(f"<div class='vcard'><div class='l'>{escape(l)}</div><div class='v'>{v}</div><div class='u'>{escape(u)}</div></div>" for l, v, u in items) + "</div>"


def status_chip(text: str, ok: bool) -> str:
    return f"<span class='chip {'pass' if ok else 'warn'}'>{escape(text)}</span>"


def hotspot_row(rank: str, severity: str, region: str, line: str) -> str:
    return f"<div class='hot'><div class='rk'>#{rank}</div><div><b>{escape(region)}</b> · {escape(severity)}<div class='note'>{line}</div></div></div>"


# ── Map legend (shown centred under the map, above the timeline) ────────────
def _legend_block(layer: str, tag: str) -> str:
    spec = C.LEGEND_SPECS.get(layer, {"type": "continuous", "title": layer, "unit": "", "labels": ["Low", "Mid", "High"],
                                      "vis": {"min": 0, "max": 1, "palette": ["#2166ac", "#f7f7f7", "#b2182b"]}})
    unit = f" <small>({escape(spec['unit'])})</small>" if spec.get("unit") else ""
    head = f"<div class='lh'>{escape(tag)}</div><div class='lt'>{escape(spec.get('title', layer))}{unit}</div>"
    if spec.get("type") == "categorical":
        body = "".join(f"<div class='cat'><i style='background:{c}'></i>{escape(lab)}</div>" for c, lab in spec["entries"])
    else:
        vis, lab = spec["vis"], spec.get("labels", ["Low", "Mid", "High"])
        body = (f"<div class='bar' style='background:linear-gradient(90deg,{','.join(vis['palette'])})'></div>"
                f"<div class='lr'><span>{vis['min']}</span><span>{vis['max']}</span></div><div class='lr m'><span>{lab[0]}</span><span>{lab[-1]}</span></div>")
    return f"<div>{head}{body}</div>"


def legend(items: list[tuple[str, str]]) -> str:
    """items: (layer name, tag such as '2025'). One legend, or two side by side in compare mode."""
    return "<div class='legend'>" + "".join(_legend_block(l, t) for l, t in items) + "</div>"
