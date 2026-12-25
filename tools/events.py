"""События тем: ночью поезд на мосту, днём шары-игрушки, в розовой теме бумажные фонарики.

Состояние чата приходит классом m-idle, m-busy или m-waiting; `.w-only` видно, только когда ждут ответа.
Событие запускается, когда Claude начал работать, и само доигрывает круг: сдвиг --r и число кругов --n ставит мод.
"""
import math
import random
import re

from landscape import MONO, PAD, W, block, esc, n, paint, ramp, rnd

LOOP = 40  # секунд на один круг события; такое же число в mod/hooks/register.tsx


def box(x, y, w, h, color, rx=0, extra=''):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{color}"' + (f' rx="{rx}"' if rx else '') + f'{extra}/>'


def textured(shapes):
    """Фигура, а поверх неё та же фигура, залитая узором из символов."""
    return shapes + '<g opacity=".5">' + re.sub(r'fill="[^"]*"', 'fill="url(#weave)"', shapes) + '</g>'


# ---------- ночь: поезд на мосту ----------

def viaduct(top, bottom):
    gap, d = 116, f'M-{PAD} {top}H{W + PAD}V{bottom}H-{PAD}z'
    for x in range(-PAD + 10, W + PAD, gap):
        d += f'M{x} {bottom}V{top + 62}a45 45 0 0 1 90 0V{bottom}z'
    stones = ''.join(block([''.join(rnd.choice('#=+:#') for _ in range(4))], x - 24, y, 10, 10, 'stone') for x in range(-PAD + 10, W + PAD, gap) for y in range(top + 70, bottom, 11))
    rows = [''.join(rnd.choice('=#+=-') for _ in range(286))]
    return (f'<path fill="url(#stone-wall)" fill-rule="evenodd" d="{d}"/>' + block(rows, -PAD, top + 13, 10, 10, 'stone') + stones
            + box(-PAD, top - 5, W + 2 * PAD, 6, '#dfe3ee', 3) + block([''.join(rnd.choice('@#*') for _ in range(286))], -PAD, top + 1, 9, 10, 'cap'))


def wheel(x, y, r):
    spokes = ''.join(f'M0 0L{n(r * math.cos(a))} {n(r * math.sin(a))}' for a in (k * math.pi / 4 for k in range(8)))
    return f'<g transform="translate({x} {y})"><g class="spin"><circle r="{r}" fill="#17151a" stroke="#c9a45a" stroke-width="2.5"/><path d="{spokes}" stroke="#c9a45a" stroke-width="1.6"/></g></g>'


def wagon(x, y):
    w = 188
    body = box(x, y - 62, w, 50, '#7c2430', 4) + box(x, y - 30, w, 4, '#d9ae5c') + box(x - 4, y - 70, w + 8, 10, '#3a2a30', 5) + box(x + 2, y - 74, w - 4, 6, '#dfe3ee', 3)
    windows = ''.join(box(x + 12 + i * 29, y - 55, 19, 21, '#ffd98a', 3) + f'<text class="pane" x="{x + 13 + i * 29}" y="{y - 45}">{rnd.choice(["++", "**", "=+", "o+", "()"])}</text><text class="pane" x="{x + 13 + i * 29}" y="{y - 36}">{rnd.choice(["##", "=#", "#=", "%#"])}</text>' for i in range(6))
    garland = ''.join(f'<text class="bulb b{i % 4}" font-size="9" x="{x + 4 + i * 15}" y="{y - 57 + (i % 2) * 3}">o</text>' for i in range(13))
    letters = block(['=-' * 17], x + 3, y - 17, 8, 9, 'gilt')
    return textured(body) + windows + garland + letters + ''.join(wheel(x + dx, y - 8, 9) for dx in (24, 48, w - 48, w - 24)) + box(x + w, y - 18, 14, 4, '#17151a')


