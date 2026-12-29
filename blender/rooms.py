"""Every object, room by room. ev: measured = solved from two or more frames; estimated = seen, placed from one view and the plan; guessed = never filmed clearly."""
from hkit import *
from furniture import *
from furniture import on
import shell; from shell import boxes, W, D, T, XI, YI, H, F, tiles, wall_tiles

M_, E_, G_ = 'measured', 'estimated', 'guessed'


def lean(m, x, y, z, rz=0, back=.28, s=.45, seed=0, item=None, why='', pipe='black', chop=.06): put(lounge_cushion, m, s, pipe, chop, seed, x=x, y=y, z=z, rz=rz, rx=-back, item=item, ev=E_, why=why)


def living():
    LX, RX = T, 3.45
    # curtains and poles: pole ends solved
    z = 2.215
    put(curtains, 1.86, 2.17, 'tweed', .40, 8, 1, **on('left', LX, 3.12, z), item='Curtains on pole, side window', ev=M_, why='both pole ends solved from 4 frames')
    put(curtains, 2.04, 2.17, 'tweed', .36, 8, 5, **on('rear', YI, 1.866, z), item='Curtains on pole, garden doors', ev=M_, why='both pole ends solved')
    put(curtains, 2.06, 2.17, 'tweed', .36, 8, 9, **on('front', T, 1.78, z), item='Curtains on pole, front window', ev=M_, why='left end solved, right end by symmetry')
    for i, (y, n) in enumerate(((1.46, 'front'), (4.94, 'rear'))):
        put(console, **on('left', LX + .02, y), item=f'Console table, {n}', ev=M_, why='top corner and feet solved'); put(picture, .71, .80, 'art_abstract', 'frame_silver', .085, .055, 4, .045, **on('left', LX, (1.445, 4.857)[i], 1.52), item=f'Framed picture, {n}', ev=M_, why='four corners solved; the art is original')
        with at(**{k: v for k, v in on('left', LX + .17, y, .777).items()}):
            put(ball_lamp, x=(-.42, .42)[i], item=f'Table lamp, {n}', ev=M_ if i else E_, why='shade solved from two views' if i else 'one view'); put(posy, x=(.42, -.42)[i], rz=i * 2.4, item=f'Flowers in glass vase, {n}', ev=E_, why='one view'); put(vase_silver, .20 if i == 0 else .18, x=(.02, .10)[i], item=f'Small silver vase, {n}', ev=E_, why='one view')
    put(radiator, .86, .42, .17, **on('left', LX, 1.44), item='Radiator under console', ev=M_, why='corners on the wall plane'); put(radiator, 1.35, .60, .18, **on('right', RX, 3.80), item='Radiator behind sofa', ev=E_, why='top edge seen, length partly hidden')
    for y, r in ((2.90, .3), (3.36, .25)): put(lantern, .23, .49, x=.11, y=y, z=.62, rz=r, item='Glass lantern with candle', ev=M_, why='solved from two views')
    for x in (1.22, 1.78, 2.34): put(trumpet, x=x, y=.19, z=.45, item='Silver trumpet vase', ev=E_, why='324 s')
    put(sofa, **dict(x=3.30, y=3.47, rz=-pi / 2), item='Two-seat sofa', ev=M_, why='ends, front and back solved, 1.88 m')
    put(sofa, .97, .88, 1, x=1.585, y=.71, rz=pi, item='Matching armchair by the front window', ev=M_, why='front corner solved, width estimated')
    put(woven_chair, x=1.745, y=5.88, item='Woven armchair', ev=M_, why='feet and arms solved, 0.95 x 0.83 m')
    for m, y, d, r, s in (('yellow', 4.03, .36, .36, 1), ('swirl', 3.84, .48, .50, 2), ('yellow', 2.88, .32, -.10, 3), ('swirl', 3.07, .42, -.16, 4)): lean(m, 3.30 - .05 - d, y, .475, -pi / 2 + r, .30, .45, s, f'Cushion, {m}', 'sofa, 354 s')
    lean('yellow', 1.60, .71 + .36, .475, pi + .12, .30, .45, 6, 'Cushion, yellow', 'armchair, 731 s'); lean('swirl', 1.76, 5.88 - .27, .475, -.08, .24, .44, 7, 'Cushion, swirl', 'woven chair, 335 s')
    put(coffee_table, x=1.63, y=3.38, rz=pi / 2, item='Coffee table', ev=M_, why='base corners solved'); put(bowl, .175, x=1.61, y=3.16, z=.39, item='Silver bowl', ev=E_, why='731 s'); put(bowl, .175, x=1.66, y=3.62, z=.39, item='Silver bowl', ev=E_, why='731 s')
    put(floor_lamp, x=3.22, y=5.23, item='Silver floor lamp', ev=M_, why='base and shade solved, 1.74 m tall'); put(side_table, x=3.33, y=4.71, rz=-pi / 2, item='Glass side table', ev=E_, why='corners on an assumed height'); put(cloche, x=3.10, y=4.82, z=.5, item='Glass cloche', ev=E_, why='354 s'); [put(ball, 'glass ball', .055, 'gold', x=x, y=y, z=.555, item='Gold ball', ev=E_, why='354 s') for x, y in ((3.18, 4.62), (3.01, 4.65))]
    for zc in (1.83, 1.345): put(bevel_mirror, 1.09, .42, .055, **on('right', RX, 3.575, zc), item='Bevelled mirror', ev=M_, why='corners solved from two views')
    put(chandelier, x=1.80, y=3.20, z=H, item='Crystal chandelier', ev=M_, why='centre solved to about 10 cm'); put(smoke_alarm, x=2.6, y=4.9, z=H, item='Ceiling detector', ev=G_, why='usual place')
    put(plate, 'socket', **on('left', LX, .49, .49), item='Double socket', ev=M_, why='solved from two views'); put(plate, 'socket', **on('left', LX, 5.40, .45), item='Double socket', ev=E_, why='380 s'); put(plug, **on('left', LX, 5.36, .45)); put(plate, 'socket', **on('right', RX, 5.78, .45), item='Double socket', ev=E_, why='354 s'); put(plate, 'switch', **on('right', RX, 2.39, 1.19), item='Light switch', ev=M_, why='wall plane'); put(plate, 'socket', **on('right', RX, .62, .45), item='TV and power sockets', ev=G_, why='usual place')


