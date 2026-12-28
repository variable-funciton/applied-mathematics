# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .lib_book import dfr
from .ml_book import co
from .vb_book import add


BR = '  \n'

def quad(a, b, c, v='x'):
    return add(co(a, f'{v}^{{2}}') if a else '0', co(b, v) if b else '0', dfr(c) if c else '0')

def rq(q):
    q = F(q)
    n, d = (math.isqrt(q.numerator), math.isqrt(q.denominator))
    if n * n == q.numerator and d * d == q.denominator:
        return dfr(F(n, d))
    m = q.numerator * q.denominator
    k = max((i for i in range(1, math.isqrt(m) + 1) if m % (i * i) == 0))
    c, r = (F(k, q.denominator), m // (k * k))
    s = ('' if c.numerator == 1 else str(c.numerator)) + f'\\sqrt{{{r}}}'
    return s if c.denominator == 1 else f'\\dfrac{{{s}}}{{{c.denominator}}}'
