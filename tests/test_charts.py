import pytest

from ghg_dashboard import charts

ROWS = [{"region_name": "Alberta:Central", "mean_emission_per_ha": 250.5}, {"region_name": "BC:Fraser Valley", "mean_emission_per_ha": 220.25}]


def test_trend_has_axis_titles_and_units():
    fig = charts.emission_trend([(2019, 250.0), (2020, 255.5), (2021, 251.2)], charts.U_INT, charts.U_INT_PLAIN, 2021, 2019, "x")
    assert fig.layout.xaxis.title.text == "Year" and "kg CO₂e" in fig.layout.yaxis.title.text


def test_trend_needs_two_points():
    assert charts.emission_trend([(2019, 1.0)], "u", "u", 2019, 2019, "x").layout.annotations[0].text.startswith("A trend needs")


def test_regional_bars_sorted_with_units():
    fig = charts.regional_bars(ROWS, [], 2025, 2019, "All Regions")
    assert list(fig.data[0].y) == ["Alberta · Central", "BC · Fraser Valley"] and "kg CO₂e" in fig.layout.xaxis.title.text


def test_regional_bars_empty_explains():
    assert "No regional" in charts.regional_bars([], [], 2025, 2019, "All Regions").layout.annotations[0].text


def test_driver_charts_use_only_available_fields():
    fig = charts.driver_importance([{"ndvi_importance": 40, "sm_importance": 60}], "x")
    assert sorted(fig.data[0].y) == ["NDVI", "Soil moisture"]
    assert "not available" in charts.climate_vs_management([{"region_name": "a"}]).layout.annotations[0].text


def test_donut_rejects_missing_shares():
    assert "not available" in charts.benchmark_donut(None, 10, 10, "a", "b").layout.annotations[0].text
    assert charts.benchmark_donut(30, 40, 30, "a", "b").data[0].hole == pytest.approx(.66)
