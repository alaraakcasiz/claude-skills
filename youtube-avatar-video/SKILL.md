---
name: youtube-avatar-video
description: "End-to-end pipeline for Alara's English YouTube tutorial videos presented by her HeyGen AI avatar: turning an article or idea into a script, HeyGen voice + avatar, infographic cutaways and dynamic edit, thumbnails with Gemini Nano Banana, captions and upload package, publishing and scheduling in YouTube Studio, cutting Shorts, and optimizing titles/thumbnails/descriptions from YouTube Analytics. Use it whenever Alara wants a new video or Short for her channel ('yeni video yapalım', 'bu makaleden video çıkar', 'script yaz', 'HeyGen ile oluştur', 'short'lara böl', 'YouTube'a yükle/planla'), asks for a thumbnail, title, description or tags, or says her videos get few views and wants them optimized ('videolar izlenmiyor', 'YouTube SEO', 'kapakları düzelt'), even if she doesn't name the skill."
---

# YouTube avatar video studio

Alara runs an English YouTube channel, **Alara Akçasız | Digital Marketing**. The videos are presented by her HeyGen avatar with her cloned voice and are built from her own articles. This skill covers the whole loop: script, audio and avatar, edit, thumbnail, upload package, publishing, Shorts, and post-launch optimization.

Two things decide whether a video works:
- **It must sound like her and say only true things.** Every recommendation is something she actually does.
- **It must be findable.** Titles, thumbnails and descriptions are built around what people actually search for.

The editing scripts are tested. They reproduce the published videos frame for frame, so reuse them instead of rewriting them.

## Before anything: read the context

- `references/channel-context.md`: channel facts, the existing series, video IDs, avatar looks, and her standing rules. Read it first, every time.
- Do not use Higgsfield.

## The pipeline

Set up a task list with these stages; each stage has a reference file with the details.

1. **Choose the topic and the title first** (`references/optimization.md`, "Title research"). Search YouTube for the topic and read the autocomplete suggestions. Look at which videos win, and pick a title before writing. The title shapes the intro.
2. **Write the script** (`references/script-writing.md`). The target is English, 3:30–4:30 (about 550–700 words), conversational, with a standalone search-style intro. Plan avatar (A) and cutaway (I) segments as you write. Show her the script and wait for approval; she corrects facts often, and those corrections are gold.
3. **Narration and avatar** (`references/editing-pipeline.md` §1–3). Steps:
   - Generate HeyGen TTS with her voice and save the word timestamps.
   - Run `timeline.py`, then `build_avatar_audio.py`.
   - Render the avatar only over avatar_audio.wav, in the look she picks.
   - Run `measure_delay.py`.
4. **Cutaways and overlays** (§4–6). Steps:
   - Write one JS file per cutaway, using the scene kit in `assets/scenes`.
   - Write `overlays/items.json` (cards, pills, chips, split panel) and `edit.json` (punch-ins, pops, typing).
   - Check stills of the busiest moments before any full render.
5. **Assemble** with `assemble.py`, then make captions with `make_srt.py`. Watch a few stills of the final video (cuts, overlays, lip sync) before sending it.
6. **Thumbnail** (`references/thumbnails.md`). Make it with Gemini Nano Banana in her Chrome: one new chat per image, from a frame of the avatar. Download it, resize it to 1280×720, and composite official logos only if she provides the files.
7. **Upload package** (`assets/youtube_package_template.md`). It has title, description with chapters on separate lines, the prompts, series links, AI disclosure, tags, the Problems field and upload settings.
8. **Publish** in YouTube Studio through her Chrome (`references/publishing.md`). Ask before publishing or scheduling anything, then verify every field after saving. Chapters in particular have broken before.
9. **Shorts** (`references/publishing.md` "Shorts"). Use `shorts_build.py` to cut 1–2 Shorts per long video from strong, self-contained passages. Schedule one per day at 17:00 Lisbon.
10. **Measure and optimize** after 7–10 days (`references/optimization.md`). Work from the data: impressions by traffic source, search impressions per video, demand from competitor views, and our ranking. Change only what the data points at.

## Hard-won lessons (why things are the way they are)

- **Truth over completeness.** She doesn't split campaigns by language and has never pulled a language report; an earlier script said she did and had to be redone. Never describe a Google Ads feature or report that doesn't exist, and never add a practice she hasn't described. When the article is silent, ask.
- **Search intent decides the title.** Generic Google Ads topics (headlines, campaign structure, negative keywords) belong to big channels like Ben Heath and Grow My Ads; a new channel can't win them. The "claude google ads …" cluster has real demand, and autocomplete shows how people phrase it: *audit, tutorial, skill, mcp, automation*. Lead with **Claude + Google Ads + an intent word**. Her edge is "no API, no MCP, no code".
- **Chapters break silently.** YouTube only shows chapters when every timestamp is on its own line, starting at 0:00. Inserting text into Studio collapsed the lines in 4 of 6 descriptions, and a timestamp lost its digit (":44"). After saving, read the description back and check it.
- **Thumbnails win the click.** CTR around 2% with tiny text and a small face. The winning pattern: a big expressive face on the right, 1–3 huge words with an orange underline, and one Google Ads UI element on the left.
- **Don't touch what works.** The multi-country video had the best CTR (4.4%) and ranked #1 for its niche query, so its title stayed. New thumbnails for working videos go through Test & Compare, not a straight swap.
- **The avatar is only rendered where it appears.** Building avatar_audio.wav from the A segments roughly halves HeyGen minutes. The cut point between segments falls halfway through the pause between words, so no syllable is clipped.
- **Look before rendering.** Draw stills at the densest moments of each scene and overlay. Full renders cost minutes; a still costs seconds.

## Scripts (in `scripts/`, run from the video's project folder)

| Script | Does |
|---|---|
| `words.py [dir]` | word timestamps from HeyGen TTS JSON; prints sentence timings for planning |
| `timeline.py` | segments.json + speech_raw.txt → timeline.json (A/I segments with cut points) |
| `build_avatar_audio.py` | concatenates A segments → avatar_audio.wav, writes `a_off` per segment |
| `measure_delay.py avatar.mp4 avatar_audio.wav` | lip delay for edit.json |
| `make_scenes.py` | scenes/src/*.js → scenes/*.html with timing injected |
| `render.py scene.html out.mp4 [--stills t,..]` | renders a cutaway (or stills) |
| `render_ov.py <k> [--stills t,..]` | renders the transparent overlay for A segment k |
| `assemble.py avatar.mp4 final.mp4` | zooms, split screen, overlays, cutaways, SFX, final mix |
| `make_srt.py captions.srt` | English captions from word timestamps |
| `shorts_build.py <id>` | vertical Short from a long video (see publishing.md) |

They need ffmpeg, numpy, Pillow and Playwright with Chromium (`pip install playwright --break-system-packages && playwright install chromium` if missing).
