# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import itertools
import math
import random

from .ex_core import Retry
from .hen_book import trm
from .hen_book11 import op
from .hen_book2 import PT
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .lx_book import cv, mt
from .ml_book import co, often, pn
from .ny_book import BR
from .vb_book import add


AR = '\\longrightarrow '

def aug8(M):
    return '\\left(\\begin{array}{cccc|cccc} ' + ' \\\\ '.join((' & '.join(map(str, r)) for r in M)) + ' \\end{array}\\right)'

def elim(M, cols, back=False):
    M, out = ([list(r) for r in M], [])
    for j in cols:
        w = []
        for i in range(j) if back else range(j + 1, 4):
            c = -M[i][j]
            if c:
                M[i] = [x + c * y for x, y in zip(M[i], M[j])]
                w.append(op(i + 1, j + 1, c))
        if w:
            out.append(('．'.join(w) + '．', [list(r) for r in M]))
    return out

@functools.lru_cache(None)
def _inv4_bank():
    r, out, seen = (random.Random(20261234), [], set())
    while len(out) < 400:
        L_ = [[1 if i == j else r.choice([-2, -1, 0, 1, 1, 2]) if j < i else 0 for j in range(4)] for i in range(4)]
        U = [[1 if i == j else r.choice([-2, -1, 0, 1, 1, 2]) if j > i else 0 for j in range(4)] for i in range(4)]
        A = [[sum((L_[i][k] * U[k][j] for k in range(4))) for j in range(4)] for i in range(4)]
        if max((abs(x) for q in A for x in q)) > 4 or sum((q.count(0) for q in A)) > 4 or tuple(map(tuple, A)) in seen:
            continue
        M = [q + [int(i == k) for k in range(4)] for i, q in enumerate(A)]
        S1 = elim(M, (0, 1, 2))
        S2 = elim(S1[-1][1], (3, 2, 1), True) if len(S1) == 3 else []
        if len(S1) < 3 or len(S2) < 2 or max((abs(x) for _, Q in S1 + S2 for q in Q for x in q)) > 7:
            continue
        inv = [q[4:] for q in S2[-1][1]]
        if max((abs(x) for q in inv for x in q)) > 5:
            continue
        seen.add(tuple(map(tuple, A)))
        out.append((A, S1, S2, inv, M))
    return out

def g_inv4(rng):
    A, S1, S2, inv, M = rng.choice(_inv4_bank())
    i0 = rng.randrange(4)
    a0 = A[i0][3]
    B = [[(A[i][j], 0) if (i, j) != (i0, 3) else (0, 1) for j in range(4)] for i in range(4)]
    st4 = []
    for j in range(3):
        for i in range(j + 1, 4):
            c = -B[i][j][0]
            if c:
                B[i] = [(x[0] + c * y[0], x[1] + c * y[1]) for x, y in zip(B[i], B[j])]
        st4.append([list(q) for q in B])
    k, c = (B[3][3][1], B[3][3][0])
    if k == 0 or abs(k) > 2 or F(-c, k).denominator > 1:
        raise Retry
    e = lambda t: add(co(t[1], 'a') if t[1] else '', str(t[0]) if t[0] else '') or '0'
    al = -c // k
    dt = e((c, k))
    vm = lambda Q: '\\begin{vmatrix} ' + ' \\\\ '.join((' & '.join((e(t) for t in q)) for q in Q)) + ' \\end{vmatrix}'
    Aa = '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join(('a' if (i, j) == (i0, 3) else str(A[i][j]) for j in range(4))) for i in range(4))) + ' \\end{pmatrix}'
    x = [rng.choice([-2, -1, 0, 1, 2, 3]) for _ in range(4)]
    b = [sum((p * q for p, q in zip(r_, x))) for r_ in A]
    if x.count(0) > 1 or max(map(abs, b)) > 12:
        raise Retry
    xs = cv(['x_{1}', 'x_{2}', 'x_{3}', 'x_{4}'])
    st = f'$a$ を実数の定数とし，行列 $A$ を' + dm(f'A = {Aa}') + 'とする．次の問いに答えよ．' + BR + '(1) $A$ の行列式の値を $a$ で表し，$A$ が正則であるための $a$ の条件を求めよ．' + BR + f'(2) $a = {a0}$ のとき，$A$ の逆行列 $A^{{-1}}$ を求めよ．' + BR + f'(3) $a = {a0}$ のとき，(2) の結果を用いて，次の連立1次方程式を解け．' + dm(f'A{xs} = {cv(b)}')
    ops = [t for t, _ in S1]
    sol = ['(1) ある行に，ほかの行の何倍かを加えても，行列式の値は変わらない．第1列から順に，対角成分より下を $0$ にする．' + dm(f'|A| = {vm([[(A[i][j], 0) if (i, j) != (i0, 3) else (0, 1) for j in range(4)] for i in range(4)])}') + ''.join((t + dm(f'= {vm(Q)}') for t, Q in zip(ops, st4))) + f'対角成分より下がすべて $0$ なので，行列式は対角成分の積になる．' + dm(f"|A| = 1 \\cdot 1 \\cdot 1 \\cdot {('(' + dt + ')' if ' ' in dt or dt[0] == '-' else dt)} = {dt}") + f'$A$ が正則であるのは $|A| \\neq 0$ のときなので，条件は $a \\neq {al}$ である．', f'(2) $a = {a0}$ のとき，(1) より $|A| = {c + k * a0}$ なので，$A$ は正則である．$A$ の右に単位行列 $E$ をならべ，左側が $E$ になるように行の基本変形をする．' + dm(aug8(M)) + ''.join((t + dm(AR + aug8(Q)) for t, Q in S1)) + '対角成分がすべて $1$ になったので，次は，第4列から順に，対角成分より上を $0$ にする．' + BR + ''.join((t + dm(AR + aug8(Q)) for t, Q in S2)) + '左側が $E$ になったので，右側が逆行列である．' + dm(f'A^{{-1}} = {mt(inv)}'), '(3) 両辺に左から $A^{-1}$ をかけると' + dm(f'{xs} = A^{{-1}}{cv(b)} = {mt(inv)}{cv(b)} = {cv(x)}') + '(検算) もとの連立方程式に代入すると，4つの式がすべて成り立つ．']
    T = lambda v: ',\\ '.join((f'x_{{{i + 1}}} = {q}' for i, q in enumerate(v)))
    bad = [(T([-q for q in x]), '符号を確かめよう．'), (T(x[::-1]), '成分の順を確かめよう．'), (T([q + (i == 0) for i, q in enumerate(x)]), 'もとの式に代入して確かめよう．'), (T([q - (i == 3) for i, q in enumerate(x)]), 'もとの式に代入して確かめよう．')]
    return mk_('4次の行列の正則の条件と逆行列', st, [f'|A| = {dt},\\ a \\neq {al}', f'A^{{-1}} = {mt(inv)}', T(x)], bad, ['(1) 行の基本変形で，対角成分より下を $0$ にする．', '(2) $(A\\ |\\ E)$ を $(E\\ |\\ A^{-1})$ に変形する．', '(2) 答えと $A$ をかけて，$E$ になるか確かめる．'], sol, rng, {'a': a0})

def lf(*cs, v=('x', 'y')):
    return add(*[trm(c, s) for c, s in zip(cs, v) if c], str(cs[2]) if len(cs) > 2 and cs[2] else '') or '0'

def sh(v, p):
    return add(v, str(-p)) if p else v

def pw_(t, n):
    return t if n == 1 else (t if len(t) == 1 else f'({t})') + f'^{{{n}}}'