def kitchen():
    R, B = XI, YI; c = 'cream'
    put(tall_unit, x=5.90, y=B, item='Tall fridge housing', ev=E_, why='742 s'); put(base_unit, .45, x=6.425, y=B, item='Base unit', ev=E_, why='742 s'); put(base_unit, .60, x=6.95, y=B, hinge=-1, item='Sink unit', ev=E_, why='742 s'); put(base_unit, .57, x=7.535, y=B, item='Base unit', ev=E_, why='742 s'); boxes('corner', [(7.82, 7.86, 5.34, 5.38, .15, .87)], c)
    put(base_unit, .18, False, **on('right', R, 5.26), item='Filler unit', ev=E_, why='746 s'); put(oven, **on('right', R, 4.86), item='Built-under oven', ev=E_, why='281 s'); put(base_unit, .48, **on('right', R, 4.32), item='Base unit', ev=E_, why='746 s')
    boxes('peninsula', [(7.22, R, 3.48, 3.50, 0, .87), (7.22, 7.24, 3.50, 4.06, 0, .87)], c, .002)
    with at(7.54, 3.50, 0, pi): put(base_unit, .60, item='Peninsula unit', ev=E_, why='746 s')
    hx0, hx1, hy0, hy1 = 6.95 - .465, 6.95 + .465, B - .515, B - .105; z0, z1 = .87, .91
    boxes('worktop', [(6.20, hx0, 5.34, B, z0, z1), (hx1, R, 5.34, B, z0, z1), (hx0, hx1, 5.34, hy0, z0, z1), (hx0, hx1, hy1, B, z0, z1), (7.82, R, 4.08, 5.34, z0, z1), (7.19, R, 3.45, 4.08, z0, z1)], 'worktop', .003); boxes('upstand', [(6.20, R, B - .015, B, z1, z1 + .10), (R - .015, R, 3.45, B, z1, z1 + .10), (R - .012, R, 4.56, 5.16, z1 + .1, 1.62)], 'worktop', .002); note('Worktop, black sparkle, with upstand', E_, '742, 746 and 268 s')
    with group(S['grp'], 'kitchen'): put(sink, x=6.95, y=B, z=z1, item='1.5-bowl sink and tap', ev=E_, why='742 s')
    put(hob, **on('right', R - .02, 4.86, z1), item='Ceramic hob', ev=E_, why='746 s'); put(hood, **on('right', R, 4.86, 1.55), item='Chimney hood', ev=E_, why='742 s'); put(wall_unit, .90, **on('right', R, 4.05, 1.45), item='Wall cabinet, double', ev=E_, why='742 s'); put(wall_unit, .60, doors=1, **on('right', R, 5.50, 1.45), item='Wall cabinet', ev=E_, why='742 s'); boxes('cabinet filler', [(8.15, R, 5.80, B, 1.45, 2.17)], c)
    put(venetian, 1.16, .42, **on('rear', B + .10, 7.0, 2.09), item='White slatted blind', ev=E_, why='742 s'); [put(chrome_lantern, x=x, y=B + .08, z=1.07, item='Chrome lantern', ev=E_, why='742 s') for x in (6.66, 7.0, 7.34)]
    A = z1; put(tagine, x=8.10, y=5.10, z=A + .006, item='White tagine', ev=E_, why='746 s'); [put(jar, f, .24, x=8.30, y=y, z=A, item='Storage jar', ev=E_, why='746 s') for f, y in (('pasta', 4.44), ('lemon', 4.32), ('pasta', 4.20))]; put(cookbook, x=8.16, y=3.92, z=A, rz=rad(-150), item='Cookbook on stand', ev=E_, why='746 s'); put(fruit_basket, x=7.98, y=3.68, z=A, item='Wire basket of lemons', ev=E_, why='742 s'); [put(bottle, x=x, y=y, z=A, item='Bottle', ev=E_, why='742 s') for x, y in ((7.52, 3.74), (7.64, 3.80))]; [put(tumbler, x=x, y=y, z=A, item='Glass', ev=E_, why='746 s') for x, y in ((7.33, 3.62), (7.41, 3.68), (7.32, 3.72))]
    put(wine_stand, x=8.28, y=3.60, z=A, rz=-pi / 2, item='Corkscrew stand', ev=E_, why='742 s'); put(kettle, x=8.02, y=5.72, z=A, rz=.6, item='Kettle', ev=E_, why='268 s'); put(boards, x=7.68, y=B - .03, z=A, rx=-.10, item='Chopping boards', ev=E_, why='268 s'); put(herbs, x=8.27, y=5.62, z=A, item='Potted herbs', ev=E_, why='268 s'); put(crock, .15, 'steel', x=8.30, y=5.36, z=A, item='Utensil pot', ev=E_, why='268 s')
    with at(**on('right', R - .02, 4.62, A)): put(picture, .30, .42, 'art_leaves', 'black', .012, 0, 0, .012, z=.215, y=-.05, rx=-.12, item='Small framed print', ev=E_, why='746 s; the art is original')
    put(dining_table, x=6.98, y=1.92, item='Dining table', ev=E_, why='742 and 746 s')
    for sx in (-1, 1):
        for sy in (-1, 1): put(dining_chair, x=6.98 + sx * .60, y=1.92 + sy * .36, rz=-sx * pi / 2, item='Dining chair', ev=E_, why='742 and 146 s'); put(setting, x=6.98 + sx * .26, y=1.92 + sy * .36, z=.75, rz=sx * pi / 2, item='Place setting', ev=E_, why='742 s')
    put(big_flowers, x=6.98, y=1.92, z=.75, item='Yellow flowers in glass vase', ev=E_, why='742 s'); put(wall_clock, **on('right', R, 2.42, 1.50), item='Skeleton wall clock, 1.14 m', ev=E_, why='742 and 746 s'); put(radiator, 1.05, .60, .15, **on('right', R, 1.95), item='Radiator', ev=E_, why='746 s'); put(radiator, .90, .60, .15, **on('left', 5.69, 2.72), item='Radiator', ev=E_, why='742 s'); put(picture, .58, .72, 'art_leaves', 'gloss', .045, .05, 0, .035, **on('left', 5.69, 2.80, 1.55), item='Framed leaf print', ev=E_, why='742 s; the art is original')
    put(curtains, 2.04, 2.17, 'tweed', .34, 8, 21, **on('front', T, 6.98, 2.215), item='Curtains on pole', ev=E_, why='746 s'); [put(patterned_vase, x=x, y=.19, z=.45, item='Patterned vase', ev=E_, why='78 and 288 s') for x in (6.42, 6.98, 7.54)]
    for x, y in ((6.3, 5.2), (7.5, 5.2), (6.3, 3.9), (7.5, 3.0), (6.3, 2.5), (6.3, 1.1), (7.7, 1.1)): put(downlight, x=x, y=y, z=H, item='Ceiling downlight', ev=E_, why='746 s')
    [put(speaker, x=7.0, y=y, z=H, item='Ceiling speaker', ev=E_, why='746 s') for y in (4.5, 1.7)]; put(plate, 'switch', **on('left', 5.57, 2.02 - .92, 1.15)); [put(plate, 'socket', **on('right', R, y, 1.18), item='Double socket', ev=E_, why='742 s') for y in (3.95, 5.62)]


