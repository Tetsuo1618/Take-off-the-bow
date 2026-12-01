# film/painter — the "Take the Bow Off" renderer

Every frame is painted in code with Python + cairo in a gouache-on-paper style (bible 02).

| File | Job |
|---|---|
| `paint.py` | brush kit: textured fills, ink lines, paper grain, rough border |
| `props.py` | ribbon, bow, gift, The Hand, people, table, candle, landscape, objects |
| `scenes.py` | the 34 shots, timed from `lyrics.json` and `beats.json` |
| `captions.py` | handwritten lyric captions typed on per word |
| `render.py` | stills, contact sheet, parallel video render, mux |
| `tools/` | how `lyrics.json` was made: `lines.py` (lyric order), `asr.py` (speech-to-text), `wordalign.py` (alignment) |

```bash
pip install pycairo numpy scipy pillow
# put the song at film/assets/song.mp3
python3 render.py stills 64.3 166.1     # check moments
python3 render.py sheet 0 232 45        # contact sheet -> film/out/sheet.png
python3 render.py video --workers 4     # -> film/out/video.mp4
python3 render.py mux                   # -> film/out/take-the-bow-off.mp4
```

The JS engine in `film/engine` (animation-studio scaffold from G1) is kept for reference; this film is rendered by `film/painter`.
