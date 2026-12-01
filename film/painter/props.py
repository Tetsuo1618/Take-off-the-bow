# props.py - reusable painted things: ribbon, bow, gift box, The Hand, people, table, candle, landscape bits.
import math
import cairo
from paint import (P, W, H, fill, stroke, smooth, poly, ellipse_pts, rect_pts, glow, mix, alpha, rng,
                   hash01, lerp, ease, ease_out, clamp, vgrad, wash)

LINE = P['line']

# ================= landscape =================
def sky(ctx, top, bottom, key='sky'):
    vgrad(ctx, [(0, top), (1, bottom)], key=key)

def cloud(ctx, x, y, s, color=None, key='c'):
    color = color or P['cloud']
    r = rng('cloud', key)
    for i in range(6):
        cx = x + (i - 2.5) * 55 * s + r.normal() * 10 * s
        cy = y - abs(math.sin(i / 5 * math.pi)) * 30 * s + r.normal() * 6 * s
        fill(ctx, ellipse_pts(cx, cy, (60 + r.random() * 40) * s, (30 + r.random() * 18) * s, 24), alpha(color, 0.9),
             key=f'{key}{i}', tex_kind='h', texture=0.8, wob=2)

def hill(ctx, y_base, amp, color, key='h', x0=-300, x1=W + 300, freq=1.0, phase=0.0, line=None, bottom=H + 300):
    pts = []
    n = 40
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = y_base - amp * 1.8 * (0.6 * math.sin(i / n * 3.1 * freq + phase) + 0.3 * math.sin(i / n * 7.3 * freq + phase * 2) + 0.1 * math.sin(i / n * 13.0 + phase * 3))
        pts.append((x, y))
    pts += [(x1, bottom), (x0, bottom)]
    fill(ctx, pts, color, key=key, tex_kind='d', texture=1.0, wob=0, curved=False, line=line, lw=1.6)

def grass(ctx, x0, x1, y, color, n=60, h=26, key='g', sway=0.0):
    r = rng('grass', key)
    for i in range(n):
        x = x0 + (x1 - x0) * r.random()
        hh = h * (0.5 + r.random())
        lean = (r.random() - 0.5) * 10 + sway * 8
        stroke(ctx, [(x, y + r.random() * 20), (x + lean * 0.5, y - hh * 0.5), (x + lean, y - hh)], color, lw=1.4, key=f'{key}{i}', wob=0)

def tree(ctx, x, y, s, color=None, key='t', sway=0.0):
    color = color or P['hill2']
    stroke(ctx, [(x, y), (x - 6 * s, y - 70 * s), (x + 4 * s + sway * 6, y - 140 * s)], P['wood'], lw=12 * s, key=key + 'tr')
    stroke(ctx, [(x - 3 * s, y - 80 * s), (x - 45 * s + sway * 6, y - 130 * s)], P['wood'], lw=6 * s, key=key + 'b1')
    stroke(ctx, [(x + 2 * s, y - 100 * s), (x + 50 * s + sway * 8, y - 150 * s)], P['wood'], lw=5 * s, key=key + 'b2')
    r = rng('tree', key)
    for i in range(7):
        cx = x + (r.random() - 0.5) * 140 * s + sway * 10
        cy = y - 150 * s - r.random() * 80 * s
        fill(ctx, ellipse_pts(cx, cy, 55 * s, 40 * s, 22), alpha(mix(color, P['ink'], 0.1 * (i % 3)), 0.92),
             key=f'{key}l{i}', tex_kind='d', wob=4 * s)

# ================= ribbon & bow =================
def ribbon(ctx, pts, w=14, color=None, key='rb', a=1.0):
    """A painted satin ribbon along a polyline: dark underside, red body, light sheen."""
    color = color or P['ribbon']
    if len(pts) < 2:
        return
    stroke(ctx, [(x + 1.5, y + 2) for x, y in pts], alpha(mix(color, (0.15, 0.02, 0.02, 1), 0.55), 0.7 * a), lw=w + 3, key=key + 'u', wob=0)
    stroke(ctx, pts, alpha(color, a), lw=w, key=key, wob=0)
    stroke(ctx, [(x - w * 0.18, y - w * 0.22) for x, y in pts], alpha(mix(color, (1, 0.85, 0.8, 1), 0.45), 0.55 * a), lw=max(1.2, w * 0.22), key=key + 'h', wob=0)

