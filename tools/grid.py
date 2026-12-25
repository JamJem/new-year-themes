"""Экономия энергии: все движения картинки меняются в одни и те же мгновения, FPS раз в секунду.

Без этого браузер перерисовывает весь фон 60 раз в секунду, и ноутбук греется.
"""
import re

FPS = 12
SLOW_FPS = 2      # горы, облака, сияние и мерцание меняются еле заметно, им хватает двух раз в секунду
SLOW = {'pan', 'drift', 'sway', 'lift', 'glow', 'shine'}
FRAMES = re.compile(r'@keyframes ([\w-]+)\{((?:[^{}]*\{[^{}]*\})*)\}')


def snap(seconds, fps=FPS):
    """Ближайшее мгновение сетки."""
    return round(seconds * fps) / fps


def whole(seconds, fps, where):
    count = seconds * fps
    if abs(count - round(count)) > 1e-6:
        raise ValueError(f'{where}: {seconds} с не попадает в сетку {fps} кадров в секунду')
    return round(count)


def on_grid(css):
    """Заменяет плавные движения шагами. Готовые покадровые движения (step-end) не трогает."""
    rules = {}
    for name, seconds, timing in re.findall(r'animation:([\w-]+) ([\d.]+)s ([\w-]+)', css):
        if timing != 'step-end':
            rules.setdefault(name, set()).add(float(seconds))
    for seconds in re.findall(r'animation-delay:[^;}]*?(-?[\d.]+)s', css):
        whole(float(seconds), FPS, 'animation-delay')
    even = {}

    def frames(m):
        name, fps = m[1], SLOW_FPS if m[1] in SLOW else FPS
        if name not in rules:
            return m[0]
        stops = sorted((float({'from': '0', 'to': '100'}.get(p.strip(), p.strip().rstrip('%'))), decl.strip(';'))
                       for keys, decl in re.findall(r'([^{}]+)\{([^{}]*)\}', m[2]) for p in keys.split(','))
        if len({tuple(sorted(d.split(':')[0] for d in decl.split(';'))) for _, decl in stops}) > 1:
            raise ValueError(f'{name}: в каждой точке нужны одни и те же свойства')
        at = [p for p, _ in stops]
        gaps = {round(b - a, 6) for a, b in zip([0, *at], [*at, 100]) if b > a}
        if len(gaps) == 1:                       # точки стоят равномерно: шаги можно задать прямо в правиле
            even[name] = 100 / gaps.pop()
            return m[0]
        if len(rules[name]) > 1:
            raise ValueError(f'{name}: при неравных промежутках длительность должна быть одна')
        total = next(iter(rules[name]))
        whole(total, fps, name)
        ticks = [round(p / 100 * total * fps) for p in at]
        out = ''
        for i, (_, decl) in enumerate(stops):
            if i + 1 < len(stops):
                count = 1 if stops[i + 1][1] == decl else max(1, ticks[i + 1] - ticks[i])
                decl += f';animation-timing-function:steps({count})'
            out += f'{100 * ticks[i] / total / fps:.4f}'.rstrip('0').rstrip('.') + f'%{{{decl}}}'
        return f'@keyframes {name}{{{out}}}'

    css = FRAMES.sub(frames, css)

    def rule(m):
        name, seconds = m[1], float(m[2])
        if name not in even or m[3] == 'step-end':
            return m[0]
        return f'animation:{name} {m[2]}s steps({whole(seconds / even[name], SLOW_FPS if name in SLOW else FPS, name)})'

    return re.sub(r'animation:([\w-]+) ([\d.]+)s ([\w-]+)', rule, css)
