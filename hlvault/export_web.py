"""Exportiert den aktuellen Bot-Zustand als eine JSON-Datei fuers Web-Dashboard.

Vercel ist serverless und kann weder auf die lokale SQLite noch den 14MB-Screen
zugreifen. Deshalb: der Bot erzeugt hier einen statischen Snapshot, das
Dashboard liest nur diese Datei. Neu erzeugen + neu deployen = aktualisieren.

    python3 -m hlvault.export_web            # nur DB-Stand (schnell, kein Netz)
    python3 -m hlvault.export_web --screen   # frisch screenen (Netz, ~15s)
"""
from __future__ import annotations

import argparse
import json
import os
import time

from . import db, paper, screener
from .config import CONFIG

OUT = os.path.join(os.path.dirname(__file__), "..", "web", "public", "data.json")


def _screener_block(do_screen: bool) -> dict:
    """Aktuelles Ranking. Entweder frisch screenen oder aus letztem DB-Snapshot."""
    conn = db.connect()
    if do_screen:
        results, total = screener.run(CONFIG, verbose=True)
        rows = [{
            "rank": i + 1, "name": r.name, "address": r.address,
            "score": r.score, "passed": r.passed,
            "sharpe": round(r.metrics.sharpe, 2) if r.metrics else None,
            "cagr": round(r.metrics.cagr, 4) if r.metrics else None,
            "max_drawdown": round(r.metrics.max_drawdown, 4) if r.metrics else None,
            "vol": round(r.metrics.vol_annual, 4) if r.metrics else None,
            "tvl": round(r.tvl, 0), "age_days": round(r.age_days, 0),
            "leader_fraction": round(r.leader_fraction, 4),
            "reasons": r.reasons,
        } for i, r in enumerate(results) if r.passed]
        return {"total_vaults": total, "passed": len(rows),
                "generated_ts": int(time.time() * 1000), "vaults": rows}

    # Fallback: letzter Snapshot aus der DB
    last = db.last_run_ts(conn)
    if not last:
        return {"total_vaults": 0, "passed": 0, "generated_ts": None, "vaults": []}
    rows = db.top_at(conn, last, n=50)
    return {
        "generated_ts": last, "passed": len(rows),
        "vaults": [{
            "rank": i + 1, "name": r["name"], "address": r["vault_address"],
            "score": r["score"], "passed": True,
            "sharpe": r["sharpe"], "cagr": r["apr"],
            "max_drawdown": r["max_drawdown"], "vol": None,
            "tvl": r["tvl"], "age_days": r["age_days"],
            "leader_fraction": r["leader_frac"], "reasons": [],
        } for i, r in enumerate(rows)],
    }


def _paper_block(details: dict | None = None) -> dict | None:
    conn = db.connect()
    pf = paper.get_portfolio(conn)
    if not pf:
        return None
    try:
        mtm = paper.mark_to_market(conn, details or {}, CONFIG)
    except Exception as e:  # Netzfehler bei Bewertung -> ohne Live-Wert
        return {"error": str(e), "start_capital": pf["start_capital"],
                "cash": pf["cash"]}
    mtm["ledger"] = paper.ledger(conn, 30)
    return mtm


MS_DAY = 86_400_000


