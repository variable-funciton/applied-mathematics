# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math
import numpy as np


def ln(*q, color='gray', dash=False, **k):
    return dict({'pts': [(float(x), float(y)) for x, y in q], 'color': color, 'dash': dash}, **k)

def ver(d):
    x, y = (float(d[0]), float(d[1]))
    v = 'above' if y > 0.35 * math.hypot(x, y) else 'below' if y < -0.35 * math.hypot(x, y) else ''
    h = 'right' if x > 0.35 * math.hypot(x, y) else 'left' if x < -0.35 * math.hypot(x, y) else ''
    return (v + ' ' + h).strip() or 'above right'

class Pic:

    def __init__(self, axes=True, cap='', W=4.2):
        self.axes, self.cap, self.W = (axes, cap, W)
        self.cv, self.pt, self.ar, self.tx = ([], [], [], [])

    def line(self, *q, **k):
        self.cv.append(ln(*q, **k))
        return self

    def off(self, s):
        return {'left': 'above left', 'right': 'above right', 'above': 'above right', 'below': 'below right'}.get(s, s) if self.axes else s

    def dot(self, p, name, pos='above right'):
        self.pt.append((float(p[0]), float(p[1]), name, self.off(pos)))
        return self

    def vec(self, p, d, lab='', at=1.0, side=None):
        p, d = (np.array(p, float), np.array(d, float))
        self.ar.append((*p, *d, ''))
        if lab:
            q = p + at * d
            self.tx.append((*q, lab, side or self.off(ver(d if at > 0.8 else (-d[1], d[0])))))
        return self

    def text(self, p, lab, pos='above'):
        self.tx.append((float(p[0]), float(p[1]), lab, pos))
        return self

    def corner(self, p, a, b, s):
        p, a, b = (np.array(p, float), np.array(a, float), np.array(b, float))
        a, b = (a / np.linalg.norm(a) * s, b / np.linalg.norm(b) * s)
        return self.line(p + a, p + a + b, p + b)

    def arc(self, p, a, b, r, lab='\\theta'):
        t0 = math.atan2(float(a[1]), float(a[0]))
        w = (math.atan2(float(b[1]), float(b[0])) - t0 + math.pi) % (2 * math.pi) - math.pi
        self.line(*[(p[0] + r * math.cos(t0 + w * i / 20), p[1] + r * math.sin(t0 + w * i / 20)) for i in range(21)])
        m = t0 + w / 2
        return self.text((p[0] + r * 1.1 * math.cos(m), p[1] + r * 1.1 * math.sin(m)), lab, ver((math.cos(m), math.sin(m))))

    def spec(self):
        s = {'kind': 'paths', 'curves': self.cv, 'points': self.pt, 'arrows': self.ar, 'texts': self.tx, 'axes': self.axes, 'ticks': self.axes, 'equal': True, 'int': True, 'W': self.W, 'caption': self.cap}
        if self.axes:
            return s
        X = [q for c in self.cv for q in c['pts']] + [q[:2] for q in self.pt + self.tx] + [(a[0] + a[2], a[1] + a[3]) for a in self.ar] + [a[:2] for a in self.ar]
        x0, y0 = (min((q[0] for q in X)), min((q[1] for q in X)))
        sh = lambda q: (q[0] - x0, q[1] - y0) + tuple(q[2:])
        s.update(curves=[dict(c, pts=[sh(q) for q in c['pts']]) for c in self.cv], points=[sh(q) for q in self.pt], arrows=[sh(q) for q in self.ar], texts=[sh(q) for q in self.tx])
        return s

def fl(v):
    return np.array([float(x) for x in v])

def mat(az, el):
    a, e = (math.radians(az), math.radians(el))
    return np.array([[-math.sin(a), math.cos(a), 0], [-math.sin(e) * math.cos(a), -math.sin(e) * math.sin(a), math.cos(e)]])
