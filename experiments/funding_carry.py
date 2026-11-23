"""Funding-Carry auf Hyperliquid nachrechnen: Spot kaufen + gleich viel Perp short.

Je Coin: halbes Kapital Spot, halbe Kapital als Margin fuer einen 1x-Short
gleicher Groesse. Kursbewegung hebt sich auf, uebrig bleibt das Funding.
Start erst, wenn der Coin auf HyperCore als Spot handelbar ist.

Kosten (Basis-Gebuehrenstufe): Spot-Taker 0,070 %, Perp-Taker 0,045 %, bei
Einstieg, Ausstieg und jedem Rebalance. Rebalance (zurueck auf 50/50), wenn
der Kurs seit dem letzten um mehr als REBAL bewegt hat - sonst droht dem
Short bei steigendem Kurs die Liquidation.

Variante "nur positiv": raus, wenn das Funding der letzten 7 Tage negativ
war; wieder rein, wenn es positiv ist (kostet jeweils Gebuehren).

shortcut: Tagesschritte, Spot = Perp-Kurs (Basis ignoriert), keine Slippage.

    PYTHONPATH=. python3 experiments/funding_carry.py
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time

from hlvault import api, backtest as bt
from hlvault.config import INFO_URL

MS_H, MS_DAY = 3_600_000, 86_400_000
CACHE = "data/backtest_cache/funding.json"
COINS = {"HYPE": "@107", "BTC": "@142", "ETH": "@151"}  # Perp -> Spot-Paar gegen USDC
FEE = 0.00070 + 0.00045   # Spot + Perp, je gehandeltem Dollar pro Seite
REBAL = 0.30
HLP = "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"


def post(body):
    return api._post(INFO_URL, body)


def fetch_funding(coin):
    out, start = [], 0
    while True:
        rows = post({"type": "fundingHistory", "coin": coin, "startTime": start})
        if not rows:
            return out
        out += [(r["time"], float(r["fundingRate"])) for r in rows]
        if len(rows) < 500:
            return out
        start = rows[-1]["time"] + 1
        time.sleep(0.2)


def fetch_candles(coin):
    rows = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d",
                                                   "startTime": 0, "endTime": int(time.time() * 1000)}})
    return [(r["t"], float(r["c"]), float(r["h"])) for r in rows]


def load():
    if os.path.exists(CACHE) and "--refresh" not in sys.argv:
        return json.load(open(CACHE))
    data = {"fetched_at": int(time.time() * 1000), "hlp": api.fetch_vault_details(HLP)}
    for perp, spot in COINS.items():
        data[perp] = {"funding": fetch_funding(perp), "candles": fetch_candles(perp),
                      "spot_start": fetch_candles(spot)[0][0]}
        print(f"  {perp}: {len(data[perp]['funding'])} Funding-Stunden", file=sys.stderr)
    json.dump(data, open(CACHE, "w"))
    return data


def daily_funding(funding):
    """Summe der Stundensaetze je Tag. Luecken: Satz gilt weiter (max. 8 h)."""
    out, prev = {}, None
    for t, r in funding:
        hours = 1.0 if prev is None else min(max((t - prev) / MS_H, 0.0), 8.0)
        prev = t
        out[t // MS_DAY] = out.get(t // MS_DAY, 0.0) + r * hours
    return out


def simulate(d, start, only_positive=False):
    """Tageskurve des Gesamtkapitals (Start 1.0) und Anzahl Rebalances/Liquidationsnaehe."""
    fund = daily_funding(d["funding"])
    days = [(t // MS_DAY, c, h) for t, c, h in d["candles"] if t >= start]
    cash, inpos, qty, margin, entry, last = 1.0, False, 0.0, 0.0, 0.0, 0.0
    curve, rebals, near_liq, hist = [], 0, 0, []

    def open_(px, total):
        nonlocal cash, inpos, qty, margin, entry, last
        cost = total / 2 * FEE
        qty = (total - cost) / 2 / px
        margin, entry, last, cash, inpos = (total - cost) / 2, px, px, 0.0, True

    def value(px):
        return qty * px + margin + (entry - px) * qty if inpos else cash

    for day, px, hi in days:
        r = fund.get(day, 0.0)
        hist.append(r)
        if inpos:
            margin += qty * px * r            # positives Funding: Shorts bekommen
            if margin + (entry - hi) * qty < 0.05 * qty * hi:
                near_liq += 1                 # Tageshoch haette den Short fast liquidiert
            if abs(px / last - 1) > REBAL:    # zurueck auf 50/50
                total = value(px)
                moved = abs(qty * px - total / 2)
                rebals += 1
                inpos = False
                open_(px, total - moved * FEE * 2 + total / 2 * FEE)  # Einstiegsgebuehr nicht doppelt
        week = sum(hist[-7:])
        if only_positive and inpos and len(hist) >= 7 and week < 0:
            cash, inpos = value(px) - qty * px * FEE, False
        elif not inpos and (not only_positive or (len(hist) >= 7 and week > 0)):
            open_(px, value(px) if cash == 0 else cash)
        curve.append((day, value(px)))
    if inpos:
        day, px = curve[-1][0], days[-1][1]
        curve[-1] = (day, value(px) - qty * px * FEE)
    return curve, rebals, near_liq


def stats(curve):
    vals = [v for _, v in curve]
    years = (curve[-1][0] - curve[0][0]) / 365
    peak, dd = vals[0], 0.0
    for v in vals:
        peak = max(peak, v)
        dd = min(dd, v / peak - 1)
    # Monate nach Kalendertagen (HLP-Serie hat ~70h-Abstaende, nicht taeglich)
    def at(day):
        return [v for d, v in curve if d <= day][-1]
    d0 = curve[0][0]
    months = [at(d + 30) / at(d) - 1 for d in range(d0, curve[-1][0] - 30, 30)]
    tot = vals[-1] / vals[0] - 1
    return tot, (1 + tot) ** (1 / years) - 1, min(months), dd


def hlp_curve(det, start, end):
    c = bt.forward_curve(det, start, end)
    return [(t // MS_DAY, v) for t, v in c]


def main():
    data = load()
    end = data["fetched_at"]
    print(f"Daten bis {time.strftime('%Y-%m-%d', time.gmtime(end / 1000))}, "
          f"Gebuehren {FEE:.3%} je Seite, Rebalance ab {REBAL:.0%} Kursbewegung\n")
    print(f"{'Strategie':34}{'ab':>12}{'gesamt':>9}{'p.a.':>8}{'schl. Mon.':>11}{'MaxDD':>8}"
          f"{'Rebal.':>7}{'fast liq.':>10}")
    for coin in COINS:
        d = data[coin]
        start = d["spot_start"]
        since = time.strftime("%Y-%m-%d", time.gmtime(start / 1000))
        for label, pos in (("immer", False), ("nur positiv", True)):
            curve, rb, nl = simulate(d, start, pos)
            tot, pa, wm, dd = stats(curve)
            print(f"{coin + ' Carry ' + label:34}{since:>12}{tot:>+9.1%}{pa:>+8.1%}"
                  f"{wm:>+11.1%}{dd:>+8.1%}{rb:>7}{nl:>10}")
        tot, pa, wm, dd = stats(hlp_curve(data["hlp"], start, end))
        print(f"{'  HLP im selben Zeitraum':34}{since:>12}{tot:>+9.1%}{pa:>+8.1%}{wm:>+11.1%}{dd:>+8.1%}")

    # Funding-Niveau je Kalenderjahr (annualisiert, Rohsatz ohne Kosten)
    print("\nFunding p.a. (Rohsatz, ohne Kosten, auf den Short-Betrag):")
    for coin in COINS:
        by_year = {}
        for day, r in daily_funding(data[coin]["funding"]).items():
            y = time.gmtime(day * 86400).tm_year
            by_year.setdefault(y, []).append(r)
        print("  " + coin + ": " + "  ".join(
            f"{y} {statistics.fmean(v) * 365:+.1%} (neg. Tage {sum(x < 0 for x in v) / len(v):.0%})"
            for y, v in sorted(by_year.items())))


if __name__ == "__main__":
    main()
