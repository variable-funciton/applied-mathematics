# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import math
import random

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import trm
from .hen_book2 import PT
from .hen_book4 import fs
from .hen_book7 import jn
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .ml_book import co, often, pn
from .ny_book import BR
from .vb_book import add


V4 = 'xyzw'

def aug(M):
    return '\\left(\\begin{array}{cccc|c} ' + ' \\\\ '.join((' & '.join(map(str, r)) for r in M)) + ' \\end{array}\\right)'

def eqs(rows):
    term = lambda c, v: f'{c}{v}' if isinstance(c, str) else trm(c, v) if c else ''
    return dm('\\left\\{\\begin{aligned} ' + ' \\\\ '.join((add(*[term(c, v) for c, v in zip(r, V4)]) + f' &= {b}' for r, b in rows)) + ' \\end{aligned}\\right.')

def comb(*ts):
    return [sum((c * r[j] for c, r in ts)) for j in range(len(ts[0][1]))]

def op(i, j, c):
    return f'第{i}行に第{j}行の ${c}$ 倍を加える' if abs(c) != 1 else f'第{i}行に第{j}行を加える' if c == 1 else f'第{i}行から第{j}行をひく'

def lin1(c, s):
    return add(s, str(-c)) if c else s

def g_sys4(rng):
    kind = rng.choice(['ab', 'ab', 'rank2'])
    r = lambda *z: rng.choice(z)
    if kind == 'ab':
        R1 = [1, r(1, 2, -1, 0, -2), r(1, 2, -1, 3, -2), r(1, 2, -1, -2), rng.randint(-3, 4)]
        E2 = [0, 1, r(1, -1, 2, -2), r(1, -1, 2, 0, 3), rng.randint(-3, 3)]
        E3 = [0, 0, 1, r(1, -1, 2, -2), rng.randint(-3, 3)]
        m2, m3, m4 = (r(1, 2, -1, 3), r(1, 2, -1, -2, 3), r(1, 2, 3, -1))
        n3, n4, l4 = (r(1, 2, -1, 3), r(1, 2, -1, 0), r(1, 2, -1))
        R2, R3 = (comb((m2, R1), (1, E2)), comb((m3, R1), (n3, E2), (1, E3)))
        R4 = comb((m4, R1), (n4, E2), (l4, E3))
        al, be = (R4[3], R4[4])
        if max((abs(x) for R in (R1, R2, R3, R4) for x in R)) > 8 or sum((R[:4].count(0) for R in (R1, R2, R3))) + R4[:3].count(0) > 2:
            raise Retry
        z = (E3[4], -E3[3])
        y = (E2[4] - E2[2] * z[0], -E2[2] * z[1] - E2[3])
        x = tuple((R1[4] * (i == 0) - R1[1] * y[i] - R1[2] * z[i] - R1[3] * (i == 1) for i in (0, 1)))
        if max((abs(v) for q in (x, y, z) for v in q)) > 7:
            raise Retry
        q = lambda v: add(str(v[0]) if v[0] else '', co(v[1], 't') if v[1] else '') or '0'
        S = f'x = {q(x)},\\ y = {q(y)},\\ z = {q(z)},\\ w = t'
        st = '$a$，$b$ を実数の定数とする．$x$，$y$，$z$，$w$ についての連立1次方程式' + eqs([(R1[:4], R1[4]), (R2[:4], R2[4]), (R3[:4], R3[4]), ([*R4[:3], 'a'], 'b')]) + 'について，次の問いに答えよ．' + BR + '(1) 解がただ1組に決まるための，$a$，$b$ の条件を求めよ．' + BR + '(2) 解をもたないための，$a$，$b$ の条件を求めよ．' + BR + '(3) 解が無数にあるような $a$，$b$ の値と，そのときの解をすべて求めよ．'
        M0 = [R1, R2, R3, [*R4[:3], 'a', 'b']]
        e3 = comb((n3, E2), (1, E3))
        k4 = comb((n4, E2), (l4, E3))
        M1 = [R1, E2, e3, [0, *k4[1:3], lin1(m4 * R1[3], 'a'), lin1(m4 * R1[4], 'b')]]
        c4 = (m4 * R1[3] + n4 * E2[3], m4 * R1[4] + n4 * E2[4])
        M2 = [R1, E2, E3, [0, 0, l4, lin1(c4[0], 'a'), lin1(c4[1], 'b')]]
        M3 = [R1, E2, E3, [0, 0, 0, lin1(al, 'a'), lin1(be, 'b')]]
        sol = ['(1) 拡大係数行列を，行の基本変形で階段の形に直す．' + dm(aug(M0)) + f'{op(2, 1, -m2)}．{op(3, 1, -m3)}．{op(4, 1, -m4)}．' + dm('\\longrightarrow ' + aug(M1)) + op(3, 2, -n3) + '．' + (op(4, 2, -n4) + '．' if n4 else '') + dm('\\longrightarrow ' + aug(M2)) + op(4, 3, -l4) + '．' + dm('\\longrightarrow ' + aug(M3)), f'第4行は，次の方程式を表す．' + dm(f"{('(' + lin1(al, 'a') + ')' if al else 'a')}w = {lin1(be, 'b')}\\quad \\cdots ①") + f"${lin1(al, 'a')} \\neq 0$ のとき，①から $w$ がただ1つに決まり，第3行，第2行，第1行から $z$，$y$，$x$ の順にただ1つに決まる．よって，条件は $a \\neq {al}$($b$ は任意)である．", f"(2) $a = {al}$ のとき，①は $0 \\cdot w = {lin1(be, 'b')}$ となる．${lin1(be, 'b')} \\neq 0$ のとき，これをみたす $w$ はない．よって，条件は" + dm(f'a = {al},\\ b \\neq {be}'), f'(3) $a = {al}$，$b = {be}$ のとき，①は $0 \\cdot w = 0$ となり，どんな $w$ でも成り立つ．$w = t$($t$ は任意の数)とおくと，第3行より' + dm(f"z = {add(str(E3[4]) if E3[4] else '', co(-E3[3], 't'))}") + '第2行より' + dm(f"y = {add(str(E2[4]) if E2[4] else '', trm(-E2[2], 'z'), trm(-E2[3], 't') if E2[3] else '')} = {q(y)}") + '第1行より' + dm(f"x = {add(str(R1[4]) if R1[4] else '', trm(-R1[1], 'y') if R1[1] else '', trm(-R1[2], 'z'), trm(-R1[3], 't'))} = {q(x)}") + 'よって，解は' + dm(S + '\\quad (t \\text{ は任意の数})')]
        A = [f'a \\neq {al}\\ (b \\text{{ は任意}})', f'a = {al},\\ b \\neq {be}', f'a = {al},\\ b = {be},\\ {S}\\ (t \\text{{ は任意}})']
        T = lambda X, Y, Z, u=al, v=be: f'a = {u},\\ b = {v},\\ x = {q(X)},\\ y = {q(Y)},\\ z = {q(Z)},\\ w = t\\ (t \\text{{ は任意}})'
        n_ = lambda v: (v[0], -v[1])
        bad = [(T(n_(x), n_(y), n_(z)), '$t = 1$ として，もとの式に代入して確かめよう．'), (T(x, y, z, -al if al else 1), '$a$ の値を確かめよう．'), (T(x, y, z, al, -be if be else 1), '$b$ の値を確かめよう．'), (T(x, n_(y), n_(z)), '$t = 1$ として，もとの式に代入して確かめよう．')]
        return mk_('未知数4つの連立1次方程式', st, A, bad, ['(1) 拡大係数行列を，行の基本変形で階段の形に直す．', '(3) $w = t$ とおいて，下の行から順に求める．'], sol, rng, {'kind': kind})
    R1 = [1, r(1, 2, -1, -2), r(1, 2, -1, 3, -2), r(1, 2, -1, -2, 3)]
    E2 = [0, 1, r(1, -1, 2, -2, 3), r(1, -1, 2, -2, 3)]
    m2, m3, n3 = (r(1, 2, -1, 3, -2), r(1, 2, -1, 3, 4), r(1, 2, -1, -2, 3))
    R2, R3 = (comb((m2, R1), (1, E2)), comb((m3, R1), (n3, E2)))
    ka, kb = (m3 - n3 * m2, n3)
    a0, b0 = (rng.choice([1, 2, 3, -1, 4]), rng.choice([1, 2, 3, -1, 5, 0, 4]))
    c0 = ka * a0 + kb * b0
    if max((abs(x) for x in R2 + R3)) > 9 or (R2 + R3).count(0) > 1 or (not ka) or (abs(c0) > 12) or (R3 in (R1, R2)):
        raise Retry
    v2 = b0 - m2 * a0
    y = (v2, -E2[2], -E2[3])
    x = (a0 - R1[1] * v2, -R1[2] + R1[1] * E2[2], -R1[3] + R1[1] * E2[3])
    if max(map(abs, x + y)) > 8:
        raise Retry
    q = lambda v: add(str(v[0]) if v[0] else '', co(v[1], 's') if v[1] else '', co(v[2], 't') if v[2] else '') or '0'
    S = f'x = {q(x)},\\ y = {q(y)},\\ z = s,\\ w = t'
    cd = add(co(ka, 'a'), co(kb, 'b'))
    st = '$a$，$b$，$c$ を実数の定数とする．$x$，$y$，$z$，$w$ についての連立1次方程式' + eqs([(R1, 'a'), (R2, 'b'), (R3, 'c')]) + 'について，次の問いに答えよ．' + BR + '(1) 係数行列の階数を求めよ．' + BR + '(2) この方程式が解をもつための，$a$，$b$，$c$ の条件を求めよ．' + BR + f'(3) $a = {a0}$，$b = {b0}$ のとき，解をもつような $c$ の値と，そのときの解をすべて求めよ．'
    bb = add('b', co(-m2, 'a'))
    M0 = [[*R1, 'a'], [*R2, 'b'], [*R3, 'c']]
    M1 = [[*R1, 'a'], [*E2, bb], [*[n3 * v for v in E2], add('c', co(-m3, 'a'))]]
    last = add('c', co(-ka, 'a'), co(-kb, 'b'))
    M2 = [[*R1, 'a'], [*E2, bb], [0, 0, 0, 0, last]]
    sol = ['(1) 拡大係数行列を，行の基本変形で階段の形に直す．' + dm(aug(M0)) + f'{op(2, 1, -m2)}．{op(3, 1, -m3)}．' + dm('\\longrightarrow ' + aug(M1)) + op(3, 2, -n3) + '．' + dm('\\longrightarrow ' + aug(M2)) + '縦線の左側が係数行列で，$0$ でない成分をふくむ行は2つなので，係数行列の階数は $2$ である．', f'(2) 第3行は，方程式 $0 = {last}$ を表す．これが成り立たないと，解はない．成り立つとき，係数行列と拡大係数行列の階数がどちらも $2$ になり，解をもつ．よって，条件は' + dm(f'c = {cd}'), f'(3) $a = {a0}$，$b = {b0}$ のとき，(2) より' + dm(f"c = {add(*[f'{k} \\cdot {pn(v)}' if abs(k) != 1 else ('-' if k < 0 else '') + pn(v) for k, v in ((ka, a0), (kb, b0))])} = {c0}") + '$z = s$，$w = t$($s$，$t$ は任意の数)とおくと，第2行の右辺は $' + f'{b0} - {pn(m2)} \\cdot {pn(a0)} = {v2}$ なので' + dm(f'y = {q(y)}') + '第1行より' + dm(f"x = {add(str(a0), trm(-R1[1], 'y'), trm(-R1[2], 's'), trm(-R1[3], 't'))} = {q(x)}") + 'よって，解は' + dm(S + '\\quad (s,\\ t \\text{ は任意の数})')]
    T = lambda X, Y, c=c0: f'c = {c},\\ x = {q(X)},\\ y = {q(Y)},\\ z = s,\\ w = t\\ (s,\\ t \\text{{ は任意}})'
    neg = lambda v: (v[0], -v[1], -v[2])
    bad = [(T(neg(x), neg(y)), '$s = 1$，$t = 0$ などを代入して確かめよう．'), (T(x, y, c0 + 1), '$c$ の値を確かめよう．'), (T(x, neg(y)), '$y$ の式の移項の符号を確かめよう．'), (T(neg(x), y), '$x$ の式を確かめよう．')]
    return mk_('未知数4つの連立1次方程式', st, ['2', f'c = {cd}', T(x, y)], bad, ['(1) 拡大係数行列を，行の基本変形で階段の形に直す．', '(3) 階数が $2$ なので，任意の数を $4 - 2 = 2$ 個使う．'], sol, rng, {'kind': kind})

