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


if __name__ == '__main__':
    unittest.main()
