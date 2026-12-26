#!/usr/bin/env python3
"""The numbers of the video → data.json. They come from the reading that closed the case (data/research/parichka-close-2026-12-26.json, made by
scripts/radar/case_close.py) and from the file of the case (data/nexora_mandy_files.json, case 012). Nothing is typed by hand in v.js."""
import json, os, calendar, time
HERE = os.path.dirname(os.path.abspath(__file__)); R = HERE + '/../../'; J = json.load(open(R + 'data/research/parichka-close-2026-12-26.json')); C = next(c for c in json.load(open(R + 'data/nexora_mandy_files.json'))['cases'] if c['id'] == '012')
ts = lambda s: calendar.timegm(time.strptime(s[:16], '%Y-%m-%d %H:%M')); M, B = J['market'], J['before']; now = ts(J['at'])
d = {'token': J['token'], 'cap': M['capUsd'], 'top': [B['peakAt'], B['peakUsd']], 'then': [ts(B['secondLookAt']), B['secondLookUsd']], 'now': now, 'fall': J['fall']['fromPeakPct'], 'crew': J['launchWallets']['wallets'], 'crewPct': J['launchWallets']['pctNow'],
     'px': C['px'], 'at': time.strftime('%b %d, %Y, %H:%M UTC', time.gmtime(now)), 'day': time.strftime('%b %d, %Y', time.gmtime(now)).upper()}
assert d['crewPct'] == 0 and J['ponsLocker']['stillThere'] and J['ponsLocker']['tokenTransfersOutSince'] == 0 and C['look']['control'][0] == 0      # what the film says: still out, never pulled, no link found
assert max(p[1] for p in d['px']) <= d['top'][1] and d['px'][-1][0] < d['then'][0] < now and round((1 - d['cap'] / d['top'][1]) * 100) == round(d['fall']) == 97 and C.get('shut') and not C.get('next')
json.dump(d, open(HERE + '/data.json', 'w'), separators=(',', ':')); print({k: v for k, v in d.items() if k != 'px'})
