"""python3 -m unittest scripts/radar/test_base.py   (on its own: base_tokens.py sets the Base constants in the shared engines)"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import base_active  # noqa: E402
import base_tokens as bt  # noqa: E402
import base_live  # noqa: E402
import base_map  # noqa: E402

POLICY = json.loads((bt.ROOT / 'risk-intelligence/policy.json').read_text())
A = '0x' + 'a' * 40


class Groups(unittest.TestCase):
    def test_same_tokens_is_one_group(self):
        same = {f't{i}' for i in range(10)}
        g = base_active.groups([{'address': a} for a in 'abc'], {'a': same, 'b': same | {'x'}, 'c': {f'u{i}' for i in range(10)}})
        self.assertEqual(g['a'], g['b'])
        self.assertNotEqual(g['a'], g['c'])

    def test_few_tokens_in_common_is_not_a_group(self):
        g = base_active.groups([{'address': a} for a in 'ab'], {'a': {'1', '2', '3'}, 'b': {'1', '2', '3'}})
        self.assertNotEqual(g['a'], g['b'])


class Nonce(unittest.TestCase):
    def ask(self, txs):
        def call(_c, method, params):
            return hex(5 if int(params[1], 16) >= 60 else 4) if method == 'eth_getTransactionCount' else {'transactions': txs}
        with mock.patch.object(bt.rpc, 'call', call):
            return bt.used_by_authorization(A, 4, 0, 100)

    def test_authorization(self):
        other = {'from': '0x' + 'b' * 40, 'nonce': '0x9', 'authorizationList': [{'nonce': '0x4'}]}
        self.assertTrue(self.ask([other]))
        self.assertFalse(self.ask([other, {'from': A, 'nonce': '0x4'}]))        # a real transaction the node did not give
        self.assertFalse(self.ask([{'from': '0x' + 'b' * 40, 'nonce': '0x9'}]))  # no proof


class DevFirst(unittest.TestCase):
    def run_one(self, dev=(), deep='CLEAN', gp=None, trades=None):
        now = 1_800_000_000
        row = {'token': A, 'symbol': 'T', 'pool': '0xp', 'priceUsd': 1, 'fdv': 50000}
        cache = {'tokens': {A: {'mint': {'signer': '0xd'}}}}
        rows = [{'at': now - 60, 'kind': 'sell', 'from': f'0x{i}', 'usd': 9, 'tx': str(i)} for i in range(20)]
        reads = mock.Mock(return_value=trades or {'last': now - 60, 'rows': rows})
        with mock.patch.multiple(bt.token_gate, load_cache=lambda: cache, save_cache=lambda c: None,
                                 market_reasons=lambda r, p: [], goplus=lambda t: gp, trades=reads,
                                 dev_check=lambda *a: (list(dev), cache['tokens'][A])), \
             mock.patch.object(bt.pool_lp, 'gate_check', lambda *a: []), \
             mock.patch.object(bt, 'deep_check', lambda *a: {'status': deep, 'members': {}}), \
             mock.patch.object(bt.deep_dev, 'summary', lambda d: {}), mock.patch.object(bt.deep_dev, 'log', lambda *a: None), \
             mock.patch.object(bt.token_radar, 'candles', lambda p: [[now, 1, 1, 1, 1, 1]] * 8):
            bt.dev_first([row], POLICY, now, 1)
        return row['gateReasons'], reads.called

    def test_all_good_passes(self):
        self.assertEqual(self.run_one(gp={'is_honeypot': '0'}), ([], True))

    def test_bad_dev_stops_there(self):
        self.assertEqual(self.run_one(dev=['DEV_SOLD'], gp={'is_honeypot': '0'}), (['DEV_SOLD'], False))

    def test_unread_never_passes(self):
        self.assertEqual(self.run_one(gp=None), (['GOPLUS_NO_DATA'], False))
        self.assertEqual(self.run_one(deep='ERROR', gp={'is_honeypot': '0'})[0], ['DEEP_CHECK_ERROR'])


def row(why=(), tok=A):
    return {'token': tok, 'symbol': 'T', 'pool': '0x' + 'c' * 40, 'gateReasons': list(why), 'gate': {'devStatus': 'CLEAN'}}


class Live(unittest.TestCase):
    def setUp(self):
        self.work = {'tokens': {}, 'events': []}

    def go(self, why=(), now=100):
        base_live.absorb(self.work, [row(why)], {A: {'deep': {'status': 'CLEAN', 'members': {A: {}}}}}, {A: 2.5}, now)
        return self.work['tokens'].get(A)

    def test_never_approved_never_shows(self):
        self.assertIsNone(self.go(['VOLUME_6H_LOW']))

    def test_weak_market_falls_at_once_and_comes_back(self):
        self.go()
        w = self.go(['VOLUME_6H_LOW'], 200)
        self.assertEqual((w['st'], w['rj'], base_live.kind(w['why'])), ('REJECTED', 200, 'mkt'))
        w = self.go(now=300)
        self.assertEqual((w['st'], w['ok']), ('CLEAN', 300))
        self.assertNotIn('rj', w)

    def test_dev_sale_is_for_good(self):
        self.go()
        self.go(['DEV_SOLD'], 200)
        w = self.go(now=300)
        self.assertEqual((w['st'], w['why']), ('REJECTED', ['DEV_SOLD']))

    def test_sale_after_a_weak_market(self):
        self.go()
        self.go(['VOLUME_6H_LOW'], 200)
        w = self.go(['DEV_SIDE_WALLET_SOLD'], 300)
        self.assertEqual((w['why'], w['rj']), (['DEV_SIDE_WALLET_SOLD'], 200))

    def test_not_read_keeps_the_last_reading(self):
        self.go()
        w = self.go(['DEEP_CHECK_ERROR', 'TRADES_UNAVAILABLE'], 200)
        self.assertEqual((w['st'], w['ok']), ('CLEAN', 100))

    def test_live_veto(self):
        self.go()
        base_live.veto(self.work, [{'token': A, 'wallet': A, 'tx': '0x1', 'block': 5, 'raw': '7'}], 200)
        w = self.work['tokens'][A]
        self.assertEqual((w['why'], w['e']['deep']['status']), (['DEV_SIDE_WALLET_SOLD'], 'SOLD'))


class ProjectGone(unittest.TestCase):
    """The X or the website of a Base token disappeared (project_check.py): off the list, then out for good."""
    def test_out_for_good(self):
        pc = base_live.project_check
        w = lambda x: {'st': 'CLEAN', 'why': [], 'was': 1, 'row': {'symbol': 'T', 'info': {'x': 'https://x.com/' + x}}}
        work = {'tokens': {'0xa': w('gone1'), '0xb': w('here1')}, 'events': []}
        with mock.patch.object(pc, 'x_state', lambda h: 0 if h == 'gone1' else 1), mock.patch.object(pc, 'x_answers', lambda: True):
            base_live.check_projects(work, 1000)
            self.assertTrue(pc.suspect(work['tokens']['0xa']))
            self.assertEqual(work['tokens']['0xa']['st'], 'CLEAN')
            base_live.check_projects(work, 1000 + 300)
        a = work['tokens']['0xa']
        self.assertEqual((a['st'], a['why'], base_live.kind(a['why']), work['tokens']['0xb']['st']), ('REJECTED', ['X_GONE'], 'perm', 'CLEAN'))


class Moves(unittest.TestCase):
    def test_finds_every_block_where_eth_moved(self):
        at = {105: 3, 106: 9, 777: 1}                       # block -> what came in

        def ask(calls, size=50):
            return [hex(sum(v for b, v in at.items() if b <= int(p[1], 16))) if m == 'eth_getBalance' else '0x0' for m, p in calls]
        with mock.patch.object(base_map, 'ask', ask):
            self.assertEqual(base_map.moves(A, 100, 1000), [105, 106, 777])


class KeptLogs(unittest.TestCase):
    """A kept query gives the same answer as reading everything, and reads only the new blocks."""

    def test_same_answer_and_only_new_blocks(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        import base_live as L
        bt, asked = L.bt, []
        chain = [{'blockNumber': hex(b), 'transactionHash': hex(b), 'logIndex': '0x0'} for b in range(0, 900_000, 777)]

        def node(c, a, b, topics, address=None, **k):
            asked.append((a, b))
            return [x for x in chain if a <= int(x['blockNumber'], 16) <= b]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bt, 'LOGS_DIR', Path(d)), mock.patch.object(bt, '_logs', node), \
                mock.patch.object(bt, 'clock', lambda: {'oldest': 0}):
            for start, end in ((1000, 500_000), (1000, 700_000), (90_000, 880_000), (500, 880_000)):
                got = bt.base_logs('base', start, end, ['t'], address='0xa')
                self.assertEqual(got, node('base', start, end, ['t']))
        self.assertEqual(asked[2][0], 500_000 - bt.KEEP_BACK + 1)       # only what came after the first query
        self.assertEqual(asked[4][0], 700_000 - bt.KEEP_BACK + 1)
        self.assertEqual(asked[6][0], 500)                              # starts before what is kept: read whole


class Turns(unittest.TestCase):
    """A turn that runs out of time loses nothing: what was not read stays as it was and is read next."""

    def test_not_read_keeps_the_last_reading(self):
        import base_live as L
        w = {'st': 'CLEAN', 'why': [], 'row': {'symbol': 'A'}, 'e': {}, 'ok': 5}
        work = {'tokens': {'0xa': w}, 'events': []}
        L.absorb(work, [{'token': '0xa', 'symbol': 'A', 'gateReasons': [L.bt.NOT_READ]}, {'token': '0xb', 'symbol': 'B', 'gateReasons': [L.bt.NOT_READ]}], {}, {}, 9)
        self.assertEqual((w['st'], w['ok'], list(work['tokens'])), ('CLEAN', 5, ['0xa']))

    def test_a_day_without_a_buy_is_fine_on_base(self):
        tg = bt.token_gate
        r = {'token': A, 'priceUsd': 1, 'fdv': 5e4, 'liquidity': 1.5e4, 'quoteUsd': 5000, 'volume': {'h24': 61000},
             'txns': {'h1': {'buys': 0}, 'h6': {'buys': 0, 'sells': 1}, 'h24': {'buys': 40, 'sells': 30}}}
        self.assertEqual(tg.market_reasons(r, POLICY), [])
        self.assertIn('NO_BUYS_LAST_60_MIN', tg.market_reasons(dict(r, txns={'h24': {'buys': 0, 'sells': 70}}), POLICY))
        low = dict(r, volume={'h24': 500})
        self.assertIn('VOLUME_24H_LOW', tg.market_reasons(low, POLICY))                 # a new token still needs the volume
        self.assertEqual(tg.market_reasons(dict(low, on=True), POLICY), [])             # one of the site stays while somebody buys

    def test_only_a_day_without_a_buy_is_observation(self):
        import base_live as L
        w = lambda why, rj=0: {'st': 'REJECTED', 'why': why, 'row': {'symbol': 'A'}, 'e': {}, 'rj': rj}
        self.assertEqual([L.kind(x) for x in (['NO_BUYS_LAST_60_MIN', 'VOLUME_24H_LOW'], ['VOLUME_24H_LOW'], ['POOL_MONEY_LOW', 'NO_BUYS_LAST_60_MIN'], ['DEV_SOLD'])],
                         ['obs', 'mkt', 'mkt', 'perm'])
        work = {'tokens': {'0xa': w(['NO_BUYS_LAST_60_MIN']), '0xb': w(['POOL_MONEY_LOW'])}, 'events': []}
        L.prune(work, 49 * 3600)                                        # 48 h of observation, 72 h for a weak market
        self.assertEqual(list(work['tokens']), ['0xb'])

    def test_no_token_starts_after_the_deadline(self):
        import base_live as L
        from unittest import mock
        bt, tg = L.bt, L.bt.token_gate
        row = {'token': '0xa', 'symbol': 'A', 'pool': '0xp', 'priceUsd': 1}
        with mock.patch.object(tg, 'load_cache', lambda: {'tokens': {}}), mock.patch.object(tg, 'save_cache', lambda c: None), \
                mock.patch.object(tg, 'market_reasons', lambda r, p: []), \
                mock.patch.object(tg, 'summary', lambda *a: {}), mock.patch.object(tg, 'goplus') as gp, mock.patch.object(bt, 'first_mint') as mint, \
                mock.patch.object(tg, 'dev_check') as dev:
            bt.dev_first([row], {}, 0, 0, deadline=1)
        self.assertEqual(row['gateReasons'], [bt.NOT_READ])
        self.assertFalse(gp.called or mint.called or dev.called)


if __name__ == '__main__':
    unittest.main()
