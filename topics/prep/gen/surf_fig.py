# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import dataclasses
import functools
import math
import numpy as np
import re

from .fig_kit import G, S3, ring, row
from .lib_book import dfr


T = lambda s: f'\\text{{{s}}}'

_TOK = re.compile('\\\\(?:left|right|,|;|!|displaystyle|quad|qquad)(?![a-z])|\\s+|(\\\\[dt]?frac|\\\\[a-z]+|\\\\[{}]|\\d+(?:\\.\\d+)?|[A-Za-z]|[-+*/^{}()])')

_FN = {'\\sin': np.sin, '\\cos': np.cos, '\\log': np.log}

def fun(tex):
    tex = re.sub('\\\\(left|right)', '', tex)
    tk, i = ([], 0)
    while i < len(tex):
        m = _TOK.match(tex, i)
        if not m:
            raise ValueError(tex[i:])
        if m[1]:
            tk.append({'\\{': '(', '\\}': ')'}.get(m[1], m[1]))
        i = m.end()
    pos = [0]
    peek = lambda: tk[pos[0]] if pos[0] < len(tk) else None

    def pop(want=None):
        t = peek()
        if want and t != want:
            raise ValueError(f'{tex}: {t} {want}')
        pos[0] += 1
        return t

    def expr():
        s = -1 if peek() == '-' else 1
        if peek() in ('-', '+'):
            pop()
        a = [(s, term())]
        while peek() in ('+', '-'):
            s = 1 if pop() == '+' else -1
            a.append((s, term()))
        return lambda x, y: sum((s * f(x, y) for s, f in a))

    def term(stop=()):
        a = [power()]
        while peek() is not None and peek() not in ('+', '-', ')', '}') and (peek() not in stop) or peek() == '\\cdot':
            if peek() == '\\cdot':
                pop()
            a.append(power())
        return lambda x, y: math.prod((f(x, y) for f in a[1:]), start=a[0](x, y))

    def group():
        pop('{')
        f = expr()
        pop('}')
        return f

    def power():
        f = atom()
        if peek() == '^':
            pop()
            if peek() == '{':
                g = group()
            else:
                n = float(pop())
                g = lambda x, y: n
            return lambda x, y: f(x, y) ** g(x, y)
        return f

    def atom():
        t = pop()
        if t == '(':
            f = expr()
            pop(')')
            return f
        if t in ('\\dfrac', '\\frac', '\\tfrac'):
            a, b = (group(), group())
            return lambda x, y: a(x, y) / b(x, y)
        if t == '\\sqrt':
            a = group()
            return lambda x, y: np.sqrt(a(x, y))
        if t in _FN:
            a = atom() if peek() == '(' else term(stop=tuple(_FN))
            return lambda x, y: _FN[t](a(x, y))
        if t in ('x', 'y'):
            return (lambda x, y: x) if t == 'x' else lambda x, y: y
        if t in ('\\pi', 'e'):
            c = math.pi if t != 'e' else math.e
        else:
            c = float(t)
        return lambda x, y: c
    f = expr()
    if pos[0] != len(tk):
        raise ValueError(tex)
    return f

num = lambda t: float(fun(t)(0.0, 0.0))

disp = lambda t: re.findall('\\$\\$ (.*?) \\$\\$', t, re.S)

PT_ = re.compile('(\\\\left)?\\(((?:(?!\\\\right\\)|\\)|\\().)*?,\\\\ (?:(?!\\\\right\\)|\\)|\\().)*?)(?:\\\\right)?\\)')

def points(tex):
    return [tuple((z.strip() for z in m[2].split(',\\ '))) for m in PT_.finditer(tex) if m[2].count(',\\ ') == 1]

def part(ans, i):
    x = re.split('(?:,\\\\quad )?\\((\\d)\\)\\\\ ', ans)
    return dict(zip(map(int, x[1::2]), x[2::2])).get(i, ans)

def rect(x0, x1, y0, y1):
    return {'k': 'rect', 'v': (float(x0), float(x1), float(y0), float(y1)), 'map': lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v), 'in': lambda x, y: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1), 'edge': [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]], 'box': tuple(map(float, (x0, x1, y0, y1)))}

def tri(s):
    return {'k': 'tri', 'map': lambda u, v: (s * u, s * (1 - u) * v), 'in': lambda x, y: (x >= 0) & (y >= 0) & (x + y <= s), 'edge': [[(0, 0), (s, 0), (0, s), (0, 0)]], 'box': (0.0, float(s), 0.0, float(s))}

def disk(r1, r0=0.0, t1=2 * math.pi):
    e = [[(r * math.cos(t1 * i / 72), r * math.sin(t1 * i / 72)) for i in range(73)] for r in ((r1, r0) if r0 else (r1,))]
    if t1 < 6:
        a, b = (e[0], e[1] if r0 else [(0.0, 0.0)])
        e = [[*a, *b[::-1], a[0]]]
    lo = -r1 if t1 > 6 else 0.0
    return {'k': 'disk', 'map': lambda u, v: ((r0 + (r1 - r0) * u) * np.cos(t1 * v), (r0 + (r1 - r0) * u) * np.sin(t1 * v)), 'in': lambda x, y: (x * x + y * y <= r1 * r1 + 1e-09) & (x * x + y * y >= r0 * r0 - 1e-09) & ((t1 > 6) | (x >= -1e-09) & (y >= -1e-09)), 'edge': e, 'box': (lo, float(r1), lo, float(r1))}

