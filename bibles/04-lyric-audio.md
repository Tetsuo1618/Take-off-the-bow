# Lyric and Audio Bible — v1.0 LOCKED (2026-12-01)

Source: owner's song, measured 2026-12-01 with `node engine/render.js analyze` and ffmpeg `silencedetect`. Full beat list: `film/beats.js`.

## Measured
| Item | Value |
|---|---|
| Duration | 232.32 s |
| Tempo | **87.6 BPM** (median beat 0.6850 s). Analyzer locks to the 8th-note grid at 175.2; the lyric sheet's "92" is not what the file plays. |
| Meter | 4/4 |
| First downbeat | 1.19 s |
| Bar length | ≈ 2.74 s |
| Silence 1 | 215.37 – 215.93 s (the bridge's held breath) |
| Slam (final hook in) | 215.93 s |
| End silence | 231.22 – 232.32 s |

## Energy sections (measured; labels are the analyzer's, not lyric sections)
| Start (s) | Energy | Likely lyric section |
|---|---|---|
| 0.00 | 0.66 | Intro sample + handclaps (inferred) |
| 9.31 | 0.89 | Verse 1 (inferred) |
| 28.24 | 0.85 | TBD |
| 45.87 | 0.92 | Hook 1 (inferred) |
| 55.33 | 0.89 | TBD |
| 93.30 | 0.89 | TBD |
| 98.76 | 0.84 | TBD |
| 104.18 | 0.88 | TBD |
| 128.67 | 0.82 | TBD |
| 136.88 | 0.75 | TBD |
| 146.40 | 0.75 | TBD |
| 171.39 | 0.89 | TBD |
| 198.98 | 0.69 | Bridge (inferred: drums drop) |
| 210.16 | 0.31 | Bridge whisper (inferred) |
| 215.93 | 0.91 | Final hook (measured slam) |
| 226.74 | 0.85 | Outro (inferred) |

**Open:** where Verse 2, Hook 2 and Verse 3 start, and word times for captions. These need a lyric timing pass (speech-to-text or owner's timestamps). Not invented here.

## Section map — measured 2026-12-01 (R-004)
Word times from an offline speech-to-text pass (Parakeet TDT 0.6B via sherpa-onnx) aligned to the owner's lyrics; 427 of 493 words matched directly, the rest interpolated. Full word list: `film/painter/lyrics.json`.

| Section | Start (s) | Notes |
|---|---|---|
| Intro sample "…the children gather 'round the table…" | 0.00 | sample repeats through ~30 s |
| Verse 1 | 31.88 | "Fourteen twenty-one…" |
| Hook 1 | 64.24 | sung once, then a tag |
| Tag "the ground… white, white, white… just sold you the ground" | 75.04 | not on the lyric sheet |
| Verse 2 | 85.96 | "Saint Nick was a bishop…" |
| Hook 2 | 113.72 | |
| Verse 3 | 126.80 | "Columbus got a day…" |
| Bridge | 154.08 | "Now I'm not here to ruin your dinner" |
| Held breath (true dropout) | 165.85 – 166.05 | candle goes out |
| Final hook slam | **166.08** | replaces the inferred 215.93 s |
| Outro | 192.00 | sample, female line 198.9, male line 208.8, sample ×2 to the end |

The 215.37–215.93 s silence is inside the outro, between the male line and the last samples.

## Lyrics
Owner's own, from the song file's `lyrics-eng` tag. Hook call/response: female line = wrapped image, male answer = bow pulled.

## Sound cues to sync picture to
Handclaps (ribbon snaps), record scratch after Hook 1 (freeze), silence 1 (candle out, black frame), slam (flash + wide), outro claps (thread nudges).