def locomotive(x, y):
    tender = box(x, y - 50, 78, 38, '#23303a', 3) + box(x + 4, y - 58, 70, 12, '#141418', 6)
    cab = box(x + 92, y - 80, 52, 68, '#7c2430', 3) + box(x + 86, y - 88, 64, 9, '#2a2228', 4)
    boiler = box(x + 142, y - 62, 128, 40, 'url(#boiler)', 10) + box(x + 262, y - 66, 16, 48, '#1b1f26', 5) + box(x + 100, y - 22, 178, 10, '#7c2430', 2)
    top = box(x + 166, y - 76, 20, 16, '#c9a45a', 7) + box(x + 206, y - 72, 14, 12, '#c9a45a', 5) + box(x + 242, y - 92, 16, 32, '#1b1f26', 2) + box(x + 236, y - 98, 28, 9, '#c9a45a', 3)
    bands = ''.join(box(x + 142 + k * 28, y - 62, 3, 40, '#c9a45a') for k in range(1, 5))
    plow = f'<path fill="#a32f3a" d="M{x + 272} {y - 20}h16l20 22h-36z"/>'
    window = box(x + 102, y - 72, 30, 22, '#ffd98a', 3)
    snow_ = box(x + 88, y - 92, 60, 6, '#dfe3ee', 3) + box(x + 2, y - 61, 72, 5, '#dfe3ee', 2)
    lamp = f'<path fill="url(#lamp-beam)" d="M{x + 279} {y - 50}L{x + 620} {y - 120}V{y + 10}z"/><circle cx="{x + 279}" cy="{y - 48}" r="8" fill="#fff3c4"/>'
    star = f'<text x="{x + 262}" y="{y - 36}" fill="#ffd166" font-size="18">*</text>'
    label = f'<text x="{x + 20}" y="{y - 26}" fill="#e8c878" font-size="15" font-weight="700">2027</text>'
    return (lamp + textured(tender + cab + boiler + top) + bands + plow + window + snow_ + star + label
            + ''.join(wheel(x + dx, y - 8, 9) for dx in (16, 40, 62)) + ''.join(wheel(x + dx, y - 15, 16) for dx in (118, 156, 194)) + wheel(x + 238, y - 9, 10)
            + box(x + 116, y - 17, 82, 4, '#d9dbe4', 2, ' class="rod"'))


def smoke(x, y):
    """Дым: клубы, сносимые назад, гуще у трубы."""
    rng, cells, size = random.Random(4), {}, 11
    cols, rows, step = 78, 15, 11 * MONO
    balls = [(cols - 3 - k * 3.7, rows - 1.4 - 6.4 * (k / 17) ** .5 + rng.uniform(-.6, .6), 1.25 + k * .19, 1.1 - k / 24) for k in range(18)]
    for j in range(rows):
        for i in range(cols):
            v = max(a * (1 - ((i - bx) * MONO / br) ** 2 - ((j - by) / br) ** 2) for bx, by, br, a in balls)
            if v > .03:
                lit = v - (j / rows) * .25 + rng.uniform(-.1, .1)
                cells[i, j] = ('@', 'puff') if lit > .42 else ('%', 'puff') if lit > .22 else ('*', 'puff-low') if lit > .03 else (':', 'puff-low')
    return paint(cells, cols, rows, x - (cols - 3) * step, y - (rows - 1) * size, size, size)


def train(y):
    art = ''.join(wagon(-650 + i * 206, y) for i in range(3)) + locomotive(-32, y) + smoke(218, y - 100)
    return f'<g class="ride" transform="translate(1000)">{art}</g>'


# ---------- день: шары-игрушки ----------

def balloon(cx, cy, r, base, mark, pattern, cls):
    """Ёлочный шар с корзиной: свет слева сверху, узор обёрнут вокруг сферы."""
    size = max(7, r / 9.5)
    step, cells = size * MONO, {}
    cols, rows = math.ceil(2 * r / step), math.ceil(2 * r / size)
    marks = ''
    for j in range(rows):
        start = None
        for i in range(cols):
            x, y = ((i + .5) * step - r) / r, ((j + .5) * size - r) / r
            inside = x * x + y * y <= .985
            t = pattern(math.atan2(x, math.sqrt(1 - x * x - y * y)), math.asin(y)) if inside else 0
            if t and start is None:
                start = i
            if not t and start is not None:
                marks += f'M{start * step:.0f} {j * size:.0f}h{(i - start) * step:.0f}v{size:.0f}h-{(i - start) * step:.0f}z'
                start = None
            if not inside:
                continue
            z = math.sqrt(1 - x * x - y * y)
            light = max(0, -.5 * x - .62 * y + .6 * z)
            spark = light > .985
            v = .22 + light * .85 + rnd.uniform(-.06, .06)
            ch = '@' if v > .92 else '#' if v > .74 else '%' if v > .6 else '*' if v > .46 else '+' if v > .32 else ':'
            cells[i, j] = ('@' if spark else ch, 'gleam' if spark else f'{cls}{t}{"h" if v > .62 else "l"}')
    k = r / 100
    ropes = f'<path d="M{n(cx - 42 * k)} {n(cy + 92 * k)}L{n(cx - 17 * k)} {n(cy + 140 * k)}M{n(cx + 42 * k)} {n(cy + 92 * k)}L{n(cx + 17 * k)} {n(cy + 140 * k)}M{cx} {n(cy + 100 * k)}V{n(cy + 140 * k)}" stroke="#7a5a3c" stroke-width="{n(2 * k + .4)}" fill="none"/>'
    basket = box(cx - 20 * k, cy + 138 * k, 40 * k, 28 * k, '#9a6a3c', n(4 * k)) + block(['#=#=#'] * 2, cx - 17 * k, cy + 150 * k, 11 * k, 11 * k, 'wicker') + box(cx - 23 * k, cy + 135 * k, 46 * k, 6 * k, '#6f4a2a', 2)
    cap = box(cx - 13 * k, cy - 112 * k, 26 * k, 16 * k, '#e0b04a', 3) + f'<circle cx="{cx}" cy="{n(cy - 119 * k)}" r="{n(8 * k)}" fill="none" stroke="#e0b04a" stroke-width="{n(3.5 * k)}"/>'
    ball = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{base}"/><path transform="translate({cx - r} {cy - r})" fill="{mark}" d="{marks}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ball-light)"/>'
    return ropes + basket + cap + ball + paint(cells, cols, rows, cx - r, cy - r + size * .8, size, size)