TH = '\\theta'

H = '\\frac{\\pi}{2}'

PH = '\\dfrac{\\pi}{2}'

def I2(f, d='D'):
    return f'\\iint_{{{d}}} {f}\\,dx\\,dy'

def g_rtheta(rng):
    kind = rng.choice(['circ'] * 4 + ['diff'] * 4 + ['lem', 'card'])
    ax = rng.choice('xy')
    C, S_, X, Y = ('\\cos', '\\sin', 'x', 'y') if ax == 'x' else ('\\sin', '\\cos', 'y', 'x')
    full = (f'-{H}', H) if ax == 'x' else ('0', '\\pi')
    fullA = f'-{PH} \\leqq {TH} \\leqq {PH}' if ax == 'x' else f'0 \\leqq {TH} \\leqq \\pi'
    CT = lambda n: f'{C}^{{{n}}} {TH}' if n > 1 else f'{C} {TH}'
    ST = f'{S_} {TH}'
    W = {2: '\\dfrac{\\pi}{4}', 3: '\\dfrac{2}{3}', 4: '\\dfrac{3\\pi}{16}', 6: '\\dfrac{5\\pi}{32}'}
    wal = lambda ns: '必要ならば，次の値を使ってよい．' + dm(',\\qquad '.join((f'\\int_{{0}}^{{{H}}} \\cos^{{{n}}} {TH}\\,d{TH} = \\int_{{0}}^{{{H}}} \\sin^{{{n}}} {TH}\\,d{TH} = {W[n]}' for n in ns)))
    sym = '($\\cos\\theta$ のべきは偶関数なので，$0$ から $\\dfrac{\\pi}{2}$ までの積分の2倍になる．)' if ax == 'x' else '($\\sin\\theta$ のグラフは直線 $\\theta = \\dfrac{\\pi}{2}$ について対称なので，$0$ から $\\dfrac{\\pi}{2}$ までの積分の2倍になる．)'
    jac = f'$dx\\,dy = r\\,dr\\,d{TH}$ なので'
    hint = [f'(1) $x = r\\cos{TH}$，$y = r\\sin{TH}$ を，$D$ を表す式に代入する．', '(2) $r$ について先に積分する．$dx\\,dy = r\\,dr\\,d\\theta$ の $r$ を忘れない．']
    if kind in ('circ', 'diff'):
        c = rng.randint(1, 6) if kind == 'circ' else rng.choice([2, 2, 4])
        cX = co(c, X)
        rho = co(c, f'{C} {TH}')
        ineq = f'x^{{2}} + y^{{2}} \\leqq {cX}'
        nm = 'D' if kind == 'circ' else 'E'
        cen = f'\\left({dfr(F(c, 2))},\\ 0\\right)' if ax == 'x' else f'\\left(0,\\ {dfr(F(c, 2))}\\right)'
        A1 = f'{fullA},\\ 0 \\leqq r \\leqq {rho}'
        s1 = f'(1) $x = r\\cos{TH}$，$y = r\\sin{TH}$($r \\geqq 0$)を ${ineq}$ に代入すると' + dm(f"r^{{2}} \\leqq {co(c, f'r{C} {TH}')}") + f'$r > 0$ のとき，両辺を $r$ でわると $r \\leqq {rho}$ となる．$r \\geqq 0$ なので ${C}{TH} \\geqq 0$ である．よって，${nm}$ は' + dm(A1) + f'で表される．(${nm}$ は，中心 ${cen}$，半径 ${dfr(F(c, 2))}$ の円の内部と周である．)'
        rint = lambda p: f'\\int_{{0}}^{{{rho}}} r^{{{p}}}\\,dr'

        def big(f, d=nm):
            if f == X:
                q = F(c ** 3, 8)
                return (q, dm(f'{I2(X, d)} = \\int_{{{full[0]}}}^{{{full[1]}}} \\left\\{{\\int_{{0}}^{{{rho}}} r{C} {TH} \\cdot r\\,dr\\right\\}}d{TH}') + dm(f'= \\int_{{{full[0]}}}^{{{full[1]}}} {C} {TH}\\left[\\dfrac{{r^{{3}}}}{{3}}\\right]_{{0}}^{{{rho}}}d{TH} = {dfr(F(c ** 3, 3))}\\int_{{{full[0]}}}^{{{full[1]}}} {CT(4)}\\,d{TH}') + dm(f'= {dfr(F(c ** 3, 3))} \\cdot 2 \\cdot {W[4]} = {fs(q)}'))
            g, n, q = {'r': ('', 4, F(3 * c ** 4, 32)), 'X': (f'{C}^{{2}} {TH}', 6, F(5 * c ** 4, 64)), 'Y': (f'{S_}^{{2}} {TH}', None, F(c ** 4, 64))}[f]
            fn = {'r': '(x^{2} + y^{2})', 'X': f'{X}^{{2}}', 'Y': f'{Y}^{{2}}'}[f]
            t = dm(f'{I2(fn, d)} = \\int_{{{full[0]}}}^{{{full[1]}}} \\left\\{{\\int_{{0}}^{{{rho}}} r^{{2}}{g} \\cdot r\\,dr\\right\\}}d{TH}') + dm(f"= \\int_{{{full[0]}}}^{{{full[1]}}} {g}\\left[\\dfrac{{r^{{4}}}}{{4}}\\right]_{{0}}^{{{rho}}}d{TH} = {dfr(F(c ** 4, 4))}\\int_{{{full[0]}}}^{{{full[1]}}} {(CT(4) if f != 'X' else CT(6))}{(' ' + g if f == 'Y' else '')}\\,d{TH}".replace('= 1\\int', '= \\int'))
            if f == 'Y':
                t += f'${S_}^{{2}} {TH} = 1 - {C}^{{2}} {TH}$ なので' + dm(f'= {dfr(F(c ** 4, 4))}\\int_{{{full[0]}}}^{{{full[1]}}} \\left({CT(4)} - {CT(6)}\\right)d{TH} = {dfr(F(c ** 4, 4))} \\cdot 2\\left({W[4]} - {W[6]}\\right) = {fs(q)}'.replace('= 1\\int', '= \\int'))
            else:
                t += dm(f'= {dfr(F(c ** 4, 4))} \\cdot 2 \\cdot {W[n]} = {fs(q)}')
            return (q, t)
    if kind == 'circ':
        f1 = rng.choice([X, 'r'])
        f2 = rng.choice(['Y', 'XY', 'sq'])
        q1, t1 = big(f1)
        half = 'y \\geqq 0' if ax == 'x' else 'x \\geqq 0'
        fn2 = {'Y': Y, 'XY': 'xy', 'sq': '\\sqrt{x^{2} + y^{2}}'}[f2]
        q2 = {'Y': F(c ** 3, 12), 'XY': F(c ** 4, 24), 'sq': F(2 * c ** 3, 9)}[f2]
        p, g, k = {'Y': (3, ST, F(c ** 3, 3)), 'XY': (4, f'{C} {TH} {S_} {TH}', F(c ** 4, 4)), 'sq': (3, '', F(c ** 3, 3))}[f2]
        rf_ = {'Y': f'r{ST}', 'XY': f'r^{{2}}{C} {TH} {S_} {TH}', 'sq': 'r'}[f2]
        D2 = 'D_{1}'
        t2 = dm(f'{I2(fn2, D2)} = \\int_{{0}}^{{{H}}} \\left\\{{\\int_{{0}}^{{{rho}}} {rf_} \\cdot r\\,dr\\right\\}}d{TH}') + dm(f"= \\int_{{0}}^{{{H}}} {g}\\left[\\dfrac{{r^{{{p}}}}}{{{p}}}\\right]_{{0}}^{{{rho}}}d{TH} = {('' if k == 1 else dfr(k))}\\int_{{0}}^{{{H}}} {dict(Y=CT(3) + ' ' + ST, XY=CT(5) + ' ' + ST, sq=CT(3))[f2]}\\,d{TH}")
        if f2 == 'sq':
            t2 += dm(f'= {dfr(k)} \\cdot {W[3]} = {dfr(q2)}')
        else:
            m = 4 if f2 == 'Y' else 6
            t2 += (f"$\\left(\\cos {TH}\\right)' = -\\sin {TH}$ なので" if ax == 'x' else f"$\\left(\\sin {TH}\\right)' = \\cos {TH}$ なので") + dm(f"= {dfr(k)}\\left[{('-' if ax == 'x' else '')}\\dfrac{{{CT(m)}}}{{{m}}}\\right]_{{0}}^{{{H}}} = {dfr(k)} \\cdot \\dfrac{{1}}{{{m}}} = {dfr(q2)}")
        fn1 = X if f1 == X else '(x^{2} + y^{2})'
        st = f'領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {ineq}\\right\\}}') + f'とし，$D$ のうち ${half}$ の部分を $D_{{1}}$ とする．次の問いに答えよ．' + BR + f'(1) 極座標 $x = r\\cos{TH}$，$y = r\\sin{TH}$ を用いて，$D$ を $r$ と ${TH}$ の不等式で表せ．ただし，${fullA}$ の範囲で表すこと．' + BR + f'(2) $\\displaystyle {I2(fn1)}$ の値を求めよ．' + BR + f"(3) $\\displaystyle {I2(fn2, 'D_{1}')}$ の値を求めよ．" + BR + wal([4] + ([3] if f2 == 'sq' else []))
        sol = [s1, '(2) ' + jac + t1 + sym, f'(3) $D_{{1}}$ は，(1) の範囲のうち $0 \\leqq {TH} \\leqq {PH}$ の部分なので' + t2]
        A = [A1, fs(q1), dfr(q2)]
        bad = [(dfr(2 * q2), '積分する範囲は $D$ の半分である．'), (dfr(q2 * F(p, p - 1)), '$dx\\,dy = r\\,dr\\,d\\theta$ の $r$ をかけ忘れていないか．'), (dfr(q2 / 2), '計算を確かめよう．'), (dfr(q2 * 3), '計算を確かめよう．')]
        meta = {'kind': kind, 'c': c, 'ax': ax}
    elif kind == 'diff':
        R = rng.randint(c, 5 if c == 2 else 6)
        f = rng.choice(['r', 'X', 'Y'])
        q1, t1 = big(f)
        fn = {'r': '(x^{2} + y^{2})', 'X': f'{X}^{{2}}', 'Y': f'{Y}^{{2}}'}[f]
        qb = F(R ** 4, 2 if f == 'r' else 4)
        fl_ = {'r': '', 'X': f'{C}^{{2}} {TH}', 'Y': f'{S_}^{{2}} {TH}'}[f]
        q2 = qb - q1
        st = '円板 $x^{2} + y^{2} \\leqq ' + f'{R * R}$ を $B$ とし，$B$ にふくまれる円板' + dm(f'E = \\left\\{{(x,\\ y)\\ \\middle|\\ {ineq}\\right\\}}') + 'を $B$ から取り除いた残りの部分を $D$ とする．次の問いに答えよ．' + BR + f'(1) 極座標 $x = r\\cos{TH}$，$y = r\\sin{TH}$ を用いて，$E$ を $r$ と ${TH}$ の不等式で表せ．ただし，${fullA}$ の範囲で表すこと．' + BR + f"(2) $\\displaystyle {I2(fn, 'E')}$ の値を求めよ．" + BR + f'(3) $\\displaystyle {I2(fn)}$ の値を求めよ．' + BR + wal({'r': [4], 'X': [6], 'Y': [4, 6]}[f])
        ang = f'\\int_{{0}}^{{2\\pi}} {fl_}\\,d{TH}' if fl_ else f'\\int_{{0}}^{{2\\pi}} d{TH}'
        sol = [s1, '(2) ' + jac + t1 + sym, f'(3) $B$ での積分から，$E$ での積分をひけばよい．$B$ は $0 \\leqq {TH} \\leqq 2\\pi$，$0 \\leqq r \\leqq {R}$ で表されるので' + dm(f"{I2(fn, 'B')} = {ang} \\cdot \\int_{{0}}^{{{R}}} r^{{3}}\\,dr") + (f"$\\displaystyle {ang} = \\int_{{0}}^{{2\\pi}} \\dfrac{{1 {('+' if fl_.startswith(chr(92) + 'cos') else '-')} \\cos 2{TH}}}{{2}}\\,d{TH} = \\pi$ なので" if fl_ else '') + dm(f"= {('2' + chr(92) + 'pi' if f == 'r' else chr(92) + 'pi')} \\cdot {dfr(F(R ** 4, 4))} = {fs(qb)}") + 'よって' + dm(f'{I2(fn)} = {fs(qb)} - {fs(q1)} = {fs(q2)}')]
        A = [A1, fs(q1), fs(q2)]
        bad = [(fs(qb), '$E$ の部分をひき忘れている．'), (fs(qb + q1), '取り除くので，ひき算になる．'), (fs(qb - 2 * q1), '(2) の値を確かめよう．'), (fs(qb - q1 / 2), '(2) の値を確かめよう．')]
        meta = {'kind': kind, 'c': c, 'ax': ax, 'R': R}
    elif kind == 'lem':
        k, sh = (rng.randint(1, 6), rng.choice('AB'))
        f = rng.choice(['r', 'g'])
        if sh == 'A':
            ineq, cond = (f'\\left(x^{{2}} + y^{{2}}\\right)^{{2}} \\leqq {2 * k}xy', 'x \\geqq 0,\\ y \\geqq 0')
            T2, lo, hi, rng_ = (f'\\sin 2{TH}', '0', H, f'0 \\leqq {TH} \\leqq {PH}')
            why = f'$xy = r^{{2}}\\sin{TH}\\cos{TH} = \\dfrac{{r^{{2}}\\sin 2{TH}}}{{2}}$'
            g, gp, gk = ('xy', '\\dfrac{r^{2}\\sin 2\\theta}{2}', F(1, 2))
            if k == 1:
                f = 'r'
        else:
            ineq, cond = (f"\\left(x^{{2}} + y^{{2}}\\right)^{{2}} \\leqq {('x^{2} - y^{2}' if k == 1 else f'{k}(x^{{2}} - y^{{2}})')}", 'x \\geqq 0')
            T2, lo, hi, rng_ = (f'\\cos 2{TH}', '-\\frac{\\pi}{4}', '\\frac{\\pi}{4}', f'-\\dfrac{{\\pi}}{{4}} \\leqq {TH} \\leqq \\dfrac{{\\pi}}{{4}}')
            why = f'$x^{{2}} - y^{{2}} = r^{{2}}\\left(\\cos^{{2}} {TH} - \\sin^{{2}} {TH}\\right) = r^{{2}}\\cos 2{TH}$'
            g, gp, gk = ('(x^{2} - y^{2})', 'r^{2}\\cos 2\\theta', F(1))
        r2 = co(k, T2)
        A1 = f'{rng_},\\ 0 \\leqq r \\leqq \\sqrt{{{r2}}}'
        J = f'\\int_{{{lo}}}^{{{hi}}} '
        R_ = f'\\sqrt{{{r2}}}'
        sq = f"{T2.replace(' 2', '^{2} 2')}"
        cu = f"{T2.replace(' 2', '^{3} 2')}"
        s1 = f'(1) $x = r\\cos{TH}$，$y = r\\sin{TH}$($r \\geqq 0$)を代入する．$x^{{2}} + y^{{2}} = r^{{2}}$，{why} なので' + dm(f"r^{{4}} \\leqq {co(k, 'r^{2}' + T2)}") + f"$r > 0$ のとき，両辺を $r^{{2}}$ でわると $r^{{2}} \\leqq {r2}$ となる．左辺は $0$ 以上なので ${T2} \\geqq 0$ である．${cond.replace(',' + chr(92) + ' ', '$，$')}$ と合わせて，$D$ は" + dm(A1)
        area = F(k, 2)
        s2 = '(2) $D$ の面積は，関数 $1$ の2重積分である．' + jac + dm(f"{I2('')} = {J}\\left\\{{\\int_{{0}}^{{{R_}}} r\\,dr\\right\\}}d{TH} = {J}\\left[\\dfrac{{r^{{2}}}}{{2}}\\right]_{{0}}^{{{R_}}}d{TH}".replace('} \\,dx', '}\\,dx')) + dm(f"= {co(F(k, 2), J)}{T2}\\,d{TH} = {(dfr(F(k, 2)) if k != 2 else '')}\\left[" + (f'-\\dfrac{{\\cos 2{TH}}}{{2}}' if sh == 'A' else f'\\dfrac{{\\sin 2{TH}}}{{2}}') + f'\\right]_{{{lo}}}^{{{hi}}} = {dfr(area)}')
        if f == 'r':
            q2 = F(k * k, 16)
            half_ = f"\\dfrac{{1 {('-' if sh == 'A' else '+')} \\cos 4{TH}}}{{2}}"
            s3 = '(3) 同じように' + dm(f"{I2('(x^{2} + y^{2})')} = {J}\\left\\{{\\int_{{0}}^{{{R_}}} r^{{2}} \\cdot r\\,dr\\right\\}}d{TH} = {J}\\left[\\dfrac{{r^{{4}}}}{{4}}\\right]_{{0}}^{{{R_}}}d{TH}") + dm(f'= {co(F(k * k, 4), J)}{sq}\\,d{TH} = {co(F(k * k, 4), J)}{half_}\\,d{TH}') + dm(f"= {('' if k == 2 else dfr(F(k * k, 4)))}\\left[\\dfrac{{{TH}}}{{2}} {('-' if sh == 'A' else '+')} \\dfrac{{\\sin 4{TH}}}{{8}}\\right]_{{{lo}}}^{{{hi}}} = {('' if k == 2 else dfr(F(k * k, 4)) + ' ' + chr(92) + 'cdot ')}\\dfrac{{\\pi}}{{4}}" + (f' = {fs(q2)}' if k != 2 else ''))
            a2, fn = (fs(q2), '(x^{2} + y^{2})')
            alt = [fs(2 * q2), fs(q2 / 2), fs(4 * q2)]
        else:
            K = F(k * k, 4) * gk
            q2 = K * F(2, 3)
            oth = f'\\cos 2{TH}' if sh == 'A' else f'\\sin 2{TH}'
            s3 = '(3) 同じように' + dm(f'{I2(g)} = {J}\\left\\{{\\int_{{0}}^{{{R_}}} {gp} \\cdot r\\,dr\\right\\}}d{TH} = {co(gk, J)}{T2}\\left[\\dfrac{{r^{{4}}}}{{4}}\\right]_{{0}}^{{{R_}}}d{TH}') + dm(f"= {co(K, J)}{cu}\\,d{TH} = {co(K, J)}\\left(1 - {oth.replace(' 2', '^{2} 2')}\\right){T2}\\,d{TH}") + f"$u = {oth}$ とおくと，$du = {('-2' if sh == 'A' else '2')}{T2}\\,d{TH}$ なので" + (dm(f"= {('' if K == 1 else dfr(K))}\\int_{{1}}^{{-1}} (1 - u^{{2}}) \\cdot \\left(-\\dfrac{{1}}{{2}}\\right)du = {co(K / 2, chr(92) + 'int_{-1}^{1} ')}(1 - u^{{2}})\\,du") if sh == 'A' else dm(f"= {('' if K == 1 else dfr(K))}\\int_{{-1}}^{{1}} (1 - u^{{2}}) \\cdot \\dfrac{{1}}{{2}}\\,du = {co(K / 2, chr(92) + 'int_{-1}^{1} ')}(1 - u^{{2}})\\,du")) + dm(f"= {('' if K == 2 else dfr(K / 2))}\\left[u - \\dfrac{{u^{{3}}}}{{3}}\\right]_{{-1}}^{{1}} = {('' if K == 2 else dfr(K / 2) + ' ' + chr(92) + 'cdot ')}\\dfrac{{4}}{{3}}" + (f' = {dfr(q2)}' if K != 2 else ''))
            a2, fn = (dfr(q2), g)
            alt = [dfr(2 * q2), dfr(q2 / 2), dfr(4 * q2)]
        st = '領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {ineq},\\ {cond}\\right\\}}') + 'とする．次の問いに答えよ．' + BR + f'(1) 極座標 $x = r\\cos{TH}$，$y = r\\sin{TH}$ を用いて，$D$ を $r$ と ${TH}$ の不等式で表せ．' + BR + '(2) $D$ の面積を求めよ．' + BR + f'(3) $\\displaystyle {I2(fn)}$ の値を求めよ．'
        sol, A = ([s1, s2, s3], [A1, dfr(area), a2])
        bad = [(x, w) for x, w in zip(alt, ('$r$ の積分の係数を確かめよう．', '計算を確かめよう．', '$\\left[\\dfrac{r^{4}}{4}\\right]$ の $\\dfrac{1}{4}$ を忘れていないか．'))]
        meta = {'kind': kind, 'k': k, 'sh': sh}
    else:
        a, e = (rng.randint(1, 6), rng.choice([1, -1]))
        s = '+' if e > 0 else '-'
        rho = f'1 {s} {C} {TH}' if a == 1 else f'{a}(1 {s} {C} {TH})'
        rr = f'(1 {s} {C} {TH})'
        J = '\\int_{0}^{2\\pi} '
        q1, q2, q3 = (F(3 * a * a, 2), F(5 * a ** 3, 3), F(5 * a ** 3 * e, 4))
        ck = lambda n: co(a ** n, '') if a > 1 else ''
        st = '極座標 $(r,\\ \\theta)$ の不等式' + dm(f'0 \\leqq {TH} \\leqq 2\\pi,\\qquad 0 \\leqq r \\leqq {rho}') + 'で表される領域を $D$ とする．次の問いに答えよ．' + BR + '(1) $D$ の面積を求めよ．' + BR + f"(2) $\\displaystyle {I2(chr(92) + 'sqrt{x^{2} + y^{2}}')}$ の値を求めよ．" + BR + f'(3) $\\displaystyle {I2(X)}$ の値を求めよ．' + BR + '必要ならば，次の値を使ってよい．' + dm(f'\\int_{{0}}^{{2\\pi}} {CT(2)}\\,d{TH} = \\pi,\\qquad \\int_{{0}}^{{2\\pi}} {CT(4)}\\,d{TH} = \\dfrac{{3\\pi}}{{4}}')
        odd = f'${C}{TH}$，${CT(3)}$ を $0$ から $2\\pi$ まで積分すると $0$ になるので'
        c1, c3 = (co(3 * e, C + ' ' + TH), co(e, CT(3)))
        sol = ['(1) $D$ の面積は，関数 $1$ の2重積分である．' + jac + dm(f'\\iint_{{D}} dx\\,dy = {J}\\left\\{{\\int_{{0}}^{{{rho}}} r\\,dr\\right\\}}d{TH} = {co(F(a * a, 2), J)}{rr}^{{2}}\\,d{TH}') + dm(f"= {co(F(a * a, 2), J)}\\left({add('1', co(2 * e, C + ' ' + TH), CT(2))}\\right)d{TH}") + f'${C}{TH}$ を $0$ から $2\\pi$ まで積分すると $0$ になるので' + dm(f'= {dfr(F(a * a, 2))}(2\\pi + \\pi) = {fs(q1)}'), f'(2) $\\sqrt{{x^{{2}} + y^{{2}}}} = r$ なので' + dm(f"{I2(chr(92) + 'sqrt{x^{2} + y^{2}}')} = {J}\\left\\{{\\int_{{0}}^{{{rho}}} r \\cdot r\\,dr\\right\\}}d{TH} = {co(F(a ** 3, 3), J)}{rr}^{{3}}\\,d{TH}") + dm(f"= {co(F(a ** 3, 3), J)}\\left({add('1', c1, '3' + CT(2), c3)}\\right)d{TH}") + odd + dm(f'= {dfr(F(a ** 3, 3))}(2\\pi + 3\\pi) = {fs(q2)}'), f'(3) ${X} = r{C}{TH}$ なので' + dm(f'{I2(X)} = {J}\\left\\{{\\int_{{0}}^{{{rho}}} r{C} {TH} \\cdot r\\,dr\\right\\}}d{TH} = {co(F(a ** 3, 3), J)}{C} {TH}{rr}^{{3}}\\,d{TH}') + dm(f"= {co(F(a ** 3, 3), J)}\\left({add(C + ' ' + TH, co(3 * e, CT(2)), '3' + CT(3), co(e, CT(4)))}\\right)d{TH}") + odd + dm(f'= {dfr(F(a ** 3, 3))}\\left({add(fs(F(3 * e)), fs(F(3 * e, 4)))}\\right) = {fs(q3)}')]
        A = [fs(q1), fs(q2), fs(q3)]
        bad = [(fs(-q3), '符号を確かめよう．$D$ は，どちら側にふくらんでいるか．'), (fs(q3 * 2), '計算を確かめよう．'), ('0', '$D$ は，その向きには対称でない．'), (fs(q3 / 2), '計算を確かめよう．')]
        hint = ['(1) $dx\\,dy = r\\,dr\\,d\\theta$ として，$r$ について先に積分する．', f'(2) 3乗を展開して，${C}\\theta$ の奇数乗の積分が $0$ になることを使う．']
        meta = {'kind': kind, 'a': a, 'e': e, 'ax': ax}
    return mk_('r の範囲が θ の式になる2重積分', st, A, bad, hint, sol, rng, meta)

