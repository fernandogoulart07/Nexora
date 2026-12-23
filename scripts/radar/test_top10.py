"""Tests of the plan of the live top 10 (top10.py): who is in it, what is scanned and in which order.
Uso: python3 -m unittest scripts/radar/test_top10.py"""
import json
import sys
import unittest
from unittest import mock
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



class Rejected(unittest.TestCase):
    """TOKENS REJEITADOS: only tokens that were on the list; perm (out for good) and mkt (weak market, comes back)."""

    def test_rejected_list(self):
        import tempfile
        bad = good(1, txns={'h1': {'buys': 0, 'sells': 3}, 'h6': {'buys': 20, 'sells': 10}})
        market = {tok(1): bad, tok(4): good(4), tok(5): good(5), tok(7): good(7)}
        work = {'tokens': {
            tok(1): {'st': 'CLEAN', 'was': 1, 'sym': 'A', 'o': 1, 'sc': NOW - 60},            # weak market now
            tok(2): {'st': 'REJECTED', 'was': 1, 'sym': 'B', 'why': ['DEV_SIDE_WALLET_SOLD'], 'sc': NOW - 30, 'rj': NOW - 30, 'rk': 'perm'},
            tok(3): {'st': 'REJECTED', 'sym': 'C', 'why': ['DEV_SOLD'], 'sc': NOW - 30},       # never on the site
            tok(4): {'st': 'CLEAN', 'sym': 'D', 'o': 4, 'sc': NOW - 60},                       # in the top now
            tok(5): {'st': 'CLEAN', 'was': 1, 'sym': 'E', 'o': 5, 'sc': NOW - 9 * 3600},     # passes, below the top
            tok(6): {'st': 'REJECTED', 'was': 1, 'sym': 'F', 'why': ['HONEYPOT'], 'sc': 0, 'rj': NOW - 15 * 86400, 'rk': 'perm'},
            tok(7): {'st': 'REJECTED', 'was': 1, 'sym': 'G', 'why': ['FEW_INDEPENDENT_SELLERS'], 'sc': NOW - 100},
        }, 'events': []}
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, market, [tok(4)], [], NOW, 1, None, POLICY, {})
        rej = {x['token']: x for x in out['rejected']}
        self.assertEqual(set(rej), {tok(1), tok(2), tok(7)})
        self.assertEqual(rej[tok(1)]['rk'], 'obs')
        self.assertIn('NO_BUYS_LAST_60_MIN', rej[tok(1)]['why'])
        self.assertEqual(rej[tok(2)]['rk'], 'perm')
        self.assertEqual(rej[tok(7)]['rk'], 'obs')
        self.assertEqual([x['token'] for x in out['list']][:1], [tok(4)])
        self.assertEqual(work['tokens'][tok(4)].get('was'), 1)          # shown now: may be rejected later
        self.assertNotIn(tok(4), rej)

    def test_kind(self):
        self.assertEqual(top10.rej_kind(['DEV_SOLD']), 'perm')
        self.assertEqual(top10.rej_kind(['TRANSFER_PAUSABLE']), 'perm')        # a contract problem
        self.assertEqual(top10.rej_kind(['VOLUME_24H_LOW', 'NO_BUYS_LAST_60_MIN']), 'obs')
        self.assertEqual(top10.rej_kind(['VOLUME_24H_LOW', 'POOL_MONEY_LOW']), 'mkt')

    def test_remap_after_a_sale(self):
        work = {tok(2): {'st': 'REJECTED', 'was': 1, 'why': ['DEV_SOLD'], 'sc': NOW, 'rj': NOW, 'e': {'mint': {'block': 1}},
                         'map': {'builtAt': NOW - 100}}}
        todo, _ = top10.plan([], {'tokens': work}, {}, {}, POLICY, NOW)
        self.assertEqual(todo, [('remap', tok(2), top10.TOP - 1)])
        work[tok(2)]['map']['builtAt'] = NOW + 1
        self.assertEqual(top10.plan([], {'tokens': work}, {}, {}, POLICY, NOW)[0], [])