def stripes(lon, lat):
    return int((lon + 3.2) / .42) % 2


def band(lon, lat):
    if abs(lat) < .34:
        a, b = (lon * 2.2 + 20) % 1 - .5, lat * 2.2
        return 1 if min(abs(a), abs(b), abs(a - b), abs(a + b)) < .09 and math.hypot(a, b) < .5 else 0
    return 1 if .38 < abs(lat) < .5 or .72 < abs(lat) < .8 else 0


def rings(lon, lat):
    return 1 if abs(lat + .1 * math.sin(lon * 5)) < .2 or .62 < abs(lat) < .85 else 0


# ---------- розовый: фонарики ----------

def lantern_symbol():
    size, rows, half = 7, 13, 8
    cells = {}
    for j in range(rows):
        w = half * (1 - (abs(j - 5.4) / 9.5) ** 2.4)
        for i in range(-half, half + 1):
            if abs(i) <= w:
                glow = 1.15 - math.hypot(i / 9, (j - 8.6) / 9.5) + rnd.uniform(-.05, .05)
                rib = j % 3 == 2
                cells[i + half, j] = ('=' if rib else '@' if glow > .72 else '#' if glow > .5 else '*' if glow > .3 else '+', 'lp-hi' if glow > .7 else 'lp-mid' if glow > .42 else 'lp-low')
    step = size * MONO
    shape = 'M' + 'L'.join(f'{n(s * (half * (1 - (abs(j - 5.4) / 9.5) ** 2.4) + .7) * step)} {n(j * size)}' for s, js in ((1, range(0, 14)), (-1, range(13, -1, -1))) for j in js) + 'z'
    return (f'<g id="paper-lamp"><circle cy="50" r="74" fill="url(#lamp-glow)"/><path fill="url(#lamp-paper)" d="{shape}"/>' + paint(cells, 2 * half + 1, rows, -(half + .5) * step, 6, size, size)
            + box(-17, -4, 34, 6, '#6b2a35', 2) + box(-17, 89, 34, 6, '#6b2a35', 2) + '<path d="M0 95v14M-4 109h8l-2 14h-4z" stroke="#c8324a" fill="#c8324a" stroke-width="2"/></g>')


LAMPS = [(330, 560, 1.0), (1290, 690, 1.15), (505, 420, .62), (1545, 560, .72), (830, 500, .66), (610, 640, .8), (250, 330, .5), (1210, 215, .34), (960, 380, .46),
         (1060, 610, .9), (1180, 440, .6), (585, 735, .5), (720, 300, .42), (150, 620, .7), (890, 200, .3), (560, 220, .3), (1090, 270, .32), (90, 420, .45)]
CALM = 9  # столько фонариков висит всегда, остальные зажигаются, когда Claude ждёт ответа


def lamp(x, y, s):
    return f'<use href="#paper-lamp" transform="translate({x} {y - 60}) scale({s})"/>'