def _pol(rho, a, b, n=72):
    return [(rho(t) * math.cos(t), rho(t) * math.sin(t)) for t in (a + (b - a) * i / n for i in range(n + 1))]

def f_rtheta(m):
    g = G(axes=True, W=4.2, H=3.2, wide=True)
    k = m['kind']
    if k in ('circ', 'diff'):
        c = m['c'] / 2
        cen = (c, 0) if m['ax'] == 'x' else (0, c)
        if k == 'circ':
            h = (0, 180) if m['ax'] == 'x' else (-90, 90)
            P = [(cen[0] + c * math.cos(math.radians(t)), cen[1] + c * math.sin(math.radians(t))) for t in range(h[0], h[1] + 1, 5)]
            g.area(*P, color='blue').circ(cen, c, color='blue')
            return g.text((cen[0], cen[1] + c / 2) if m['ax'] == 'x' else (cen[0] + c / 2, cen[1]), 'D_{1}', 'center')
        R = m['R']
        ring_ = _pol(lambda t: R, 0, 2 * math.pi)
        t0 = 0 if m['ax'] == 'x' else math.pi / 2
        inn = [(cen[0] + c * math.cos(t0 - 2 * math.pi * i / 72), cen[1] + c * math.sin(t0 - 2 * math.pi * i / 72)) for i in range(73)]
        out = _pol(lambda t: R, t0, t0 + 2 * math.pi)
        g.line(*out, *inn, out[0], fill=True, color='blue').line(*ring_, color='blue').circ(cen, c, color='blue')
        return g.text(cen, 'E', 'center').text((-R * 0.55, R * 0.35) if m['ax'] == 'x' else (-R * 0.55, -R * 0.35), 'D', 'center')
    if k == 'lem':
        a = m['k']
        P = _pol(lambda t: math.sqrt(max(0, a * math.sin(2 * t))), 0, math.pi / 2) if m['sh'] == 'A' else _pol(lambda t: math.sqrt(max(0, a * math.cos(2 * t))), -math.pi / 4, math.pi / 4)
        r = math.sqrt(a) * 0.6
        return g.area(*P, color='blue').text((r * 0.7, r * 0.7) if m['sh'] == 'A' else (r, 0), 'D', 'center' if m['sh'] == 'A' else 'above')
    a, e = (m['a'], m['e'])
    f = math.cos if m['ax'] == 'x' else math.sin
    P = _pol(lambda t: a * (1 + e * f(t)), 0, 2 * math.pi)
    q = (e * a * 0.9, a * 0.45) if m['ax'] == 'x' else (a * 0.45, e * a * 0.9)
    return g.area(*P, color='blue').text(q, 'D', 'center')