def _history_block(details: dict) -> dict | None:
    """Portfolio-Verlauf (taeglich) und abgeschlossene Trades, rekonstruiert.

    Es gibt keine gespeicherten Tageswerte. Darum: Cash aus dem Ledger, jede
    Position mit der echten Vault-Kurve seit Einstieg bewerten (dieselbe
    Rendite wie paper.value_position), Profit-Share grob abziehen.
    """
    from . import api, backtest as bt

    conn = db.connect()
    pf = paper.get_portfolio(conn)
    if not pf:
        return None
    now = int(time.time() * 1000)
    positions = [dict(r) for r in conn.execute(
        "SELECT * FROM paper_positions ORDER BY entry_ts")]
    ledger = [dict(r) for r in conn.execute(
        "SELECT * FROM paper_ledger ORDER BY ts, id")]

    # Exit je geschlossener Position: erster Exit desselben Vaults nach Einstieg
    used = set()
    for pos in positions:
        pos["exit_ts"] = pos["exit_usd"] = None
        if pos["open"]:
            continue
        for e in ledger:
            if (e["action"] == "exit" and e["id"] not in used
                    and e["vault_address"] == pos["vault_address"]
                    and e["ts"] >= pos["entry_ts"]):
                used.add(e["id"])
                pos["exit_ts"], pos["exit_usd"] = e["ts"], e["usd"]
                break

    # details wird befuellt und danach auch fuer die Karten genutzt: die API
    # liefert bei zwei Abrufen kurz nacheinander leicht verschiedene Werte.
    for addr in {p["vault_address"] for p in positions}:
        try:
            details[addr] = api.fetch_vault_details(addr)
        except Exception:  # einzelner Vault fehlt -> zaehlt mit Einstand
            details[addr] = {}

    curves = {}
    for pos in positions:
        end = pos["exit_ts"] or now
        det = details.get(pos["vault_address"]) or {}
        curves[pos["id"]] = (bt.forward_curve(det, pos["entry_ts"], end) or [], det)

    def pos_value(pos, t):
        curve, det = curves[pos["id"]]
        ratio = 1.0
        for ts, v in curve:
            if ts > t:
                break
            ratio = v
        gross = pos["usd_in"] * ratio
        fee = max(0.0, gross - pos["usd_in"]) * float(det.get("leaderCommission") or 0)
        return gross - fee

    def cash_at(t):
        cash = 0.0
        for e in ledger:
            if e["ts"] > t:
                break
            if e["action"] == "init":
                cash = e["usd"]
            elif e["action"] == "deposit":
                cash -= e["usd"]
            elif e["action"] in ("exit", "withdraw"):
                cash += e["usd"]
        return cash

    start = pf["created_ts"]
    grid = list(range(start, now, MS_DAY)) + [now]
    series = []
    for t in grid:
        held = [p for p in positions
                if p["entry_ts"] <= t and (p["exit_ts"] is None or p["exit_ts"] > t)]
        total = cash_at(t) + sum(pos_value(p, t) for p in held)
        series.append([t, round(total, 2)])
    # Letzter Punkt = exakt der Live-Wert, damit Karte und Chart uebereinstimmen
    try:
        series[-1][1] = round(paper.mark_to_market(
            conn, {a: d for a, d in details.items() if d}, CONFIG)["total"], 2)
    except Exception:
        pass

    trades = [{
        "name": p["name"].strip(), "address": p["vault_address"],
        "entry_ts": p["entry_ts"], "exit_ts": p["exit_ts"],
        "usd_in": round(p["usd_in"], 2), "usd_out": round(p["exit_usd"], 2),
        "return_pct": p["exit_usd"] / p["usd_in"] - 1 if p["usd_in"] else 0.0,
        "days": (p["exit_ts"] - p["entry_ts"]) / MS_DAY,
    } for p in positions if p["exit_ts"]]
    trades.sort(key=lambda x: x["exit_ts"], reverse=True)

    spark = {}
    for p in positions:
        if p["open"]:
            curve, _ = curves[p["id"]]
            spark[p["vault_address"]] = [[t, round(v, 5)] for t, v in curve]

    return {"series": series, "trades": trades, "position_curves": spark}


def _hlp_block() -> dict:
    from . import hlp_watch
    try:
        return hlp_watch.run(CONFIG)
    except Exception as e:  # Waechter-Fehler soll den Export nicht verhindern
        return {"level": "fehler", "alerts": [], "error": str(e)}


def build(do_screen: bool) -> dict:
    details: dict[str, dict] = {}
    try:
        history = _history_block(details)
    except Exception as e:  # Verlauf ist nett, aber kein Grund, den Export zu verlieren
        history = {"error": str(e)}
    return {
        "history": history,
        "generated_at": int(time.time() * 1000),
        "config": {
            "max_drawdown": CONFIG.filters.max_drawdown,
            "max_vol_annual": CONFIG.filters.max_vol_annual,
            "min_age_days": CONFIG.filters.min_age_days,
            "max_positions": CONFIG.portfolio.max_positions,
            "equal_weight": CONFIG.portfolio.equal_weight,
        },
        "hlp_watch": _hlp_block(),
        "screener": _screener_block(do_screen),
        "paper": _paper_block({a: d for a, d in details.items() if d}),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="export_web")
    ap.add_argument("--screen", action="store_true",
                    help="frisch screenen (Netz) statt letzten DB-Snapshot")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args(argv)

    data = build(args.screen)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(data, fh, indent=2)
    p = data["paper"]
    sc = data["screener"]
    print(f"Export -> {os.path.abspath(args.out)}")
    print(f"  Screener: {sc['passed']} qualifizierte Vaults")
    if p and "total" in p:
        print(f"  Paper:    ${p['total']:,.2f} ({p['total_return_pct']:+.2%})")
    elif p:
        print("  Paper:    Portfolio vorhanden, Bewertung uebersprungen")
    else:
        print("  Paper:    kein Portfolio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
