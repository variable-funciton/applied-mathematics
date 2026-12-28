# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from .fig_kit import chart, ring


FULL, DASH = ({'color': 'blue'}, {'color': 'gray', 'dash': True})

def lin(a, b, n=120):
    return [a + (b - a) * i / n for i in range(n + 1)]

def P(f, a, b, n=120, **k):
    return {'pts': [(x, float(f(x))) for x in lin(a, b, n)], **(k or FULL)}

def seg(*q, **k):
    return {'pts': [(float(a), float(b)) for a, b in q], **(k or DASH)}

def graph(cv, x0, x1, xt, yt=(), cap='', W=5.0, H=2.7, texts=(), points=(), x='x', y='y', lo=None, hi=None, white=(), noO=False):
    ys = [q[1] for c in cv for q in c['pts']] + [q[1] for q in points] + [0]
    y0, y1 = (min(ys) if lo is None else lo, max(ys) if hi is None else hi)
    m = (y1 - y0) * 0.08 or 0.5
    y0, y1 = (y0 - m if y0 < 0 else 0, y1 + m if y1 > 0 else 0)
    if y1 - y0 < 1e-09:
        y1 = 1
    cl = lambda v: max(y0, min(y1, v))
    cv = [dict(c, pts=[(a, cl(b)) for a, b in c['pts']]) for c in cv]
    s = chart(cv, W=W, H=H, x=x, y=y, cap=cap, xt=list(xt), yt=list(yt), texts=texts, points=points, box=(min(0, x0), x1, y0, y1), noO=noO)
    kx, ky = (W / (x1 - min(0, x0)), H / (y1 - y0))
    for a, b in white:
        s['curves'].append({'pts': ring((a * kx, b * ky), 0.06, n=16), 'color': 'red'})
    return s
