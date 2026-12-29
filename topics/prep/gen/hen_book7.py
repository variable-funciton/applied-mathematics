# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math
import re

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import trm
from .hen_book2 import PT
from .hen_book4 import an, ex, fs
from .hen_book5 import three
from .la_mat import nz
from .lib_book import dfr, dm
from .lx_book import mk, mt
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .vb_book import add


L = '\\lambda'

xy = lambda p: f'({dfr(p[0])},\\ {dfr(p[1])})'

jn = lambda a: ',\\ '.join(a)

pq = lambda x: f'\\left({dfr(x)}\\right)' if F(x).denominator > 1 else pn(x)

PAST3 = {(-1, -8, 6), (8, -1, 12), (1, 1, -6), (1, 1, -3)}

def g_ext(rng):
    kind = rng.choice(['prod', 'sep', 'mix'])
    e = nz(rng, -5, 6)
    if kind == 'prod':
        (p, q), k = rng.choice([((1, 1), 3), ((1, -1), 3), ((-1, 1), 3), ((-1, -1), 3), ((1, 8), 6), ((8, 1), 12), ((-1, 8), 6), ((8, -1), 12), ((2, 2), 6), ((2, -2), 6), ((-2, 2), 6)])
        r = k * nz(rng, -3, 3)
        if (p, q, r) in PAST3 or (q, p, r) in PAST3:
            raise Retry
        c = F(-3 * p, r)
        x3 = -r / (3 * q * c * c)
        x0 = next((F(x) for x in range(-12, 13) if x and x ** 3 == x3), None)
        if x0 is None or (c * x0 * x0).denominator > 1:
            raise Retry
        P = [(F(0), F(0)), (x0, c * x0 * x0)]
        terms = lambda x, y: (p * x ** 3, r * x * y, q * y ** 3, e)
        ft = add(trm(p, 'x^{3}'), trm(r, 'xy'), trm(q, 'y^{3}'), str(e))
        fx, fy = (add(trm(3 * p, 'x^{2}'), trm(r, 'y')), add(trm(r, 'x'), trm(3 * q, 'y^{2}')))
        fxx, fyy, fxy = (trm(6 * p, 'x'), trm(6 * q, 'y'), str(r))
        D2 = lambda x, y: (6 * p * x, 6 * q * y, r)
        s1 = ['$f_{x} = 0$ より' + dm(f"y = {trm(c, 'x^{2}')}") + '$f_{y} = 0$ に代入すると' + dm(f"{add(trm(r, 'x'), trm(3 * q * c * c, 'x^{4}'))} = 0") + dm(f"{co(3 * q * c * c, 'x')}\\left(x^{{3}} {('-' if x3 > 0 else '+')} {dfr(abs(x3))}\\right) = 0"), f"$x$ は実数なので，$x = 0$ または $x^{{3}} = {dfr(x3)}$，つまり $x = 0,\\ {dfr(x0)}$ である．$y = {trm(c, 'x^{2}')}$ に代入すると，求める点は" + dm(jn((xy(q_) for q_ in P)))]
    elif kind == 'sep':
        s, t = (rng.choice([1, 1, -1]), rng.choice([1, 1, -1]))
        r1, r2 = sorted(rng.sample(range(-3, 4), 2))
        r3, r4 = sorted(rng.sample(range(-3, 4), 2))
        if (r1 + r2) % 2 or (r3 + r4) % 2 or (r1, r2) == (r3, r4):
            raise Retry
        A, B, C, D = (-3 * s * (r1 + r2) // 2, 3 * s * r1 * r2, -3 * t * (r3 + r4) // 2, 3 * t * r3 * r4)
        P = [(F(x), F(y)) for x in (r1, r2) for y in (r3, r4)]
        terms = lambda x, y: (s * x ** 3, t * y ** 3, A * x * x, C * y * y, B * x, D * y, e)
        ft = add(trm(s, 'x^{3}'), trm(t, 'y^{3}'), trm(A, 'x^{2}'), trm(C, 'y^{2}'), trm(B, 'x'), trm(D, 'y'), str(e))
        fx, fy = (add(trm(3 * s, 'x^{2}'), trm(2 * A, 'x'), str(B)), add(trm(3 * t, 'y^{2}'), trm(2 * C, 'y'), str(D)))
        fxx, fyy, fxy = (add(trm(6 * s, 'x'), str(2 * A)), add(trm(6 * t, 'y'), str(2 * C)), '0')
        D2 = lambda x, y: (6 * s * x + 2 * A, 6 * t * y + 2 * C, 0)
        fa = lambda c, u, v, w: co(c, ''.join((w if z == 0 else f"({w} {('-' if z > 0 else '+')} {abs(z)})" for z in sorted((u, v), key=lambda z: z != 0))))
        s1 = ['$f_{x} = 0$ は $x$ だけ，$f_{y} = 0$ は $y$ だけの方程式なので，別々に解く．' + dm(f"{fa(3 * s, r1, r2, 'x')} = 0,\\qquad {fa(3 * t, r3, r4, 'y')} = 0") + f'よって $x = {r1},\\ {r2}$，$y = {r3},\\ {r4}$ である．', 'どの $x$ と，どの $y$ を組み合わせてもよいので，求める点は次の4つである．' + dm(jn((xy(q_) for q_ in P)))]
    else:
        b, m, n = rng.choice([(3, 1, 1), (3, 2, 2), (12, 2, 1), (3, 3, 3), (12, 4, 2)])
        g, h = (rng.choice([1, -1]), rng.choice([1, -1]))
        m *= h
        terms = lambda x, y: (g * x ** 3, g * b * x * y * y, 3 * g * m * x * x, g * b * m * y * y, e)
        ft = add(trm(g, 'x^{3}'), trm(g * b, 'xy^{2}'), trm(3 * g * m, 'x^{2}'), trm(g * b * m, 'y^{2}'), str(e))
        fx, fy = (add(trm(3 * g, 'x^{2}'), trm(g * b, 'y^{2}'), trm(6 * g * m, 'x')), add(trm(2 * g * b, 'xy'), trm(2 * g * b * m, 'y')))
        fxx, fyy, fxy = (add(trm(6 * g, 'x'), str(6 * g * m)), add(trm(2 * g * b, 'x'), str(2 * g * b * m)), trm(2 * g * b, 'y'))
        D2 = lambda x, y: (6 * g * (x + m), 2 * g * b * (x + m), 2 * g * b * y)
        P = [(F(0), F(0)), (F(-2 * m), F(0)), (F(-m), F(n)), (F(-m), F(-n))]
        s1 = ['$f_{y} = 0$ のほうが因数分解しやすいので，こちらから考える．' + dm(f"{co(2 * g * b, 'y')}\\left({add('x', str(m))}\\right) = 0") + f'よって，$y = 0$ または $x = {-m}$ である．', '・$y = 0$ のとき，$f_{x} = 0$ は' + dm(f"{co(3 * g, 'x')}\\left({add('x', str(2 * m))}\\right) = 0") + f'となるので，$x = 0,\\ {-2 * m}$ である．', f'・$x = {-m}$ のとき，$f_{{x}} = 0$ に代入すると' + dm(f"{add(trm(g * b, 'y^{2}'), str(-3 * g * m * m))} = 0") + f'となるので，$y^{{2}} = {F(3 * m * m, b)}$，$y = \\pm {n}$ である．', 'よって，求める点は次の4つである．' + dm(jn((xy(q_) for q_ in P)))]
    f = lambda x, y: sum(terms(x, y))
    st = '次の関数について，問いに答えよ．' + dm(f'f(x,\\ y) = {ft}') + '(1) $f_{x} = f_{y} = 0$ となる点 $(x,\\ y)$ をすべて求めよ．' + BR + '(2) $f(x,\\ y)$ の極値を求めよ．極値をとらない点については，そのことも示せ．'
    sol = ['(1) 偏微分すると' + dm(f'f_{{x}} = {fx}') + dm(f'f_{{y}} = {fy}')] + s1
    sol.append('(2) 第2次偏導関数は' + dm(f'f_{{xx}} = {fxx},\\quad f_{{yy}} = {fyy},\\quad f_{{xy}} = {fxy}') + 'なので，$H = f_{xx}f_{yy} - (f_{xy})^{2}$ の符号を，(1) の点で1つずつ調べる．')
    res = []
    for q_ in P:
        a_, b_, c_ = (int(v) if F(v).denominator == 1 else v for v in D2(*q_))
        H = a_ * b_ - c_ * c_
        if H == 0:
            raise Retry
        tx = f'・点 ${xy(q_)}$ では' + dm(f'H = {pq(a_)} \\cdot {pq(b_)} - {pq(c_)}^{{2}} = {dfr(H)}')
        if H > 0:
            w, v = ('極小値' if a_ > 0 else '極大値', f(*q_))
            res.append((xy(q_), w, v))
            vs = [dfr(v_) for v_ in terms(*q_) if v_]
            tx += f"$H > 0$，$f_{{xx}} = {dfr(a_)} {('>' if a_ > 0 else '<')} 0$ なので，{w[:2]}である．{w}は" + dm(f'f{xy(q_)} = ' + (add(*vs) + ' = ' if len(vs) > 1 else '') + dfr(v))
        else:
            tx += '$H < 0$ なので，極値をとらない．'
        sol.append(tx)
    A2 = lambda R: jn((f'{q_}\\ \\text{{で{w}}}\\ {dfr(v)}' for q_, w, v in R))
    sol.append('以上より，極値は' + dm(A2(res)) + 'だけである．')
    AN = [jn((xy(q_) for q_ in P)), A2(res)]
    fl = {'極大値': '極小値', '極小値': '極大値'}
    sd = next((q_ for q_ in P if xy(q_) not in [x[0] for x in res]))
    return mk('2変数の3次関数の停留点と極値', '標準', st, an(*AN), three(AN, [(A2([(a, fl[w], v) for a, w, v in res]), '$f_{xx}$ の符号を確かめよう．'), (A2(res + [(xy(sd), '極小値', f(*sd))]), '$H < 0$ の点では，極値をとらない．'), (A2([(a, w, v - e) for a, w, v in res]), '定数項を忘れていないか確かめよう．')]), ['(1) 1つの式から $x$，$y$ の関係を求めて，もう1つの式に代入する．', '(2) $H$ の符号は，点ごとに調べる．'], sol, rng, {'kind': kind})

def lxy(a, b):
    return add(trm(a, 'x'), trm(b, 'y'))

def g_quad(rng):
    if rng.random() < 0.5:
        a, b, c, d = rng.choice([(1, 1, 1, -1), (1, -1, 1, 1), (2, 1, 1, -1), (1, 2, 1, -1), (2, 1, 1, 2), (1, 1, 1, -2), (2, -1, 1, 1), (1, -2, 2, 1), (3, 1, 1, -1), (1, 3, 1, -1), (1, 1, 2, -1), (3, -1, 1, 1)])
        kind = rng.choice(['exp', 'sum', 'prod'])
        J = a * d - b * c
        p, q = (rng.randint(1, 3), rng.randint(1, 3))
        U, V = (lxy(a, b), lxy(c, d))
        ab = kind == 'sum' and rng.random() < 0.6
        rg = f'|{U}| \\leqq {p},\\ |{V}| \\leqq {q}' if ab else f'0 \\leqq {U} \\leqq {p},\\ 0 \\leqq {V} \\leqq {q}'
        ru = f'-{p} \\leqq u \\leqq {p},\\quad -{q} \\leqq v \\leqq {q}' if ab else f'0 \\leqq u \\leqq {p},\\quad 0 \\leqq v \\leqq {q}'
        iu, iv = (f'\\int_{{{(-p if ab else 0)}}}^{{{p}}}', f'\\int_{{{(-q if ab else 0)}}}^{{{q}}}')
        j = F(1, abs(J))
        jt = '' if j == 1 else dfr(j)
        if kind == 'exp':
            g, h = (f'({U})^{{2}}e^{{{V}}}', 'u^{2}e^{v}')
            c0 = F(p ** 3, 3) * j
            ev_ = 'e' if q == 1 else f'e^{{{q}}}'
            val = f"{co(c0, f'({ev_} - 1)')}"
            calc = dm(f'I = {jt}{iu} u^{{2}}\\,du \\cdot {iv} e^{{v}}\\,dv') + '2つの積分は' + dm(f'{iu} u^{{2}}\\,du = \\left[\\dfrac{{u^{{3}}}}{{3}}\\right]_{{0}}^{{{p}}} = {dfr(F(p ** 3, 3))},\\qquad {iv} e^{{v}}\\,dv = \\left[e^{{v}}\\right]_{{0}}^{{{q}}} = {ev_} - 1') + 'なので' + dm(f'I = {val}')
            bad = [co(F(p ** 3, 3) * abs(J), f'({ev_} - 1)'), co(F(p ** 3, 3), f'({ev_} - 1)'), co(c0, ev_), co(2 * c0, f'({ev_} - 1)')]
        elif kind == 'sum':
            g, h = (f'\\left\\{{({U})^{{2}} + ({V})^{{2}}\\right\\}}', '(u^{2} + v^{2})')
            wd = (2 * q, 2 * p) if ab else (q, p)
            i1, i2 = (F((2 if ab else 1) * p ** 3, 3) * wd[0], F((2 if ab else 1) * q ** 3, 3) * wd[1])
            val0 = (i1 + i2) * j
            val = dfr(val0)
            calc = '$u^{2}$ と $v^{2}$ の部分に分けて計算すると' + dm(f'{iv}\\left\\{{{iu} u^{{2}}\\,du\\right\\}}dv = {dfr(i1 / wd[0])} \\cdot {wd[0]} = {dfr(i1)}') + dm(f'{iv}\\left\\{{{iu} v^{{2}}\\,du\\right\\}}dv = {wd[1]} \\cdot {dfr(i2 / wd[1])} = {dfr(i2)}') + 'なので' + dm(f"I = {('' if j == 1 else dfr(j))}\\left({dfr(i1)} + {dfr(i2)}\\right) = {val}")
            bad = [dfr(x) for x in ((i1 + i2) * abs(J), i1 + i2, i1 * j, 2 * val0, val0 + 1)]
        else:
            g, h = (f'({U})^{{2}}({V})', 'u^{2}v')
            val0 = F(p ** 3, 3) * F(q * q, 2) * j
            val = dfr(val0)
            calc = dm(f"I = {jt}{iu} u^{{2}}\\,du \\cdot {iv} v\\,dv = {('' if j == 1 else dfr(j) + chr(92) + 'cdot ')}{dfr(F(p ** 3, 3))} \\cdot {dfr(F(q * q, 2))} = {val}")
            bad = [dfr(x) for x in (val0 * J * J, val0 * abs(J), val0 * 2, val0 + 1, val0 + 2)]
        st = '領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {rg}\\right\\}}') + f'とし，$u = {U}$，$v = {V}$ とおく．次の問いに答えよ．' + BR + '(1) ヤコビアン $\\dfrac{\\partial(x,\\ y)}{\\partial(u,\\ v)}$ の値を求めよ．' + BR + '(2) 次の2重積分の値を求めよ．' + dm(f'I = \\iint_{{D}} {g}\\,dx\\,dy')
        X, Y = [add(trm(F(m, J), 'u'), trm(F(n, J), 'v')) for m, n in ((d, -b), (-c, a))]
        A1 = dfr(F(1, J))
        sol = [f'(1) $u = {U}$，$v = {V}$ を $x$，$y$ について解くと' + dm(f'x = {X},\\qquad y = {Y}') + 'なので' + dm('\\dfrac{\\partial(x,\\ y)}{\\partial(u,\\ v)} = ' + mt([[F(d, J), F(-b, J)], [F(-c, J), F(a, J)]], 'vmatrix') + f' = {A1}'), '(2) $D$ は，$uv$ 平面の長方形' + dm(ru) + f'に対応する．$dx\\,dy = \\left|{A1}\\right|du\\,dv = {jt}du\\,dv$ なので(ヤコビアンの絶対値をかける)，' + dm(f'I = {jt}{iv}\\left\\{{{iu} {h}\\,du\\right\\}}dv'), calc]
        A = [A1, val]
        return mk('平行四辺形・楕円の上の2重積分', '標準', st, an(*A), three(A, [(x, 'ヤコビアンの絶対値のかけ方と，積分の範囲を確かめよう．') for x in bad]), ['(1) $x$，$y$ を $u$，$v$ で表してから偏微分する．', '(2) ヤコビアンは絶対値にしてかける．'], sol, rng, {'kind': 'para', 'M': (a, b, c, d), 'p': p, 'q': q, 'abs': ab})
    b, c, R2 = (rng.choice([1, -1, 1, -1, 2, -2, 3]), rng.choice([1, 2, 2, 3]), rng.choice([1, 2, 3, 4]))
    kind = rng.choice(['sq', 'sq', 'exp'])
    k = nz(rng, -3, 3)
    if kind == 'sq' and ((b, c, k, R2) == (1, 2, 1, 1) or abs(k - b) > 4):
        raise Retry
    Q = add('x^{2}', trm(2 * b, 'xy'), trm(b * b + c * c, 'y^{2}'))
    X, Y = (lxy(1, b), trm(c, 'y'))
    R = rq(F(R2))
    jt = '' if c == 1 else dfr(F(1, c))
    rho = F(k - b, c)
    if kind == 'sq':
        g = f'({lxy(1, k)})^{{2}}'
        w = add('u', trm(rho, 'v'))
        v0 = F(R2 ** 2, 4) * (1 + rho ** 2) / c
        val = fs(v0)
    else:
        g = f'e^{{-({Q})}}'
        E1 = f'\\left(1 - e^{{-{R2}}}\\right)'
        val = ('\\pi' if c == 1 else f'\\dfrac{{\\pi}}{{{c}}}') + E1
    st = '領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {Q} \\leqq {R2}\\right\\}}') + 'とする．次の問いに答えよ．' + BR + f'(1) $u = {X}$，$v = {Y}$ とおくとき，${Q}$ を $u$，$v$ で表せ．また，ヤコビアン $\\dfrac{{\\partial(x,\\ y)}}{{\\partial(u,\\ v)}}$ の値を求めよ．' + BR + '(2) 次の2重積分の値を求めよ．' + dm(f'I = \\iint_{{D}} {g}\\,dx\\,dy')
    A1 = f'u^{{2}} + v^{{2}},\\ {dfr(F(1, c))}'
    sol = ['(1) $x$ について平方完成すると' + dm(f"{Q} = ({X})^{{2}} + {trm(c * c, 'y^{2}')} = u^{{2}} + v^{{2}}") + f"$y = {trm(F(1, c), 'v')}$，$x = u {('-' if b > 0 else '+')} {('' if abs(b) == 1 else abs(b))}y = {add('u', trm(F(-b, c), 'v'))}$ なので" + dm('\\dfrac{\\partial(x,\\ y)}{\\partial(u,\\ v)} = ' + mt([[1, F(-b, c)], [0, F(1, c)]], 'vmatrix') + f' = {dfr(F(1, c))}'), f'(2) $D$ は，$uv$ 平面の円の内部と周 $u^{{2}} + v^{{2}} \\leqq {R2}$ に対応し，$dx\\,dy = {jt}du\\,dv$ である．']
    if kind == 'sq':
        sol[1] += f'また，(1) の $x$，$y$ の式より，${lxy(1, k)} = {w}$ なので' + dm(f'I = {jt}\\iint_{{u^{{2}} + v^{{2}} \\leqq {R2}}} \\left({w}\\right)^{{2}}du\\,dv')
        a2 = rho ** 2
        t2 = add('\\cos^{2}\\theta', trm(2 * rho, '\\sin\\theta\\cos\\theta'), trm(a2, '\\sin^{2}\\theta'))
        sol.append('極座標 $u = r\\cos\\theta$，$v = r\\sin\\theta$ に変換すると，$du\\,dv = r\\,dr\\,d\\theta$ なので' + dm(f'I = {jt}\\int_{{0}}^{{2\\pi}} \\left({t2}\\right)d\\theta \\cdot \\int_{{0}}^{{{R}}} r^{{3}}\\,dr'))
        terms = '$\\displaystyle \\int_{0}^{2\\pi} \\cos^{2}\\theta\\,d\\theta = \\int_{0}^{2\\pi} \\sin^{2}\\theta\\,d\\theta = \\pi$' + ('' if rho == 0 else '，$\\displaystyle \\int_{0}^{2\\pi} \\sin\\theta\\cos\\theta\\,d\\theta = 0$')
        sol.append(terms + '，$\\displaystyle \\int_{0}^{' + R + f'}} r^{{3}}\\,dr = {dfr(F(R2 ** 2, 4))}$ なので' + dm(f"I = {('' if c == 1 else dfr(F(1, c)) + chr(92) + 'cdot ')}{fs(1 + a2)} \\cdot {dfr(F(R2 ** 2, 4))} = {val}"))
        bad = [fs(x) for x in (v0 * c * c, v0 * c, v0 * 2, F(R2 ** 2, 4) / c, v0 + 1)]
        if rho == 0:
            bad = [fs(x) for x in (v0 * 2, v0 * 4, v0 / 2, v0 + 1)]
    else:
        sol[1] += dm(f'I = {jt}\\iint_{{u^{{2}} + v^{{2}} \\leqq {R2}}} e^{{-(u^{{2}} + v^{{2}})}}\\,du\\,dv')
        sol.append('極座標 $u = r\\cos\\theta$，$v = r\\sin\\theta$ に変換すると，$du\\,dv = r\\,dr\\,d\\theta$ なので' + dm(f"I = {jt}\\int_{{0}}^{{2\\pi}} d\\theta \\cdot \\int_{{0}}^{{{R}}} re^{{-r^{{2}}}}\\,dr = {(jt if c == 1 else jt + chr(92) + 'cdot ')}2\\pi\\left[-\\dfrac{{1}}{{2}}e^{{-r^{{2}}}}\\right]_{{0}}^{{{R}}}") + dm(f'= {val}'))
        bad = [x for x in ((f'{c}\\pi' if c > 1 else '2\\pi') + E1, (f'\\dfrac{{2\\pi}}{{{c}}}' if c > 1 else '4\\pi') + E1, '\\pi' + E1 if c > 1 else '\\dfrac{\\pi}{2}' + E1, '3\\pi' + E1)]
    A = [A1, val]
    return mk('平行四辺形・楕円の上の2重積分', '標準', st, an(*A), three(A, [(x, 'ヤコビアンのかけ方と，$r$ の積分の範囲を確かめよう．') for x in bad]), ['(1) $x$ をふくむ項だけで平方完成する．', '(2) $uv$ 平面では円になるので，極座標に変換する．'], sol, rng, {'kind': 'ell' + kind, 'b': b, 'c': c, 'R2': R2, 'k': k})

