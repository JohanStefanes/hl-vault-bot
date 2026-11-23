"""Bot gegen HLP (walk-forward, nach Fee): Benchmark, Mischung, Parkposition.

Frage: Schlaegt die Top-4-Auswahl des Bots einfach 100 % HLP? Und hilft HLP
als Beimischung oder als Platz fuer Geld, das keinen Vault findet?

Bot-Gewichte wie allocator.propose: Top-4 nach Score, je min(1/n, 30 %),
der Rest bleibt Cash (0 %) - oder geht in der Park-Variante in HLP.
Fenster ohne Ueberlappung, aneinandergereiht = Kapitalverlauf.

    PYTHONPATH=.:experiments python3 experiments/hlp_benchmark.py data/backtest_cache/full.json
"""
from __future__ import annotations

import json
import statistics
import sys

from hlvault import backtest as bt
from hlvault.config import CONFIG
from ranking_variants import boot_ci

MS_DAY = 86_400_000
HLP = "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"
K = CONFIG.portfolio.max_positions
CAP = CONFIG.portfolio.max_weight_per_vault


def bot_picks(details, meta, cut, end, key):
    q = []
    for r in bt.score_at(details, meta, cut):
        if not r.passed:
            continue
        fwd = bt.forward_return(details[r.address], cut, end)
        if fwd is None:
            continue  # shortcut: Vault ohne Daten im Fenster faellt raus (leicht optimistisch)
        q.append((key(r), r.address, bt.net_of_fee(fwd, r.leader_commission)))
    top = sorted(q)[:K]
    w = min(1.0 / len(top), CAP) if top else 0.0
    return top, w


def window(details, meta, cut, horizon):
    end = cut + horizon * MS_DAY
    hlp = bt.forward_return(details[HLP], cut, end) or 0.0  # HLP: 0 % Gebuehr
    out = {"HLP 100 %": hlp}
    for label, key in (("Score", lambda r: -r.score), ("Vol", lambda r: r.metrics.vol_annual)):
        top, w = bot_picks(details, meta, cut, end, key)
        vault = sum(w * f for _, _, f in top)
        rest = 1.0 - w * len(top)
        out[f"Bot {label} (Rest Cash)"] = vault
        out[f"Bot {label} (Rest HLP)"] = vault + rest * hlp
        if label == "Score":
            bot = vault + rest * hlp
            out["50 % Bot / 50 % HLP"] = 0.5 * bot + 0.5 * hlp
            out["25 % Bot / 75 % HLP"] = 0.25 * bot + 0.75 * hlp
            out["_n"] = len(top)
            out["_hlp_pick"] = any(a == HLP for _, a, _ in top)
    return out


def chain(rets):
    v, peak, dd = 1.0, 1.0, 0.0
    for r in rets:
        v *= 1 + r
        peak = max(peak, v)
        dd = min(dd, v / peak - 1)
    return v - 1, dd


def run(details, meta, fetched, horizon, n):
    last = fetched - horizon * MS_DAY
    cuts = [last - i * horizon * MS_DAY for i in range(n)][::-1]
    rows = [window(details, meta, c, horizon) for c in cuts]
    names = [k for k in rows[0] if not k.startswith("_")]
    base = [r["HLP 100 %"] for r in rows]
    years = horizon * n / 365
    print(f"\n===== {horizon}-Tage-Fenster x {n} ({years:.1f} Jahre) | Bot-Positionen je Fenster "
          f"{[r['_n'] for r in rows]} | HLP selbst im Bot: {sum(r['_hlp_pick'] for r in rows)}x =====")
    print(f"{'Strategie':26}{'gesamt':>9}{'p.a.':>8}{'Mittel':>8}{'Worst':>8}{'MaxDD':>8}"
          f"{'> HLP':>8}   90%-Intervall Diff. zu HLP je Fenster")
    for k in names:
        rets = [r[k] for r in rows]
        tot, dd = chain(rets)
        pa = (1 + tot) ** (1 / years) - 1
        diffs = [a - b for a, b in zip(rets, base)]
        lo, hi = boot_ci(diffs) if k != "HLP 100 %" else (0, 0)
        print(f"{k:26}{tot:>+9.1%}{pa:>+8.1%}{statistics.fmean(rets):>+8.1%}{min(rets):>+8.1%}"
              f"{dd:>+8.1%}{sum(d > 0 for d in diffs):>5}/{n:<2}   {lo:+.1%} .. {hi:+.1%}")


def main():
    snap = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/backtest_cache/full.json"))
    d, meta, fetched = snap["details"], snap.get("meta") or {}, snap["fetched_at"]
    # so weit zurueck wie HLP Daten hat (+90 Tage, damit Vaults das Mindestalter haben)
    t0 = int(dict(d[HLP]["portfolio"])["allTime"]["accountValueHistory"][0][0]) + 90 * MS_DAY
    for h in (30, 90):
        run(d, meta, fetched, h, (fetched - h * MS_DAY - t0) // (h * MS_DAY) + 1)


if __name__ == "__main__":
    main()