def bow(ctx, x, y, s=1.0, untie=0.0, color=None, key='bow', rot=0.0, a=1.0):
    """A tied bow. untie 0 = tight bow, 1 = loops gone, tails pulled out flat to the right."""
    color = color or P['ribbon']
    k = ease(untie)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    loop = 1 - k
    if loop > 0.02:
        for side in (-1, 1):
            pts = []
            for i in range(28):
                a_ = i / 27 * 2 * math.pi
                px = side * (55 * loop) * (1 - math.cos(a_)) * 0.5 * 1.6
                py = -26 * loop * math.sin(a_) - 8 * loop * (1 - math.cos(a_))
                pts.append((px, py))
            fill(ctx, pts, alpha(color, a), key=f'{key}l{side}', tex_kind='d', texture=0.7, line=alpha(mix(color, LINE, 0.6), a), lw=1.6, wob=0.6)
            fill(ctx, ellipse_pts(side * 50 * loop, -12 * loop, 16 * loop, 8 * loop, 16), alpha(mix(color, (0.2, 0, 0, 1), 0.35), 0.6 * a), key=f'{key}in{side}', texture=0, wob=0.3)
    # tails: hang down when tied, sweep right when untied
    for side, off in ((-1, -0.3), (1, 0.35)):
        tail = []
        for i in range(12):
            u = i / 11
            tx_t = side * 18 * u + math.sin(u * 3 + off) * 10
            ty_t = 20 + 80 * u
            tx_u = 30 + 260 * u + side * 10
            ty_u = 6 * math.sin(u * 5 + off) + side * 8
            tail.append((lerp(tx_t, tx_u, k), lerp(ty_t, ty_u, k)))
        ribbon(ctx, tail, w=16, color=color, key=f'{key}t{side}', a=a)
    fill(ctx, ellipse_pts(0, 0, 15 * (1 - 0.5 * k), 13 * (1 - 0.5 * k), 18), alpha(mix(color, (0.3, 0, 0, 1), 0.2), a), key=key + 'k', texture=0.6, line=alpha(LINE, a * 0.8), lw=1.5)
    ctx.restore()

def gift(ctx, x, y, w, h, color, untie=0.0, open_=0.0, s=1.0, key='gift', rcolor=None):
    """A wrapped box (x,y = bottom centre). Lid lifts off with open_."""
    rcolor = rcolor or P['ribbon']
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, rect_pts(-w / 2, -h, w, h), color, key=key + 'b', line=LINE, lw=2, shade=(1, 0, 0.25), curved=False, wob=1.2)
    band = 1 - ease(clamp(untie * 1.4))
    if band > 0:
        fill(ctx, rect_pts(-9, -h, 18, h), alpha(rcolor, band), key=key + 'rv', texture=0.5, curved=False, wob=0.5)
    lid_y = -h - ease_out(open_) * 260
    lid_r = open_ * 0.5
    ctx.save(); ctx.translate(0, lid_y); ctx.rotate(lid_r)
    fill(ctx, rect_pts(-w / 2 - 12, -38, w + 24, 38), mix(color, P['cream'], 0.12), key=key + 'l', line=LINE, lw=2, curved=False, wob=1.2)
    if band > 0:
        fill(ctx, rect_pts(-9, -38, 18, 38), alpha(rcolor, band), key=key + 'rl', texture=0.5, curved=False, wob=0.5)
    ctx.restore()
    if open_ < 0.05:
        bow(ctx, 0, -h - 40, 0.9, untie=untie, color=rcolor, key=key + 'bow')
    ctx.restore()

