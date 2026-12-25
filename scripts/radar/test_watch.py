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



def A(n):
    return '0x' + f'{n:040x}'


class StillIn(unittest.TestCase):
    """Of the wallets that bought a token, who still holds it (25/12/2026)."""
    T = A(900)

    def op(self, w, side, qty, at):
        return {'wallet': w, 'token': self.T, 'side': side, 'qty': qty, 'at': at}

    def test_the_most_it_had_in_the_round_it_is_in(self):
        op = self.op
        self.assertEqual(watch.rounds([op('a', 'buy', 100, 1), op('a', 'buy', 50, 2), op('a', 'sell', 140, 3)]), 150)
        # sold out and came back smaller: the new round is the one that counts
        self.assertEqual(watch.rounds([op('a', 'buy', 100, 1), op('a', 'sell', 100, 2), op('a', 'buy', 10, 3)]), 10)
        self.assertEqual(watch.rounds([op('a', 'buy', 5, 1)], start=40, since=1), 40)       # already inside the last reading
        self.assertEqual(watch.rounds([]), 0)

    def test_still_in(self):
        self.assertTrue(watch.is_in(11, 100, None))
        self.assertFalse(watch.is_in(10, 100, 5000))          # kept a tenth: it left
        self.assertTrue(watch.is_in(3, 0, watch.MIN_USD))     # nothing known of its round: only a balance worth something
        self.assertFalse(watch.is_in(3, 0, 1))
        self.assertFalse(watch.is_in(3, 0, None))

    def test_balances_say_who_left(self):
        a, b, c, d = (A(i) for i in range(1, 5))
        seen = []

        def multicall(chain, calls, size=300):
            seen.extend(calls)
            bal = {a: 50, b: 0, c: None, d: 7}
            out = []
            for _, data in calls:
                if data.startswith('0x313ce567'):
                    out.append('0x' + f'{6:064x}')
                    continue
                q = bal['0x' + data[-40:]]
                out.append(None if q is None else '0x' + f'{q * 10 ** 6:064x}')
            return out
        old, watch.rpc.multicall = watch.rpc.multicall, multicall
        try:
            dec = {}
            ev = [self.op(b, 'buy', 100, 10), self.op(d, 'sell', 7, 11)]
            got = watch.still_in('robinhood', {self.T: {a: 60, c: 9}, A(901): {a: 5}}, ev, {self.T}, {a, b, c, d}, {self.T: (2.0, 30)}, dec, 5)
        finally:
            watch.rpc.multicall = old
        self.assertEqual(got, {self.T: {'i': [[a, 30]], 'o': [b]}})     # worth no more than the pool; c unread = nothing said; d never bought
        self.assertEqual(dec, {self.T: 6})
        self.assertEqual(len(seen), 4)

    def test_the_feed_says_who_bought(self):
        w = {'a': {'score': 80}, 'b': {'score': 70}}
        self.assertEqual(sorted(watch.convergence([ev('a'), ev('b')], w, NOW)[0]['who']), ['a', 'b'])

    def test_many_reads_in_one_call(self):
        word = lambda n: f'{n:064x}'                          # noqa: E731
        asked = []

        def call(chain, method, params):
            asked.append(params[0])
            ok, no = word(1) + word(0x40) + word(32) + word(77), word(0) + word(0x40) + word(0)
            return '0x' + word(0x20) + word(2) + word(0x40) + word(0x40 + len(ok) // 2) + ok + no
        old, watch.rpc.call = watch.rpc.call, call
        try:
            got = watch.rpc.multicall('base', [(A(1), '0x313ce567'), (A(2), '0x70a08231' + '0' * 64)])
        finally:
            watch.rpc.call = old
        self.assertEqual(got, ['0x' + word(77), None])
        self.assertEqual(asked[0]['to'], watch.rpc.MULTICALL)
        self.assertEqual((len(asked[0]['data']) - 10) % 64, 0)


if __name__ == '__main__':
    unittest.main()
