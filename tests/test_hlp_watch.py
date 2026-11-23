"""Selbstcheck HLP-Waechter:  python3 -m unittest discover tests"""
import unittest

from hlvault import hlp_watch

DAY, H = hlp_watch.MS_DAY, hlp_watch.MS_H
NOW = 1000 * DAY


def block(points, eq=100e6):
    """[(ts, rendite_seit_start)] bei konstantem Kapital eq."""
    return {"accountValueHistory": [[t, str(eq)] for t, _ in points],
            "pnlHistory": [[t, str(r * 1e6)] for t, r in points]}


def detail(points, eq=100e6, eq7=None):
    m = block([p for p in points if p[0] >= NOW - 30 * DAY], eq)
    if eq7:  # TVL vor 7 Tagen anders
        m["accountValueHistory"] = [[t, str(eq7 if t <= NOW - 7 * DAY else eq)]
                                    for t, _ in m["accountValueHistory"]]
    return {"portfolio": [["allTime", block(points, eq)], ["month", m],
                          ["week", block([p for p in points if p[0] >= NOW - 7 * DAY], eq)]]}


def steady(pa=0.15):  # gleichmaessiger Anstieg, alle 12 Std ein Punkt
    return [(NOW - i * H * 12, -i * pa / 730 * 100) for i in range(800, -1, -1)]


class Watch(unittest.TestCase):
    def test_calm_is_ok(self):
        s = hlp_watch.check(detail(steady()), [(NOW - DAY, 0.0002)], NOW)
        self.assertEqual(s["level"], "ok", s["alerts"])

    def test_jelly_like_loss_alarms(self):
        pts = steady()[:-1] + [(NOW, steady()[-1][1] - 3.0)]  # -3 % im letzten Schritt
        s = hlp_watch.check(detail(pts), [], NOW)
        texts = " ".join(a["text"] for a in s["alerts"])
        self.assertEqual(s["level"], "alarm")
        self.assertIn("48 Std", texts)
        self.assertTrue(all(a["action"] for a in s["alerts"]))

    def test_outflow_alarms(self):
        s = hlp_watch.check(detail(steady(), eq=60e6, eq7=100e6), [], NOW)
        self.assertIn("TVL", " ".join(a["text"] for a in s["alerts"]))

    def test_weak_hlp_hints(self):
        # HLP ~4 % p.a., HYPE-Funding 0.002 %/h -> Carry ~8.8 % p.a.
        fund = [(NOW - i * H, 0.00002) for i in range(90 * 24)]
        s = hlp_watch.check(detail(steady(0.04)), fund, NOW)
        self.assertEqual(s["level"], "hinweis")
        self.assertEqual(len(s["alerts"]), 2)


if __name__ == "__main__":
    unittest.main()