# ================= The Hand (CH-01): enters from frame right =================
def hand(ctx, x, y, s=1.0, grip=0.0, rot=0.0, sleeve=None, key='hand', skin=None, cuff=None, flip=False):
    """Right hand reaching LEFT; (x,y) = fingertip pinch point. Sleeve runs off to the right."""
    skin = skin or P['skin']; sleeve = sleeve or P['umber']; cuff = cuff or P['cream']
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    if flip:
        ctx.scale(-s, s)
    else:
        ctx.scale(s, s)
    # sleeve
    fill(ctx, [(150, -55), (900, -90), (900, 110), (150, 70)], sleeve, key=key + 'sl', line=LINE, lw=2, shade=(0, 1, 0.3), curved=False)
    fill(ctx, [(120, -50), (170, -56), (172, 74), (122, 66)], cuff, key=key + 'cf', line=LINE, lw=2, curved=False)
    # palm
    palm = [(0, -30), (40, -48), (100, -46), (128, -36), (130, 40), (100, 58), (60, 56), (20, 30)]
    fill(ctx, palm, skin, key=key + 'p', line=LINE, lw=2, shade=(0, 1, 0.18))
    # fingers (index + middle reach to the pinch point, others curl)
    g = clamp(grip)
    fingers = [(-8, -18, 0), (0, -2, 1), (10, 14, 2), (22, 30, 3)]
    for fx, fy, i in fingers:
        L = (70 if i < 2 else 60) * (1 - 0.45 * g * (i >= 1))
        ang = math.pi + (0.08 * i - 0.1) + g * 0.5 * (i >= 1)
        bx, by = 30 + fx * 0.3, fy * 0.8 - 20 + i * 14
        ex, ey = bx + math.cos(ang) * L, by + math.sin(ang) * L
        stroke(ctx, [(bx, by), ((bx + ex) / 2, (by + ey) / 2 - 3), (ex, ey)], LINE, lw=19, key=f'{key}fo{i}', wob=0)
        stroke(ctx, [(bx, by), ((bx + ex) / 2, (by + ey) / 2 - 3), (ex, ey)], skin, lw=15.5, key=f'{key}f{i}', wob=0)
    # thumb under, meeting the index tip
    tx, ty = -6 + 20 * g, 26 - 20 * g
    stroke(ctx, [(70, 30), (40, 40), (tx + 6, ty)], LINE, lw=20, key=key + 'tho', wob=0)
    stroke(ctx, [(70, 30), (40, 40), (tx + 6, ty)], skin, lw=16.5, key=key + 'th', wob=0)
    ctx.restore()

# ================= people (no facial likeness: simple painted heads) =================
def person(ctx, x, y, s=1.0, coat=None, hair=None, skin=None, key='p', facing=0, seated=False, head_turn=0.0, breathe=0.0, kid=False):
    """Simple storybook figure, (x,y) = feet (or seat if seated). facing: -1 left, 0 back, 1 right."""
    coat = coat or P['sage']; hair = hair or P['umber']; skin = skin or P['skin']
    sc = s * (0.72 if kid else 1.0)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    by = -breathe * 2
    if not seated:
        for lx in (-14, 14):
            fill(ctx, [(lx - 8, 0), (lx - 7, -125), (lx + 7, -125), (lx + 8, 0)], mix(P['umber'], LINE, 0.2), key=f'{key}leg{lx}', curved=False, line=LINE, lw=1.6)
            fill(ctx, ellipse_pts(lx + 4, -2, 14, 7, 12), LINE, key=f'{key}ft{lx}', texture=0, wob=0.3)
        body_y0 = -120
    else:
        body_y0 = 0
    body = [(-48, body_y0 + by), (-40, body_y0 - 110 + by), (-26, body_y0 - 150 + by), (26, body_y0 - 150 + by), (40, body_y0 - 110 + by), (48, body_y0 + by)]
    fill(ctx, body, coat, key=key + 'b', line=LINE, lw=2, shade=(1, 0, 0.25))
    hy = body_y0 - 190 + by
    fill(ctx, [(-10, hy + 30), (10, hy + 30), (10, hy + 48), (-10, hy + 48)], mix(skin, P['skin2'], 0.4), key=key + 'n', curved=False, wob=0.5)
    hx = head_turn * 6
    fill(ctx, ellipse_pts(hx, hy, 30, 36, 28), skin, key=key + 'hd', line=LINE, lw=2, shade=(-facing or 1, 0, 0.18))
    # hair: from behind covers the head; side view covers back half
    if facing == 0:
        fill(ctx, ellipse_pts(hx, hy - 4, 32, 36, 28), hair, key=key + 'hr', line=LINE, lw=1.6)
    else:
        f = facing
        pts = [(hx - f * 32, hy + 10), (hx - f * 30, hy - 20), (hx - f * 6, hy - 40), (hx + f * 24, hy - 30), (hx + f * 30, hy - 12), (hx + f * 4, hy - 18), (hx - f * 8, hy + 22)]
        fill(ctx, pts, hair, key=key + 'hr', line=LINE, lw=1.6)
        # closed, simple eye and cheek, storybook-minimal
        ctx.save(); ctx.set_source_rgba(*LINE); ctx.arc(hx + f * 16, hy - 2, 2.6, 0, 6.3); ctx.fill(); ctx.restore()
        fill(ctx, ellipse_pts(hx + f * 18, hy + 12, 7, 4, 12), alpha(P['rose'], 0.5), key=key + 'ck', texture=0, wob=0.2)
    ctx.restore()

