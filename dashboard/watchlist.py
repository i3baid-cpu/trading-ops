"""Watchlist for the Stock Check tab: the Stock read for several tickers side by side, ranked by entry quality.
Read only. Pure functions here; fetching and Streamlit widgets live in crt_tab.py.

Ranking, fixed: BUY ZONE first (highest reward to risk first), then WAIT FOR PULLBACK (smallest distance to the
pullback price first), then RANGE (same), then AVOID. It orders entry quality under the Stock read rules today; it is
not a forecast and it does not look at fundamentals.
"""
from __future__ import annotations

import html
import math

ORDER = {"BUY ZONE AT LAST PRICE": 0, "WAIT FOR PULLBACK": 1, "RANGE: BUY LOW END ONLY": 2, "AVOID FOR NOW": 3}
CHIP = {"BUY ZONE AT LAST PRICE": ("Buy zone", "#19c37d"), "WAIT FOR PULLBACK": ("Wait for pullback", "#c98500"),
        "RANGE: BUY LOW END ONLY": ("Range, low end only", "#3987e5"), "AVOID FOR NOW": ("Avoid for now", "#e66767")}
MAX_TICKERS = 12


def parse_tickers(text: str) -> list[str]:
    """'kfh, BOURSA  nbk;KFH' -> ['KFH', 'BOURSA', 'NBK'] (upper case, no repeats, at most MAX_TICKERS)."""
    out: list[str] = []
    for raw in (text or "").replace(";", ",").replace("\n", ",").replace(" ", ",").split(","):
        t = raw.strip().upper()
        if t and t not in out and all(ch.isalnum() or ch in ".-=^" for ch in t):
            out.append(t)
    return out[:MAX_TICKERS]


def row(ticker: str, read: dict | None, last_date, note: str = "", range_low: float | None = None) -> dict:
    """One table row from a crt.stock_read result. read None or without prices gives a 'no result' row.
    range_low: the 20 session low, which is the buy level the read names for a RANGE verdict."""
    if not read or "last" not in read:
        return {"ticker": ticker, "ok": False, "note": note or (read or {}).get("verdict", "no data"), "rank": (9, 0.0)}
    v, last = read["verdict"], float(read["last"])
    buy_now = v.startswith("BUY")
    avoid = v.startswith("AVOID")
    buy = last if buy_now else (None if avoid else float(read["wait_price"]))
    if v.startswith("RANGE") and range_low is not None:
        buy = float(range_low)
    gap = 0.0 if buy_now else (None if avoid else (buy / last - 1) * 100)
    sentence = next((l for l in read.get("lines", []) if l.startswith("Verdict")), "")
    key = -float(read["rr_now"]) if buy_now else (abs(gap) if gap is not None else 0.0)
    return {"ticker": ticker, "ok": True, "verdict": v, "last": last, "buy": buy, "gap_pct": gap, "stop": float(read["stop_now"]),
            "target": float(read["resistance"]), "rr": float(read["rr_now"]), "rsi": float(read["rsi"]), "ret20": float(read["ret20"]),
            "trend": read.get("trend", ""), "last_date": str(last_date), "sentence": sentence, "rank": (ORDER.get(v, 8), key)}


def rank(rows: list[dict]) -> list[dict]:
    return sorted(rows, key=lambda r: r["rank"])


def _n(x: float | None) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "none"
    return f"{x:,.4g}" if abs(x) < 10000 else f"{x:,.0f}"


def table_html(rows: list[dict]) -> str:
    """Ranked rows as one scrollable HTML table (first column stays in view on a phone)."""
    th = "".join(f"<th>{h}</th>" for h in ("#", "Stock", "Buy near", "Gap", "Verdict", "Last", "Stop", "Target", "R:R", "RSI", "20d", "Last close"))
    body = []
    for i, r in enumerate(rows, 1):
        t = html.escape(r["ticker"])
        if not r["ok"]:
            body.append(f"<tr><td>{i}</td><td class='tk'>{t}</td><td colspan='10' class='muted' style='text-align:left'>no result: {html.escape(str(r['note']))}</td></tr>")
            continue
        label, col = CHIP.get(r["verdict"], (r["verdict"].title(), "#9a9c99"))
        gap = "now" if r["gap_pct"] == 0 else ("wait" if r["gap_pct"] is None else f"{r['gap_pct']:+.1f}%")
        body.append(
            f"<tr><td>{i}</td><td class='tk'>{t}</td><td><b style='color:{col}'>{_n(r['buy'])}</b></td><td>{gap}</td>"
            f"<td class='v'><span class='chip' style='color:{col};border-color:{col}'>{label}</span></td>"
            f"<td>{_n(r['last'])}</td><td>{_n(r['stop'])}</td><td>{_n(r['target'])}</td>"
            f"<td>{r['rr']:.1f}</td><td>{r['rsi']:.0f}</td><td>{r['ret20']:+.1f}%</td><td class='muted'>{html.escape(r['last_date'])}</td></tr>")
    css = ("<style>.wl-wrap{overflow-x:auto;border:1px solid #2a2e38;border-radius:10px;background:#1c1f26}"
           ".wl{border-collapse:collapse;width:100%;font-family:'JetBrains Mono',ui-monospace,monospace;font-size:12.5px;white-space:nowrap}"
           ".wl th{color:#9a9c99;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;text-align:right;padding:9px 10px;border-bottom:1px solid #2a2e38}"
           ".wl td{color:#e8e8e3;text-align:right;padding:9px 10px;border-bottom:1px solid #23262e}"
           ".wl th:nth-child(-n+2),.wl td:nth-child(-n+2),.wl th:nth-child(5),.wl td.v{text-align:left}"
           ".wl td.tk,.wl th:nth-child(2){position:sticky;left:0;background:#1c1f26;font-weight:700}"
           ".wl .muted{color:#9a9c99}.wl .chip{border:1px solid;border-radius:999px;padding:2px 8px;font-size:11px}"
           ".wl tr:last-child td{border-bottom:0}</style>")
    return f"{css}<div class='wl-wrap'><table class='wl'><thead><tr>{th}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
