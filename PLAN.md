## STRATEGY CHANGE (26 Dec 2026)
- Goal: paid bookings, not views. Target 15 bookings in 4 weeks.
- Instagram: 2 reels/day at 10:41 and 19:41 IST. Real footage (r/real/) goes first.
- Every caption carries: First booking ₹200 off with FIRST200. Refer a friend: their next booking ₹200 off.
- Main channels: WhatsApp/Telegram groups, OLX, Google Business Profile, posters. Kit: ConsoleCrate outreach kit (Claude doc).
- New reels are made weekly (Mondays), not nightly.

# ConsoleCrate Instagram plan (owner: Aryeman, set 23 Dec 2026)

## Volume
8 reels a day, one per slot. Never two in the same slot. Never repost a reel already on the page.

## Daily slots (IST) and what each slot posts
| Slot | Time | Theme |
|---|---|---|
| 1 | 8:11 am | Hook / meme to start the day |
| 2 | 10:11 am | Value: rent vs buy, price per hour |
| 3 | 12:11 pm | GTA VI / Vice City vibe |
| 4 | 2:11 pm | Relatable student life |
| 5 | 4:11 pm | Interactive: this-or-that, would you rather, comment game |
| 6 | 6:11 pm | How it works / what's included / delivery areas |
| 7 | 8:11 pm | Weekend & night plans (prime time) |
| 8 | 10:11 pm | Late-night gamer energy |
Data (1–23 Dec): best-liked reels went up 8–11:30 am and 6:30–10:30 pm IST. Late-night (1–3 am) posts did worst.
Dec totals so far: reach 118, views 163, profile visits 5, 11 followers.

## Call budget (free mcp.ai plan: 30 Instagram calls per day, resets 8:30 am IST)
- Posting run: exactly 2 calls (create container + publish). Track what is posted in r/posted.log (push it), NOT by listing media.
- Only the 8:11 am run may spend 1 extra call (list last 15 media) to reconcile r/posted.log.
- Replies: one run a day (9:41 pm), at most 8 calls.
- Nightly content task: 0 Instagram calls (use r/posted.log to count the queue).
- If any call returns tier_daily_limit_reached, stop immediately; do not retry.

## Content rules
- Every reel MUST have music (royalty-free, Pixabay licence; files in Desktop\ConsoleCrate\07_Music). Check mean volume > -40 dB before posting.
- Only post a reel file that was pushed to the repo at least 2 hours earlier (website needs time to update).
- On-screen text: no emoji. Captions: 4–5 lines, hook first line, end with DM "PS5", exactly 5 hashtags.
- Facts: from ₹899/day, week ₹3,499, delivery + setup + pickup included, 1 controller, games on request, Bhubaneswar.
- Never: rate chart, monthly/15-day rates, extra controllers/party pack, years or version numbers (GTA VI / GTA V ok).

## No repeated clips (owner rule, 23 Dec)
- Every new reel uses clips that are NOT in r/used_clips.txt. After building reels, append every clip file you used to r/used_clips.txt and commit it.
- So the nightly task downloads fresh clips EVERY night: about 3 new clips per reel (16 reels = ~40-50 new Pixabay clips). Use many different search terms
  (gaming setup, friends playing video games, controller hands, neon room, popcorn snacks, night city traffic, sunset beach palm, couch living room tv,
  party friends, college students, pizza delivery, scooter ride, celebrate win, arcade, retro synthwave, etc.). Name files CC_CLIP_<topic>_<pixabay id>.mp4.
- Songs may repeat across days, but never use the same song in two reels posted on the same day.
- Strategy and targets: see ConsoleCrate_GTM_Strategy.docx in the owner's Desktop\ConsoleCrate folder.

## Content supply
- r/queue.md lists ready reels. When fewer than 16 unposted reels remain, the nightly content task downloads new royalty-free
  clips + music on the owner's laptop (built-in browser, Pixabay), builds 8–16 new reels with tools/make_reels.py,
  appends captions to r/queue.md and pushes.