# ================= interior bits =================
def table(ctx, x, y, w, h=40, color=None, key='tbl', cloth=None):
    color = color or P['wood']
    fill(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 20, y + h), (x - w / 2 + 20, y + h)], color, key=key, line=LINE, lw=2, curved=False, shade=(0, 1, 0.25))
    if cloth:
        fill(ctx, [(x - w / 2 + 10, y - 2), (x + w / 2 - 10, y - 2), (x + w / 2 - 6, y + h + 30), (x - w / 2 + 6, y + h + 30)], cloth, key=key + 'cl', line=LINE, lw=1.6, curved=False)
    for lx in (x - w / 2 + 50, x + w / 2 - 50):
        fill(ctx, rect_pts(lx - 10, y + h, 20, 220), mix(color, LINE, 0.2), key=f'{key}lg{lx}', line=LINE, lw=1.6, curved=False)

def chair(ctx, x, y, s=1.0, key='ch', color=None):
    color = color or P['wood2']
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for lx in (-40, 40):
        fill(ctx, rect_pts(lx - 6, -260, 12, 260), color, key=f'{key}p{lx}', line=LINE, lw=1.6, curved=False)
    for ry in (-250, -200, -150):
        fill(ctx, rect_pts(-40, ry, 80, 10), color, key=f'{key}r{ry}', line=LINE, lw=1.4, curved=False)
    fill(ctx, rect_pts(-50, -110, 100, 16), mix(color, LINE, 0.15), key=key + 's', line=LINE, lw=1.6, curved=False)
    ctx.restore()

def candle(ctx, x, y, s=1.0, lit=1.0, t=0.0, key='cd'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, rect_pts(-9, -70, 18, 70), P['cream'], key=key, line=LINE, lw=1.4, curved=False)
    fill(ctx, ellipse_pts(0, 0, 26, 8, 20), P['gold'], key=key + 'hold', line=LINE, lw=1.4)
    if lit > 0.01:
        fl = 1 + 0.08 * math.sin(t * 23) + 0.05 * math.sin(t * 37)
        glow(ctx, 0, -90, 120 * lit, P['ochre'], 0.45 * lit)
        fill(ctx, [(0, -110 * fl), (8, -86), (0, -74), (-8, -86)], alpha(mix(P['gold'], P['cream'], 0.5), lit), key=key + 'fl', texture=0, wob=0.5)
    else:
        # thin smoke curl after it goes out
        stroke(ctx, [(0, -74), (6, -100), (-4, -130), (5, -160)], alpha(P['grey'], 0.5), lw=2, key=key + 'sm')
    ctx.restore()

def plate(ctx, x, y, s=1.0, key='pl', food=None):
    fill(ctx, ellipse_pts(x, y, 70 * s, 22 * s, 30), P['cream'], key=key, line=LINE, lw=1.6)
    fill(ctx, ellipse_pts(x, y, 46 * s, 13 * s, 26), mix(P['cream'], P['grey'], 0.2), key=key + 'i', texture=0.5, wob=0.5)
    if food:
        fill(ctx, ellipse_pts(x, y - 8 * s, 30 * s, 14 * s, 20), food, key=key + 'f', line=LINE, lw=1.2)

