# scenes.py - every shot of "Take the Bow Off", timed from the measured lyrics (lyrics.json) and beats.
# A shot is (start, end, draw_fn, camera, transition_in). draw_fn(ctx, u, d, t): u = seconds into the shot,
# d = shot length, t = song time. All motion is a pure function of time, so any frame can render alone.
import json, math, os
import cairo
from paint import (P, W, H, fill, stroke, wash, vgrad, glow, ellipse_pts, rect_pts, mix, alpha, rng, hash01,
                   lerp, ease, ease_out, ease_in, clamp, seg, smooth, poly)
import props as pr
from captions import LYR

HERE = os.path.dirname(os.path.abspath(__file__))
BEATS = json.load(open(os.path.join(HERE, 'beats.json')))['beats']
LINE = P['line']

def L(i):
    return LYR[i]['t']

def W_(i, k):
    """time of word k of lyric line i"""
    return LYR[i]['words'][k]['t']

def last_beat(t):
    lo, hi = 0, len(BEATS) - 1
    if t < BEATS[0]:
        return -10
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if BEATS[mid] <= t: lo = mid
        else: hi = mid - 1
    return BEATS[lo]

def pulse(t, k=7.0):
    return math.exp(-(t - last_beat(t)) * k)

def write(ctx, text, x, y, size, color, prog=1.0, font='Caveat', center=True, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.save()
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    x0 = x - ext.x_advance / 2 if center else x
    n = int(round(len(text) * clamp(prog)))
    if n > 0:
        ctx.move_to(x0, y); ctx.text_path(text[:n])
        ctx.set_source_rgba(*color); ctx.fill()
    ctx.restore()
    return ext.x_advance

def ribbon_path(n, f):
    return [f(i / (n - 1)) for i in range(n)]

def draw_ribbon_partial(ctx, pts, k, w=14, key='rp', a=1.0):
    n = max(2, int(len(pts) * clamp(k)))
    if k > 0:
        pr.ribbon(ctx, pts[:n], w=w, key=key, a=a)

# ---------------------------------------------------------------- S01 intro
def s_title(ctx, u, d, t):
    wash(ctx, P['paper'], -100, -100, W + 100, H + 100, key='ttl')
    write(ctx, 'Take the Bow Off', W / 2, 400, 150, P['line'], prog=seg(u, 0.6, 4.2))
    # ribbon line draws across, then curls into a bow over a small wrapped postcard
    pts = ribbon_path(60, lambda k: (300 + 1300 * k, 560 + 40 * math.sin(k * 9) * (1 - k) + 20 * math.sin(k * 3)))
    draw_ribbon_partial(ctx, pts, seg(u, 2.5, 6.5), w=8, key='ttr')
    k = seg(u, 6.0, 9.0)
    if k > 0:
        cx, cy = W / 2, 760
        fill(ctx, rect_pts(cx - 190, cy - 120, 380, 240), alpha(P['cream'], ease(k)), key='pc', line=alpha(LINE, ease(k)), lw=2, curved=False)
        ctx.save(); ctx.rectangle(cx - 170, cy - 100, 340, 200); ctx.clip()
        mini_feast(ctx, cx - 170, cy - 100, 340, 200, ease(k))
        ctx.restore()
        pr.ribbon(ctx, [(cx - 190, cy), (cx + 190, cy)], w=10, key='pcr', a=ease(k))
        pr.ribbon(ctx, [(cx, cy - 120), (cx, cy + 120)], w=10, key='pcv', a=ease(k))
        b = 0.55 + 0.08 * pulse(t)
        pr.bow(ctx, cx, cy, b, untie=0, key='pcb', a=ease(k))

def mini_feast(ctx, x, y, w, h, a=1.0):
    """The 'postcard' version of the holiday: warm, golden, tidy."""
    ctx.save()
    vgrad(ctx, [(0, mix(P['ochre'], P['cream'], 0.5)), (1, P['dusk'])], x, y, x + w, y + h, key='mf')
    fill(ctx, rect_pts(x + 20, y + h * 0.62, w - 40, 26), P['wood'], key='mft', line=LINE, lw=1.2, curved=False)
    pr.roast(ctx, x + w / 2, y + h * 0.6, 0.45, key='mfr')
    for i, px in enumerate((0.18, 0.34, 0.66, 0.82)):
        pr.person(ctx, x + w * px, y + h * 0.66, 0.32, coat=[P['sage'], P['ochre'], P['slate'], P['rose']][i], facing=(1 if px < 0.5 else -1), seated=True, key=f'mfp{i}', kid=(i == 2))
    ctx.restore()

def s_table(ctx, u, d, t, night=False, empty=False, lit=1.0, family=True, ribbon_on=True, pull=None):
    """The family table (LOC-08). Warm dusk, candle, bow on the centrepiece."""
    wall = P['wall'] if not night else mix(P['night'], P['wall2'], 0.25)
    vgrad(ctx, [(0, mix(wall, P['umber'], 0.25)), (1, mix(wall, P['umber'], 0.05))], key='tw')
    outside = mix(P['dusk'], P['slate'], 0.3) if not night else P['ink']
    pr.window(ctx, 1240, 160, 300, 330, outside, key='twin')
    if night:
        ctx.save(); ctx.set_source_rgba(1, 1, 0.95, 0.8)
        for i in range(9):
            r = rng('star', i); ctx.arc(1245 + r.random() * 290, 170 + r.random() * 150, 1.6, 0, 6.3); ctx.fill()
        ctx.restore()
    fill(ctx, rect_pts(-200, 760, W + 400, 600), mix(P['wood'], P['umber'], 0.3), key='tfl', curved=False)
    glow(ctx, 960, 560, 700, P['ochre'], 0.35 * lit)
    seats = [(470, 'sage', -0, False, 1), (720, 'ochre', 0, True, 1), (1200, 'slate', 0, True, -1), (1450, 'rose', 0, False, -1)]
    if family:
        for i, (sx, col, _, kid, f) in enumerate(seats):
            if empty and i == 3:
                pr.chair(ctx, sx, 860, 1.0, key='ech')
                continue
            pr.chair(ctx, sx, 860, 1.0, key=f'ch{i}')
            pr.person(ctx, sx, 760, 1.0, coat=P[col], facing=f, seated=True, key=f'fam{i}', kid=kid,
                      breathe=math.sin(t * 2 + i), head_turn=0.4 * pulse(t, 4) * f)
    pr.table(ctx, 960, 700, 1300, 46, key='tt', cloth=mix(P['cream'], P['paper'], 0.5))
    pr.roast(ctx, 960, 690, 1.0, key='trs')
    for i, px in enumerate((560, 760, 1160, 1360)):
        pr.plate(ctx, px, 712, 0.9, key=f'tp{i}', food=(None if (empty and i == 3) else mix(P['ochre'], P['sage'], 0.3 * (i % 2))))
    pr.candle(ctx, 1060, 690, 1.0, lit=lit, t=t, key='tc1')
    pr.candle(ctx, 860, 690, 1.0, lit=lit, t=t + 0.7, key='tc2')
    if ribbon_on:
        pr.ribbon(ctx, [(880, 655), (960, 640), (1040, 655)], w=12, key='trb')
        un = 0 if pull is None else seg(t, pull, pull + 0.5)
        pr.bow(ctx, 960, 640, 0.8 + 0.08 * pulse(t), untie=un, key='tbow')
        if pull is not None and t >= pull - 0.6:
            k = seg(t, pull - 0.6, pull)
            k2 = seg(t, pull, pull + 0.5)
            pr.hand(ctx, lerp(1500, 990, ease_out(k)) + 700 * ease_in(k2), 640, 0.9, grip=k, key='thand')

def s_house(ctx, u, d, t):
    vgrad(ctx, [(0, mix(P['slate'], P['dusk'], 0.35)), (1, mix(P['dusk'], P['rose'], 0.5))], key='hxs')
    pr.cloud(ctx, 420 + u * 8, 190, 1.1, color=mix(P['cloud'], P['rose'], 0.3), key='hxc')
    pr.hill(ctx, 640, 40, mix(P['hill2'], P['slate'], 0.35), key='hxh1', freq=0.7)
    pr.hill(ctx, 760, 30, mix(P['sage'], P['dusk'], 0.25), key='hxh2', phase=1.7)
    pr.tree(ctx, 1500, 800, 1.3, key='hxt', sway=0.3 * math.sin(t))
    pr.house(ctx, 900, 820, 2.2, key='hxhs', lit=True)
    for wx in (-85, 55):
        glow(ctx, 900 + (wx + 17) * 2.2, 820 - 103 * 2.2, 90, P['ochre'], 0.5)
    # the house is wrapped like a present: ribbon down the front, bow on the roof peak
    pr.ribbon(ctx, [(900, 820 - 250 * 2.2), (900, 820)], w=20, key='hxr')
    pr.ribbon(ctx, [(900 - 120 * 2.2, 820 - 150 * 2.2 + 4), (900 + 120 * 2.2, 820 - 150 * 2.2 + 4)], w=20, key='hxr2')
    pr.bow(ctx, 900, 820 - 250 * 2.2, 1.3 + 0.12 * pulse(t), key='hxb')
    pr.grass(ctx, -100, W + 100, 1000, P['hill2'], n=70, key='hxg', sway=math.sin(t))

def s_intro_table(ctx, u, d, t):
    s_table(ctx, u, d, t, pull=L(2) - 0.35)

# ---------------------------------------------------------------- S02 verse 1 (1621 -> 1863)
def landscape(ctx, t, key='ls', corn=True, river=True, dusk=0.0):
    top = mix(P['sky'], P['dusk'], dusk); bot = mix(P['skyw'], P['rose'], dusk)
    vgrad(ctx, [(0, top), (0.6, bot), (1, bot)], key=key + 'sk')
    pr.cloud(ctx, 400 + t * 6 % 300, 200, 1.2, key=key + 'c1')
    pr.cloud(ctx, 1400 - t * 4 % 300, 150, 0.9, key=key + 'c2')
    pr.hill(ctx, 520, 60, mix(P['hill'], P['slate'], 0.25), key=key + 'h1', freq=0.8)
    pr.hill(ctx, 600, 45, P['hill'], key=key + 'h2', phase=1.4)
    pr.hill(ctx, 700, 25, P['sage'], key=key + 'h3', phase=2.5)
    if river:
        pts = [(-100, 1000), (300, 900), (700, 820), (1000, 760), (1250, 700), (1500, 660)]
        rpts = pts + [(1560, 668), (1300, 720), (1080, 800), (800, 900), (450, 1050), (-100, 1150)]
        fill(ctx, rpts, P['water'], key=key + 'rv', tex_kind='h', line=LINE, lw=1.4)
    if corn:
        r = rng(key, 'corn')
        for i in range(70):
            x = 1000 + r.random() * 1000; y = 760 + r.random() * 320
            s = 0.4 + (y - 760) / 320
            sway = math.sin(t * 1.6 + x * 0.01) * 5
            stroke(ctx, [(x, y), (x + sway, y - 90 * s)], P['green'], lw=3 * s, key=f'{key}cs{i}', wob=0)
            fill(ctx, ellipse_pts(x + sway + 6 * s, y - 70 * s, 6 * s, 16 * s, 10, rot=0.3), P['corn'], key=f'{key}ce{i}', texture=0, wob=0)
    pr.grass(ctx, -100, 900, 1040, P['hill2'], n=50, key=key + 'g')

def s_1621(ctx, u, d, t):
    landscape(ctx, t)
    # the ribbon floats down the river like a dropped postcard string
    k = seg(u, 0, d)
    pts = [(lerp(1500, 200, k) + i * 18, lerp(680, 960, k) + 6 * math.sin(i * 0.6 + t * 3)) for i in range(14)]
    pr.ribbon(ctx, pts, w=9, key='rv1')
    write(ctx, '1621', 260, 220, 120, alpha(LINE, 0.75), prog=seg(u, 0.1, 1.0))

def s_treaty(ctx, u, d, t):
    vgrad(ctx, [(0, mix(P['sky'], P['ochre'], 0.3)), (1, P['sage'])], key='trsk')
    pr.hill(ctx, 760, 40, P['hill'], key='trh')
    # rolled treaty held in a fist (CH-03: hands only), tied with the ribbon
    sk = mix(P['skin2'], P['umber'], 0.3)
    y = 560 + 10 * math.sin(u * 2)
    pr.scroll(ctx, 900, y, 120, 340, key='trs')
    pr.ribbon(ctx, [(840, y), (960, y)], w=12, key='trr')
    pr.hand(ctx, 900, y + 10, 1.5, grip=1.0, rot=0.0, sleeve=mix(P['umber'], P['ochre'], 0.3), cuff=mix(P['wood2'], P['ochre'], 0.3), skin=sk, key='trh1')
    # the "friendship bracelet" falls away out of frame on its line
    k = seg(t, L(5), L(5) + 1.4)
    if 0 < k < 1:
        bx, by = 600, 300 + 800 * ease_in(k)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(k * 3)
        for i in range(8):
            fill(ctx, ellipse_pts(math.cos(i / 8 * 6.28) * 50, math.sin(i / 8 * 6.28) * 30, 10, 8, 10), [P['sage'], P['ochre'], P['cream'], P['slate']][i % 4], key=f'brc{i}', line=LINE, lw=1, texture=0)
        ctx.restore()

def s_parley(ctx, u, d, t):
    landscape(ctx, t, key='pl', corn=False, river=False, dusk=0.75)
    # three days: three suns arc across, one per beat-ish third of the shot
    for i in range(3):
        k = seg(u, i * d / 3, (i + 1) * d / 3)
        if 0 < k < 1:
            sx = lerp(300, 1600, k); sy = 380 - 200 * math.sin(k * math.pi)
            glow(ctx, sx, sy, 140, P['ochre'], 0.5)
            fill(ctx, ellipse_pts(sx, sy, 40, 40, 24), mix(P['gold'], P['cream'], 0.4), key=f'sun{i}', texture=0.3)
    pr.fire(ctx, 960, 880, 0.9, t=t, key='plf')
    for i in range(3):
        pr.person(ctx, 560 + i * 90, 900, 0.75, coat=mix(P['umber'], P['ochre'], 0.2 * i), facing=1, key=f'pa{i}')
        pr.person(ctx, 1360 - i * 90, 900, 0.75, coat=mix(P['slate'], P['grey'], 0.3 * i), facing=-1, key=f'pb{i}')

def s_fuse(ctx, u, d, t):
    vgrad(ctx, [(0, P['night2']), (1, mix(P['umber'], P['night'], 0.5))], key='fz')
    pr.hill(ctx, 640, 30, mix(P['night'], P['hill2'], 0.3), key='fzh')
    pts = [(lerp(100, 1820, i / 79), 760 + 60 * math.sin(i / 79 * 7) + 30 * math.sin(i / 79 * 17)) for i in range(80)]
    k = seg(u, 0.2, d - 0.1)
    burn = int(len(pts) * (1 - k))
    pr.ribbon(ctx, pts[:max(2, burn)], w=10, key='fzr')
    stroke(ctx, pts[max(0, burn - 1):], alpha(LINE, 0.7), lw=4, key='fzash', wob=0)
    sx, sy = pts[max(0, burn - 1)]
    glow(ctx, sx, sy, 90 + 30 * math.sin(t * 40), P['gold'], 0.8)
    for i in range(8):
        a = t * 13 + i * 0.8
        stroke(ctx, [(sx, sy), (sx + math.cos(a) * 30, sy + math.sin(a) * 30 - 10)], alpha(P['gold'], 0.8), lw=2, key=f'sp{i}', wob=0)
    # a pocket watch face: peace on a timer
    cx, cy = 1500, 330
    fill(ctx, ellipse_pts(cx, cy, 150, 150, 40), P['cream'], key='wt', line=LINE, lw=3)
    for i in range(12):
        a = i / 12 * 6.283
        stroke(ctx, [(cx + math.cos(a) * 120, cy + math.sin(a) * 120), (cx + math.cos(a) * 135, cy + math.sin(a) * 135)], LINE, lw=3, key=f'tk{i}', wob=0)
    a = -math.pi / 2 + u * 2.4
    stroke(ctx, [(cx, cy), (cx + math.cos(a) * 110, cy + math.sin(a) * 110)], P['ribbon'], lw=5, key='hand1', wob=0)

def s_ledger(ctx, u, d, t):
    wash(ctx, mix(P['wood'], P['umber'], 0.4), -100, -100, W + 100, H + 100, key='ldt', tex_kind='d')
    pr.book(ctx, 960, 520, 1300, 760, key='ldg', red=seg(t, W_(8, 4) - 0.2, W_(8, 5) + 0.6), t=t)
    write(ctx, '1671', 1500, 270, 70, alpha(LINE, 0.7), prog=seg(u, 0.2, 0.8))

def s_postcard_wall(ctx, u, d, t):
    wash(ctx, P['wall'], -100, -100, W + 100, H + 100, key='pwall', tex_kind='v')
    stroke(ctx, [(960, 180), (760, 330)], LINE, lw=2, key='pw1', wob=0)
    stroke(ctx, [(960, 180), (1160, 330)], LINE, lw=2, key='pw2', wob=0)
    fill(ctx, ellipse_pts(960, 178, 8, 8, 10), P['grey'], key='nail', line=LINE, lw=1.4)
    sw = 0.03 * math.sin(u * 2.2) * math.exp(-u * 0.4)
    ctx.save(); ctx.translate(960, 180); ctx.rotate(sw); ctx.translate(-960, -180)
    pr.frame_pic(ctx, 960, 560, 560, 400, key='pwf', inner=lambda c, x, y, w, h: mini_feast(c, x, y, w, h))
    ctx.restore()

def s_quill(ctx, u, d, t):
    wash(ctx, mix(P['wood'], P['umber'], 0.2), -100, -100, W + 100, H + 100, key='qdk', tex_kind='d')
    glow(ctx, 1500, 300, 600, P['ochre'], 0.35)
    fill(ctx, rect_pts(420, 150, 1080, 780), P['cream'], key='qpg', line=LINE, lw=2, curved=False, tex_kind='h')
    lines = ['A Day of', 'Thanksgiving', '— 1863 —']
    times = [(0.2, 1.6), (1.6, 3.4), (W_(11, 0) - t + u, W_(11, 1) - t + u + 0.6)]
    tipx, tipy = 960, 420
    for i, (txt, (a, b)) in enumerate(zip(lines, times)):
        p = seg(u, a, b)
        adv = write(ctx, txt, 960, 380 + i * 170, 120, LINE, prog=p)
        if 0 < p < 1:
            tipx, tipy = 960 - adv / 2 + adv * p, 380 + i * 170
    # signature line on "signed it through"
    k = seg(t, W_(11, 3), W_(11, 5) + 0.3)
    stroke(ctx, [(1050, 860), (1150, 820), (1250, 870), (1380, 830)][:max(2, int(4 * k) + 1)], LINE, lw=4, key='sig', wob=0) if k > 0 else None
    if k > 0:
        tipx, tipy = lerp(1050, 1380, k), 850
    pr.quill(ctx, tipx, tipy, 1.1, key='qq')
    pr.candle(ctx, 1600, 980, 1.3, t=t, key='qc')

def s_war(ctx, u, d, t):
    vgrad(ctx, [(0, mix(P['grey'], P['ochre'], 0.3)), (1, mix(P['grey'], P['umber'], 0.3))], key='wsk')
    for i in range(6):
        r = rng('smk', i)
        x = r.random() * W + u * 20 * (1 + i % 2); y = 500 + r.random() * 200
        fill(ctx, ellipse_pts(x, y, 260, 90, 24), alpha(P['grey'], 0.5), key=f'smk{i}', tex_kind='h', wob=6)
    pr.hill(ctx, 760, 30, mix(P['umber'], P['grey'], 0.4), key='wh')
    for i in range(7):
        x = 150 + i * 260
        stroke(ctx, [(x, 860), (x + 4, 760)], P['wood'], lw=8, key=f'fp{i}', wob=0)
        if i % 3 != 2:
            stroke(ctx, [(x, 800), (x + 260, 790 + (i % 2) * 30)], P['wood'], lw=6, key=f'fr{i}', wob=0)
    # a book being bound shut with the ribbon (needed a story to bind)
    k = seg(t, W_(12, 3), W_(12, 7) + 0.2)
    fill(ctx, rect_pts(760, 380, 400, 300), P['umber'], key='wbk', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
    fill(ctx, rect_pts(780, 380, 360, 280), mix(P['umber'], P['ribbon'], 0.15), key='wbk2', line=LINE, lw=1.4, curved=False)
    pr.ribbon(ctx, [(760, 530), (lerp(760, 1160, ease(k)), 530)], w=14, key='wbr')
    if k >= 1:
        pr.bow(ctx, 960, 530, 0.7, key='wbb')

def s_shrine(ctx, u, d, t):
    vgrad(ctx, [(0, mix(P['ochre'], P['umber'], 0.4)), (1, P['umber'])], key='shk')
    glow(ctx, 960, 420, 700, P['gold'], 0.45)
    fill(ctx, rect_pts(700, 700, 520, 400), P['grey'], key='shp', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
    fill(ctx, rect_pts(660, 680, 600, 40), mix(P['grey'], P['cream'], 0.25), key='shpt', line=LINE, lw=2, curved=False)
    pr.frame_pic(ctx, 960, 470, 380, 280, key='shf', inner=lambda c, x, y, w, h: mini_feast(c, x, y, w, h))
    pr.bow(ctx, 960, 310, 0.8 + 0.1 * pulse(t), key='shb')
    for i, cx in enumerate((620, 760, 1160, 1300)):
        pr.candle(ctx, cx, 700 if i in (1, 2) else 760, 1.0, t=t + i, key=f'shc{i}')

# ---------------------------------------------------------------- hooks: pretty image -> bow pulled -> cost
def hook_bg(ctx, night, key):
    if night:
        vgrad(ctx, [(0, P['night']), (1, P['night2'])], key=key)
    else:
        vgrad(ctx, [(0, P['paper']), (1, mix(P['paper'], P['sage'], 0.35))], key=key)

def pretty(ctx, n, t, night):
    """Female line: the wrapped, pretty version."""
    if n == 0:   # red hush, white lie: a white gift with a red bow
        pr.gift(ctx, 960, 820, 460, 380, P['cream'], key='g0', s=1.0)
    elif n == 1:  # gold on the statue
        pr.statue(ctx, 960, 960, 1.25, key='st')
        pr.bow(ctx, 1060, 280, 0.8, key='stb')
    elif n == 2:  # say grace, pay price: a full plate under a bow
        pr.table(ctx, 960, 700, 1100, 40, key='hgt', cloth=P['cream'])
        pr.roast(ctx, 960, 690, 1.2, key='hgr')
        pr.bow(ctx, 960, 560, 0.9, key='hgb')
        for i in (-1, 1):
            pr.candle(ctx, 960 + i * 330, 690, 1.0, t=t, key=f'hgc{i}')
    else:  # somebody's story: a storybook tied shut
        fill(ctx, rect_pts(660, 300, 600, 520), P['slate'], key='sbk', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
        write(ctx, 'Once upon a time', 960, 500, 64, P['cream'])
        pr.ribbon(ctx, [(660, 600), (1260, 600)], w=16, key='sbr')
        pr.bow(ctx, 960, 600, 0.9, key='sbb')

def cost(ctx, n, t, night, k):
    """Male answer: what the bow was hiding."""
    if n == 0:   # green in the hand
        pr.hand(ctx, 980, 560, 1.6, grip=0.2, rot=0.15, key='cH', flip=False)
        for i in range(5):
            pr.banknote(ctx, 860 + i * 30, 470 - i * 12 - 60 * ease_out(k), 1.1, rot=-0.3 + i * 0.15, key=f'cn{i}')
    elif n == 1:  # debt on the land: field staked out with ledger lines
        vgrad(ctx, [(0, mix(P['sky'], P['grey'], 0.4)), (1, P['skyw'])], key='dsk')
        pr.hill(ctx, 560, 30, P['hill'], key='dh')
        for i in range(9):
            y = 620 + i * 55
            stroke(ctx, [(-50, y), (W + 50, y + 20)], alpha(P['ribbon'], 0.55), lw=3, key=f'dl{i}', wob=1)
        for i in range(10):
            x = 100 + i * 190
            stroke(ctx, [(x, 900 + (i % 3) * 40), (x, 760 + (i % 3) * 40)], P['wood'], lw=10, key=f'dk{i}', wob=0)
            write(ctx, f'${(i + 3) * 7}', x, 740 + (i % 3) * 40, 38, LINE, prog=seg(k, i * 0.05, i * 0.05 + 0.2))
    elif n == 2:  # pass the plate around: collection plate between hands
        x = lerp(1500, 420, ease(k))
        pr.hand(ctx, x + 60, 560, 1.2, grip=1.0, key='pph', sleeve=P['slate'])
        fill(ctx, ellipse_pts(x - 120, 560, 190, 60, 30), P['gold'], key='cpl', line=LINE, lw=2, shade=(0, 1, 0.3))
        for i in range(7):
            r = rng('cc', i)
            pr.coin(ctx, x - 200 + r.random() * 160, 545 + r.random() * 20, 18, key=f'cc{i}')
    else:  # just sold you the ground: SOLD sign in the earth
        vgrad(ctx, [(0, mix(P['sky'], P['dusk'], 0.3)), (1, P['skyw'])], key='sdsk')
        pr.hill(ctx, 700, 40, P['sage'], key='sdh')
        stroke(ctx, [(960, 940), (960, 560)], P['wood'], lw=16, key='sdp', wob=0)
        fill(ctx, rect_pts(760, 360, 400, 220), P['cream'], key='sds', line=LINE, lw=2, curved=False)
        write(ctx, 'SOLD', 960, 510, 130, P['ribbon'], prog=seg(k, 0.05, 0.4))

HOOK_SETS = {
    'hook1': [(14, 15), (16, 17), (18, 19), (20, 21)],
    'hook2': [(35, 36), (37, 38), (39, 40), (41, 42)],
}

def make_hook(sec, night):
    pairs = HOOK_SETS[sec]
    def f(ctx, u, d, t):
        # which pair are we in?
        n = 0
        for i, (fi, mi) in enumerate(pairs):
            if t >= L(fi) - 0.25:
                n = i
        fi, mi = pairs[n]
        tm = L(mi) - 0.12   # the bow is pulled a hair before the male punch-in so the cut lands on it
        hook_bg(ctx, night and t < tm, f'hb{n}')
        if t < tm:
            k = seg(t, L(fi) - 0.25, tm)
            ctx.save(); ctx.translate(960, 540); ctx.scale(1 + 0.04 * k, 1 + 0.04 * k); ctx.translate(-960, -540)
            pretty(ctx, n, t, night)
            ctx.restore()
            # The Hand reaches in from frame right during the last half second
            hk = seg(t, tm - 0.55, tm)
            if hk > 0:
                tx = {0: 960, 1: 1060, 2: 960, 3: 960}[n]; ty = {0: 400, 1: 280, 2: 560, 3: 600}[n]
                pr.hand(ctx, lerp(2200, tx + 20, ease_out(hk)), ty, 1.0, grip=hk, key='hh')
        else:
            k = seg(t, tm, tm + 1.0)
            hook_bg(ctx, False, f'hc{n}')
            cost(ctx, n, t, night, k)
            # torn ribbon strips fly off on the pull
            for i in range(5):
                r = rng('tear', n, i)
                kk = ease_out(seg(t, tm, tm + 0.7))
                x0 = 960 + kk * (300 + r.random() * 900); y0 = 300 + r.random() * 500 - kk * 200
                if kk < 1:
                    pr.ribbon(ctx, [(x0, y0), (x0 + 60, y0 + 20 * math.sin(i + t * 9)), (x0 + 120, y0)], w=10, key=f'ts{i}', a=1 - kk)
            # one-frame paper flash on the cut
            fl = 1 - seg(t, tm, tm + 0.12)
            if fl > 0:
                ctx.save(); ctx.set_source_rgba(*alpha(P['cream'], 0.7 * fl)); ctx.paint(); ctx.restore()
    return f

def s_tag(ctx, u, d, t):
    # the ground... white, white, white (paper flashes)... just sold you the ground
    vgrad(ctx, [(0, mix(P['sky'], P['dusk'], 0.3)), (1, P['skyw'])], key='tgs')
    pr.hill(ctx, 700, 40, P['sage'], key='tgh')
    n = 14
    for i in range(n):  # a long red fence across the land
        x = -100 + i * 160
        stroke(ctx, [(x, 820 + 20 * math.sin(i)), (x, 720 + 20 * math.sin(i))], P['wood'], lw=10, key=f'tgp{i}', wob=0)
    pr.ribbon(ctx, [(-100 + i * 160, 750 + 20 * math.sin(i)) for i in range(n)], w=10, key='tgr')
    stroke(ctx, [(1500, 900), (1500, 640)], P['wood'], lw=14, key='tgsp', wob=0)
    fill(ctx, rect_pts(1360, 500, 280, 150), P['cream'], key='tgsign', line=LINE, lw=2, curved=False)
    write(ctx, 'SOLD', 1500, 610, 96, P['ribbon'])
    for wt in (W_(23, 0), W_(23, 1), W_(23, 2)):
        fl = 1 - seg(t, wt, wt + 0.25)
        if 0 < fl < 1:
            ctx.save(); ctx.set_source_rgba(*alpha(P['paper'], 0.85 * fl)); ctx.paint(); ctx.restore()

def s_snow_drift(ctx, u, d, t):
    # instrumental turn into winter: the loose ribbon blows across snowy paper toward night
    k = seg(u, 0, d)
    vgrad(ctx, [(0, mix(P['snow'], P['night2'], 0.6 * k)), (1, mix(P['snow'], P['night'], 0.3 * k))], key='sdr')
    pr.hill(ctx, 760, 40, P['snow'], key='sdrh', line=alpha(LINE, 0.5))
    pts = [(lerp(-300, 2100, k) - i * 26, 420 + 80 * math.sin(i * 0.35 + t * 2)) for i in range(40)]
    pr.ribbon(ctx, pts, w=10, key='sdrr')
    snow(ctx, t, 60)

def snow(ctx, t, n=80, key='sn'):
    ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.85)
    for i in range(n):
        r = rng(key, i)
        x = (r.random() * W + math.sin(t + i) * 30 + t * 20) % W
        y = (r.random() * H + t * (40 + r.random() * 60)) % H
        ctx.arc(x, y, 2 + r.random() * 3, 0, 6.3); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- S04 verse 2 (St Nicholas -> tooth fairy)
def night_street(ctx, t, key='nst'):
    vgrad(ctx, [(0, P['night']), (1, P['night2'])], key=key)
    for i, (x, h) in enumerate(((150, 420), (480, 520), (820, 380), (1180, 560), (1560, 440))):
        fill(ctx, rect_pts(x - 150, H - 200 - h, 300, h + 200), mix(P['night2'], P['wall2'], 0.25), key=f'{key}b{i}', line=alpha(LINE, 0.8), lw=1.6, curved=False)
        fill(ctx, [(x - 170, H - 200 - h), (x, H - 300 - h), (x + 170, H - 200 - h)], mix(P['night'], P['slate'], 0.4), key=f'{key}r{i}', curved=False)
        for j in range(2):
            fill(ctx, rect_pts(x - 80 + j * 110, H - 140 - h + 60, 50, 60), P['ochre'] if (i + j) % 2 else mix(P['night'], P['slate'], 0.3), key=f'{key}w{i}{j}', line=LINE, lw=1.2, curved=False)
    fill(ctx, rect_pts(-100, 900, W + 200, 300), P['snow'], key=key + 'gr', curved=False)

def s_bishop(ctx, u, d, t):
    night_street(ctx, t)
    # bishop from behind (CH-04): robe, mitre, short white beard edge, giving coins
    x, y = 820, 980
    fill(ctx, [(x - 120, y), (x - 90, y - 330), (x - 40, y - 380), (x + 40, y - 380), (x + 90, y - 330), (x + 120, y)], mix(P['ribbon'], P['umber'], 0.45), key='bsr', line=LINE, lw=2, shade=(1, 0, 0.3))
    fill(ctx, [(x - 110, y - 300), (x - 70, y - 380), (x + 70, y - 380), (x + 110, y - 300), (x, y - 250)], mix(P['cream'], P['gold'], 0.25), key='bscape', line=LINE, lw=2)
    stroke(ctx, [(x - 150, y + 10), (x - 150, y - 520)], P['gold'], lw=10, key='bscz', wob=0)
    stroke(ctx, [(x - 150, y - 520), (x - 150, y - 580), (x - 110, y - 600), (x - 85, y - 570), (x - 105, y - 545)], P['gold'], lw=10, key='bscz2', wob=0)
    fill(ctx, ellipse_pts(x, y - 420, 40, 46, 24), P['skin'], key='bsh', line=LINE, lw=2)
    fill(ctx, [(x - 42, y - 440), (x, y - 540), (x + 42, y - 440)], mix(P['cream'], P['gold'], 0.3), key='bsm', line=LINE, lw=2)
    fill(ctx, ellipse_pts(x + 30, y - 395, 20, 26, 14), P['snow'], key='bsbd', line=alpha(LINE, 0.6), lw=1.2)
    pr.person(ctx, 1220, 980, 0.95, coat=P['sage'], facing=-1, kid=True, key='bkid')
    # coins drop from his hand to the child's on each beat
    for j, b in enumerate([bt for bt in BEATS if t - 1.2 < bt <= t][-3:]):
        k = (t - b) / 1.2
        cx = lerp(930, 1150, k); cy = 640 + 300 * k * k - 160 * k
        pr.coin(ctx, cx, cy, 16, key=f'bc{j}', tilt=math.cos(k * 9))
    stroke(ctx, [(x + 80, y - 320), (x + 140, y - 330), (900 + 40, 650)], LINE, lw=22, key='bsao', wob=0)
    stroke(ctx, [(x + 80, y - 320), (x + 140, y - 330), (900 + 40, 650)], mix(P['ribbon'], P['umber'], 0.45), lw=18, key='bsa', wob=0)
    snow(ctx, t)

def s_ship(ctx, u, d, t):
    vgrad(ctx, [(0, mix(P['sky'], P['slate'], 0.3)), (1, P['skyw'])], key='sps')
    pr.cloud(ctx, 500, 200, 1.4, key='spc')
    for i in range(4):
        y = 700 + i * 90
        pts = [(x, y + 18 * math.sin(x * 0.01 + t * 2 + i)) for x in range(-100, W + 120, 60)] + [(W + 100, H + 100), (-100, H + 100)]
        fill(ctx, pts, mix(P['water'], P['slate'], i * 0.2), key=f'wv{i}', tex_kind='h', wob=0, curved=False)
        if i == 1:
            pr.ship(ctx, lerp(300, 1500, seg(u, 0, d)), 720, 1.0, rock=math.sin(t * 2), key='spsh')

def s_pipe_sleigh(ctx, u, d, t):
    vgrad(ctx, [(0, P['ink']), (1, P['night2'])], key='pss')
    fill(ctx, ellipse_pts(1400, 330, 170, 170, 40), mix(P['cream'], P['gold'], 0.2), key='moon', texture=0.6)
    glow(ctx, 1400, 330, 400, P['cream'], 0.25)
    pr.pipe(ctx, 520, 760, 1.4, key='psp', smoke_t=u)
    k = seg(t, W_(28, 5), W_(28, 9) + 0.6)
    if k > 0:
        pr.sleigh(ctx, lerp(900, 1500, k), lerp(500, 360, k), 0.8, key='psl')

def s_redsuit(ctx, u, d, t):
    # a brush paints a plain coat red, stroke by stroke; then it is a billboard over the street
    k_bill = seg(t, L(30) - 0.3, L(30) + 0.4)
    if k_bill < 1:
        wash(ctx, P['paper'], -100, -100, W + 100, H + 100, key='rsp')
        coat = [(760, 900), (800, 400), (900, 330), (1020, 330), (1120, 400), (1160, 900)]
        fill(ctx, coat, mix(P['grey'], P['umber'], 0.2), key='rsc', line=LINE, lw=2)
        ctx.save(); smooth(ctx, coat, True); ctx.clip()
        n = int(12 * seg(u, 0.2, L(30) - t + u - 0.3))
        for i in range(n):
            y = 330 + i * 50
            stroke(ctx, [(700, y), (1220, y + 20)], P['ribbon'], lw=60, key=f'rss{i}', wob=4)
        ctx.restore()
        fill(ctx, rect_pts(940, 330, 40, 570), alpha(P['cream'], 0.9), key='rsf', curved=False, texture=0.4)
        if n < 12:
            y = 330 + n * 50
            stroke(ctx, [(1250, y - 80), (1180, y)], P['wood'], lw=16, key='brh', wob=0)
            fill(ctx, ellipse_pts(1170, y + 6, 18, 30, 14, rot=0.6), P['ribbon'], key='brt', texture=0)
        if k_bill > 0:
            ctx.save(); ctx.set_source_rgba(*alpha(P['cream'], k_bill)); ctx.paint(); ctx.restore()
    else:
        night_street(ctx, t, key='rsn')
        stroke(ctx, [(700, 900), (700, 520)], P['grey'], lw=20, key='bbp1', wob=0)
        stroke(ctx, [(1220, 900), (1220, 520)], P['grey'], lw=20, key='bbp2', wob=0)
        fill(ctx, rect_pts(560, 180, 800, 360), P['cream'], key='bb', line=LINE, lw=3, curved=False)
        glow(ctx, 960, 360, 500, P['cream'], 0.25)
        coat = [(860, 520), (880, 300), (930, 250), (990, 250), (1040, 300), (1060, 520)]
        fill(ctx, coat, P['ribbon'], key='bbc', line=LINE, lw=2)
        fill(ctx, rect_pts(950, 250, 20, 270), P['cream'], key='bbf', curved=False, texture=0.3)
        pr.sleigh(ctx, 640, 470, 0.4, key='bbsl', color=P['ribbon'])
        snow(ctx, t, 50, key='bbs')

def s_tooth(ctx, u, d, t):
    vgrad(ctx, [(0, P['night']), (1, mix(P['night2'], P['slate'], 0.5))], key='tts')
    pr.window(ctx, 1300, 120, 360, 300, P['ink'], key='ttw')
    fill(ctx, ellipse_pts(1480, 220, 50, 50, 24), P['cream'], key='ttm', texture=0.4)
    fill(ctx, rect_pts(200, 640, 1520, 500), mix(P['slate'], P['cream'], 0.4), key='ttb', line=LINE, lw=2, curved=False)
    fill(ctx, ellipse_pts(700, 640, 360, 110, 40), P['cream'], key='ttp', line=LINE, lw=2, shade=(0, 1, 0.25))
    pr.person(ctx, 1150, 690, 0.9, coat=P['sage'], facing=-1, seated=True, kid=True, key='ttk')
    pr.plate(ctx, 640, 600, 1.0, key='ttpl')
    pr.coin(ctx, 640, 585, 26, key='ttq')
    pr.tooth(ctx, 760, 600, 1.0, key='ttt')
    k = seg(t, W_(32, 1), W_(32, 4))
    pr.mouse(ctx, lerp(-200, 520, ease_out(k)), 640, 0.9, step=t * 2.5, key='ttms')
    write(ctx, '1908', 1480, 560, 70, alpha(P['cream'], 0.8), prog=seg(t, W_(31, 5), W_(31, 5) + 0.8))

def s_machine(ctx, u, d, t):
    wash(ctx, mix(P['grey'], P['umber'], 0.3), -100, -100, W + 100, H + 100, key='mcw', tex_kind='v')
    fill(ctx, rect_pts(100, 600, 1300, 80), P['ink'], key='belt', line=LINE, lw=2, curved=False)
    for i in range(14):
        cx = 140 + i * 100
        fill(ctx, ellipse_pts(cx, 680, 30, 30, 16), P['grey'], key=f'rl{i}', line=LINE, lw=1.4)
    for i in range(10):
        x = (100 + ((t * 160 + i * 140) % 1400))
        if x < 1320:
            pr.tooth(ctx, x, 570, 1.0, key=f'mt{i}')
    fill(ctx, rect_pts(1300, 320, 420, 560), mix(P['ribbon'], P['umber'], 0.25), key='box', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
    fill(ctx, rect_pts(1380, 400, 260, 140), P['cream'], key='boxw', line=LINE, lw=2, curved=False)
    write(ctx, '25¢', 1510, 500, 90, P['ribbon'])
    for i in range(6):
        k = ((t * 1.3 + i / 6) % 1)
        pr.coin(ctx, 1510 + math.sin(i) * 60, 900 + k * 200, 22, key=f'mc{i}', tilt=math.cos(k * 12 + i))
    # gears
    for gx, gy, gr, sp in ((480, 330, 120, 1), (690, 260, 80, -1.5)):
        ctx.save(); ctx.translate(gx, gy); ctx.rotate(t * sp)
        pts = []
        for j in range(48):
            a = j / 48 * 6.283; rr = gr + (16 if (j // 3) % 2 else 0)
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        fill(ctx, pts, P['gold'], key=f'gear{gx}', line=LINE, lw=2, curved=False)
        fill(ctx, ellipse_pts(0, 0, gr * 0.3, gr * 0.3, 20), mix(P['gold'], P['umber'], 0.4), key=f'gh{gx}', line=LINE, lw=1.4)
        ctx.restore()

# ---------------------------------------------------------------- S06 verse 3 palimpsest
def page(ctx, color=None, key='pg'):
    wash(ctx, mix(P['umber'], P['wood'], 0.5), -100, -100, W + 100, H + 100, key=key + 'd', tex_kind='d')
    fill(ctx, rect_pts(260, 90, 1400, 900), color or P['cream'], key=key, line=LINE, lw=2, curved=False, tex_kind='h', shade=(1, 1, 0.12))

def scrape(ctx, k, x0, y0, x1, y1, under, key='scr'):
    """Reveal `under` inside a band that sweeps left->right with k, with a scraper blade."""
    if k <= 0:
        return
    xe = lerp(x0, x1, ease(k))
    ctx.save(); ctx.rectangle(x0, y0, xe - x0, y1 - y0); ctx.clip()
    under(ctx)
    ctx.restore()
    if k < 1:
        fill(ctx, [(xe - 10, y0 - 40), (xe + 30, y0 - 40), (xe + 30, y1 + 40), (xe - 10, y1 + 40)], P['grey'], key=key + 'bl', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
        stroke(ctx, [(xe + 30, (y0 + y1) / 2), (xe + 200, (y0 + y1) / 2 - 60)], P['wood'], lw=30, key=key + 'hd', wob=0)

def s_calendar(ctx, u, d, t):
    page(ctx, key='cal')
    write(ctx, 'October', 960, 220, 90, LINE)
    for i in range(5):
        for j in range(7):
            x = 400 + j * 160; y = 300 + i * 130
            stroke(ctx, [(x, y), (x + 150, y)], alpha(LINE, 0.25), lw=1.5, key=f'cg{i}{j}', wob=0, curved=False)
    fill(ctx, rect_pts(560, 420, 800, 200), mix(P['cream'], P['ochre'], 0.25), key='calbx', line=LINE, lw=2, curved=False)
    write(ctx, 'Columbus Day', 960, 560, 100, LINE, prog=seg(u, 0.1, 0.9))
    k = seg(t, W_(43, 7), W_(43, 8) + 0.3)  # "got renamed"
    if k > 0:
        stroke(ctx, [(640, 525), (lerp(640, 1290, k), 515)], P['ribbon'], lw=10, key='cx', wob=1)
    k2 = seg(t, L(44), L(44) + 1.2)
    write(ctx, "Indigenous Peoples' Day", 960, 720, 84, P['ribbon'], prog=k2)
    k3 = seg(t, W_(44, 3), W_(44, 6) + 0.4)  # but the ledger's the same
    if k3 > 0:
        fill(ctx, rect_pts(1300, 760, 300, 200), alpha(mix(P['cream'], P['umber'], 0.15), ease(k3)), key='clg', line=alpha(LINE, ease(k3)), lw=2, curved=False)
        for i in range(5):
            stroke(ctx, [(1320, 790 + i * 34), (1320 + 200 * ease(k3), 790 + i * 34)], alpha(LINE, 0.6), lw=2, key=f'clgl{i}', wob=0)

def s_samhain(ctx, u, d, t):
    def old(c):
        vgrad(c, [(0, mix(P['night2'], P['dusk'], 0.5)), (1, P['dusk'])], key='smo')
        pr.hill(c, 760, 80, mix(P['hill2'], P['night'], 0.4), key='smh')
        pr.fire(c, 960, 700, 1.3, t=t, key='smf')
        for i in range(4):  # the thin veil: drifting mist bands
            y = 380 + i * 90
            fill(c, [(x, y + 20 * math.sin(x * 0.006 + t + i)) for x in range(-100, W + 101, 100)] + [(W + 100, y + 60), (-100, y + 60)],
                 alpha(P['cloud'], 0.3), key=f'smv{i}', tex_kind='h', wob=0, curved=False)
    def new(c):
        wash(c, mix(P['ochre'], P['ribbon'], 0.25), -100, -100, W + 100, H + 100, key='smn', tex_kind='d')
        r = rng('candy')
        for i in range(26):
            x, y = 200 + r.random() * 1500, 150 + r.random() * 800
            ctx_c = c
            c.save(); c.translate(x, y); c.rotate(r.random() * 3)
            col = [P['ribbon'], P['gold'], P['sage'], P['cream'], P['slate']][i % 5]
            fill(c, ellipse_pts(0, 0, 40, 20, 18), col, key=f'cw{i}', line=LINE, lw=1.4)
            fill(c, [(-40, 0), (-70, -20), (-70, 20)], col, key=f'cwl{i}', line=LINE, lw=1.2, curved=False)
            fill(c, [(40, 0), (70, -20), (70, 20)], col, key=f'cwr{i}', line=LINE, lw=1.2, curved=False)
            c.restore()
        # a plain plastic mask (generic, no character)
        fill(c, ellipse_pts(960, 520, 200, 250, 36), mix(P['cream'], P['gold'], 0.2), key='msk', line=LINE, lw=3, shade=(1, 1, 0.2))
        for ex in (-80, 80):
            fill(c, ellipse_pts(960 + ex, 470, 45, 30, 20), P['ink'], key=f'mke{ex}', texture=0)
        stroke(c, [(880, 640), (960, 670), (1040, 640)], LINE, lw=5, key='mkm', wob=0)
    old(ctx)
    scrape(ctx, seg(t, L(46) - 0.4, L(46) + 1.6), -100, -100, W + 100, H + 100, new, key='smsc')

def s_lace(ctx, u, d, t):
    page(ctx, color=mix(P['grey'], P['cream'], 0.4), key='lc')
    # an older carved spiral stone under lace
    fill(ctx, ellipse_pts(960, 540, 380, 340, 40), P['grey'], key='stn', line=LINE, lw=2, shade=(1, 1, 0.3))
    sp = [(960 + math.cos(a) * a * 14, 540 + math.sin(a) * a * 12) for a in [i * 0.2 for i in range(90)]]
    stroke(ctx, sp, alpha(LINE, 0.7), lw=6, key='spi', wob=0)
    k = seg(u, 0.2, 1.2)
    ctx.save(); ctx.translate(960, lerp(-300, 540, ease_out(k))); ctx.rotate(0.1 * (1 - k))
    for ring in range(5):
        rr = 100 + ring * 70
        for j in range(24 + ring * 6):
            a = j / (24 + ring * 6) * 6.283
            ctx.arc(math.cos(a) * rr, math.sin(a) * rr, 18, 0, 6.3)
            ctx.set_source_rgba(*alpha(P['cream'], 0.75)); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()

def s_bunny(ctx, u, d, t):
    page(ctx, color=mix(P['sage'], P['cream'], 0.5), key='bn')
    glow(ctx, 960, 480, 420, P['gold'], 0.5)
    fill(ctx, ellipse_pts(960, 480, 230, 230, 40), mix(P['gold'], P['cream'], 0.4), key='spr', texture=0.6, line=alpha(LINE, 0.6), lw=2)
    for i in range(12):
        a = i / 12 * 6.283
        stroke(ctx, [(960 + math.cos(a) * 260, 480 + math.sin(a) * 260), (960 + math.cos(a) * 330, 480 + math.sin(a) * 330)], P['gold'], lw=8, key=f'ray{i}', wob=1)
    # the bunny is pasted over the older sun (a cut-paper shape sliding in)
    k = ease_out(seg(u, 0.1, 0.8))
    bx = lerp(1700, 960, k)
    c = P['cream']
    fill(ctx, ellipse_pts(bx, 620, 150, 120, 30), c, key='bnb', line=LINE, lw=2, shade=(1, 0, 0.2))
    fill(ctx, ellipse_pts(bx + 110, 500, 80, 70, 24), c, key='bnh', line=LINE, lw=2)
    for ex, rot in ((80, -0.2), (140, 0.25)):
        fill(ctx, ellipse_pts(bx + ex, 380, 26, 90, 20, rot=rot), c, key=f'bne{ex}', line=LINE, lw=2)
    fill(ctx, ellipse_pts(bx - 160, 620, 30, 30, 16), P['snow'], key='bnt', line=LINE, lw=1.4)
    fill(ctx, ellipse_pts(700, 800, 60, 80, 24), mix(P['rose'], P['sage'], 0.3), key='egg', line=LINE, lw=2)

def s_palimpsest(ctx, u, d, t):
    def under(c):
        fill(c, rect_pts(260, 90, 1400, 900), mix(P['cream'], P['ochre'], 0.35), key='plu', line=LINE, lw=2, curved=False, tex_kind='h')
        for i in range(9):
            write(c, ['for the harvest', 'for the river', 'for the corn', 'for the dead', 'for the spring', 'for the light', 'for the land', 'for the fire', 'for the table'][i],
                  960, 200 + i * 92, 64, alpha(P['umber'], 0.8))
    page(ctx, key='pl2')
    for i in range(8):
        write(ctx, '$ ' * 3 + 'Holiday Sale' + ' $' * 3, 960, 210 + i * 100, 70, alpha(P['ribbon'], 0.7))
    scrape(ctx, seg(t, W_(49, 4), W_(49, 7) + 1.0), 260, 90, 1660, 990, under, key='plsc')
    k = seg(t, L(50), L(50) + 1.0)
    if k > 0:  # profit dressed up as the light: a gilded halo frame drops over the page
        glow(ctx, 960, 540, 600, P['gold'], 0.45 * ease(k))

def s_empty_chair(ctx, u, d, t):
    s_table(ctx, u, d, t, empty=True, ribbon_on=False)

# ---------------------------------------------------------------- S07 bridge
CANDLE_OUT = 165.85
SLAM = 166.08

def s_bridge(ctx, u, d, t):
    lit = 1 - seg(t, CANDLE_OUT - 0.15, CANDLE_OUT)
    s_table(ctx, u, d, t, night=True, empty=True, lit=lit, ribbon_on=False)
    # "who got fed": a soft spotlight on the empty plate
    k = seg(t, L(56) - 0.3, L(56) + 0.8)
    if k > 0:
        ctx.save(); ctx.set_source_rgba(0.05, 0.06, 0.1, 0.35 * ease(k)); ctx.paint(); ctx.restore()
        glow(ctx, 1360, 712, 220, P['cream'], 0.35 * ease(k) * lit)
    if lit < 1:
        ctx.save(); ctx.set_source_rgba(0.04, 0.05, 0.08, 0.85 * (1 - lit)); ctx.paint(); ctx.restore()

# ---------------------------------------------------------------- S08 final hook
def big_land(ctx, t, k):
    vgrad(ctx, [(0, mix(P['sky'], P['gold'], 0.2)), (1, P['skyw'])], key='bls')
    pr.cloud(ctx, 400, 180, 1.4, key='blc1'); pr.cloud(ctx, 1500, 140, 1.1, key='blc2')
    pr.hill(ctx, 520, 50, mix(P['hill'], P['slate'], 0.3), key='blh1', freq=0.7)
    pr.hill(ctx, 640, 40, P['hill'], key='blh2', phase=1.0)
    pr.hill(ctx, 780, 30, P['sage'], key='blh3', phase=2.1)
    for i, (x, y, s) in enumerate(((300, 640, 0.5), (700, 560, 0.35), (1250, 600, 0.45), (1650, 700, 0.6))):
        pr.house(ctx, x, y, s, key=f'blhs{i}')
    pr.tree(ctx, 1500, 760, 1.0, key='blt', sway=math.sin(t))
    pts = []
    for i in range(120):
        u = i / 119
        pts.append((lerp(-100, 2000, u), 700 + 180 * math.sin(u * 9 + 1) * (0.4 + 0.6 * u) - 100 * u))
    n = max(2, int(len(pts) * clamp(k)))
    pr.ribbon(ctx, pts[:n], w=16, key='blr')

def s_final(ctx, u, d, t):
    k = seg(t, SLAM, 191.5)
    big_land(ctx, t, k)
    # each male answer: a fast flash of what it cost, ribbon-red tint, then back to the land
    for mi, n in ((60, 0), (62, 3), (64, 2)):
        a, b = L(mi) - 0.05, L(mi) + 1.0
        if a <= t < b:
            hook_bg(ctx, False, f'fh{n}')
            cost(ctx, n, t, False, seg(t, a, b))
    fl = 1 - seg(t, SLAM, SLAM + 0.25)
    if fl > 0:
        ctx.save(); ctx.set_source_rgba(*alpha(P['cream'], 0.9 * fl)); ctx.paint(); ctx.restore()

def s_written(ctx, u, d, t):
    # "now you wrote it down": a hand writes the real story in a plain notebook
    wash(ctx, mix(P['wood'], P['umber'], 0.2), -100, -100, W + 100, H + 100, key='wrd', tex_kind='d')
    fill(ctx, rect_pts(360, 110, 1200, 760), P['cream'], key='wrp', line=LINE, lw=2, curved=False, tex_kind='h')
    lines = ['who set the table', 'who wrote the prayer', 'who paid the price', 'who got fed']
    tipx, tipy = 960, 300
    for i, txt in enumerate(lines):
        a = 0.1 + i * 1.1
        p = seg(u, a, a + 1.0)
        adv = write(ctx, txt, 960, 270 + i * 145, 96, LINE, prog=p)
        if 0 < p < 1:
            tipx, tipy = 960 - adv / 2 + adv * p, 270 + i * 145
    pr.ribbon(ctx, [(380, 840), (900, 825), (1540, 845)], w=10, key='wrr')
    pr.quill(ctx, tipx, tipy, 0.9, rot=0.55, key='wrq')

# ---------------------------------------------------------------- S09 outro
def s_outro_table(ctx, u, d, t):
    # dawn: the family has turned to the window; the ribbon lies loose as one thread
    vgrad(ctx, [(0, mix(P['wall'], P['cream'], 0.2)), (1, P['wall'])], key='otw')
    k = seg(u, 0, d)
    pr.window(ctx, 760, 140, 400, 380, mix(P['rose'], P['gold'], 0.3 + 0.3 * k), key='otwin')
    glow(ctx, 960, 330, 600, P['gold'], 0.3 + 0.2 * k)
    fill(ctx, rect_pts(-200, 760, W + 400, 600), mix(P['wood'], P['umber'], 0.3), key='otfl', curved=False)
    pr.table(ctx, 960, 700, 1300, 46, key='ott', cloth=mix(P['cream'], P['paper'], 0.5))
    for i, (sx, col, kid) in enumerate(((470, 'sage', False), (720, 'ochre', True), (1200, 'slate', True), (1450, 'rose', False))):
        pr.chair(ctx, sx, 860, 1.0, key=f'och{i}')
        pr.person(ctx, sx, 760, 1.0, coat=P[col], facing=0, seated=True, key=f'ofam{i}', kid=kid, breathe=math.sin(t * 1.5 + i))
    pts = [(300 + i * 22, 690 + 8 * math.sin(i * 0.5 + 0.3 * math.sin(t))) for i in range(60)]
    pr.ribbon(ctx, pts, w=5, key='otr')

def s_standing(ctx, u, d, t):
    # "the truth is still standing": a lone standing stone on a hill at sunrise, the thread leading to it
    k = seg(u, 0, d)
    vgrad(ctx, [(0, mix(P['sky'], P['rose'], 0.4)), (0.7, mix(P['gold'], P['cream'], 0.5)), (1, P['cream'])], key='sts')
    glow(ctx, 1300, 620, 500, P['gold'], 0.4 + 0.2 * k)
    pr.hill(ctx, 640, 30, mix(P['hill'], P['slate'], 0.3), key='sth1')
    pr.hill(ctx, 760, 70, P['sage'], key='sth2', freq=0.5, phase=0.3)
    fill(ctx, [(1180, 700), (1200, 420), (1260, 380), (1320, 420), (1330, 700)], P['grey'], key='stone', line=LINE, lw=2, shade=(1, 0, 0.35))
    pts = [(lerp(-100, 1250, i / 59), 1000 - 300 * (i / 59) + 30 * math.sin(i * 0.4)) for i in range(60)]
    draw_ribbon_partial(ctx, pts, seg(u, 0, 4), w=6, key='str')
    pr.grass(ctx, -100, W + 100, 1050, P['hill2'], n=80, key='stg', sway=math.sin(t))

def s_end(ctx, u, d, t):
    wash(ctx, P['paper'], -100, -100, W + 100, H + 100, key='end')
    # the loose thread on cream paper, like the opening card, then the title returns
    pts = [(300 + i * 22, 640 + 40 * math.sin(i * 0.25 + 0.5 * math.sin(t * 0.7))) for i in range(60)]
    pr.ribbon(ctx, pts, w=5, key='endr')
    write(ctx, 'Take the Bow Off', W / 2, 460, 140, P['line'], prog=seg(u, 3.0, 6.0))
    for b in [bt for bt in BEATS if t - 0.4 < bt <= t]:
        pass

# ---------------------------------------------------------------- the shot list
def cam(z0=1.0, z1=1.06, x0=0, y0=0, x1=0, y1=0):
    return (z0, z1, x0, y0, x1, y1)

V1 = [L(i) - 0.15 for i in range(2, 14)]
SHOTS = [
    (0.0, 15.0, s_title, cam(1.0, 1.04), 'cut'),
    (15.0, 23.2, s_house, cam(1.0, 1.1, 0, 0, 0, 40), 'fade'),
    (23.2, L(2) - 0.15, s_intro_table, cam(1.0, 1.14, 0, 0, 0, -20), 'fade'),
    (L(2) - 0.15, L(4) - 0.15, s_1621, cam(1.06, 1.0, -30, 0, 30, 0), 'cut'),
    (L(4) - 0.15, L(6) - 0.15, s_treaty, cam(1.0, 1.08), 'cut'),
    (L(6) - 0.15, L(7) - 0.15, s_parley, cam(1.0, 1.05, 20, 0, -20, 0), 'cut'),
    (L(7) - 0.15, L(8) - 0.15, s_fuse, cam(1.0, 1.05), 'cut'),
    (L(8) - 0.15, L(9) - 0.15, s_ledger, cam(1.0, 1.1), 'cut'),
    (L(9) - 0.15, L(10) - 0.15, s_postcard_wall, cam(1.1, 1.0), 'fade'),
    (L(10) - 0.15, L(12) - 0.15, s_quill, cam(1.0, 1.08), 'cut'),
    (L(12) - 0.15, L(13) - 0.15, s_war, cam(1.04, 1.0), 'cut'),
    (L(13) - 0.15, L(14) - 0.25, s_shrine, cam(1.0, 1.1), 'fade'),
    (L(14) - 0.25, L(22) - 0.1, make_hook('hook1', False), cam(1.0, 1.0), 'cut'),
    (L(22) - 0.1, L(24) + 2.0, s_tag, cam(1.0, 1.08), 'cut'),
    (L(24) + 2.0, L(25) - 0.15, s_snow_drift, cam(1.0, 1.0), 'fade'),
    (L(25) - 0.15, L(27) - 0.15, s_bishop, cam(1.0, 1.08), 'fade'),
    (L(27) - 0.15, L(28) - 0.15, s_ship, cam(1.0, 1.05), 'cut'),
    (L(28) - 0.15, L(29) - 0.15, s_pipe_sleigh, cam(1.0, 1.06), 'cut'),
    (L(29) - 0.15, L(31) - 0.15, s_redsuit, cam(1.0, 1.04), 'cut'),
    (L(31) - 0.15, L(33) - 0.15, s_tooth, cam(1.0, 1.08), 'cut'),
    (L(33) - 0.15, L(35) - 0.25, s_machine, cam(1.0, 1.06), 'cut'),
    (L(35) - 0.25, L(43) - 0.15, make_hook('hook2', True), cam(1.0, 1.0), 'cut'),
    (L(43) - 0.15, L(45) - 0.15, s_calendar, cam(1.0, 1.06), 'cut'),
    (L(45) - 0.15, L(47) - 0.15, s_samhain, cam(1.0, 1.06), 'cut'),
    (L(47) - 0.15, L(48) - 0.15, s_lace, cam(1.0, 1.04), 'cut'),
    (L(48) - 0.15, L(49) - 0.15, s_bunny, cam(1.0, 1.04), 'cut'),
    (L(49) - 0.15, L(51) - 0.15, s_palimpsest, cam(1.0, 1.06), 'cut'),
    (L(51) - 0.15, L(53) - 0.15, s_empty_chair, cam(1.0, 1.1), 'fade'),
    (L(53) - 0.15, SLAM, s_bridge, cam(1.0, 1.28, 0, 0, 220, 60), 'fade'),
    (SLAM, L(65) - 0.15, s_final, cam(1.0, 1.08), 'cut'),
    (L(65) - 0.15, L(67) - 0.3, s_written, cam(1.0, 1.06), 'cut'),
    (L(67) - 0.3, L(69) - 0.3, s_outro_table, cam(1.0, 1.08), 'fade'),
    (L(69) - 0.3, L(70) + 1.0, s_standing, cam(1.0, 1.1), 'fade'),
    (L(70) + 1.0, 232.4, s_end, cam(1.03, 1.0), 'fade'),
]
