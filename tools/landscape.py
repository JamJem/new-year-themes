"""Пейзаж слоями: небо, горы, лес, озеро, сугробы, ёлка. События тем лежат в events.py, сборка — в build.py."""
import colorsys
import math
import random
import re

import numpy as np

from terrain import render

W, H = 1600, 1000
PAD = 60  # запас по бокам: слои сдвигаются, край не должен показаться
MONO = 0.602  # ширина символа относительно кегля
GAP = 30  # пробелы длиннее этого режут строку на куски, так запись короче
rnd = random.Random(2027)


def n(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.') if abs(v) >= .05 else '0'


def esc(s):
    s = s.replace('/*', '/^').replace('*/', '^/')  # Claude Code принимает их за комментарий и не рисует сцену
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def block(rows, x, y, line, size, cls=''):
    """Строки символов одним блоком."""
    out = ''
    for i, row in enumerate(rows):
        at = 0
        for piece in row.rstrip().split(' ' * GAP):
            text = piece.strip()
            if text:
                left = at + len(piece) - len(piece.lstrip())
                out += f'<text x="{x + left * size * MONO:.0f}" y="{y + i * line:.0f}">{esc(text)}</text>'
            at += len(piece) + GAP
    return f'<g class="{cls}" font-size="{n(size)}">{out}</g>' if out else ''


def layers(cells, cols, rows):
    """{(x, y): (символ, слой)} -> {слой: строки}"""
    out = {}
    for (x, y), (ch, layer) in cells.items():
        out.setdefault(layer, [[' '] * cols for _ in range(rows)])[y][x] = ch
    return {k: [''.join(r) for r in v] for k, v in out.items()}


def paint(cells, cols, rows, x, y, line, size):
    return ''.join(block(v, x, y, line, size, k) for k, v in layers(cells, cols, rows).items())


# ---------- 1. небо ----------

def stars():
    out = ''
    for i in range(44):
        y = int(rnd.random() ** 1.5 * 520) + 12
        out += f'<text class="s{i % 4}" x="{rnd.randrange(0, W)}" y="{y}">{rnd.choice("..··+*")}</text>'
    return f'<g class="stars">{out}</g>'


def aurora():
    """Две ленты сияния: цвет даёт градиент, а рисунок — узор из символов."""
    out = ''
    for k, (y, tall, wave, cls) in enumerate(((250, 190, 60, 'au0'), (175, 150, 46, 'au1'))):
        xs = range(-PAD, W + PAD + 1, 50)
        low = [(x, y + wave * math.sin(x / 210 + k * 2) + wave * .4 * math.sin(x / 83 + k)) for x in xs]
        high = [(x + 30, v - tall * (.65 + .35 * math.sin(x / 160 + k * 1.7))) for x, v in low]
        d = 'M' + 'L'.join(f'{x:.0f} {v:.0f}' for x, v in low + high[::-1]) + 'z'
        out += f'<g class="{cls}"><g fill="url(#aurora-{k})"><path id="ribbon-{k}" d="{d}"/></g><use href="#ribbon-{k}" fill="url(#curtain)"/></g>'
    return out


def moon(cx, cy, craters=True):
    rows, size, r = [], 10, 11
    for j in range(r * 2):
        row = ''
        for i in range(int(r * 2 / MONO)):
            x, y = (i + .5) * MONO / r - 1, (j + .5) / r - 1
            d = math.hypot(x, y)
            crater = min(math.hypot(x + .3, y + .2) - .2, math.hypot(x - .25, y - .35) - .24, math.hypot(x - .3, y + .45) - .13)
            crater = crater if craters else 1
            row += ' ' if d > 1 else ':' if crater < -.05 else '+' if crater < 0 else '@' if d < .6 else '#' if d < .82 else '*'
        rows.append(row)
    return (f'<circle cx="{cx}" cy="{cy}" r="230" fill="url(#moon-glow)"/><circle cx="{cx}" cy="{cy}" r="{r * size - 3}" fill="#8f8563"/>'
            + block(rows, cx - r * size, cy - r * size + 8, size, size, 'moon'))


# ---------- 2. горы ----------

def range_layer(name, base, size, rows, seed, peaks, **how):
    """Горный хребет: силуэт с заливкой закрывает дальние слои, поверх — свет и тень символами."""
    step = size * MONO
    cols = math.ceil((W + 2 * PAD) / step)
    lum, edge = render(cols, rows, seed, peaks, **how)
    x0, y0 = -PAD, base - rows * size
    cells = {}
    for r in range(rows):
        for c in range(cols):
            v = lum[r, c]
            if np.isnan(v):
                continue
            v = float(v) * (1 - .55 * max(0, (r / rows - .55) / .45)) + rnd.uniform(-.05, .05)  # низ тонет в тумане
            if v > .74:
                cells[c, r] = (rnd.choice('@#%#') if v > .88 else rnd.choice('#*%'), f'{name}-hi')
            elif v > .42:
                cells[c, r] = (rnd.choice('+=*') if v > .58 else rnd.choice('-+:'), f'{name}-mid')
            elif v > .22 and (c + r) % 2:
                cells[c, r] = (rnd.choice(':.'), f'{name}-mid')
    top = [(x0 + (i + .5) * step, base - float(h) * rows * size) for i, h in enumerate(edge)]
    d = f'M{x0} {base + 40}V{n(top[0][1])}' + ''.join(f'L{n(x)} {n(y)}' for x, y in top[::2]) + f'L{W + PAD} {n(top[-1][1])}V{base + 40}z'
    return f'<path fill="url(#{name}-rock)" d="{d}"/>' + paint(cells, cols, rows, x0, y0 + size * .8, size, size)


def puffs(name, cols, rows, size, x, y, seed, blobs):
    """Облако: сумма мягких шаров, плотность переводится в символы."""
    rng = random.Random(seed)
    balls = [(rng.uniform(.1, .9) * cols, rows * rng.uniform(.45, .85), rng.uniform(.16, .34) * rows * 1.6) for _ in range(blobs)]
    cells = {}
    for r in range(rows):
        for c in range(cols):
            v = sum(max(0, 1 - ((c - bx) * MONO / br) ** 2 - ((r - by) / br * 1.25) ** 2) for bx, by, br in balls)
            if v > .12:
                lit = v * 1.25 - (r / rows) * .5 + rng.uniform(-.1, .1)
                cells[c, r] = (('@', 'puff-hi') if lit > .95 else ('#', 'puff-hi') if lit > .62 else ('+', 'puff-mid') if lit > .3
                               else ('.', 'puff-mid'))
    art = paint(cells, cols, rows, 0, 0, size, size)
    w, h = cols * size * MONO, rows * size
    back = f'<ellipse cx="{n(w / 2)}" cy="{n(h * .6)}" rx="{n(w * .56)}" ry="{n(h * .62)}" fill="url(#puff-back)"/>'
    return f'<g transform="translate({x} {y})"><g class="{name}">{back}{art}</g></g>'


def fog(y, tall, alpha):
    return f'<rect x="-{PAD}" y="{y}" width="{W + 2 * PAD}" height="{tall}" fill="url(#fog)" opacity="{alpha}"/>'


# ---------- 3. лес ----------

def pine_cells(rows, spread, seed):
    """Ель с ярусами: слева светит луна, справа тень, на краях веток снег."""
    rng = random.Random(seed)
    half, tiers, r = [], [], 0
    while r < rows:
        length = max(3, round(2.5 + r * .16))
        for k in range(length):
            grow = (r + k) / rows
            half.append(max(0, (grow * .72 + (k + 1) / length * .28) * spread * (1 if r else (k + 1) / length)))
            tiers.append(k / length)
        r += length
    half, tiers = half[:rows], tiers[:rows]
    cells, mid = {}, math.ceil(spread) + 1
    for r, h in enumerate(half):
        last = r + 1 == rows or tiers[r + 1] == 0
        for c in range(-round(h), round(h) + 1):
            side = c / max(1, h)
            droop = last and rng.random() < .25
            if droop:
                continue
            light = .55 - side * .5 - (1 - tiers[r]) * .3 + rng.uniform(-.2, .2)
            snowy = (last and rng.random() < .8) or (abs(side) > .8 and rng.random() < .5) or (light > .75 and rng.random() < .3)
            tone = 'snow' if snowy and side < .75 else 'lit' if light > .45 else 'dim'
            ch = {'snow': rng.choice('@#*'), 'lit': rng.choice('^*Y%'), 'dim': rng.choice('^:"~')}[tone]
            cells[c + mid, r] = (ch, tone)
    return cells, mid, half


def pine_symbols():
    """Три ели в defs: лес складывается из них ссылками и почти ничего не весит."""
    out = ''
    for i, (rows, spread) in enumerate(((15, 6), (19, 7), (12, 5))):
        cells, mid, half = pine_cells(rows, spread, 40 + i)
        step = 10 * MONO
        shape = 'M0 -6' + ''.join(f'L{n(-(h + .6) * step)} {n((r + 1) * 9)}' for r, h in enumerate(half)) + ''.join(
            f'L{n((h + .6) * step)} {n((r + 1) * 9)}' for r, h in reversed(list(enumerate(half)))) + 'z'
        art = paint({k: (c, 'p-' + t) for k, (c, t) in cells.items() if t != 'dim' or (k[0] + k[1]) % 2}, mid * 2 + 1, rows, -(mid + .5) * step, 9, 9, 10)
        out += f'<g id="pine-{i}" transform="translate(0 {-rows * 9})"><path class="p-body" d="{shape}"/>{art}</g>'
    return out


def forest(cls, base, gap, scale, wave, seed):
    rng = random.Random(seed)
    trees, x = [], -PAD
    while x < W + PAD:
        s = scale * rng.uniform(.75, 1.25)
        trees.append((base + wave * math.sin(x / 190 + seed) + rng.uniform(-5, 5), x, s, rng.randrange(3)))
        x += gap * rng.uniform(.6, 1.4)
    trees.sort()
    uses = ''.join(f'<use href="#pine-{i}" transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"/>' for y, x, s, i in trees)
    pts = 'L'.join(f'{x} {n(base - 6 + wave * math.sin(x / 190 + seed))}' for x in range(-PAD, W + PAD + 1, 40))
    return f'<g class="{cls}"><path class="hill" d="M{pts}V{base + 90}H-{PAD}z"/>{uses}</g>'


# ---------- 4. озеро ----------

def lake(top, bottom, moon_x):
    size, cells = 11, {}
    step = size * MONO
    cols, rows = math.ceil((W + 2 * PAD) / step), math.ceil((bottom - top) / size)
    for r in range(rows):
        near = r / rows
        for c in range(cols):
            x = c * step - PAD
            path = abs(x - moon_x) / (26 + 95 * near)  # лунная дорожка шире к зрителю
            if path < 1 and rnd.random() < .85 - path * .65:
                cells[c, r] = (rnd.choice('=~-#') if path < .45 else rnd.choice('-~'), 'glint')
            elif rnd.random() < .05 + .05 * near:
                for k in range(rnd.randrange(3, 8)):
                    if c + k < cols:
                        cells[c + k, r] = (rnd.choice('-_~'), 'ice')
    return (f'<rect x="-{PAD}" y="{top - 6}" width="{W + 2 * PAD}" height="{bottom - top + 40}" fill="url(#ice-floor)"/>'
            + paint(cells, cols, rows, -PAD, top + 6, size, size))


# ---------- 5. передний план ----------

def drift(name, height_at, size, density):
    """Сугроб: гребень плотный и светлый, ниже символы редеют и темнеют."""
    step = size * MONO
    cols = math.ceil(W / step)
    y0 = min(height_at(x) for x in range(0, W + 1, 20))
    rows = math.ceil((H - y0) / size) + 1
    cells = {}
    for c in range(cols):
        x = c * step
        slope = height_at(x + 12) - height_at(x - 12)
        for r in range(rows):
            deep = (y0 + r * size - height_at(x)) / size
            if deep < .35:
                continue
            light = 1.05 - deep * .17 - slope * .02 + rnd.uniform(-.22, .22)
            if light > .72:
                cells[c, r] = (rnd.choice('@#%#'), 'snow-hi')
            elif light > .42:
                cells[c, r] = (rnd.choice('*+='), 'snow-mid')
            elif rnd.random() < density:
                cells[c, r] = (rnd.choice('.:·'), 'snow-low')
    path = f'M0 {H}V{n(height_at(0))}' + ''.join(f'L{x} {n(height_at(x))}' for x in range(25, W + 1, 25)) + f'V{H}z'
    return f'<path fill="url(#{name})" d="{path}"/>' + paint(cells, cols, rows, 0, y0, size, size)


def back_drift(x):
    return 868 + 16 * math.sin(x / 170 + .8) + 7 * math.sin(x / 61) - 26 * math.exp(-((x - 1480) / 230) ** 2)


def front_drift(x):
    return 962 + 14 * math.sin(x / 240 + 2.4) + 5 * math.sin(x / 77) - 34 * math.exp(-((x - 330) / 190) ** 2)


def tree(cx, base):
    """Главная ёлка: ярусы веток со снегом, лунный свет слева, гирлянда по спирали."""
    size, rows, spread = 12.5, 34, 16
    cells, mid, half = pine_cells(rows, spread, 5)
    cells = {k: (c, 't-' + t) for k, (c, t) in cells.items()}
    k = 0
    for turn in range(7):
        r0 = 4 + turn * 4.3
        for c in range(-spread, spread + 1):
            h = half[min(rows - 1, int(r0))]
            r = round(r0 + 1.9 * (c / max(1, h)) + 1.2 * (1 - (c / max(1, h)) ** 2))
            if 0 <= r < rows and abs(c) < half[r] - .3:
                if (c + turn) % 4 == 0:
                    cells[c + mid, r] = ('O', f'bulb b{k % 4}')
                    k += 1
                else:
                    cells[c + mid, r] = ('~', 'tinsel')
    step, line = size * MONO, size * .95
    y0 = base - rows * line
    x0 = cx - (mid + .5) * step
    shape = f'M{cx} {n(y0 - line)}' + ''.join(f'L{n(cx - (h + .7) * step)} {n(y0 + r * line)}' for r, h in enumerate(half)) + ''.join(
        f'L{n(cx + (h + .7) * step)} {n(y0 + r * line)}' for r, h in reversed(list(enumerate(half)))) + 'z'
    trunk = f'<path class="trunk" d="M{cx - 14} {n(base - 14)}h28v30h-28z"/>'
    star = block(['    .    ', "  . | .  ", '-- (*) --', "  ' | '  "], cx - 4.5 * step, y0 - 3.4 * line, line, size, 'star')
    return (f'<ellipse cx="{cx}" cy="{base + 12}" rx="150" ry="13" class="under"/>{trunk}<circle cx="{cx}" cy="{n(y0 - 18)}" r="105" fill="url(#star-glow)"/>'
            f'<path fill="url(#tree-body)" d="{shape}"/>' + paint(cells, mid * 2 + 1, rows, x0, y0, line, size) + star)


GIFTS = [
    (1322, 'g0', ['  \\o/  ', '+--#--+', '|  #  |', '|  #  |', '+--#--+']),
    (1376, 'g1', [' \\o/ ', '+-#-+', '|+#+|', '+-#-+']),
    (1568, 'g2', ['  \\o/  ', '+--#--+', '|. # .|', '| .#. |', '+--#--+']),
]


def gifts(base):
    out = ''
    for x, cls, rows in GIFTS:
        size = 13
        w, h = len(rows[1]) * size * MONO, (len(rows) - 1) * size
        cells = {(c, r): (ch, 'bow' if ch in '\\/o#' else 'box') for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != ' '}
        out += (f'<g transform="translate({n(x - w / 2)} {base - h})"><rect class="{cls}" x="1" y="6" width="{n(w - 2)}" height="{h}"/>'
                + paint(cells, 8, len(rows), 0, 0, size, size) + '</g>')
    return out


def lights():
    """Гирлянда висит дугами вдоль верхнего края."""
    wire, bulbs, k = '', '', 0
    for x in range(0, W, 200):
        wire += f'M{x} 58q100 62 200 0'
        for t in (.1, .26, .42, .58, .74, .9):
            bulbs += f'<text class="bulb b{k % 4}" x="{n(x + 200 * t - 4)}" y="{n(58 + 124 * t * (1 - t) + 13)}">O</text>'
            k += 1
    return f'<path class="wire" d="{wire}"/><g font-size="13">{bulbs}</g>'


def snow(i, count, size, chars):
    """Слой снега нарисован дважды, друг над другом, поэтому падает без шва."""
    flakes = ''.join(f'<text x="{rnd.randrange(0, W)}" y="{rnd.randrange(0, H)}">{rnd.choice(chars)}</text>' for _ in range(count))
    return f'<g class="fall f{i}" font-size="{size}"><g id="fl-{i}">{flakes}</g><use href="#fl-{i}" y="-{H}"/></g>'


# ---------- свет, цвет и движение ----------

def ramp(name, *stops, flat=False):
    parts = ''.join(f'<stop offset="{at}" stop-color="{color}"' + (f' stop-opacity="{alpha}"' if alpha != 1 else '') + '/>' for at, color, alpha in stops)
    return f'<radialGradient id="{name}">{parts}</radialGradient>' if flat else f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{parts}</linearGradient>'


DEFS = (
    ramp('sky-night', (0, '#070b1c', 1), (.35, '#101a38', 1), (.62, '#2a3c6e', 1), (.75, '#4a5f98', 1), (1, '#1a2546', 1))
    + ramp('far-rock', (0, '#3d5288', 1), (.6, '#3a4f86', 1), (1, '#5a70ab', 1))
    + ramp('mid-rock', (0, '#1f2d57', 1), (.55, '#263663', 1), (1, '#41558c', 1))
    + ramp('ice-floor', (0, '#5d76b4', 1), (.35, '#30447a', 1), (1, '#1c2a52', 1))
    + ramp('drift-back', (0, '#5a72ad', 1), (.4, '#33467a', 1), (1, '#1c2850', 1))
    + ramp('drift-front', (0, '#40548c', 1), (.7, '#1a2447', 1), (1, '#121a36', 1))
    + ramp('tree-body', (0, '#1c5040', 1), (1, '#0b2622', 1))
    + ramp('fog', (0, '#8fa5d8', 0), (.55, '#8fa5d8', .75), (1, '#8fa5d8', 0))
    + ramp('aurora-0', (0, '#7b6cf0', 0), (.45, '#4fd6c0', .3), (1, '#5ff0a8', .05))
    + ramp('aurora-1', (0, '#e072c8', 0), (.5, '#7a8cf5', .26), (1, '#58d8d0', .04))
    + ramp('moon-glow', (.35, '#f6e8c2', .42), (.6, '#c9cdf0', .13), (1, '#c9cdf0', 0), flat=True)
    + ramp('star-glow', (0, '#ffe08a', .5), (1, '#ffe08a', 0), flat=True)
    + ramp('puff-back', (0, '#6f86c4', .75), (.55, '#6f86c4', .4), (1, '#6f86c4', 0), flat=True)
    + ramp('warm', (0, '#ffc46b', .34), (1, '#ffc46b', 0), flat=True)
    + '<pattern id="curtain" width="21" height="26" patternUnits="userSpaceOnUse"><g fill="#a8ffe0" opacity=".3" font-size="11">'
    '<text x="1" y="9">|</text><text x="8" y="17">:</text><text x="15" y="12">|</text><text x="1" y="22">:</text><text x="15" y="25">.</text></g></pattern>')

STYLE = '''
text{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;white-space:pre}
.stars{fill:#d6e0ff;font-size:14px}.moon{fill:#fff3d2}
.far-hi{fill:#dfe8ff}.far-mid{fill:#90a5d9}
.mid-hi{fill:#a9bbe8}.mid-mid{fill:#5f77b4}
.puff-hi{fill:#dce5ff}.puff-mid{fill:#93a7dc}
.p-body,.hill{fill:var(--body)}.p-snow{fill:var(--snow)}.p-lit{fill:var(--lit)}.p-dim{fill:var(--dim)}
.w0{--body:#33467c;--snow:#93a7da;--lit:#566cab;--dim:#445a95}
.w1{--body:#111c3a;--snow:#d3defb;--lit:#4d8485;--dim:#2c5160}
.glint{fill:#fff0c4}.ice{fill:#8ea5dc}
.snow-hi{fill:#f1f5ff}.snow-mid{fill:#aabde9}.snow-low{fill:#6b82be}
.t-snow{fill:#f1f6ff}.t-lit{fill:#6fcf97}.t-dim{fill:#2f7d5c}.tinsel{fill:#e6cd85}.trunk{fill:#4a2f22}.star{fill:#ffe9a3}
.year{fill:#ffe3a0}.wire{fill:none;stroke:#3d4f82;stroke-width:1.5}
.g0{fill:#a3323f}.g1{fill:#2d659c}.g2{fill:#2f7a58}.bow{fill:#ffe08a}.box{fill:#fff;opacity:.55}
.under{fill:#0d1530;opacity:.55}
.fall{fill:#fff}.f0{opacity:.55}.f1{opacity:.75}.f2{opacity:.9}
.bulb{font-weight:700}.b0{fill:#ff7a66}.b1{fill:#ffd166}.b2{fill:#7ed0ff}.b3{fill:#c9f29b}
.b0,.b1,.b2,.b3{animation:glow 4.8s ease-in-out infinite}.b1{animation-delay:-1.2s}.b2{animation-delay:-2.4s}.b3{animation-delay:-3.6s}
.s0,.s1,.s2,.s3{animation:glow 7s ease-in-out infinite}.s1{animation-delay:-2s}.s2{animation-delay:-3.7s}.s3{animation-delay:-5.4s}
.star,.glint{animation:shine 5s ease-in-out infinite}
.y0,.y1,.y2,.y3{animation:hop 6s ease-in-out infinite}.y1{animation-delay:.25s}.y2{animation-delay:.5s}.y3{animation-delay:.75s}
.au0{animation:sway 17s ease-in-out infinite}.au1{animation:sway 23s ease-in-out -9s infinite}
.boom0{fill:#ffd98a}.boom1{fill:#9fe0ff}.boom2{fill:#ff9d8a}
.f0{animation:fall 46s linear infinite}.f1{animation:fall 29s linear infinite}.f2{animation:fall 19s linear infinite}
.d0,.d1,.d2,.d3,.d4{animation:pan 48s ease-in-out infinite}
.d0{--far:46px}.d1{--far:36px}.d2{--far:26px}.d3{--far:16px}.d4{--far:8px}
.c0{animation:drift 70s ease-in-out infinite}.c1{animation:drift 95s ease-in-out -30s infinite}.c2{animation:drift 82s ease-in-out -50s infinite}
@keyframes pan{0%,100%{transform:translateX(calc(var(--far)*-1))}50%{transform:translateX(var(--far))}}
@keyframes drift{0%,100%{transform:translateX(-70px)}50%{transform:translateX(90px)}}
@keyframes sway{0%,100%{transform:none;opacity:.75}50%{transform:translateX(38px) skewX(-7deg);opacity:1}}
@keyframes glow{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes shine{0%,100%{opacity:1}50%{opacity:.65}}
@keyframes hop{0%,16%,100%{transform:none}8%{transform:translateY(-7px)}}
@keyframes fall{0%{transform:none}25%{transform:translate(14px,250px)}50%{transform:translate(0,500px)}75%{transform:translate(-14px,750px)}100%{transform:translateY(1000px)}}
'''

MOON_X = 420


def world():
    """Общие слои всех тем, от дальнего к ближнему."""
    far_peaks = [(.05, .13, .6), (.2, .17, .74), (.41, .2, .95), (.6, .15, .72), (.78, .19, .9), (.97, .15, .7)]
    mid_peaks = [(.0, .14, .8), (.14, .1, .5), (.3, .14, .78), (.5, .13, .55), (.67, .15, .82), (.88, .13, .7), (1., .1, .5)]
    return {
        'far': range_layer('far', 660, 10, 37, 11, far_peaks),
        'clouds': puffs('c0', 50, 9, 11, 560, 395, 3, 9) + puffs('c1', 44, 8, 11, 1230, 440, 8, 8) + puffs('c2', 38, 7, 10, 250, 420, 21, 7),
        'mid': range_layer('mid', 715, 11, 19, 7, mid_peaks),
        'wood0': forest('w0', 716, 33, .62, 8, 2),
        'wood1': forest('w1', 762, 44, 1.05, 10, 5),
        'lake': lake(776, 872, MOON_X),
        'back': drift('drift-back', back_drift, 13, .12),
        'tree': tree(1472, 878) + gifts(934),
        'front': drift('drift-front', front_drift, 14, .1),
        'snow0': snow(0, 40, 12, '.·*'), 'snow1': snow(1, 30, 18, '*+*'), 'snow2': snow(2, 14, 27, '*❄*'),
    }


# Огоньки не глохнут вместе с небом, луна чуть тусклее.
KEEP = {'#7ed0ff': '#7ed0ff', '#c9f29b': '#c9f29b', '#fff3d2': '#e6d9b4', '#8f8563': '#6e664b'}


def dark(svg):
    """Тёмная версия: синее уходит в графит, зелёное глохнет, тёплые огни остаются."""
    def turn(m):
        color = m.group(0)
        if color in KEEP:
            return KEEP[color]
        full = color if len(color) == 7 else '#' + ''.join(c * 2 for c in color[1:])
        h, l, sat = colorsys.rgb_to_hls(*(int(full[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        hue = h * 360
        if hue < 70 or hue > 320:
            # Огоньки, луна, звезда, подарки; белый снег остаётся светлым, но не слепит.
            return color if sat > .15 and l < .97 else '#d6d7dd'
        calm = .16 if hue > 200 else .6
        l = (.34 * l + .47 * l ** 3) if hue > 200 else l * .72
        return '#%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, sat * calm))
    return re.sub(r'#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])', turn, svg)
