"""Alle Hyperliquid-Optionen im selben Zeitraum: HLP, Vaults, Funding-Carry, Mischungen.

Monatsfenster ab Spot-Start von HYPE (Ende Nov 2024) bis Cache-Ende, Mischungen
jeden Monat auf Zielgewicht zurueckgesetzt. Alles nach Gebuehren.

    PYTHONPATH=.:experiments python3 experiments/final_compare.py
"""
from __future__ import annotations

import json
import time

from hlvault import backtest as bt
import funding_carry as fc
import hlp_benchmark as hb

MS_DAY = 86_400_000


def main():
    snap = json.load(open("data/backtest_cache/full.json"))
    det, meta, end = snap["details"], snap.get("meta") or {}, snap["fetched_at"]
    data = fc.load()
    hype = data["HYPE"]
    carry = dict(fc.simulate(hype, hype["spot_start"])[0])
    days = sorted(carry)

    def carry_at(ms):
        return carry[[d for d in days if d <= ms // MS_DAY][-1]]

    cuts = list(range(max(hype["spot_start"], hype["candles"][0][0]) + MS_DAY, end - 30 * MS_DAY + 1, 30 * MS_DAY))
    rows = []
    for c in cuts:
        e = c + 30 * MS_DAY
        hlp = bt.forward_return(data["hlp"], c, e) or 0.0
        top, w = hb.bot_picks(det, meta, c, e, lambda r: r.metrics.vol_annual)
        vaults = sum(f for _, _, f in top) / len(top) if top else hlp  # leer -> HLP
        car = carry_at(e) / carry_at(c) - 1
        rows.append({
            "100 % HLP": hlp,
            "75 % HLP / 25 % Vaults (Bot jetzt)": 0.75 * hlp + 0.25 * vaults,
            "100 % HYPE-Carry": car,
            "50 % HLP / 50 % Carry": 0.5 * hlp + 0.5 * car,
            "75 % HLP / 25 % Carry": 0.75 * hlp + 0.25 * car,
            "100 % Vaults (ruhigste 4)": vaults,
            "_t": c,
        })

    def table(rs, title):
        years = len(rs) * 30 / 365
        print(f"\n{title} ({len(rs)} Monate)")
        print(f"{'Strategie':38}{'gesamt':>9}{'p.a.':>8}{'schl. Mon.':>11}{'MaxDD':>8}{'Verlustmon.':>12}")
        for k in [k for k in rs[0] if not k.startswith("_")]:
            r = [x[k] for x in rs]
            tot, dd = hb.chain(r)
            print(f"{k:38}{tot:>+9.1%}{(1 + tot) ** (1 / years) - 1:>+8.1%}{min(r):>+11.1%}"
                  f"{dd:>+8.1%}{sum(x < 0 for x in r):>8}/{len(r)}")

    f = lambda ms: time.strftime("%Y-%m", time.gmtime(ms / 1000))
    table(rows, f"Gesamt {f(cuts[0])} bis {f(end)}")
    y26 = [r for r in rows if r["_t"] >= 1767225600000]
    table(y26, "Nur 2026")


if __name__ == "__main__":
    main()