def hall():
    put(radiator, .62, .60, .15, **on('right', 5.49, .74), item='Radiator', ev=E_, why='386 s'); put(picture, .24, .24, 'art_strokes', 'gloss', .02, .03, 0, .02, **on('right', 5.49, .88, 1.66), item='Small print, white frame', ev=E_, why='386 s; the art is original'); put(picture, .23, .30, 'art_hills_c', 'black', .018, .03, 0, .02, **on('right', 5.49, .74, 1.30), item='Small print, black frame', ev=E_, why='386 s; the art is original'); put(chime, **on('right', 5.49, .90, 1.88), item='Door chime', ev=E_, why='386 s')
    boxes('door mat', [(4.10, 5.28, .42, 1.12, .003, .012)], 'mat', .003); note('Dark door mat', E_, '288 s'); put(bevel_mirror, .50, .80, .04, **on('left', 3.60, .82, 1.50), item='Wall mirror', ev=G_, why='only glimpsed at 119 s'); put(plate, 'switch', **on('rear', 2.02, 5.44 + .0, 1.15)); put(downlight, x=4.55, y=.95, z=H, item='Ceiling downlight', ev=E_, why='386 s'); put(downlight, x=4.55, y=1.70, z=H, item='Ceiling downlight', ev=E_, why='386 s'); put(smoke_alarm, x=4.1, y=1.6, z=H, item='Smoke alarm', ev=E_, why='386 s'); put(plate, 'socket', **on('left', 3.60, .5, .45), item='Double socket', ev=G_, why='usual place')