class Observation(unittest.TestCase):
    """Owner, 23/12/2026: low volume = 48 h under observation, a check every ~12 h, then the top again or discarded."""
    KEPT = next(iter(top10.token_gate.KEEP))

    def dead(self, i, **kw):
        return good(i, **dict({'volume': {'h1': 0, 'h6': 10, 'h24': 900}, 'txns': {'h1': {'buys': 0, 'sells': 0}, 'h6': {'buys': 1, 'sells': 1}}}, **kw))

    def out(self, work, market, live=()):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            return top10.write_outputs(d, {}, [], {'tokens': work, 'events': []}, market, list(live), [], NOW, 1, None, POLICY, {})

    def w(self, **kw):
        return dict({'st': 'CLEAN', 'was': 1, 'sym': 'A', 'sc': NOW - 60, 'rf': NOW - 60, 'e': {'mint': {'signer': tok(500)}}}, **kw)

    def test_starts_and_keeps_its_clock(self):
        work = {tok(1): self.w(rj=NOW - 70 * 3600, rk='mkt', fn=4), tok(2): self.w(rj=NOW - 40 * 3600, rk='obs', ob=NOW - 40 * 3600, fn=3)}
        out = self.out(work, {tok(1): self.dead(1), tok(2): self.dead(2)})
        r = {x['token']: x for x in out['rejected']}
        self.assertEqual((r[tok(1)]['rk'], r[tok(1)]['ob'], r[tok(1)]['fn']), ('obs', NOW, 0))
        self.assertEqual((r[tok(2)]['ob'], r[tok(2)]['fn']), (NOW - 40 * 3600, 3))
        self.assertEqual(r[tok(1)]['nx'], NOW - 60 + 12 * 3600)

    def test_discarded_after_48h(self):
        work = {tok(1): self.w(rj=NOW - 49 * 3600, rk='obs', ob=NOW - 49 * 3600)}
        out = self.out(work, {tok(1): self.dead(1)})
        self.assertEqual((out['rejected'], out['list']), ([], []))
        self.assertEqual(out['events'][0]['why'], ['NO_VOLUME_48H'])
        self.assertNotIn('was', work[tok(1)])
        self.assertEqual(work[tok(1)]['st'], 'REJECTED')                    # only a new full scan brings it back
        self.assertEqual(self.out(work, {tok(1): self.dead(1)})['rejected'], [])

    def test_volume_back(self):
        work = {tok(1): self.w(rj=NOW - 9000, rk='obs', ob=NOW - 9000, fn=1)}
        out = self.out(work, {tok(1): good(1)}, [tok(1)])
        self.assertEqual([x['token'] for x in out['list']], [tok(1)])
        self.assertFalse({'rj', 'ob', 'fn'} & set(work[tok(1)]))

    def test_checked_every_12h(self):
        for ago, want in ((11, []), (13, ['follow'])):
            w = self.w(rj=NOW - 90000, ob=NOW - 90000, sc=NOW - ago * 3600, rf=NOW - ago * 3600)
            todo, _ = top10.plan([], {'tokens': {tok(1): w}}, {tok(1): self.dead(1)}, {}, POLICY, NOW)
            self.assertEqual([k for k, _, _ in todo], want)

    def test_kept_token(self):
        k = self.KEPT
        rows, work = [{'token': k, 'symbol': 'OVRD', 'gateReasons': []}], {'tokens': {k: self.w()}}
        plan = lambda **kw: top10.plan(rows, work, {k: self.dead(1, token=k, **kw)}, {}, POLICY, NOW)[1]
        self.assertEqual(plan(), [k])                                       # quiet: stays in the top
        self.assertEqual(plan(liquidity=500), [])                           # a real problem still takes it out
        self.assertEqual(top10.token_gate.excused({'token': k}, ['FEW_TRADERS', 'DEV_SOLD']), ['DEV_SOLD'])


class SlowMarket(unittest.TestCase):
    def test_no_buys_for_hours(self):
        tg = top10.token_gate
        policy = {'thresholds': {'min_liquidity_usd': 2000, 'min_liquidity_to_valuation_ratio': .05, 'rapid_drop_15m_pct': 50}}
        r = {'priceUsd': 1, 'fdv': 5e4, 'liquidity': 1.5e4, 'volume': {'h6': 3000, 'h24': 9000}, 'txns': {'h1': {'buys': 0}, 'h6': {'buys': 12, 'sells': 9}, 'h24': {'buys': 30, 'sells': 20}}}
        still = dict(r, slow=True, volume={'h6': 0, 'h24': 9000}, txns={'h24': {'buys': 30, 'sells': 20}})
        self.assertEqual(tg.market_reasons(still, policy), [])
        self.assertEqual(tg.market_reasons(r, policy), ['NO_BUYS_LAST_60_MIN'])
        self.assertEqual(tg.market_reasons(dict(r, slow=True), policy), [])
        pool = lambda h1: [{'attributes': {'volume_usd': {'h1': str(h1), 'h24': '2400'}}}] * 20
        self.assertTrue(tg.slow_volume(pool(60)))
        self.assertFalse(tg.slow_volume(pool(150)))
        self.assertFalse(tg.slow_volume([]))
        # the real reader, with only the network replaced (22/12/2026: a wrong source name stopped the whole job)
        import io
        from unittest import mock
        tg._slow['at'] = 0
        with mock.patch.object(tg.urllib.request, 'urlopen', lambda *a, **k: io.StringIO(json.dumps({'data': pool(60)}))):
            self.assertTrue(tg.market_slow())
        tg._slow.update(at=0, v=False)