def pev(f, x, y):
    return sum((c * F(x) ** i * F(y) ** j for (i, j), c in f.items()))

def ptex(f):
    ks = sorted((k for k, c in f.items() if c), key=lambda k: (-k[0] - k[1], -k[0]))
    mon = lambda i, j: ''.join((v if n == 1 else f'{v}^{{{n}}}' for v, n in (('x', i), ('y', j)) if n))
    return add(*[trm(f[k], mon(*k)) if k != (0, 0) else dfr(f[k]) for k in ks]) or '0'

def on(f, ed):
    out = {}
    for (i, j), c in f.items():
        if ed[0] == 'y':
            out[i] = out.get(i, 0) + c * F(ed[1]) ** j
        elif ed[0] == 'x':
            out[j] = out.get(j, 0) + c * F(ed[1]) ** i
        else:
            for l in range(j + 1):
                out[i + l] = out.get(i + l, 0) + c * math.comb(j, l) * F(ed[1]) ** (j - l) * (-1) ** l
    return {k: v for k, v in out.items() if v}

def p1(g, v):
    return add(*[trm(c, v if k == 1 else f'{v}^{{{k}}}') if k else dfr(c) for k, c in sorted(g.items(), reverse=True)]) or '0'

def crit(g):
    a, b, c = (3 * g.get(3, F(0)), 2 * g.get(2, F(0)), g.get(1, F(0)))
    if a == 0:
        return None if b == 0 else [-c / b]
    D = b * b - 4 * a * c
    if D < 0:
        return []
    n, d = (D.numerator, D.denominator)
    if math.isqrt(n) ** 2 != n or math.isqrt(d) ** 2 != d:
        return None
    s = F(math.isqrt(n), math.isqrt(d))
    return sorted({(-b - s) / (2 * a), (-b + s) / (2 * a)})

