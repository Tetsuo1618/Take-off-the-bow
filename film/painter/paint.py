# paint.py - the "storybook gouache" brush kit.
# Every scene draws with these helpers so the whole film shares one hand:
#   * fills get a directional crayon/gouache stroke texture (like the reference's pastel skies)
#   * outlines are thin umber ink with a tiny deterministic wobble
#   * the finished frame is multiplied by a cream paper grain and a rough painted border
import math
import cairo
import numpy as np
from scipy import ndimage

W, H = 1920, 1080

# ---------- palette (Style Bible v1.0, plus a few in-between mixes) ----------
def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

P = {
    'paper': hexc('EDE6D6'), 'sage': hexc('9DAE8F'), 'slate': hexc('3E4C66'), 'ochre': hexc('C9A35B'),
    'umber': hexc('5B4632'), 'ink': hexc('26324A'), 'ribbon': hexc('C2262E'), 'cream': hexc('F4EEDC'),
    'sky': hexc('B9C7CF'), 'skyw': hexc('D8DCD2'), 'cloud': hexc('EEEBE0'), 'hill': hexc('8C9C7A'),
    'hill2': hexc('6F8166'), 'field': hexc('B8B27A'), 'corn': hexc('D6BC6A'), 'water': hexc('6F8796'),
    'wood': hexc('7A5A3C'), 'wood2': hexc('94704B'), 'wall': hexc('A8977A'), 'wall2': hexc('8A7A62'),
    'skin': hexc('D9B596'), 'skin2': hexc('B98E6E'), 'gold': hexc('C9A044'), 'night': hexc('2C3850'),
    'night2': hexc('3B4A66'), 'snow': hexc('E6E7E2'), 'grey': hexc('8D8B84'), 'green': hexc('6E8B5C'),
    'cash': hexc('8FA67A'), 'line': hexc('3A2C20'), 'dusk': hexc('C99A78'), 'rose': hexc('D9A79A'),
}

def mix(a, b, k):
    return tuple(a[i] * (1 - k) + b[i] * k for i in range(4))

def alpha(c, a):
    return (c[0], c[1], c[2], a)

# ---------- deterministic randomness ----------
def rng(*key):
    h = 2166136261
    for ch in repr(key):
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return np.random.default_rng(h)

def hash01(*key):
    return float(rng(*key).random())

# ---------- textures (built once per process) ----------
_TEX = {}
_KEEP = []

def _surface_from_rgba(arr):
    # arr: HxWx4 float 0..1 straight alpha -> cairo ARGB32 (premultiplied, BGRA order)
    h, w, _ = arr.shape
    a = arr[..., 3:4]
    pre = np.concatenate([arr[..., 2:3] * a, arr[..., 1:2] * a, arr[..., 0:1] * a, a], axis=2)
    buf = (np.clip(pre, 0, 1) * 255).astype(np.uint8).copy()
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, w * 4)
    _KEEP.append(buf)  # keep the numpy buffer alive as long as the surface
    return surf

def _streaks(size, length, angle_deg, seed):
    r = np.random.default_rng(seed)
    n = r.standard_normal((size, size)).astype(np.float32)
    n = ndimage.gaussian_filter(n, 0.8)
    n = ndimage.rotate(n, angle_deg, reshape=False, mode='wrap')
    n = ndimage.uniform_filter1d(n, length, axis=1, mode='wrap')
    n = ndimage.rotate(n, -angle_deg, reshape=False, mode='wrap')
    n = (n - n.mean()) / (n.std() + 1e-6)
    return n

def tex(kind):
    """Stroke textures used as clipped overlays: 'h' horizontal sky strokes, 'd' diagonal crayon."""
    if kind in _TEX:
        return _TEX[kind]
    S = 768
    ang = {'h': 4, 'd': 35, 'v': 88}[kind]
    n = _streaks(S, 70 if kind == 'h' else 40, ang, {'h': 1, 'd': 2, 'v': 3}[kind])
    # blotchy low-frequency variation so fills are not flat
    low = ndimage.gaussian_filter(np.random.default_rng(7).standard_normal((S, S)), 40, mode='wrap')
    low = low / (np.abs(low).max() + 1e-6)
    light = np.clip(n * 0.5 + low * 0.9, 0, None)
    dark = np.clip(-n * 0.5 - low * 0.9, 0, None)
    lt = np.zeros((S, S, 4), np.float32); lt[..., :3] = 1.0; lt[..., 3] = np.clip(light * 0.13, 0, 0.22)
    dk = np.zeros((S, S, 4), np.float32); dk[..., :3] = (0.18, 0.12, 0.08); dk[..., 3] = np.clip(dark * 0.11, 0, 0.18)
    out = (_surface_from_rgba(lt), _surface_from_rgba(dk))
    _TEX[kind] = out
    return out

