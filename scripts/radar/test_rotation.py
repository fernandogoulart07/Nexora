"""python3 -m unittest scripts/radar/test_rotation.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import wallet_rotation as R  # noqa: E402


def W(n):
    return '0x' + f'{n:040x}'


class Rotation(unittest.TestCase):
    def test_turn_is_midnight_in_brasilia(self):
        t = 1798081200                                   # 2026-12-24 03:00 UTC = 00:00 in Brasília
        self.assertEqual(R.turn_day(t - 1), '2026-12-23')
        self.assertEqual(R.turn_day(t), '2026-12-24')
        self.assertEqual(R.next_turn(t - 1), t)
        self.assertEqual(R.next_turn(t), t + 86400)

    def test_synchronized_needs_three_tokens_in_the_same_second(self):
        mine = {'a': 100, 'b': 200, 'c': 300, 'd': None}
        self.assertEqual(R.synchronized(mine, {W(1): {'a': 100, 'b': 201, 'c': 299, 'd': None}}), [W(1)])
        self.assertEqual(R.synchronized(mine, {W(1): {'a': 100, 'b': 200, 'c': 350, 'd': None}}), [])

    def test_who_leaves_first(self):
        cur = {W(i): {'s': 90 - i, 'tokens': ['good'] if i != 29 else ['dead']} for i in range(30)}
        reviews = {W(1): {'ok': 0, 's': 40.0, 'r': ['HEAVY_LOSSES']}, W(2): {'ok': 1, 's': 88, 'r': []}}
        funders = {W(3): {'f': W(900)}, W(4): {'f': W(900)}, W(5): {'f': W(901), 'svc': True}, W(6): {'f': W(901), 'svc': True}}
        weak = R.weak_list(cur, reviews, {W(7): 0, W(8): 3}, funders, {'good'})
        self.assertEqual([(x['a'], x['why']) for x in weak],
                         [(W(1), 'FAILED_REVIEW'), (W(4), 'SHARED_FUNDER'), (W(7), 'IDLE'), (W(29), 'NO_TOKENS')])

    def test_no_tokens_only_counts_for_the_last_ones(self):
        cur = {W(i): {'s': 90 - i, 'tokens': []} for i in range(60)}
        weak = R.weak_list(cur, {}, {}, {}, {'good'})
        self.assertEqual(len(weak), 20)
        self.assertEqual(weak[0]['a'], W(59))

    def test_unread_activity_never_flags(self):
        self.assertEqual(R.weak_list({W(1): {'s': 80, 'tokens': ['good']}}, {}, {}, {}, {'good'}), [])

    def test_turn_needs_a_higher_score_and_stops_at_the_limit(self):
        weak = [{'a': W(1), 's': 70, 'why': 'IDLE'}, {'a': W(2), 's': 56, 'why': 'NO_TOKENS'}]
        got = R.turn([{'a': W(10), 's': 60, 'live': 1}, {'a': W(11), 's': 55, 'live': 1}], weak)
        self.assertEqual([(c['a'], w['a']) for c, w in got], [(W(10), W(2))])
        self.assertEqual(R.turn([{'a': W(10), 's': 60, 'live': 0}], weak), [])        # no token on the map either: nothing to gain
        many = [{'a': W(i), 's': 10, 'why': 'IDLE'} for i in range(9)]
        self.assertEqual(len(R.turn([{'a': W(100 + i), 's': 60} for i in range(9)], many)), R.MAX_DAY)



def position(made, minutes, buy=100, closed=True, complete=True):
    return {'closed': closed, 'complete': complete, 'buyUsd': buy, 'realizedUsd': made, 'firstBuyAt': 1000, 'lastAt': 1000 + 60 * minutes}


class Bar(unittest.TestCase):
    """The bar of the map (25/12/2026: "o mapa pode cair"): the numbers live in wallets_v3.py and on the server, never on the page."""
    V = R.wallets_v3

    def wallet(self, n, score, positions, **st):
        return {'address': W(n), 'status': 'WATCHLIST', 'score': score, 'positions': positions,
                'stats': {'closed': len(positions), 'realized_pnl_usd': sum(p['realizedUsd'] for p in positions), **st}}

    def test_one_lucky_trade_is_not_a_record(self):
        lucky = self.wallet(1, 90, [position(900, 5)] + [position(-10, 5)] * 5)
        steady = self.wallet(2, 80, [position(40, 5)] * 6)
        self.assertEqual((self.V.without_best(lucky), self.V.without_best(steady)), (-50, 200))
        self.assertEqual([w['address'] for w in self.V.kept_wallets({'wallets': [lucky, steady]})], [W(2)])
        self.assertEqual(len(self.V.kept_wallets({'wallets': [lucky, steady]}, wide=True)), 2)      # still used to look for tokens
        self.assertEqual(self.V.without_best({'positions': [], 'stats': {'without_best_usd': 12.5}}), 12.5)

    def test_short_records_wait(self):
        few = self.wallet(3, 90, [position(40, 5)] * (self.V.MIN_CLOSED - 1))
        low = self.wallet(4, self.V.MIN_SCORE - 1, [position(40, 5)] * 9)
        self.assertEqual(self.V.kept_wallets({'wallets': [few, low]}), [])

    def test_how_long_it_stays(self):
        w = self.wallet(5, 90, [position(1, 3), position(1, 90), position(1, 7), position(1, 900, closed=False), position(1, 900, buy=1)])
        self.assertEqual(self.V.hold_minutes(w), 7)
        self.assertEqual(self.V.hold_minutes({'positions': [], 'stats': {'hold_min': 42.0}}), 42.0)
        self.assertIsNone(self.V.hold_minutes({'positions': []}))

    def test_a_reading_of_the_queue_is_measured_with_the_bar_of_today(self):
        s, n = self.V.MIN_SCORE, self.V.MIN_CLOSED
        self.assertTrue(R.reaches({'ok': 1, 's': s, 'n': n, 'xb': 5}))
        self.assertFalse(R.reaches({'ok': 1, 's': s, 'n': n, 'xb': -5}))
        self.assertFalse(R.reaches({'ok': 1, 's': s - 1, 'n': n, 'xb': 5}))
        self.assertFalse(R.reaches({'ok': 1, 's': s, 'n': n - 1, 'xb': 5}))
        self.assertFalse(R.reaches({'ok': 0, 's': s, 'n': n, 'xb': 5}))
        old = [['t', 'T', 0, 0, 100, 900, 2.0], ['u', 'U', 0, 0, 100, 60, .6]]                  # read before the bar went up: from its positions
        self.assertFalse(R.reaches({'ok': 1, 's': s, 'n': n, 'ps': old}))


if __name__ == '__main__':
    unittest.main()
