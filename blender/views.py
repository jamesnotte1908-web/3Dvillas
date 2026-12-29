"""Where you stand in each 360 view (metres, house coordinates) and where you first look (degrees, 0 = rear, 90 = right). python views.py MODE.. prints the render jobs."""
F = 2.54
VIEWS = [('living-room', 'living-room', (2.05, 2.25, 1.52), -28), ('living-garden', 'living-room', (2.36, 4.62, 1.52), 205), ('hall', 'hall', (4.62, 1.10, 1.52), -8), ('dining', 'kitchen', (6.22, 3.02, 1.52), 150), ('kitchen', 'kitchen', (6.85, 4.62, 1.52), 70), ('utility', 'utility', (4.88, 5.12, 1.52), -70), ('cloakroom', 'cloakroom', (4.84, 2.92, 1.52), 15),
         ('landing', 'landing', (5.07, 3.55, F + 1.52), -20), ('bedroom-one', 'bedroom-one', (.98, 3.22, F + 1.52), 65), ('en-suite', 'en-suite', (2.36, .86, F + 1.52), 80), ('bathroom', 'bathroom', (4.98, 1.62, F + 1.52), 200), ('bedroom-two', 'bedroom-two', (6.18, 2.92, F + 1.52), 135), ('bedroom-three', 'bedroom-three', (6.42, 4.95, F + 1.52), 125), ('garden', 'garden', (5.0, 10.2, 1.45), 190)]


def jobs(modes, w=4096, only=None, **kw):
    out = []
    for m in modes:
        for n, r, p, y in VIEWS:
            if only and n not in only: continue
            lz = None if r in ('hall', 'landing', 'garden') else [F, 9] if p[2] > F else [-1, F]; out.append(dict(dict(name=f'{n}-{m}', mode=m, kind='pano', room=r, pos=p, w=w, h=w // 2, spp=10, min=5, noise=.08, b=(7, 5, 3), lz=lz), **kw))
    return out


if __name__ == '__main__':
    import sys, json; print(json.dumps(jobs(sys.argv[1:] or ['day', 'dusk'])))
