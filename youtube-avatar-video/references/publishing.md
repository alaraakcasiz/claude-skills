# Publishing in YouTube Studio (through Alara's Chrome)

Publishing, scheduling and changing live titles, thumbnails or descriptions are public actions. **Get her explicit OK for the exact set of changes first**, then do them and verify every field.

## Getting files into the browser
- `file_upload` takes files from the workspace and has a **3.8 MB limit per file**.
  - Thumbnails (~150 KB JPG) are fine.
  - Long videos are too big. Ask her to drag the final MP4 into the upload dialog herself, or place it on her computer via the device bridge so she can pick it.
  - Shorts were compressed to fit; see below.

## New upload: dialog flow and selectors
- Title and description boxes: `ytcp-uploads-dialog #textbox` (index 0 = title, 1 = description).
- Radio buttons:
  - `tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]`
  - `[name=VIDEO_HAS_ALTERED_CONTENT_YES]`: always yes, because of the avatar and voice clone.
  - `[name=VIDEO_PAID_PRODUCT_PLACEMENT_NO]`
- "Show more": `#toggle-button`. Tags input: `ytcp-free-text-chip-bar input`. Type comma-separated tags ending with a comma, and they become chips.
- Navigation: `#next-button` ×3, then `#done-button` / Publish / Schedule. Expand the schedule section with `#second-container-expand-button`.
- Scheduling:
  - Click the date field, then the day in the calendar. Typing into the date input failed.
  - Then set the time field (e.g. 17:00).
  - Check the time zone is Lisbon / GMT+0.
- **Never press Escape** inside the upload dialog. It closes the dialog, though the draft is saved; reopen it via "Edit draft".
- After the upload, add the video to the playlist, upload captions (SRT), and set the end screen: previous/next part plus subscribe.

## Editing an existing video (`studio.youtube.com/video/<id>/edit`)
Title and description, in page JS:
```js
const tbs=document.querySelectorAll('#textbox');            // [0] title, [1] description
const set=(el,v)=>{el.focus();document.execCommand('selectAll');document.execCommand('insertText',false,v);};
set(tbs[0], TITLE); set(tbs[1], DESCRIPTION);                // DESCRIPTION as a JS template literal with real newlines
```
Tags:
```js
document.querySelector('#toggle-button').click();            // Show more
// remove old chips one by one
for(;;){const ch=document.querySelector('ytcp-free-text-chip-bar ytcp-chip'); if(!ch)break; ch.querySelector('#delete-icon').click(); await new Promise(r=>setTimeout(r,150));}
document.querySelector('ytcp-free-text-chip-bar input').focus();   // then type "tag one, tag two, …," with the computer tool
```
Thumbnail and save:
- Thumbnail: find the hidden thumbnail `file-input`, then `file_upload` the 1280×720 JPG.
- Save: the "Save" button (top right). A "Changes saved" toast confirms it.
- Afterwards, check the content list (`/channel/<id>/videos/upload`) to confirm the new titles and thumbnails.

### Verify the description after saving: chapters break silently
Read it back:
```js
JSON.stringify(document.querySelectorAll('#textbox')[1].innerText.slice(0,1200))
```
- Chapters need `0:00` first, each timestamp on its **own line**, at least 3 of them, and each at least 10 s long.
- In 4 of 6 videos the lines had collapsed into one ("Chapters 0:00 … 0:38 …"), and one timestamp had lost a digit (":44").
- When that happens, rewrite the whole description from youtube_package.md as a template literal with real newlines.

A red border around the description box is normal while it's focused and doesn't mean an error.

## Description template rules
See assets/youtube_package_template.md. Key points:
- **The first 2 lines carry the search phrase** ("Claude Google Ads audit…") and state the promise. They show in search and above the fold.
- Chapters, then what to export, then the prompts verbatim, then series links (real youtu.be URLs, never "[link]").
- Then the Medium playbook link, the "Next video" line with its link, and the AI-avatar disclosure note.
- End with #googleads #claudeai #ppc.
- External links like Medium are only clickable after channel verification. YouTube links always are.

## Shorts
- Pick 1–2 self-contained passages per long video: a mistake, a rule or a checklist, 20–55 s.
- List the narration ranges in `spec.json`. A Short can stitch several ranges; cuts land on word boundaries.
- Steps:
  1. Copy `assets/shorts/overlay.html` into a `shorts/` folder.
  2. Write `spec.json` (see `assets/shorts/example_spec.json`; add `"delay"` with the video's avatar_delay).
  3. Run `SHORTS_ROOT=.. python3 $S/shorts_build.py s1`. Check `--stills` first.
- Layout:
  - 1080×1920.
  - A centred 1080×1080 square: the avatar is cropped with alternating framing, and cutaways get a "follow camera" that keeps every on-screen element in frame.
  - The title on top, and word-by-word karaoke captions below.
  - A Subscribe CTA in the last 2 s.
- Compress to ≤3.5 MB so `file_upload` can take it: HEVC 2-pass at a bitrate of `min(3000k, (3.3 MB·8/duration) − 80k)`, `-tag:v hvc1`, AAC 80k, `+faststart`.
- Shorts titles:
  - Short and keyword-led, e.g. "Pause a Google Ads keyword with zero conversions?".
  - Description: one line plus a link to the long video.
  - Tags: as for the long video.
- Schedule one per day at 17:00 Lisbon.
- The "Related video" link on a Short needs channel verification.
