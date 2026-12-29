"""python plan.py WORK OUT.png : both floors from above with room names, room sizes and the main dimensions."""
import sys, re, os; from PIL import Image, ImageDraw, ImageFont
W, out = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); s = open(HERE + '/shell.py').read(); g = {}; exec(re.search(r'^W, D, T.*?$', s, re.M)[0] + '\n' + re.search(r'^H, F = .*?$', s, re.M)[0] + '\n' + re.search(r'^ROOMS = \{.*?\)\}$', s, re.M | re.S)[0], g)
K = 200; X0, Y0 = 230, 250; FW, FH = 1920, 1440; S = Image.new('RGB', (2 * FW + 330, FH + 560), (246, 247, 245)); d = ImageDraw.Draw(S); INK, SOFT = (59, 28, 43), (117, 93, 105); f = lambda n, b=False: ImageFont.truetype('/usr/share/fonts/truetype/' + ('liberation/LiberationSans-Bold.ttf' if b else 'liberation/LiberationSans-Regular.ttf'), n)
d.text((X0 - 60, 60), 'Floor plans with sizes', INK, f(64, True)); d.text((X0 - 60, 140), 'Metres, wall face to wall face. Taken from the model, which follows the 1:100 drawing and the video.', SOFT, f(34))
pins = {'living-room': (2.0, 2.1), 'hall': (4.55, 1.45), 'kitchen': (6.6, 3.15), 'cloakroom': (5.0, 3.05), 'utility': (4.8, 5.5), 'landing': (5.07, 3.95), 'bedroom-one': (1.7, 2.75), 'en-suite': (2.0, .75), 'bathroom': (4.75, 1.35), 'bedroom-two': (6.9, 2.95), 'bedroom-three': (6.45, 5.55)}
for fl, k in enumerate(('gf', 'ff')):
    ox = X0 + fl * (FW + 40); im = Image.open(f'{W}/r3/top-{k}.png').convert('RGBA'); S.paste(im, (ox - 60, Y0), im); px = lambda x: ox - 60 + (x - 4.3825) * K + FW / 2; py = lambda y: Y0 + FH / 2 - (y - 3.145) * K
    def h(a, b, y, up=True, t=None): Y = py(y); d.line([(px(a), Y), (px(b), Y)], INK, 3); [d.line([(px(q), Y - 13), (px(q), Y + 13)], INK, 3) for q in (a, b)]; t = t or f'{b - a:.2f}'; w = d.textlength(t, f(34)); d.rectangle([(px(a) + px(b) - w) / 2 - 8, Y - 20, (px(a) + px(b) + w) / 2 + 8, Y + 20], (246, 247, 245)); d.text(((px(a) + px(b) - w) / 2, Y - 20), t, INK, f(34))
    def v(a, b, x, t=None): X = px(x); d.line([(X, py(a)), (X, py(b))], INK, 3); [d.line([(X - 13, py(q)), (X + 13, py(q))], INK, 3) for q in (a, b)]; t = t or f'{b - a:.2f}'; w = d.textlength(t, f(34)); q = Image.new('RGB', (int(w) + 16, 42), (246, 247, 245)); ImageDraw.Draw(q).text((8, 1), t, INK, f(34)); q = q.rotate(90, expand=True); S.paste(q, (int(X - 21), int((py(a) + py(b)) / 2 - q.height / 2)))
    W_, D, T, XI, YI = (g[q] for q in ('W', 'D', 'T', 'XI', 'YI')); h(0, W_, 6.98, t='8.765'); v(0, D, -.38 if fl else -.52, t='6.290')
    for a, b in ([(T, 3.45), (3.60, 5.49), (5.57, XI)] if fl == 0 else [(T, 3.52), (3.59, 5.80), (5.87, XI)]): h(a, b, -.78)
    for a, b in ([(T, YI)] if fl == 0 else [(T, 3.58), (3.66, YI)]): v(a, b, W_ + .30)
    for n, (q, R, lab) in g['ROOMS'].items():
        if q != fl: continue
        a = f'{max(r[1] for r in R) - min(r[0] for r in R):.2f} × {max(r[3] for r in R) - min(r[2] for r in R):.2f}' if n != 'landing' else f'{sum((r[1] - r[0]) * (r[3] - r[2]) for r in R):.1f} m²'; x, y = px(pins[n][0]), py(pins[n][1]); w = max(d.textlength(lab, f(32, True)), d.textlength(a, f(32))) / 2 + 14; d.rounded_rectangle([x - w, y - 42, x + w, y + 44], 12, (246, 247, 245)); d.text((x, y - 20), lab, INK, f(32, True), anchor='mm'); d.text((x, y + 20), a, SOFT, f(32), anchor='mm')
    d.text((ox + 100, Y0 + FH + 190), ('Ground floor, ceiling 2.32 m' , 'First floor, 2.54 m above the ground floor')[fl], INK, f(44, True))
S.save(out); print(S.size)