def roast(ctx, x, y, s=1.0, key='rs'):
    fill(ctx, ellipse_pts(x, y + 10 * s, 140 * s, 30 * s, 30), P['cream'], key=key + 'pl', line=LINE, lw=1.6)
    fill(ctx, ellipse_pts(x, y - 30 * s, 105 * s, 62 * s, 30), mix(P['ochre'], P['umber'], 0.35), key=key, line=LINE, lw=2, shade=(0, 1, 0.35))
    fill(ctx, ellipse_pts(x - 30 * s, y - 55 * s, 40 * s, 18 * s, 18), alpha(P['cream'], 0.35), key=key + 'hl', texture=0, wob=1)

def window(ctx, x, y, w, h, outside, key='win'):
    fill(ctx, rect_pts(x - 10, y - 10, w + 20, h + 20), P['wood'], key=key + 'f', line=LINE, lw=2, curved=False)
    fill(ctx, rect_pts(x, y, w, h), outside, key=key + 'g', tex_kind='h', line=LINE, lw=1.6, curved=False)
    stroke(ctx, [(x + w / 2, y), (x + w / 2, y + h)], P['wood'], lw=8, key=key + 'm1', wob=0)
    stroke(ctx, [(x, y + h / 2), (x + w, y + h / 2)], P['wood'], lw=8, key=key + 'm2', wob=0)

# ================= objects =================
def coin(ctx, x, y, r=22, key='co', tilt=1.0):
    fill(ctx, ellipse_pts(x, y, r * abs(tilt) + 2, r, 22), P['gold'], key=key, line=LINE, lw=1.4, shade=(1, 1, 0.3))
    fill(ctx, ellipse_pts(x, y, r * 0.6 * abs(tilt) + 1, r * 0.6, 18), alpha(mix(P['gold'], P['cream'], 0.3), 0.6), key=key + 'i', texture=0, wob=0.3)

