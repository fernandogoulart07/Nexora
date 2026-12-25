# The band of the site

25/12/2026, the owner: "a musica do site tambem eu queria colcoar essa do video que é mais completa e menos repetitiva".

*The Office at Night*, an original song in D minor, 76 to the minute, for the band of the films (`../mandy-kit/band.py`: free recordings, CC0, of real instruments; the room is `../mandy-kit/stage.py`).
It is written in 17 pieces of eight bars that can follow each other in many orders. The page chooses the order: seven minutes before a piece comes back, and then the order is another one.

| Piece | What it is |
|---|---|
| i1, i2 | ways in: the bass alone with the piano; bassoon, clarinet and two fingers that snap |
| a1–a4 | the tune: muted trumpet, tenor sax, both, clarinet |
| b1, b2 | the bridge: sax with strings; clarinet and trumpet in turns |
| s1 s2, t1, v1, p1 p2, c1, d1 | choruses: sax, trumpet, vibraphone, piano, clarinet, double bass |
| k1 | the dark middle: cellos over one bass note, and the five low notes of the Boss in the horn |

- Listen / change: `suite.py` (the notes are written there, `note/beats`), then `NXV_WORK=… NXV_BAND=… python3 suite.py [piece …]` and `python3 suite.py encode` → `assets/band/`, `data/band.json`.
- On the site: `scripts/band.js` (`scripts/band.py`, key `banda`): the music of MANDY FILES and the station JAZZ LOUNGE. The instruments live outside the repository (`NXV_BAND`).
