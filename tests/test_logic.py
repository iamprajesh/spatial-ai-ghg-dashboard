from ghg_dashboard import logic


def test_to_number():
    assert logic.to_number("3.5") == 3.5
    assert logic.to_number("") is None and logic.to_number(None) is None
    assert logic.to_number("abc") is None and logic.to_number(float("nan")) is None


def test_score_band_edges():
    assert logic.score_band(66) == "Good"
    assert logic.score_band(65.9) == "Watch" and logic.score_band(33) == "Watch"
    assert logic.score_band(32.9) == "Priority Action"


def test_patch_region_name():
    row = logic.patch_region_name({"region_id": "3"}, {3: "Alberta:Central"})
    assert row["region_name"] == "Alberta:Central"


def test_benchmark_mix_and_dominant():
    rows = [{"region_name": "A_B", "score": 80}, {"region_name": "C", "score": 50}, {"region_name": "D", "score": 10}, {"region_name": "E", "score": None}]
    counts, ranked = logic.benchmark_mix(rows)
    assert counts == {"good": 1, "watch": 1, "priority": 1}
    assert [r["name"] for r in ranked] == ["A B", "C", "D"]
    assert logic.dominant_band(counts) == "priority"   # ties resolve to the most severe band, as in the GEE script


def test_driver_note():
    assert logic.driver_note(0.7).startswith("Climate")
    assert logic.driver_note(0.5).startswith("Co-equal")
    assert logic.driver_note(0.1).startswith("Management")


def test_decision_farm_priority_and_good():
    hi = logic.decision_recommendation({"name": "F1", "priority": "High"}, None, None, "All Regions")
    assert hi["status"] == "Priority Action" and hi["level"] == "error"
    good = logic.decision_recommendation({"name": "F2", "priority": "Low", "emission_class": "Low", "trajectory": "Declining"}, None, None, "All Regions")
    assert good["status"] == "Good"
    rising = logic.decision_recommendation({"name": "F3", "priority": "Low", "trajectory": "Rising"}, None, None, "All Regions")
    assert rising["status"] == "Priority Action"


def test_decision_region_and_default():
    r = logic.decision_recommendation(None, {"score": 20}, {"driver_category": "Climate-driven"}, "Alberta:Central")
    assert r["status"] == "Priority Action" and "Climate-driven" in r["detail"]
    assert logic.decision_recommendation(None, {"score": 70}, None, "X")["status"] == "Good"
    d = logic.decision_recommendation(None, None, None, "All Regions")
    assert d["status"] == "Watch" and d["title"] == "Decision recommendation"


def test_patch_region_name_canonicalizes_existing_csv_label():
    row = logic.patch_region_name({"region_id": "3", "region_name": "Alberta_Central"}, {3: "Alberta:Central"})
    assert row["region_name"] == "Alberta:Central"
