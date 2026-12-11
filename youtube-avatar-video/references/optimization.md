# Optimization: titles, thumbnails, descriptions from data

## Title research (before writing, and when a video underperforms)
1. Search YouTube for the core phrase and its variants in her Chrome, then extract the top results:
```js
[...document.querySelectorAll('ytd-video-renderer')].slice(0,20).map((v,i)=>(i+1)+'. '+v.querySelector('#video-title').textContent.trim().slice(0,80)+' | '+(v.querySelector('ytd-channel-name #text')?.textContent.trim()||'')+' | '+(v.querySelector('#metadata-line')?.innerText.replace(/\n/g,' ')||'')).join('\n')
```
   Filter for her channel name (`/Ak.as|Alara/`) to see where she ranks. Scroll twice to load about 20 results.
2. For autocomplete demand, type a partial query ("claude google ads ") into the search box and read the suggestions:
```js
[...document.querySelectorAll('[role=option], .ytSuggestionComponentText')].map(e=>e.innerText.trim()).filter(Boolean).join(' | ')
```
3. Read the results:
   - Many videos with thousands of views, including recent ones from small channels, means real demand a newcomer can win.
   - Only big old channels (Ben Heath, Grow My Ads, Josiah Roche) with 10K–600K views means demand exists but it's locked.
   - Thin views everywhere means a niche. That's fine for one strong, specific video, but not for a whole series.
4. Title formula that fits her channel:
   - **Claude + Google Ads + intent word (audit / tutorial / prompt / skill)** first.
   - Then the specific job.
   - Then a hook in parentheses ("No API, No Code", "Don't Make This Mistake").
   - Keep it under about 70 characters so it isn't truncated.

Findings from Dec 2026, which may change:
- "claude google ads" is hot, with videos at 297K, 46K, 40K and 33K, and small channels getting 2–3K in weeks. Autocomplete: skill, connector, automation, campaign, tutorial, mcp, audit, api, agent.
- Most competitors are about *connecting* Claude through MCP, the API or Claude Code. Her angle is *no setup*: export reports and use the prompts. Nobody else owns that.
- "Claude skills for Google Ads" has strong demand, and she really has a Google Ads skill, so it's a strong next video.

## Analytics: where to look
Use YouTube Studio's Advanced mode through URL templates (channel `UCJilzEXPZbYlQ6Q-QG9z-5A`):
```
https://studio.youtube.com/channel/<CH>/analytics/tab-overview/period-default/explore?entity_type=CHANNEL&entity_id=<CH>&time_period=lifetime&explore_type=TABLE_AND_CHART&metrics_computation_type=DELTA&metric=VIDEO_THUMBNAIL_IMPRESSIONS&granularity=DAY&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS_VTR&t_metrics=EXTERNAL_VIEWS&t_metrics=AVERAGE_WATCH_TIME&t_metrics=AVERAGE_WATCH_PERCENTAGE&dimension=VIDEO&o_column=VIDEO_THUMBNAIL_IMPRESSIONS&o_direction=ANALYTICS_ORDER_DIRECTION_DESC
```
- Use `dimension=TRAFFIC_SOURCE_TYPE` for impressions by source (suggested, search, browse, Shorts feed).
- Add `&ddr_dimension=TRAFFIC_SOURCE_TYPE&ddr_value=YT_SEARCH` with `dimension=VIDEO` to get **search impressions per video**.
- `dimension=TRAFFIC_SOURCE_DETAIL` with the same filter gives search terms. These are often hidden below privacy thresholds on small channels.
- The page is rendered without plain text. Read the table with:
```js
const t=[...document.querySelectorAll('yta-explore-table-row, tr, .row')].map(r=>r.innerText.replace(/\s+/g,' ').trim()); const i=t.findIndex(x=>x.startsWith('Total')); t.slice(i,i+20).join('\n')
```
- Per-video overview: `studio.youtube.com/video/<id>/analytics/tab-reach_viewers/period-since_publish`. Read it with `get_page_text`. It shows "Content suggesting this video", which is where YouTube places the video.

## Diagnosis framework
| Symptom | Meaning | Fix |
|---|---|---|
| Few search impressions overall, but demand exists for the topic | Not ranking: wrong title phrasing or competing on locked head terms | Re-title to the winnable cluster; first 2 description lines and tags carry the phrase |
| Search impressions fine, search CTR low | Title/thumbnail not winning the click | New thumbnail (pattern in thumbnails.md), sharper hook in the title |
| CTR fine, average view duration < ~30% | Intro or pacing loses people | Shorter hook, cutaway in the first 10 s, more punch-ins; check where the retention graph drops |
| Mostly "suggested" next to unrelated videos | YouTube associates the channel with a different audience | Lean into that audience (Claude-first titles) or build topic clusters |
| No demand anywhere | Topic nobody searches | Keep it as a series filler; don't spend more on it |

Dec 2026 baseline, to compare against after changes:
- Channel lifetime: 2,179 impressions, 2.0% CTR, 0:40 average view duration.
- Search: 351 impressions in total, 207 of them from Shorts.
- Long videos got only 3–65 search impressions each, so almost nothing came from search.
- The multi-country video was the exception: 9.5% search CTR and #1 for its niche query.

## Rules for changing live videos
- Don't change the title of a video that ranks or has the best CTR; test its thumbnail with Test & Compare instead.
- Change title, thumbnail, first description lines and tags together for the videos that are invisible. One clean change makes before/after easy to read.
- Re-measure after 7–10 days with the same tables, and report before/after per video.