@dataclasses.dataclass
class View:
    f: object
    D: dict
    pts: list = dataclasses.field(default_factory=list)
    ticks: list = dataclasses.field(default_factory=list)
    curve: list = None
    levels: list = dataclasses.field(default_factory=list)
    cap: str = ''
    edge: bool = False
    equal: bool = False
    contour: bool = True

    def mesh(self, n):
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1), indexing='ij')
        x, y = (np.broadcast_to(np.asarray(q, float), u.shape) for q in self.D['map'](u, v))
        return (x, y, np.broadcast_to(np.asarray(self.f(x, y), float), u.shape))

    def frame(self):
        x0, x1, y0, y1 = self.D['box']
        _, _, z = self.mesh(40)
        z0, z1 = (float(z.min()), float(z.max()))
        kx, ky = (2 / (x1 - x0), 2 / (y1 - y0))
        if self.equal:
            kx = ky = min(kx, ky)
        return (((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (kx, ky, 1.5 / max(z1 - z0, 1e-09)), (z0, z1))

    def heights(self, n=7):
        _, _, z = self.mesh(40)
        lo, hi = (float(z.min()), float(z.max()))
        out = sorted({round(v, 9) for v in self.levels if lo - 1e-09 <= v <= hi + 1e-09})
        gap = (hi - lo) / (n + 3)
        for q in np.quantile(z, np.linspace(0.04, 0.96, n)):
            if all((abs(q - v) > gap * 0.6 for v in out)):
                out.append(float(q))
        return sorted(out)

    def surface(self, W=5.0, H=4.2):
        c, k, (z0, _) = self.frame()
        nm = lambda x, y, z: np.stack([(x - c[0]) * k[0], (y - c[1]) * k[1], (z - c[2]) * k[2]], -1)
        x0, x1, y0, y1 = self.D['box']
        L = []
        s = np.linspace(0, 1, 37)
        a, b = (9, 9) if self.D['k'] != 'disk' else (6, 17 if self.D['box'][0] < 0 else 7)
        for i in np.linspace(0, 1, a):
            L.append((np.full_like(s, i), s if self.D['k'] != 'disk' else np.linspace(0, 1, 37)))
        for j in np.linspace(0, 1, b):
            L.append((s, np.full_like(s, j)))
        L = [tuple((np.broadcast_to(np.asarray(q, float), s.shape) for q in self.D['map'](u, v))) for u, v in L]
        base = (z0 - c[2]) * k[2] - 0.25
        P = [nm(x, y, np.broadcast_to(self.f(x, y), s.shape)) for x, y in L]
        ed = [nm(*(q := np.array(e, float).T), np.broadcast_to(self.f(*q), q[0].shape)) for e in [self._fine(e) for e in self.D['edge']]]
        Q = nm(*np.array([p[:2] for p in self.pts], float).reshape(-1, 2).T, np.array([self.f(float(p[0]), float(p[1])) for p in self.pts], float))
        best = None
        for az, el in ((-60, 30), (-35, 30), (-75, 34), (-120, 30), (-150, 32), (35, 30), (60, 30), (-60, 48), (-120, 48)):
            see = self._seen(Q, az, el, c, k) if len(Q) else np.array([True])
            v = int(see.sum()) + self._face(az, el, c, k) - 0.02 * (az != -60)
            if best is None or v > best[0]:
                best = (v, az, el)
        _, az, el = best
        r, w = (math.radians(az), math.radians(el))
        M = np.array([[-math.sin(r), math.cos(r), 0], [-math.sin(w) * math.cos(r), -math.sin(w) * math.sin(r), math.cos(w)]])
        pj = lambda q: [tuple(M @ np.asarray(v, float)) for v in q]
        g = G(False, W=W, H=H)
        low = lambda e: pj([((x - c[0]) * k[0], (y - c[1]) * k[1], base) for x, y in e])
        for e in self.D['edge']:
            g.line(*low(e), color='gray')
        g.text(low([((x0 + x1) / 2, y0 if math.sin(r) < 0 else y1)])[0], 'x', 'below')
        g.text(low([(x1 if math.cos(r) > 0 else x0, (y0 + y1) / 2)])[0], 'y', 'below right' if math.sin(r) < 0 else 'below left')
        N = [len(q) for q in P]
        A = self._seen(np.concatenate(P), az, el, c, k)
        i = 0
        for q, n in zip(P, N):
            self._runs(g, pj(q), A[i:i + n], color='gray')
            i += n
        if self.edge:
            for q in ed:
                self._runs(g, pj(q), self._seen(q, az, el, c, k), color='blue')
        if self.curve is not None:
            q = np.array(self.curve, float).T
            q = nm(*q, np.broadcast_to(self.f(*q), q[0].shape))
            self._runs(g, pj(q), self._seen(q, az, el, c, k), color='blue')
        for p, q in zip(self.pts, pj(Q)):
            g.dot(q, '').text(q, T(p[2]) if p[2] else '', 'above')
        return g

    @staticmethod
    def _fine(e, n=10):
        if len(e) > 20:
            return e
        return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in zip(e, e[1:]) for i in range(n)] + [e[-1]]

    @staticmethod
    def _runs(g, q, see, **o):
        r = []
        for p, s in zip([*q, None], [*see, False]):
            if s:
                r.append(p)
            else:
                if len(r) > 1:
                    g.line(*r, **o)
                r = []

    def _face(self, az, el, c, k):
        x, y, z = self.mesh(12)
        X = np.stack([(x - c[0]) * k[0], (y - c[1]) * k[1], (z - c[2]) * k[2]], -1)
        n = np.cross(X[1:, :-1] - X[:-1, :-1], X[:-1, 1:] - X[:-1, :-1]).reshape(-1, 3)
        w = np.linalg.norm(n, axis=1)
        r, e = (math.radians(az), math.radians(el))
        d = abs(n @ np.array([math.cos(e) * math.cos(r), math.cos(e) * math.sin(r), math.sin(e)]))
        return float((d[w > 1e-09] > 0.3 * w[w > 1e-09]).mean())

    def _seen(self, Q, az, el, c, k):
        r, w = (math.radians(az), math.radians(el))
        d = np.array([math.cos(w) * math.cos(r), math.cos(w) * math.sin(r), math.sin(w)])
        t = np.concatenate([np.linspace(0.05, 0.5, 16), np.linspace(0.56, 3, 34)])[None, :]
        X = Q[:, None, :] + t[..., None] * d
        x, y = (X[..., 0] / k[0] + c[0], X[..., 1] / k[1] + c[1])
        ins = self.D['in'](x, y)
        with np.errstate(all='ignore'):
            e = X[..., 2] - (np.broadcast_to(self.f(np.where(ins, x, c[0]), np.where(ins, y, c[1])), x.shape) - c[2]) * k[2]
        up, dn = ((ins & (e > 0.012)).any(1), (ins & (e < -0.012)).any(1))
        return ~(up & dn)

    def lines(self, h, n=80):
        x, y, z = self.mesh(n)
        z = z - h - 1e-07 * max(1, abs(h))
        seg = []
        c = [(0, 0), (1, 0), (1, 1), (0, 1)]
        s = z > 0
        mix = (s[:-1, :-1] != s[1:, :-1]) | (s[1:, :-1] != s[1:, 1:]) | (s[1:, 1:] != s[:-1, 1:])
        for i, j in zip(*np.nonzero(mix)):
            q = []
            for a, b in zip(c, c[1:] + c[:1]):
                p1, p2 = ((i + a[0], j + a[1]), (i + b[0], j + b[1]))
                if s[p1] != s[p2]:
                    key = tuple(sorted((p1, p2)))
                    w = z[key[0]] / (z[key[0]] - z[key[1]])
                    q.append((key, (x[key[0]] + w * (x[key[1]] - x[key[0]]), y[key[0]] + w * (y[key[1]] - y[key[0]]))))
            seg += [(q[m], q[m + 1]) for m in range(0, len(q) - 1, 2)]
        pos, nb = ({}, {})
        for a, b in seg:
            pos[a[0]], pos[b[0]] = (a[1], b[1])
            nb.setdefault(a[0], []).append(b[0])
            nb.setdefault(b[0], []).append(a[0])
        out, done = ([], set())
        for st in sorted(nb, key=lambda q: len(nb[q])):
            if st in done:
                continue
            r, q = ([st], st)
            done.add(st)
            while True:
                m = next((e for e in nb[q] if e not in done), None)
                if m is None:
                    break
                done.add(m)
                r.append(m)
                q = m
            if len(r) > 2 and r[0] in nb[r[-1]]:
                r.append(r[0])
            if len(r) > 1:
                p = [pos[e] for e in r]
                out.append(self._saddle(p, h, n))
        return out

    def _saddle(self, p, h, n):
        x0, x1, y0, y1 = self.D['box']
        d = lambda a, b: math.hypot((a[0] - b[0]) / (x1 - x0), (a[1] - b[1]) / (y1 - y0))
        for s in self.pts:
            if s[2] != '極値でない' or abs(float(self.f(float(s[0]), float(s[1]))) - h) > 1e-07:
                continue
            i = [j for j, q in enumerate(p) if d(q, s) < max(5 / n, 0.045)]
            if i and i[-1] - i[0] == len(i) - 1:
                p = [*p[:i[0]], (float(s[0]), float(s[1])), *p[i[-1] + 1:]]
        keep, a = ([p[0]], p[0])
        for b, c in zip(p[1:], p[2:]):
            u, v = (((b[0] - a[0]) / (x1 - x0), (b[1] - a[1]) / (y1 - y0)), ((c[0] - a[0]) / (x1 - x0), (c[1] - a[1]) / (y1 - y0)))
            if abs(u[0] * v[1] - u[1] * v[0]) > 0.0015 * math.hypot(*v) or any(((b[0], b[1]) == (float(s[0]), float(s[1])) for s in self.pts)):
                keep.append(b)
                a = b
        return [*keep, p[-1]]

    def contours(self, W=3.9, H=3.9):
        x0, x1, y0, y1 = self.D['box']
        kx, ky = (W / (x1 - x0), H / (y1 - y0))
        if self.equal:
            kx = ky = min(kx, ky)
        P = lambda q: (float(q[0]) * kx, float(q[1]) * ky)
        g = G(False, W=W + 0.1, H=H + 0.1)
        if x0 < 0 < x1:
            g.line(P((0, y0)), P((0, y1)))
        if y0 < 0 < y1:
            g.line(P((x0, 0)), P((x1, 0)))
        hs = self.heights()
        mid = (hs[0] + hs[-1]) / 2
        dash = lambda h: h < mid
        for h in hs:
            fine = any((q[2] == '極値でない' and abs(float(self.f(float(q[0]), float(q[1]))) - h) < 1e-07 for q in self.pts))
            for q in self.lines(h, 240 if fine else 80):
                g.line(*map(P, q), color='gray', dash=dash(h))
        g.rect(*P((x0, y0)), *P((x1, y1))) if not self.edge else None
        if self.edge:
            for e in self.D['edge']:
                g.line(*map(P, e), color='blue')
        if self.curve is not None:
            g.line(*map(P, self.curve), color='blue')
        for i, a, b, k_, pos in ((0, x0, x1, kx, 'below'), (1, y0, y1, ky, 'left')):
            used = []
            for t in dict.fromkeys((q[i] for q in self.ticks)):
                v = num(t)
                if a - 1e-09 <= v <= b + 1e-09 and all((abs(v - z) * k_ > 0.42 for z in used)):
                    used.append(v)
                    e = P((v, y0)) if i == 0 else P((x0, v))
                    d = (0, 0.08) if i == 0 else (0.08, 0)
                    g.line(e, (e[0] + d[0], e[1] + d[1])).text(e, t, pos)
        g.text(P((x1, y0)), 'x', 'right').text(P((x0, y1)), 'y', 'above')
        for p in self.pts:
            g.dot(P(p), '').text(P(p), T(p[2]) if p[2] else '', 'above right')
        return g

    def spec(self):
        s = [self.surface()] + ([self.contours()] if self.contour else [])
        cap = '1枚目は曲面，2枚目は等高線(高さが同じ点をつないだ線．破線は低いほう)．' if self.contour else ''
        return row(*s, cap=cap + self.cap)

    def sheet(self, n=36):
        r = lambda v, d=4: [round(float(q), d) + 0.0 for q in np.ravel(v)]
        x, y, z = self.mesh(n)
        g = lambda q: [[*r([a, b, self.f(float(a), float(b))])] for a, b in q]
        return {'n': n, 'x': r(x), 'y': r(y), 'z': r(z), 'box': list(self.D['box']), 'equal': self.equal, 'h': r(self.heights()), 'edge': [g(self._fine(e)) for e in self.D['edge']] if self.edge else [], 'curve': g(self.curve) if self.curve is not None else [], 'p': [[*r([a, b, self.f(float(a), float(b))]), s] for a, b, s in self.pts]}

def around(P, pad=0.55, mn=1.0):
    out = []
    for i in (0, 1):
        a, b = (min((p[i] for p in P)), max((p[i] for p in P)))
        w = max((b - a) * pad, mn)
        out += [a - w, b + w]
    return out

def frac_tex(v):
    return dfr(F(v).limit_denominator(60))

def stationary(f, B=8.0):
    s = np.linspace(-B, B, 17)
    x, y = (q.ravel() + 0.013 for q in np.meshgrid(s, s))
    h = 0.0001
    with np.errstate(all='ignore'):
        for _ in range(40):
            fx, fy = ((f(x + h, y) - f(x - h, y)) / 2 / h, (f(x, y + h) - f(x, y - h)) / 2 / h)
            a = (f(x + h, y) - 2 * f(x, y) + f(x - h, y)) / h / h
            c = (f(x, y + h) - 2 * f(x, y) + f(x, y - h)) / h / h
            b = (f(x + h, y + h) - f(x + h, y - h) - f(x - h, y + h) + f(x - h, y - h)) / 4 / h / h
            d = a * c - b * b
            x, y = (x - (c * fx - b * fy) / d, y - (a * fy - b * fx) / d)
        ok = np.isfinite(x) & np.isfinite(y) & (abs(x) < 3 * B) & (abs(y) < 3 * B)
        ok &= abs(fx) + abs(fy) < 0.0001
    return sorted({(round(float(p), 4) + 0.0, round(float(q), 4) + 0.0) for p, q in zip(x[ok], y[ok])})

def v_extreme(f, P, ans, D=None):
    kind = {}
    for m in re.finditer('((?:\\{?(?:\\\\left)?\\([^()]*?\\)\\}?(?:,\\\\ )?)+)\\\\ \\\\text\\{(で極大値|で極小値)', ans):
        for q in points(m[1]):
            kind[q] = m[2][1:3]
    V = [(num(a), num(b)) for a, b in P]
    nm = [kind.get(q, '極値でない') for q in P]
    lv = [float(f(*v)) for v, s in zip(V, nm) if s == '極値でない']
    if D is None:
        pad = 0.6
        while True:
            D = rect(*around(V, pad, 1.0 if len(V) > 1 else 1.2))
            z = [float(f(*v)) for v in V]
            w = View(f, D).frame()[2]
            if len(V) < 2 or max(z) - min(z) < 1e-09 or w[1] - w[0] < 3.2 * (max(z) - min(z)) or (pad < 0.3):
                break
            pad -= 0.08
    cap = '・'.join((k for k in ('極大', '極小') if k in nm))
    cap = cap and cap + 'の点のまわりでは，等高線が輪になる．'
    if '極値でない' in nm:
        cap += '「極値でない」点の近くには，その点より高いところと低いところの両方がある．'
    return View(f, D, [(*v, s) for v, s in zip(V, nm)], P, levels=lv, cap=cap)

def b_f2(p):
    f = fun(disp(p.statement)[0].split(' = ', 1)[1].split('\\qquad')[0])
    return v_extreme(f, points(part(p.exam_answer, 1)), p.exam_answer.split('\\quad (2)')[-1])

def b_trigext(p):
    d = disp(p.statement)[0]
    f, dom = d.split(' = ', 1)[1].split('\\qquad ', 1)
    P = points(part(p.exam_answer, 1))
    f = fun(f)
    V = [(num(a), num(b)) for a, b in P]
    R = {}
    for a, v, b in re.findall('(?:^|\\(|,\\\\ )([^<,()]*?) < ([xy]) < ([^<,()]*?)(?=\\\\right|\\)|,|$)', dom):
        R[v] = (num(a), num(b))
    y = R.get('y') or tuple(around(V, 0.5, 1.5)[2:])
    return v_extreme(f, P, part(p.exam_answer, 3), rect(*R['x'], *y))

def best(f, q):
    t = np.linspace(0, 1, 1441)[:-1]
    x, y = q(t)
    z = f(x, y)
    out = []
    for s, nm in ((1, '最大'), (-1, '最小')):
        w = s * z
        for i in np.nonzero((w >= np.roll(w, 1)) & (w > np.roll(w, -1)))[0]:
            a, b, c = (w[i - 1], w[i], w[(i + 1) % len(w)])
            u = t[i] + (a - c) / (a - 2 * b + c) / 2 * (t[1] - t[0]) if a - 2 * b + c else t[i]
            X = tuple((float(v) for v in q(u)))
            out.append((s * float(f(*X)), *X, nm))
    m = {nm: max((v[0] for v in out if v[3] == nm)) for nm in ('最大', '最小')}
    e = 1e-05 * (m['最大'] + m['最小'])
    return [v[1:] for v in out if abs(v[0] - m[v[3]]) < e]

def b_cond(p):
    st = p.statement
    g, c = re.search('条件 \\$(.*?) = (.*?)\\$', st).groups()
    f = fun(re.search('関数 \\$f\\(x,\\\\ y\\) = (.*?)\\$' if '関数' in st else 'のもとで，\\$(.*?)\\$', st)[1])
    g, c = (fun(g), num(c))
    cap = '太い線は，条件をみたす点の集まりである．その上の点だけで，高さをくらべる．最大・最小になる点では，太い線と等高線が接している．'
    if abs(g(2.0, 0.0) - 2 * g(1.0, 0.0)) < 1e-09 and abs(g(0.0, 2.0) - 2 * g(0.0, 1.0)) < 1e-09:
        a, b = (g(1.0, 0.0), g(0.0, 1.0))
        n = a * a + b * b
        P = (a * c / n, b * c / n)
        w = max(1.5, 1.2 * math.hypot(*P))
        s = np.linspace(-1, 1, 81) * w * 1.5
        C = [(P[0] - b * t / math.sqrt(n), P[1] + a * t / math.sqrt(n)) for t in s]
        D = rect(P[0] - w, P[0] + w, P[1] - w, P[1] + w)
        C = [q for q in C if D['in'](*q)]
        return View(f, D, [(*P, '最小')], points(p.exam_answer)[:1], C, [float(f(*P))], cap.replace('最大・最小', '最小'), equal=True)
    q = lambda t: (lambda r: (r * np.cos(2 * math.pi * t), r * np.sin(2 * math.pi * t)))(np.sqrt(c / g(np.cos(2 * math.pi * t), np.sin(2 * math.pi * t))))
    C = [tuple((float(v) for v in q(t))) for t in np.linspace(0, 1, 97)]
    B = [max((abs(v[i]) for v in C)) * 1.18 for i in (0, 1)]
    M = best(f, q)
    tk = [tuple((x.replace('\\pm', '').replace('\\mp', '').strip() for x in v)) for v in points(p.exam_answer)]
    tk = [(s + a.lstrip('-') if a.startswith('-') else s + a, s2 + b.lstrip('-')) for a, b in tk for s in ('', '-') for s2 in ('', '-')]
    return View(f, rect(-B[0], B[0], -B[1], B[1]), M, tk, C, [float(f(*M[0][:2])), float(f(*next((v for v in M if v[2] == '最小'))[:2]))], cap, equal=max(B) < 2.2 * min(B))

def b_disk(p):
    R2, f = re.search('x\\^\\{2\\} \\+ y\\^\\{2\\} \\\\leqq (\\d+)\\$ における関数 \\$f\\(x, y\\) = (.*?)\\$', p.statement).groups()
    r, f = (math.sqrt(int(R2)), fun(f))
    q = lambda t: (r * np.cos(2 * math.pi * t), r * np.sin(2 * math.pi * t))
    return closed(f, disk(r), [v for v in stationary(f) if v[0] ** 2 + v[1] ** 2 < r * r - 1e-09], [v[:2] for v in best(f, q)], [(str(int(s * r)), str(int(u * r))) for s, u in ((1, 1), (-1, -1), (0, 0))] if r == int(r) else [('0', '0')])

def closed(f, D, ins, bd, ticks):
    z = [(float(f(*map(float, v))), *map(float, v)) for v in [*ins, *bd]]
    hi, lo = (max(z)[0], min(z)[0])
    e = 1e-06 * max(1, hi - lo)
    pts = {}
    for h, x, y in z:
        pts[round(x, 5), round(y, 5)] = (x, y, '最大' if hi - h < e else '最小' if h - lo < e else '')
    return View(f, D, list(pts.values()), ticks, levels=[hi, lo], cap='太い線は $D$ の境界，黒い点は最大・最小になる候補の点である．', edge=True, equal=D['k'] == 'disk')

def b_sqmax(p):
    f = fun(re.search('\\$f\\(x,\\\\ y\\) = (.*?)\\$', p.statement)[1])
    m, sh = (p.meta, p.meta['sh'])
    if sh[0] == 'tri':
        D, V = (tri(sh[1]), [(0, 0), (sh[1], 0), (0, sh[1])])
    else:
        D, V = (rect(*sh[1:]), [(x, y) for x in sh[1:3] for y in sh[3:5]])
    return closed(f, D, m['in'], [*m['edge'], *V], [(str(a), str(b)) for a, b in V] + [(frac_tex(a), frac_tex(b)) for a, b in m['in']])

def b_improp(p):
    k, st = (p.meta['kind'], p.statement)
    s = re.search('\\\\iint_\\{D_\\{(?:R|\\\\varepsilon)\\}\\} (.*?)\\\\,dx\\\\,dy', st)[1]
    f = fun(s)
    g = G(True, W=3.6, H=3.2, raw=True)
    if k == 'sep':
        D = rect(0, (w := (2.3 / math.sqrt(min(p.meta['v'][:2])))), 0, w)
        g.area((0, 0), (2, 0), (2, 2), (0, 2), color='blue').text((1, 1), 'D_{R}', 'center').text((2, 0), 'R', 'below').text((0, 2), 'R', 'left')
        g.vec((2, 1), (0.7, 0)).vec((1, 2), (0, 0.7))
        cap = '1枚目は $D_{R}$．$R \\to \\infty$ とすると，$x \\geqq 0$，$y \\geqq 0$ の範囲全体に広がる．2枚目は，積分する関数の曲面．原点からはなれると $0$ に近づく．'
    elif k == 'log':
        q = 'x \\geqq 0' in st
        a = math.sqrt(int(re.search('y\\^\\{2\\} \\\\leqq (\\d+)', st)[1]))
        t1 = math.pi / 2 if q else 2 * math.pi
        D = disk(a, 0.12 * a, t1)
        for e in D['edge'][:1]:
            g.line(*[(2 * x / a, 2 * y / a) for x, y in e], color='blue', fill=q or None)
        if not q:
            o, i = (ring((0, 0), r) for r in (2, 0.24))
            g.cv.clear()
            g.area(*o, *i[::-1], color='gray').circ((0, 0), 2, color='blue').circ((0, 0), 0.24, color='blue')
        g.text((2, 0), dfr(F(int(a))), 'below right').text((0.24, 0), '\\varepsilon', 'below right').text((1.0, 0.8), 'D_{\\varepsilon}', 'center')
        cap = '1枚目は $D_{\\varepsilon}$．$\\varepsilon \\to +0$ とすると，原点のまわりの穴が小さくなる．2枚目は，積分する関数の曲面．原点に近づくと，高さは $-\\infty$ に向かう．'
    else:
        q = k == 'gauss'
        c = p.meta['v'][0]
        D = disk(2.2 / math.sqrt(c) if q else 3 * math.sqrt(c), 0.0, math.pi / 2 if q else 2 * math.pi)
        if q:
            g.area((0, 0), *ring((0, 0), 2, 0, 90, 24), color='blue').vec((1.414, 1.414), (0.5, 0.5))
        else:
            g.circ((0, 0), 2, color='blue', fill=True).vec((1.414, 1.414), (0.5, 0.5)).vec((-1.414, -1.414), (-0.5, -0.5))
        g.text((0.8, 0.7), 'D_{R}', 'center').text((2, 0), 'R', 'below right')
        cap = '1枚目は $D_{R}$．$R \\to \\infty$ とすると，' + ('$x \\geqq 0$，$y \\geqq 0$ の範囲' if q else '平面') + '全体に広がる．2枚目は，' + ('' if q else '(1) の') + '積分する関数の曲面．原点からはなれると $0$ に近づく．'
    v = View(f, D, contour=False, edge=True, equal=True)
    v.left = dict(g.spec(), ticks=False)
    v.cap = cap
    return v

def chg(p):
    d = disp(p.statement)
    uv = next((q for q in d if q.startswith('u =')))
    us, vs = (q.split(' = ')[1] for q in uv.split(',\\qquad '))
    m = re.search('\\\\middle\\|\\\\ (.*?) \\\\leqq (.*?) \\\\leqq (.*?),\\\\ (.*?) \\\\leqq (.*?) \\\\leqq (.*?)\\\\right', d[0]).groups()
    co = lambda s: int(re.match('-?\\d+', s)[0]) if re.match('-?\\d+', s) else 1
    u0, u1, v0, v1 = (co(m[0]), co(m[2]), co(m[3]), co(m[5]))
    if us.startswith('x^{2} - y'):
        side = ('above left', 'below right', 'below left', 'above right')
        inv = lambda u, v: (lambda X: (X, v / X))(math.sqrt((u + math.sqrt(u * u + 4 * v * v)) / 2))
        nm = [f'x^{{2}} - y^{{2}} = {u0}', f'x^{{2}} - y^{{2}} = {u1}', f'xy = {v0}', f'xy = {v1}']
    else:
        side = ('below left', 'above right', 'below right', 'above left')
        w = 2 if 'x^{2}' in vs else 1
        inv = lambda u, v: (lambda X: (X, u / X))((u / v) ** (1 / (w + 1)))
        t = 'x^{2}' if w == 2 else 'x'
        nm = [f'xy = {u0}', f'xy = {u1}', f"y = {('' if v0 == 1 else v0)}{t}", f"y = {('' if v1 == 1 else v1)}{t}"]
    return ((u0, u1, v0, v1), inv, side, nm, m)

def b_chg(p):
    (u0, u1, v0, v1), inv, side, nm, _ = chg(p)
    s = np.linspace(0, 1, 25)
    A = [inv(u0 + (u1 - u0) * t, v0) for t in s] + [inv(u1, v0 + (v1 - v0) * t) for t in s] + [inv(u1 + (u0 - u1) * t, v1) for t in s] + [inv(u0, v1 + (v0 - v1) * t) for t in s]
    x0, x1, y0, y1 = around(A, 0.35, 0)
    x0, y0 = (max(x0, 0), max(y0, 0))
    kx, ky = (3.6 / (x1 - x0), 3.6 / (y1 - y0))
    P = lambda q: (min(max((q[0] - x0) * kx, 0), 3.6), min(max((q[1] - y0) * ky, 0), 3.6))
    g = G(False, W=4.4, H=4.4, raw=True)
    g.rect(0, 0, 3.6, 3.6)
    s = np.linspace(0, 1, 121)
    U, V = (0.02 + (3 * u1 - 0.02) * s, 0.02 + (3 * v1 - 0.02) * s)
    for q in ([inv(u0, v) for v in V], [inv(u1, v) for v in V], [inv(u, v0) for u in U], [inv(u, v1) for u in U]):
        g.line(*[P(z) for z in q if x0 <= z[0] <= x1 and y0 <= z[1] <= y1], color='gray')
    g.area(*map(P, A), color='blue').text(P(inv((u0 + u1) / 2, (v0 + v1) / 2)), 'D', 'center').text((3.6, 0), 'x', 'right').text((0, 3.6), 'y', 'above')
    for i, (lab, side) in enumerate(zip(nm, side)):
        g.text(P(inv((u0, u1)[i], (v0 + v1) / 2) if i < 2 else inv((u0 + u1) / 2, (v0, v1)[i - 2])), lab, side)
    kk = 2.6 / max(u1, v1)
    h = G(True, W=4, H=4, raw=True)
    h.rect(u0 * kk, v0 * kk, u1 * kk, v1 * kk, color='blue', fill=True)
    for a_, b_, z, pos in ((u0, 0, u0, 'below'), (u1, 0, u1, 'below'), (0, v0, v0, 'left'), (0, v1, v1, 'left')):
        h.text((a_ * kk, b_ * kk), str(z), pos)
    for z in (u0, u1):
        h.line((z * kk, 0), (z * kk, v0 * kk), dash=True)
    for z in (v0, v1):
        h.line((0, z * kk), (u0 * kk, z * kk), dash=True)
    h = dict(h.spec(), ticks=False, x='u', y='v')
    return row(g.spec(), h, cap='1枚目は $xy$ 平面の領域 $D$ のまわりを大きくかいた図．曲がった境界の $D$ が，$u$，$v$ を使うと，2枚目の長方形になる．')

def b_ordint(p):
    st = p.statement
    lo, hi = map(int, re.search('\\\\displaystyle \\\\int_\\{(\\d)\\}\\^\\{(\\d)\\} .*?\\\\,dy\\$', st).groups())
    inf = '\\int_{0}^{\\infty}' in disp(st)[0]
    k = 2.4 / hi
    a, b, X = (lo * k, hi * k, 3.4 if inf else 2.4)
    out = []
    for i in (0, 1):
        g = G(True, W=4, H=3.4, raw=True)
        g.area((0, a), (X, a), (X, b), (0, b), color='gray').line((0, a), (X, a), color='blue').line((0, b), (X, b), color='blue')
        if not inf:
            g.line((X, a), (X, b), color='blue').text((X, 0), '1', 'below')
        g.vec((X * 0.5, a), (0, b - a)) if i == 0 else g.vec((0, (a + b) / 2), (X, 0))
        g.text((0, b), str(hi), 'left')
        if lo:
            g.text((0, a), str(lo), 'left')
        out.append(dict(g.spec(), ticks=False))
    return row(*out, cap='同じ範囲を，1枚目は先に $y$ の向きに，2枚目は先に $x$ の向きに積分する．' + ('範囲は右に限りなくのびている．' if inf else ''))

def _s(**k):
    s = S3(35, 18, W=4.4, H=3.8, **k)
    r = s.M[0] / np.linalg.norm(s.M[0])
    return (s, r)

def _circ(s, r, z, a=0.0, b=360.0, **k):
    q = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z) for t in np.linspace(a, b, 61)]
    if k.pop('hide', False):
        f = math.radians(35)
        front = [p for p in q if p[0] * math.cos(f) + p[1] * math.sin(f) >= -1e-09]
        back = [p for p in q if p[0] * math.cos(f) + p[1] * math.sin(f) <= 1e-09]
        key = lambda p: (math.atan2(p[1], p[0]) - f + math.pi) % (2 * math.pi)
        s.line(*sorted(front, key=key), **k)
        s.line(*sorted(back, key=lambda p: (math.atan2(p[1], p[0]) - f) % (2 * math.pi)), color='gray', dash=True)
        return
    s.line(*q, **k)

