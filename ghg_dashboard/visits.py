# SPDX-License-Identifier: AGPL-3.0-or-later
"""Visit counter and visitor log (SQLite).

Every new browser session is logged once: UTC time, IP address (from the proxy headers), browser, language, referrer
and the region/view it opened with. The public footer shows only the totals; the full log is visible to the owner via
the admin key (see README). Set VISITS_DB to put the database on a persistent disk — on Streamlit Community Cloud the
default location is wiped whenever the app restarts.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

DB_PATH = Path(os.environ.get("VISITS_DB", Path(__file__).resolve().parents[1] / "visits" / "visits.db"))
SCHEMA = """CREATE TABLE IF NOT EXISTS visits (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts_utc TEXT NOT NULL, visitor_id TEXT, ip TEXT, user_agent TEXT,
  language TEXT, referrer TEXT, opened TEXT)"""


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=5)
    con.execute(SCHEMA)
    return con


def client_info(headers) -> dict:
    """Pull visitor details out of the request headers (first X-Forwarded-For hop = the real client)."""
    h = {str(k).lower(): v for k, v in dict(headers or {}).items()}
    ip = (h.get("x-forwarded-for") or h.get("x-real-ip") or "").split(",")[0].strip() or "unknown"
    ua = h.get("user-agent", "")
    return {"ip": ip, "user_agent": ua, "language": (h.get("accept-language") or "").split(",")[0],
            "referrer": h.get("referer", ""), "visitor_id": hashlib.sha256(f"{ip}|{ua}".encode()).hexdigest()[:10]}


def record(info: dict, opened: str = "") -> None:
    try:
        with closing(_connect()) as con, con:
            con.execute("INSERT INTO visits (ts_utc, visitor_id, ip, user_agent, language, referrer, opened) VALUES (?,?,?,?,?,?,?)",
                        (datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), info.get("visitor_id"), info.get("ip"), info.get("user_agent"),
                         info.get("language"), info.get("referrer"), opened))
    except sqlite3.Error:
        pass   # never break the app because of the counter


def totals() -> tuple[int, int]:
    """(total visits, unique visitors)."""
    try:
        with closing(_connect()) as con:
            n, u = con.execute("SELECT COUNT(*), COUNT(DISTINCT visitor_id) FROM visits").fetchone()
            return int(n), int(u)
    except sqlite3.Error:
        return 0, 0


def log(limit: int = 1000) -> pd.DataFrame:
    try:
        with closing(_connect()) as con:
            return pd.read_sql_query("SELECT id AS '#', ts_utc AS 'Time (UTC)', visitor_id AS 'Visitor', ip AS 'IP', user_agent AS 'Browser', "
                                     "language AS 'Lang', referrer AS 'Came from', opened AS 'Opened' FROM visits ORDER BY id DESC LIMIT ?", con, params=(limit,))
    except (sqlite3.Error, pd.errors.DatabaseError):
        return pd.DataFrame()
