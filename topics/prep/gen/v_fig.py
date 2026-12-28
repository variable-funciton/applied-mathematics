# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math

from .fig_kit import T, chart


def lin(a, b, n=80):
    return [a + (b - a) * i / n for i in range(n + 1)]

def curve(f, x0, x1, areas=(), xt=(), cap='', W=5.0, H=2.6, texts=(), lines=(), n=120, top=None, points=(), y='y', x='x'):
    X = lin(x0, x1, n)
    top = top or max((f(v) for v in X)) * 1.12
    sh = x0 if x0 > 0 else 0
    g = lambda v: min(f(v), top)
    cv = []
    for a, b in areas:
        a, b = (max(a, x0), min(b, x1))
        cv.append({'pts': [(a - sh, 0)] + [(v - sh, g(v)) for v in lin(a, b, 50)] + [(b - sh, 0), (a - sh, 0)], 'color': 'gray', 'fill': True})
    cv.append({'pts': [(v - sh, g(v)) for v in X], 'color': 'blue'})
    for v in lines:
        cv.append({'pts': [(v - sh, 0), (v - sh, g(v))], 'color': 'gray', 'dash': True})
    return chart(cv, W=W, H=H, cap=cap, x=x, y=y, xt=[(a - sh, s) for a, s in xt], yt=[], texts=[(t[0] - sh, *t[1:]) for t in texts], points=[(p[0] - sh, *p[1:]) for p in points], box=(min(0, x0) if x0 <= 0 else 0, x1 - sh, 0, top), noO=sh > 0 and x0 > (x1 - x0) * 0.02)

npdf = lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi)

def two(f, c, lab, cap, x='t', st=None, side='two', R=None):
    R = max(R or 3.6, c * 1.35, min(abs(st or 0) * 1.12, 6))
    ar = {'two': [(-R, -c), (c, R)], 'right': [(c, R)], 'left': [(-R, -c)], 'mid': [(-c, c)]}[side]
    ts = [(v, s) for v, s in ((-c, '-' + lab), (c, lab)) if side in ('two', 'mid') or (v > 0) == (side == 'right')]
    top = f(0) * 1.12
    s = curve(f, -R, R, ar, ts, cap, W=5.2, H=2.5, x=x, y='', top=top)
    return s if st is None else stat(s, max(-R, min(R, st)), 5.2 / (2 * R))

REJ_ = '網かけの範囲が棄却域．黒い点が，標本から求めた統計量の値'

def stat(s, v, k):
    s['points'] = list(s['points']) + [(v * k, 0, '', 'above')]
    s['curves'] = s['curves'] + [{'pts': [(v * k, 0), (v * k, 2.05)], 'color': 'gray', 'dash': True}]
    s['texts'] = s['texts'] + [(v * k, 2.02, T('統計量'), 'above left' if v < 0 else 'above right')]
    return s