def f_quad(m):
    g = G(axes=True, W=4.2, H=3.2, wide=True)
    if m['kind'] == 'para':
        a, b, c, d = m['M']
        J, p, q = (a * d - b * c, m['p'], m['q'])
        lo = -1 if m['abs'] else 0
        P = [((d * u - b * v) / J, (-c * u + a * v) / J) for u, v in ((lo * p, lo * q), (p, lo * q), (p, q), (lo * p, q))]
    else:
        b, c, r = (m['b'], m['c'], math.sqrt(m['R2']))
        P = [(r * math.cos(t) - b * r * math.sin(t) / c, r * math.sin(t) / c) for t in (2 * math.pi * i / 72 for i in range(72))]
    return g.area(*P, color='blue').text((sum((x for x, _ in P)) / len(P), sum((y for _, y in P)) / len(P)) if m['kind'] == 'para' and (not m['abs']) else max(P, key=lambda q: q[0] + q[1]), 'D', 'center' if m['kind'] == 'para' and (not m['abs']) else 'above right')

def lim_(t):
    return re.sub('([_^]\\{-?)\\\\dfrac', '\\1\\\\frac', t)

def g_dint(rng):
    kind = rng.choice(['line', 'root', 'log', 'abs'])
    if kind == 'line':
        a, b = (rng.randint(1, 4), rng.randint(1, 3))
        k = F(b, a)
        fn = rng.choice(['e', 'em', 'fr', 'xe'])
        g = {'e': 'e^{y^{2}}', 'em': 'e^{-y^{2}}', 'fr': '\\dfrac{1}{1 + y^{2}}', 'xe': 'xe^{y^{3}}'}[fn]
        lo = trm(k, 'x')
        xh = trm(1 / k, 'y')
        inner = trm(1 / k, 'y') if fn != 'xe' else trm(1 / (2 * k * k), 'y^{2}')
        c0 = 1 / (2 * k) if fn != 'xe' else 1 / (6 * k * k)
        ep = lambda n: 'e' if n == 1 else f'e^{{{n}}}'
        T = {'e': f'({ep(b * b)} - 1)', 'em': f'\\left(1 - e^{{-{b * b}}}\\right)', 'fr': f'\\log {1 + b * b}', 'xe': f'({ep(b ** 3)} - 1)'}[fn]
        prim = {'e': '\\dfrac{1}{2}e^{y^{2}}', 'em': '-\\dfrac{1}{2}e^{-y^{2}}', 'fr': '\\dfrac{1}{2}\\log(1 + y^{2})', 'xe': '\\dfrac{1}{3}e^{y^{3}}'}[fn]
        body = {'e': 'ye^{y^{2}}', 'em': 'ye^{-y^{2}}', 'fr': '\\dfrac{y}{1 + y^{2}}', 'xe': 'y^{2}e^{y^{3}}'}[fn]
        fac_ = 1 / k if fn != 'xe' else 1 / (2 * k * k)
        val = co(c0, T)
        A1 = f'\\int_{{0}}^{{{b}}}\\left\\{{\\int_{{0}}^{{{xh}}} {g}\\,dx\\right\\}}dy'
        st0 = f'I = \\int_{{0}}^{{{a}}}\\left\\{{\\int_{{{lo}}}^{{{b}}} {g}\\,dy\\right\\}}dx'
        s1 = '積分する領域は' + dm(f'0 \\leqq x \\leqq {a},\\qquad {lo} \\leqq y \\leqq {b}') + f'で，直線 $y = {lo}$，$y = {b}$ と $y$ 軸で囲まれた三角形である．これを，先に $y$ の範囲を決める形で表すと' + dm(f'0 \\leqq y \\leqq {b},\\qquad 0 \\leqq x \\leqq {xh}')
        s2 = [dm(f'\\int_{{0}}^{{{xh}}} {g}\\,dx = ' + {'e': f"{co(1 / k, 'y')}e^{{y^{{2}}}}", 'em': f"{co(1 / k, 'y')}e^{{-y^{{2}}}}", 'fr': f"{co(1 / k, chr(92) + 'dfrac{y}{1 + y^{2}}')}", 'xe': f'\\left[\\dfrac{{x^{{2}}}}{{2}}\\right]_{{0}}^{{{xh}}}e^{{y^{{3}}}} = {inner}e^{{y^{{3}}}}'}[fn])]
        bad = [co(2 * c0, T), co(c0 * k, T) if k != 1 else co(3 * c0, T), co(c0 * 4, T), co(c0 * 5, T)]
        meta = {'kind': 'ord', 'a': a, 'b': b, 'sh': 'line'}
    elif kind == 'root':
        b = rng.randint(1, 3)
        a = b * b
        fn = rng.choice(['e', 'em', 'fr'])
        if (b, fn) == (1, 'e'):
            raise Retry
        g = {'e': 'e^{y^{3}}', 'em': 'e^{-y^{3}}', 'fr': '\\dfrac{1}{1 + y^{3}}'}[fn]
        lo, xh, fac_, c0 = ('\\sqrt{x}', 'y^{2}', F(1), F(1, 3))
        T = {'e': f'(e^{{{b ** 3}}} - 1)', 'em': f'\\left(1 - e^{{-{b ** 3}}}\\right)', 'fr': f'\\log {1 + b ** 3}'}[fn]
        prim = {'e': '\\dfrac{1}{3}e^{y^{3}}', 'em': '-\\dfrac{1}{3}e^{-y^{3}}', 'fr': '\\dfrac{1}{3}\\log(1 + y^{3})'}[fn]
        body = {'e': 'y^{2}e^{y^{3}}', 'em': 'y^{2}e^{-y^{3}}', 'fr': '\\dfrac{y^{2}}{1 + y^{3}}'}[fn]
        val = co(c0, T)
        A1 = f'\\int_{{0}}^{{{b}}}\\left\\{{\\int_{{0}}^{{y^{{2}}}} {g}\\,dx\\right\\}}dy'
        st0 = f'I = \\int_{{0}}^{{{a}}}\\left\\{{\\int_{{\\sqrt{{x}}}}^{{{b}}} {g}\\,dy\\right\\}}dx'
        s1 = '積分する領域は' + dm(f'0 \\leqq x \\leqq {a},\\qquad \\sqrt{{x}} \\leqq y \\leqq {b}') + f'で，曲線 $y = \\sqrt{{x}}$，直線 $y = {b}$ と $y$ 軸で囲まれた部分である．$y = \\sqrt{{x}}$ は $x = y^{{2}}$ $(y \\geqq 0)$ と同じなので，先に $y$ の範囲を決める形で表すと' + dm(f'0 \\leqq y \\leqq {b},\\qquad 0 \\leqq x \\leqq y^{{2}}')
        s2 = [dm(f'\\int_{{0}}^{{y^{{2}}}} {g}\\,dx = {body}')]
        bad = [co(F(1), T), co(F(1, 2), T), co(F(2, 3), T)]
        meta = {'kind': 'ord', 'a': a, 'b': b, 'sh': 'root'}
    if kind in ('line', 'root'):
        st = '次の累次積分について，問いに答えよ．' + dm(st0) + '(1) 積分する領域を図示し，積分の順序を変更せよ．' + BR + '(2) $I$ の値を求めよ．'
        no = 'はじめの順序のままでは，2回目の積分がむずかしい．' if fn == 'fr' else 'はじめの順序では，内側の積分の原始関数を式で表すことができない．'
        sol = ['(1) ' + s1 + 'よって，順序を変更すると' + dm(f'I = {A1}'), '(2) ' + no + '(1) の順序なら，内側は $x$ の積分なので計算できる．' + s2[0], 'したがって' + dm(f"I = {('' if fac_ == 1 else dfr(fac_))}\\int_{{0}}^{{{b}}} {body}\\,dy = {('' if fac_ == 1 else dfr(fac_))}\\left[{prim}\\right]_{{0}}^{{{b}}}") + dm(f'= {val}')]
        st, sol, A = (lim_(st), [lim_(x) for x in sol], [lim_(A1), val])
        return mk('誘導つきの2重積分', '標準', st, an(*A), three(A, [(x, '内側の積分の結果と，置換積分の係数を確かめよう．') for x in bad]), ['(1) 領域を図示して，$y$ を固定したときの $x$ の範囲を読みとる．', '(2) $y^{2}$ や $y^{3}$ を1つの文字とみて置換積分する．'], sol, rng, meta)
    if kind == 'log':
        m, b = (rng.choice([1, 1, 3]), rng.choice(['2', '3', 'e']))
        th, reg = rng.choice([(F(2), ''), (F(1, 2), ',\\ x \\geqq 0,\\ y \\geqq 0'), (F(1, 4), ',\\ 0 \\leqq y \\leqq x'), (F(1), ',\\ y \\geqq 0')])
        if (m, b, th) == (1, '2', 2):
            raise Retry
        n = m + 1
        rm = 'r' if m == 1 else 'r^{3}'
        if b == 'e':
            i1 = '\\dfrac{e^{2} + 1}{4}' if m == 1 else '\\dfrac{3e^{4} + 1}{16}'
            tot = lambda c: (lambda q_: (('' if q_.numerator == 1 else str(q_.numerator)) + '\\pi' + ('(e^{2} + 1)' if m == 1 else '(3e^{4} + 1)'), q_.denominator))(c * F(1, n * n))
            wrt = lambda c: (lambda t, d: t if d == 1 else f'\\dfrac{{{t}}}{{{d}}}')(*tot(c))
            out, b2 = ('e^{2}', 'e')
            step = f'= \\dfrac{{{b}^{{{n}}}}}{{{n}}} - \\dfrac{{1}}{{{n * n}}}\\left(e^{{{n}}} - 1\\right) = {i1}'
        else:
            B = int(b)
            c1, c2 = (F(B ** n, n), F(B ** n - 1, n * n))
            lg = lambda q_: co(q_, f'\\log {b}') if q_.denominator == 1 else f'\\dfrac{{{q_.numerator}}}{{{q_.denominator}}}\\log {b}'
            i1 = f'{lg(c1)} - {dfr(c2)}'
            wrt = lambda c: fs(1, '\\pi') + f'\\left({lg(c1 * c)} - {dfr(c2 * c)}\\right)'
            out, b2 = (str(B * B), b)
            step = f'= {lg(c1)} - \\dfrac{{1}}{{{n * n}}}\\left({B}^{{{n}}} - 1\\right) = {i1}'
        g = '\\log(x^{2} + y^{2})' if m == 1 else '(x^{2} + y^{2})\\log(x^{2} + y^{2})'
        val = wrt(2 * th)
        T0 = {F(2): ('0', '2\\pi'), F(1, 2): ('0', '\\dfrac{\\pi}{2}'), F(1, 4): ('0', '\\dfrac{\\pi}{4}'), F(1): ('0', '\\pi')}[th][1]
        st = '次の問いに答えよ．' + BR + f'(1) 定積分 $\\displaystyle \\int_{{1}}^{{{b2}}} {rm}\\log r\\,dr$ の値を求めよ．' + BR + '(2) 領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ 1 \\leqq x^{{2}} + y^{{2}} \\leqq {out}{reg}\\right\\}}') + 'とするとき，次の2重積分の値を求めよ．' + dm(f'I = \\iint_{{D}} {g}\\,dx\\,dy')
        sol = ['(1) 部分積分より' + dm(f'\\int_{{1}}^{{{b2}}} {rm}\\log r\\,dr = \\left[\\dfrac{{r^{{{n}}}}}{{{n}}}\\log r\\right]_{{1}}^{{{b2}}} - \\int_{{1}}^{{{b2}}} \\dfrac{{r^{{{n}}}}}{{{n}}} \\cdot \\dfrac{{1}}{{r}}\\,dr') + dm(step), '(2) 極座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$ に変換すると，$D$ は' + dm(f'1 \\leqq r \\leqq {b2},\\qquad 0 \\leqq \\theta \\leqq {T0}') + 'に対応する．$dx\\,dy = r\\,dr\\,d\\theta$，$\\log(x^{2} + y^{2}) = \\log r^{2} = 2\\log r$ なので' + dm(f"I = \\int_{{0}}^{{{T0}}} d\\theta \\cdot \\int_{{1}}^{{{b2}}} {('' if m == 1 else 'r^{2} ' + chr(92) + 'cdot ')}2\\log r \\cdot r\\,dr = {fs(2 * th)}\\int_{{1}}^{{{b2}}} {rm}\\log r\\,dr"), '(1) の結果を代入すると' + dm(f'I = {val}')]
        sol, A = ([lim_(x) for x in sol], [i1, val])
        return mk('誘導つきの2重積分', '標準', st, an(*A), three(A, [(wrt(x), '$\\log r^{2} = 2\\log r$ と，$\\theta$ の範囲を確かめよう．') for x in (th, 4 * th, 3 * th)]), ['(1) 部分積分を使う．', '(2) 極座標に変換すると，(1) の積分が出てくる．$dx\\,dy = r\\,dr\\,d\\theta$ の $r$ を忘れない．'], sol, rng, {'kind': 'log', 'm': m, 'b': b, 'th': float(th) * math.pi})
    a, k = (rng.randint(1, 4), rng.choice([F(1), F(1), F(2), F(3), F(1, 2)]))
    b, w = (k * a, rng.choice(['x', 'y']))
    if b.denominator > 1 or b > 6 or (a == 1 and k == 1):
        raise Retry
    b = int(b)
    kx = trm(k, 'x')
    h = f'(y - {kx})'
    i1, i2 = (k * k * F(a ** 4, 24), k * k * F(a ** 4, 8)) if w == 'x' else (F(b ** 4, 8) / k, F(b ** 4, 24) / k)
    g = f'{w}\\left|y - {kx}\\right|'
    st = '領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ 0 \\leqq x \\leqq {a},\\ 0 \\leqq y \\leqq {b}\\right\\}}') + f'とし，$D$ のうち $y \\geqq {kx}$ の部分を $D_{{1}}$，$y \\leqq {kx}$ の部分を $D_{{2}}$ とする．次の問いに答えよ．' + BR + f'(1) $\\displaystyle \\iint_{{D_{{1}}}} {w}{h}\\,dx\\,dy$ の値を求めよ．' + BR + '(2) 次の2重積分の値を求めよ．' + dm(f'I = \\iint_{{D}} {g}\\,dx\\,dy')
    half = lambda t: f'\\dfrac{{1}}{{2}}{t}'
    dif = f'({b} - {kx})'
    if w == 'x':
        s1 = dm(f'\\iint_{{D_{{1}}}} x{h}\\,dx\\,dy = \\int_{{0}}^{{{a}}}\\left\\{{\\int_{{{kx}}}^{{{b}}} x{h}\\,dy\\right\\}}dx') + '内側の積分は' + dm(f"\\int_{{{kx}}}^{{{b}}} x{h}\\,dy = x\\left[\\dfrac{{{h}^{{2}}}}{{2}}\\right]_{{{kx}}}^{{{b}}} = {half('x')}{dif}^{{2}}") + '展開して $x$ で積分すると'
        p1 = [F(b * b, 2), -k * b, k * k / 2]
        s1 += dm(f"\\int_{{0}}^{{{a}}} \\left({add(trm(p1[0], 'x'), trm(p1[1], 'x^{2}'), trm(p1[2], 'x^{3}'))}\\right)dx = {dfr(p1[0] * F(a * a, 2))} - {dfr(-p1[1] * F(a ** 3, 3))} + {dfr(p1[2] * F(a ** 4, 4))} = {dfr(i1)}")
        s2 = dm(f'\\iint_{{D_{{2}}}} x({kx} - y)\\,dx\\,dy = \\int_{{0}}^{{{a}}}\\left\\{{\\int_{{0}}^{{{kx}}} x({kx} - y)\\,dy\\right\\}}dx') + dm(f"= \\int_{{0}}^{{{a}}} {trm(k * k / 2, 'x^{3}')}\\,dx = {dfr(i2)}")
    else:
        yk = trm(1 / k, 'y')
        s1 = '$D_{1}$ は $0 \\leqq y \\leqq ' + str(b) + f'$，$0 \\leqq x \\leqq {yk}$ とも表せるので，先に $x$ で積分する．' + dm(f'\\iint_{{D_{{1}}}} y{h}\\,dx\\,dy = \\int_{{0}}^{{{b}}}\\left\\{{\\int_{{0}}^{{{yk}}} y{h}\\,dx\\right\\}}dy') + '内側の積分は' + dm(f"\\int_{{0}}^{{{yk}}} (y^{{2}} - {trm(k, 'xy')})\\,dx = \\left[y^{{2}}x - {trm(k / 2, 'x^{2}y')}\\right]_{{0}}^{{{yk}}} = {trm(1 / (2 * k), 'y^{3}')}") + 'なので' + dm(f"\\int_{{0}}^{{{b}}} {trm(1 / (2 * k), 'y^{3}')}\\,dy = {dfr(i1)}")
        s2 = f'$D_{{2}}$ は $0 \\leqq x \\leqq {a}$，$0 \\leqq y \\leqq {kx}$ と表せるので' + dm(f"\\iint_{{D_{{2}}}} y({kx} - y)\\,dx\\,dy = \\int_{{0}}^{{{a}}}\\left\\{{\\int_{{0}}^{{{kx}}} ({trm(k, 'xy')} - y^{{2}})\\,dy\\right\\}}dx") + dm(f"= \\int_{{0}}^{{{a}}} {trm(k ** 3 / 6, 'x^{3}')}\\,dx = {dfr(i2)}")
    I = i1 + i2
    sol = ['(1) ' + s1, f'(2) $D_{{1}}$ では $\\left|y - {kx}\\right| = y - {kx}$，$D_{{2}}$ では $\\left|y - {kx}\\right| = {kx} - y$ なので' + dm(f'I = \\iint_{{D_{{1}}}} {w}{h}\\,dx\\,dy + \\iint_{{D_{{2}}}} {w}({kx} - y)\\,dx\\,dy'), s2, '(1) の結果とたして' + dm(f'I = {dfr(i1)} + {dfr(i2)} = {dfr(I)}')]
    st, sol, A = (lim_(st), [lim_(x) for x in sol], [dfr(i1), dfr(I)])
    return mk('誘導つきの2重積分', '標準', st, an(*A), three(A, [(dfr(x), '絶対値の中の符号で領域を分けて，どちらの積分も正になるか確かめよう．') for x in (abs(i1 - i2), 2 * i1, 2 * i2, i2, I + 1)]), ['(1) 領域を図示して，積分の範囲を決める．', '(2) 絶対値の中の符号で，領域を2つに分ける．'], sol, rng, {'kind': 'abs', 'a': a, 'b': b, 'w': w})