@functools.lru_cache(None)
def _max_bank():
    r, out, seen = (random.Random(20261233), [], set())
    for _ in range(9000):
        kd = r.choice(['quad', 'quad', 'quad', 'cub', 'sep'])
        if kd == 'quad':
            a, b, c, p, q = (r.choice([1, 1, 2]), r.choice([-2, -1, 1, 0, 2]), r.choice([1, 1, 2]), r.randint(-1, 3), r.randint(-1, 3))
            if 4 * a * c - b * b <= 0 or (b == 0 and a == c):
                continue
            s = r.choice([1, 1, -1])
            f = {(2, 0): s * a, (1, 1): s * b, (0, 2): s * c, (1, 0): s * (-2 * a * p - b * q), (0, 1): s * (-b * p - 2 * c * q)}
            St = [(p, q)]
        elif kd == 'cub':
            p, q, s = (r.choice([1, 1, 2]), r.choice([1, 1, 2]), r.choice([1, -1]))
            f, St = ({(3, 0): 1, (1, 0): -3 * p * p, (0, 3): s, (0, 1): -3 * s * q * q}, [(p, q), (p, -q), (-p, q), (-p, -q)])
        else:
            p, q, s = (r.choice([1, 2]), r.choice([1, 2, -1]), r.choice([1, -1]))
            f, St = ({(3, 0): 1, (1, 0): -3 * p * p, (0, 2): s, (0, 1): -2 * s * q}, [(p, q), (-p, q)])
        f = {k: F(v) for k, v in f.items() if v}
        if kd == 'quad' and r.random() < 0.35:
            s = r.randint(3, 6)
            sh, ins = (('tri', s), lambda x, y: x > 0 and y > 0 and (x + y < s))
            ed = [(('y', 0), 0, s), (('x', 0), 0, s), (('s', s), 0, s)]
            cor = [(0, 0), (s, 0), (0, s)]
        else:
            x0, y0 = (r.choice([0, 0, -1, -2]), r.choice([0, 0, -1, -2]))
            x1, y1 = (x0 + r.randint(2, 4), y0 + r.randint(2, 4))
            sh, ins = (('rect', x0, x1, y0, y1), lambda x, y: x0 < x < x1 and y0 < y < y1)
            ed = [(('y', y0), x0, x1), (('y', y1), x0, x1), (('x', x0), y0, y1), (('x', x1), y0, y1)]
            cor = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
        In = [z for z in St if ins(*z)]
        key = (tuple(sorted(f.items())), sh)
        if not In or key in seen:
            continue
        pt = lambda e, t: (t, F(e[1])) if e[0] == 'y' else (F(e[1]), t) if e[0] == 'x' else (t, e[1] - t)
        E, ok = ([], True)
        for e, lo, hi in ed:
            g = on(f, e)
            cr = crit(g)
            if cr is None or any((t.denominator > 2 for t in cr if lo < t < hi)):
                ok = False
                break
            E.append((e, lo, hi, g, [(t, pev(f, *pt(e, t))) for t in cr if lo < t < hi]))
        if not ok or not any((x[4] for x in E)):
            continue
        B = {}
        for e, lo, hi, g, cr in E:
            for t in [F(lo), F(hi)] + [t for t, _ in cr]:
                z = pt(e, t)
                B[z] = pev(f, *z)
        Iv = {(F(x), F(y)): pev(f, x, y) for x, y in In}
        A = {**B, **Iv}
        pick = lambda d, h: (h(d.values()), sorted((z for z, v in d.items() if v == h(d.values()))))
        bM, bm, M, m = (pick(B, max), pick(B, min), pick(A, max), pick(A, min))
        if max((len(x[1]) for x in (bM, bm, M, m))) > 2 or max((abs(v) for v in A.values())) > 45 or (not (set(M[1]) | set(m[1])) & set(Iv)) or any((v.denominator > 4 for v in A.values())):
            continue
        seen.add(key)
        out.append(dict(kd=kd, f=f, St=St, In=In, E=E, cor=cor, sh=sh, B=B, bM=bM, bm=bm, M=M, m=m, p=p, q=q))
    return out

