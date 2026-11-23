"""Allokations-Vorschlag aus den Screener-Ergebnissen.

Phase 1: nur Vorschlag / Diff gegen die aktuelle Position. Keine Transfers.
"""
from __future__ import annotations

from .config import CONFIG, Config


def propose(results, capital_usd: float, cfg: Config = CONFIG) -> list[dict]:
    """Kern HLP + kleiner Satellit aus Vaults mit der niedrigsten Volatilitaet.

    Backtest (experiments/hlp_benchmark.py, Mai 2025 - Nov 2026, nach Fee):
    100 % HLP +22 %, Score-Top-4 -6 %, 25 % Vaults / 75 % HLP +15 % bei
    kleinem Drawdown. Score-Ranking sagt nichts vorher, darum Rang nach Vol.
    Findet kein Vault die Filter, geht alles in HLP.
    """
    p = cfg.portfolio
    budget = capital_usd * (1.0 - p.core_weight)
    passed = sorted((r for r in results if r.passed and r.metrics),
                    key=lambda r: r.metrics.vol_annual)
    # nur so viele Vaults, dass jeder das 20-USDC-Minimum erreicht
    k = min(p.max_positions, int(budget // p.min_deposit_usd))
    picks = passed[:k]
    w = min((1.0 - p.core_weight) / len(picks), p.max_weight_per_vault) if picks else 0.0

    out = [{
        "name": r.name, "address": r.address, "weight": round(w, 4),
        "usd": round(capital_usd * w, 2), "score": r.score,
        "below_min": capital_usd * w < p.min_deposit_usd,
    } for r in picks]
    core_w = 1.0 - w * len(picks)
    out.append({
        "name": "Hyperliquidity Provider (HLP)", "address": p.core_address,
        "weight": round(core_w, 4), "usd": round(capital_usd * core_w, 2),
        "score": 0.0, "below_min": capital_usd * core_w < p.min_deposit_usd,
    })
    return out


def diff(current: dict[str, float], target: list[dict],
         cfg: Config = CONFIG) -> list[dict]:
    """Was muesste man tun? Mit Hysterese: kleine Abweichungen ignorieren.

    current: {vault_address: usd}
    """
    p = cfg.portfolio
    tgt = {t["address"]: t for t in target}
    actions = []
    for addr, t in tgt.items():
        have = current.get(addr, 0.0)
        delta = t["usd"] - have
        if abs(delta) < max(p.min_deposit_usd, t["usd"] * 0.10):
            continue
        actions.append({
            "action": "deposit" if delta > 0 else "withdraw",
            "name": t["name"], "address": addr, "usd": round(abs(delta), 2),
        })
    for addr, have in current.items():
        if addr not in tgt and have > 0:
            actions.append({
                "action": "exit", "name": addr[:10], "address": addr,
                "usd": round(have, 2),
            })
    return actions