def lanterns():
    rng, out = random.Random(12), ''
    for i, (x, y, s) in sorted(enumerate(LAMPS), key=lambda q: q[1][2]):
        art = f'<g class="hang l{i % 5}">{lamp(x, y, s)}</g>'
        if s > .6:
            y0 = 792 + rng.randrange(0, 24)
            art += '<g class="shine">' + ''.join(f'<text x="{x}" y="{y0 + k * 9}" text-anchor="middle" font-size="11">{"=-" * w}</text>' for k, w in enumerate((4, 6, 5, 3, 2))) + '</g>'
        out += art if i < CALM else f'<g class="w-only">{art}</g>'
    return out


def risers():
    """Новые фонарики поднимаются с озера друг за другом, пока Claude работает."""
    spots = [(410, .8), (1370, .9), (560, .55), (1130, .6), (300, .6), (1240, .5), (880, .7), (1560, .55)]
    return ''.join(f'<g class="rise u{i}" opacity="0">{lamp(x, 860, s)}</g>' for i, (x, s) in enumerate(spots))


def torii(x, y):
    s, k = 11, 11 * MONO
    rows = ['=' * 30, '\\' + '#' * 28 + '/', '     ##       ##       ##     ', '   ' + '#' * 24 + '   '] + ['     ##                ##     '] * 11
    w = 30 * k
    left = x - w / 2
    r = lambda a, b, q, e: box(left + a, y + b, q, e, '#a92a35')
    return r(0, -9, w, 20) + r(3 * k, 25, w - 6 * k, 10) + r(5 * k, 10, 2 * k, 160) + r(23 * k, 10, 2 * k, 160) + r(14 * k, 10, 2 * k, 16) + '<g fill="#ff8a7a">' + block(rows, left, y, s, s) + '</g>'


# ---------- когда Claude ждёт ответа ----------

def burst():
    """Один раскрытый салют: круги символов от середины, к краям мельче."""
    out = ''
    for i, (radius, count, ch, size) in enumerate(((20, 7, '*', 20), (46, 12, '*', 22), (76, 17, '+', 21), (106, 22, '*', 18), (132, 26, '·', 22))):
        out += f'<g font-size="{size}">' + ''.join(
            f'<text x="{radius * math.cos(a) - size * .3:.0f}" y="{radius * math.sin(a) + size * .35:.0f}">{ch}</text>'
            for a in (2 * math.pi * (k + i % 2 / 2) / count for k in range(count))) + '</g>'
    return f'<g id="sky-burst">{out}</g>'


def fireworks():
    spots = [(1130, 200, 1.05), (690, 190, 1.2), (930, 300, .75), (1330, 330, .6), (190, 260, .85), (1010, 120, .6)]
    return '<g class="w-only">' + ''.join(f'<g transform="translate({x} {y}) scale({k})"><use href="#sky-burst" class="boom boom{i % 3} k{i}"/></g>' for i, (x, y, k) in enumerate(spots)) + '</g>'


def confetti():
    rng = random.Random(8)
    groups = ''
    for color in range(4):
        bits = ''.join(f'<text x="{rng.randrange(0, W)}" y="{rng.randrange(0, 1000)}">{rng.choice("*+o~=")}</text>' for _ in range(26))
        groups += f'<g class="t{color}">{bits}</g>'
    return f'<g class="w-only"><g class="rain" font-size="22" font-weight="700"><g id="con-fetti">{groups}</g><use href="#con-fetti" y="-1000"/></g></g>'


# ---------- сцены ----------

def night():
    return {'sky': fireworks(), 'lake': viaduct(716, 806) + train(712)}


def day():
    far = balloon(760, 235, 40, '#2a7a58', '#f0e6d4', rings, 'c')
    return {
        'clouds': f'<g class="sail2"><g class="float1">{balloon(1165, 300, 56, "#1f6f9c", "#e0b04a", band, "b")}</g></g>'
                  f'<g class="ride2" transform="translate(-100)">{far}</g>',
        'lake': f'<g class="sail1"><g class="float0">{balloon(425, 480, 104, "#c8283c", "#e8dcc8", stripes, "a")}</g></g>'
                f'<g class="sail2"><g class="float2">{balloon(985, 520, 78, "#2a7a58", "#f0e6d4", rings, "c")}</g></g>',
        'front': confetti(),
    }


def pink():
    return {'lake': torii(425, 690) + risers() + lanterns()}


PAINT = {'a0': ('#a81e30', '#ff6b74'), 'a1': ('#c4b096', '#ffffff'), 'b0': ('#17597f', '#4fb0dc'), 'b1': ('#a87c26', '#ffe08a'), 'c0': ('#1f6247', '#5fc492'), 'c1': ('#c9b795', '#ffffff')}

