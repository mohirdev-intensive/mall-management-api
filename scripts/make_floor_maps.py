#!/usr/bin/env python3
"""Draws the 5 demo floor maps (docs/maps/qavat-N.svg) and an isometric view of them.

Schematic visitor map, not a construction drawing. Rules: docs/chizma_talablari.md.
Edit this file and run `python3 scripts/make_floor_maps.py` to redraw.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'docs' / 'maps'
W, H = 1600, 1000  # 1 unit = 5 cm, so the building is 80 x 50 m
FONT = 'Inter, Arial, sans-serif'

COLORS = {
    'oziq': '#cfe8c9', 'kiyim': '#cfdcf5', 'oyin': '#ffe1a8', 'maydon': '#ffd3dc',
    'poyabzal': '#e8d7c3', 'tex': '#c9e6ee', 'gozal': '#f3d3ec', 'sport': '#d5ecc0',
    'kitob': '#e4dcf6', 'cafe': '#ffd9c2', 'kino': '#cfc9e8', 'xizmat': '#dde3ea',
}


def split(x, y, w, h, n, horizontal=True):
    """Cut a strip into n equal units."""
    if horizontal:
        return [(x + i * w / n, y, w / n, h) for i in range(n)]
    return [(x, y + i * h / n, w, h / n) for i in range(n)]


def slots(top, bottom, left, right, island=(), entrance=False):
    """Shop rectangles around the ring corridor and on the two central islands.

    Returns (rect, side) pairs; side says where the shop door faces.
    """
    result = [(r, 's') for r in split(240, 50, 1120, 170, top)] if top else []
    result += [(r, 'w') for r in split(1380, 230, 170, 540, right, False)] if right else []
    if bottom:
        if entrance:  # keep the middle of the south facade free
            half = bottom // 2
            row = split(240, 780, 470, 170, half) + split(890, 780, 470, 170, bottom - half)
        else:
            row = split(240, 780, 1120, 170, bottom)
        result += [(r, 'n') for r in row]
    result += [(r, 'e') for r in split(50, 230, 170, 540, left, False)] if left else []
    for count, (x, y, side) in zip(island, ((330, 310, 'n'), (330, 500, 's'), (970, 310, 'n'), (970, 500, 's'))):
        result += [(r, side) for r in split(x, y, 300, 190, count)]
    return result


def units(kind, rects, start=1):
    return [(f'shop-{kind}-{n:02d}', kind, f'{n:02d}', rect, side)
            for n, (rect, side) in enumerate(rects, start)]


def floor_1():
    return units('oziq', slots(7, 6, 3, 3, (2, 1, 2, 1), entrance=True))


def floor_2():
    return units('kiyim', slots(5, 4, 2, 2, (2, 1, 1, 1), entrance=False))


def floor_3():
    return (units('oyin', slots(6, 0, 3, 3, (0, 0, 2, 2)))
            + units('maydon', [((240, 780, 1120, 170), 'n'), ((330, 310, 300, 380), 'w')]))


def floor_4():
    rects = slots(5, 4, 3, 3, (1, 1, 1, 1))
    return (units('tex', rects[0:5]) + units('poyabzal', rects[5:8]) + units('gozal', rects[8:12])
            + units('sport', rects[12:15]) + units('kitob', rects[15:]))


def floor_5():
    return (units('cafe', slots(8, 0, 0, 3))
            + units('xizmat', slots(0, 0, 3, 0))
            + units('kino', [((240, 780, 555, 170), 'n'), ((805, 780, 555, 170), 'n')]))


FLOORS = [floor_1, floor_2, floor_3, floor_4, floor_5]


def renumber(shops):
    """One running number per floor, so two shops never show the same label."""
    return [(f'{uid[:-2]}{n:02d}', kind, f'{n:02d}', r, side)
            for n, (uid, kind, _, r, side) in enumerate(shops, 1)]


def rect(x, y, w, h, fill, extra=''):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{fill}" {extra}/>'


def text(x, y, value, size, fill='#1f2a37', weight=600):
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="middle" fill="{fill}">{value}</text>')


def line(x1, y1, x2, y2, color='#475569', width=2):
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{width}"/>'


def door(x, y, w, h, side):
    """A light gap in the wall that faces the corridor."""
    size = 44
    ends = {
        'n': (x + w / 2 - size / 2, y, x + w / 2 + size / 2, y),
        's': (x + w / 2 - size / 2, y + h, x + w / 2 + size / 2, y + h),
        'w': (x, y + h / 2 - size / 2, x, y + h / 2 + size / 2),
        'e': (x + w, y + h / 2 - size / 2, x + w, y + h / 2 + size / 2),
    }
    return line(*ends[side], color='#ffffff', width=7)


def stairs(x, y):
    """Emergency stair in a fire-rated shaft."""
    parts = [rect(x, y, 180, 170, '#e7f6ec', 'stroke="#15803d" stroke-width="5"')]
    for i in range(9):
        parts.append(line(x + 20 + i * 17.5, y + 22, x + 20 + i * 17.5, y + 100, '#15803d'))
    parts.append(line(x + 20, y + 61, x + 160, y + 61, '#15803d', 3))
    parts.append(rect(x + 40, y + 118, 100, 34, '#15803d', 'rx="6"'))
    parts.append(text(x + 90, y + 142, 'EXIT', 22, '#ffffff', 700))
    return ''.join(parts)


def person(x, y, color, skirt=False, s=1.0):
    body = (f'<polygon points="{x:.0f},{y:.0f} {x + 13 * s:.0f},{y + 30 * s:.0f} {x - 13 * s:.0f},{y + 30 * s:.0f}" '
            f'fill="{color}"/>') if skirt else rect(x - 9 * s, y, 18 * s, 30 * s, color, 'rx="4"')
    return (f'<circle cx="{x:.0f}" cy="{y - 9 * s:.0f}" r="{7 * s:.0f}" fill="{color}"/>' + body
            + rect(x - 7 * s, y + 29 * s, 5 * s, 17 * s, color) + rect(x + 2 * s, y + 29 * s, 5 * s, 17 * s, color))


def toilets(x, y):
    return ''.join([
        rect(x, y, 180, 170, '#e3eefb', 'stroke="#475569" stroke-width="3"'),
        line(x + 90, y, x + 90, y + 115),
        person(x + 45, y + 45, '#1d4ed8'),
        person(x + 135, y + 45, '#be185d', skirt=True),
        text(x + 90, y + 148, 'WC', 30, '#1e3a8a', 700),
    ])


def mother_room(x, y):
    """Mother-and-baby room, with an accessible toilet next to it."""
    return ''.join([
        rect(x, y, 180, 170, '#fdeaf1', 'stroke="#475569" stroke-width="3"'),
        line(x + 112, y, x + 112, y + 170),
        person(x + 42, y + 55, '#be185d', skirt=True, s=1.2),
        person(x + 80, y + 80, '#f472b6', s=0.65),
        text(x + 56, y + 150, '0+', 26, '#9d174d', 700),
        f'<circle cx="{x + 146}" cy="{y + 92}" r="22" fill="none" stroke="#1d4ed8" stroke-width="5"/>',
        f'<circle cx="{x + 146}" cy="{y + 42}" r="8" fill="#1d4ed8"/>',
        line(x + 146, y + 54, x + 146, y + 86, '#1d4ed8', 6),
        line(x + 146, y + 70, x + 166, y + 70, '#1d4ed8', 5),
        text(x + 146, y + 150, 'WC', 20, '#1e3a8a', 700),
    ])


def atrium(number):
    """Two lifts and the escalators; the same place on every floor."""
    parts = [rect(660, 320, 280, 360, '#ffffff', 'stroke="#94a3b8" stroke-width="3" rx="14"')]
    for x in (700, 820):
        parts.append(rect(x, 340, 80, 80, '#dbeafe', 'stroke="#1d4ed8" stroke-width="4"'))
        parts.append(line(x, 340, x + 80, 420, '#93c5fd'))
        parts.append(line(x + 80, 340, x, 420, '#93c5fd'))
        parts.append(f'<polygon points="{x + 25},374 {x + 40},354 {x + 55},374" fill="#1d4ed8"/>')
        parts.append(f'<polygon points="{x + 25},386 {x + 40},406 {x + 55},386" fill="#1d4ed8"/>')
    for x in (705, 825):
        parts.append(rect(x, 470, 70, 180, '#f1f5f9', 'stroke="#475569" stroke-width="3"'))
        for i in range(1, 12):
            parts.append(line(x, 470 + i * 15, x + 70, 470 + i * 15, '#64748b'))
    parts.append(text(800, 455, str(number), 34, '#64748b', 700))
    return ''.join(parts)


def furniture(uid, x, y, w, h):
    """Play equipment or cinema seats drawn inside big zones."""
    parts = []
    zone = uid.rsplit('-', 1)[0]
    wide = w > h
    if zone == 'shop-maydon' and wide:
        for i, color in enumerate(['#f87171', '#60a5fa', '#34d399', '#fbbf24', '#a78bfa', '#fb7185'] * 2):
            parts.append(f'<circle cx="{x + 70 + i * 88:.0f}" cy="{y + (55 if i % 2 else 115)}" r="24" fill="{color}"/>')
    elif zone == 'shop-maydon':
        parts.append(f'<circle cx="{x + 150}" cy="{y + 100}" r="62" fill="#fde68a" stroke="#d97706" stroke-width="5"/>')
        parts.append(rect(x + 50, y + 230, 90, 110, '#93c5fd', 'rx="12"'))
        parts.append(rect(x + 170, y + 230, 90, 110, '#86efac', 'rx="45"'))
    elif uid.startswith('shop-kino'):
        parts.append(rect(x + 60, y + 140, w - 120, 10, '#334155'))  # screen
        for row in range(4):
            for col in range(int((w - 80) // 30)):
                parts.append(rect(x + 42 + col * 30, y + 24 + row * 24, 20, 14, '#6d63a8', 'rx="4"'))
    return ''.join(parts)


def floor_svg(number, shops):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">',
        rect(0, 0, W, H, '#ffffff'),
        rect(40, 40, 1520, 920, '#f4f4f1', 'stroke="#334155" stroke-width="10"'),
    ]
    for uid, kind, label, (x, y, w, h), side in shops:
        parts.append(rect(x, y, w, h, COLORS[kind], f'id="{uid}" stroke="#475569" stroke-width="3"'))
        parts.append(furniture(uid, x, y, w, h))
        parts.append(door(x, y, w, h, side))
        if not uid.startswith(('shop-maydon', 'shop-kino')):
            parts.append(text(x + w / 2, y + h / 2 + 9, label, 26))
    if number == 5:  # food court seating on the two islands
        for x0 in (370, 1010):
            for col in range(3):
                for row in range(3):
                    cx, cy = x0 + col * 110, 370 + row * 130
                    parts.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="#fde9d9" stroke="#c2714f" stroke-width="3"/>')
                    for dx, dy in ((-38, 0), (38, 0), (0, -38), (0, 38)):
                        parts.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="9" fill="#c2714f"/>')
    parts += [stairs(50, 50), toilets(1370, 50), mother_room(50, 780), stairs(1370, 780), atrium(number)]
    for x in (275, 1325):
        for y in (265, 500, 735):
            parts.append(f'<circle cx="{x}" cy="{y}" r="11" fill="#94a3b8"/>')
    if number == 1:  # main entrance
        parts.append(line(730, 960, 870, 960, '#f4f4f1', 14))
        parts.append('<polygon points="800,800 840,850 815,850 815,935 785,935 785,850 760,850" fill="#15803d"/>')
    parts.append('</svg>')
    return '\n'.join(parts) + '\n'


# ---------- isometric ("3D") view ----------

def iso(x, y, z, ox, oy):
    return f'{ox + (x - y) * 0.866:.0f},{oy + (x + y) * 0.5 - z:.0f}'


def shade(color, factor):
    return '#' + ''.join(f'{int(int(color[i:i + 2], 16) * factor):02x}' for i in (1, 3, 5))


def box(x, y, w, h, z, height, color, ox, oy):
    """A box seen from the south-east: top, south face and east face."""
    top = z + height
    faces = [
        ((x, y + h, z), (x + w, y + h, z), (x + w, y + h, top), (x, y + h, top), 0.78),
        ((x + w, y, z), (x + w, y + h, z), (x + w, y + h, top), (x + w, y, top), 0.64),
        ((x, y, top), (x + w, y, top), (x + w, y + h, top), (x, y + h, top), 1.0),
    ]
    return ''.join(
        f'<polygon points="{" ".join(iso(*p, ox, oy) for p in face[:4])}" fill="{shade(color, face[4])}" '
        f'stroke="#475569" stroke-width="1.5"/>' for face in faces)


def iso_floor(number, shops, ox, oy, z=0):
    services = [
        ((50, 50, 180, 170), '#86d0a0', 'EXIT'), ((1370, 780, 180, 170), '#86d0a0', 'EXIT'),
        ((1370, 50, 180, 170), '#b9d4f5', 'WC'), ((50, 780, 180, 170), '#f6c1d6', '0+'),
        ((700, 340, 80, 80), '#8fb8ee', ''), ((820, 340, 80, 80), '#8fb8ee', ''),
        ((705, 470, 70, 180), '#b8c2ce', ''), ((825, 470, 70, 180), '#b8c2ce', ''),
    ]
    blocks = [(r, COLORS[kind], '' if uid.startswith(('shop-maydon', 'shop-kino')) else label,
               14 if kind == 'maydon' else 60) for uid, kind, label, r, _ in shops]
    blocks += [(r, color, label, 90 if label == 'EXIT' else 60) for r, color, label in services]
    parts = [box(40, 40, 1520, 920, z - 24, 24, '#e2e2dc', ox, oy)]
    for (x, y, w, h), color, label, height in sorted(blocks, key=lambda b: b[0][0] + b[0][1]):
        parts.append(box(x + 3, y + 3, w - 6, h - 6, z, height, color, ox, oy))
        if label:
            cx, cy = iso(x + w / 2, y + h / 2, z + height, ox, oy).split(',')
            parts.append(text(int(cx), int(cy) + 9, label, 26))
    return ''.join(parts)


def iso_svg(all_floors):
    cell_w, cell_h = 2500, 1900
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cell_w * 3} {cell_h * 2}" '
             f'width="{cell_w * 3}" height="{cell_h * 2}">', rect(0, 0, cell_w * 3, cell_h * 2, '#f8fafc')]
    for i, shops in enumerate(all_floors):
        col, row = i % 3, i // 3
        ox, oy = col * cell_w + 1000, row * cell_h + 220
        parts.append(iso_floor(i + 1, shops, ox, oy))
        parts.append(text(col * cell_w + 420, row * cell_h + 200, str(i + 1), 160, '#334155', 700))
    # The whole building: floors stacked, the top one stays visible.
    ox, oy = 2 * cell_w + 1000, cell_h + 450
    for i in range(5):
        z = i * 110
        if i < 4:
            parts.append(box(40, 40, 1520, 920, z, 86, '#c7dbee', ox, oy))
            parts.append(box(30, 30, 1540, 940, z + 86, 24, '#e2e2dc', ox, oy))
        else:
            parts.append(iso_floor(5, all_floors[4], ox, oy, z + 24))
    parts.append('</svg>')
    return '\n'.join(parts) + '\n'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_floors = [renumber(make()) for make in FLOORS]
    for number, shops in enumerate(all_floors, 1):
        ids = [s[0] for s in shops]
        assert len(ids) == len(set(ids)), f'duplicate zone id on floor {number}'
        (OUT / f'qavat-{number}.svg').write_text(floor_svg(number, shops))
        print(f'qavat-{number}.svg: {len(shops)} clickable zones')
    (OUT / 'izometriya.svg').write_text(iso_svg(all_floors))


if __name__ == '__main__':
    main()
