#!/usr/bin/env python3
"""The numbers of the two films → data.json. They come from the reading that closed the cases (data/research/cases-close-2026-12-26.json, made by
scripts/radar/case_shut.py) and from the files of the cases (data/nexora_mandy_files.json). Nothing is typed by hand in v.js."""
import json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); R = HERE + '/../../'; J = json.load(open(R + 'data/research/cases-close-2026-12-26.json')); F = {c['id']: c for c in json.load(open(R + 'data/nexora_mandy_files.json'))['cases']}; K = J['cases']
day = lambda t: time.strftime('%b %d', time.gmtime(t)).upper().replace(' 0', ' '); sh = lambda a: a[:6] + '…' + a[-4:]
for k in ('001', '003', '004', '005'): assert F[k].get('shut') and not F[k].get('next') and F[k]['end']['at'] == J['ts'], k           # closed on the site with this very reading
a, p, s, h = K['001'], K['005'], K['003'], K['004']; S4 = sorted((r for r in F['004']['rows']), key=lambda r: r['hs'])
d = {'at': time.strftime('%b %d, %Y, %H:%M UTC', time.gmtime(J['ts'])), 'day': time.strftime('%b %d, %Y', time.gmtime(J['ts'])).upper(), 'short': day(J['ts']),
     'boss': {'w': a['wallet'], 'sh': sh(a['wallet']), 'n': a['rows'], 's60': a['soldWithin60s'], 'max': a['maxSeconds'], 'paid': a['paidByIt'], 'back': a['changeBack'], 'sale': a['money']['saleEth'], 'last': day(a['last']), 'quiet': round(a['quietHours']), 'listed': a['listed']},
     'partner': {'w': p['wallet'], 'sh': sh(p['wallet']), 'n': p['rows'], 'paid': p['roles']['paid'], 'buy': p['roles']['buy'], 'bag': p['roles']['bag'], 'listed': p['listed']},
     'serial': {'w': s['wallet'], 'sh': sh(s['wallet']), 'n': s['rows'], 'all': s['soldAll'], 's60': s['within60s'], 'days': -(-(s['last'] - s['first']) // 86400), 'last': day(s['last']), 'top': s['topCapUsd'], 'listed': s['listed'], 'traded': s['traded'],
                'cards': [[r['s'][:9], r['se']] for r in F['003']['rows']]},
     'hands': {'t': h['token'], 'sym': h['symbol'], 'dev': sh(h['dev']), 'n': h['addresses'], 'sold': h['sold'], 'zero': h['soldToZero'], 'eth': h['soldEth'], 'never': h['neverSold'], 'held': h['neverSoldPct'], 'cap': h['market']['capUsd'], 'bridge': h['throughBridge'],
               'who': [int(r['sold'] > 0) for r in S4]}}
assert a['sold'] == a['rows'] == a['devs'] and a['listed'] == p['listed'] == 0 and s['soldAll'] == s['rows'] == len(d['serial']['cards']) and s['traded'] == 0 and h['devSales'] == 0 and h['devPctNow'] == 0 and sum(d['hands']['who']) == h['sold'] and h['throughBridge'] == h['sold']    # what the films say
json.dump(d, open(HERE + '/data.json', 'w'), separators=(',', ':')); print(json.dumps(d)[:1500])
