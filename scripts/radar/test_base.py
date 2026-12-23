"""python3 -m unittest scripts/radar/test_base.py   (on its own: base_tokens.py sets the Base constants in the shared engines)"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import base_active  # noqa: E402
import base_tokens as bt  # noqa: E402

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
        with mock.patch.multiple(bt.token_gate, load_cache=lambda: cache, save_cache=lambda c: None, mark_slow=lambda r: False,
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


if __name__ == '__main__':
    unittest.main()