def f_dint(m):
    if m['kind'] == 'log':
        b = {'2': 2, '3': 3, 'e': math.e}[m['b']]
        g, d = (G(axes=True, W=4.2, H=3.2, ticks=False), math.degrees(m['th']))
        P = [(b * math.cos(t), b * math.sin(t)) for t in (math.radians(d * i / 60) for i in range(61))]
        Q = [(x / b, y / b) for x, y in reversed(P)]
        g.area(*P, *Q, color='blue')
        t = math.radians(d / 2 if d < 360 else 45)
        return g.text(((1 + b) / 2 * math.cos(t), (1 + b) / 2 * math.sin(t)), 'D', 'center').text((1, 0), '1', 'below').text((b, 0), m['b'], 'below')
    a, b = (m['a'], m['b'])
    s = 3.2 / max(a, b) if 0.4 < b / a < 2.5 else None
    X, Y = (a * s, b * s) if s else (3.2, 2.6)
    g = G(axes=True, W=4.2, H=3.2, ticks=False)
    if m['kind'] == 'abs':
        g.area((0, 0), (X, Y), (0, Y), color='blue').rect(0, 0, X, Y, color='blue').text((X / 3, 2 * Y / 3), 'D_{1}', 'center').text((2 * X / 3, Y / 3), 'D_{2}', 'center')
        return g.text((X, 0), str(a), 'below').text((0, Y), str(b), 'left')
    up = [(0, 0), (X, Y)] if m['sh'] == 'line' else [(X * (i / 40) ** 2, Y * i / 40) for i in range(41)]
    return g.area(*up, (0, Y), color='blue').text((X * 0.28, Y * 0.78), 'D', 'center').text((0, Y), str(b), 'left').line((X, 0), (X, Y), color='gray', dash=True).text((X, 0), str(a), 'below')