def cloakroom():
    R, B = 5.49, 4.29; put(toilet, x=4.98, y=B, item='Toilet', ev=E_, why='142 s'); put(basin, .50, .40, **on('right', R, 2.98), item='Pedestal basin', ev=E_, why='142 s'); wall_tiles('cloakroom', 'x-', 2.70, 3.26, .93, 1.22, R, .15, .026, 'mosaic_pale', bond=.5); boxes('tile trim', [(R - .012, R, 2.68, 3.28, .915, .93), (R - .012, R, 2.68, 3.28, 1.22, 1.235)], 'gloss'); note('Mosaic splashback', E_, '142 s'); put(bevel_mirror, .50, .60, .05, **on('right', R, 2.98, 1.62), item='Bevelled mirror', ev=E_, why='142 s'); put(radiator, .50, .60, .15, **on('right', R, 3.72), item='Radiator', ev=E_, why='142 s')
    with at(**on('right', R - .075, 3.70, .765)): put(towel, .26, .32, 'towel_yellow', item='Yellow towel', ev=E_, why='142 s')
    [soft('rolled towel', .24, .09, .085, m, 4.98 + dx, B - .42 + dy, .447 + dz, .042) for m, dx, dy, dz in (('towel_yellow', 0, 0, 0), ('towel_grey', 0, -.10, 0), ('towel_yellow', 0, -.05, .075))]; note('Rolled towels', E_, '142 s')
    put(picture, .62, .50, 'art_hills_c', 'frame_gold', .05, .06, 0, .03, **on('rear', B, 4.92, 1.55), item='Gold-framed picture', ev=E_, why='142 s; the art is original'); put(leaning_mirror, x=4.70, y=B - .02, rz=.45, item='Small leaning mirror', ev=E_, why='142 s'); put(toilet_brush, x=4.72, y=B - .32, item='Toilet brush', ev=E_, why='142 s'); put(pump, 'sage', x=5.38, y=2.98 + .0, z=.858, item='Soap pump', ev=E_, why='142 s'); put(downlight, x=5.0, y=2.7, z=H, item='Ceiling downlight', ev=E_, why='124 s'); put(downlight, x=5.0, y=3.7, z=H, item='Ceiling downlight', ev=E_, why='124 s'); put(extractor, **on('rear', B, 5.30, 2.12), item='Extractor', ev=G_, why='usual place')


def utility():
    L, z1 = 3.60, .91; put(base_unit, .42, **on('left', L, 4.60), item='Base unit', ev=E_, why='195 s'); put(base_unit, .60, hinge=1, **on('left', L, 5.11), item='Base unit', ev=E_, why='195 and 752 s'); sx, sy, h = L + .33, 4.98, .20; boxes('worktop', [(L, L + .61, 4.38, sy - h, .87, z1), (L, L + .61, sy + h, YI, .87, z1), (L, sx - h, sy - h, sy + h, .87, z1), (sx + h, L + .61, sy - h, sy + h, .87, z1)], 'laminate', .003); boxes('upstand', [(L, L + .015, 4.38, YI, z1, z1 + .10), (L, L + .61, YI - .015, YI, z1, z1 + .10)], 'laminate', .002); note('Worktop, grey laminate', E_, '752 s')
    put(round_sink, **on('left', sx, sy, z1), item='Round inset sink', ev=E_, why='752 s'); put(microwave, **on('left', L + .10, 5.62, z1), item='Microwave', ev=E_, why='752 s'); put(garlic_basket, **on('left', L + .27, 5.62, z1 + .27), item='Basket of garlic and greens', ev=E_, why='752 s'); put(boiler, **on('left', L, 5.66, 1.42), item='Boiler', ev=E_, why='752 s'); put(picture, .46, .46, 'art_pegs', 'black', .03, .05, 0, .025, **on('left', L, 5.12, 1.52), item='Framed print, black', ev=E_, why='752 s; the art is original'); put(crock, x=L + .22, y=4.52, z=z1, item='White pot with wooden handles', ev=E_, why='195 s'); put(peg_tin, **on('left', L + .30, 4.70, z1), item='Peg tin', ev=E_, why='195 s'); [put(plate, k, **on('left', L, y, 1.16), item=n, ev=E_, why='752 s') for k, y, n in (('socket', 4.86, 'Double socket'), ('switch', 5.08, 'Switch'), ('switch', 5.24, 'Switch'))]; put(plug, **on('left', L, 4.89, 1.16))
    put(consumer_unit, **on('right', 5.49, 5.62, 1.72), item='Fuse board', ev=E_, why='199 s'); put(alarm_panel, **on('right', 5.49, 5.62, 1.40), item='Alarm panel', ev=E_, why='199 s'); put(downlight, x=4.95, y=5.2, z=H, item='Ceiling downlight', ev=E_, why='225 s'); put(plate, 'socket', **on('left', L, 5.66, .35), item='Socket for appliance', ev=E_, why='752 s')