class Unread(unittest.TestCase):
    def run_scan(self, why):
        def gate(rows, *a, **k):
            rows[0]['gateReasons'] = why
        w = {'st': 'CLEAN', 'g': {'old': 1}}
        with mock.patch.object(top10.token_radar, 'candles', return_value=[]), \
                mock.patch.object(top10.token_gate, 'gate', gate), \
                mock.patch.object(top10.token_gate, 'save_cache'), \
                mock.patch.object(top10.token_gate, 'load_cache', return_value={'tokens': {}}):
            out = top10.scan_token(tok(0), {'symbol': 'A', 'pool': 'p'}, {'tokens': {tok(0): w}}, {}, NOW, 1, {'tokens': {}})
        return out, w

    def test_source_without_answer_is_not_a_rejection(self):
        (st, _), w = self.run_scan(['TRADES_UNAVAILABLE'])
        self.assertEqual(st, 'ERROR')
        self.assertEqual(w['g'], {'old': 1})

    def test_price_history_that_did_not_load(self):
        self.assertEqual(self.run_scan([])[0], ('ERROR', ['DRAWDOWN_UNREAD']))

    def test_other_reason_still_rejects(self):
        self.assertEqual(self.run_scan(['DEV_SOLD', 'TRADES_UNAVAILABLE'])[0][0], 'REJECTED')


class CaseFiles(unittest.TestCase):
    def setUp(self):
        self.rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(3)]

    def left(self, **kw):
        w = {'was': 1, 'st': 'REJECTED', 'why': ['VOLUME_24H_LOW'], 'rj': NOW - 9 * 3600, 'sc': NOW - 7 * 3600, 'e': {'mint': {'signer': tok(500)}}}
        w.update(kw)
        return w

    def follows(self, w):
        todo, _ = top10.plan(self.rows, {'tokens': {tok(99): w}}, {}, {}, POLICY, NOW)
        return [k for k, t, s in todo if t == tok(99)]

    def test_follow_up_every_6h_a_few_times(self):
        self.assertEqual(self.follows(self.left()), ['follow'])
        self.assertEqual(self.follows(self.left(why=['DEV_SHARED_DEPLOYER'])), ['follow'])       # out for good: still followed
        self.assertEqual(self.follows(self.left(sc=NOW - 3600)), [])
        self.assertEqual(self.follows(self.left(fa=NOW - 5 * 3600, fn=1)), [])
        self.assertEqual(self.follows(self.left(fa=NOW - 6 * 3600, fn=3)), ['follow'])
        self.assertEqual(self.follows(self.left(fn=top10.FOLLOW_N)), [])
        self.assertEqual(self.follows(self.left(was=0)), [])                                     # never on the site
        self.assertEqual(self.follows(self.left(fe=1, ft=NOW - 60)), [])                         # failed a moment ago

    def test_follow_up_comes_last(self):
        rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(30)]
        todo, _ = top10.plan(rows, {'tokens': {tok(99): self.left()}}, {tok(i): good(i) for i in range(30)}, {}, POLICY, NOW)
        self.assertEqual(todo[-1][0], 'follow')

    def test_files_and_links(self):
        side, svc = tok(700), tok(701)
        m = lambda t, dev, side_=(), fund=(), **kw: {'token': t, 'sym': 'M', 'dev': dev, 'builtAt': 5, 'side': [{'a': a, 'via': 'eth'} for a in side_],
                                                'events': [{'k': 'eth_in', 'a': a} for a in fund], 'nodes': {svc: {'k': 'service'}, **kw}}
        work = {'tokens': {
            tok(1): self.left(why=['DEV_SIDE_WALLET_SOLD'], sym='AAA', map=m(tok(1), tok(600), [side], [svc])),
            tok(2): {'st': 'CLEAN', 'was': 1, 'sym': 'BBB', 'map': m(tok(2), side, [], [svc])},
            tok(3): self.left(sym='CCC', map=m(tok(3), tok(601))),                               # weak market: no file
            tok(4): self.left(was=0, why=['DEV_SOLD'], map=m(tok(4), tok(600)))}}                # never on the site: no file
        files = top10.case_files(work, NOW)
        self.assertEqual([(c['token'], c['k']) for c in files], [(tok(1), 'side')])
        links = {l['a']: [(o['token'], o['r']) for o in l['with']] for l in files[0]['links']}
        self.assertEqual(links, {side: [(tok(2), 'dev')], tok(600): [(tok(4), 'dev')]})          # a service is never a link


if __name__ == '__main__':
    unittest.main()
