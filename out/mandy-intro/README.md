# The opening of MANDY FILES: four trials (25/12/2026)

The owner asked for an opening for when a visitor goes from `nexorapons.app` to `/mandyfiles` ("uma tela escura com a silhueta da mandy e as letras aparecendo com um som de jazz"), with her very large on the screen, and for a demonstration of every idea. **None of them is on the site yet: he has to pick one.**

| File | Idea |
|---|---|
| `MANDY-FILES-Opening-1-The-Lamp.mp4` | the blinds open behind her, the name lights up letter by letter, she lifts the brim, the lamp finds her |
| `MANDY-FILES-Opening-2-The-Match.mp4` | a match lights her mouth, she blows it out, the smoke writes the name |
| `MANDY-FILES-Opening-3-The-Door.mp4` | her shadow crosses the glass of the office door, the name is painted on it, the door opens |
| `MANDY-FILES-Opening-4-Cut-Paper.mp4` | paper pieces thrown on the snaps of the band become her; the blinds turn and it is the real one |

All of them begin with the click in the menu of the real site (the panels go off, only her shadow under the spotlight is left) and end in the real office: the title flies to the place of the title of the page and she becomes the Mandy of the desk. 76 to the minute, the pieces i1 and i2 of the band of the page, the noises of the kit. The openings alone last 8 to 9.6 s.

- `stage.js` what they share (the light of the room is a shader, ready for the page) · `one.js` … `four.js` the ideas · `go.js`, `rec.js` the recorder · `noises.js`, `mix.py` the sound · `pages.js` the pictures of the site
- `faces.py`, `shots.js`, `shot.js`, `paper.py`: her two new shots, `open` and `match`, made with `out/mandy-kit` and `out/mandy-site` of the branch `claude/stoic-ramanujan-l9nbma` (the overcoat is built there with `wardrobe.py`). Half an hour of work, so the pictures are kept in `masters/`: `sh masters.sh unpack`.
- Again, without the kit: `NXV_WORK=… sh masters.sh unpack`, then `node rec.js one part 0/4` … `3/4` and `node rec.js one join` (the sound, `$NXV_WORK/one.wav`, needs the kit: `node noises.js one`, `python3 mix.py one`).
