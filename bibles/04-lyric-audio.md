# Lyric and Audio Bible — v0.9 (section map partly TBD)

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

## Lyrics
Owner's own, from the song file's `lyrics-eng` tag. Hook call/response: female line = wrapped image, male answer = bow pulled.

## Sound cues to sync picture to
Handclaps (ribbon snaps), record scratch after Hook 1 (freeze), silence 1 (candle out, black frame), slam (flash + wide), outro claps (thread nudges).
