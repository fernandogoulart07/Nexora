# Three Christmas films of NEXORA (24/12/2026)

Three short films in English, 1920 × 1080, 60 frames per second, drawn frame by frame in the browser. Mandy (her own loops of the site, with a Santa hat made here) opens and closes each one.

| Film | What it shows | Picture | Music (original, written here) |
|---|---|---|---|
| `NEXORA-1-Naughty-or-Nice-en.mp4` (27 s) | The scan queue: paste a token, five checks, the answer; the five TVs of the site | the token is a glass ornament under a line of lights | swing band, 120 BPM |
| `NEXORA-2-Who-Wrapped-It-en.mp4` (28.8 s) | The dev wallet map | a gift; its ribbon becomes the lines between the wallets | noir jazz trio with muted trumpet, 100 BPM |
| `NEXORA-3-This-Tree-Is-Live-en.mp4` (31 s) | The wallet map, the live trades and the Top 10 | every flake is a wallet; together they are the tree | orchestral waltz, a bar = 1 second |

## What is real
- **$SANTA** (0xbd45…7f56): scanned by the site's queue on 24/12/2026. Market, contract and sellers passed; the dev sold. **$KERB** (0xa5c0…a855): passed the five checks the same day. The TVs are the real ones during that run (`out/scan-day-video`), sequence shortened.
- **$HRGL**: the case kept on the site (`data/nexora_dev_cases.json`). Three wallets funded 74 to 76 minutes before the launch, bought 16 seconds after it (5.36% together), one sold 1.19% 19 minutes after it.
- **The tree**: 164 wallets of the map (150 Robinhood Chain, 14 Base); three trades of watched wallets; the Top 10 of 1:06 PM ET and the change of that minute ($OVRD out, $OMEGA in), from `/api/activity` (`data/activity.json`). Which ball is which wallet, and where it hangs, is decoration.
- The windows of the site (`clips.js`) are the real page with that data.

## Files
`anim.html?FILM` + `films.js` (loader) + `scan.js`, `gift.js`, `tree.js` (the films, functions of the beat) · `kit.js` (three.js: ornaments, lights, snow), `ribbon.js` (satin ribbon, gift), `end.js` (last card), `core.js` (text, windows, Mandy) · `hat.js` (the hat), `mandy.py` (Mandy with the hat, following her head) · `score.py` + `music/*.py` (the scores, played by FluidSynth with MuseScore General, MIT) · `site.js`, `clips.js`, `stub.js`, `vclock.js` (recording of the site) · `rec.js` (render).

## Again
```
ln -s <folder with three@0.170>/node_modules node_modules
W=<work folder>
for c in "finger_up 5" "wave 4.6@0.7" "thinking 5" "present 5" "invite 5" "idle 5.8"; do python3 mandy.py warm $c $W; done
python3 -m http.server 8765 --bind 127.0.0.1   # at the root of the repository, for the two recordings of the site
node site.js rec dev $W; node site.js rec top $W   # tvz comes from out/scan-day-video
python3 score.py scan; python3 score.py gift; python3 score.py tree
./sheet.sh scan 3 14 23 33 40 50                 # look at some beats
JOBS=4 NXV_WORK=$W node rec.js all scan NEXORA-1-Naughty-or-Nice-en.mp4
```
