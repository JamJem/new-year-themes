"""Собирает темы: python3 tools/build.py [папка для просмотра]

Пишет mod/hooks/themes/<тема>/scene.ts. Нужен numpy. Метки @…@ внутри картинки заполняет mod/hooks/scene.ts.
"""
import re
import sys
from pathlib import Path

import events
import landscape as land
from grid import on_grid
from palettes import DAY, PINK

ROOT = Path(__file__).resolve().parent.parent


def recolor(text, palette):
    return re.sub(r'#([0-9a-f]{6})\b', lambda m: '#' + palette.get(m.group(1), m.group(1)), text)


def clocked(css):
    """Все движения отсчитываются от --t, поэтому после смены состояния картинка продолжается, а не прыгает в начало."""
    css = re.sub(r'animation:(\w+) ([\d.]+s) ([\w-]+(?:\(\d+\))?)(?: (-?[\d.]+s))? infinite',
                 lambda m: f'animation:{m[1]} {m[2]} {m[3]} ' + (f'calc(var(--t) + {m[4]})' if m[4] else 'var(--t)') + ' infinite', css)
    return re.sub(r'animation-delay:(-?[\d.]+s)', r'animation-delay:calc(var(--t) + \1)', css)


def scene(name):
    land.rnd.seed(2027)
    w = land.world()
    style, defs = land.STYLE, land.DEFS + land.pine_symbols()
    if name == 'night':
        style, defs = land.dark(style), land.dark(defs)
        sky, tint = land.stars() + land.aurora() + land.moon(land.MOON_X, 215), '#ffe3a0'
    elif name == 'day':
        style, defs = recolor(style, DAY) + '.moon{fill:#fff6c4}.fall{fill:#fff;opacity:1}', recolor(defs, DAY)
        sky, tint = land.aurora() + land.moon(land.MOON_X, 215, False).replace('#8f8563', '#ffdc5e'), '#c8322d'
    else:
        style, defs = recolor(style, PINK) + '.moon{fill:#ff9a94}.fall{fill:#fff}.f0,.f2{fill:#ff7fa8}', recolor(defs, PINK)
        sky, tint = land.aurora() + land.moon(land.MOON_X, 215, False).replace('#8f8563', '#e8425a'), '#b3203a'
        w['far'], w['mid'] = land.range_layer('far', 690, 10, 42, 11, [(.27, .42, .93)], rough=.16), ''
        for i, (count, size, chars) in enumerate(((40, 14, '✿*·'), (26, 20, '✿❀*'), (10, 28, '❀✿'))):
            w[f'snow{i}'] = land.snow(i, count, size, chars)
    e = {'sky': '', 'clouds': '', 'lake': '', 'front': ''} | getattr(events, name)()

    def deep(k, art):  # чем дальше слой, тем сильнее он сдвигается
        return f'<g class="d{k}">{art}</g>'

    body = (deep(0, sky + e['sky']) + deep(1, w['far']) + '@year@' + deep(2, w['clouds'] + e['clouds'] + land.fog(560, 150, .5) + w['mid'] + land.fog(630, 120, .6))
            + deep(3, w['wood0'] + land.fog(690, 80, .55)) + w['snow0'] + deep(4, w['wood1'] + w['lake'] + e['lake'])
            + w['back'] + w['tree'] + w['snow1'] + w['front'] + land.lights() + e['front'] + w['snow2'])
    css = 'svg{--t:@t@s;--r:@r@s;--n:@n@}' + clocked(on_grid(style + events.COMMON + events.CSS[name])) + f'.year,.left{{fill:{tint}}}.m-rest *{{animation-play-state:paused!important}}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {land.W} {land.H}" width="100%" height="100%" preserveAspectRatio="xMaxYMax slice">'
            f'<style>{css}</style><defs>{defs}{events.DEFS[name]}</defs><rect width="{land.W}" height="{land.H}" fill="url(#sky-night)"/><g class="m-@mood@">{body}</g></svg>').replace('\n', '')


def quote(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def main():
    for name in ('night', 'day', 'pink'):
        svg = scene(name)
        folder = ROOT / 'mod' / 'hooks' / 'themes' / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'scene.ts').write_text(f'// Собрано tools/build.py, руками не править.\nexport const SCENE = {quote(svg)}\n')
        print(name, len(svg), 'символов')
        for out in sys.argv[1:]:
            Path(out, f'{name}.svg').write_text(svg)


if __name__ == '__main__':
    main()