def paper_overlay():
    """Full-frame grain + rough painted border, multiplied over the finished frame."""
    if 'paper' in _TEX:
        return _TEX['paper']
    r = np.random.default_rng(11)
    g = r.standard_normal((H, W)).astype(np.float32)
    fine = ndimage.gaussian_filter(g, 0.7)
    fib = ndimage.uniform_filter1d(ndimage.gaussian_filter(r.standard_normal((H, W)).astype(np.float32), 0.6), 9, axis=1)
    low = ndimage.gaussian_filter(r.standard_normal((H // 8, W // 8)).astype(np.float32), 6)
    low = ndimage.zoom(low, 8, order=1)[:H, :W]
    v = 1.0 - 0.045 * fine / fine.std() - 0.03 * fib / fib.std() - 0.05 * low / (np.abs(low).max() + 1e-6)
    # rough scratchy border, like the reference's torn painted edge
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy])
    edge_noise = ndimage.gaussian_filter(r.standard_normal((H, W)).astype(np.float32), 3) * 9
    e = np.clip((d + edge_noise - 6) / 22, 0, 1)
    v = v * (0.72 + 0.28 * e)
    vig = 1 - 0.16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(v * vig, 0, 1)
    rgba = np.zeros((H, W, 4), np.float32)
    rgba[..., 0] = v * 1.0; rgba[..., 1] = v * 0.985; rgba[..., 2] = v * 0.95; rgba[..., 3] = 1
    surf = _surface_from_rgba(rgba)
    _TEX['paper'] = surf
    return surf

# ---------- path helpers ----------
def wobble_pts(pts, amp, key, closed=True):
    """Add a small, deterministic hand-drawn wobble to a polyline."""
    if amp <= 0:
        return pts
    r = rng('wob', key)
    out = []
    n = len(pts)
    ph = r.random(4) * 6.28
    for i, (x, y) in enumerate(pts):
        k = i / max(1, n)
        out.append((x + amp * math.sin(k * 17 + ph[0]) * 0.6 + amp * math.sin(k * 41 + ph[1]) * 0.4,
                    y + amp * math.sin(k * 19 + ph[2]) * 0.6 + amp * math.sin(k * 37 + ph[3]) * 0.4))
    return out

def poly(ctx, pts, closed=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()

def smooth(ctx, pts, closed=True):
    """Catmull-Rom through the points, as cubic beziers."""
    n = len(pts)
    if n < 3:
        poly(ctx, pts, closed); return
    P_ = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    ctx.move_to(*P_[1] if closed else pts[0])
    rng_ = range(1, n + 1) if closed else range(1, n)
    for i in rng_:
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if closed:
        ctx.close_path()

def ellipse_pts(cx, cy, rx, ry, n=40, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out

def rect_pts(x, y, w, h, n=6):
    pts = []
    for i in range(n): pts.append((x + w * i / n, y))
    for i in range(n): pts.append((x + w, y + h * i / n))
    for i in range(n): pts.append((x + w - w * i / n, y + h))
    for i in range(n): pts.append((x, y + h - h * i / n))
    return pts

# ---------- the core brush ----------
def fill(ctx, pts, color, key='f', tex_kind='d', texture=1.0, line=None, lw=2.2, wob=1.5, curved=True, shade=None):
    """Paint a closed shape: flat gouache colour + stroke texture + optional ink outline.
    shade=(dx,dy,amount) darkens the shape toward one side for soft volume."""
    pts = wobble_pts(pts, wob, key)
    ctx.save()
    (smooth if curved else poly)(ctx, pts, True)
    ctx.set_source_rgba(*color)
    ctx.fill_preserve()
    ctx.clip()
    if shade:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy, am = shade
        g = cairo.LinearGradient(cx - dx * (x1 - x0) / 2, cy - dy * (y1 - y0) / 2, cx + dx * (x1 - x0) / 2, cy + dy * (y1 - y0) / 2)
        g.add_color_stop_rgba(0, 0.2, 0.13, 0.08, 0)
        g.add_color_stop_rgba(1, 0.2, 0.13, 0.08, am)
        ctx.set_source(g); ctx.paint()
    if texture > 0:
        lt, dk = tex(tex_kind)
        r = rng('texoff', key)
        ox, oy = -r.random() * 700, -r.random() * 700
        for s in (lt, dk):
            pat = cairo.SurfacePattern(s)
            pat.set_extend(cairo.EXTEND_REPEAT)
            m = cairo.Matrix(); m.translate(-ox, -oy)
            pat.set_matrix(m)
            ctx.set_source(pat)
            ctx.paint_with_alpha(texture)
    ctx.restore()
    if line is not None:
        ctx.save()
        (smooth if curved else poly)(ctx, wobble_pts(pts, 0.8, key + 'L'), True)
        ctx.set_source_rgba(*line)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        ctx.restore()

def stroke(ctx, pts, color, lw=2.0, key='s', wob=1.0, curved=True, cap=cairo.LINE_CAP_ROUND):
    pts = wobble_pts(pts, wob, key)
    ctx.save()
    (smooth if curved else poly)(ctx, pts, False)
    ctx.set_source_rgba(*color)
    ctx.set_line_width(lw)
    ctx.set_line_cap(cap)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.restore()

def wash(ctx, color, x0=0, y0=0, x1=W, y1=H, key='wash', tex_kind='h', texture=1.0):
    fill(ctx, rect_pts(x0, y0, x1 - x0, y1 - y0), color, key=key, tex_kind=tex_kind, texture=texture, wob=0, curved=False)

def vgrad(ctx, stops, x0=-200, y0=-200, x1=W + 200, y1=H + 200, key='sky', texture=1.0):
    """Painted sky: vertical gradient + horizontal stroke texture."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, c in stops:
        g.add_color_stop_rgba(k, *c)
    ctx.save()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source(g); ctx.fill()
    ctx.restore()
    lt, dk = tex('h')
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    for s in (lt, dk):
        pat = cairo.SurfacePattern(s); pat.set_extend(cairo.EXTEND_REPEAT)
        ctx.set_source(pat); ctx.paint_with_alpha(texture)
    ctx.restore()

def glow(ctx, x, y, r, color, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, color[0], color[1], color[2], a)
    g.add_color_stop_rgba(1, color[0], color[1], color[2], 0)
    ctx.save(); ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill(); ctx.restore()

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_in(x):
    x = clamp(x)
    return x ** 3

def lerp(a, b, k):
    return a + (b - a) * k

def seg(t, a, b):
    """0..1 progress of t through [a,b]."""
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)
