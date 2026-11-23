"""Selbstcheck Papertrading:  python3 -m unittest discover tests"""
import os
import tempfile
import time
import unittest
from types import SimpleNamespace

from hlvault import allocator, db, paper
from hlvault.config import CONFIG

DAY = paper.MS_DAY


def series(points):
    """[(ts, rendite_seit_start)] -> Block mit konstantem Kapital."""
    eq = 100_000.0
    return {"accountValueHistory": [[t, str(eq)] for t, _ in points],
            "pnlHistory": [[t, str(r * eq)] for t, r in points]}


def detail(all_time, month=None, commission=0.0):
    pf = [["allTime", series(all_time)]]
    if month:
        pf.append(["month", series(month)])
    return {"portfolio": pf, "leaderCommission": commission}


HLP = CONFIG.portfolio.core_address


def vault(addr, vol, passed=True):
    return SimpleNamespace(passed=passed, address=addr, name=addr, score=50.0,
                           metrics=SimpleNamespace(vol_annual=vol))


class Valuation(unittest.TestCase):
    def test_short_window_uses_fine_month_series(self):
        now = 100 * DAY
        # allTime: grober Bin vor dem Einstieg -> wuerde Gewinn vor Einstieg mitzaehlen
        d = detail([(90 * DAY, 0.0), (now, 0.10)],
                   month=[(94 * DAY, 0.0), (95 * DAY, 0.04), (now, 0.10)])
        pos = {"usd_in": 100.0, "entry_ts": 95 * DAY, "hwm_ratio": 1.0}
        v = paper.value_position(pos, d, now)
        self.assertAlmostEqual(v["ratio"], 1.06)  # nur PnL ab Einstieg (allTime: 1.10)

    def test_old_position_uses_all_time(self):
        now = 100 * DAY
        d = detail([(50 * DAY, 0.0), (now, 0.10)], month=[(80 * DAY, 0.0), (now, 0.02)])
        pos = {"usd_in": 100.0, "entry_ts": 50 * DAY, "hwm_ratio": 1.0}
        self.assertAlmostEqual(paper.value_position(pos, d, now)["ratio"], 1.10)


class TopUp(unittest.TestCase):
    def test_top_up_keeps_unrealized_gain(self):
        now = int(time.time() * 1000)
        entry = now - 10 * DAY
        addr = "0xabc"
        det = {addr: detail([(entry - DAY, 0.0), (now, 0.5)]),  # +50% seit Einstieg
               HLP: detail([(entry - DAY, 0.0), (now, 0.0)])}
        with tempfile.TemporaryDirectory() as tmp:
            conn = db.connect(os.path.join(tmp, "t.db"))
            paper.init_portfolio(conn, 950.0)
            conn.execute("UPDATE paper_portfolio SET cash=850 WHERE id=1")
            conn.execute("INSERT INTO paper_positions (vault_address,name,usd_in,"
                         "entry_ts,hwm_ratio,open) VALUES (?,?,?,?,1.0,1)",
                         (addr, "V", 100.0, entry))
            res = [vault(addr, 0.1)]
            # Gesamt 850+150=1000, 25 % Satellit -> Ziel 250, Nachkauf 100
            paper.rebalance(conn, res, det)
            usd_in = conn.execute("SELECT usd_in FROM paper_positions").fetchone()[0]
            conn.close()
        self.assertAlmostEqual(usd_in, 250.0)


class CoreSatellite(unittest.TestCase):
    def test_lowest_vol_fills_satellite_rest_hlp(self):
        res = [vault(f"0x{i}", vol) for i, vol in enumerate([0.5, 0.1, 0.3, 0.2, 0.9])]
        plan = allocator.propose(res, 250.0)
        # 62.50 Satellit / 20 USDC Minimum -> 3 Vaults, die ruhigsten
        self.assertEqual([p["address"] for p in plan], ["0x1", "0x3", "0x2", HLP])
        self.assertAlmostEqual(plan[-1]["usd"], 187.5)
        self.assertFalse(any(p["below_min"] for p in plan))

    def test_no_vault_all_hlp(self):
        plan = allocator.propose([vault("0x1", 0.2, passed=False)], 250.0)
        self.assertEqual([(p["address"], p["weight"]) for p in plan], [(HLP, 1.0)])


if __name__ == "__main__":
    unittest.main()
