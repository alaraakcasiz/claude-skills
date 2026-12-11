# Script writing

## Length and pace
- The voice clone speaks at about 150 words/min, so 550–700 words gives 3:40–4:40. Stay under 5:00.
- Paragraphs become the natural cut points, so keep them short (2–4 sentences).

## Structure that worked (each Google Ads × Claude part)
1. **Search hook (0:00–0:15).** Say the searcher's problem in their words, including the title keywords. It must work standalone, for someone who has never seen the channel. Example: "If your Google Ads headlines look fine on paper but your campaign keeps bringing in people who never pay, the headlines themselves might be the problem."
2. **Credibility + promise (≈15 s).** "I've been running Google Ads for SaaS companies for years…" Then three things the viewer will get. These three become an overlay chip row.
3. **The example.** "Let's go back to NovaCRM, a made-up CRM for small businesses…" Show this as a split screen: avatar on the right, a typed panel on the left with a MADE-UP COMPANY stamp.
4. **Data:** exactly which report and which columns to export. This is a cutaway.
5. **The prompt:** read verbatim in quotes. The cutaway types it into a chat bubble, and the key phrase is highlighted when it's spoken.
6. **What Claude gets wrong and the human call.** This is the heart of every video: the trap, why AI misses it, and who decides.
7. **The second prompt or check,** if any.
8. **Takeaway line** ("Claude drafts, I select").
9. **End-of-session change-log prompt,** if it fits, then the outro: "every prompt is in the description", subscribe, and the next video.

## Voice
- First person, concrete, spoken. Use contractions and short sentences, and the occasional "Now here's where it gets interesting."
- No AI-sounding filler: "delve", "in today's fast-paced world", "unlock", "game-changer", "let's dive in", rhetorical triads everywhere, or em-dash chains.
- Numbers and Google limits must be right: headline max 30 characters, Quality Score 1–10, lost IS (rank/budget) names as Google writes them.
- Name Claude explicitly at least 3–4 times. "Claude" is in the title and the search cluster.

## Truthfulness checks before sending the script
- Every practice is either in her article or something she has told you in chat. If it isn't, ask.
- Every Google Ads menu path, report and column exists today. If unsure, check it on the web.
- Don't invent results or numbers for her real accounts. NovaCRM numbers are fine because they're made up and labeled.

## Segment planning (write it next to the script)
Mark each paragraph start as A (avatar) or I (cutaway, with a scene id e01…). Aim for:
- **No avatar shot longer than ~20 s** without a punch-in or overlay.
- **Cutaways for anything visual:** reports, prompts, AI output, lists.
- **The opening hook on the avatar** (face builds trust), and a cutaway within the first 10 s.
- **About 40–45% of runtime on the avatar.** This also saves HeyGen minutes.

segments.json is then a list of `[type, scene, first words]`, where the first words are copied exactly from the script:
```json
[["A", null, "If your Google Ads"], ["I", "e01", "And if you've asked"], ["A", null, "I've been running Google"]]
```

## Approval
Send the script and the segment plan in chat and wait for her approval before generating audio. TTS and avatar minutes cost credits, and she frequently corrects facts at this stage.
