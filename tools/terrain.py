"""Горы: высоты считаются фрактальным шумом, освещаются луной слева и переводятся в символы."""
import numpy as np


def noise(shape, cells, rng):
    """Плавный шум: случайная сетка, сглаженная до нужного размера."""
    gy, gx = max(2, int(cells[0]) + 2), max(2, int(cells[1]) + 2)
    grid = rng.random((gy, gx))
    y = np.linspace(0, gy - 1.001, shape[0])
    x = np.linspace(0, gx - 1.001, shape[1])
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = y - yi, x - xi
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None, :]
    a, b = grid[np.ix_(yi, xi)], grid[np.ix_(yi, xi + 1)]
    c, d = grid[np.ix_(yi + 1, xi)], grid[np.ix_(yi + 1, xi + 1)]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def ridged(shape, cells, octaves, rng):
    """Острые гребни: шум складывается с изломом, мелкие детали растут только на хребтах."""
    total, amp, weight, norm = np.zeros(shape), 1.0, np.ones(shape), 0
    for _ in range(octaves):
        v = (1 - np.abs(2 * noise(shape, cells, rng) - 1)) ** 2 * weight
        total += v * amp
        norm += amp
        weight = np.clip(v * 1.7, 0, 1)
        amp *= .5
        cells = (cells[0] * 2.03, cells[1] * 2.03)
    return total / norm


def render(cols, rows, seed, peaks, cells=(3, 9), rough=.55, light=(-.62, .5, -.6)):
    """Возвращает яркость ячеек (0..1, NaN — небо) и высоту силуэта в долях для каждого столбца.

    peaks: [(центр 0..1, ширина, высота 0..1)] — где стоят вершины.
    """
    rng = np.random.default_rng(seed)
    sx, sy = 3, 5  # точек на символ
    width, height, depth = cols * sx, rows * sy, 260
    x = np.linspace(0, 1, width)[None, :]
    z = np.linspace(0, 1, depth)[:, None]
    shape = (depth, width)
    # Вершины: конусы с хребтом вглубь, поверх — фрактальные гребни.
    base = np.zeros(shape)
    for i, (cx, w, h) in enumerate(peaks):
        bend = cx + .05 * (noise((depth, 1), (4, 1), rng) - .5)
        d = np.abs(x - bend) / w
        away = np.abs(z - .62) / .62
        base = np.maximum(base, h * np.clip(1 - np.sqrt(d ** 2 + (away * .9) ** 2), 0, 1) ** 1.05)
    ridge = ridged(shape, cells, 6, rng)
    field = base * (1 - rough * .55) + ridge * rough * (.18 + base * .95)
    field *= np.clip(z / .22, 0, 1) ** .6
    # Свет: нормаль поверхности против направления на луну.
    gz, gx = np.gradient(field)
    nx, nz, ny = -gx * width * .55, -gz * depth * .55, np.full(shape, 1.0)
    size = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    lx, ly, lz = np.array(light) / np.linalg.norm(light)
    lamb = (nx * lx + ny * ly + nz * lz) / size
    glow = np.clip(.12 + .95 * np.clip(lamb, 0, 1) + .25 * (field - .35), 0, 1)
    # Проекция: идём от ближних точек к дальним, дальние видны только выше ближних.
    out = np.full((height, width), np.nan)
    horizon = np.full(width, height)
    for k in range(depth):
        far = z[k, 0]
        top = (height - 1 - (field[k] * (1.02 - .12 * far) + far * .06) * height).astype(int)
        for i in np.nonzero(top < horizon)[0]:
            out[max(0, top[i]):horizon[i], i] = glow[k, i]
            horizon[i] = max(0, top[i])
    cells_ = out.reshape(rows, sy, cols, sx).transpose(0, 2, 1, 3).reshape(rows, cols, -1)
    seen = np.mean(~np.isnan(cells_), axis=2)
    with np.errstate(all='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            lum = np.nanmean(cells_, axis=2)
    lum[seen < .45] = np.nan
    return lum, 1 - horizon.reshape(cols, sx).min(axis=1) / height
