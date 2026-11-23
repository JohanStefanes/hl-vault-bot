"""Ranking-Varianten innerhalb der Live-Filter vergleichen (walk-forward, nach Fee).

Frage: Bringt eine andere Rangliste fuer die Top-4 mehr Rendite als der
aktuelle Score? Getestet: Gebuehr, niedrige Vol, Alter, Vol+Alter, Momentum.

Alle Varianten waehlen aus DENSELBEN Qualifizierten (bt.score_at = Live-Filter,
nur Daten bis zum Stichtag). Rendite nach Leader-Profit-Share. Benchmark ist
Gleichgewicht ueber alle Qualifizierten. Pro Variante: Mittel, Median, Worst,
Anteil Fenster besser als der aktuelle Score, Bootstrap-90% der Differenz.

    PYTHONPATH=. python3 experiments/ranking_variants.py data/backtest_cache/full.json
"""
from __future__ import annotations

import json
import random
import statistics
import sys

from hlvault import backtest as bt
from signal_power import spearman

MS_DAY = 86_400_000
K = 4


def momentum(det, cut, days):
    return bt.forward_return(det, cut - days * MS_DAY, cut)


def variants():
    def top(key):
        return lambda q: sorted(q, key=key)[:K]
    rank_sum = lambda q: _rank_combo(q)
    return {
        "Score (aktuell)":        top(lambda x: -x["score"]),
        "Score - Gebuehr*100":    top(lambda x: -(x["score"] - 100 * x["fee"])),
        "niedrigste Gebuehr":     top(lambda x: (x["fee"], -x["score"])),
        "niedrigste Vol":         top(lambda x: x["vol"]),
        "aeltester Vault":        top(lambda x: -x["age"]),
        "Vol+Alter (Rangsumme)":  rank_sum,
        "Momentum 30d":           top(lambda x: -(x["mom30"] if x["mom30"] is not None else -9)),
        "Momentum 90d":           top(lambda x: -(x["mom90"] if x["mom90"] is not None else -9)),
        "Gleichgew. alle Qual.":  lambda q: q,
    }


def _rank_combo(q):
    by_vol = {x["addr"]: i for i, x in enumerate(sorted(q, key=lambda x: x["vol"]))}
    by_age = {x["addr"]: i for i, x in enumerate(sorted(q, key=lambda x: -x["age"]))}
    return sorted(q, key=lambda x: by_vol[x["addr"]] + by_age[x["addr"]])[:K]


def window(details, meta, cut, horizon):
    end = cut + horizon * MS_DAY
    q = []
    for r in bt.score_at(details, meta, cut):
        if not r.passed:
            continue
        det = details[r.address]
        fwd = bt.forward_return(det, cut, end)
        if fwd is None:
            continue
        q.append({
            "addr": r.address, "score": r.score, "fee": r.leader_commission,
            "vol": r.metrics.vol_annual, "age": r.age_days,
            "mom30": momentum(det, cut, 30), "mom90": momentum(det, cut, 90),
            "fwd": bt.net_of_fee(fwd, r.leader_commission),
        })
    return q


def _fmt(rho):
    return "n/a" if rho is None else f"{rho:+.2f}"


def boot_ci(diffs, n=4000, seed=1):
    rnd = random.Random(seed)
    means = sorted(statistics.fmean(rnd.choices(diffs, k=len(diffs))) for _ in range(n))
    return means[int(0.05 * n)], means[int(0.95 * n)]


def run(details, meta, fetched, horizon, n_windows):
    last = fetched - horizon * MS_DAY
    cuts = [last - i * horizon * MS_DAY for i in range(n_windows)][::-1]  # ohne Ueberlappung
    vs = variants()
    res = {name: [] for name in vs}
    sizes, pooled = [], {"fee": [], "vol": [], "age": [], "mom30": [], "mom90": [], "score": []}
    fwd_pool = {k: [] for k in pooled}
    for cut in cuts:
        q = window(details, meta, cut, horizon)
        if len(q) < K:
            continue
        sizes.append(len(q))
        for name, sel in vs.items():
            res[name].append(statistics.fmean(x["fwd"] for x in sel(q)))
        for k in pooled:
            for x in q:
                if x[k] is not None:
                    pooled[k].append(x[k]); fwd_pool[k].append(x["fwd"])

    n = len(sizes)
    print(f"\n===== Horizont {horizon} Tage | {n} Fenster | Qualifizierte je Fenster "
          f"{min(sizes)}-{max(sizes)} (Mittel {statistics.fmean(sizes):.0f}) =====")
    print("Spearman Signal -> Rendite (gepoolt, nur Qualifizierte):  " + "  ".join(
        f"{k} {_fmt(spearman(pooled[k], fwd_pool[k]))}" for k in pooled))
    fees = sorted(set(round(f, 3) for f in pooled["fee"]))
    print(f"Gebuehren unter den Qualifizierten: {fees}")
    base = res["Score (aktuell)"]
    print(f"{'Variante':24}{'Mittel':>8}{'Median':>8}{'Worst':>8}{'> Score':>9}   90%-Intervall Diff.")
    for name, wins in res.items():
        diffs = [a - b for a, b in zip(wins, base)]
        lo, hi = boot_ci(diffs) if name != "Score (aktuell)" else (0, 0)
        better = sum(d > 0 for d in diffs)
        print(f"{name:24}{statistics.fmean(wins):>+8.1%}{statistics.median(wins):>+8.1%}"
              f"{min(wins):>+8.1%}{better:>5}/{n:<3}   {lo:+.1%} .. {hi:+.1%}")


def main():
    snap = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/backtest_cache/full.json"))
    d, meta, fetched = snap["details"], snap.get("meta") or {}, snap["fetched_at"]
    run(d, meta, fetched, 30, 18)
    run(d, meta, fetched, 90, 6)


if __name__ == "__main__":
    main()
