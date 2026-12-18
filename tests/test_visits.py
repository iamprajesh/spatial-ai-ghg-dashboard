from ghg_dashboard import visits


def test_client_info_uses_first_forwarded_ip():
    i = visits.client_info({"X-Forwarded-For": "203.0.113.9, 10.0.0.1", "User-Agent": "UA", "Accept-Language": "en-CA,fr;q=.8"})
    assert i["ip"] == "203.0.113.9" and i["language"] == "en-CA" and len(i["visitor_id"]) == 10


def test_record_and_totals(tmp_path, monkeypatch):
    monkeypatch.setattr(visits, "DB_PATH", tmp_path / "v.db")
    assert visits.totals() == (0, 0)
    a = visits.client_info({"X-Forwarded-For": "1.1.1.1", "User-Agent": "A"})
    b = visits.client_info({"X-Forwarded-For": "2.2.2.2", "User-Agent": "B"})
    for x in (a, a, b):
        visits.record(x, "Canada · 2025")
    assert visits.totals() == (3, 2)
    log = visits.log()
    assert len(log) == 3 and set(log["IP"]) == {"1.1.1.1", "2.2.2.2"}
