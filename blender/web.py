"""python web.py WORK [light] [pano] [plan] [data]: turns Blender's output into the files the page loads."""
import base64
import sys, os, json, re, math, glob, numpy as np, collections
from PIL import Image; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tone import tone, curve; from views import VIEWS
Image.MAX_IMAGE_PIXELS = None; W = sys.argv[1]; todo = sys.argv[2:] or ['light', 'pano', 'plan', 'data']; HERE = os.path.dirname(os.path.abspath(__file__)); P = HERE + '/../page/'; [os.makedirs(P + d, exist_ok=True) for d in ('img/360', 'model')]
EV = dict(day=-.25, dusk=2.35); NEUTRAL = dict(day=(1.05, 1.0, .92), dusk=(.95, 1.0, 1.08)); OUTSIDE = (.97, 1.05, .92)


ONLY = os.environ.get('ONLY', '')


def light():
    from oidn import denoise
    for f in sorted(glob.glob(W + f'/bake/{ONLY}*-day.npy') + glob.glob(W + f'/bake/{ONLY}*-dusk.npy')):
        n, m = os.path.basename(f)[:-4].split('-'); x = np.load(f).astype('f4'); a = np.load(f'{W}/bake/{n}-albedo.npy').astype('f4'); q = np.load(f'{W}/bake/{n}-normal.npy').astype('f4'); y = denoise(np.minimum(x[..., :3], 30), np.clip(a[..., :3], 0, 1), q[..., :3] * 2 - 1)
        if n == 'ext': A = np.clip(a[..., :3], 0, 1); L = y.mean(-1) / np.maximum(A.mean(-1), .02); y = np.maximum(y, A * np.percentile(L[A.mean(-1) > .02], 50) * .30)  # brick hidden by the roof still reads as brick once it lifts
        ev = EV[m] + (.9 if m == 'dusk' and n in ('site', 'ext') else 0); y = np.maximum(y, 0) * 2 ** ev * np.array(OUTSIDE if m == 'dusk' and n in ('site', 'ext') else NEUTRAL[m], 'f4'); im = Image.fromarray((np.clip(curve(y), 0, 1) * 255 + .5).astype('u1'))
        for s in (4096, 2048): (im if im.width == s else im.resize((s, s), Image.LANCZOS)).save(f'{P}img/{n}-{m}-{s}.webp', quality=80 if s == 2048 else 76, method=5)
        print(n, m, im.size, [os.path.getsize(f'{P}img/{n}-{m}-{s}.webp') // 1024 for s in (4096, 2048)], 'KB', flush=True)


def seam(x):
    """The denoiser does not know that the left and right edges of a 360 picture touch: spread the small jump between them over 45 degrees on both sides."""
    from scipy.ndimage import gaussian_filter1d as blur
    H, w = x.shape[:2]; n = w // 8; c = 3; d = np.log(np.maximum(x[:, -c:, :3].mean(1), 1e-3)) - np.log(np.maximum(x[:, :c, :3].mean(1), 1e-3)); ok = (np.abs(d).max(1, keepdims=True) < .22).astype('f4')
    s = H / 170; d = blur(d * ok, s, axis=0, mode='nearest') / np.maximum(blur(ok, s, axis=0, mode='nearest'), .05) * np.clip(blur(ok, s, axis=0) * 1.5, 0, 1); f = (.5 + .5 * np.cos(np.linspace(0, np.pi, n)))[None, :, None].astype('f4')
    x[:, :n, :3] *= np.exp(d[:, None] * .5 * f); x[:, -n:, :3] *= np.exp(-d[:, None] * .5 * f[:, ::-1]); return x


def pano():
    for f in sorted(glob.glob(W + '/pano/*.npy')):
        k = os.path.basename(f)[:-4]; o = f'{P}img/360/{k}.webp'
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): continue
        x = seam(np.load(f).astype('f4')); y, ev = tone(x, None, *((.085, True, 0) if k == 'garden-dusk' else (.30, True, .6 if k.endswith('day') else .5))); im = Image.fromarray(y); im.save(o, quality=88, method=5); im.resize((1024, 512), Image.LANCZOS).save(o.replace('.webp', '-s.webp'), quality=72, method=5); print(k, im.size, 'ev %.2f' % ev, os.path.getsize(o) // 1024, 'KB', flush=True)


def plan():
    for k in ('gf', 'ff'): im = Image.open(f'{W}/r3/top-{k}.png').convert('RGBA').resize((960, 720), Image.LANCZOS); im.save(f'{P}img/plan-{k}.webp', quality=82, method=6)


def data():
    s = open(HERE + '/shell.py').read(); g = {}; exec(re.search(r'^W, D, T.*?$', s, re.M)[0] + '\n' + re.search(r'^H, F = .*?$', s, re.M)[0] + '\n' + re.search(r'^ROOMS = \{.*?\)\}$', s, re.M | re.S)[0], g); R = g['ROOMS']; F = g['F']
    m2 = lambda r: sum((b - a) * (d - c) for a, b, c, d in r); dim = lambda v: f'{v:.2f}'
    size = {k: f'{dim(max(r[1] for r in q) - min(r[0] for r in q))} × {dim(max(r[3] for r in q) - min(r[2] for r in q))} m' for k, (f, q, l) in R.items()}; size['landing'] = f"{m2(R['landing'][1]):.1f} m²"
    title = {'living-garden': 'Living room, garden end', 'dining': 'Dining end', 'kitchen': 'Kitchen and dining', 'garden': 'Back garden'}; short = {'living-room': 'Living room', 'dining': 'Dining', 'kitchen': 'Kitchen', 'utility': 'Utility', 'bedroom-one': 'Main bedroom', 'garden': 'Garden', 'living-garden': 'Garden end'}
    pin = {'living-room': (1.9, 3.1), 'hall': (4.55, .95), 'dining': (7.0, 1.7), 'kitchen': (7.0, 4.3), 'utility': (4.6, 5.25), 'cloakroom': (5.0, 3.1), 'landing': (5.07, 4.1), 'bedroom-one': (1.95, 3.9), 'en-suite': (1.95, .95), 'bathroom': (4.7, 1.3), 'bedroom-two': (7.15, 1.95), 'bedroom-three': (7.0, 4.8)}; V = []
    LOOK = {'cloakroom': (20, -32), 'utility': (-50, -20), 'en-suite': (88, -24), 'bathroom': (205, -26), 'kitchen': (48, -12), 'garden': (200, 2)}      # small rooms open looking down a little
    for n, r, p, y in VIEWS:
        y, tilt = LOOK.get(n, (y, -4))
        out = r == 'garden'; f = int(p[2] > F); lab = title.get(n) or R[r][2]; V.append(dict(id=n, room=r, floor=f, title=lab, short=short.get(n, lab), size='' if out else size[r], pos=p, yaw=y, pitch=tilt, pin=[*pin[n], f * F + 1.0] if n in pin else None, **({'out': True} if out else {}), **({'second': True} if n in ('living-garden', 'dining') else {})))
        if n == 'dining': V[-1]['size'] = ''
    L = {'living-room': [('hall', 3.52, 1.73), ('living-garden', 2.36, 4.62)], 'living-garden': [('living-room', 2.05, 2.25), ('garden', 1.88, 6.05)], 'hall': [('living-room', 3.52, 1.73), ('dining', 5.53, 1.56), ('cloakroom', 5.02, 2.06), ('landing', 4.0, 2.35)], 'dining': [('hall', 5.53, 1.56), ('kitchen', 6.85, 4.62)], 'kitchen': [('dining', 6.22, 3.02), ('utility', 5.53, 4.86)], 'utility': [('kitchen', 5.53, 4.86), ('garden', 4.92, 6.1)], 'cloakroom': [('hall', 5.02, 2.06)],
         'landing': [('bedroom-one', 3.6, 5.48), ('bedroom-two', 5.6, 2.80), ('bedroom-three', 5.6, 5.48), ('bathroom', 5.16, 2.26), ('hall', 4.0, 4.7)], 'bedroom-one': [('landing', 3.55, 5.48), ('en-suite', 2.09, 1.58)], 'en-suite': [('bedroom-one', 2.09, 1.58)], 'bathroom': [('landing', 5.16, 2.26)], 'bedroom-two': [('landing', 5.6, 2.80)], 'bedroom-three': [('landing', 5.6, 5.48)], 'garden': [('living-garden', 1.88, 6.35), ('utility', 4.92, 6.35)]}
    fl = {v['id']: v['floor'] for v in V}; lab = {('landing', 'hall'): 'Down to the hall', ('hall', 'landing'): 'Upstairs', ('living-garden', 'garden'): 'Garden', ('garden', 'living-garden'): 'Living room'}; links = {a: [dict(to=t, at=[x, y, fl[a] * F + (.02 if a != 'garden' else -.1) + (.35 if (a, t) == ('hall', 'landing') else 0)], **({'label': lab[a, t]} if (a, t) in lab else {})) for t, x, y in q] for a, q in L.items()}
    eye = {v['id']: v['pos'] for v in V}
    for a in links:
        for q in links[a]: q['at'][2] = round(max(q['at'][2], eye[a][2] - .40 * math.dist(q['at'][:2], eye[a][:2])), 3)      # a door close by gets its marker higher up, so it is on screen without looking down
    it = json.load(open(W + '/house_hi.items.json')); c = collections.defaultdict(collections.Counter); [c[r[0]].update([r[2]]) for r in it]; order = [k for k in R if k in c]; ev = [[R[k][2], *(c[k][e] for e in ('measured', 'estimated', 'guessed'))] for k in order]; rest = collections.Counter(); [rest.update(c[k]) for k in c if k not in R]; ev.append(['House and garden', *(rest[e] for e in ('measured', 'estimated', 'guessed'))]); ev.append(['Total', *(sum(r[i] for r in ev) for i in (1, 2, 3))])
    mesh = json.load(open(W + '/bake/mesh.json')); [open(f'{P}model/{n}.json', 'w').write(json.dumps(base64.b64encode(open(f'{W}/bake/{n}.bin', 'rb').read()).decode())) for n in mesh]  # text, because .bin files do not load on public links
    by = {**{n: os.path.getsize(f'{P}model/{n}.json') for n in mesh}, **{os.path.basename(f)[:-5]: os.path.getsize(f) for f in glob.glob(P + 'img/*-*-*.webp')}}
    soon = [f"{v['id']}-{m}" for v in V for m in ('day', 'dusk') if not os.path.exists(f"{P}img/360/{v['id']}-{m}.webp")]
    json.dump(dict(meshes=mesh, views=V, links=links, evidence=ev, bytes=by, **({'soon': soon} if soon else {})), open(P + 'house.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('inside', round(m2([(g['T'], g['XI'], g['T'], g['YI'])]) * 2, 1), 'm2;', *ev, sep='\n')


def objects():
    """OBJECTS.md: every object per room, how sure its place is, and the video seconds it was taken from."""
    s = open(HERE + '/shell.py').read(); names = dict(re.findall(r"'([a-z-]+)': \([01], \[.*?\], '([^']+)'\)", s)); it = json.load(open(W + '/house_hi.items.json')); R = collections.OrderedDict()
    for r in it: R.setdefault(names.get(r[0], 'House and garden'), collections.OrderedDict()).setdefault((r[1], r[2], r[3]), [0])[0] += 1
    out = ['# Objects per room', '', 'Measured: position worked out from two or more video frames. Estimated: seen in the video, placed from one view and the plan. Guessed: never clearly filmed.', '', 'Numbers with "s" are seconds in the source video (link in PROGRESS.md). No air conditioning units appear in the video.', '']
    for k, v in R.items():
        out += [f'## {k}', '', '| Object | Count | Certainty | Based on |', '|---|---|---|---|'] + [f'| {n} | {c[0]} | {e} | {w} |' for (n, e, w), c in v.items()] + ['']
    open(HERE + '/../OBJECTS.md', 'w').write('\n'.join(out)); print(sum(c[0] for v in R.values() for c in v.values()), 'objects')


for t in todo: globals()[t]()