def P2(z):
    s = f'{dfr(z[0])},\\ {dfr(z[1])}'
    return f'\\left({s}\\right)' if 'dfrac' in s else f'({s})'

def ext(M, m):
    z = lambda t: ',\\ '.join((P2(q) for q in t[1]))
    return f'\\text{{最大値}}\\ {dfr(M[0])}\\ [{z(M)}],\\ \\text{{最小値}}\\ {dfr(m[0])}\\ [{z(m)}]'

def g_sqmax(rng):
    o = rng.choice(_max_bank())
    f, sh = (o['f'], o['sh'])
    ft = ptex(f)
    if sh[0] == 'tri':
        cond = f'x \\geqq 0,\\ y \\geqq 0,\\ x + y \\leqq {sh[1]}'
        shp = '三角形'
    else:
        cond = f'{sh[1]} \\leqq x \\leqq {sh[2]},\\ {sh[3]} \\leqq y \\leqq {sh[4]}'
        shp = '正方形' if sh[2] - sh[1] == sh[4] - sh[3] else '長方形'
    st = f'$f(x,\\ y) = {ft}$ とし，領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {cond}\\right\\}}') + 'とする．次の問いに答えよ．' + BR + '(1) $D$ の内部で $f_{x} = f_{y} = 0$ となる点と，その点での $f(x,\\ y)$ の値を求めよ．' + BR + f'(2) $D$ の境界({shp}の辺)の上での $f(x,\\ y)$ の最大値と最小値を求めよ．' + BR + '(3) $D$ における $f(x,\\ y)$ の最大値と最小値，およびそのときの点 $(x,\\ y)$ を求めよ．'
    fx = {(i - 1, j): i * c for (i, j), c in f.items() if i}
    fy = {(i, j - 1): j * c for (i, j), c in f.items() if j}
    s1 = '(1) 偏微分すると' + dm(f'f_{{x}} = {ptex(fx)},\\qquad f_{{y}} = {ptex(fy)}')
    p, q = (o['p'], o['q'])
    if o['kd'] == 'quad':
        s1 += f'$f_{{x}} = 0$，$f_{{y}} = 0$ を連立方程式として解くと，$(x,\\ y) = {P2((p, q))}$ であり，これは $D$ の内部の点である．'
    else:
        s1 += f"$f_{{x}} = 0$ より $x = \\pm {p}$，$f_{{y}} = 0$ より $y = {(chr(92) + 'pm ' if o['kd'] == 'cub' else '')}{q}$ なので，$f_{{x}} = f_{{y}} = 0$ となる点は " + '，'.join((f'${P2(z)}$' for z in o['St'])) + ' である．'
    if len(o['St']) > 1:
        s1 += 'このうち ' + '，'.join((f'${P2(z)}$' for z in o['In'])) + ' が $D$ の内部にある．' if len(o['In']) < len(o['St']) else 'すべて $D$ の内部にある．'
    s1 += 'その点での値は' + dm(',\\qquad '.join((f'f{P2(z)} = {dfr(pev(f, *z))}' for z in o['In'])))
    sol = [s1, '(2) 境界を，辺ごとに1変数の関数として調べる．それぞれの辺での最大・最小は，辺の途中で導関数が $0$ になる点か，辺の端の点でとる．']
    for e, lo, hi, g, cr in o['E']:
        v = 'y' if e[0] == 'x' else 'x'
        nm = f'$y = {sh[1]} - x$' if e[0] == 's' else f'${e[0]} = {e[1]}$'
        d = {k - 1: k * c for k, c in g.items() if k}
        pt = (lambda t: (F(e[1]), t)) if e[0] == 'x' else (lambda t: (t, F(e[1]))) if e[0] == 'y' else lambda t: (t, e[1] - t)
        s = f'・辺 {nm}(${lo} \\leqq {v} \\leqq {hi}$)の上では' + dm(f'f = {p1(g, v)},\\qquad \\dfrac{{df}}{{d{v}}} = {p1(d, v)}')
        if cr:
            s += f'$\\dfrac{{df}}{{d{v}}} = 0$ となるのは，辺の途中では ' + '，'.join((f'${v} = {dfr(t)}$' for t, _ in cr)) + ' で' + dm(',\\qquad '.join((f'f{P2(pt(t))} = {dfr(w)}' for t, w in cr)))
        else:
            s += f'辺の途中に，$\\dfrac{{df}}{{d{v}}} = 0$ となる点はない．'
        sol.append(s)
    sol.append(f'・{shp}の頂点での値は' + dm(',\\quad '.join((f'f{P2(z)} = {dfr(pev(f, *z))}' for z in o['cor'][:2]))) + dm(',\\quad '.join((f'f{P2(z)} = {dfr(pev(f, *z))}' for z in o['cor'][2:]))))
    pl = lambda t: '，'.join((f'${P2(z)}$' for z in t[1]))
    sol.append(f"これらをくらべると，境界の上での最大値は ${dfr(o['bM'][0])}$(点 {pl(o['bM'])})，最小値は ${dfr(o['bm'][0])}$(点 {pl(o['bm'])})である．")
    sol.append('(3) $D$ は境界をふくむ有界な領域で，$f$ は連続なので，最大値と最小値がある．それらは，$D$ の内部で $f_{x} = f_{y} = 0$ となる点か，境界の上の点でとる．(1) の値 ' + '，'.join((f'${dfr(pev(f, *z))}$' for z in o['In'])) + f" と，(2) の最大値 ${dfr(o['bM'][0])}$，最小値 ${dfr(o['bm'][0])}$ をくらべて" + dm(f"\\text{{最大値}}\\ {dfr(o['M'][0])}\\quad (\\text{{点}}\\ {jn((P2(z) for z in o['M'][1]))})") + dm(f"\\text{{最小値}}\\ {dfr(o['m'][0])}\\quad (\\text{{点}}\\ {jn((P2(z) for z in o['m'][1]))})"))
    A1 = jn((f'{P2(z)}\\ \\text{{で}}\\ {dfr(pev(f, *z))}' for z in o['In']))
    A3 = ext(o['M'], o['m'])
    iv = [(pev(f, *z), [z]) for z in o['In']]
    cs = {(F(x), F(y)): pev(f, x, y) for x, y in o['cor']}
    pk = lambda h: (h(cs.values()), [z for z, v in cs.items() if v == h(cs.values())][:2])
    bad = [(ext(o['bM'], o['bm']), '$D$ の内部の点での値ともくらべよう．'), (ext(pk(max), pk(min)), '頂点だけでなく，辺の途中と内部も調べよう．'), (ext(max(iv + [pk(max)]), min(iv + [pk(min)])), '辺の途中で導関数が $0$ になる点も調べよう．'), (ext(o['m'], o['M']), '最大値と最小値が逆になっている．'), (ext((o['M'][0] + 1, o['M'][1]), o['m']), '最大値を確かめよう．'), (ext(o['M'], (o['m'][0] - 1, o['m'][1])), '最小値を確かめよう．')]
    return mk_('閉じた範囲での最大・最小', st, [A1, ext(o['bM'], o['bm']), A3], bad, ['(2) 辺の上では，1つの変数だけの関数になる．', '(3) 内部の停留点での値と，境界での最大値・最小値をくらべる．'], sol, rng, {'kind': o['kd'], 'sh': sh, 'in': [tuple(map(int, z)) for z in o['In']], 'edge': [(float(z[0]), float(z[1])) for z in o['B'] if z not in [(F(x), F(y)) for x, y in o['cor']]]})

