# Take the Bow Off — Production Plan

**Slug:** `take-the-bow-off` · **Status:** G0 open (brief + safety) · **Plan rev:** R-000

## 1. What we are making

A full-length animated music video for **"Take the Bow Off"** by echosreflection (3:52, 92 BPM, hip-hop with female/male call-and-response hook).
The look is the **new style** from the reference clip `NEW STYLE TO IMPLAMENT.mp4`: a hand-painted storybook, gouache and watercolour on cream paper, soft painted skies, one saturated **red thread** running through every shot, and handwritten lyric captions.

Every frame is drawn in code and the song is the owner's own track, beat-analysed. That means **no paid generation at all**: the pipeline's "one paid asset at a time" rule costs $0 here.

## 2. The concept in one line

**Every holiday is a gift-wrapped postcard tied with a red bow. Each time the hook lands, the bow is pulled and the painting underneath shows who paid for it.**

The reference's red thread becomes our **red ribbon**. It is tied as a bow in the "postcard" version of each scene and pulled loose to reveal the history. At the end it is just a thread again, like the reference's closing card.

## 3. Scene outline (times are `TBD` until G1 measures the audio)

| Scene | Section | Picture | Sync gimmick |
|---|---|---|---|
| S01 | Intro sample "…the children gather 'round the table…" | Cream paper. Handwritten title "Take the Bow Off". A red ribbon draws itself into a bow on a wrapped holiday-table postcard. | Handclaps lock in = bow pulls tight on each clap |
| S02 | Verse 1 (Thanksgiving) | The feast postcard peels away to the river and cornfields of 1621. A treaty held in a hand (hands only). The ribbon becomes a burning **fuse** ("peace on a timer"). A ledger page bleeds red. A quill signs an 1863 proclamation (hand and paper only). | Ink stamp on each kick; page turn on each 4-bar line |
| S03 | Hook 1 | Four call/response pairs. **Female line** = the pretty wrapped image. **Male answer** = ribbon yanked, the image tears to its cost (cash in hand, debt on the land, the plate passed, the ground sold). | Male punch-in = paper rip + cut; "Scratch" = record-scratch freeze |
| S04 | Verse 2 (Christmas, Tooth Fairy) | A generic bishop giving coins → a ship crossing → pipe and sleigh → the red suit becomes a blank billboard (no logos) → a mouse and a quarter on a plate → a conveyor of teeth turning into coins. | Coins drop on snare |
| S05 | Hook 2 | Same four pairs, bigger: every reveal now shows the ribbon wrapping the whole town. | Same as S03, faster cuts |
| S06 | Verse 3 (double-time) | **Palimpsest montage**, one shot per bar: each holiday page is scraped to show the older one beneath (renamed day sign, Samhain veil → candy wrapper, lace over an older rite, a bunny over a spring rite). | Scrape stroke on each bar line |
| S07 | Bridge (kick + snare, whisper) | A dinner table at dusk, one empty chair, a candle. "Who got fed" = the camera finds the empty plate. Ends on **one bar of true silence**: the candle goes out, held blank frame. | Silence bar = black frame, verified both sides |
| S08 | Final hook (beat slams back) | The full ribbon unwinds across a painted map of the land. Last lines: a hand **writes the story down** in the handwriting font. | Slam = flash + wide cut |
| S09 | Outro (handclaps, crackle, piano, hum) | Back to the cream paper. The ribbon lies loose as a single thread, echoing the reference's end card. Fade on the last piano note. | Each handclap nudges the thread |

## 4. Style targets (go into `bibles/02-style.md` at G1)

| Token | Value |
|---|---|
| Paper | cream `#EDE6D6`, visible grain |
| Sky / land | sage `#9DAE8F`, slate blue `#3E4C66`, ochre `#C9A35B`, umber `#5B4632` |
| Night | ink blue `#26324A` |
| Accent (the only saturated colour) | ribbon red `#C2262E` |
| Engine look | `STYLE = 'watercolor'` with paper grain; boiled lines kept subtle |
| Captions | handwritten script, bottom-centre, cream on dark / umber on light, typed on per word like the reference |
| Camera | slow push-ins and pans in verses; hard cuts only on hook punch-ins and the slam |
| Negative | no logos, no brand marks, no faces of real historical people, no living artist's name as a style token, no caricature |

## 5. Who builds it (animator-brain roster, token budget)

| Gate | Role (tier) | Job | Budget (tool calls) |
|---|---|---|---|
| G1 | Measurer (haiku) | `render.js analyze` the song → `beats.js`, bar grid, section start/end times into `bibles/04-lyric-audio.md` | 20 |
| G1 | Builder (sonnet) | Write bibles 01-05 from this plan; scaffold the film with `--from lyric-video` | 40 |
| G2-G3 | Shot Lister (sonnet) | Shots on bar lines covering 0:00-3:52 with no gaps; fill `timeline.md` | 30 |
| G4 | Prompt Writer (haiku) | One draw-spec per shot (subject, LOC, camera, motion, style tokens verbatim) | 25 per scene |
| G5 | Builder → Critic | Three pilots (close-up, wide, motion) as stills, Critic reviews read-only | 40 + 30 |
| G6 | Builder | One scene at a time, stills per change, owner reviews | 40 per scene |
| G7 | Critic | `render.js verify` + contact sheet, sync checklist | 30 |
| G8 | QA (haiku) | Rights recheck, runtime = song runtime, no `TBD` left | 20 |

Token rules: the Director never reads scene code; agents get exact paths; warm agents get follow-ups instead of new spawns; anything that writes is serialised.

## 6. Deliverables

- `out/take-the-bow-off.mp4`, 1920×1080, 30 fps, H.264 + AAC, full 3:52
- Soft subtitle track (`.srt`) from the owner's lyrics
- Poster thumbnails
- Optional later: a 9:16 hook cut for Reels/Shorts (re-staged, not cropped)

## 7. Open questions for the owner

1. **Format and runtime:** full song in 16:9 (recommended), or a shorter vertical cut? (asked in the project thread)
2. **Suno plan:** was the song made on a paid Suno plan? A free-plan song cannot be used commercially. Needed to close the rights item.
3. **Deadline:** any date this must be live by?
