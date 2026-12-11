# Editing pipeline (one folder per video)

```
videoN/
  narration.txt  speech_raw.txt  narration.wav      # §1
  segments.json  timeline.json                      # §2
  avatar_audio.wav  avatar.mp4                      # §3
  scenes/ (lib.js scene.js base.css src/e01.js …)   # §4
  out/e01.mp4 …                                     # rendered cutaways
  overlays/ (overlay.html items.json)  ov/00.mov …  # §5
  edit.json                                         # §6
  videoN_final.mp4  videoN_captions.srt  thumb.jpg  youtube_package.md
```
`S=<skill dir>/scripts`. Run every command from the video folder.

## 1. Narration (HeyGen TTS)
1. Put the approved script in `narration.txt`, as plain text with paragraphs.
2. Call the HeyGen TTS tool that returns timestamps (`create_speech_without_player`) with her cloned voice. Read the tool description for the parameters. Use `list_voices` if you need the voice id.
3. Save the full JSON result as `speech_raw.txt`. It holds `audio_url`, `duration` and `original_characters`/`original_words`.
4. Download the audio to `narration.wav`. If the shell can't reach the URL, fetch it through her browser.
5. Run `python3 $S/words.py` to see the sentence timings. Listen for mispronounced brand names such as NovaCRM or "Ads". If one is wrong, respell it in the TTS input only and regenerate.

## 2. Timeline
Write `segments.json` (see script-writing.md), then run `python3 $S/timeline.py`. It prints each segment's start and length and the avatar share. A "not found" error means the first words don't match the narration exactly.

## 3. Avatar (only the A segments)
1. `python3 $S/build_avatar_audio.py` writes `avatar_audio.wav` and stores `a_off` per A segment in timeline.json.
2. Upload avatar_audio.wav to HeyGen as an asset: `create_asset_upload_batch` → upload → `complete_asset_batch`.
3. Call `create_video_from_avatar` with the chosen look and that audio asset, at 1920×1080. The look must have a clean background, with the face upper-centre.
4. Poll `get_video` until it's done, then download the video to `avatar.mp4`.
5. `python3 $S/measure_delay.py avatar.mp4 avatar_audio.wav` gives the delay (typically 0.00–0.03 s). Put it in edit.json as `avatar_delay`.

If the A/I split changes later, the avatar must be regenerated. That's why the script and the segment plan are approved first.

## 4. Cutaway scenes (infographics)
- Copy `assets/scenes/{lib.js,scene.js,base.css}` into `scenes/`. Write one `scenes/src/eNN.js` per I segment.
- See `assets/scenes/example_prompt_scene.js` (a chat bubble typing a prompt, with highlights timed to speech) and `example_data_scene.js`.
- A scene file has three parts:
  - `/*CSS … */` and `/*HTML … */` blocks.
  - `window.SCENE = { dur, build?(), tick(t, D) }`, where `t` is scene-local seconds.
  - `R(abs)`, which converts an absolute narration time from `words.py` to scene time, so a highlight lands on the spoken word.
- Helpers in lib.js:
  - `show(el,t,at)` fades and rises an element in.
  - `popEl` pops an element in with scale.
  - `typeInto(el,text,t,at,cps)` types text with a caret.
  - `stampEl` slams a rotated stamp onto the frame.
  - `setActive` adds the orange ring.
- CSS classes in base.css: `.card`, `.chip(.accent|.dark)`, `.claude` (the Claude label), `.tag`, `.kw`, `.bub.me/.ai` (chat bubbles), `.num`, `.stampx`, `.lab`, `.ttl`.
- Style:
  - White background, ink lines, one orange accent.
  - Big type: 36–60 px for content, labels 26 px.
  - Every scene shows the Claude chip when Claude is involved.
  - No people or figures.
- Build and check:
  - `python3 $S/make_scenes.py`
  - `python3 $S/render.py scenes/e03.html out/e03.mp4 --stills 2,10,20` — look at the stills.
  - Full render: `python3 $S/render.py scenes/e03.html out/e03.mp4`.
  - The scene length comes from the timeline, so never pass a duration by hand.

## 5. Overlays on avatar shots
Copy `assets/overlays/overlay.html` into `overlays/` and write `overlays/items.json`. Times are absolute narration seconds; see `assets/overlays/example_items.json`.
- `pill`: a centred lower caption (`html`, `<em>` = orange). Add `"big":true` for punchlines.
- `card`: a left-side card with `title` and timed `lines` (and an optional `chip` such as "Claude").
- `chips`: a row of chips (e.g. "In this video" → three promises).
- `split`: the left half white panel for the example-company intro. Its `lines` are typed (`"type":true`) or appear (`cls`: `lab`, `name`, `stamp`). Its A segment index goes in edit.json `split`.

Render each A segment: `python3 $S/render_ov.py <k>`. Check first with `--stills t1,t2`. An overlay must never cover the mouth: pills sit at the bottom and cards on the left.

## 6. Assembly
Write `edit.json`:
- `avatar_delay`: the value from §3.
- `split`: list of A segment indexes shown as split screen.
- `punch`: `[time, +0.10…0.14, 0.3]` to push in on a key phrase, then `[time, -same, 0.04]` to jump back out a few seconds later. Use roughly one push per 6–10 s of avatar time. Put them on stressed words, not mid-word.
- `pops`: extra pop sounds at element appearances inside cutaways. Overlay items add their own pops.
- `typing`: `[start, end]` ranges where a cutaway types a prompt.

Run `python3 $S/assemble.py avatar.mp4 videoN_final.mp4`, which takes about 2 minutes for a 4-minute video. Then check stills around several cuts: `ffmpeg -ss T -i final.mp4 -frames:v 1 x.jpg`. Look for lip sync, overlays, and no black or frozen frames.

## 7. Captions
`python3 $S/make_srt.py videoN_captions.srt`. Upload it in Studio: Subtitles → English → Upload file → With timing.

## 8. Thumbnail
See thumbnails.md. To get a face reference frame: `ffmpeg -ss 30 -i avatar.mp4 -frames:v 1 refs/videoN.jpg`. Pick a frame with open eyes and a neutral mouth.