def landing():
    z = F; put(roman, 1.10, .34, 'blind_dark', **on('rear', YI, 4.56, z + 2.16), item='Dark roman blind', ev=E_, why='557 s'); [put(willow, x=x, y=YI + .10, z=z + .80, rz=r, item='Vase with willow twigs', ev=E_, why='557 s') for x, r in ((4.30, 0), (4.84, 2))]; put(picture, .72, .72, 'art_strokes', 'gloss', .04, .05, 0, .035, **on('right', 5.56, 4.14, z + 1.50), item='White-framed abstract', ev=E_, why='554 s; the art is original'); [put(downlight, .9, 2.4, x=x, y=y, z=z + H, item='Ceiling downlight', ev=E_, why='395 s') for x, y in ((5.05, 2.9), (5.05, 4.2), (4.5, 5.45), (4.05, 4.2))]; put(smoke_alarm, x=5.05, y=3.6, z=z + H, item='Smoke alarm', ev=G_, why='usual place'); put(plate, 'switch', **on('right', 5.56, 3.36, z + 1.15), item='Light switch', ev=E_, why='554 s'); put(radiator, .60, .60, .15, **on('right', 5.56, 4.14, z), item='Radiator', ev=G_, why='not seen')


def duvet(name, w, l, m, y0, z, side, foot, seed=0, zmin=None, amp=.022, head=0):
    with at(0, y0, z, pi): return drape(name, w, l, m, side, foot, seed=seed, zmin=zmin, amp=amp, head=head)


def bed_one():
    w, l = 1.50, 2.0; headboard_plain(w + .30, 1.25, 'sofa', .10)
    with at(0, -.10): divan(w, l, .32, .24); duvet('duvet', w + .02, .84, 'white', -.38, .585, .36, .0, 1); duvet('quilt', w + .07, .98, 'quilt', -1.06, .605, .44, .42, 2, -.585); duvet('throw band', w + .10, .30, 'blush', -1.42, .622, .46, .0, 3, -.57, .016)
    for s in (-1, 1):
        with at(s * .37, -.30, .57, 0, -.95): bed_pillow('white', seed=1)
        with at(s * .37, -.36, .62, 0, -.55): bed_pillow('white', seed=2)
        with at(s * .36, -.53, .59, -s * .06, -.36): pillow(.56, .52, .17, 'charcoal', 'yellow', .05, 3)
        with at(s * .32, -.72, .585, -s * .12, -.34): pillow(.46, .44, .15, 'gold_hex', 'champagne', .045, 4)


def bedroom_one():
    z = F; R = 3.52; put(bed_one, **on('right', R, 3.80, z), item='King-size bed with quilt and cushions', ev=E_, why='772 and 780 s'); [put(bedside, **on('right', R, y, z), item='Bedside table', ev=G_, why='only the lamp is visible') for y in (2.55, 5.02 - .22 + .02)]; [put(crystal_lamp, x=R - .20, y=y, z=z + .55, item='Bedside lamp, black shade', ev=E_, why='780 s') for y in (2.55, 4.80)]
    put(curtains, 1.62, 2.17, 'plum', .36, 6, 31, **on('left', T, 3.22, z + 2.215), item='Plum curtains, side window', ev=E_, why='772 s'); put(curtains, 1.72, 2.17, 'plum', .34, 6, 35, **on('rear', YI, 1.79, z + 2.215), item='Plum curtains, rear window', ev=E_, why='780 s'); put(radiator, .90, .48, .15, **on('rear', YI, 1.79, z), item='Radiator', ev=E_, why='780 s'); put(disc_ornament, x=1.80, y=YI + .09, z=z + .80, item='Disc ornament', ev=E_, why='780 s'); [put(terrarium, x=.20, y=y, z=z + .75, rz=r, item='Glass terrarium lantern', ev=E_, why='772 s') for y, r in ((2.86, 0), (3.36, .6))]
    with at(**on('left', T + .02, 4.80, z)):
        put(fretwork_desk, item='Fretwork dressing table', ev=E_, why='780 s'); put(bevel_mirror, .74, .56, .085, 'mirror', .05, 'silver', z=1.42, item='Bevelled mirror', ev=E_, why='780 s'); put(framed_leaf, .20, x=-.36, y=-.14, z=.765, rz=-.25, item='Pressed-leaf frame', ev=E_, why='772 s'); put(framed_leaf, .15, x=-.12, y=-.12, z=.765, rz=.2, item='Pressed-leaf frame', ev=E_, why='772 s'); put(candlestick, x=.24, y=-.16, z=.763, item='Candlestick', ev=E_, why='780 s'); put(gold_jar, x=.44, y=-.15, z=.763, item='Bronze jar', ev=E_, why='780 s')
    put(button_chair, x=1.08, y=5.02, z=z, rz=rad(-68), item='Button-back chair', ev=E_, why='780 s'); put(picture, .44, .36, 'art_hills_c', 'bronze', .04, .04, 0, .03, **on('front', 1.62, 3.02, z + 1.52), item='Framed picture', ev=E_, why='772 s; the art is original'); put(plate, 'switch', 'black', **on('front', 1.62, 2.64, z + 1.15), item='Switch', ev=E_, why='772 s'); put(plate, 'switch', **on('right', R, 4.98, z + 1.35), item='Thermostat and switch', ev=E_, why='780 s'); put(pleat_pendant, x=1.75, y=3.95, z=z + H, item='Pleated drum light', ev=E_, why='772 and 780 s'); put(speaker, x=1.1, y=2.9, z=z + H, item='Ceiling speaker', ev=E_, why='573 s')