def et_(c, r, v='x'):
    return trm(c, ex(r, v)) if r else str(c)

def ang(w):
    return 'x' if w == 1 else f'{w}x'

def g_ivp(rng):
    kind = rng.choice(['res', 'dbl', 'two', 'trig', 'etrig'])
    c1, c2 = (nz(rng, -4, 4), nz(rng, -4, 4))
    ty = 'dbl' if kind == 'dbl' else 'real' if kind == 'res' else rng.choice(['real', 'real', 'dbl', 'cpx'])
    if ty == 'real':
        r1, r2 = sorted(rng.sample(range(-4, 4), 2), key=lambda r: (r == 0, r))
        p, q = (-(r1 + r2), r1 * r2)
        h = lambda a, b: add(trm(a, ex(r1, 'x')) if r1 else str(a), trm(b, ex(r2, 'x')) if r2 else str(b)) if not isinstance(a, str) else f"{a}{(ex(r1, 'x') if r1 else '')} + {b}{(ex(r2, 'x') if r2 else '')}"
        y0, y1 = (c1 + c2, r1 * c1 + r2 * c2)
        cs = add(co(r1, 'C_{1}') if r1 else '0', co(r2, 'C_{2}') if r2 else '0')
        c0 = 'C_{1} + C_{2}'
        root = f'{L} = {r1},\\ {r2}'
    elif ty == 'dbl':
        r = nz(rng, -3, 3)
        p, q = (-2 * r, r * r)
        h = lambda a, b: f"({add(str(a), co(b, 'x') if not isinstance(b, str) else b + 'x')}){ex(r, 'x')}"
        y0, y1 = (c1, r * c1 + c2)
        c0, cs, root = ('C_{1}', add(co(r, 'C_{1}'), 'C_{2}'), f'{L} = {r}\\ (\\text{{2重解}})')
    else:
        a, w = (rng.randint(-2, 2), rng.randint(1, 3))
        p, q = (-2 * a, a * a + w * w)
        cc, ss = (f'\\cos {ang(w)}', f'\\sin {ang(w)}')
        inner = lambda u, v: add(co(u, cc) if not isinstance(u, str) else u + cc, co(v, ss) if not isinstance(v, str) else v + ss)
        h = lambda u, v: inner(u, v) if a == 0 else f"{ex(a, 'x')}({inner(u, v)})"
        y0, y1 = (c1, a * c1 + w * c2)
        c0, cs = ('C_{1}', add(co(a, 'C_{1}') if a else '0', co(w, 'C_{2}')))
        root = f'{L} = ' + (f"\\pm {co(w, 'i')}" if a == 0 else f"{a} \\pm {co(w, 'i')}")
    lhs = add("y''", co(p, "y'") if p else '0', co(q, 'y') if q else '0')
    Y = 'y_{0}'
    if kind in ('res', 'dbl'):
        r = rng.choice([r1, r2]) if kind == 'res' else r
        if r == 0:
            raise Retry
        A, E = (nz(rng, -3, 3), ex(r, 'x'))
        if kind == 'res':
            c = A * (2 * r + p)
            yp = f"{co(A, 'x')}{E}"
            y1 += A
            why = f'右辺の ${E}$ は，(1) の解にふくまれている．このようなときは，$x$ をかけて ${Y} = Ax{E}$ とおく($A{E}$ とおくと，左辺が $0$ になってしまう)．'
            d = dm(f"{Y}' = A({add('1', co(r, 'x'))}){E},\\qquad {Y}'' = A({add(str(2 * r), co(r * r, 'x'))}){E}")
            s = d + '左辺に代入すると，$x$ のついた項は消えて' + dm(f"{co(2 * r + p, 'A')}{E} = {et_(c, r)}") + f'よって $A = {A}$ なので'
            bad_p = f"{co(c, 'x')}{E}"
        else:
            c = 2 * A
            yp = f"{co(A, 'x^{2}')}{E}"
            why = f'右辺の ${E}$ も，$x{E}$ も，(1) の解にふくまれている．このようなときは，$x^{{2}}$ をかけて ${Y} = Ax^{{2}}{E}$ とおく．'
            s = dm(f"{Y}' = A({add('2x', co(r, 'x^{2}'))}){E}") + dm(f"{Y}'' = A({add('2', co(4 * r, 'x'), co(r * r, 'x^{2}'))}){E}") + '左辺に代入すると，$x$，$x^{2}$ のついた項は消えて' + dm(f'2A{E} = {et_(c, r)}') + f'よって $A = {A}$ なので'
            bad_p = f"{co(A, 'x')}{E}"
        rhs = et_(c, r)
        dy0, dy1 = (0, A if kind == 'res' else 0)
    elif kind == 'two':
        m = nz(rng, -3, 3)
        u, v, B = (nz(rng, -2, 3), rng.randint(-3, 3), nz(rng, -3, 3))
        k = m * m + p * m + q
        if q == 0 or k == 0 or abs(k * B) > 20 or (abs(p * u + q * v) > 20):
            raise Retry
        rhs = add(co(q * u, 'x'), str(p * u + q * v), et_(k * B, m))
        yp = add(co(u, 'x'), str(v), et_(B, m))
        y0 += v + B
        y1 += u + m * B
        dy0, dy1 = (v + B, u + m * B)
        E = ex(m, 'x')
        lin_ = add(co(q * u, 'x'), str(p * u + q * v))
        why = f'右辺は，1次式 ${lin_}$ と ${et_(k * B, m)}$ の和なので，$\\,{Y} = ax + b + A{E}$ とおく．'.replace('$\\,', '$')
        s = dm(f"{Y}' = a {('+' if m > 0 else '-')} {('' if abs(m) == 1 else abs(m))}A{E},\\qquad {Y}'' = {co(m * m, 'A')}{E}") + '左辺に代入して整理すると' + dm(f"{co(q, 'ax')} + ({add(co(p, 'a') if p else '0', co(q, 'b'))}) {('+' if k > 0 else '-')} {co(abs(k), 'A')}{E} = {rhs}") + '両辺の $x$ の係数，定数項，$' + E + '$ の係数をくらべて' + dm(f"{co(q, 'a')} = {q * u},\\quad {add(co(p, 'a') if p else '0', co(q, 'b'))} = {p * u + q * v},\\quad {co(k, 'A')} = {k * B}") + f'よって $a = {u}$，$b = {v}$，$A = {B}$ なので'
        bad_p = add(co(u, 'x'), str(v), et_(-B, m))
    else:
        m = 0 if kind == 'trig' else rng.choice([-2, -1, 1, 2])
        w2 = rng.randint(1, 3)
        al, be = (m * m - w2 * w2 + p * m + q, 2 * m * w2 + p * w2)
        u, v = (rng.randint(-3, 3), rng.randint(-3, 3))
        cC, cS = (u * al + v * be, v * al - u * be)
        if (cC == 0) == (cS == 0) or max(abs(cC), abs(cS)) > 30 or (p, q, cC, cS) == (-5, 6, 0, 10):
            raise Retry
        CC, SS, E = (f'\\cos {ang(w2)}', f'\\sin {ang(w2)}', ex(m, 'x') if m else '')
        tg = lambda x, z: add(co(x, CC) if x else '0', co(z, SS) if z else '0')
        ptg = lambda x, z: tg(x, z) if not m else f'{co(x, E)}{CC}' if not z else f'{co(z, E)}{SS}' if not x else f'{E}({tg(x, z)})'
        rhs, yp = (ptg(cC, cS), ptg(u, v))
        y0 += u
        y1 += m * u + w2 * v
        dy0, dy1 = (u, m * u + w2 * v)
        AB = lambda x, z: add(co(x, 'A') if x else '0', co(z, 'B') if z else '0')
        br = (lambda t: f'{E}\\left\\{{{t}\\right\\}}') if m else lambda t: t
        pr = lambda t: f'({t})' if ' ' in t else t
        two_ = lambda x, z: br(f'{pr(x)}{CC} + {pr(z)}{SS}'.replace('+ -', '- '))
        D1 = (AB(m, w2), AB(-w2, m))
        DD = (AB(m * m - w2 * w2, 2 * m * w2), AB(-2 * m * w2, m * m - w2 * w2))
        why = f"右辺の形から，${Y} = {E}{('(' if m else '')}A{CC} + B{SS}{(')' if m else '')}$ とおく．"
        s = dm(f"{Y}' = {two_(*D1)}") + dm(f"{Y}'' = {two_(*DD)}") + f'左辺に代入して，${CC}$ と ${SS}$ についてまとめると' + dm(f'{two_(AB(al, be), AB(-be, al))} = {rhs}') + '両辺の係数をくらべて' + dm(f'{AB(al, be)} = {cC},\\qquad {AB(-be, al)} = {cS}') + f'これを解くと $A = {u}$，$B = {v}$ なので'
        bad_p = ptg(v, u) if (u, v) != (v, u) else ptg(-u, -v)
    if abs(y0) > 9 or abs(y1) > 12:
        raise Retry
    gen = add(h('C_{1}', 'C_{2}'), yp)
    fin = add(h(c1, c2), yp)
    if ty == 'dbl' and kind == 'dbl':
        fin = f"({add(str(c1), co(c2, 'x'), co(A, 'x^{2}'))}){E}"
    e0, e1 = (add(c0, str(dy0)), add(cs, str(dy1)))
    st = '次の微分方程式について，問いに答えよ．' + dm(f'{lhs} = {rhs}') + '(1) 右辺を $0$ とした方程式の一般解を求めよ．' + BR + '(2) 与えられた方程式の解を1つ求めよ．' + BR + f"(3) 初期条件 $y(0) = {y0}$，$y'(0) = {y1}$ をみたす解を求めよ．"
    chq = add(f'{L}^{{2}}', co(p, L) if p else '0', str(q))
    sol = ['(1) 特性方程式は' + dm(f'{chq} = 0') + 'なので' + dm(root) + 'よって，一般解は($C_{1}$，$C_{2}$ は任意定数)' + dm(f"y = {h('C_{1}', 'C_{2}')}"), '(2) ' + why + s + dm(f'{Y} = {yp}'), '(3) 与えられた方程式の一般解は，(1) と (2) の和で' + dm(f'y = {gen}') + "である．$y(0)$ と $y'(0)$ を計算して，初期条件を使うと" + dm(f'{e0} = {y0},\\qquad {e1} = {y1}') + f'これを解くと $C_{{1}} = {c1}$，$C_{{2}} = {c2}$ なので，求める解は' + dm(f'y = {fin}')]
    A = [f"y = {h('C_{1}', 'C_{2}')}", f'y = {yp}', f'y = {fin}']
    return mk('2階の微分方程式の初期値問題', '標準', st, an(*A), three(A, [(f'y = {x}', '$x = 0$ を代入して，初期条件と微分方程式をみたすか確かめよう．') for x in (add(h(-c1, c2), yp), add(h(c1, -c2), yp), add(h(c1, c2), bad_p), h(c1, c2))]), ['(2) 右辺と同じ形の関数が (1) の解にふくまれるときは，$x$ や $x^{2}$ をかけた形でおく．', '(3) 初期条件は，(1) と (2) をたした一般解に使う．'], sol, rng, {'kind': kind, 'p': p, 'q': q, 'y0': y0, 'y1': y1})

