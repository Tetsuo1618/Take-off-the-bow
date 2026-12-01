# render.py - draw frames, render the film in parallel chunks, mux with the song.
#   python3 render.py stills 12 40.5 66        -> out/stills/*.png
#   python3 render.py sheet 0 232 40           -> out/sheet.png (contact sheet)
#   python3 render.py video [--fps 24] [--workers 4] [--from A --to B]
#   python3 render.py mux                      -> out/take-the-bow-off.mp4
import sys, os, math, subprocess, argparse
import numpy as np
import cairo
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paint import W, H, paper_overlay, P, clamp, ease
import scenes, captions

OUT = os.path.join(HERE, '..', 'out')
SONG = os.path.join(HERE, '..', 'assets', 'song.mp3')
DURATION = 232.32
XFADE = 0.45

def shot_at(t):
    for i, s in enumerate(scenes.SHOTS):
        if s[0] <= t < s[1]:
            return i
    return len(scenes.SHOTS) - 1

def draw_shot(ctx, i, t):
    t0, t1, fn, cam, _ = scenes.SHOTS[i]
    d = t1 - t0
    u = t - t0
    z0, z1, x0, y0, x1, y1 = cam
    k = ease(clamp(u / d)) if d > 0 else 0
    z = z0 + (z1 - z0) * k
    ctx.save()
    ctx.translate(W / 2 + x0 + (x1 - x0) * k, H / 2 + y0 + (y1 - y0) * k)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -H / 2)
    fn(ctx, u, d, t)
    ctx.restore()

def render_frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(*P['paper']); ctx.paint()
    i = shot_at(t)
    draw_shot(ctx, i, t)
    t0 = scenes.SHOTS[i][0]
    if scenes.SHOTS[i][4] == 'fade' and i > 0 and t - t0 < XFADE:
        # cross-dissolve from the previous shot, held on its last moment
        a = 1 - (t - t0) / XFADE
        layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        lc = cairo.Context(layer)
        lc.set_source_rgba(*P['paper']); lc.paint()
        draw_shot(lc, i - 1, t)
        ctx.set_source_surface(layer); ctx.paint_with_alpha(ease(a))
    # caption colour follows what is behind it: measure the caption band's brightness
    surf.flush()
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    band = buf[H - 150:H - 40:6, 300:W - 300:6, :3].astype(np.float32)
    lum = float((band[..., 2] * 0.3 + band[..., 1] * 0.59 + band[..., 0] * 0.11).mean())
    captions.draw(ctx, t, dark=(lum < 150))
    # paper grain + rough border over everything
    ctx.set_operator(cairo.OPERATOR_MULTIPLY)
    ctx.set_source_surface(paper_overlay()); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    surf.flush()
    return surf

def to_rgb(surf):
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return buf[:, :, [2, 1, 0]].copy()

def stills(times):
    os.makedirs(os.path.join(OUT, 'stills'), exist_ok=True)
    for t in times:
        s = render_frame(float(t))
        p = os.path.join(OUT, 'stills', f'{float(t):07.2f}.png')
        s.write_to_png(p); print(p)

def sheet(a, b, n, cols=5):
    from PIL import Image, ImageDraw
    times = [a + (b - a) * i / (n - 1) for i in range(n)]
    tw, th = 384, 216
    rows = math.ceil(n / cols)
    im = Image.new('RGB', (tw * cols, th * rows), 'white')
    for k, t in enumerate(times):
        fr = Image.fromarray(to_rgb(render_frame(t))).resize((tw, th))
        ImageDraw.Draw(fr).text((6, 4), f'{t:.1f}s', fill=(255, 0, 0))
        im.paste(fr, ((k % cols) * tw, (k // cols) * th))
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, 'sheet.png')); print(os.path.join(OUT, 'sheet.png'))

def _chunk(args):
    idx, f0, f1, fps = args
    path = os.path.join(OUT, 'chunks', f'c{idx:03d}.mp4')
    if os.path.exists(path + '.done'):
        return path
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(to_rgb(render_frame(f / fps)).tobytes())
    p.stdin.close(); p.wait()
    open(path + '.done', 'w').close()
    return path

def video(fps=24, workers=4, t_from=0.0, t_to=DURATION):
    os.makedirs(os.path.join(OUT, 'chunks'), exist_ok=True)
    nfr = int(round(DURATION * fps))
    size = fps * 4  # 4-second chunks so progress is visible and restarts are cheap
    jobs = [(i, f, min(f + size, nfr), fps) for i, f in enumerate(range(0, nfr, size))
            if f / fps < t_to and min(f + size, nfr) / fps > t_from]
    with Pool(workers) as pool:
        for k, p in enumerate(pool.imap_unordered(_chunk, jobs)):
            print(f'{k + 1}/{len(jobs)} {os.path.basename(p)}', flush=True)
    lst = os.path.join(OUT, 'chunks', 'list.txt')
    with open(lst, 'w') as fh:
        for i, _, _, _ in sorted(jobs):
            fh.write(f"file 'c{i:03d}.mp4'\n")
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(OUT, 'video.mp4')])
    print('out/video.mp4 done')

def mux():
    dst = os.path.join(OUT, 'take-the-bow-off.mp4')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'video.mp4'), '-i', SONG,
                           '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                           '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', dst])
    print(dst)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        stills(sys.argv[2:])
    elif mode == 'sheet':
        sheet(float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]))
    elif mode == 'video':
        ap = argparse.ArgumentParser(); ap.add_argument('--fps', type=int, default=24); ap.add_argument('--workers', type=int, default=4)
        ap.add_argument('--from', dest='f', type=float, default=0.0); ap.add_argument('--to', type=float, default=DURATION)
        a = ap.parse_args(sys.argv[2:])
        video(a.fps, a.workers, a.f, a.to)
    elif mode == 'mux':
        mux()
