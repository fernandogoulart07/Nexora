# Vídeos promocionais NEXORA × BasedBot / Altcoinist

Two 1920×1080, 30 fps cinematic videos (about 36 s each). The simulation shows:

1. Someone finds a token on NEXORA.
2. They tap **TRADE**, then **Trade on BasedBot** or **Trade on Altcoinist**.
3. They land on the token inside the Telegram bot and buy in one tap.

At the end, Mandy appears with the NEXORA × bot lockup and a voice line in English (voice: Brittney).

Labelled on screen "ILLUSTRATIVE SIMULATION": the bot screen is a stylized mock-up, not a capture of the real bot.

## Pipeline

| Arquivo | O que faz |
|---|---|
| `cap.js` | Captures the site (test link served locally on port 8123) in English into `cap/*.png` plus `cap/info.json` |
| `mandy_frames.py POSE` | Extracts Mandy's frames (stacked-alpha video from `data/mandy_loops.json`) as RGBA PNGs into `mandy/<pose>-full/`, using the same grade as the site's shader. Poses used: `wave`, `point`, `idle` |
| `audio/vo_*.mp3` | Voice from ElevenLabs:<br>• voice `kPzsL2i3teMYv0FxEYQ6` (Brittney), model `eleven_multilingual_v2`<br>• stability .45, similarity .8, style .15, speaker boost<br>• endpoint `with-timestamps`, whose output gives `.align.json` / `.words.json`<br>• checked by transcribing with `scribe_v1`. Spelling "BasedBot" together, otherwise it is heard as "Base Bot" |
| `timeline.py` | Single timeline, used by the scene and the audio. Writes `tl_<bot>.json` |
| `promo.html` | The scene. `R(t)` is deterministic: the same `t` always gives the same frame |
| `render.js <bot> preview t1,t2` | Single frames into `prev/` |
| `render.js <bot> video out.mp4` | Every frame, sent to ffmpeg (libx264 CRF 17) |
| `audio.py <bot>` | Original music synthesized in numpy (96 BPM, Am–F–C–G) plus effects at the timeline's events, voice ducking, and loudnorm −15 LUFS. Output: `audio/mix_<bot>.wav` |
| `sheet.py` | Contact sheet of the previews |

## Como gerar de novo

The promo folder has to be served on port 8150. Fonts and logos are relative paths.

```bash
python3 timeline.py
```

```bash
python3 mandy_frames.py wave && python3 mandy_frames.py point && python3 mandy_frames.py idle
```

```bash
node render.js basedbot video out/v_basedbot.mp4
```

```bash
python3 audio.py basedbot
```

```bash
ffmpeg -i out/v_basedbot.mp4 -i audio/mix_basedbot.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/NEXORA_x_basedbot.mp4
```

For Altcoinist, repeat with `altcoinist`. Generated files (`cap/`, `mandy/`, `prev/`, `out/`, `audio/mix_*`, `audio/raw_*`) are not committed.