def g_shift(rng):
    kind = rng.choice(['conic', 'conic', 'fac', 'fac', 'par'])
    if kind == 'par':
        a, b, k = (rng.choice([1, 1, 2, -1]), rng.choice([1, 1, -1, 2]), rng.choice([1, 2, 2, 3]))
        c1, c2 = (rng.randint(-3, 3), rng.randint(-3, 3))
        K, M = (a * k + b, a * c2 + b * c1)
        if K == 0 or math.gcd(a, b) != 1 or c2 == k * c1 or (a == -b and k == -1):
            raise Retry
        g = math.gcd(K, M)
        K1, M1 = (K // g, M // g)
        if K1 < 0:
            raise Retry
        P, R = (F(k, g * K1), (c2 - F(k * M1, K1)) / g)
        R1 = R / K1
        if R == 0 or abs(K1) > 3 or max((x.denominator for x in (P, R1))) > 9:
            raise Retry
        us = [F(s - M1, K1) for s in (1, -1) if (s - M1) % K1 == 0]
        if not us:
            raise Retry
        u0 = int(rng.choice(us))
        x0 = rng.choice([0, 1, -1])
        if (u0 - a * x0) % b or k * u0 + c2 == 0:
            raise Retry
        y0 = (u0 - a * x0) // b
        if abs(y0) > 5:
            raise Retry
        U = lf(a, b)
        ex = lambda t, c: add(t, str(c)) if c else t
        num, den = (lf(a, b, c1), lf(k * a, k * b, c2))
        D = math.lcm(P.denominator, R1.denominator)
        D = D if R1 > 0 else -D
        pu, r1 = (int(D * P), int(D * R1))
        Kt = ex(co(K1, 'u'), M1)
        Lt = ex(lf(K1 * a, K1 * b), M1)
        lhs = lambda cc: add(co(r1, f'\\log|{Lt}|'), lf(pu * a - D, pu * b)) + f' = {cc}'
        if pu * a - D == 0 and pu * b == 0:
            raise Retry
        c0 = (pu * a - D) * x0 + pu * b * y0
        frac = f'\\dfrac{{{num}}}{{{den}}}'
        st = '微分方程式' + dm(f'\\dfrac{{dy}}{{dx}} = {frac}\\qquad \\cdots ①') + 'について，次の問いに答えよ．' + BR + f'(1) $u = {U}$ とおくとき，$\\dfrac{{du}}{{dx}}$ を $u$ の式で表せ．' + BR + '(2) ①の一般解を求めよ．ただし，任意定数を $C$ とし，$x$，$y$ の関係式の形で答えてよい．' + BR + f'(3) ①の解のうち，$x = {x0}$ のとき $y = {y0}$ となるものを求めよ．'
        ru = f"\\dfrac{{{ex('u', c1)}}}{{{ex(co(k, 'u'), c2)}}}"
        gk = Kt if g == 1 else f'{g}({Kt})' if M1 else co(g * K1, 'u')
        rhs = f"\\dfrac{{{gk}}}{{{ex(co(k, 'u'), c2)}}}"
        sol = [f'(1) 分母の $x$，$y$ の係数は，分子の' + ('係数と同じ' if k == 1 else f'係数の ${k}$ 倍') + f'なので，$u = {U}$ とおくと，①の右辺は $u$ だけの式 ${ru}$ になる．$u$ を $x$ で微分すると' + dm(f"\\dfrac{{du}}{{dx}} = {add(str(a), co(b, chr(92) + 'dfrac{dy}{dx}'))} = {add(str(a), co(b, ru))} = {rhs}"), f'(2) (1) は変数分離形なので' + dm(f"\\int \\dfrac{{{ex(co(k, 'u'), c2)}}}{{{gk}}}\\,du = \\int dx") + '左辺の分数を，わり算をして直すと' + dm(f"\\int \\left({add(dfr(P), '-' + _fr(-R, Kt) if R < 0 else _fr(R, Kt))}\\right)du = \\int dx") + 'よって，$c$ を定数として' + dm(f"{add(co(P, 'u'), co(R1, f'{chr(92)}log|{Kt}|'))} = x + c") + (f'両辺に ${D}$ をかけ，' if D != 1 else '') + f'$u = {U}$ を代入して整理すると' + dm(f"{lhs('C')}") + (f"(${co(D, 'c')}$" if D != 1 else '($c$') + ' をあらためて $C$ とおいた．)' + BR + f'なお，$u$ が一定で ${Kt} = 0$ となるとき，つまり直線 ${Lt} = 0$ も①の解であるが，上の式にはふくまれない．', f'(3) (2) の式に $x = {x0}$，$y = {y0}$ を代入すると，$|{Lt}| = 1$ で，$\\log 1 = 0$ なので' + dm(f'C = {c0}') + 'よって' + dm(lhs(c0))]
        ans = [f'\\dfrac{{du}}{{dx}} = {rhs}', lhs('C'), lhs(c0)]
        bad = [(lhs(c0 + 1), '$x$，$y$ の値を代入して確かめよう．'), (lhs(-c0 if c0 else 2), '符号を確かめよう．'), (lhs(c0 - 2), '$x$，$y$ の値を代入して確かめよう．'), (lhs(c0 + 3), '計算を確かめよう．')]
        return mk_('平行移動や置きかえで解く微分方程式', st, ans, bad, ['(1) $\\dfrac{du}{dx}$ に，①の右辺を代入する．', '(2) 変数分離形になる．分子の次数を下げてから積分する．'], sol, rng, {'kind': kind, 'co': (a, b, c1, k * a, k * b, c2)})
    p, q = (rng.choice([x for x in range(-3, 4)]), rng.choice([x for x in range(-3, 4)]))
    if (p, q) == (0, 0):
        raise Retry
    if kind == 'conic':
        a1, a2, b2 = (rng.choice([1, 2, 3, -1, -2, 4]), rng.choice([1, -1, 2, -2, 3]), rng.choice([1, 2, 3, -1, 4]))
        b1 = -a2
        if a1 * b2 + a2 * a2 == 0 or math.gcd(math.gcd(a1, a2), b2) != 1:
            raise Retry
    else:
        r_, s_ = rng.sample([-3, -2, -1, 1, 2, 3], 2)
        m, n = rng.choice([(1, 2), (2, 1), (1, 3)])
        w = m + n
        la = w // math.gcd(w, m * s_ + n * r_)
        a2, b2 = (-la * (m * s_ + n * r_) // w, la)
        a1, b1 = (-la * r_ * s_, a2 + la * (r_ + s_))
        if b1 == 0 and a2 == 0:
            raise Retry
    if max(map(abs, (a1, b1, a2, b2))) > 7 or a2 == 0 or b1 == 0:
        raise Retry
    c1, c2 = (-(a1 * p + b1 * q), -(a2 * p + b2 * q))
    if max(abs(c1), abs(c2)) > 12 or (c1 == 0 and c2 == 0):
        raise Retry
    frac = f'\\dfrac{{{lf(a1, b1, c1)}}}{{{lf(a2, b2, c2)}}}'
    N, Dn = (lf(a1, b1, v=('X', 'Y')), lf(a2, b2, v=('X', 'Y')))
    ord_ = lambda c, d: add(trm(d, 'v'), str(c)) if c < 0 < d else add(str(c), trm(d, 'v'))
    nv, dv = (ord_(a1, b1), ord_(a2, b2))
    qv = add(trm(b2, 'v^{2}'), trm(a2 - b1, 'v') if a2 - b1 else '', str(-a1))
    vdv = f'-\\dfrac{{{qv}}}{{{dv}}}'
    st = '微分方程式' + dm(f'\\dfrac{{dy}}{{dx}} = {frac}\\qquad \\cdots ①') + 'について，次の問いに答えよ．' + BR + '(1) $x = X + p$，$y = Y + q$($p$，$q$ は定数)とおくとき，①が' + dm(f'\\dfrac{{dY}}{{dX}} = \\dfrac{{{N}}}{{{Dn}}}\\qquad \\cdots ②') + 'となるような $p$，$q$ の値を求めよ．' + BR + '(2) $v = \\dfrac{Y}{X}$ とおくとき，②から，$X\\dfrac{dv}{dX}$ を $v$ の式で表せ．' + BR + '(3) ①の一般解を求めよ．ただし，任意定数を $C$ とし，$x$，$y$ の関係式の形で答えてよい．'
    s1 = '(1) $p$，$q$ は定数なので，$\\dfrac{dy}{dx} = \\dfrac{dY}{dX}$ である．①の右辺に $x = X + p$，$y = Y + q$ を代入したとき，分子と分母の定数の項がどちらも $0$ になればよいので' + dm(f"\\left\\{{\\begin{{aligned}} {lf(a1, b1, c1, v=('p', 'q'))} &= 0 \\\\ {lf(a2, b2, c2, v=('p', 'q'))} &= 0 \\end{{aligned}}\\right.") + f'これを解くと' + dm(f'p = {p},\\qquad q = {q}')
    s2 = '(2) $Y = vX$ の両辺を $X$ で微分すると $\\dfrac{dY}{dX} = v + X\\dfrac{dv}{dX}$ である．②の右辺の分子と分母を $X$ でわると' + dm(f'v + X\\dfrac{{dv}}{{dX}} = \\dfrac{{{nv}}}{{{dv}}}') + 'よって' + dm(f'X\\dfrac{{dv}}{{dX}} = \\dfrac{{{nv}}}{{{dv}}} - v = {vdv}')
    XX, YY = (sh('x', p), sh('y', q))
    px = lambda t: f'({t})' if ' ' in t else t
    if kind == 'conic':
        qf = lambda x, y: add(trm(b2, pw_(y, 2)), co(2 * a2, px(x) + px(y)), trm(-a1, pw_(x, 2)))
        half = f'\\dfrac{{1}}{{2}}\\log\\left|{qv}\\right|'
        fin = f'{qf(XX, YY)} = C'
        s3 = '(3) (2) は変数分離形なので' + dm(f'\\int \\dfrac{{{dv}}}{{{qv}}}\\,dv = -\\int \\dfrac{{dX}}{{X}}') + f"$\\left({qv}\\right)' = {add(trm(2 * b2, 'v'), str(2 * a2))} = 2({add(trm(b2, 'v'), str(a2))})$ なので，左辺は $\\dfrac{{f'(v)}}{{f(v)}}$ の形の積分になり" + dm(f'{half} = -\\log|X| + c\\quad (c \\text{{ は定数}})') + '両辺を2倍して，$\\log|X|$ の項を左辺に移すと' + dm(f'\\log\\left|X^{{2}}\\left({qv}\\right)\\right| = 2c') + f'よって $X^{{2}}\\left({qv}\\right) = C$($C = \\pm e^{{2c}}$)となる．$v = \\dfrac{{Y}}{{X}}$ をもどすと' + dm(f"{qf('X', 'Y')} = C") + f'$X = {XX}$，$Y = {YY}$ をもどすと' + dm(fin) + '($C = 0$ のときも，①の解になる．)'
        wr = [f'{add(trm(b2, pw_(YY, 2)), co(-2 * a2, px(XX) + px(YY)), trm(-a1, pw_(XX, 2)))} = C', f'{add(trm(b2, pw_(YY, 2)), co(2 * a2, px(XX) + px(YY)), trm(a1, pw_(XX, 2)))} = C', f'{add(trm(b2, pw_(YY, 2)), co(a2, px(XX) + px(YY)), trm(-a1, pw_(XX, 2)))} = C']
    else:
        ln = lambda k, x, y: add(y, co(-k, x))
        lin = lambda k: add('v', str(-k))

        def line(k):
            return lf(-k, 1, k * p - q, v=('x', 'y')) if k < 0 else add('y', co(-k, 'x'), str(k * p - q) if k * p - q else '')
        gg = lambda l1, l2: f'({l1})' + (f'^{{{m}}}' if m > 1 else '') + (f'({l2})' + (f'^{{{n}}}' if n > 1 else ''))
        fin = f'{gg(line(r_), line(s_))} = C'
        fq = ('' if b2 == 1 else str(b2)) + f'({lin(r_)})({lin(s_)})'
        lg = lambda c_, k: co(c_, f'\\log|{lin(k)}|')
        s3 = f'(3) (2) は変数分離形で，${qv} = {fq}$ と因数分解できるので' + dm(f'\\int \\dfrac{{{dv}}}{{{fq}}}\\,dv = -\\int \\dfrac{{dX}}{{X}}') + '左辺を部分分数に分解すると' + dm(f'\\dfrac{{{dv}}}{{{fq}}} = \\dfrac{{1}}{{{w}}}\\left(\\dfrac{{{m}}}{{{lin(r_)}}} + \\dfrac{{{n}}}{{{lin(s_)}}}\\right)') + 'なので，積分して' + dm(f'\\dfrac{{1}}{{{w}}}\\left({add(lg(m, r_), lg(n, s_))}\\right) = -\\log|X| + c\\quad (c \\text{{ は定数}})') + f'両辺を ${w}$ 倍して，$\\log|X|$ の項を左辺に移すと' + dm(f'\\log\\left|X^{{{w}}}{gg(lin(r_), lin(s_))}\\right| = {w}c') + f'よって $X^{{{w}}}{gg(lin(r_), lin(s_))} = C$($C = \\pm e^{{{w}c}}$)となる．$v = \\dfrac{{Y}}{{X}}$ をもどすと' + dm(f"{gg(ln(r_, 'X', 'Y'), ln(s_, 'X', 'Y'))} = C") + f'$X = {XX}$，$Y = {YY}$ をもどすと' + dm(fin) + '($C = 0$ のときも，①の解になる．)'
        g2 = lambda l1, l2: f'({l1})' + (f'^{{{n}}}' if n > 1 else '') + (f'({l2})' + (f'^{{{m}}}' if m > 1 else ''))
        wr = [f'{g2(line(r_), line(s_))} = C', f'{gg(line(-r_), line(-s_))} = C', f'({line(r_)})({line(s_)}) = C']
    ans = [f'p = {p},\\ q = {q}', f'X\\dfrac{{dv}}{{dX}} = {vdv}', fin]
    bad = [(t, '$x$ で微分して，①になるか確かめよう．') for t in wr] + [(fin.replace('= C', '= Cx'), '計算を確かめよう．')]
    return mk_('平行移動や置きかえで解く微分方程式', st, ans, bad, ['(1) 分子と分母の定数の項が，どちらも $0$ になるようにする．', '(2) $Y = vX$ を $X$ で微分する(積の微分法)．'], [s1, s2, s3], rng, {'kind': kind, 'co': (a1, b1, c1, a2, b2, c2)})

def _fr(q, d):
    q = F(q)
    return f"\\dfrac{{{q.numerator}}}{{{(d if q.denominator == 1 else str(q.denominator) + '(' + d + ')')}}}"

@functools.lru_cache(None)
def _min_bank():
    out = []
    P = [F(k, 100) for k in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 95)]
    for r, x, y in itertools.product([F(k, 10) for k in (1, 2, 3, 4, 5, 6, 7, 8)] + [F(1, 20), F(1, 4), F(1, 3)], P, P):
        if x <= y:
            continue
        p = r * x + (1 - r) * y
        q = 1 - p
        m, e = (q.numerator, {})
        if q.denominator % 3 == 0:
            continue
        for d in (2, 3, 5):
            while m % d == 0:
                m //= d
                e[d] = e.get(d, 0) + 1
        dd = q.denominator
        while dd % 2 == 0:
            dd //= 2
            e[2] = e.get(2, 0) - 1
        while dd % 5 == 0:
            dd //= 5
            e[5] = e.get(5, 0) - 1
        if m > 1 or dd > 1 or (not F(1, 50) <= p <= F(1, 2)) or ((100 * p).denominator > 1) or ((r * x / p).denominator > 40):
            continue
        lq = e.get(2, 0) * 3010 + e.get(3, 0) * 4771 + e.get(5, 0) * 6990
        for c in (F(1, 2), F(8, 10), F(9, 10), F(99, 100)):
            lc = {F(1, 2): -3010, F(8, 10): -6990, F(9, 10): -10000, F(99, 100): -20000}[c]
            v = lc / lq
            tr_ = math.log(1 - c) / math.log(q)
            if v > 60 or v < 2 or min(v % 1, 1 - v % 1) < 0.04 or (math.ceil(v) != math.ceil(tr_)):
                continue
            out.append((r, x, y, c, math.ceil(v), (e.get(2, 0), e.get(3, 0), e.get(5, 0)), lq, lc))
    return out

def dec(q):
    s = f'{float(q):.4f}'.rstrip('0').rstrip('.')
    assert F(s) == q, q
    return s

def g_mincond(rng):
    ctx = rng.choice(['fac', 'test', 'line'])
    ok = {'fac': lambda b: F(1, 10) <= b[0] and b[1] <= F(1, 4), 'test': lambda b: b[0] <= F(3, 10) and b[1] >= F(7, 10) and (b[2] <= F(1, 5)), 'line': lambda b: b[0] >= F(1, 5) and b[1] <= F(2, 5)}[ctx]
    r, x, y, c, n, (e2, e3, e5), lq, lc = rng.choice([b for b in _min_bank() if b[0].denominator != 3 and ok(b)])
    p = r * x + (1 - r) * y
    q = 1 - p
    pc = lambda v: f'{dec(100 * v)}\\ \\%'
    post = r * x / p
    if ctx == 'fac':
        head = f'ある製品は，工場 A で全体の ${pc(r)}$ が，工場 B で残りの ${pc(1 - r)}$ が作られている．不良品の割合は，工場 A の製品では ${pc(x)}$，工場 B の製品では ${pc(y)}$ である．製品全体は十分に多く，1個ずつ取り出すことは，たがいに独立な試行と考えてよい．'
        q1, q2 = ('製品全体から1個を取り出すとき，それが不良品である確率 $p$ を求めよ．', '取り出した1個が不良品であったとき，それが工場 A の製品である確率を求めよ．')
        q3 = f'$n$ 個を取り出すとき，少なくとも1個が不良品である確率が ${dec(c)}$ 以上になるような，最小の自然数 $n$ を求めよ．'
        A_, na, B_, nb, H = ('取り出した製品が工場 A のものである', 'A', '工場 B のものである', 'B', '不良品である')
        no = '$n$ 個とも不良品でない'
    elif ctx == 'test':
        head = f'ある病気にかかっている人の割合は ${pc(r)}$ である．この病気の検査では，かかっている人は ${pc(x)}$ の確率で陽性と判定され，かかっていない人も ${pc(y)}$ の確率で，誤って陽性と判定される．検査を受ける人は無作為に選ばれ，それぞれの判定の結果は，たがいに独立であると考えてよい．'
        q1, q2 = ('1人が検査を受けるとき，陽性と判定される確率 $p$ を求めよ．', '陽性と判定された人が，実際にこの病気にかかっている確率を求めよ．')
        q3 = f'$n$ 人が検査を受けるとき，少なくとも1人が陽性と判定される確率が ${dec(c)}$ 以上になるような，最小の自然数 $n$ を求めよ．'
        A_, na, B_, nb, H = ('病気にかかっている', 'A', 'かかっていない', 'B', '陽性と判定される')
        no = '$n$ 人とも陽性と判定されない'
    else:
        head = f'信号を送る装置が2つある．信号を1つ送るごとに，確率 ${dec(r)}$ で装置 A が，確率 ${dec(1 - r)}$ で装置 B が選ばれる．信号が正しく届かない確率は，装置 A では ${dec(x)}$，装置 B では ${dec(y)}$ である．それぞれの信号について，装置の選び方と届くかどうかは，たがいに独立である．'
        q1, q2 = ('信号を1つ送るとき，正しく届かない確率 $p$ を求めよ．', '送った信号が正しく届かなかったとき，それが装置 A から送られていた確率を求めよ．')
        q3 = f'信号を $n$ 個送るとき，少なくとも1個が正しく届かない確率が ${dec(c)}$ 以上になるような，最小の自然数 $n$ を求めよ．'
        A_, na, B_, nb, H = ('装置 A が選ばれる', 'A', '装置 B が選ばれる', 'B', '正しく届かない')
        no = '$n$ 個とも正しく届く'
    st = head + '次の問いに答えよ．' + BR + '(1) ' + q1 + BR + '(2) ' + q2 + BR + '(3) ' + q3 + 'ただし，$\\log_{10} 2 = 0.3010$，$\\log_{10} 3 = 0.4771$ とする．'
    cq = 1 - c
    fac = []
    num, den = (q.numerator, q.denominator)
    k10 = 0
    while (q * 10 ** k10).denominator > 1:
        k10 += 1
    N = int(q * 10 ** k10)
    e = {}
    t = N
    for d in (2, 3, 5):
        while t % d == 0:
            t //= d
            e[d] = e.get(d, 0) + 1
    fac = ' \\cdot '.join((f'{d}^{{{v}}}' if v > 1 else str(d) for d, v in e.items()))
    L10 = '\\log_{10} '
    five = '$\\log_{10} 5 = \\log_{10}\\dfrac{10}{2} = 1 - \\log_{10} 2 = 0.6990$ なので'
    lqs = dec(F(-lq, 10000))
    lgq = dm(f'{L10}{dec(q)} = {L10}\\dfrac{{{(fac if len(e) > 1 or max(e.values()) > 1 else N)}}}{{{10 ** k10}}} = {add(*[co(v, L10 + str(d)) for d, v in e.items()])} - {k10}') + dm(f"= {' + '.join(((f'{v} {chr(92)}cdot ' if v > 1 else '') + {2: '0.3010', 3: '0.4771', 5: '0.6990'}[d] for d, v in e.items()))} - {k10} = -{lqs}")
    lcs = {F(1, 2): f'{L10}0.5 = {L10}\\dfrac{{1}}{{2}} = -0.3010', F(8, 10): f'{L10}0.2 = {L10}\\dfrac{{2}}{{10}} = 0.3010 - 1 = -0.6990', F(9, 10): f'{L10}0.1 = -1', F(99, 100): f'{L10}0.01 = -2'}[c]
    vs = {3010: '0.3010', 6990: '0.6990', 10000: '1', 20000: '2'}[-lc]
    lqs4 = f'{-lq / 10000:.4f}'
    sol = [f'(1) {A_}事象を $A$，{B_}事象を $B$，{H}事象を $H$ とする．$H$ は，$A$ のときに起こる場合と，$B$ のときに起こる場合に分けられるので' + dm(f'p = P(H) = P(A)P_{{A}}(H) + P(B)P_{{B}}(H)') + dm(f'= {dec(r)} \\cdot {dec(x)} + {dec(1 - r)} \\cdot {dec(y)} = {dec(r * x)} + {dec((1 - r) * y)} = {dec(p)}'), '(2) 求めるのは，$H$ が起こったときに $A$ である条件つき確率 $P_{H}(A)$ である．' + dm(f'P_{{H}}(A) = \\dfrac{{P(A \\cap H)}}{{P(H)}} = \\dfrac{{{dec(r * x)}}}{{{dec(p)}}} = {dfr(post)}'), f'(3) 「少なくとも1つ」の余事象は「{no}」で，その確率は $(1 - p)^{{n}} = {dec(q)}^{{n}}$ である．よって，条件は' + dm(f'1 - {dec(q)}^{{n}} \\geqq {dec(c)}\\quad \\text{{つまり}}\\quad {dec(q)}^{{n}} \\leqq {dec(cq)}') + '両辺の常用対数をとると' + dm(f'n{L10}{dec(q)} \\leqq {L10}{dec(cq)}') + (five if 5 in e else 'ここで') + lgq + dm(lcs) + f'${L10}{dec(q)} < 0$ なので，両辺をこれでわると不等号の向きが変わり' + dm(f'n \\geqq \\dfrac{{{vs}}}{{{lqs4}}} = {math.floor(100 * lc / lq) / 100:.2f}\\cdots') + f'よって，最小の自然数は $n = {n}$ である．']
    ans = [f'p = {dec(p)}', dfr(post), f'n = {n}']
    bad = [(f'n = {n - 1}', '不等式をみたす最小の自然数は，切り上げた値になる．'), (f'n = {n + 1}', '計算を確かめよう．'), (f'n = {max(1, math.ceil(c / p))}' if math.ceil(c / p) not in (n, n - 1, n + 1) else f'n = {n + 2}', '「少なくとも1つ」の確率は $np$ ではない．'), (f'n = {2 * n + 3}', '計算を確かめよう．')]
    return mk_('条件つき確率と最小の n', st, ans, bad, ['(1) 2つの場合に分けて，確率をたす．', '(3) 余事象の確率を考え，常用対数をとる．$\\log_{10}$ の値が負の数でわるときは，不等号の向きが変わる．'], sol, rng, {'kind': ctx, 'v': (float(r), float(x), float(y), float(c))})

def mono(c, i, j):
    s = ''.join((v if n == 1 else f'{v}^{{{n}}}' for v, n in (('x', i), ('y', j)) if n))
    return trm(c, s) if s else dfr(c)

def mfr(c, i, j):
    c = F(c)
    top = ''.join((v if n == 1 else f'{v}^{{{n}}}' for v, n in (('x', i), ('y', j)) if n > 0))
    bot = ''.join((v if n == -1 else f'{v}^{{{-n}}}' for v, n in (('x', i), ('y', j)) if n < 0))
    if not bot:
        return trm(c, top) if top else dfr(c)
    a, d = (abs(c.numerator), c.denominator)
    return ('-' if c < 0 else '') + f"\\dfrac{{{(str(a) if a != 1 or not top else '') + top}}}{{{(str(d) if d != 1 else '') + bot}}}"

DEF = ('\u3000$P(x,\\ y)dx + Q(x,\\ y)dy = 0$ の形の微分方程式を，全微分方程式という．' + BR + '\u3000$\\dfrac{\\partial P}{\\partial y} = \\dfrac{\\partial Q}{\\partial x}$ が成り立つとき，この方程式は**完全微分形**であるといい，$\\dfrac{\\partial \\varphi}{\\partial x} = P$，$\\dfrac{\\partial \\varphi}{\\partial y} = Q$ をみたす関数 $\\varphi(x,\\ y)$ がある．このとき，一般解は $\\varphi(x,\\ y) = C$($C$ は任意定数)である．').replace('**', '')

DEF2 = '\u3000完全微分形でないときも，両辺にある関数をかけると，完全微分形になることがある．このような関数を積分因子という．'

TERM = {'x2y': ('x^{2}y', '2xy', 'x^{2}', '2x', lambda x, y: x * x * y), 'xy2': ('xy^{2}', 'y^{2}', '2xy', '2y', lambda x, y: x * y * y), 'x2y2': ('x^{2}y^{2}', '2xy^{2}', '2x^{2}y', '4xy', lambda x, y: x * x * y * y), 'xy': ('xy', 'y', 'x', '1', lambda x, y: x * y), 'x3y': ('x^{3}y', '3x^{2}y', 'x^{3}', '3x^{2}', lambda x, y: x ** 3 * y), 'xy3': ('xy^{3}', 'y^{3}', '3xy^{2}', '3y^{2}', lambda x, y: x * y ** 3), 'ysin': ('y\\sin x', 'y\\cos x', '\\sin x', '\\cos x', lambda x, y: 0), 'ycos': ('y\\cos x', '-y\\sin x', '\\cos x', '-\\sin x', lambda x, y: y), 'yexp': ('ye^{x}', 'ye^{x}', 'e^{x}', 'e^{x}', lambda x, y: y), 'xexp': ('xe^{y}', 'e^{y}', 'xe^{y}', 'e^{y}', lambda x, y: 0), 'xsin': ('x\\sin y', '\\sin y', 'x\\cos y', '\\cos y', lambda x, y: 0), 'y2exp': ('y^{2}e^{x}', 'y^{2}e^{x}', '2ye^{x}', '2ye^{x}', lambda x, y: y * y)}

PURE = {'x2': ('x^{2}', '2x', '', lambda x, y: x * x), 'x3': ('x^{3}', '3x^{2}', '', lambda x, y: x ** 3), 'x': ('x', '1', '', lambda x, y: x), 'y2': ('y^{2}', '', '2y', lambda x, y: y * y), 'y3': ('y^{3}', '', '3y^{2}', lambda x, y: y ** 3), 'y': ('y', '', '1', lambda x, y: y)}

def scl(c, t):
    if not t:
        return ''
    neg = t.startswith('-')
    t = t[1:] if neg else t
    k = ''
    while t and t[0].isdigit():
        k, t = (k + t[0], t[1:])
    v = c * (-1 if neg else 1) * int(k or 1)
    return co(v, t) if t else str(v)

def g_ifac(rng):
    kind = rng.choice(['exact', 'ifac', 'ifac'])
    if kind == 'exact':
        T1, T2 = rng.sample(sorted(TERM), 2)
        poly = {'x2y', 'xy2', 'x2y2', 'xy', 'x3y', 'xy3'}
        if {T1, T2} <= poly and rng.random() < 0.7 or not {T1, T2} & poly or {'y2exp', 'yexp'} == {T1, T2}:
            raise Retry
        p1, p2 = (rng.choice(['x2', 'x3', 'x', '']), rng.choice(['y2', 'y3', 'y']))
        cs = [rng.choice([1, 1, -1, 2, 3, -2]) for _ in range(4)]
        items = [(cs[0], TERM[T1]), (cs[1], TERM[T2])] + ([(cs[2], PURE[p1])] if p1 else []) + [(cs[3], PURE[p2])]
        phi = add(*[scl(c, t[0]) for c, t in items])
        P, Q = (add(*[scl(c, t[1]) for c, t in items]), add(*[scl(c, t[2]) for c, t in items]))
        Py = add(*[scl(c, t[3]) for c, t in items[:2]])
        x0, y0 = (0, rng.choice([1, 2, -1, 3]))
        C = sum((c * t[-1](x0, y0) for c, t in items))
        gy = add(*[scl(c, t[2]) for c, t in items if t[1] == ''])
        gy0 = add(*[scl(c, t[0]) for c, t in items if t[1] == ''])
        mx = add(*[scl(c, t[0]) for c, t in items if t[1] != ''])
        mxy = add(*[scl(c, t[2]) for c, t in items if t[1] != ''])
        eq = f'({P})dx + ({Q})dy = 0'
        st = '次の説明を読んで，問いに答えよ．' + BR + DEF + BR + '微分方程式' + dm(f'{eq}\\qquad \\cdots ①') + 'について，次の問いに答えよ．' + BR + '(1) ①が完全微分形であることを示せ．' + BR + '(2) ①の一般解を求めよ．' + BR + f'(3) ①の解のうち，$x = {x0}$ のとき $y = {y0}$ となるものを求めよ．'
        sol = [f'(1) $P = {P}$，$Q = {Q}$ とおくと' + dm(f'\\dfrac{{\\partial P}}{{\\partial y}} = {Py},\\qquad \\dfrac{{\\partial Q}}{{\\partial x}} = {Py}') + '$\\dfrac{\\partial P}{\\partial y} = \\dfrac{\\partial Q}{\\partial x}$ が成り立つので，①は完全微分形である．(証明終わり)', '(2) $\\dfrac{\\partial \\varphi}{\\partial x} = P$ をみたす $\\varphi$ を求める．$y$ を定数とみて，$P$ を $x$ で積分すると' + dm(f'\\varphi = \\int \\left({P}\\right)dx = {mx} + g(y)') + 'となる．($y$ を定数とみたので，積分定数のかわりに，$y$ だけの関数 $g(y)$ がつく．)' + BR + 'これを $y$ で偏微分して，$Q$ とくらべると' + dm(f"{mxy} + g'(y) = {Q}") + f"よって $g'(y) = {gy}$ なので，$g(y) = {gy0}$ とすればよい．したがって，一般解は" + dm(f'{phi} = C'), f'(3) (2) の式に $x = {x0}$，$y = {y0}$ を代入すると $C = {C}$ なので' + dm(f'{phi} = {C}')]
        ans = ['\\text{証明は解説のとおり}', f'{phi} = C', f'{phi} = {C}']
        bad = [(f'{phi} = {C + k}', '$x$，$y$ の値を代入して確かめよう．') for k in (1, -1, 2)] + [(f'{phi} = {C - 3}', '計算を確かめよう．')]
        return mk_('全微分方程式と積分因子', st, ans, bad, ['(1) $P$ を $y$ で，$Q$ を $x$ で偏微分する．', '(2) $y$ を定数とみて $P$ を $x$ で積分し，$y$ だけの関数 $g(y)$ をつける．'], sol, rng, {'kind': kind, 'pt': (x0, y0)})
    a, b, c, d = (rng.choice([-1, 1, 2, 3, 4]) for _ in range(4))
    A, B = (rng.choice([1, 1, 2, 3]), rng.choice([1, -1, 2, -2, 3]))
    if (a, b) == (c, d) or a * d == b * c or (a < 0 and b < 0) or (c < 0 and d < 0) or (max(a + b, c + d) > 6):
        raise Retry
    al, be = (min(a, c) - 1, min(b, d) - 1)
    if (al, be) == (0, 0) or max(abs(al), abs(be)) > 3:
        raise Retry
    g = math.gcd(*[abs(v) for v in (A * a, A * b, B * c, B * d)])
    if A * a < 0:
        raise Retry
    p1, q1, p2, q2 = (v // g for v in (A * a, A * b, B * c, B * d))
    i, j, k, l = (a - 1 - al, b - be, c - 1 - al, d - be)
    if max(map(abs, (p1, q1, p2, q2))) > 9 or max(i, j, k, l) > 5 or sorted([(p1, i, j), (p2, k, l)]) == [(2, 0, 2), (2, 2, 1)]:
        raise Retry
    P = add(mono(p1, i, j), mono(p2, k, l))
    Q = add(mono(q1, i + 1, j - 1), mono(q2, k + 1, l - 1))
    AA, BB = (F(A, g), F(B, g))
    dn = math.lcm(AA.denominator, BB.denominator)
    phi = add(mfr(AA, a, b), mfr(BB, c, d))
    ph2 = add(mfr(AA * dn, a, b), mfr(BB * dn, c, d))
    x0, y0 = (1, rng.choice([1, 1, 2, -1]))
    C = sum((v * F(y0) ** n for v, n in ((AA * dn, b), (BB * dn, d))))
    if C.denominator > 2:
        raise Retry
    ab = lambda n, s: add(str(n), s) if n else s
    mu = lambda i_, j_, s1, s2: f'x^{{{(add(s1, str(i_)) if i_ else s1)}}}y^{{{(add(s2, str(j_)) if j_ else s2)}}}'
    al_, be_ = ('\\alpha', '\\beta')
    fa = lambda n, s: f'({add(s, str(n))})' if n else s
    ck = lambda v, t: co(v, t)
    e1, e2 = (f'{ck(p1, fa(j, be_))} = {ck(q1, fa(i + 1, al_))}', f'{ck(p2, fa(l, be_))} = {ck(q2, fa(k + 1, al_))}')
    MP = add(mfr(p1, a - 1, b), mfr(p2, c - 1, d))
    MQ = add(mfr(q1, a, b - 1), mfr(q2, c, d - 1))
    eq = f'({P})dx + ({Q})dy = 0'
    xy = ''.join((f'{v}^{{{n_}}}' if n_ != 1 else v for v, n_ in (('x', al), ('y', be)) if n_))
    st = '次の説明を読んで，問いに答えよ．' + BR + DEF + BR + DEF2 + BR + '微分方程式' + dm(f'{eq}\\qquad \\cdots ①') + f'について，次の問いに答えよ．ただし，$x \\neq 0$，$y \\neq 0$ とする．' + BR + f'(1) ①の両辺に $x^{{\\alpha}}y^{{\\beta}}$($\\alpha$，$\\beta$ は定数)をかけると，完全微分形になった．$\\alpha$，$\\beta$ の値を求めよ．' + BR + '(2) ①の一般解を求めよ．' + BR + f'(3) ①の解のうち，$x = {x0}$ のとき $y = {y0}$ となるものを求めよ．'
    sol = ['(1) ①の両辺に $x^{\\alpha}y^{\\beta}$ をかけたときの $dx$，$dy$ の係数を，それぞれ $P$，$Q$ とすると' + dm(f'P = {add(ck(p1, mu(i, j, al_, be_)), ck(p2, mu(k, l, al_, be_)))}') + dm(f'Q = {add(ck(q1, mu(i + 1, j - 1, al_, be_)), ck(q2, mu(k + 1, l - 1, al_, be_)))}') + '$P$ を $y$ で，$Q$ を $x$ で偏微分すると' + dm(f'\\dfrac{{\\partial P}}{{\\partial y}} = {add(ck(p1, fa(j, be_) + mu(i, j - 1, al_, be_)), ck(p2, fa(l, be_) + mu(k, l - 1, al_, be_)))}') + dm(f'\\dfrac{{\\partial Q}}{{\\partial x}} = {add(ck(q1, fa(i + 1, al_) + mu(i, j - 1, al_, be_)), ck(q2, fa(k + 1, al_) + mu(k, l - 1, al_, be_)))}') + 'この2つが等しくなるように，同じ種類の項の係数をくらべると' + dm(f"\\left\\{{\\begin{{aligned}} {e1.replace(' = ', ' &= ')} \\\\ {e2.replace(' = ', ' &= ')} \\end{{aligned}}\\right.") + 'これを解くと' + dm(f'\\alpha = {al},\\qquad \\beta = {be}'), f'(2) (1) より，①の両辺に ${xy}$ をかけると' + dm(f'\\left({MP}\\right)dx + \\left({MQ}\\right)dy = 0') + 'これは完全微分形なので，$\\dfrac{\\partial \\varphi}{\\partial x} = ' + MP + '$ をみたす $\\varphi$ を求める．$y$ を定数とみて $x$ で積分すると' + dm(f'\\varphi = {phi} + g(y)') + 'となる．($y$ を定数とみたので，積分定数のかわりに，$y$ だけの関数 $g(y)$ がつく．)' + BR + 'これを $y$ で偏微分すると' + dm(f"\\dfrac{{\\partial \\varphi}}{{\\partial y}} = {MQ} + g'(y)") + "これが $dy$ の係数に等しいので $g'(y) = 0$ となり，$g(y) = 0$ とすればよい．よって，一般解は" + dm(f'{ph2} = C') + (f'(両辺を ${dn}$ 倍して，任意定数をあらためて $C$ とおいた．)' if dn > 1 else ''), f'(3) (2) の式に $x = {x0}$，$y = {y0}$ を代入すると $C = {dfr(C)}$ なので' + dm(f'{ph2} = {dfr(C)}')]
    ans = [f'\\alpha = {al},\\ \\beta = {be}', f'{ph2} = C', f'{ph2} = {dfr(C)}']
    bad = [(f'{ph2} = {dfr(C + v)}', '$x$，$y$ の値を代入して確かめよう．') for v in (1, -1, 2)] + [(f'{ph2} = {dfr(C - 3)}', '計算を確かめよう．')]
    return mk_('全微分方程式と積分因子', st, ans, bad, ['(1) $x^{\\alpha}y^{\\beta}$ をかけた後の $P$，$Q$ で，$\\dfrac{\\partial P}{\\partial y} = \\dfrac{\\partial Q}{\\partial x}$ となる条件を考える．', '(2) $y$ を定数とみて $P$ を $x$ で積分し，$y$ だけの関数 $g(y)$ をつける．'], sol, rng, {'kind': kind, 'pt': (x0, y0)})

def pwk(q, e='k'):
    return f'\\left({dfr(q)}\\right)^{{{e}}}' if F(q).denominator > 1 else f'{pn(q)}^{{{e}}}'

def g_expect(rng):
    kind = rng.choice(['flip', 'swap', 'run'])
    if kind == 'run':
        nm, p = rng.choice([('さいころを1回投げるごとに，1の目が出ることを「成功」という．さいころ', F(1, 6)), ('さいころを1回投げるごとに，3の倍数の目が出ることを「成功」という．さいころ', F(1, 3)), ('硬貨を1回投げるごとに，表が出ることを「成功」という．硬貨', F(1, 2)), ('4枚のうち1枚が当たりのくじを1枚引いて，もとに戻す．当たりを引くことを「成功」という．くじ', F(1, 4)), ('5枚のうち2枚が当たりのくじを1枚引いて，もとに戻す．当たりを引くことを「成功」という．くじ', F(2, 5)), ('4枚のうち3枚が当たりのくじを1枚引いて，もとに戻す．当たりを引くことを「成功」という．くじ', F(3, 4)), ('さいころを1回投げるごとに，5以上の目が出ないことを「成功」という．さいころ', F(2, 3))])
        head, tool = nm.rsplit('．', 1)
        ac = '引く' if tool == 'くじ' else '投げる'
        N = rng.choice([4, 5])
        q = 1 - p
        E0 = (1 + p) / p ** 2
        E1 = 1 + q * E0
        pr = q * p * p if N == 4 else (1 - p * p) * q * p * p
        st = head + f'．成功が2回つづいたら終わりとする．{tool}を{ac}回数の期待値について，次の問いに答えよ．' + BR + f'\u3000はじめから終わるまでに{ac}回数の期待値を $E_{{0}}$ とする．また，直前の1回が成功で，まだ終わっていないとき，そこから終わるまでに，あと何回{ac}かの期待値を $E_{{1}}$ とする．(どちらの期待値も，有限の値になることは認めてよい．)' + BR + f'(1) 次の1回が成功の場合と失敗の場合に分けて考え，$E_{{0}}$ と $E_{{1}}$ を，それぞれ $E_{{0}}$，$E_{{1}}$ を用いた式で表せ．' + BR + '(2) $E_{0}$，$E_{1}$ の値を求めよ．' + BR + f'(3) ちょうど ${N}$ 回で終わる確率を求めよ．'
        eq0, eq1 = (f'E_{{0}} = 1 + {dfr(p)}E_{{1}} + {dfr(q)}E_{{0}}', f'E_{{1}} = 1 + {dfr(q)}E_{{0}}')
        c0 = p - p * q
        sol = [f'(1) はじめの状態で1回{ac}と，確率 ${dfr(p)}$ で成功し，その後にかかる回数の期待値は $E_{{1}}$ になる．確率 ${dfr(q)}$ で失敗し，はじめの状態にもどるので，その後の期待値は $E_{{0}}$ である．いまの1回を加えて' + dm(eq0) + f'直前の1回が成功のときは，次に確率 ${dfr(p)}$ で成功すると，そこで終わる．確率 ${dfr(q)}$ で失敗すると，はじめの状態にもどるので' + dm(f'E_{{1}} = 1 + {dfr(p)} \\cdot 0 + {dfr(q)}E_{{0}} = 1 + {dfr(q)}E_{{0}}'), '(2) (1) の2つめの式を，1つめの式に代入すると' + dm(f'E_{{0}} = 1 + {dfr(p)}\\left(1 + {dfr(q)}E_{{0}}\\right) + {dfr(q)}E_{{0}}') + '$E_{0}$ について整理すると' + dm(f'{dfr(p * p)}E_{{0}} = {dfr(1 + p)}\\quad \\text{{より}}\\quad E_{{0}} = {dfr(E0)}') + 'これを2つめの式に代入して' + dm(f'E_{{1}} = 1 + {dfr(q)} \\cdot {dfr(E0)} = {dfr(E1)}'), f'(3) ちょうど4回で終わるのは，3回目と4回目が成功で，2回目が失敗のときである．(2回目が成功だと，3回目で終わってしまう．)1回目は，どちらでもよい．よって' + dm(f'1 \\cdot {dfr(q)} \\cdot \\left({dfr(p)}\\right)^{{2}} = {dfr(pr)}') if N == 4 else f'(3) ちょうど5回で終わるのは，4回目と5回目が成功で，3回目が失敗，さらに，1回目と2回目が「両方とも成功」ではないときである．「両方とも成功」でない確率は $1 - \\left({dfr(p)}\\right)^{{2}} = {dfr(1 - p * p)}$ なので' + dm(f'{dfr(1 - p * p)} \\cdot {dfr(q)} \\cdot \\left({dfr(p)}\\right)^{{2}} = {dfr(pr)}')]
        ans = [f'{eq0},\\ {eq1}', f'E_{{0}} = {dfr(E0)},\\ E_{{1}} = {dfr(E1)}', dfr(pr)]
        bad = [(dfr(p * p), 'その前に終わっていないことも考えよう．'), (dfr(q * q * p * p), 'どちらでもよい回があることに注意しよう．'), (dfr((N - 1) * p * p * q ** (N - 2)), '最後の2回が成功と決まっている．'), (dfr(pr / 2), '計算を確かめよう．'), (dfr(1 - pr), '余事象の確率になっている．')]
        return mk_('期待値の漸化式', st, ans, bad, ['(1) 1回分の $1$ と，その後の期待値の和になる．', '(2) $E_{1}$ の式を，$E_{0}$ の式に代入する．'], sol, rng, {'kind': kind, 'p': p, 'N': N})
    if kind == 'flip':
        n, m = (rng.randint(4, 10), rng.choice([1, 1, 3]))
        if m >= n or n == 2 * m:
            raise Retry
        a0 = rng.choice([0, 0, n, 1])
        r = 1 - F(2 * m, n)
        s = F(m)
        init = 'すべて裏' if a0 == 0 else 'すべて表' if a0 == n else '1枚だけ表で，ほかはすべて裏'
        st = f"テーブルの上に ${n}$ 枚の硬貨が並んでいる．「無作為に ${m}$ 枚を選び，選んだ硬貨を{('' if m == 1 else 'すべて')}裏返す」という操作をくり返す．はじめは，{init}であるとする．$k$ 回の操作の後に表になっている硬貨の枚数の期待値を $a_{{k}}$ とする．次の問いに答えよ．" + BR + f'(1) 表の硬貨が $i$ 枚あるとき，操作を1回行った後の，表の硬貨の枚数の期待値を $i$ で表せ．' + BR + '(2) $a_{k + 1}$ を $a_{k}$ で表せ．' + BR + '(3) $a_{k}$ を $k$ の式で表し，$\\displaystyle \\lim_{k \\to \\infty} a_{k}$ を求めよ．'
        one = add(trm(r, 'i'), dfr(s))
        s1 = f'(1) 1枚の硬貨が選ばれる確率は $\\dfrac{{{m}}}{{{n}}}$ である．' + (f'(約分すると ${dfr(F(m, n))}$)' if F(m, n).denominator != n else '') + f'選ばれた表の硬貨は裏になり，選ばれた裏の硬貨は表になる．' + f"表の $i$ 枚のうち，選ばれて裏になる枚数の期待値は ${co(F(m, n), 'i')}$，裏の ${n} - i$ 枚のうち，選ばれて表になる枚数の期待値は ${dfr(F(m, n))}({n} - i)$ なので" + dm(f"i - {co(F(m, n), 'i')} + {dfr(F(m, n))}({n} - i) = {one}")
    else:
        m, n = (rng.randint(2, 6), rng.randint(2, 6))
        w = rng.randint(1, m + n - 1)
        a0 = rng.choice([v for v in range(max(0, w - n), min(m, w) + 1)])
        r = 1 - F(1, m) - F(1, n)
        s = F(w, n)
        if r == 0 or a0 == F(w * m, m + n):
            raise Retry
        d = lambda k_, t: f'白玉 ${k_}$ 個と赤玉 ${t - k_}$ 個' if 0 < k_ < t else f'白玉 ${t}$ 個' if k_ else f'赤玉 ${t}$ 個'
        st = f'箱 A に{d(a0, m)}，箱 B に{d(w - a0, n)}が入っている．「A と B から，それぞれ無作為に1個ずつ玉を取り出し，入れかえて箱に戻す」という操作をくり返す．$k$ 回の操作の後に，箱 A に入っている白玉の個数の期待値を $a_{{k}}$ とする．次の問いに答えよ．' + BR + f'(1) 箱 A に白玉が $i$ 個あるとき，操作を1回行った後の，箱 A の白玉の個数の期待値を $i$ で表せ．' + BR + '(2) $a_{k + 1}$ を $a_{k}$ で表せ．' + BR + '(3) $a_{k}$ を $k$ の式で表し，$\\displaystyle \\lim_{k \\to \\infty} a_{k}$ を求めよ．'
        one = add(trm(r, 'i'), dfr(s))
        s1 = f'(1) 白玉は全部で ${w}$ 個なので，箱 A に白玉が $i$ 個あるとき，箱 B には ${w} - i$ 個ある．A から取り出した玉が白である確率は $\\dfrac{{i}}{{{m}}}$，B から取り出した玉が白である確率は $\\dfrac{{{w} - i}}{{{n}}}$ である．A の白玉は，前の場合に1個へり，後の場合に1個ふえるので，期待値は' + dm(f'i - \\dfrac{{i}}{{{m}}} + \\dfrac{{{w} - i}}{{{n}}} = {one}')
    al = s / (1 - r)
    c = a0 - al
    if c == 0 or max(al.denominator, c.denominator) > 12:
        raise Retry
    ak = add(co(c, pwk(r)) if abs(c) != 1 and c.denominator == 1 and (F(r).denominator > 1) else ('-' if c < 0 else '') + ('' if abs(c) == 1 else dfr(abs(c)) + (' \\cdot ' if F(r).denominator == 1 else '')) + pwk(r), dfr(al))
    rec = add(co(r, 'a_{k}'), dfr(s))
    sol = [s1, f"(2) $k$ 回の操作の後の{('表の枚数' if kind == 'flip' else '白玉の個数')}を $X_{{k}}$ とする．(1) は $i$ の1次式なので，$i$ を $X_{{k}}$ におきかえて期待値をとると，$X_{{k}}$ が期待値 $a_{{k}}$ におきかわる($E(pX + q) = pE(X) + q$)．よって" + dm(f'a_{{k + 1}} = {rec}'), f"(3) $\\alpha = {add(co(r, chr(92) + 'alpha'), dfr(s))}$ をみたす $\\alpha$ を求めると $\\alpha = {dfr(al)}$ である．(2) の式からこの式をひくと" + dm(f"a_{{k + 1}} - {dfr(al)} = {co(r, chr(92) + 'left(a_{k} - ' + dfr(al) + chr(92) + 'right)')}") + f'となるので，数列 $\\left\\{{a_{{k}} - {dfr(al)}\\right\\}}$ は，公比 ${dfr(r)}$ の等比数列である．$a_{{0}} = {a0}$ なので' + dm(f'a_{{k}} - {dfr(al)} = \\left({a0} - {dfr(al)}\\right){pwk(r)}\\quad \\text{{より}}\\quad a_{{k}} = {ak}') + f'公比の絶対値は $1$ より小さいので，$k \\to \\infty$ のとき ${pwk(r)} \\to 0$ である．よって' + dm(f'\\lim_{{k \\to \\infty}} a_{{k}} = {dfr(al)}')]
    T = lambda c_, r2, l_: f"a_{{k}} = {add(('-' if c_ < 0 else '') + ('' if abs(c_) == 1 else dfr(abs(c_)) + (chr(92) + 'cdot ' if F(r2).denominator == 1 else '')) + pwk(r2), dfr(l_))},\\ \\text{{極限値は}}\\ {dfr(l_)}"
    ans = [one, f'a_{{k + 1}} = {rec}', f'a_{{k}} = {ak},\\ \\text{{極限値は}}\\ {dfr(al)}']
    bad = [(T(-c, r, al), '$k = 0$ を代入して，はじめの値になるか確かめよう．'), (T(c, -r, al), '$k = 1$ を代入して，(1) の値と合うか確かめよう．'), (T(c, r, al + 1), '$k = 0$ を代入して確かめよう．'), (T(c + 1, r, al), '$k = 0$ を代入して確かめよう．')]
    return mk_('期待値の漸化式', st, ans, bad, ['(1) ふえる数の期待値と，へる数の期待値を考える．', '(3) $\\alpha = p\\alpha + q$ となる $\\alpha$ を両辺からひいて，等比数列に直す．'], sol, rng, {'kind': kind, 'r': r, 's': s, 'a0': a0, 'v': (n, m) if kind == 'flip' else (m, n, w)})

LA = [PT('cu_inv4', '4次の行列の正則の条件と逆行列', often(g_inv4, 200), '連立1次方程式と行列式', 0.6)]

ODE = [PT('cu_shift', '1次式の分数の微分方程式(平行移動・置きかえ)', often(g_shift, 400), '微分方程式'), PT('cu_ifac', '全微分方程式と積分因子', often(g_ifac, 400), '微分方程式')]

PS = [PT('cu_mincond', '条件つき確率と「確率が○以上になる最小の n」', g_mincond, '確率と統計'), PT('cu_expect', '期待値の漸化式', often(g_expect, 60), '確率と統計')]