def banknote(ctx, x, y, s=1.0, rot=0.0, key='bn'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    fill(ctx, rect_pts(-80, -38, 160, 76), P['cash'], key=key, line=LINE, lw=1.6, curved=False)
    fill(ctx, ellipse_pts(0, 0, 22, 26, 20), mix(P['cash'], P['green'], 0.5), key=key + 'o', line=LINE, lw=1.2)
    ctx.restore()

def book(ctx, x, y, w, h, key='bk', page=None, ink_lines=8, red=0.0, t=0.0):
    """Open ledger seen from above. red 0..1 spreads a red stain over the right page."""
    page = page or P['cream']
    fill(ctx, rect_pts(x - w / 2 - 14, y - h / 2 - 10, w + 28, h + 24), P['umber'], key=key + 'cv', line=LINE, lw=2, curved=False)
    for side in (-1, 1):
        px = x + (side - 1) * w / 4 + (0 if side < 0 else 0)
        fill(ctx, rect_pts(x - w / 2 if side < 0 else x, y - h / 2, w / 2, h), page, key=f'{key}pg{side}', line=LINE, lw=1.4, curved=False, tex_kind='h')
        for i in range(ink_lines):
            ly = y - h / 2 + 40 + i * (h - 70) / ink_lines
            lx0 = (x - w / 2 + 30) if side < 0 else (x + 30)
            r = rng(key, side, i)
            stroke(ctx, [(lx0, ly), (lx0 + (w / 2 - 70) * (0.5 + 0.5 * r.random()), ly)], alpha(P['line'], 0.55), lw=2, key=f'{key}l{side}{i}', wob=1.5, curved=False)
        stroke(ctx, [(x + (w / 2 - 70 if side > 0 else -70), y - h / 2 + 20), (x + (w / 2 - 70 if side > 0 else -70), y + h / 2 - 20)], alpha(P['ribbon'], 0.5), lw=1.5, key=f'{key}c{side}', wob=0.5)
    if red > 0:
        ctx.save()
        ctx.rectangle(x, y - h / 2, w / 2, h); ctx.clip()
        rr = rng(key, 'stain')
        for i in range(9):
            cx = x + 40 + rr.random() * (w / 2 - 80); cy = y - h / 2 + 40 + rr.random() * (h - 80)
            rad = (60 + rr.random() * 120) * ease_out(clamp(red * 1.3 - i * 0.05))
            if rad > 1:
                fill(ctx, ellipse_pts(cx, cy, rad, rad * 0.8, 26), alpha(P['ribbon'], 0.55), key=f'{key}st{i}', texture=0.8, wob=6)
        ctx.restore()

def quill(ctx, x, y, s=1.0, rot=-0.6, key='q'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    stroke(ctx, [(0, 0), (0, -260)], LINE, lw=3, key=key + 's', wob=0)
    pts = [(0, -40), (-22, -100), (-26, -180), (-10, -250), (0, -268), (14, -230), (18, -150), (10, -80)]
    fill(ctx, pts, P['cream'], key=key, line=LINE, lw=1.6)
    ctx.restore()

def scroll(ctx, x, y, w, h, key='sc', color=None):
    color = color or P['cream']
    fill(ctx, rect_pts(x - w / 2, y - h / 2, w, h), color, key=key, line=LINE, lw=1.8, curved=False, tex_kind='h')
    for e in (-1, 1):
        fill(ctx, ellipse_pts(x, y + e * h / 2, w / 2 + 6, 14, 24), mix(color, P['umber'], 0.25), key=f'{key}e{e}', line=LINE, lw=1.6)

def frame_pic(ctx, x, y, w, h, key='fr', inner=None):
    fill(ctx, rect_pts(x - w / 2 - 22, y - h / 2 - 22, w + 44, h + 44), P['gold'], key=key, line=LINE, lw=2, curved=False, shade=(1, 1, 0.3))
    ctx.save(); ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.clip()
    if inner:
        inner(ctx, x - w / 2, y - h / 2, w, h)
    ctx.restore()
    ctx.save(); ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.set_source_rgba(*LINE); ctx.set_line_width(2); ctx.stroke(); ctx.restore()

def statue(ctx, x, y, s=1.0, key='stt', color=None):
    color = color or P['gold']
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, rect_pts(-110, -120, 220, 120), P['grey'], key=key + 'pd', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
    fill(ctx, rect_pts(-130, -140, 260, 24), mix(P['grey'], P['cream'], 0.2), key=key + 'pt', line=LINE, lw=2, curved=False)
    # a generic robed figure with a raised arm (no likeness)
    fill(ctx, [(-50, -140), (-40, -330), (-22, -370), (22, -370), (40, -330), (55, -140)], color, key=key + 'b', line=LINE, lw=2, shade=(1, 0, 0.35))
    fill(ctx, ellipse_pts(0, -400, 28, 34, 24), color, key=key + 'h', line=LINE, lw=2, shade=(1, 0, 0.3))
    stroke(ctx, [(30, -350), (70, -420), (80, -500)], LINE, lw=20, key=key + 'ao', wob=0)
    stroke(ctx, [(30, -350), (70, -420), (80, -500)], color, lw=16, key=key + 'a', wob=0)
    ctx.restore()

def ship(ctx, x, y, s=1.0, rock=0.0, key='sh'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rock * 0.05); ctx.scale(s, s)
    fill(ctx, [(-220, -40), (220, -60), (170, 40), (-170, 40)], P['wood'], key=key + 'h', line=LINE, lw=2, curved=False, shade=(0, 1, 0.35))
    for mx, mh in ((-70, 300), (60, 360)):
        stroke(ctx, [(mx, -40), (mx, -40 - mh)], LINE, lw=6, key=f'{key}m{mx}', wob=0)
        fill(ctx, [(mx + 6, -60 - mh * 0.95), (mx + 130, -40 - mh * 0.75), (mx + 120, -80), (mx + 6, -70)], P['cream'], key=f'{key}s{mx}', line=LINE, lw=1.6, shade=(1, 0, 0.2))
    ctx.restore()

def sleigh(ctx, x, y, s=1.0, key='sl', color=None):
    color = color or P['ink']
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, [(-120, -70), (80, -70), (110, -120), (130, -110), (100, -20), (-110, -20)], color, key=key, curved=False, wob=1)
    stroke(ctx, [(-140, 0), (120, 0), (150, -30)], color, lw=6, key=key + 'r', wob=0)
    for i in range(3):
        px = 200 + i * 120
        fill(ctx, [(px - 50, -40), (px + 40, -50), (px + 60, -80), (px + 70, -60), (px + 40, -20), (px - 40, -20)], color, key=f'{key}d{i}', wob=1)
        stroke(ctx, [(px + 60, -80), (px + 70, -120), (px + 85, -130)], color, lw=4, key=f'{key}an{i}', wob=0)
    ctx.restore()

def pipe(ctx, x, y, s=1.0, key='pp', smoke_t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    stroke(ctx, [(-160, -10), (-40, 0), (0, 0)], P['wood'], lw=12, key=key + 's', wob=0)
    fill(ctx, [(0, -70), (60, -70), (55, 20), (5, 20)], P['wood2'], key=key + 'b', line=LINE, lw=2, curved=False, shade=(1, 0, 0.3))
    for i in range(4):
        u = (smoke_t * 0.5 + i / 4) % 1
        fill(ctx, ellipse_pts(30 + math.sin(u * 6 + i) * 30, -90 - u * 260, 24 + u * 40, 14 + u * 20, 18), alpha(P['cloud'], 0.6 * (1 - u)), key=f'{key}sm{i}', texture=0.5, wob=2)
    ctx.restore()

def mouse(ctx, x, y, s=1.0, key='ms', step=0.0, facing=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    stroke(ctx, [(-60, -10), (-110, -30 + math.sin(step * 6) * 10), (-150, -10)], P['skin2'], lw=4, key=key + 'tl', wob=0)
    fill(ctx, ellipse_pts(0, -30, 62, 34, 26), P['grey'], key=key + 'b', line=LINE, lw=1.6, shade=(0, 1, 0.3))
    fill(ctx, ellipse_pts(58, -38, 28, 22, 22), P['grey'], key=key + 'h', line=LINE, lw=1.6)
    fill(ctx, ellipse_pts(48, -62, 15, 17, 16), mix(P['grey'], P['rose'], 0.4), key=key + 'e', line=LINE, lw=1.4)
    ctx.save(); ctx.set_source_rgba(*LINE); ctx.arc(70, -42, 3, 0, 6.3); ctx.fill(); ctx.arc(86, -34, 3.5, 0, 6.3); ctx.fill(); ctx.restore()
    for i, lx in enumerate((-30, 30)):
        ph = math.sin(step * 2 * math.pi + i * math.pi) * 8
        stroke(ctx, [(lx, -6), (lx + ph, 4)], LINE, lw=4, key=f'{key}l{i}', wob=0)
    ctx.restore()

def tooth(ctx, x, y, s=1.0, key='th'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, [(-24, -30), (24, -30), (22, 0), (12, 28), (4, 6), (-4, 6), (-12, 28), (-22, 0)], P['cream'], key=key, line=LINE, lw=1.6)
    ctx.restore()

def fire(ctx, x, y, s=1.0, t=0.0, key='fi'):
    glow(ctx, x, y - 40 * s, 220 * s, P['ochre'], 0.5)
    for i in range(5):
        h = (90 + 30 * math.sin(t * 9 + i * 1.7)) * s
        ox = (i - 2) * 18 * s
        fill(ctx, [(x + ox - 22 * s, y), (x + ox + math.sin(t * 7 + i) * 8 * s, y - h), (x + ox + 22 * s, y)], alpha(mix(P['ribbon'], P['gold'], 0.3 + 0.15 * i), 0.85), key=f'{key}{i}', texture=0.3, wob=1)
    for i in range(3):
        stroke(ctx, [(x - 60 * s + i * 40 * s, y + 6), (x + 60 * s - i * 30 * s, y - 6)], P['wood'], lw=10 * s, key=f'{key}lg{i}', wob=0)

def house(ctx, x, y, s=1.0, key='hs', lit=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill(ctx, rect_pts(-120, -150, 240, 150), P['cream'], key=key + 'w', line=LINE, lw=2, curved=False, shade=(1, 0, 0.25))
    fill(ctx, [(-140, -150), (0, -250), (140, -150)], P['slate'], key=key + 'r', line=LINE, lw=2, curved=False)
    fill(ctx, rect_pts(-30, -80, 60, 80), P['wood'], key=key + 'd', line=LINE, lw=1.6, curved=False)
    for wx in (-85, 55):
        fill(ctx, rect_pts(wx, -120, 34, 34), P['ochre'] if lit else P['slate'], key=f'{key}wn{wx}', line=LINE, lw=1.4, curved=False)
    ctx.restore()
