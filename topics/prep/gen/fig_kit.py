# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import dataclasses
import functools
import math
import numpy as np

from .ex_fig import _fmt, _nice_ticks, _paths_box, place_labels
from .la_fig import Pic, fl, mat, ver


T = lambda s: f'\\text{{{s}}}'

def ring(c, r, a=0.0, b=360.0, n=60, ry=None):
    ry = r if ry is None else ry
    return [(c[0] + r * math.cos(math.radians(a + (b - a) * i / n)), c[1] + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]

class G(Pic):

    def __init__(self, axes=False, cap='', W=4.2, H=3.6, raw=False, **kw):
        super().__init__(axes, cap, W)
        self.H, self.raw, self.kw = (H, raw, kw)

    def text(self, p, lab, pos='above'):
        return super().text(p, lab, pos) if lab else self

    def off(self, s):
        return s if self.raw else super().off(s)

    def circ(self, c, r, a=0, b=360, **k):
        return self.line(*ring(c, r, a, b), **k)

    def area(self, *q, **k):
        return self.line(*q, q[0], fill=True, **k)

    def rect(self, x0, y0, x1, y1, **k):
        return self.line((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), **k)

    def cell(self, x, y, s, w=1.0, h=1.0, **k):
        k.setdefault('color', 'blue')
        self.rect(x, y, x + w, y + h, **k)
        return self.text((x + w / 2, y + h / 2), s, 'center') if s else self

    def dim(self, p, q, s, d=(0, 0), side=None):
        m = ((p[0] + q[0]) / 2 + d[0], (p[1] + q[1]) / 2 + d[1])
        return self.text(m, s, side or ver(d))

    def spec(self):
        s = dict(super().spec(), kind='pic', under=True, dot=0.055, **self.kw)
        if s['equal']:
            x0, x1, y0, y1 = _paths_box(s)
            k = min(self.W / (x1 - x0), self.H / (y1 - y0))
            s['scale'] = k
            if not self.raw:
                s = place_labels(s, k)
        return s

class S3:

    def __init__(self, az=35, el=20, **kw):
        self.M = mat(az, el)
        self.g = G(False, **kw)

    def __call__(self, q):
        return tuple(self.M @ fl(q))

    def line(self, *q, **k):
        self.g.line(*map(self, q), **k)
        return self

    def area(self, *q, **k):
        self.g.area(*map(self, q), **k)
        return self

    def dot(self, q, name='', pos='above right'):
        self.g.dot(self(q), name, pos)
        return self

    def text(self, q, s, pos='above'):
        self.g.text(self(q), s, pos)
        return self

    def vec(self, p, d, s='', at=1.0, side=None):
        self.g.vec(self(p), self.M @ fl(d), s, at, side)
        return self

    def axes(self, x, y, z, lo=0.0):
        for e, L, n in ((np.array([1.0, 0, 0]), x, 'x'), (np.array([0, 1.0, 0]), y, 'y'), (np.array([0, 0, 1.0]), z, 'z')):
            self.g.line(self(-lo * e), self(L * e))
            self.g.text(self(L * e), n, ver(self(e)))
        return self

    def arc(self, p, a, b, r, s='', n=16):
        a, b = (fl(a) / np.linalg.norm(fl(a)), fl(b) / np.linalg.norm(fl(b)))
        w = math.acos(max(-1, min(1, float(a @ b))))
        c = (b - math.cos(w) * a) / math.sin(w)
        q = lambda t: fl(p) + r * (math.cos(t) * a + math.sin(t) * c)
        self.line(*[q(w * i / n) for i in range(n + 1)])
        return self.text(fl(p) + (q(w / 2) - fl(p)) * 1.25, s, ver(self(q(w / 2) - fl(p)))) if s else self

    def corner(self, p, a, b, s):
        p, a, b = (fl(p), fl(a), fl(b))
        a, b = (a / np.linalg.norm(a) * s, b / np.linalg.norm(b) * s)
        return self.line(p + a, p + a + b, p + b)

    def spec(self):
        return self.g.spec()

def chart(cv, W=4.6, H=3.0, x='x', y='y', cap='', texts=(), points=(), hlines=(), xt=None, yt=None, box=None, arrows=(), noO=False, **_):
    xs = [0.0] + [q[0] for c in cv for q in c['pts']]
    ys = [0.0] + [q[1] for c in cv for q in c['pts']] + [h for h, _ in hlines]
    x0, x1, y0, y1 = box or (min(xs), max(xs), min(ys), max(ys))
    sx, sy = (W / (x1 - x0), H / (y1 - y0))
    P = lambda q: (float(q[0]) * sx, float(q[1]) * sy)
    out = [dict(c, pts=[P(q) for q in c['pts']]) for c in cv]
    tx = [(*P(q), *q[2:]) for q in texts]
    xt = [(t, _fmt(t)) for t in _nice_ticks(x0, x1) if t] if xt is None else xt
    yt = [(t, _fmt(t)) for t in _nice_ticks(y0, y1) if t] if yt is None else yt
    for t, s in xt:
        out.append({'pts': [(t * sx, -0.05), (t * sx, 0.05)], 'color': 'gray'})
        tx.append((t * sx, -0.03, s, 'below'))
    for t, s in yt:
        out.append({'pts': [(-0.05, t * sy), (0.05, t * sy)], 'color': 'gray'})
        tx.append((-0.03, t * sy, s, 'left'))
    for h, s in hlines:
        out.append({'pts': [(0, h * sy), (x1 * sx, h * sy)], 'color': 'gray', 'dash': True})
        tx.append((x1 * sx * 0.5, h * sy, s, 'above'))
    return {'kind': 'pic', 'curves': out, 'points': [(*P(q), *q[2:]) for q in points], 'arrows': [(*P(a), a[2] * sx, a[3] * sy, a[4]) for a in arrows], 'texts': tx, 'x': x, 'y': y, 'caption': cap, 'under': True, 'equal': True, 'scale': 1.0, 'ticks': False, 'W': W, 'dot': 0.055, 'noO': noO, 'ymin': y0 * sy, 'ymax': y1 * sy}

def row(*gs, cap='', per=None):
    return {'kind': 'panels', 'panels': [g if isinstance(g, dict) else g.spec() for g in gs], 'caption': cap, 'per': per or len(gs), 'wide': True}

def with_answer_fig(types, FIG):

    def wrap(t):
        f = FIG.get(t.key)
        if f is None:
            return t

        @functools.wraps(t.gen)
        def gen(rng):
            p = t.gen(rng)
            if p.answer_figure is None:
                s = f(p.meta)
                p.answer_figure = s if s is None or isinstance(s, dict) else s.spec()
            return p
        return dataclasses.replace(t, gen=gen)
    return [wrap(t) for t in types]