def b_solid(p):
    m = p.meta
    k, a = (m['kind'], float(m['a']))
    if k == 'simplex':
        s, _ = _s()
        A, B, C, O = ((a, 0, 0), (0, a, 0), (0, 0, a), (0, 0, 0))
        s.axes(1.35 * a, 1.35 * a, 1.3 * a).line(A, B, C, A, color='blue')
        for q in (A, B, C):
            s.line(O, q)
        t = dfr(F(m['a']))
        s.text(A, t, 'below').text(B, t, 'below').text(C, t, 'left').text((0, a * 0.5, a * 0.5), f'x + y + z = {t}', 'above right')
        s.g.cap = '$V$ は，3つの座標平面と平面で囲まれた三角錐である．'
        return s
    if k == 'box':
        s, _ = _s()
        b, c = (float(m['b']), float(m['c']))
        q = lambda i, j, l: (a * i, b * j, c * l)
        s.axes(a * 1.25 + 0.3, b * 1.25 + 0.3, c * 1.2 + 0.3)
        s.line(q(1, 0, 0), q(1, 1, 0), q(0, 1, 0), q(0, 1, 1), q(0, 0, 1), q(1, 0, 1), q(1, 0, 0), color='blue').line(q(1, 0, 1), q(1, 1, 1), q(0, 1, 1), color='blue').line(q(1, 1, 0), q(1, 1, 1), color='blue')
        s.text(q(1, 0, 0), dfr(F(m['a'])), 'below').text(q(0, 1, 0), dfr(F(m['b'])), 'below').text(q(0, 0, 1), dfr(F(m['c'])), 'left')
        s.g.cap = '$V$ は直方体である．'
        return s
    if k.startswith('ball') or k in ('cone_ball', 'viviani'):
        s, r = _s()
        half = k == 'ball' and '半球' in p.statement
        e = np.cross(r, _view(s))
        s.axes(1.45 * a, 1.45 * a, 1.35 * a)
        t0, t1 = (0, 180) if half else (0, 360)
        out = [a * (math.cos(math.radians(t)) * r + math.sin(math.radians(t)) * e * (1 if e[2] > 0 else -1)) for t in np.linspace(t0, t1, 73)]
        out = [q for q in out if not half or q[2] >= -1e-09]
        s.line(*out, color='gray' if k in ('cone_ball', 'viviani') else 'blue')
        t = dfr(F(m['a']))
        if k == 'viviani':
            _circ(s, a, 0, hide=True, color='gray')
            v = [(a * math.cos(w) ** 2, a * math.cos(w) * math.sin(w), abs(a * math.sin(w))) for w in np.linspace(-math.pi / 2, math.pi / 2, 73)]
            s.line(*v, color='blue').line(*[(x, y, -z) for x, y, z in v], color='blue', dash=True).line(*[(x, y, 0) for x, y, _ in v], color='blue')
            s.text((a, 0, 0), t, 'below')
            s.g.cap = '円柱と球面の交わりの曲線と，$xy$ 平面での円柱の切り口．体積は，切り口の円の上で，球面の高さを積分して2倍する．'
        elif k == 'cone_ball':
            h = a / math.sqrt(2)
            _circ(s, h, h, color='blue')
            s.line((0, 0, 0), tuple(h * r + [0, 0, h]), color='blue').line((0, 0, 0), tuple(-h * r + [0, 0, h]), color='blue')
            s.line(*[a * (math.sin(w) * r + math.cos(w) * np.array([0, 0, 1.0])) for w in np.linspace(-math.pi / 4, math.pi / 4, 25)], color='blue')
            s.text((0, 0, a), t, 'above right')
            s.arc((0, 0, 0), (0, 0, 1), tuple(r + [0, 0, 1]), a * 0.4, '\\dfrac{\\pi}{4}')
            s.g.cap = '太い線が，求める立体(円錐の内部で，球面より下の部分)である．球座標では $0 \\leqq \\theta \\leqq \\dfrac{\\pi}{4}$ になる．'
        else:
            _circ(s, a, 0, hide=True, color='blue')
            s.text((a, 0, 0), t, 'below')
            if half:
                g = 3 * a / 8
                s.dot((0, 0, g), 'G', 'right')
                s.g.cap = '半球と重心 G．重心は，対称性から $z$ 軸の上にあり，底面に近い側にある．'
            else:
                s.g.cap = '$V$ は球の内部である．球座標では，原点からの距離が $0$ から $' + t + '$ までになる．'
        return s
    s, r = _s()
    if k == 'two_cyl':
        w = np.linspace(0, 2 * math.pi, 73)
        s.axes(1.6 * a, 1.6 * a, 1.5 * a)
        for sg in (1, -1):
            s.line(*[(a * math.cos(t), a * math.sin(t), sg * a * abs(math.sin(t))) for t in w], color='blue', dash=sg < 0)
        for t in (-0.6, 0, 0.6):
            q = a * math.sqrt(1 - t * t)
            s.line((a * t, q, q), (a * t, q, -q), (a * t, -q, -q), (a * t, -q, q), (a * t, q, q), color='gray')
        s.text((a, 0, 0), dfr(F(m['a'])), 'below')
        s.g.cap = '2つの円柱の側面の交わりの曲線(太い線)．$x$ 軸に垂直な平面で切った切り口は，正方形になる．'
        return s
    if k.startswith('cyl'):
        h = float(m['h'])
        s.axes(1.6 * a, 1.6 * a, 1.2 * h + 0.3)
        _circ(s, a, h, color='blue')
        _circ(s, a, 0, hide=True, color='blue')
        for q in (r, -r):
            s.line(tuple(a * q), tuple(a * q + [0, 0, h]), color='blue')
        s.text((a, 0, 0), dfr(F(m['a'])), 'below').text((0, 0, h), dfr(F(m['h'])), 'above left')
        s.g.cap = '$V$ は円柱である．円柱座標では $0 \\leqq r \\leqq ' + dfr(F(m['a'])) + '$，$0 \\leqq z \\leqq ' + dfr(F(m['h'])) + '$ になる．'
        return s
    if k == 'parab':
        h = float(m['h'])
        R = math.sqrt(h)
        zk = 2.6 * R / h if h > 4 else 1.0
        s.axes(1.5 * R, 1.5 * R, 1.25 * h * zk)
        _circ(s, R, h * zk, color='blue')
        s.line(*[tuple(R * t * r + [0, 0, h * t * t * zk]) for t in np.linspace(-1, 1, 41)], color='blue')
        s.text((0, 0, h * zk), dfr(F(m['h'])), 'above left')
        s.g.cap = '$V$ は，曲面 $z = x^{2} + y^{2}$ と平面 $z = ' + dfr(F(m['h'])) + '$ で囲まれた立体である．$xy$ 平面への影は，半径 $' + _rt(m['h']) + '$ の円板になる．'
        return s
    c, h = (float(m['p']), float(m['b']))
    R = math.sqrt(h / 2 / c)
    zk = min(1.0, 2.6 * R / h)
    s.axes(1.6 * R, 1.6 * R, 1.2 * h * zk)
    _circ(s, R, h / 2 * zk, hide=True, color='blue')
    for fz in (lambda t: c * R * R * t * t, lambda t: h - c * R * R * t * t):
        s.line(*[tuple(R * t * r + [0, 0, fz(t) * zk]) for t in np.linspace(-1, 1, 41)], color='blue')
    _circ(s, R, 0, color='gray', hide=True)
    s.text((0, 0, h * zk), dfr(F(m['b'])), 'above left')
    s.g.cap = '2つの曲面で囲まれた立体と，$xy$ 平面への影．2つの曲面の交わりは，高さ $' + dfr(F(m['b']) / 2) + '$ のところの円である．'
    return s

