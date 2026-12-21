"""Tests of the plan of the live top 10 (top10.py): who is in it, what is scanned and in which order.
Uso: python3 -m unittest scripts/radar/test_top10.py"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import top10  # noqa: E402

POLICY = json.loads((top10.ROOT / 'risk-intelligence/policy.json').read_text())
NOW = 1_800_000_000


def tok(i):
    return '0x' + f'{i:040x}'


def good(i, **kw):
    """A market row that passes token_gate.market_reasons."""
    r = {'token': tok(i), 'symbol': f'T{i}', 'priceUsd': 0.001, 'fdv': 50_000, 'liquidity': 10_000,
         'volume': {'h1': 500, 'h6': 3000, 'h24': 12_000}, 'txns': {'h1': {'buys': 4, 'sells': 2}, 'h6': {'buys': 20, 'sells': 10}},
         'change': {'m5': 0, 'h1': 1, 'h6': 2, 'h24': 3}, 'drawdownPct': 10}
    r.update(kw)
    return r


class Plan(unittest.TestCase):
    def setUp(self):
        self.rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(30)]

    def run_plan(self, work, market, veto=None):
        return top10.plan(self.rows, {'tokens': work}, market, veto or {}, POLICY, NOW)

    def test_new_tokens_are_scanned_in_relevance_order(self):
        market = {tok(i): good(i) for i in range(30)}
        todo, live = self.run_plan({}, market)
        self.assertEqual([t for k, t, s in todo], [tok(i) for i in range(top10.TOP + top10.RESERVE)])
        self.assertTrue(all(k == 'scan' for k, t, s in todo))

    def test_market_fail_veto_and_permanent_rejects_are_skipped(self):
        market = {tok(i): good(i) for i in range(30)}
        market[tok(0)] = good(0, txns={'h1': {'buys': 0, 'sells': 3}, 'h6': {'buys': 20, 'sells': 10}})   # no buys last hour
        work = {tok(1): {'st': 'REJECTED', 'why': ['DEV_SIDE_WALLET_SOLD'], 'sc': NOW - 10 * 86400},
                tok(2): {'st': 'REJECTED', 'why': ['VOLUME_6H_LOW'], 'sc': NOW - 60}}
        self.rows[4]['gateReasons'] = ['HONEYPOT']
        todo, live = self.run_plan(work, market, veto={tok(3): {}})
        got = [t for k, t, s in todo]
        for i in (0, 1, 2, 3, 4):
            self.assertNotIn(tok(i), got)
        self.assertEqual(got[0], tok(5))

    def test_retry_after_the_wait(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(0): {'st': 'REJECTED', 'why': ['VOLUME_6H_LOW'], 'sc': NOW - top10.RETRY_S - 1}}
        todo, live = self.run_plan(work, market)
        self.assertEqual(todo[0][1], tok(0))

    def test_top_refresh_first_then_entrants_then_reserve(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(i): {'st': 'CLEAN', 'sc': NOW - 3600, 'rf': NOW - 3600} for i in range(0, 12) if i != 5}
        work[tok(1)]['rf'] = NOW - 60                       # refreshed a minute ago: nothing to do
        todo, live = self.run_plan(work, market)
        refresh = [t for k, t, s in todo if k == 'refresh' and s < top10.TOP]
        self.assertNotIn(tok(1), refresh)
        self.assertEqual([k for k, t, s in todo[:len(refresh)]], ['refresh'] * len(refresh))
        self.assertEqual(todo[len(refresh)], ('scan', tok(5), 5))
        slots = [s for k, t, s in todo]
        self.assertEqual([s for s in slots if s >= top10.TOP], sorted(s for s in slots if s >= top10.TOP))
        self.assertEqual(len(live), top10.TOP + top10.RESERVE)

    def test_error_waits_before_trying_again(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(0): {'st': 'ERROR', 'why': ['DEEP_RPC'], 'sc': NOW - 60}}
        todo, live = self.run_plan(work, market)
        self.assertNotIn(tok(0), [t for k, t, s in todo])
        work[tok(0)]['sc'] = NOW - 6 * 60
        todo, live = self.run_plan(work, market)
        self.assertEqual(todo[0][1], tok(0))

    def test_rows_from_map(self):
        dev = tok(99)
        m = {'dev': dev, 'win': {'lo': 100, 'hi': 200}, 'events': [
            {'k': 'eth_in', 'b': 120, 'a': tok(7), 'eth': 0.5, 'tx': '0x1'},
            {'k': 'fund', 'b': 150, 'a': tok(8), 'eth': 0.2, 'tx': '0x2'},
            {'k': 'fund', 'b': 250, 'a': tok(9), 'eth': 0.2, 'tx': '0x3'},     # outside the window
            {'k': 'burn', 'b': 160, 'a': tok(0), 'eth': 0, 'tx': '0x4'},
            {'k': 'launch', 'b': 130, 'a': tok(1), 'eth': 0, 'tx': '0x5'}]}   # paid with no ETH: not a transfer
        rows = top10.rows_from_map(m)
        self.assertEqual(rows, [[120, tok(7), dev, hex(5 * 10 ** 17), '0x1'], [150, dev, tok(8), hex(2 * 10 ** 17), '0x2']])


if __name__ == '__main__':
    unittest.main()
