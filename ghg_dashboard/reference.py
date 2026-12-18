# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 P.J. Prajesh
"""Static reference tables exported from the modelling pipeline (data/*.csv).

They complement — never replace — the live GEE summary assets: NIR livestock comparison (2019–2022),
model validation checks, Monte-Carlo uncertainty. Each loader returns an empty frame if a file is missing.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"


def _read(name: str) -> pd.DataFrame:
    try:
        return pd.read_csv(DATA / name, encoding="utf-8")
    except Exception:
        return pd.DataFrame()


def nir_comparison() -> pd.DataFrame: return _read("nir_comparison_annual.csv")
def validation_checks() -> pd.DataFrame: return _read("model_validation_checks.csv")
def nir_validation() -> pd.DataFrame: return _read("nir_validation_summary.csv")
def uncertainty() -> pd.DataFrame: return _read("uncertainty_monte_carlo.csv")
def attribution() -> pd.DataFrame: return _read("attribution_features.csv")