def en_suite():
    z = F; L, R, A, B = T, 3.52, T, 1.54; X = 1.10; t = 1.16
    wall_tiles('en-suite', 'x+', A, B, z, z + H, L, 0, 0, 'mosaic'); wall_tiles('en-suite', 'y+', L, X, z, z + H, A, .40, .25, 'tile_grey', [(1.18, 2.38, z + .75, z + 2.10)]); wall_tiles('en-suite', 'y-', L, X, z, z + H, B, .40, .25, 'tile_grey')
    wall_tiles('en-suite', 'y+', X, R, z, z + t, A, .40, .25, 'tile_grey', [(1.18, 2.38, z + .75, z + 2.10)]); wall_tiles('en-suite', 'x-', A, B, z, z + t, R, .40, .25, 'tile_grey'); wall_tiles('en-suite', 'y-', X, 1.665, z, z + t, B, .40, .25, 'tile_grey'); wall_tiles('en-suite', 'y-', 2.515, R, z, z + t, B, .40, .25, 'tile_grey')
    boxes('tile trim', [(X, 1.18, A, A + .012, z + t, z + t + .012), (2.38, R, A, A + .012, z + t, z + t + .012), (R - .012, R, A, B, z + t, z + t + .012), (X, 1.665, B - .012, B, z + t, z + t + .012), (2.515, R, B - .012, B, z + t, z + t + .012)], 'gloss'); note('Wall tiles, grey half height, strip mosaic in the shower', E_, '616 and 646 s')
    boxes('shower tray', [(L, X, A, B, z, z + .06)], 'acrylic', .01); boxes('screen frame', [(X - .02, X + .01, A, A + .03, z + .06, z + 1.95), (X - .02, X + .01, B - .03, B, z + .06, z + 1.95), (X - .02, X + .01, A, B, z + .06, z + .09), (X - .02, X + .01, A, B, z + 1.92, z + 1.95), (X - .015, X + .005, .93, .955, z + .09, z + 1.92)], 'chrome', .002); quad('shower glass', [(X, A + .03, z + .09), (X, B - .03, z + .09), (X, B - .03, z + 1.92), (X, A + .03, z + 1.92)], 'clear'); note('Shower tray and glass screen', E_, '616 s'); put(shower_set, **on('front', A + .012, .70, z), item='Shower and riser rail', ev=E_, why='616 s'); cyl('stool', .15, .42, 'pale_wood', .62, 1.22, z + .06, r2=.17, bevel=.01); note('Wooden stool in shower', E_, '616 s')
    put(basin, .52, .42, **on('right', R - .008, 1.17, z), item='Pedestal basin', ev=E_, why='776 s'); put(toilet, **on('right', R - .008, .64, z), item='Toilet', ev=E_, why='776 s'); put(towel_stack, x=R - .46, y=.64, z=z + .448, rz=-pi / 2 + .3, item='Folded towels', ev=E_, why='776 s'); put(pump, 'soap', .17, x=R - .07, y=1.17, z=z + .858, item='Soap bottle', ev=E_, why='776 s'); put(bevel_mirror, .46, .60, .045, **on('right', R, 1.13, z + 1.56), item='Bevelled mirror', ev=E_, why='605 s'); put(picture, .44, .48, 'art_tree', 'gloss', .04, .04, 0, .035, **on('front', A, 2.92, z + 1.54), item='White-framed print', ev=E_, why='646 s; the art is original'); put(extractor, **on('front', A, 2.62, z + 2.12), item='Extractor', ev=E_, why='646 s'); put(venetian, 1.16, .16, **on('front', A - .10, 1.78, z + 2.10), item='White blind, raised', ev=E_, why='646 s'); [put(ribbed_holder, x=x, y=.22, z=z + .75, item='Ribbed candle holder', ev=E_, why='646 s') for x in (1.62, 2.06)]; put(towel_rail, .45, .80, ('towel_white',), **on('rear', B - .008, 1.39, z + .75), item='Towel radiator', ev=E_, why='616 s'); [put(downlight, .9, 2.0, x=x, y=.94, z=z + H, item='Ceiling downlight', ev=E_, why='646 s') for x in (.72, 1.85, 2.95)]


