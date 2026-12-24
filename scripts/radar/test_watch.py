"""watch.py: the live feed when the list of watched wallets changes.  python3 -m unittest scripts/radar/test_watch.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import watch  # noqa: E402

NOW = 1_798_000_000


def ev(wallet, token='0xt', side='buy', ago=60, usd=10.0):
    return {'at': NOW - ago, 'tx': f'0x{wallet}{ago}', 'wallet': wallet, 'token': token, 'symbol': 'T', 'side': side, 'usd': usd}


class Feed(unittest.TestCase):
    def test_a_wallet_that_left_the_map_leaves_the_feed(self):
        wallets = {'a': {'score': 80}, 'b': {'score': 70}}
        got = watch.keep([ev('a'), ev('gone'), ev('b', ago=120)], wallets, NOW)
        self.assertEqual([e['wallet'] for e in got], ['a', 'b'])
        conv = watch.convergence(got, wallets, NOW)
        self.assertEqual((conv[0]['buyers'], conv[0]['scoreSum'], conv[0]['usd']), (2, 150, 20.0))

    def test_convergence_never_stops_the_round(self):
        conv = watch.convergence([ev('a'), ev('gone')], {'a': {'score': 80}}, NOW)      # this one used to be the KeyError
        self.assertEqual((conv[0]['buyers'], conv[0]['scoreSum']), (2, 80))

    def test_old_operations_and_lone_buyers_do_not_converge(self):
        w = {'a': {'score': None}, 'b': {'score': 70}}
        self.assertEqual(watch.convergence([ev('a'), ev('b', ago=7 * 3600)], w, NOW), [])
        self.assertEqual(watch.keep([ev('a', ago=watch.HORIZON + 1)], w, NOW), [])


if __name__ == '__main__':
    unittest.main()
