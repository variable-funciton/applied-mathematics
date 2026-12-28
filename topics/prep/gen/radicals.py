# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math


def squarefree(n):
    n = int(n)
    k, m, d = (1, n, 2)
    while d * d <= m:
        while m % (d * d) == 0:
            m //= d * d
            k *= d
        d += 1
    return (k, m)

def _primes(n):
    out, d = (set(), 2)
    while d * d <= n:
        while n % d == 0:
            out.add(d)
            n //= d
        d += 1
    if n > 1:
        out.add(n)
    return out

class Rad:
    __slots__ = ('t',)

    def __init__(self, terms=None):
        t = {}
        if terms is None:
            terms = {}
        elif not isinstance(terms, dict):
            terms = {1: F(terms)}
        for n, q in terms.items():
            q = F(q)
            if q == 0:
                continue
            k, m = squarefree(n)
            t[m] = t.get(m, F(0)) + q * k
            if t[m] == 0:
                del t[m]
        self.t = t

    @staticmethod
    def sqrt(x):
        x = F(x)
        if x < 0:
            raise ValueError('負の数の平方根')
        if x == 0:
            return Rad()
        return Rad({x.numerator * x.denominator: F(1, x.denominator)})

    def __add__(self, o):
        o = R(o)
        t = dict(self.t)
        for n, q in o.t.items():
            t[n] = t.get(n, F(0)) + q
        return Rad(t)
    __radd__ = __add__

    def __neg__(self):
        return Rad({n: -q for n, q in self.t.items()})

    def __sub__(self, o):
        return self + -R(o)

    def __rsub__(self, o):
        return R(o) - self

    def __mul__(self, o):
        o = R(o)
        t = {}
        for n1, q1 in self.t.items():
            for n2, q2 in o.t.items():
                g = math.gcd(n1, n2)
                n = n1 // g * (n2 // g)
                t[n] = t.get(n, F(0)) + q1 * q2 * g
        return Rad(t)
    __rmul__ = __mul__

    def conj(self, p):
        return Rad({n: -q if n % p == 0 else q for n, q in self.t.items()})

    def inverse(self):
        if not self.t:
            raise ZeroDivisionError('0 で割った')
        num, den = (R(1), self)
        primes = set()
        for n in self.t:
            primes |= _primes(n)
        for p in sorted(primes):
            c = den.conj(p)
            num, den = (num * c, den * c)
        assert set(den.t) <= {1}, den.t
        return num * R(1 / den.t[1])

    def __truediv__(self, o):
        return self * R(o).inverse()

    def __rtruediv__(self, o):
        return R(o) * self.inverse()

    def __pow__(self, k):
        out = R(1)
        for _ in range(int(k)):
            out = out * self
        return out

    def __abs__(self):
        return -self if float(self) < 0 else self

    def __float__(self):
        return float(sum((float(q) * math.sqrt(n) for n, q in self.t.items())))

    def __eq__(self, o):
        try:
            o = R(o)
        except (TypeError, ValueError):
            return NotImplemented
        return self.t == o.t

    def __hash__(self):
        return hash(tuple(sorted(self.t.items())))

    def __lt__(self, o):
        return float(self) < float(R(o))

    def __gt__(self, o):
        return float(self) > float(R(o))

    def __le__(self, o):
        return self == o or self < o

    def __ge__(self, o):
        return self == o or self > o

    def __repr__(self):
        return f'Rad({self.tex()})'

    def is_zero(self):
        return not self.t

    def is_rational(self):
        return set(self.t) <= {1}

    def rational(self):
        return self.t.get(1, F(0)) if self.is_rational() else None

    def is_int(self):
        r = self.rational()
        return r is not None and r.denominator == 1

    def single(self):
        return len(self.t) <= 1

    def tex(self, paren=False):
        if not self.t:
            return '0'
        den = 1
        for q in self.t.values():
            den = den * q.denominator // math.gcd(den, q.denominator)
        items = sorted(((n, q * den) for n, q in self.t.items()), key=lambda x: (x[0] != 1, -x[0]))
        nums = [int(c) for _, c in items]
        neg = all((c < 0 for c in nums)) and (den != 1 or len(nums) == 1)
        if neg:
            items = [(n, -c) for n, c in items]
        if items[0][1] < 0:
            pos = [x for x in items if x[1] > 0]
            negs = [x for x in items if x[1] < 0]
            items = pos + negs
        parts = []
        for i, (n, c) in enumerate(items):
            c = int(c)
            mag = abs(c)
            if n == 1:
                body = str(mag)
            else:
                body = ('' if mag == 1 else str(mag)) + f'\\sqrt{{{n}}}'
            if i == 0:
                parts.append(('-' if c < 0 else '') + body)
            else:
                parts.append((' - ' if c < 0 else ' + ') + body)
        num = ''.join(parts)
        if den == 1:
            s = num
        else:
            s = f'\\frac{{{num}}}{{{den}}}'
        if neg:
            s = '-' + s
        if paren and (neg or (den == 1 and len(items) > 1)):
            return f'\\left({s}\\right)'
        return s

def R(x):
    if isinstance(x, Rad):
        return x
    if isinstance(x, (int, F)):
        return Rad(x)
    raise TypeError(f'Rad に変換できない: {x!r}')

def sqrt_rad(x):
    return Rad.sqrt(x)

def tx(x, paren=False):
    return R(x).tex(paren)
