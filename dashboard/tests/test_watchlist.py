"""Tests for dashboard/watchlist.py. Run: python tests/test_watchlist.py (synthetic reads, no network)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import datetime as dt
import numpy as np
import pandas as pd
import crt
import watchlist as W


def read(verdict, last=100.0, wait=95.0, rr=2.0, stop=90.0, res=120.0, rsi=55.0):
    return {"verdict": verdict, "last": last, "wait_price": wait, "rr_now": rr, "stop_now": stop, "resistance": res, "rsi": rsi, "ret20": 1.0,
            "trend": "UPTREND", "lines": ["x", f"Verdict: test sentence for {verdict}."]}


def test_parse_tickers():
    assert W.parse_tickers("kfh, BOURSA  nbk;KFH\nzain") == ["KFH", "BOURSA", "NBK", "ZAIN"]
    assert W.parse_tickers("") == [] and W.parse_tickers("a b <script>") == ["A", "B"]
    assert len(W.parse_tickers(",".join(f"T{i}" for i in range(40)))) == W.MAX_TICKERS
    print("[OK] tickers: upper case, no repeats, odd characters dropped, capped")


def test_ranking_order():
    rows = W.rank([
        W.row("AVOID", read("AVOID FOR NOW"), "2026-12-27"),
        W.row("FARWAIT", read("WAIT FOR PULLBACK", wait=90.0), "2026-12-27"),
        W.row("BUYLOW", read("BUY ZONE AT LAST PRICE", rr=1.6), "2026-12-27"),
        W.row("NODATA", None, "", "Yahoo returned no data"),
        W.row("RANGE", read("RANGE: BUY LOW END ONLY", wait=99.0), "2026-12-27"),
        W.row("NEARWAIT", read("WAIT FOR PULLBACK", wait=99.0), "2026-12-27"),
        W.row("BUYHIGH", read("BUY ZONE AT LAST PRICE", rr=3.2), "2026-12-27"),
    ])
    assert [r["ticker"] for r in rows] == ["BUYHIGH", "BUYLOW", "NEARWAIT", "FARWAIT", "RANGE", "AVOID", "NODATA"], [r["ticker"] for r in rows]
    print("[OK] rank: buy zone by reward to risk, then nearest pullback, range, avoid, no data last")


def test_buy_price_and_gap():
    b = W.row("B", read("BUY ZONE AT LAST PRICE", last=100.0), "d")
    w = W.row("W", read("WAIT FOR PULLBACK", last=100.0, wait=95.0), "d")
    a = W.row("A", read("AVOID FOR NOW"), "d")
    assert b["buy"] == 100.0 and b["gap_pct"] == 0.0
    assert w["buy"] == 95.0 and abs(w["gap_pct"] + 5.0) < 1e-9
    assert a["buy"] is None and a["gap_pct"] is None                      # no buy price is shown for an avoid
    g = W.row("R", read("RANGE: BUY LOW END ONLY", last=100.0, wait=92.0), "d", range_low=97.0)
    assert g["buy"] == 97.0 and abs(g["gap_pct"] + 3.0) < 1e-9             # a range is bought at its 20 session low, as the verdict says
    assert W.row("S", {"verdict": "NOT ENOUGH DATA", "lines": []}, "")["ok"] is False
    print("[OK] buy near: last close for a buy zone, pullback level for a wait (gap -5.0%), none for avoid")


def test_row_from_the_real_stock_read():
    rng = np.random.default_rng(3); n = 300
    c = 700 * np.exp(np.cumsum(rng.normal(0.0008, 0.011, n))); o = np.r_[c[0], c[:-1]]
    df = pd.DataFrame({"date": [dt.date(2026, 2, 1) + dt.timedelta(days=i) for i in range(n)], "open": o, "high": np.maximum(o, c) * 1.004,
                       "low": np.minimum(o, c) * 0.996, "close": c, "volume": 1.0})
    sr = crt.stock_read(df, "KW", today=df["date"].iloc[-1] + dt.timedelta(days=1))
    r = W.row("KFH", sr, df["date"].iloc[-1])
    assert r["ok"] and r["verdict"] == sr["verdict"] and r["last"] == sr["last"] and r["sentence"].startswith("Verdict")
    low20 = float(df["low"].tail(20).min())
    if sr["verdict"].startswith("RANGE"):
        assert f"{low20:.4g}" in r["sentence"]
    print(f"[OK] a row built from crt.stock_read carries its verdict and prices unchanged ({r['verdict']})")


def test_table_html_is_safe_and_complete():
    rows = W.rank([W.row("KFH", read("BUY ZONE AT LAST PRICE"), "2026-12-27"), W.row("X<b>", None, "", "bad <script>alert(1)</script>"),
                   W.row("AV", read("AVOID FOR NOW"), "2026-12-27")])
    h = W.table_html(rows)
    assert "<script>" not in h and "&lt;script&gt;" in h and "X&lt;B&gt;" not in h and "X&lt;b&gt;" in h
    assert h.count("<tr>") == 4 and "Buy zone" in h and ">none<" in h and ">wait<" in h and ">now<" in h
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "watchlist.py")).read().lower()
    for bad in ("ccxt", "create_order", "requests.post", "api_key"):
        assert bad not in src
    print("[OK] table: one row per stock, text escaped, avoid shows no buy price; module has no trading surface")


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("All watchlist tests passed.")
