"""Selbstcheck Papertrading:  python3 -m unittest discover tests"""
import os
import tempfile
import time
import unittest
from types import SimpleNamespace

from hlvault import db, paper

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
        det = {addr: detail([(entry - DAY, 0.0), (now, 0.5)])}  # +50% seit Einstieg
        with tempfile.TemporaryDirectory() as tmp:
            conn = db.connect(os.path.join(tmp, "t.db"))
            paper.init_portfolio(conn, 550.0)
            conn.execute("UPDATE paper_portfolio SET cash=450 WHERE id=1")
            conn.execute("INSERT INTO paper_positions (vault_address,name,usd_in,"
                         "entry_ts,hwm_ratio,open) VALUES (?,?,?,?,1.0,1)",
                         (addr, "V", 100.0, entry))
            res = [SimpleNamespace(passed=True, address=addr, name="V", score=50.0)]
            # Gesamt 450+150=600, Cap 30% -> Ziel 180, Nachkauf 30
            paper.rebalance(conn, res, det)
            usd_in = conn.execute("SELECT usd_in FROM paper_positions").fetchone()[0]
            conn.close()
        self.assertAlmostEqual(usd_in, 180.0)


if __name__ == "__main__":
    unittest.main()
