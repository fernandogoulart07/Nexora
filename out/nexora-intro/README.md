# The opening of nexorapons.app: four demonstrations (25/12/2026)

The owner asked for ideas for "uma intro bem bonita para o Nexora (com a identidade do site)" and then for a film of each one, to choose: "Você vai me dar vídeos demonstrativo de todas e vou escolher a melhor". **He chose the second one, the spotlight (26/12/2026)**, and asked for more versions of it, much better made: those are the ones on the site, made in `../nexora-opening/`. The films of this folder are not on the site.

| File | Idea |
|---|---|
| `NEXORA-Intro-1-The-Sieve.mp4` | the name breaks into 1,873 wallets, the radar passes three times, 164 stay, write the name and fly to their own places on the map |
| `NEXORA-Intro-2-The-Spotlight.mp4` | the lights go out, one lamp finds Mandy against the light, the name strikes behind her, she is lit and hands us the page |
| `NEXORA-Intro-3-Follow-the-Money.mp4` | one light runs from wallet to wallet, the camera flies low behind it; from above, its way is the name |
| `NEXORA-Intro-4-Inside-the-O.mp4` | the O swells into a drop of glass with the site inside, and the camera goes through it |

**Second versions of 2 and 3 (26/12/2026).** The owner: "A intro 2 e 3 estão boas mas parecem estar cruas, aprimore ao máximo elas e eu vejo". Same idea, same times, everything redrawn:

| File | What is new |
|---|---|
| `NEXORA-Intro-2-The-Spotlight-v2.mp4` (`spot.js`) | the lamp starts right behind her head, like an eclipse; the letters are a steel sign with the tube inside, each pair catches with an arc, sparks fall and bounce; seven lamps on a truss; smoke, a wet floor that mirrors all of it; light falls on her folds (`normals.py`) and she opens her eyes when it arrives |
| `NEXORA-Intro-3-Follow-the-Money-v2.mp4` (`money.js`) | the light leaves the letters, falls on a floor of black glass and its wave wakes a city of wallets up to the horizon; the light is gold (the money), writes a groove of light behind it, each wallet it wakes shows its real address, place and score, and from above the name is a constellation of wallets that the gold lights letter by letter |

All begin on the start screen of the site (BETA 1.1, CLICK TO START, the click) and end on the real page: every bubble lands where the map has it, the name goes to the logo, and the panels come in one by one.

- 1920×1080, 60 frames a second, in English, no voice. 1873, 164, 150 and 14 are the numbers of the panel NEXORA RADAR on 25/12/2026; the addresses of film 3 are of the map.
- The pictures of the site were taken from nexorapons.app on 25/12/2026 (`plates.js`). Mandy is the one of the site: `assets/mandy/idle-full` and the still of MANDY : OFF.
- Everything is drawn by one WebGL page (`gl.js`: glass bubbles, letters, lines, focus, motion blur, bloom) as a function of the time, so the same code can run live on the site. Only film 2 needs pictures of Mandy, which the site already has. The second versions ask much more of the video card: on the site they would be a film (like the opening of MANDY FILES) that hands over to the real page.
- Sound: the effects of the site, plus glass, air and lamps made in `mix.py` in the key of NEXORA FM, which starts when the page is there. −15 LUFS.

## Again

`export NXV_WORK=…` (a work folder), then:

1. `node plates.js`; `python3 still.py`; `mkdir -p $NXV_WORK/idle && ffmpeg -t 4.6 -i ../../assets/mandy/idle-full.*.avc.mp4 -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -q:v 2 $NXV_WORK/idle/%03d.jpg`
2. `node rec.js one preview 2.5,4.3` → single pictures in `$NXV_WORK/prev`; `sh sheet.sh one 2` puts them side by side.
3. `sh run.sh one` (also `two`, `three`, `four`, and the second versions `spot` and `money`; `python3 normals.py` first for `spot`; `sh shot.sh spot 1.9 4.45` = quick pictures side by side): the film in 12 pieces, four at the same time.
4. The sound: `node times.js`; `render_sfx.js` and `render_station.js` of `../update-video` (→ `$NXV_WORK/sfx/*.f32` and `$NXV_WORK/fm.f32`: `node ../update-video/render_station.js "NEXORA FM" 14 $NXV_WORK/fm.f32 13.5`); `python3 mix.py one`.
5. `node rec.js one join`.