def bathroom():
    z = F; L, R, A, B = 3.59, 5.80, T, 2.23; q = .17; t = 1.04
    boxes('ledge', [(L, R, A, A + q, z, z + t)], 'tile_white'); boxes('ledge top', [(L, R, A, A + q + .012, z + t, z + t + .018)], 'gloss', .003); wall_tiles('bathroom', 'y+', L, R, z, z + t, A + q, .60, .30, 'tile_white', gap=.003); wall_tiles('bathroom', 'x+', A + q, B, z, z + H, L, .60, .30, 'tile_white', gap=.003); wall_tiles('bathroom', 'x-', A + q, B, z, z + H, R, .60, .30, 'tile_white', gap=.003); wall_tiles('bathroom', 'y-', L, 4.725, z, z + H, B, .60, .30, 'tile_white', gap=.003); wall_tiles('bathroom', 'y+', L, R, z + t + .018, z + H, A, .60, .30, 'tile_white', [(4.12, 5.28, z + 1.33, z + 2.08)], gap=.003); note('Textured white wall tiles and ledge', E_, '757 and 519 s')
    put(bath, .70, 1.70, **on('left', L + .008, A + q + .86, z), item='Bath with panel and hand shower', ev=E_, why='757 s'); put(basin, .55, .44, **on('front', A + q + .008, 4.76, z), item='Pedestal basin', ev=E_, why='757 s'); put(toilet, **on('front', A + q + .008, 5.36, z), item='Toilet', ev=E_, why='757 s'); put(towel_stack, ('towel_yellow', 'towel_grey', 'herringbone'), x=5.36, y=A + q + .44, z=z + .448, rz=.5, item='Folded towels', ev=E_, why='757 s'); put(venetian, 1.12, .70, **on('front', A - .08, 4.70, z + 2.08), item='White slatted blind', ev=E_, why='757 s')
    k = z + t + .018; put(chrome_lantern, .30, x=5.66, y=A + .08, z=k, item='Lantern', ev=E_, why='519 s'); put(canvas, .46, .29, 'art_pebbles', x=5.30, y=A + .075, z=k + .145, rz=pi, rx=-.10, item='Pebble canvas', ev=E_, why='757 s; the art is original'); put(picture, .15, .20, 'art_bloom_1', 'black', .025, 0, 0, .02, x=4.93, y=A + .09, z=k + .10, rz=pi, rx=-.14, item='Small black frame', ev=E_, why='757 s'); put(pump, 'ceramic', .13, x=4.46, y=A + .10, z=k, item='Soap pump', ev=E_, why='757 s'); put(twist, .40, x=4.20, y=A + .09, z=k, item='Twisted metal sculpture', ev=E_, why='757 s'); put(twist, .40, x=3.96, y=A + .09, z=k, item='Twisted metal sculpture', ev=E_, why='757 s')
    put(pump, 'sage', .14, x=5.0, y=A + q + .06, z=z + .858, item='Soap bottle', ev=E_, why='757 s'); put(pump, 'soap', .17, x=3.66, y=A + q + .10, z=z + .54, item='Bath oil', ev=E_, why='757 s'); put(towel_rail, .50, 1.15, **on('right', R - .008, 1.55, z + .75), item='Chrome towel radiator', ev=E_, why='512 s'); put(extractor, **on('front', A, 5.55, z + 2.10), item='Extractor', ev=E_, why='757 s'); [put(downlight, .9, 2.0, x=x, y=y, z=z + H, item='Ceiling downlight', ev=E_, why='512 s') for x, y in ((4.1, 1.35), (5.1, .95), (5.1, 1.75))]


def bed_two():
    w, l = 1.38, 1.90; headboard_button(w + .12, 1.16, 'grey_leather')
    with at(0, -.08): divan(w, l, .32, .24, 'white'); duvet('duvet', w + .02, .56, 'white', -.36, .582, .42, .0, 4); [duvet('dark stripe', w + .035, d, 'charcoal', y, .588, .41, 0, 4, None, .022) for y, d in ((-.52, .09),)]; duvet('spread', w + .06, l - .74, 'quilt_white', -.76, .60, .36, .40, 5, -.55)
    for s in (-1, 1):
        with at(s * .34, -.26, .57, 0, -.95): bed_pillow('white', seed=5)
        with at(s * .34, -.32, .62, 0, -.60): bed_pillow('white', seed=6)
        with at(s * .36, -.48, .59, -s * .10, -.42): pillow(.46, .44, .15, 'gold_hex', None, .03, 7)
        with at(s * .27, -.66, .59, s * .10, -.34): pillow(.47, .45, .16, 'yellow', 'black', .05, 8)


def bedroom_two():
    z = F; R = XI; put(bed_two, **on('right', R, 1.82, z), item='Double bed with buttoned headboard', ev=E_, why='761 s'); [put(tub_table, **on('right', R - .02, y, z), item='White drum bedside table', ev=E_, why='761 s') for y in (2.86, .78)]; [put(slim_lamp, x=R - .20, y=y, z=z + .585, item='Bedside lamp, plum shade', ev=E_, why='761 s') for y in (2.86, .78)]; [put(picture, .30, .30, f'art_bloom_{k}', 'black', .022, .055, 0, .025, **on('right', R, 2.24 - .42 * k, z + 1.62), item='Black-framed print', ev=E_, why='761 s; the art is original') for k in range(3)]
    put(roman, 1.30, .36, 'blind_taupe', **on('front', T, 6.94, z + 2.18), item='Taupe roman blind', ev=E_, why='761 s'); [put(spire, x=x, y=.20, z=z + .75, item='Grey spire ornament', ev=E_, why='761 s') for x in (6.62, 6.94, 7.26)]; put(radiator, .80, .45, .15, **on('front', T, 6.94, z), item='Radiator', ev=E_, why='761 s'); put(bevel_mirror, .90, .62, .05, **on('left', 5.87, 1.28, z + 1.52), item='Bevelled mirror', ev=E_, why='435 s'); put(globes, x=6.95, y=1.75, z=z + H, item='Globe ceiling light', ev=E_, why='78 s, through the window'); put(plate, 'socket', **on('left', 5.87, .72, z + .45), item='Double socket', ev=E_, why='435 s'); put(plate, 'switch', **on('left', 5.63, 3.36, z + 1.15), item='Light switch', ev=E_, why='488 s')