EXI = 'この曲線は，端のない閉じた曲線(楕円または円)なので，連続な関数は必ず最大値と最小値をとり，それは上で求めた点のどれかである．'

def g_lag(rng):
    kind = rng.choice(['xy', 'sym', 'sym', 'lin'])
    pm = lambda a, b, s=1: f"\\left(\\pm {a},\\ {chr(92) + ('pm' if s > 0 else 'mp')} {b}\\right)"
    if kind == 'xy':
        m, n = rng.sample([1, 2, 3, 4], 2)
        k = rng.choice([1, 1, 2, 3])
        d = math.gcd(m, n)
        if d > 1:
            raise Retry
        t = rng.choice([1, 1, 4])
        z = int(math.isqrt(t))
        gt, c = (add(trm(m * m, 'x^{2}'), trm(n * n, 'y^{2}')), 2 * m * m * n * n * t)
        ft, M = (trm(k, 'xy'), k * m * n * t)
        rel = f"{trm(m * m, 'x^{2}')} = {trm(n * n, 'y^{2}')}"
        e1, e2 = (f"{trm(k, 'y')} = 2{L} \\cdot {trm(m * m, 'x')}", f"{trm(k, 'x')} = 2{L} \\cdot {trm(n * n, 'y')}")
        el = f'①の両辺に $x$，②の両辺に $y$ をかけると，左辺はどちらも ${ft}$ になる．' + dm(f"2{L} \\cdot {trm(m * m, 'x^{2}')} = 2{L} \\cdot {trm(n * n, 'y^{2}')}") + f'${L} = 0$ とすると $x = y = 0$ となり，条件をみたさない．よって ${L} \\neq 0$ で' + dm(rel)
        x0, y0 = (n * z, m * z)
        sub = f'これを条件 ${gt} = {c}$ に代入すると' + dm(f"{trm(2 * m * m, 'x^{2}')} = {c}") + f'なので，$x^{{2}} = {x0 * x0}$，$y^{{2}} = {y0 * y0}$ である．候補の点は' + dm(jn([pm(x0, y0), pm(x0, y0, -1)])) + f'(それぞれ複号同順)で，${ft}$ の値は，順に ${M}$，${-M}$ である．'
        hi, lo = ((M, pm(x0, y0)), (-M, pm(x0, y0, -1)))
    elif kind == 'sym':
        a = rng.choice([1, 1, 2, 3])
        B = rng.choice([v for v in range(-2 * a + 1, 2 * a) if v])
        s1, s2 = (2 * a + B, 2 * a - B)
        c = rng.choice([v for v in range(2, 25) if v % (s1 * s2 // math.gcd(s1, s2)) == 0] or [0])
        if not c:
            raise Retry
        gt = add(trm(a, 'x^{2}'), trm(B, 'xy'), trm(a, 'y^{2}'))
        u1, u2 = (F(c, s1), F(c, s2))
        f2 = rng.random() < 0.5
        ft = 'x^{2} + y^{2}' if f2 else 'xy'
        rel = 'x^{2} = y^{2}'
        gx, gy = (f"({add(trm(2 * a, 'x'), trm(B, 'y'))})", f"({add(trm(B, 'x'), trm(2 * a, 'y'))})")
        e1, e2 = (f"{('2x' if f2 else 'y')} = {L}{gx}", f"{('2y' if f2 else 'x')} = {L}{gy}")
        m1, m2 = ('y', 'x') if f2 else ('x', 'y')
        el = f"①の両辺に ${m1}$，②の両辺に ${m2}$ をかけると，左辺はどちらも ${('2xy' if f2 else 'xy')}$ になるので" + dm(f'{L} {m1}{gx} = {L} {m2}{gy}') + f'${L} = 0$ とすると $x = y = 0$ となり，条件をみたさない．よって ${L} \\neq 0$ で，両辺を ${L}$ でわって整理すると' + dm(rel)
        sub = 'よって，$y = x$ または $y = -x$ である．' + BR + f'・$y = x$ のとき，条件 ${gt} = {c}$ は' + dm(f"{trm(s1, 'x^{2}')} = {c}") + ('となる．' if s1 == 1 else f'となるので，$x^{{2}} = {dfr(u1)}$ である．') + BR + '・$y = -x$ のとき，条件は' + dm(f"{trm(s2, 'x^{2}')} = {c}") + ('となる．' if s2 == 1 else f'となるので，$x^{{2}} = {dfr(u2)}$ である．') + BR + '候補の点は'
        P1, P2 = (pm(rq(u1), rq(u1)), pm(rq(u2), rq(u2), -1))
        v1, v2 = (2 * u1, 2 * u2) if f2 else (u1, -u2)
        sub += dm(jn([P1, P2])) + f'(それぞれ複号同順)で，${ft}$ の値は，順に ${dfr(v1)}$，${dfr(v2)}$ である．'
        hi, lo = ((v1, P1), (v2, P2)) if v1 > v2 else ((v2, P2), (v1, P1))
        M = v1
    else:
        p, q = rng.choice([(1, 2), (2, 1), (1, 3), (3, 1), (1, 4), (4, 1), (2, 3), (3, 2)])
        x0, y0 = (rng.randint(1, 3), nz(rng, -3, 3))
        al, be = (p * x0, q * y0)
        g = math.gcd(al, be)
        al, be = (al // g, be // g)
        c, M = (p * x0 * x0 + q * y0 * y0, al * x0 + be * y0)
        gt, ft = (add(trm(p, 'x^{2}'), trm(q, 'y^{2}')), add(trm(al, 'x'), trm(be, 'y')))
        r = F(y0, x0)
        rel = f"y = {trm(r, 'x')}"
        e1, e2 = (f"{al} = 2{L} \\cdot {trm(p, 'x')}", f"{be} = 2{L} \\cdot {trm(q, 'y')}")
        el = f'①，②より ${L} \\neq 0$ で' + dm(f"x = \\dfrac{{{al}}}{{{2 * p}{L}}},\\qquad y = {('-' if be < 0 else '')}\\dfrac{{{abs(be)}}}{{{2 * q}{L}}}") + f'なので，$y$ を $x$ でわると ${L}$ が消えて' + dm(rel)
        P = [(x0, y0), (-x0, -y0)]
        sub = f'これを条件 ${gt} = {c}$ に代入すると' + dm(f"{add(trm(p, 'x^{2}'), trm(q * r * r, 'x^{2}'))} = {c}") + f'なので，$x^{{2}} = {x0 * x0}$ である．候補の点は ${xy(P[0])}$，${xy(P[1])}$ で，${ft}$ の値は，順に ${M}$，${-M}$ である．'
        hi, lo = ((M, xy(P[0])), (-M, xy(P[1])))
    st = f'$x$，$y$ が条件 ${gt} = {c}$ をみたすとき，関数 $f(x,\\ y) = {ft}$ の最大値と最小値を，ラグランジュの未定乗数法で求めたい．次の問いに答えよ．' + BR + f'(1) 最大・最小となる点で $x$，$y$ がみたす関係式を，未定乗数 ${L}$ を消去して求めよ．' + BR + '(2) $f(x,\\ y)$ の最大値と最小値，およびそのときの $x$，$y$ の値を求めよ．'
    T = lambda h_, l_: f'\\text{{最大値}}\\ {dfr(h_[0])}\\ {h_[1]},\\ \\text{{最小値}}\\ {dfr(l_[0])}\\ {l_[1]}'
    sol = [f'(1) $g(x,\\ y) = {gt} - {c}$ とおくと，最大・最小となる点では，ある定数 ${L}$ があって $f_{{x}} = {L} g_{{x}}$，$f_{{y}} = {L} g_{{y}}$ が成り立つ．つまり' + dm(f'{e1}\\quad \\cdots \\text{{①}}') + dm(f'{e2}\\quad \\cdots \\text{{②}}'), el, '(2) ' + sub, EXI + 'よって' + dm(T(hi, lo))]
    A = [rel, T(hi, lo)]
    dbl = lambda t: (2 * t[0], t[1])
    return mk('曲線の上での最大・最小', '標準', st, an(*A), three(A, [(T((hi[0], lo[1]), (lo[0], hi[1])), '求めた点を関数に代入して確かめよう．'), (T(dbl(hi), dbl(lo)), '求めた点を関数に代入して確かめよう．'), (T(hi, (F(0), lo[1])), '候補の点のすべてで，関数の値を計算しよう．'), (T((hi[0] + 1, hi[1]), lo), '求めた点を関数に代入して確かめよう．')]), [f'(1) $f_{{x}} = {L} g_{{x}}$，$f_{{y}} = {L} g_{{y}}$ の2つの式から ${L}$ を消去する．', '(2) (1) の関係式と条件の式を連立する．'], sol, rng, {'kind': kind})

def g_err(rng):
    kind = rng.choice(['sqrt', 'sqrt', 'cbrt', 'cbrt', 'log', 'isq', 'exp'])
    B = '(1 + x)'
    pw_ = lambda n, d: f"{B}^{{{('-' if n < 0 else '')}\\frac{{{abs(n)}}}{{{d}}}}}"
    pt = lambda n, d: pw_(n, d).replace('x', '\\theta x')
    if kind in ('sqrt', 'cbrt', 'isq'):
        N, d = (-1, 2) if kind == 'isq' else (1, 2 if kind == 'sqrt' else 3)
        a = F(N, d)
        c1, c2, c3 = (a, a * (a - 1), a * (a - 1) * (a - 2))
        f = {'sqrt': '\\sqrt{1 + x}', 'cbrt': '\\sqrt[3]{1 + x}', 'isq': '\\dfrac{1}{\\sqrt{1 + x}}'}[kind]
        ds = [co(c, pw_(N - (i + 1) * d, d)) for i, c in enumerate((c1, c2, c3))]
        d3 = co(c3, pt(N - 3 * d, d))
        c0 = F(1)
        n = rng.randint(2, 10) if kind != 'cbrt' else rng.randint(2, 5)
        e = rng.choice([1, 1, 2, 3])
        h = F(e, n ** d)
        if h > F(1, 4) or (kind == 'isq' and n > 5):
            raise Retry
        num = n ** d + e
        mul_ = F(1, n) if kind == 'isq' else F(n)
        s0 = {'sqrt': f'\\sqrt{{{num}}}', 'cbrt': f'\\sqrt[3]{{{num}}}', 'isq': f'\\dfrac{{1}}{{\\sqrt{{{num}}}}}'}[kind]
        how = f"${s0} = {dfr(mul_)}{f.replace('x', dfr(h))}$"
        less = f'$x > 0$，$0 < \\theta < 1$ より $1 + \\theta x > 1$ なので，$0 < {pt(N - 3 * d, d)} < 1$ である．'
    elif kind == 'log':
        c0, c1, c2, c3 = (F(0), F(1), F(-1), F(2))
        f = '\\log(1 + x)'
        ds = ['\\dfrac{1}{1 + x}', '-\\dfrac{1}{(1 + x)^{2}}', '\\dfrac{2}{(1 + x)^{3}}']
        d3 = '\\dfrac{2}{(1 + \\theta x)^{3}}'
        h, mul_ = (F(rng.choice([1, 1, 2, 3]), rng.choice([4, 5, 10, 20])), F(1))
        if h > F(1, 4):
            raise Retry
        s0, how = (f'\\log {dfr(1 + h)}', f'${chr(92)}log {dfr(1 + h)} = \\log\\left(1 + {dfr(h)}\\right)$')
        less = '$x > 0$，$0 < \\theta < 1$ より $1 + \\theta x > 1$ なので，$0 < \\dfrac{1}{(1 + \\theta x)^{3}} < 1$ である．'
    else:
        c0, c1, c2, c3 = (F(1), F(-1), F(1), F(-1))
        f, ds, d3 = ('e^{-x}', ['-e^{-x}', 'e^{-x}', '-e^{-x}'], '-e^{-\\theta x}')
        h, mul_ = (F(1, rng.choice([4, 5, 8, 10, 20])), F(1))
        s0 = f'\\dfrac{{1}}{{\\sqrt[{h.denominator}]{{e}}}}'
        how = f'${s0} = e^{{-\\frac{{1}}{{{h.denominator}}}}}$'
        less = '$x > 0$，$0 < \\theta < 1$ より $-\\theta x < 0$ なので，$0 < e^{-\\theta x} < 1$ である．'
    K = abs(c3) / 6
    poly = add(dfr(c0) if c0 else '0', trm(c1, 'x'), trm(c2 / 2, 'x^{2}'))
    P = c0 + c1 * h + c2 / 2 * h * h
    ap, er = (mul_ * P, mul_ * K * h ** 3)
    if ap.denominator > 60000 or er.denominator > 3 * 10 ** 7:
        raise Retry
    st = f'$x > 0$ とし，$f(x) = {f}$ とする．マクローリンの定理より，$0 < \\theta < 1$ をみたす $\\theta$ があって' + dm("f(x) = f(0) + f'(0)x + \\dfrac{f''(0)}{2}x^{2} + R,\\qquad R = \\dfrac{f'''(\\theta x)}{6}x^{3}") + 'が成り立つ．次の問いに答えよ．' + BR + "(1) $f'(x)$，$f''(x)$，$f'''(x)$ を求めよ．" + BR + f"(2) $f(x) = {poly} + R$ となることを示し，さらに $|R| < {trm(K, 'x^{3}')}$ であることを示せ．" + BR + f'(3) (2) を用いて ${s0}$ の近似値を分数で求め，その誤差がどのような値より小さいといえるかを，分数で答えよ．'
    A1 = f"f'(x) = {ds[0]},\\ f''(x) = {ds[1]},\\ f'''(x) = {ds[2]}"
    A3 = lambda a_, e_: f'{s0} \\fallingdotseq {dfr(a_)},\\ \\text{{誤差は}}\\ {dfr(e_)}\\ \\text{{より小さい}}'
    A = [A1, f"|R| < {trm(K, 'x^{3}')}", A3(ap, er)]
    vals = add(dfr(c0) if c0 else '0', f"{('-' if c1 < 0 else '')}{('' if abs(c1) == 1 else dfr(abs(c1)) + chr(92) + 'cdot ')}{dfr(h)}", f"{('-' if c2 < 0 else '')}{dfr(abs(c2) / 2)} \\cdot \\left({dfr(h)}\\right)^{{2}}")
    sol = ['(1) くり返し微分すると' + dm(f"f'(x) = {ds[0]},\\qquad f''(x) = {ds[1]}") + dm(f"f'''(x) = {ds[2]}"), f"(2) $x = 0$ を代入すると，$f(0) = {dfr(c0)}$，$f'(0) = {dfr(c1)}$，$f''(0) = {dfr(c2)}$ なので" + dm(f'f(x) = {poly} + R') + "となる．また，$R = \\dfrac{f'''(\\theta x)}{6}x^{3}$ に (1) の結果を代入すると" + dm(f'R = \\dfrac{{1}}{{6}} \\cdot \\left({d3}\\right)x^{{3}}'), less + 'よって' + dm(f"|R| < \\dfrac{{1}}{{6}} \\cdot {dfr(abs(c3))}x^{{3}} = {trm(K, 'x^{3}')}" if abs(c3) != 1 else f"|R| < {trm(K, 'x^{3}')}"), f'(3) {how} なので，(2) の式で $x = {dfr(h)}$ とする．近似値は' + dm(f'{vals} = {dfr(P)}') + (f'を ${dfr(mul_)}$ 倍して' + dm(f'{s0} \\fallingdotseq {dfr(mul_)} \\cdot {dfr(P)} = {dfr(ap)}') if mul_ != 1 else 'である．'), '誤差は $|R|$' + (f' の ${dfr(mul_)}$ 倍' if mul_ != 1 else ' ') + 'なので，(2) の不等式より' + dm(f"{('' if mul_ == 1 else dfr(mul_))}|R| < {('' if mul_ == 1 else dfr(mul_) + chr(92) + 'cdot ')}{dfr(K)} \\cdot \\left({dfr(h)}\\right)^{{3}} = {dfr(er)}") + 'よって' + dm(A3(ap, er))]
    return mk('マクローリン展開の剰余項と近似値の誤差', '標準', st, an(*A), three(A, [(A3(mul_ * (P - c2 * h * h), er), '$x^{2}$ の項の符号を確かめよう．'), (A3(mul_ * (P + c2 / 2 * h * h), er), "$x^{2}$ の係数は $\\dfrac{f''(0)}{2}$ である．"), (A3(ap, 6 * er), '$R$ の式の $\\dfrac{1}{6}$ を忘れていないか確かめよう．'), (A3(ap, er / 2), '$R$ の式への代入を確かめよう．')]), ["(2) $0 < \\theta < 1$ から，$f'''(\\theta x)$ の大きさの範囲を考える．", '(3) $x$ が小さい数になるように，式を変形する．'], sol, rng, {'kind': kind, 'h': float(h), 'mul': float(mul_)})

_m, _d, _s = ('偏微分・重積分', '微分方程式', '級数')

PD = with_answer_fig([PT('cu_ext3', '2変数の3次関数の停留点と極値', often(g_ext, 80), _m), PT('cu_lag', '曲線の上での最大・最小(ラグランジュの未定乗数法)', often(g_lag, 60), _m), PT('cu_quad', '平行四辺形・楕円の上の2重積分', often(g_quad, 60), _m), PT('cu_dint', '誘導つきの2重積分(順序の変更・極座標・絶対値)', often(g_dint, 60), _m)], {'cu_quad': f_quad, 'cu_dint': f_dint})

ODE = [PT('cu_ivp', '2階の微分方程式の初期値問題', often(g_ivp, 400), _d)]

SER = [PT('cu_err', 'マクローリン展開の剰余項と近似値の誤差', often(g_err, 80), _s)]
