# captions.py - handwritten lyric captions that type on letter by letter at the measured word times.
# Hook call/response pairs share one caption row: the female "pretty" half in cream,
# the male answer in ribbon red, so the eye reads the pull of the bow.
import json, os, math
import cairo
from paint import P, W, H, clamp, mix

HERE = os.path.dirname(os.path.abspath(__file__))
LYR = json.load(open(os.path.join(HERE, 'lyrics.json')))
FONT = 'Caveat'
SIZE = 62
Y = H - 74

def _groups():
    groups = []
    i = 0
    while i < len(LYR):
        l = LYR[i]
        parts = [l]
        # pair a female line with the male answer that follows it (hooks)
        if l['who'] == 'F' and i + 1 < len(LYR) and LYR[i + 1]['who'] == 'M' and LYR[i + 1]['sec'] in ('hook1', 'hook2', 'final', 'tag'):
            parts.append(LYR[i + 1]); i += 1
        groups.append(parts)
        i += 1
    out = []
    for gi, parts in enumerate(groups):
        words = []
        for p in parts:
            for w in p['words']:
                words.append({'w': w['w'], 't': w['t'], 'male': p['who'] == 'M' and len(parts) > 1})
        start = words[0]['t'] - 0.05
        out.append({'words': words, 't0': start, 'sec': parts[0]['sec']})
    for gi, g in enumerate(out):
        nxt = out[gi + 1]['t0'] if gi + 1 < len(out) else 1e9
        last = g['words'][-1]['t']
        g['t1'] = min(nxt - 0.08, last + 2.6)
    return out

GROUPS = _groups()

def draw(ctx, t, dark=None):
    """dark: True -> cream text (default for most frames); False -> umber text on light frames."""
    for g in GROUPS:
        if g['t0'] <= t < g['t1'] + 0.35:
            _draw_group(ctx, g, t, dark)

def _draw_group(ctx, g, t, dark):
    fade = 1 - clamp((t - g['t1']) / 0.35)
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(SIZE)
    words = g['words']
    texts = [w['w'] for w in words]
    full = ' '.join(texts)
    ext = ctx.text_extents(full)
    scale = min(1.0, (W - 220) / max(1, ext.x_advance))
    ctx.set_font_size(SIZE * scale)
    ext = ctx.text_extents(full)
    x = W / 2 - ext.x_advance / 2
    space = ctx.text_extents('a a').x_advance - ctx.text_extents('aa').x_advance
    base = P['cream'] if dark is not False else P['umber']
    male_c = mix(P['ribbon'], P['cream'], 0.25) if dark is not False else P['ribbon']
    for i, w in enumerate(words):
        nxt = words[i + 1]['t'] if i + 1 < len(words) else w['t'] + 0.5
        dur = clamp(nxt - w['t'], 0.08, 0.4)
        k = clamp((t - w['t']) / dur)
        txt = w['w']
        n = int(math.ceil(len(txt) * k)) if k > 0 else 0
        shown = txt[:n]
        if shown:
            col = male_c if w['male'] else base
            # soft shadow for legibility on painted backgrounds
            for dx, dy, a in ((2, 3, 0.35), (0, 0, 0.0)):
                pass
            ctx.move_to(x + 2, Y + 3)
            ctx.text_path(shown)
            sh = (0.1, 0.07, 0.05) if dark is not False else (0.96, 0.93, 0.86)
            ctx.set_source_rgba(sh[0], sh[1], sh[2], 0.45 * fade)
            ctx.fill()
            ctx.move_to(x, Y)
            ctx.text_path(shown)
            ctx.set_source_rgba(col[0], col[1], col[2], fade)
            ctx.fill()
        x += ctx.text_extents(txt).x_advance + space
    ctx.restore()