def _view(s):
    a, b = (s.M[0], s.M[1])
    return np.cross(a, b)

def _rt(n):
    n = F(n)
    q = math.isqrt(int(n)) if n.denominator == 1 else 0
    return str(q) if q * q == n else f'\\sqrt{{{dfr(n)}}}'

GRAPH = {'cu_ext3': b_f2, 'hn_degen': b_f2, 'cu_trigext': b_trigext, 'cu_lag': b_cond, 'tr_maxmin_disk': b_disk, 'cu_sqmax': b_sqmax, 'cu_improp': b_improp, 'hn_chg': b_chg, 'cu_ordint': b_ordint, 'tr_triple': b_solid, 'tr_cyl_sph': b_solid, 'tr_volume': b_solid}

SURF = {'cu_ext3', 'hn_degen', 'cu_trigext', 'cu_lag', 'tr_maxmin_disk', 'cu_sqmax', 'cu_improp'}

def figure(key, p, graph=None):
    v = (graph or GRAPH)[key](p)
    if v is None or isinstance(v, dict):
        return v
    if isinstance(v, View):
        if v.contour:
            return v.spec()
        return row(v.left, v.surface(W=4.6, H=3.8), cap=v.cap)
    cap, v.g.cap = (v.g.cap, '')
    return dict(row(v, cap=cap))

