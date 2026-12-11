# Thumbnails (Gemini Nano Banana in Alara's Chrome)

## The pattern that wins in this niche
Studied from the top "claude google ads", "google ads negative keywords" and "google ads headlines" results:
- **A big expressive face, right half, chest-up and close to camera.** The expression matches the hook: shocked for mistakes, skeptical for "don't do X", thinking for questions, smiling and pointing for overviews.
- **1–3 huge words, bold black sans, top-left,** with a thick orange (#E26D5A) underline under the key word. Readable at phone size.
- **One Google Ads UI element on the left**, such as an Enable/Pause/Remove dropdown, a search-terms list with NEGATIVE tags, a budget bar chart, a 41% donut, or an ad preview with a crossed-out headline.
- A clean off-white background with a soft warm orange glow behind her.
- No small text and no paragraphs. The old thumbnails (white, small text, small face) got ~2% CTR.

## Generating
1. Open https://gemini.google.com in her Chrome. Use a **new chat for every thumbnail**: long chats returned "I seem to be encountering an error" and then hung for minutes.
2. Attach the face reference frame (`refs/videoN.jpg`, taken from avatar.mp4) to the hidden file input with `file_upload`. Find the input with `find` ("file-input"); refs are stable across new chats.
3. Prompt template (start with "Generate an image:" so it uses Nano Banana):
```
Generate an image: turn this photo into a YouTube thumbnail, 16:9 landscape. Keep this exact woman: same face, same hair, same [outfit]. Do not change her identity. She is on the right half, chest-up, close to camera, with a [expression]. Background: clean bright off-white with a soft warm orange glow behind her. Left half: [one UI card, described precisely with its exact text]. Above the card, huge bold black sans-serif text '[2-3 WORDS]' with a thick orange (#E26D5A) underline under '[KEY WORD]'. High contrast, crisp, professional YouTube style. No logos, no other text, no watermark.
```
4. Generation takes 1–3 minutes. Wait in 10 s steps and scroll down to see the result. If it errors, start a new chat rather than retrying in the same one.
5. Check the result:
   - the face looks like her;
   - the text is spelled exactly right;
   - there are no extra words;
   - nothing is cut off.
   A small stray mark is acceptable. A misspelling is not.
6. Download: hover the image, then **really click** "Download full size image" (find → scroll_to → left_click). A JavaScript `.click()` does not trigger the download. Files land in `~/Downloads/Gemini_Generated_Image_*.jpeg` (2720×1530).
7. Get the files: `device_request_folder_access` for ~/Downloads (read-only), `device_stage_files`, then resize:
   `Image.open(f).convert('RGB').resize((1280,720), Image.LANCZOS).save(out, quality=90)` (≈150 KB, well under YouTube's 2 MB).
8. Map each download back to its video by eye: make a contact sheet and look at it. File names are random.

## Logos
- She wants Claude and Google Ads logos on thumbnails. Never ask the image model to draw logos, because it distorts them.
- Composite the **official logo files she provides** as a small "Claude × Google Ads" badge, in the same corner on every thumbnail.
- Keep the badge clear of the face and the headline words. Bottom-right is covered by the YouTube duration stamp.

## Approval and A/B testing
- Show a preview sheet (all thumbnails with video names) and get approval before uploading.
- For a video that is already performing well, don't swap the thumbnail directly. Use Studio's Test & Compare (Thumbnail → A/B Testing), which needs channel verification (advanced features).
