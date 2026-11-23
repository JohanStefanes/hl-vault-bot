"""HLP-Waechter: taeglicher Gesundheitscheck fuer den HLP-Vault.

Warnt bei Drawdown, ploetzlichem Verlust (JELLY-artig), Abfluss von Kapital,
und weist darauf hin, wenn HLP unter die Alternativen faellt (Verleih ~8 %,
HYPE-Funding-Carry). Kein Key, keine Transaktionen.
"""
from __future__ import annotations

import time

from . import api, backtest as bt
from .config import CONFIG, INFO_URL, Config

MS_H, MS_DAY = 3_600_000, 86_400_000

# Vorab festgelegt, damit im Ernstfall nicht aus dem Bauch entschieden wird.
# Abziehen kostet 4 Tage Lockup-Wartezeit und realisiert den Verlust; HLP hat
# sich nach Markt-Ereignissen bisher erholt (JELLY: am Ende +0.7 Mio $).
ACTIONS = {
    "drawdown": "Nicht sofort verkaufen. Ursache pruefen (Hyperliquid-Status, X/Discord): "
                "Marktcrash -> halten. Problem bei Hyperliquid selbst (Hack, Chain-Stopp, "
                "Validatoren) -> abziehen.",
    "loss_48h": "Pruefen, wie Hyperliquid reagiert (Delisting, Ausgleich). Abziehen nur, wenn "
                "der Verlust nicht aufgefangen wird oder sich Manipulationen innerhalb weniger "
                "Wochen wiederholen.",
    "tvl": "Andere ziehen massiv ab - sie wissen evtl. mehr. Nachrichten pruefen; ohne klare "
           "harmlose Erklaerung abziehen.",
    "hurdle": "Nicht eilig. Bleibt es 2 Monate so, einen Teil in USDC-Verleih (Felix) "
              "oder Carry umschichten.",
    "carry": "Nicht eilig. Bleibt es 2 Monate so, einen Teil in HYPE-Carry umschichten.",
}


def fetch_funding(coin: str, since_ms: int) -> list[tuple[int, float]]:
    out, start = [], since_ms
    while True:
        rows = api._post(INFO_URL, {"type": "fundingHistory", "coin": coin, "startTime": start})
        out += [(r["time"], float(r["fundingRate"])) for r in rows or []]
        if not rows or len(rows) < 500:
            return out
        start = rows[-1]["time"] + 1


def _value_at(detail: dict, period: str, t_ms: int) -> float | None:
    avh = bt._series(detail.get("portfolio") or [], period).get("accountValueHistory") or []
    vals = [float(v) for t, v in avh if int(t) <= t_ms]
    return vals[-1] if vals else None


def _drawdown(curve) -> float:
    peak = max(v for _, v in curve)
    return curve[-1][1] / peak - 1


def check(detail: dict, funding: list[tuple[int, float]], now_ms: int,
          cfg: Config = CONFIG) -> dict:
    w = cfg.hlp_watch
    year = bt.forward_curve(detail, now_ms - 365 * MS_DAY, now_ms)
    month = bt.forward_curve(detail, now_ms - 30 * MS_DAY, now_ms, period="month")
    r90 = bt.forward_return(detail, now_ms - 90 * MS_DAY, now_ms)
    r48 = bt.forward_return(detail, now_ms - 48 * MS_H, now_ms, period="week")
    tvl, tvl7 = _value_at(detail, "month", now_ms), _value_at(detail, "month", now_ms - 7 * MS_DAY)
    # feinere month-Serie fuer die letzten 30 Tage, allTime fuer den Hochpunkt im Jahr
    dd = min(_drawdown(year) if year else 0.0, _drawdown(month) if month else 0.0)
    r90_pa = (1 + r90) ** (365 / 90) - 1 if r90 is not None else None
    # Funding-Carry: Short nur auf die halbe Summe, darum Rohsatz / 2
    recent = [r for t, r in funding if t >= now_ms - 90 * MS_DAY]
    carry_pa = sum(recent) / 90 * 365 / 2 if recent else None
    tvl_chg = tvl / tvl7 - 1 if tvl and tvl7 else None

    alerts = []
    if dd < -w.max_drawdown:
        alerts.append(("alarm", f"Drawdown {dd:.1%} (Grenze -{w.max_drawdown:.0%})", "drawdown"))
    if r48 is not None and r48 < -w.max_loss_48h:
        alerts.append(("alarm", f"Verlust {r48:.1%} in 48 Std (Grenze -{w.max_loss_48h:.0%})", "loss_48h"))
    if tvl_chg is not None and tvl_chg < -w.max_tvl_drop_7d:
        alerts.append(("alarm", f"TVL {tvl_chg:.0%} in 7 Tagen (Abfluss)", "tvl"))
    if r90_pa is not None and r90_pa < w.hurdle_pa:
        alerts.append(("hinweis", f"HLP 90 Tage {r90_pa:+.1%} p.a. unter Huerde {w.hurdle_pa:.0%} (Verleih)", "hurdle"))
    if r90_pa is not None and carry_pa is not None and carry_pa > r90_pa:
        alerts.append(("hinweis", f"HYPE-Carry {carry_pa:+.1%} p.a. besser als HLP {r90_pa:+.1%}", "carry"))

    level = "alarm" if any(a[0] == "alarm" for a in alerts) else "hinweis" if alerts else "ok"
    return {"level": level, "alerts": [{"level": l, "text": t, "action": ACTIONS[k]} for l, t, k in alerts],
            "drawdown": dd, "ret_48h": r48, "ret_90d_pa": r90_pa, "carry_pa": carry_pa,
            "tvl": tvl, "tvl_chg_7d": tvl_chg, "checked_at": now_ms}


def run(cfg: Config = CONFIG) -> dict:
    now = int(time.time() * 1000)
    detail = api.fetch_vault_details(cfg.portfolio.core_address)
    return check(detail, fetch_funding("HYPE", now - 91 * MS_DAY), now, cfg)
