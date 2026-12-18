from ghg_dashboard import insights as I

REG = [{"region_name": "Saskatchewan:Central", "year": y, "mean_emission_per_ha": v} for y, v in ((2019, 200.0), (2025, 182.0))] + \
      [{"region_name": "Alberta:Central", "year": y, "mean_emission_per_ha": v} for y, v in ((2019, 200.0), (2025, 210.0))]
DRV = [{"region_name": "Saskatchewan:Central", "sm_importance": 50, "precip_importance": 20, "temp_importance": 10, "ndvi_importance": 5, "livestock_importance": 15}]


def test_pct_change_and_direction():
    assert I.pct_change(90, 100) == -10 and I.pct_change(1, 0) is None
    assert I.direction(-3) == "down" and I.direction(3) == "up" and I.direction(0.01) == "flat"


def test_region_insight_names_driver_and_direction():
    n = I.region_insights("Saskatchewan:Central", 2025, 2019, REG, [], DRV, [])
    assert n[0]["tone"] == "good" and "9% below its 2019 level" in n[0]["text"] and "soil moisture" in n[0]["text"]


def test_movers_sorted_by_size():
    assert I.movers(REG, ["Saskatchewan:Central", "Alberta:Central"], 2025, 2019)[0][0] == "Saskatchewan:Central"


def test_relative_uncertainty():
    rows = [{"metric": "Mean emission", "value": 200}, {"metric": "CI 95% lower", "value": 180}, {"metric": "CI 95% upper", "value": 220}]
    assert abs(I.relative_uncertainty(rows) - 0.1) < 1e-9


def test_headline_handles_missing_year():
    assert I.headline([], 2025, 2019) is None