COMMON = '''.w-only{display:none}.m-waiting .w-only{display:inline}.left{font-size:17px}
@keyframes lift{0%,100%{transform:translate(0,9px)}50%{transform:translate(12px,-13px)}}
'''

CSS = {
    'night': '''.stone{fill:#8b8d9c}.cap{fill:#fff}.gilt{fill:#e8c878}.pane{fill:#a8641f;font-size:11px;font-weight:700}.puff{fill:#c9ccd8}.puff-low{fill:#7d808e}
.ride{animation:ride 40s linear var(--r) var(--n) both}.spin{animation:spin 2.5s linear infinite}
.boom{animation:boom 9s ease-out infinite}.k1{animation-delay:-1.5s}.k2{animation-delay:-3s}.k3{animation-delay:-4.5s}.k4{animation-delay:-6s}.k5{animation-delay:-7.5s}
@keyframes ride{from{transform:translateX(-620px)}to{transform:translateX(2320px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes boom{0%{transform:scale(.05);opacity:0}4%{transform:scale(.2);opacity:1}26%{transform:scale(1);opacity:1}52%{transform:scale(1.12) translateY(12px);opacity:0}100%{transform:scale(1.12);opacity:0}}
''',
    'day': '''.wicker{fill:#e0b27a}.gleam{fill:#fff}.t0{fill:#e2453f}.t1{fill:#f0b429}.t2{fill:#2a8f62}.t3{fill:#a24bc0}
.float0{animation:lift 17s ease-in-out infinite}.float1{animation:lift 23s ease-in-out -9s infinite}.float2{animation:lift 20s ease-in-out -5s infinite}
.sail1{animation:sail1 40s ease-in-out var(--r) var(--n) both}.sail2{animation:sail2 40s ease-in-out var(--r) var(--n) both}.ride2{animation:ride2 40s linear var(--r) var(--n) both}
.rain{animation:rain 13s linear infinite}
@keyframes sail1{0%,100%{transform:none}30%{transform:translate(70px,-120px)}65%{transform:translate(-60px,-60px)}}
@keyframes sail2{0%,100%{transform:none}35%{transform:translate(-90px,-70px)}70%{transform:translate(110px,-20px)}}
@keyframes ride2{from{transform:translate(-860px,60px)}to{transform:translate(900px,-60px)}}
@keyframes rain{to{transform:translateY(1000px)}}
''',
    'pink': '''.shine{fill:#e8703a}.lp-hi{fill:#fff6d0}.lp-mid{fill:#ffcf8a}.lp-low{fill:#ff9a78}
.hang{animation:lift 14s ease-in-out infinite}.l1{animation-delay:-3s}.l2{animation-delay:-6s}.l3{animation-delay:-9s}.l4{animation-delay:-11s}.shine{animation:shine 6s ease-in-out infinite}
.rise{animation:rise 40s linear var(--r) var(--n) both}''' + ''.join(f'.u{i}{{animation-delay:calc(var(--r) + {i * 2.5:.1f}s)}}' for i in range(1, 8)) + '''
@keyframes rise{0%{transform:translate(0,0);opacity:0}5%{transform:translate(4px,-49px);opacity:1}35%{transform:translate(26px,-340px);opacity:1}68%{transform:translate(-22px,-680px);opacity:1}92%{transform:translate(0,-927px);opacity:1}100%{transform:translate(8px,-1010px);opacity:0}}
''',
}
CSS['day'] += ''.join(f'.{k}l{{fill:{a}}}.{k}h{{fill:{b}}}' for k, (a, b) in PAINT.items())

DEFS = {
    'night': ramp('stone-wall', (0, '#54566a', 1), (1, '#25262f', 1)) + ramp('boiler', (0, '#59636f', 1), (.35, '#323a45', 1), (1, '#14171c', 1))
             + '<linearGradient id="lamp-beam"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></linearGradient>'
             + '<pattern id="weave" width="18" height="16" patternUnits="userSpaceOnUse"><g fill="#fff" opacity=".45" font-size="8"><text x="0" y="7">#=+</text><text x="0" y="15">=:#</text></g></pattern>' + burst(),
    'day': '<radialGradient id="ball-light" cx=".34" cy=".28" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#101830" stop-opacity=".5"/></radialGradient>',
    'pink': ramp('lamp-paper', (0, '#e0584a', 1), (.6, '#ff9d5c', 1), (1, '#ffd98a', 1)) + ramp('lamp-glow', (0, '#ffd08a', .6), (1, '#ffd08a', 0), flat=True) + lantern_symbol(),
}