def bed_three():
    w, l = .92, 1.90
    with at(0, -.03): boxes('headboard', [(-w / 2 - .02, w / 2 + .02, -.07, 0, .10, 1.14)], 'check', .02)
    with at(0, -.10): divan(w, l, .30, .22, 'sofa'); duvet('duvet', w + .02, .94, 'tri_teal', -.44, .54, .34, .0, 6); duvet('folded duvet', w + .05, .42, 'tri_pink', -.48, .562, .30, .0, 6, None, .018); duvet('striped throw', w + .06, .68, 'throw', -1.16, .565, .36, .34, 7, -.50)
    with at(.0, -.24, .54, 0, -1.0): bed_pillow('charcoal', .66, .44, .15, 9)
    with at(.02, -.32, .60, 0, -.62): pillow(.62, .42, .15, 'tri_pink', None, 0, 10)
    for m, x, y, r, s in (('linen', .18, -.50, .10, 11),): 
        with at(x, y, .565, r, -.38): pillow(.42, .42, .14, 'white', None, .04, s)
    with at(-.16, -.60, .565, -.35, -.36): pillow(.42, .40, .14, 'lilac', None, .05, 12)
    with at(-.27, -.80, .565, -.75, -.36): pillow(.42, .40, .14, 'navy', None, .05, 13)
    with at(-.02, -.82, .575, -.4): soft_toy()


def bedroom_three():
    z = F; A = 3.66; put(bed_three, x=7.93, y=A, z=z, rz=pi, item='Single bed with throw and cushions', ev=E_, why='767 s'); put(industrial, x=7.06, y=A + .03, z=z, rz=pi, item='Wood and steel bedside table', ev=E_, why='767 s'); put(tripod_lamp, x=6.90, y=A + .22, z=z + .56, item='Tripod lamp', ev=E_, why='767 s'); put(bear, x=7.18, y=A + .24, z=z + .56, rz=.6, item='White bear ornament', ev=E_, why='767 s'); put(gable_pod, x=7.28, y=A + .34, z=z + .56, item='Reed diffuser', ev=E_, why='767 s'); put(ridged_vase, 'ceramic', .09, .04, 8, x=6.98, y=A + .36, z=z + .56, item='Small ridged vase', ev=E_, why='767 s'); put(paned_mirror, **on('front', A, 6.98, z + 1.55), item='Round paned mirror', ev=E_, why='767 s')
    [put(canvas, .42, .56, f'art_hills_{k}', **on('right', XI, y, z + 1.62 + dz), item='Canvas print', ev=E_, why='767 s; the art is original') for k, y, dz in (('a', 5.42, .04), ('b', 4.88, -.06))]; put(roman, 1.28, .42, 'blind_blocks', **on('rear', YI, 7.33, z + 2.20), item='Patterned roman blind', ev=E_, why='767 s'); put(ridged_vase, 'pink', .27, .10, 7, .5, x=7.06, y=YI + .08, z=z + .80, item='Pink faceted vase', ev=E_, why='399 s'); put(ridged_vase, 'sage', .23, .085, 12, .3, x=7.56, y=YI + .08, z=z + .80, item='Green ridged vase', ev=E_, why='399 s'); put(radiator, .60, .48, .15, **on('rear', YI, 6.90, z), item='Radiator', ev=E_, why='421 s'); put(spider4, x=6.95, y=4.85, z=z + H, item='Four-light ceiling fitting', ev=E_, why='767 s'); put(plate, 'socket', **on('right', XI, 5.80, z + .45), item='Double socket', ev=E_, why='767 s'); put(plate, 'switch', **on('left', 5.63, 5.02, z + 1.15), item='Light switch', ev=G_, why='usual place')


def build():
    for g, r, f in (('gf_int', 'living-room', living), ('gf_int', 'kitchen', kitchen), ('gf_int', 'hall', hall), ('gf_int', 'cloakroom', cloakroom), ('gf_int', 'utility', utility), ('ff_int', 'landing', landing), ('ff_int', 'bedroom-one', bedroom_one), ('ff_int', 'en-suite', en_suite), ('ff_int', 'bathroom', bathroom), ('ff_int', 'bedroom-two', bedroom_two), ('ff_int', 'bedroom-three', bedroom_three)):
        with group(g, r): f()
