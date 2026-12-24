#!/usr/bin/env python3
"""The numbers of the video, taken from the evidence file (data/research/parichka-holders-2026-12-24.json) → data.json. Nothing is typed by hand in v.js."""
import json, os
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(HERE + '/../../data/research/parichka-holders-2026-12-24.json')); F, N, S, P = J['facts'], J['crossCheck']['newWallets'], J['sharesNow'], J['withoutThePool']; g = P['groups']
ago = datetime.fromisoformat(F['last_sale'][:-1]) - datetime.fromisoformat(J['operationCurve']['launch'][:-1]); K = ['newWallets', 'firstMinute', 'topPersonAnd12th', 'pastLaunchersWhoEmptiedAShare', 'allWithoutDoubleCount']
d = {'wallets': F['wallets_using_it'], 'peak': F['peak_joint_share_pct'], 'peakS': F['peak_after_s'], 'in': F['usd_in'], 'out': F['usd_out'], 'climb': J['operationCurve']['climb'], 'curve': J['operationCurve']['bySecond'], 'left': S['pct']['operation'],
     'new': N['neverUsedBeforeLaunch'], 'of': N['holders'], 'normal': [min(N['otherTokensSameAgePct'].values()), max(N['otherTokensSameAgePct'].values())], 'first': J['firstMinuteEntry'], 'cap': S['marketCapUsd'], 'pool': S['poolLiquidityUsd'], 'at': S['at'], 'g': {k: g[k] for k in K}, 'people': P['heldByPeopleWallets'], 'peoplePct': P['heldByPeoplePct']}
assert d['left'] == 0 and len(d['first']) == g['firstMinute']['stillHolding'] == 8 and abs(max(p for _, p in d['climb']) - d['peak']) < .01 and 1 <= ago.total_seconds() / 3600 <= 1.5 and J['holders']['linked_to_the_launcher_found'] == 0
for k in K: assert abs(g[k]['pctOfSupply'] / 100 * d['cap'] - g[k]['usd']) < 15, k                # the dollars are the share of the market cap of that minute
assert g[K[4]]['pctOfSupply'] <= sum(g[k]['pctOfSupply'] for k in K[:4]) + .01 and round(d['new'] / d['of'] * 100) == 21
json.dump(d, open(HERE + '/data.json', 'w'), separators=(',', ':')); print({k: v for k, v in d.items() if k not in ('climb', 'curve')}, 'last sale', ago, 'after the launch')