def sheet(key, p, graph=None):
    if key not in (graph or SURF):
        return None
    v = (graph or GRAPH)[key](p)
    if not v:
        return None
    d = v.sheet()
    if key in CUT:
        d.update(poly=poly(v.f), dirs=directions(p) if key == 'hn_degen' else [])
    return (d, v.cap if v.contour else '積分する関数の曲面')

CUT = {'cu_ext3', 'hn_degen'}

def poly(f, n=4):
    e = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]
    X = [(x, y) for x in range(-3, 4) for y in range(-3, 4)]
    c = np.linalg.lstsq(np.array([[float(x) ** i * float(y) ** j for i, j in e] for x, y in X]), np.array([float(f(float(x), float(y))) for x, y in X]), rcond=None)[0]
    return [[round(float(v), 6) + 0.0, i, j] for v, (i, j) in zip(c, e) if abs(v) > 1e-07]

def directions(p):
    t, out = (''.join(p.solution).split('(2)')[-1], [])
    if p.meta.get('kind') == 'peano':
        m = re.search('の間にある放物線 \\$y = (.*?)\\$', t)[1]
        c = float(fun(m)(1.0, 0.0))
        out = [{'s': '<i>y</i> 軸', 'a': math.pi / 2}, {'s': '<i>x</i> 軸', 'a': 0.0} if c == 0 else {'s': f'放物線 {_html(m)}', 'q': c}]
    elif p.meta.get('kind') == 'quart':
        for m, s in (('直線 \\$y = (-?)x\\$', None), ('\\$x\\$ 軸', ('<i>x</i> 軸', 0.0)), ('\\$y\\$ 軸', ('<i>y</i> 軸', math.pi / 2))):
            if (q := re.search(m, t)):
                out.append({'s': s[0], 'a': s[1]} if s else {'s': f"直線 <i>y</i> = {q[1].replace('-', '−')}<i>x</i>", 'a': math.pi * (0.75 if q[1] else 0.25)})
    elif 'kind' in p.meta and 'z_{x} = 0$ より $x = ' in ''.join(p.solution):
        m = re.search('z_\\{x\\} = 0\\$ より \\$x = (.*?)\\$', ''.join(p.solution))[1]
        k = float(fun(m)(0.0, 1.0))
        out = [{'s': '直線 <i>x</i> = ' + _html(m, ''), 'a': math.atan2(1, k)}]
    return out

def _html(t, head='<i>y</i> = '):
    t = re.sub('\\\\[dt]?frac\\{(\\d+)\\}\\{(\\d+)\\}', '(\\1/\\2)', t)
    return head + re.sub('([xy])', '<i>\\1</i>', t.replace('^{2}', '²')).replace('-', '−')

def before(key, p):
    return dict(sheet(key, p)[0], hide=True) if key in CUT else None

def tall(key, phone=False):
    return ((1320, 1930) if key in CUT else (1090, 1270))[phone]

def with_graph(types, graph=GRAPH, surf=SURF):

    def wrap(t):
        if t.key not in graph:
            return t

        @functools.wraps(t.gen)
        def gen(rng):
            p = t.gen(rng)
            if p.answer_figure is None or t.key in surf:
                p.answer_figure = figure(t.key, p, graph)
            return p
        return dataclasses.replace(t, gen=gen)
    return [wrap(t) for t in types]