def f_sqmax(m):
    g = G(axes=True, W=4.2, H=3.2, wide=True)
    sh = m['sh']
    if sh[0] == 'tri':
        s = sh[1]
        g.area((0, 0), (s, 0), (0, s), color='blue')
    else:
        _, a, b, c, d = sh
        g.area((a, c), (b, c), (b, d), (a, d), color='blue')
    for z in m['in'] + m['edge']:
        g.dot(z, '')
    return g

PROOF = '\\text{証明は解説のとおり}'

def me(l):
    return add('A', co(-l, 'E')) if l else 'A'

def pr(l):
    return f'({me(l)})' if l else 'A'

def g_quadproof(rng):
    a, b = sorted(rng.sample(range(-3, 4), 2), reverse=True)
    s, q = (a + b, a * b)
    rel = 'A^{2} = ' + (add(co(s, 'A') if s else '', co(-q, 'E') if q else '') or 'O')
    zero = add('A^{2}', co(-s, 'A') if s else '', co(q, 'E') if q else '')
    L, d = ('\\lambda', a - b)
    ch = add(f'{L}^{{2}}', co(-s, L) if s else '', str(q) if q else '')
    lf = lambda l: f'({add(L, str(-l))})' if l else L
    fr = '' if d == 1 else f'\\dfrac{{1}}{{{d}}}'
    vx = lambda t: f'\\vec{{{t}}}'
    Y, Z = (f"{vx('y')} = {fr}{pr(b)}{vx('x')}", f"{vx('z')} = -{fr}{pr(a)}{vx('x')}")
    mul_ = lambda l, t: co(l, vx(t)) if l else '\\vec{0}'
    fac_ = (pr(a) + pr(b)).replace('AA', 'A^{2}')
    sol = [f"(1) $A$ の固有値を ${L}$，固有ベクトルを ${vx('x')}$ とすると，$A{vx('x')} = {L}{vx('x')}$，${vx('x')} \\neq \\vec{{0}}$ である．両辺に左から $A$ をかけると" + dm(f"A^{{2}}{vx('x')} = {L} A{vx('x')} = {L}^{{2}}{vx('x')}") + f"$A$ のみたす式を移項すると ${zero} = O$ なので，これを ${vx('x')}$ にかけて" + dm(f"\\left({ch}\\right){vx('x')} = \\vec{{0}}") + f"${vx('x')} \\neq \\vec{{0}}$ なので ${ch} = 0$ である．左辺を因数分解すると" + dm(f'{lf(a)}{lf(b)} = 0') + f'よって，${L} = {a}$ または ${L} = {b}$ である．(証明終わり)', f"(2) まず，${vx('y')} + {vx('z')}$ を計算すると" + dm(f"{vx('y')} + {vx('z')} = {fr}\\left\\{{{(pr(b) if b else 'A')} - {(pr(a) if a else 'A')}\\right\\}}{vx('x')} = {(fr + ' ' + chr(92) + 'cdot ' if d != 1 else '')}{co(d, 'E')}{vx('x')} = {vx('x')}"), f'次に，$A$ のみたす式を移項して因数分解すると' + dm(f'{pr(a)}{pr(b)} = {pr(b)}{pr(a)} = {zero} = O') + 'なので' + dm(f"{pr(a)}{vx('y')} = {fr}{pr(a)}{pr(b)}{vx('x')} = \\vec{{0}},\\qquad {pr(b)}{vx('z')} = -{fr}{pr(b)}{pr(a)}{vx('x')} = \\vec{{0}}") + 'つまり' + dm(f"A{vx('y')} = {mul_(a, 'y')},\\qquad A{vx('z')} = {mul_(b, 'z')}") + 'である．', f"固有値 ${a}$，${b}$ に対して，$A{vx('v')} = {mul_(a, 'v')}$ をみたすベクトル全体を $V_{{1}}$，$A{vx('v')} = {mul_(b, 'v')}$ をみたすベクトル全体を $V_{{2}}$ とする．${vx('y')}$ は $V_{{1}}$ に，${vx('z')}$ は $V_{{2}}$ に入るので，どんな ${vx('x')}$ も，$V_{{1}}$ のベクトルと $V_{{2}}$ のベクトルの和で表される．", f"$V_{{1}}$ の基底と $V_{{2}}$ の基底を合わせたベクトルの組を考える．異なる固有値に対する固有ベクトルは1次独立なので，この組は1次独立である．また，どんな ${vx('x')}$ もこの組の1次結合で表される．よって，この組は $n$ 次元の数ベクトル空間の基底で，$n$ 個の固有ベクトルからなる．$n$ 個の1次独立な固有ベクトルがあるので，$A$ は対角化可能である．(証明終わり)"]
    kind = rng.choice(['dim', 'dim', 'pow'])
    if kind == 'dim':
        n = rng.randint(3, 6)
        k = rng.randint(1, n - 1)
        m = n - k
        t = a * k + b * m
        c = rng.choice([x for x in (-2, -1, 1, 2, 3) if (a + x) * (b + x)] or [4])
        dv, dc = (a ** k * b ** m, (a + c) ** k * (b + c) ** m)
        if abs(dv) > 200 or abs(dc) > 200:
            raise Retry
        sh = add('A', co(c, 'E'))
        q3 = f'(3) $n = {n}$ で，$A$ の対角成分の和(トレース)が ${t}$ のとき，固有値 ${a}$，${b}$ に対する固有空間の次元と，行列式 $|A|$，$|{sh}|$ の値を求めよ．'
        T = lambda u, v, x, y: f'\\text{{次元は順に}}\\ {u},\\ {v},\\ \\ |A| = {x},\\ |{sh}| = {y}'
        A3 = T(k, m, dv, dc)
        pwr = lambda x, e: f'{pn(x)}^{{{e}}}' if e > 1 else pn(x)
        sol.append(f'(3) 固有値 ${a}$，${b}$ に対する固有空間の次元を，それぞれ $p$，$q$ とする．(2) より，正則行列 $P$ を選んで，$D = P^{{-1}}AP$ を，対角成分が $p$ 個の ${a}$ と $q$ 個の ${b}$ である対角行列にできる．対角成分の和は，$A$ と $P^{{-1}}AP$ で等しいので' + dm(f"p + q = {n},\\qquad {add(co(a, 'p') if a else '', co(b, 'q') if b else '')} = {t}") + f'これを解くと $p = {k}$，$q = {m}$ である．')
        sol.append(f'行列式の値は，固有値をすべてかけたものなので' + dm(f'|A| = {pwr(a, k)} \\cdot {pwr(b, m)} = {dv}') + f'${sh}$ の固有値は，$A$ の固有値に ${c}$ を加えた ${a + c}$(${k}$ 個)と ${b + c}$(${m}$ 個)なので' + dm(f'|{sh}| = {pwr(a + c, k)} \\cdot {pwr(b + c, m)} = {dc}'))
        e1, e2 = (a ** m * b ** k, (a + c) ** m * (b + c) ** k)
        bad = [(T(m, k, e1, e2), 'トレースの式に代入して確かめよう．'), (T(k, m, dv, -dc), '符号を確かめよう．'), (T(k, m, dv, dv + c), f"$|{sh}|$ は $|A| {('+' if c > 0 else '-')} {abs(c)}$ ではない．"), (T(k, m, -dv if dv else 1, dc), '固有値をすべてかけよう．'), (T(k, m, dv, dc + 1), '計算を確かめよう．')]
        meta = {'kind': kind, 'a': a, 'b': b, 'n': n, 'c': c}
    else:
        k = rng.randint(4, 7)
        al, be = (F(a ** k - b ** k, d), F(a * b ** k - b * a ** k, d))
        if max(abs(al), abs(be)) > 400:
            raise Retry
        W = lambda x, y: f'A^{{{k}}} = ' + (add(co(x, 'A') if x else '', co(y, 'E') if y else '') or 'O')
        q3 = f'(3) (2) の結果を用いて，$A^{{{k}}}$ を $A$ と $E$ を用いて表せ．'
        A3 = W(al, be)
        ak, bk = (a ** k, b ** k)
        sol.append(f"(3) $A{vx('y')} = {mul_(a, 'y')}$，$A{vx('z')} = {mul_(b, 'z')}$ を ${k}$ 回使うと" + dm(f"A^{{{k}}}{vx('x')} = A^{{{k}}}{vx('y')} + A^{{{k}}}{vx('z')} = {add(*[f'{pn(l)}^{{{k}}}{vx(t)}' for l, t in ((a, 'y'), (b, 'z')) if l])}") + f"(2) の ${vx('y')}$，${vx('z')}$ の式を代入すると" + dm(f'= {fr}\\left\\{{' + add(*[co(c_, pr(l)) for c_, l in ((ak, b), (-bk, a)) if c_]) + f"\\right\\}}{vx('x')} = \\left({W(al, be).split(' = ')[1]}\\right){vx('x')}") + f"これがすべての ${vx('x')}$ について成り立つので" + dm(A3) + f'(検算) $A$ を固有値 ${a}$，${b}$ におきかえると，右辺は ${ak}$，${bk}$ になり，${pn(a)}^{{{k}}}$，${pn(b)}^{{{k}}}$ に等しい．')
        bad = [(W(al, -be if be else 1), '固有値を代入して確かめよう．'), (W(-al if al else 1, be), '固有値を代入して確かめよう．'), (W(al + 1, be), '計算を確かめよう．'), (W(al, be + 1), '計算を確かめよう．')]
        meta = {'kind': kind, 'a': a, 'b': b, 'k': k}
    st = f'$n$ 次正方行列 $A$ が，次の式をみたすとする．ただし，$E$ は $n$ 次の単位行列とし，$O$ は零行列とする．' + dm(rel) + '次の問いに答えよ．' + BR + f'(1) $A$ の固有値は，${a}$ と ${b}$ のほかにないことを示せ．' + BR + f"(2) $n$ 次元の列ベクトル ${vx('x')}$ に対して" + dm(f'{Y},\\qquad {Z}') + f"とおく．${vx('x')} = {vx('y')} + {vx('z')}$，$A{vx('y')} = {mul_(a, 'y')}$，$A{vx('z')} = {mul_(b, 'z')}$ であることを示し，$A$ が対角化可能であることを示せ．" + BR + q3
    return mk_('2次の関係式をみたす行列の対角化(証明)', st, [PROOF, PROOF, A3], bad, [f"(1) $A{vx('x')} = \\lambda{vx('x')}$ を2回使う．", '(2) 移項した式を因数分解する．1次独立な固有ベクトルが $n$ 個あれば，対角化可能である．'], sol, rng, meta)

EI = [PT('cu_qproof', '2次の関係式をみたす行列の対角化(誘導つきの証明)', often(g_quadproof, 60), '固有値と内積')]

LA = [PT('cu_sys4', '未知数4つの連立1次方程式(文字による場合分け)', often(g_sys4, 400), '連立1次方程式と行列式')]

PD = with_answer_fig([PT('cu_rtheta', 'r の範囲が θ の式になる2重積分', often(g_rtheta, 20), '偏微分・重積分'), PT('cu_sqmax', '長方形・三角形の範囲での最大・最小', g_sqmax, '偏微分・重積分')], {'cu_rtheta': f_rtheta, 'cu_sqmax': f_sqmax})
