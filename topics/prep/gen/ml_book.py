# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F

from .ex_core import Retry
from .lib_book import dfr


J = lambda s: f'\\text{{{s}}}'

def two(a, b):
    return f'(1)\\ {a},\\quad (2)\\ {b}'

def alt(a, b, wa, wb):
    return [(two(x, b), w) for x, w in wa] + [(two(a, y), w) for y, w in wb]

def co(k, s):
    k = F(k)
    return s if k == 1 else f'-{s}' if k == -1 else dfr(k) + s

def pn(x):
    return f'({dfr(x)})' if x < 0 else dfr(x)

def mat(m):
    return '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join((str(v) for v in r)) for r in m)) + ' \\end{pmatrix}'

def often(g, n=40):

    def h(rng):
        for _ in range(n):
            try:
                return g(rng)
            except Retry:
                pass
        raise Retry
    h.__doc__ = g.__doc__
    return h
