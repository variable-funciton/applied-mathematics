# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import dataclasses
import functools
import math
import numpy as np

from .ex_core import Retry
from .fig_kit import G, S3, row, with_answer_fig
from .hen_book import trm
from .hen_book2 import PT
from .hen_book4 import fs
from .hen_book7 import jn
from .hen_book8 import mk_
from .hen_book9 import cross, dot, lin3, shf
from .lib_book import dfr, dm
from .lx_book import cv
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .vb_book import add


vec = lambda v: ('\\left(%s\\right)' if any((F(x).denominator > 1 for x in v)) else '(%s)') % jn((dfr(x) for x in v))

V = lambda s: f'\\vec{{{s}}}'

def g_dep(rng):
    a, b = ([rng.randint(-3, 3) for _ in range(3)] for _ in range(2))
    n = cross(a, b)
    nn = dot(n, n)
    if nn == 0 or nn > 200 or a.count(0) > 1 or (b.count(0) > 1) or (max(map(abs, a + b)) < 2) or any((x == y == 0 for x, y in zip(a, b))):
        raise Retry
    s, t = (rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, -1, -2, 3, -3]))
    c = [s * x + t * y for x, y in zip(a, b)]
    if max(map(abs, c)) > 9 or (abs(s), abs(t)) == (1, 1):
        raise Retry
    i = rng.randrange(3)
    j, k = [m for m in range(3) if m != i]
    d2 = a[j] * b[k] - a[k] * b[j]
    if d2 == 0 or abs(n[i]) > 9:
        raise Retry
    g = math.gcd(*n)
    m = [x // g for x in n]
    if next((x for x in m if x)) < 0:
        m = [-x for x in m]
    mm = dot(m, m)
    ct = [str(x) for x in c]
    ct[i] = 'p'
    p2 = c[i] + rng.choice([1, 2, 3, -1, -2, -3])
    vol = abs(n[i] * (p2 - c[i]))
    det = add(trm(n[i], 'p'), str(-n[i] * c[i]) if c[i] else '')
    st = '3つのベクトル' + dm(f"{V('a')} = {cv(a)},\\quad {V('b')} = {cv(b)},\\quad {V('c')} = {cv(ct)}") + 'について，次の問いに答えよ．' + BR + f"(1) ${V('a')}$，${V('b')}$ の両方に垂直な単位ベクトルをすべて求めよ．" + BR + f"(2) ${V('a')}$，${V('b')}$，${V('c')}$ が1次従属になるような $p$ の値を求めよ．また，そのとき，${V('c')}$ を ${V('a')}$，${V('b')}$ の1次結合で表せ．" + BR + f"(3) $p = {p2}$ のとき，${V('a')}$，${V('b')}$，${V('c')}$ を3辺とする平行六面体の体積を求めよ．"
    prs = [(1, 2), (2, 0), (0, 1)]
    cr = cv([f'{pn(a[u])} \\cdot {pn(b[v])} - {pn(a[v])} \\cdot {pn(b[u])}' for u, v in prs])
    un = (f'\\pm\\dfrac{{1}}{{{rq(mm)}}}' if mm > 1 else '\\pm') + cv(m)
    comb = add(co(s, V('a')), co(t, V('b')))
    e = lambda r: add(trm(a[r], 's'), trm(b[r], 't'))
    rest = [x for x in range(3) if x != i]
    dt = f"{V('a')} \\times {V('b')}"
    sc = ' + '.join((f"{pn(n[r])} \\cdot {(pn(c[r]) if r != i else 'p')}" for r in range(3)))
    sol = [f"(1) 外積 ${dt}$ は，${V('a')}$，${V('b')}$ の両方に垂直である．" + dm(f'{dt} = {cr} = {cv(n)}' + (f' = {co(g if [x * g for x in m] == n else -g, cv(m))}' if [m[0], m[1], m[2]] != n else '')) + f"両方に垂直なベクトルは $\\vec{{n}} = {vec(m)}$ に平行で，$|\\vec{{n}}| = \\sqrt{{{' + '.join((pn(x) + '^{2}' for x in m))}}} = {rq(mm)}$ なので，求める単位ベクトルは" + dm(un), f"(2) 3つのベクトルが1次従属になるのは，${V('a')}$，${V('b')}$，${V('c')}$ を列とする行列式が $0$ のときである．この行列式は $({dt}) \\cdot {V('c')}$ に等しいので" + dm(f"({dt}) \\cdot {V('c')} = {sc} = {det}") + f"これが $0$ になるのは $p = {c[i]}$ のときである．このとき，${V('c')} = s{V('a')} + t{V('b')}$ とおいて成分をくらべると" + dm('\\left\\{\\begin{aligned} ' + ' \\\\ '.join((f'{e(r)} &= {c[r]}' for r in range(3))) + ' \\end{aligned}\\right.') + f'第{rest[0] + 1}式と第{rest[1] + 1}式から $s = {s}$，$t = {t}$ となり，第{i + 1}式も成り立つ．よって' + dm(f"{V('c')} = {comb}"), f"(3) 平行六面体の体積は $\\left|({dt}) \\cdot {V('c')}\\right|$ である．(2) の式に $p = {p2}$ を代入して" + dm(f"\\left|{(f'{n[i]} \\cdot {pn(p2)}' if n[i] not in (1, -1) else str(p2) if n[i] == 1 else '-' + pn(p2))}{((f' + {-n[i] * c[i]}' if n[i] * c[i] < 0 else f' - {n[i] * c[i]}') if c[i] else '')}\\right| = {vol}")]
    ans = [un, f"p = {c[i]},\\ {V('c')} = {comb}", str(vol)]
    bad = [(str(x), '行列式の値の計算を確かめよう．') for x in (2 * vol, vol + 1, vol + 3, vol + 5)]
    return mk_('1次従属の条件と垂直な単位ベクトル', st, ans, bad, ['(1) 外積を使う．', '(2) 3つのベクトルを並べた行列式が $0$ になる条件を考える．', '(3) 行列式の絶対値が体積になる．'], sol, rng, {'kind': None, 'i': i, 'a': a, 'b': b, 'c': c, 'p': p2})

def xp(k, b='x'):
    return '1' if k == 0 else b if k == 1 else f'{b}^{{{k}}}'

def ex(k):
    return 'e^{' + co(k, 'x') + '}'

def ode1(rng):
    kind = rng.choice(['sep', 'lin', 'exp', 'hom'])
    s = rng.choice([1, 2, 3, -1, -2])
    if kind == 'sep':
        m = rng.choice([1, 2, 3, -2, -3])
        k = s * (m + 1)
        rhs = co(k, xp(m) + 'y^{2}') if m > 0 else ('-' if k < 0 else '') + f"\\dfrac{{{co(abs(k), 'y^{2}')}}}{{{xp(-m)}}}"
        fx = co(k, xp(m)) if m > 0 else ('-' if k < 0 else '') + f'\\dfrac{{{abs(k)}}}{{{xp(-m)}}}'
        G_ = co(s, xp(m + 1)) if m > 0 else ('-' if s < 0 else '') + f'\\dfrac{{{abs(s)}}}{{{xp(-m - 1)}}}'
        neg = G_[1:] if G_[0] == '-' else '-' + G_
        a = f"y = \\dfrac{{1}}{{C {('+' if neg[0] != '-' else '-')} {neg.lstrip('-')}}}" if m > 0 else f"y = \\dfrac{{{xp(-m - 1)}}}{{{add(co(1, 'C' + xp(-m - 1)), str(-s))}}}"
        sol = '変数分離形である．$y \\neq 0$ のとき，両辺を $y^{2}$ でわって積分すると' + dm(f'\\int \\dfrac{{1}}{{y^{{2}}}}\\,dy = \\int {fx}\\,dx') + f'$c$ を定数として' + dm(f'-\\dfrac{{1}}{{y}} = {G_} + c') + '$C = -c$ とおいて $y$ について解くと' + dm(a) + '(このほかに，$y = 0$ も解である．)'
        a += '\\ (\\text{および}\\ y = 0)'
        return (kind, "y' = " + rhs, a, sol, (m, k))
    if kind == 'lin':
        m, n = (rng.randint(1, 3), rng.randint(1, 3))
        k = s * (n + m + 1)
        p = '\\dfrac{y}{x}' if m == 1 else f'\\dfrac{{{m}y}}{{x}}'
        a = 'y = ' + add(co(s, xp(n + 1)), f'\\dfrac{{C}}{{{xp(m)}}}')
        sol = f"1階線形微分方程式である．積分因子は $e^{{\\int \\frac{{{m}}}{{x}}\\,dx}} = e^{{{co(m, chr(92) + 'log x')}}} = {xp(m)}$ なので，両辺に ${xp(m)}$ をかけると" + dm(f"\\left({xp(m)}y\\right)' = {co(k, xp(m + n))}") + '両辺を積分して' + dm(f'{xp(m)}y = {co(s, xp(m + n + 1))} + C') + 'よって' + dm(a)
        return (kind, f"y' + {p} = {co(k, xp(n))}", a, sol, (m, n, k))
    if kind == 'exp':
        a_, b_ = (rng.randint(1, 3), rng.randint(1, 3))
        E_ = 'e^{' + co(-a_, 'x^{2}') + '}'
        a = f"y = ({add(co(b_, 'x^{2}'), 'C')}){E_}"
        sol = f"1階線形微分方程式である．積分因子は $e^{{\\int {2 * a_}x\\,dx}} = e^{{{co(a_, 'x^{2}')}}}$ なので，両辺に $e^{{{co(a_, 'x^{2}')}}}$ をかけると" + dm(f"\\left(e^{{{co(a_, 'x^{2}')}}}y\\right)' = {2 * b_}x") + '両辺を積分して' + dm(f"e^{{{co(a_, 'x^{2}')}}}y = {co(b_, 'x^{2}')} + C") + 'よって' + dm(a)
        return (kind, f"y' + {2 * a_}xy = {2 * b_}x{E_}", a, sol, (a_, b_))
    k = rng.choice([1, 2, 3, -1, -2])
    a = f"y^{{2}} = x^{{2}}({add(co(2 * k, chr(92) + 'log x'), 'C')})"
    q = lambda t, u: f"\\dfrac{{{(co(abs(k), t) if t != '1' else abs(k))}}}{{{u}}}"
    sg = '+' if k > 0 else '-'
    sol = "同次形である．$v = \\dfrac{y}{x}$ とおくと，$y = vx$，$y' = v + xv'$ なので" + dm(f"v + xv' = v {sg} {q('1', 'v')}\\quad \\text{{より}}\\quad xv' = {('' if k > 0 else '-')}{q('1', 'v')}") + '変数を分離して積分すると' + dm(f"\\int v\\,dv = {('' if k > 0 else '-')}\\int {q('1', 'x')}\\,dx") + '$c$ を定数として' + dm(f"\\dfrac{{v^{{2}}}}{{2}} = {co(k, chr(92) + 'log x')} + c") + '両辺を2倍し，$v = \\dfrac{y}{x}$ をもどして，$C = 2c$ とおくと' + dm(a)
    return (kind, f"y' = \\dfrac{{y}}{{x}} {sg} {q('x', 'y')}", a, sol, (k,))

def ode2(rng):
    kind = rng.choice(['nox', 'nox', 'noy', 'noy', 'sq'])
    if kind == 'noy':
        m, d = (rng.randint(1, 3), rng.randint(1, 3))
        n = m + d
        s = rng.choice([1, 1, 2, -1])
        q = s * (n + 1)
        k = q * d
        if abs(k) > 24:
            raise Retry
        a = f"y = {add(co(s, xp(n + 1)), 'C_{1}' + xp(m + 1), 'C_{2}')}"
        p_ = '\\dfrac{p}{x}' if m == 1 else f'\\dfrac{{{m}p}}{{x}}'
        sol = f"$y$ をふくまないので，$p = y'$ とおくと，$y'' = p'$ である．両辺を $x$ でわると，$p$ の1階線形微分方程式になる．" + dm(f"p' - {p_} = {co(k, xp(n - 1))}") + f'両辺に積分因子 $\\dfrac{{1}}{{{xp(m)}}}$ をかけると' + dm(f"\\left(\\dfrac{{p}}{{{xp(m)}}}\\right)' = {(co(k, xp(d - 1)) if d > 1 else k)}") + '$c$ を定数として' + dm(f"\\dfrac{{p}}{{{xp(m)}}} = {co(q, xp(d))} + c\\quad \\text{{より}}\\quad y' = p = {add(co(q, xp(n)), 'c' + xp(m))}") + 'もう一度積分して' + dm(f"y = {add(co(s, xp(n + 1)), f'{chr(92)}dfrac{{c}}{{{m + 1}}}' + xp(m + 1), 'C_{2}')}") + f'$C_{{1}} = \\dfrac{{c}}{{{m + 1}}}$ とおくと' + dm(a)
        return (kind, f"xy'' = {add(co(m, chr(121) + chr(39)), co(k, xp(n)))}", a, sol, (m, n, k))
    if kind == 'sq':
        k = rng.choice([1, 2, 3, -1, -2, -3])
        lead = '-\\log|C_{1} - x|' if k == 1 else '\\log|x + C_{1}|' if k == -1 else f'-\\dfrac{{1}}{{{k}}}\\log|C_{{1}} - {k}x|' if k > 0 else f'\\dfrac{{1}}{{{-k}}}\\log|{-k}x + C_{{1}}|'
        den = 'C_{1} - ' + co(k, 'x') if k > 0 else co(-k, 'x') + ' + C_{1}'
        a = f'y = {lead} + C_{{2}}'
        sol = "$y$ をふくまないので，$p = y'$ とおくと，$y'' = p'$ である．" + dm(f"p' = {co(k, 'p^{2}')}") + '$p \\neq 0$ のとき，変数を分離して積分すると' + dm(f"\\int \\dfrac{{1}}{{p^{{2}}}}\\,dp = \\int {k}\\,dx\\quad \\text{{より}}\\quad -\\dfrac{{1}}{{p}} = {co(k, 'x')} + c") + '$C_{1} = -c$ とおくと' + dm(f"y' = p = \\dfrac{{1}}{{{den}}}") + 'もう一度積分して' + dm(a) + '($p = 0$ のときは，$y$ は定数で，これも解である．)'
        a += '\\ (\\text{および}\\ y = C)'
        return (kind, f"y'' = {co(k, '(y' + chr(39) + ')^{2}')}", a, sol, (k,))
    k = rng.choice([1, 2, 3, -1])
    lhs = "yy'' " + ('+' if k > 0 else '-') + ' ' + co(abs(k), "(y')^{2}")
    head = "$x$ をふくまないので，$p = y'$ とおいて，$p$ を $y$ の関数とみる．このとき" + dm("y'' = \\dfrac{dp}{dx} = \\dfrac{dp}{dy} \\cdot \\dfrac{dy}{dx} = p\\dfrac{dp}{dy}") + 'なので，微分方程式は' + dm(f"yp\\dfrac{{dp}}{{dy}} {('+' if k > 0 else '-')} {co(abs(k), 'p^{2}')} = 0") + '$p \\neq 0$ のとき，両辺を $p$ でわって変数を分離すると' + dm(f"\\int \\dfrac{{1}}{{p}}\\,dp = {co(-k, chr(92) + 'int ' + chr(92) + 'dfrac{1}{y}')}\\,dy") + dm(f"\\log|p| = {co(-k, chr(92) + 'log|y|')} + c")
    if k == -1:
        a = 'y = C_{2}e^{C_{1}x}'
        sol = head + 'よって，$C_{1} = \\pm e^{c}$ とおくと $p = C_{1}y$，つまり' + dm('\\dfrac{dy}{dx} = C_{1}y') + 'これは変数分離形なので' + dm(a) + '($p = 0$ のとき，$y$ は定数で，$C_{1} = 0$ とすればこの式にふくまれる．)'
    else:
        a = f'y^{{{k + 1}}} = C_{{1}}x + C_{{2}}'
        sol = head + f"よって，$A = \\pm e^{{c}}$ とおくと $p = \\dfrac{{A}}{{{xp(k, 'y')}}}$，つまり" + dm(f"{xp(k, 'y')}\\dfrac{{dy}}{{dx}} = A") + '両辺を $x$ で積分して' + dm(f"\\dfrac{{{xp(k + 1, 'y')}}}{{{k + 1}}} = Ax + B") + f'両辺を ${k + 1}$ 倍して，$C_{{1}} = {k + 1}A$，$C_{{2}} = {k + 1}B$ とおくと' + dm(a) + '($p = 0$ のとき，$y$ は定数で，$C_{1} = 0$ とすればこの式にふくまれる．)'
    return (kind, lhs + ' = 0', a, sol, (k,))

def ode3(rng):
    kind = rng.choice(['one', 'one', 'dbl', 'trig', 'trig', 'case'])
    s = rng.choice([1, 2, 3, -1, -2])
    L = '\\lambda'
    chars = lambda b, c: add(L + '^{2}', trm(b, L), trm(c, '') if c else '')
    lhs = lambda b, c: add("y''", trm(b, "y'"), trm(c, 'y') if c else '')
    f1 = lambda r: L if r == 0 else f"({L} {('-' if r > 0 else '+')} {abs(r)})"
    e_ = lambda r: ex(r) if r else ''
    if kind == 'one':
        al, be = rng.sample([-3, -2, -1, 0, 1, 2, 3], 2)
        if al == 0:
            raise Retry
        k = s * (al - be)
        b, c = (-(al + be), al * be)
        r1, r2 = sorted((al, be))
        yh = add('C_{1}' + e_(r1), 'C_{2}' + e_(r2))
        a = f"y = {add(yh, co(s, 'x' + ex(al)))}"
        dd = lambda *t: '(' + add(*t) + ')' + ex(al)
        sol = f'特性方程式 ${chars(b, c)} = 0$ は ${f1(r1)}{f1(r2)} = 0$ となるので，$\\lambda = {r1},\\ {r2}$ である．よって，右辺を $0$ とした方程式の一般解は' + dm(f'y = {yh}') + f'右辺の ${ex(al)}$ は，この解の中にあるので，特殊解を $y = Ax{ex(al)}$ とおく．' + dm(f"y' = A{dd('1', trm(al, 'x'))},\\qquad y'' = A{dd(str(2 * al), trm(al * al, 'x'))}") + f'もとの方程式の左辺に代入すると，$x{ex(al)}$ の項は消えて' + dm(f"{co(al - be, 'A' + ex(al))} = {co(k, ex(al))}\\quad \\text{{より}}\\quad A = {s}") + 'よって，一般解は' + dm(a)
        return (kind, f'{lhs(b, c)} = {co(k, ex(al))}', a, sol, (b, c, k, al))
    if kind == 'dbl':
        al = rng.choice([1, 2, 3, -1, -2, -3])
        k, b, c = (2 * s, -2 * al, al * al)
        a = f"y = (C_{{1}} + C_{{2}}x){ex(al)} {('+' if s > 0 else '-')} {co(abs(s), 'x^{2}' + ex(al))}"
        sol = f'特性方程式 ${chars(b, c)} = 0$ は ${f1(al)}^{{2}} = 0$ となるので，$\\lambda = {al}$(2重解)である．よって，右辺を $0$ とした方程式の一般解は' + dm(f'y = (C_{{1}} + C_{{2}}x){ex(al)}') + f'${ex(al)}$ と $x{ex(al)}$ は，どちらもこの解の中にあるので，特殊解を $y = Ax^{{2}}{ex(al)}$ とおく．' + dm(f"y' = A({add('2x', trm(al, 'x^{2}'))}){ex(al)}") + dm(f"y'' = A({add('2', trm(4 * al, 'x'), trm(al * al, 'x^{2}'))}){ex(al)}") + f'もとの方程式の左辺に代入すると，$x{ex(al)}$，$x^{{2}}{ex(al)}$ の項は消えて' + dm(f'2A{ex(al)} = {co(k, ex(al))}\\quad \\text{{より}}\\quad A = {s}') + 'よって，一般解は' + dm(a)
        return (kind, f'{lhs(b, c)} = {co(k, ex(al))}', a, sol, (b, c, k, al))
    if kind == 'trig':
        w, fn = (rng.randint(1, 4), rng.choice(['sin', 'cos']))
        ot = 'cos' if fn == 'sin' else 'sin'
        T = lambda f: f"\\{f} {co(w, 'x')}"
        k = 2 * w * s * (-1 if fn == 'sin' else 1)
        yh = add('C_{1}' + T('cos'), 'C_{2}' + T('sin'))
        a = f"y = {add(yh, co(s, 'x' + T(ot)))}"
        z = {'sin': 'A = 0,\\ B = ' + str(s), 'cos': f'A = 0,\\ B = {s}'}
        A_, B_ = ('0', str(s)) if ot == 'sin' else (str(s), '0')
        del z
        sol = f"特性方程式 $\\lambda^{{2}} + {w * w} = 0$ の解は $\\lambda = \\pm {co(w, 'i')}$ なので，右辺を $0$ とした方程式の一般解は" + dm(f'y = {yh}') + f"右辺の ${T(fn)}$ は，この解の中にあるので，特殊解を $y = x(A{T('cos')} + B{T('sin')})$ とおく．微分すると" + dm(f"y'' = {2 * w}(-A{T('sin')} + B{T('cos')}) - {('' if w == 1 else w * w)}x(A{T('cos')} + B{T('sin')})") + 'もとの方程式の左辺に代入すると，$x$ のかかった項は消えて' + dm(f"{2 * w}(-A{T('sin')} + B{T('cos')}) = {co(k, T(fn))}") + f'両辺の係数をくらべて $A = {A_}$，$B = {B_}$ なので，一般解は' + dm(a)
        return (kind, f"y'' + {co(w * w, 'y')} = {co(k, T(fn))}", a, sol, (w, k, fn))
    w = rng.randint(1, 5)
    S = f'\\sqrt{{a^{{2}} - {w * w}}}'
    S2 = f'\\sqrt{{{w * w} - a^{{2}}}}'
    r1 = f'y = C_{{1}}e^{{(-a + {S})x}} + C_{{2}}e^{{(-a - {S})x}}'
    r2 = f"y = (C_{{1}} + C_{{2}}x)e^{{{co(-w, 'x')}}}"
    r3 = f'y = e^{{-ax}}\\left(C_{{1}}\\cos {S2}\\,x + C_{{2}}\\sin {S2}\\,x\\right)'
    a = f'a > {w}\\ \\text{{のとき}}\\ {r1};\\quad a = {w}\\ \\text{{のとき}}\\ {r2};\\quad 0 < a < {w}\\ \\text{{のとき}}\\ {r3}'
    sol = f'特性方程式 $\\lambda^{{2}} + 2a\\lambda + {w * w} = 0$ の解は' + dm(f'\\lambda = -a \\pm {S}') + f'である．$a > 0$ なので，$a$ と ${w}$ の大きさで場合を分ける．' + BR + f'\u3000$a > {w}$ のとき，異なる2つの実数解になるので' + dm(r1) + f'\u3000$a = {w}$ のとき，2重解 $\\lambda = {-w}$ になるので' + dm(r2) + f'\u3000$0 < a < {w}$ のとき，$\\lambda = -a \\pm {S2}\\,i$ となるので' + dm(r3)
    return (kind, f"y'' + 2ay' + {co(w * w, 'y')} = 0", a, sol, (w,))

def g_ode(rng):
    k1, q1, a1, s1, m1 = ode1(rng)
    k2, q2, a2, s2, m2 = ode2(rng)
    k3, q3, a3, s3, m3 = ode3(rng)
    st = '次の微分方程式の一般解を求めよ．ただし，$x > 0$ とし，$C$，$C_{1}$，$C_{2}$ は任意定数とする．また，(1)，(2) は，$y$ について解かずに，$x$，$y$ の関係式で答えてもよい．' + BR + f'(1) $\\displaystyle {q1}$' + BR + f'(2) $\\displaystyle {q2}$' + BR + f'(3) $\\displaystyle {q3}$' + ('($a$ は正の定数)' if k3 == 'case' else '')
    A3 = a3
    if k3 == 'case':
        bad = [(f"\\text{{すべての}}\\ a\\ \\text{{で}}\\ y = C_{{1}}e^{{-ax}} + C_{{2}}e^{{{co(-m3[0], 'x')}}}", '特性方程式の解で場合を分けよう．'), (f'\\text{{すべての}}\\ a\\ \\text{{で}}\\ y = (C_{{1}} + C_{{2}}x)e^{{-ax}}', '2重解になるのは1つの場合だけである．'), ('\\text{すべての}\\ a\\ \\text{で}\\ y = C_{1}\\cos ax + C_{2}\\sin ax', "$y'$ の項を忘れている．")]
    else:
        T = {'one': lambda: 'x' + ex(m3[3]), 'dbl': lambda: 'x^{2}' + ex(m3[3]), 'trig': lambda: 'x'}[k3]()
        i = a3.rindex(T) if k3 != 'trig' else a3.rindex('x\\')
        base = a3[:max(a3.rfind(' + ', 0, i), a3.rfind(' - ', 0, i))]
        tail = a3[i:]
        cur = a3[len(base):]
        no = tail[1:] if k3 != 'dbl' else tail.replace('x^{2}', 'x', 1)
        bad = [(base + (' - ' if cur.startswith(' + ') else ' + ') + cur[3:], '符号を確かめよう．'), (base + ' + 5' + tail, '係数を確かめよう．'), (base + ' + 7' + no, '右辺が，同次方程式の解の中にあるときは，特殊解の形を変える．')]
    return mk_('微分方程式の小問集', st, [a1, a2, A3], bad, ['(1) 変数分離形・同次形・1階線形のどれになるかを考える．', "(2) $p = y'$ とおく．", '(3) 右辺が，右辺を $0$ とした方程式の解にふくまれるかどうかを確かめる．' if k3 != 'case' else '(3) 特性方程式の解の種類で場合を分ける．'], ['(1) ' + s1, '(2) ' + s2, '(3) ' + s3], rng, {'kind': k3, 'k': (k1, k2, k3), 'v': (m1, m2, m3)})

def cases(rows):
    return '\\left\\{\\begin{array}{ll} ' + ' \\\\[6pt] '.join((f'{a} & ' + (f'\\left({b}\\right)' if 'dfrac' in b else f'({b})') for a, b in rows)) + ' \\end{array}\\right.'

def npi(k, s=''):
    k = F(k)
    top = (str(abs(k.numerator)) if abs(k.numerator) != 1 or not s else '') + s
    return ('-' if k < 0 else '') + f"\\dfrac{{{top}}}{{{('' if k.denominator == 1 else k.denominator)}n\\pi}}"

SR = '\\dfrac{a_{0}}{2} + \\sum_{n=1}^{\\infty} (a_{n}\\cos nx + b_{n}\\sin nx)'

PAR = '\\{1 - (-1)^{n}\\}'

def g_fcoef(rng):
    kind = rng.choice(['pulse', 'pulse', 'step', 'hcos', 'hsin'])
    H = rng.randint(1, 6)
    A0 = 'a_{0} = \\dfrac{1}{\\pi}\\int_{-\\pi}^{\\pi} f(x)\\,dx'
    AN = 'a_{n} = \\dfrac{1}{\\pi}\\int_{-\\pi}^{\\pi} f(x)\\cos nx\\,dx'
    BN = 'b_{n} = \\dfrac{1}{\\pi}\\int_{-\\pi}^{\\pi} f(x)\\sin nx\\,dx'
    hp = fs(F(1, 2))
    if kind == 'pulse':
        D = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(1, 6)])
        d = fs(D)
        nd = '\\dfrac{' + ('' if D.numerator == 1 else str(D.numerator)) + f'n\\pi}}{{{D.denominator}}}'
        f = cases([(H, f'|x| \\leqq {d}'), (0, f'{d} < |x| \\leqq \\pi')])
        q = ['$b_{n}\\ (n \\geqq 1)$ が $0$ になる理由を述べ，$a_{0}$ を求めよ．', '$a_{n}\\ (n \\geqq 1)$ を求めよ．', '$a_{n} = 0$ となる正の整数 $n$ をすべて求めよ．']
        an = npi(2 * H, f'\\sin {nd}').replace(f'\\dfrac{{{2 * H}\\sin {nd}}}{{n\\pi}}', f'\\dfrac{{{2 * H}}}{{n\\pi}}\\sin {nd}')
        z = D.denominator
        sol = ['(1) $f(-x) = f(x)$ なので，$f(x)$ は偶関数である．$f(x)\\sin nx$ は奇関数になるので，$b_{n} = 0$ である．また' + dm(f'{A0} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{{d}}} {H}\\,dx = \\dfrac{{2}}{{\\pi}} \\cdot {H} \\cdot {d} = {dfr(2 * H * D)}'), '(2) $f(x)\\cos nx$ は偶関数なので' + dm(f"{AN} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{{d}}} {('' if H == 1 else H)}\\cos nx\\,dx = \\dfrac{{{2 * H}}}{{\\pi}}\\left[\\dfrac{{\\sin nx}}{{n}}\\right]_{{0}}^{{{d}}} = {an}"), f"(3) $a_{{n}} = 0$ となるのは $\\sin {nd} = 0$ のときで，これは ${nd}$ が $\\pi$ の整数倍，つまり $\\dfrac{{{co(D.numerator, 'n')}}}{{{z}}}$ が整数のときである．よって，$n$ は ${z}$ の倍数である．" + dm(f'n = {z}m\\quad (m = 1,\\ 2,\\ 3,\\ \\cdots)')]
        ans = [f'\\text{{(理由は解説のとおり)}}\\ a_{{0}} = {dfr(2 * H * D)}', 'a_{n} = ' + an, f'n\\ \\text{{は}}\\ {z}\\ \\text{{の倍数}}']
        bad = [(f'n\\ \\text{{は}}\\ {v}\\ \\text{{の倍数}}', '$\\sin$ の中が $\\pi$ の整数倍になる条件を考えよう．') for v in (z + 1, 2 * z, z + 3)]
    elif kind == 'step':
        K = rng.choice([0, 0, 1, 2, 3, H])
        f = cases([(-K, '-\\pi \\leqq x < 0'), (H, '0 \\leqq x < \\pi')])
        S_ = H + K
        q = ['$a_{0}$ と $a_{n}\\ (n \\geqq 1)$ を求めよ．', '$b_{n}\\ (n \\geqq 1)$ を求めよ．', '$f(x)$ のフーリエ級数で $x = \\dfrac{\\pi}{2}$ として，$\\displaystyle 1 - \\dfrac{1}{3} + \\dfrac{1}{5} - \\dfrac{1}{7} + \\cdots$ の値を求めよ．']
        kt = lambda t: '' if K == 0 else f'\\int_{{-\\pi}}^{{0}} ({-K}){t}\\,dx + '
        hh = lambda t: f"\\int_{{0}}^{{\\pi}} {(H if H != 1 or not t else '')}{t}\\,dx"
        wrap = lambda t: f'\\dfrac{{1}}{{\\pi}}\\left({t}\\right)' if K else f'\\dfrac{{1}}{{\\pi}}{t}'
        bn = npi(S_, PAR)
        an_ = f'\\dfrac{{1}}{{\\pi}}\\left(' + (f'{-K}\\left[\\dfrac{{\\sin nx}}{{n}}\\right]_{{-\\pi}}^{{0}} + ' if K else '') + f"{('' if H == 1 else H)}\\left[\\dfrac{{\\sin nx}}{{n}}\\right]_{{0}}^{{\\pi}}\\right) = 0"
        bi = f'\\dfrac{{1}}{{\\pi}}\\left(' + (f"{('' if K == 1 else K)}\\left[\\dfrac{{\\cos nx}}{{n}}\\right]_{{-\\pi}}^{{0}} - " if K else '-') + f"{('' if H == 1 else H)}\\left[\\dfrac{{\\cos nx}}{{n}}\\right]_{{0}}^{{\\pi}}\\right)"
        bi2 = f"\\dfrac{{{('' if K == 1 else K)}{PAR} + {('' if H == 1 else H)}{PAR}}}{{n\\pi}}" + f' = {bn}' if K else bn
        sol = ['(1) 定義から' + dm(f"{A0} = {wrap(kt('') + hh(''))} = {(f'{-K} + {H} = {H - K}' if K else H)}") + dm(f'{AN} = {an_}') + '($\\sin n\\pi = 0$ を使った．)', '(2) 定義から' + dm(f'{BN} = {bi}') + '$\\cos n\\pi = (-1)^{n}$ なので' + dm(f'b_{{n}} = {bi2}'), f'(3) $b_{{n}}$ は，$n$ が偶数のとき $0$，奇数のとき ${npi(2 * S_)}$ なので，フーリエ級数は' + dm(f"{(dfr(F(H - K, 2)) + ' + ' if H != K else '')}\\dfrac{{{2 * S_}}}{{\\pi}}\\left(\\sin x + \\dfrac{{\\sin 3x}}{{3}} + \\dfrac{{\\sin 5x}}{{5}} + \\cdots\\right)") + f'$x = \\dfrac{{\\pi}}{{2}}$ で $f(x)$ は連続なので，級数の値は $f\\left(\\dfrac{{\\pi}}{{2}}\\right) = {H}$ に等しい．$\\sin\\dfrac{{\\pi}}{{2}} = 1$，$\\sin\\dfrac{{3\\pi}}{{2}} = -1$，$\\cdots$ なので' + dm(f"{H} = {(dfr(F(H - K, 2)) + ' + ' if H != K else '')}\\dfrac{{{2 * S_}}}{{\\pi}}\\left(1 - \\dfrac{{1}}{{3}} + \\dfrac{{1}}{{5}} - \\cdots\\right)") + 'よって' + dm('1 - \\dfrac{1}{3} + \\dfrac{1}{5} - \\dfrac{1}{7} + \\cdots = \\dfrac{\\pi}{4}')]
        ans = [f'a_{{0}} = {H - K},\\ a_{{n}} = 0', 'b_{n} = ' + bn, '\\dfrac{\\pi}{4}']
        bad = [(t, '$x = \\dfrac{\\pi}{2}$ での $f(x)$ の値を確かめよう．') for t in ('\\dfrac{\\pi}{2}', '\\dfrac{\\pi}{8}', '\\dfrac{\\pi^{2}}{8}')]
    elif kind == 'hcos':
        f = cases([(co(H, '\\cos x'), f'|x| \\leqq {hp}'), (0, f'{hp} < |x| \\leqq \\pi')])
        q = ['$b_{n}\\ (n \\geqq 1)$ が $0$ になる理由を述べ，$a_{0}$ を求めよ．', '$a_{1}$ を求めよ．', '$a_{n}\\ (n \\geqq 2)$ を求めよ．']
        h_ = '' if H == 1 else str(H)
        an = f'-\\dfrac{{{2 * H}}}{{(n^{{2}} - 1)\\pi}}\\cos\\dfrac{{n\\pi}}{{2}}'
        sol = ['(1) $f(-x) = f(x)$ なので，$f(x)$ は偶関数である．$f(x)\\sin nx$ は奇関数になるので，$b_{n} = 0$ である．また' + dm(f'{A0} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{{hp}}} {h_}\\cos x\\,dx = \\dfrac{{{2 * H}}}{{\\pi}}\\Bigl[\\sin x\\Bigr]_{{0}}^{{{hp}}} = \\dfrac{{{2 * H}}}{{\\pi}}'), '(2) $f(x)\\cos x$ は偶関数なので' + dm(f'a_{{1}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{{hp}}} {h_}\\cos^{{2}} x\\,dx = \\dfrac{{{H}}}{{\\pi}}\\int_{{0}}^{{{hp}}} (1 + \\cos 2x)\\,dx') + dm(f'= \\dfrac{{{H}}}{{\\pi}}\\left[x + \\dfrac{{\\sin 2x}}{{2}}\\right]_{{0}}^{{{hp}}} = {dfr(F(H, 2))}'), '(3) 積を和に直す公式 $\\cos x\\cos nx = \\dfrac{1}{2}\\{\\cos(n + 1)x + \\cos(n - 1)x\\}$ を使うと' + dm(f'a_{{n}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{{hp}}} {h_}\\cos x\\cos nx\\,dx = \\dfrac{{{H}}}{{\\pi}}\\int_{{0}}^{{{hp}}} \\{{\\cos(n + 1)x + \\cos(n - 1)x\\}}\\,dx') + dm(f'= \\dfrac{{{H}}}{{\\pi}}\\left\\{{\\dfrac{{1}}{{n + 1}}\\sin\\dfrac{{(n + 1)\\pi}}{{2}} + \\dfrac{{1}}{{n - 1}}\\sin\\dfrac{{(n - 1)\\pi}}{{2}}\\right\\}}') + '$\\sin\\dfrac{(n + 1)\\pi}{2} = \\cos\\dfrac{n\\pi}{2}$，$\\sin\\dfrac{(n - 1)\\pi}{2} = -\\cos\\dfrac{n\\pi}{2}$ なので' + dm(f'a_{{n}} = \\dfrac{{{H}}}{{\\pi}}\\left(\\dfrac{{1}}{{n + 1}} - \\dfrac{{1}}{{n - 1}}\\right)\\cos\\dfrac{{n\\pi}}{{2}} = {an}')]
        ans = [f'\\text{{(理由は解説のとおり)}}\\ a_{{0}} = \\dfrac{{{2 * H}}}{{\\pi}}', f'a_{{1}} = {dfr(F(H, 2))}', 'a_{n} = ' + an]
        bad = [('a_{n} = ' + t, '積を和に直す公式と，その後の計算を確かめよう．') for t in (an[1:], an.replace(f'\\dfrac{{{2 * H}}}', f'\\dfrac{{{4 * H}}}'), an.replace('\\cos', '\\sin'))]
    else:
        f = cases([(0, '-\\pi \\leqq x < 0'), (co(H, '\\sin x'), '0 \\leqq x < \\pi')])
        h_ = '' if H == 1 else str(H)
        q = ['$a_{0}$ と $b_{1}$ を求めよ．', '$a_{n}\\ (n \\geqq 2)$ を求めよ．', '$a_{1} = 0$，$b_{n} = 0\\ (n \\geqq 2)$ であることを用いて，$f(x)$ のフーリエ級数を，$0$ でない項だけで，はじめの5つの項(定数の項をふくむ)まで書け．']
        an = f'-\\dfrac{{{h_}\\{{1 + (-1)^{{n}}\\}}}}{{(n^{{2}} - 1)\\pi}}'
        ser = f'{H}\\left(\\dfrac{{1}}{{\\pi}} + \\dfrac{{1}}{{2}}\\sin x - \\dfrac{{2}}{{3\\pi}}\\cos 2x - \\dfrac{{2}}{{15\\pi}}\\cos 4x - \\dfrac{{2}}{{35\\pi}}\\cos 6x - \\cdots\\right)'
        t = lambda k, c, v: f" - {(dfr(F(2 * H * 1, 1)) if 0 else '')}\\dfrac{{{F(2 * H, k).numerator}}}{{{('' if F(2 * H, k).denominator == 1 else F(2 * H, k).denominator)}\\pi}}\\cos {v}x"
        ser = f"\\dfrac{{{H}}}{{\\pi}} + {co(F(H, 2), chr(92) + 'sin x')}" + t(3, 0, 2) + t(15, 0, 4) + t(35, 0, 6) + ' - \\cdots'
        sol = ['(1) 定義から' + dm(f'{A0} = \\dfrac{{1}}{{\\pi}}\\int_{{0}}^{{\\pi}} {h_}\\sin x\\,dx = \\dfrac{{{H}}}{{\\pi}}\\Bigl[-\\cos x\\Bigr]_{{0}}^{{\\pi}} = \\dfrac{{{2 * H}}}{{\\pi}}') + dm(f'b_{{1}} = \\dfrac{{1}}{{\\pi}}\\int_{{0}}^{{\\pi}} {h_}\\sin^{{2}} x\\,dx = \\dfrac{{{H}}}{{2\\pi}}\\int_{{0}}^{{\\pi}} (1 - \\cos 2x)\\,dx = {dfr(F(H, 2))}'), '(2) 積を和に直す公式 $\\sin x\\cos nx = \\dfrac{1}{2}\\{\\sin(n + 1)x - \\sin(n - 1)x\\}$ を使うと' + dm(f'a_{{n}} = \\dfrac{{1}}{{\\pi}}\\int_{{0}}^{{\\pi}} {h_}\\sin x\\cos nx\\,dx = \\dfrac{{{H}}}{{2\\pi}}\\int_{{0}}^{{\\pi}} \\{{\\sin(n + 1)x - \\sin(n - 1)x\\}}\\,dx') + dm(f'= \\dfrac{{{H}}}{{2\\pi}}\\left[-\\dfrac{{\\cos(n + 1)x}}{{n + 1}} + \\dfrac{{\\cos(n - 1)x}}{{n - 1}}\\right]_{{0}}^{{\\pi}}') + '$\\cos(n + 1)\\pi = \\cos(n - 1)\\pi = -(-1)^{n}$ なので' + dm(f'a_{{n}} = \\dfrac{{{H}}}{{2\\pi}}\\{{1 + (-1)^{{n}}\\}}\\left(\\dfrac{{1}}{{n + 1}} - \\dfrac{{1}}{{n - 1}}\\right) = {an}'), f'(3) $a_{{n}}$ は，$n$ が奇数のとき $0$，偶数のとき $-\\dfrac{{{2 * H}}}{{(n^{{2}} - 1)\\pi}}$ である．$n = 2,\\ 4,\\ 6$ では $n^{{2}} - 1 = 3,\\ 15,\\ 35$ となり，定数の項は $\\dfrac{{a_{{0}}}}{{2}} = \\dfrac{{{H}}}{{\\pi}}$ なので' + dm(ser)]
        ans = [f'a_{{0}} = \\dfrac{{{2 * H}}}{{\\pi}},\\ b_{{1}} = {dfr(F(H, 2))}', 'a_{n} = ' + an, ser]
        bad = [(ser.replace(f'\\dfrac{{{H}}}{{\\pi}} +', f'\\dfrac{{{2 * H}}}{{\\pi}} +', 1), '定数の項は $\\dfrac{a_{0}}{2}$ である．'), (ser.replace(' - ', ' + '), '符号を確かめよう．'), (ser.replace('\\sin x', '\\cos x'), '$b_{1}$ は $\\sin x$ の係数である．')]
    st = '周期 $2\\pi$ の関数 $f(x)$ を' + dm(f'f(x) = {f}') + 'と定める．$f(x)$ のフーリエ級数を' + dm(SR) + 'とするとき，次の問いに答えよ．' + BR + BR.join((f'({i + 1}) {t}' for i, t in enumerate(q)))
    sol = [t.replace('^{\\dfrac', '^{\\frac') for t in sol]
    m = {'kind': kind, 'H': H}
    if kind == 'pulse':
        m['D'] = D
    if kind == 'step':
        m['K'] = K
    return mk_('波形のフーリエ係数', st, ans, bad, ['偶関数・奇関数の性質を使うと，計算が半分になる．', '$\\sin n\\pi = 0$，$\\cos n\\pi = (-1)^{n}$ を使う．'], sol, rng, m)

def f_fcoef(m):
    k, H = (m['kind'], m['H'])
    p = math.pi
    g = G(axes=True, W=5.4, H=2.2, ticks=False, wide=True)
    v = 1.5
    for j in (-1, 0, 1):
        o = 2 * p * j
        if k == 'pulse':
            d = float(m['D']) * p
            g.line((o - p, 0), (o - d, 0), color='blue').line((o - d, v), (o + d, v), color='blue').line((o + d, 0), (o + p, 0), color='blue')
        elif k == 'step':
            lo = -v * m['K'] / H
            lo = max(lo, -2.4)
            g.line((o - p, lo), (o, lo), color='blue').line((o, v), (o + p, v), color='blue')
        else:
            a, b = (-p / 2, p / 2) if k == 'hcos' else (0, p)
            f = math.cos if k == 'hcos' else math.sin
            P = [(o + a + (b - a) * i / 30, v * f(a + (b - a) * i / 30)) for i in range(31)]
            g.line(*P, color='blue').line((o - p, 0), (o + a, 0), color='blue')
            if b < p:
                g.line((o + b, 0), (o + p, 0), color='blue')
    return g.text((-p, 0), '-\\pi', 'below').text((p, 0), '\\pi', 'below').text((0, v), str(H), 'above left')

FV = '\\vec F'

def g_vint(rng):
    kind = rng.choice(['gauss', 'stokes'])
    R = rng.randint(1, 4)
    r0 = lambda *a: rng.choice([x for x in a])
    if kind == 'gauss':
        al, be, ga = (r0(1, 2, 3, 4, -1, -2) for _ in range(3))
        p, q, r = (r0(1, 2, 3, -1, -2, 0) for _ in range(3))
        dv = al + be + ga
        if dv == 0 or q == r == p or [p, q, r].count(0) > 1:
            raise Retry
        Fc = [add(co(al, 'x'), trm(p, 'yz') if p else ''), add(co(be, 'y'), trm(q, 'zx') if q else ''), add(co(ga, 'z'), trm(r, 'xy') if r else '')]
        cu = [r - q, p - r, q - p]
        curl = [trm(c, v) for c, v in zip(cu, 'xyz')]
        dF = [[str(al), trm(p, 'z'), trm(p, 'y')], [trm(q, 'z'), str(be), trm(q, 'x')], [trm(r, 'y'), trm(r, 'x'), str(ga)]]
        div = str(dv)
        dsum = ' + '.join((pn(x) for x in (al, be, ga)))
    else:
        p, q = (r0(1, 2, -1, -2, 3, -3), r0(1, 2, 3, -1, -2, -3))
        s, u, w = (r0(1, 2, -1, 0, 3), r0(1, 2, -1, 0, -2), r0(1, -1, 2, 0))
        g3 = r0(1, 2, -1)
        if p == q or [s, u, w].count(0) > 1:
            raise Retry
        Fc = [add(co(p, 'y'), trm(s, 'z^{2}') if s else ''), add(co(q, 'x'), trm(u, 'yz') if u else ''), add(co(g3, 'z'), trm(w, 'xy') if w else '')]
        dF = [['0', str(p), trm(2 * s, 'z')], [str(q), trm(u, 'z'), trm(u, 'y')], [trm(w, 'y'), trm(w, 'x'), str(g3)]]
        curl = [add(trm(w, 'x') if w else '', trm(-u, 'y') if u else '') or '0', add(trm(2 * s, 'z') if s else '', trm(-w, 'y') if w else '') or '0', str(q - p)]
        div = add(trm(u, 'z') if u else '', str(g3))
        dsum = f"0 + {('(' + dF[1][1] + ')' if u < 0 else dF[1][1])} + {pn(g3)}" if u else f'0 + 0 + {pn(g3)}'
    a, b = (rng.randint(1, 4), rng.randint(1, 3))
    k, e = (r0(1, 2, 3, -1), r0(1, 2, 3, 4))
    T = rng.choice([1, 2])
    c2 = F(e * b * b, 2)
    val = add(fs(T * k * a * a), fs(c2 * T * T, '\\pi^{2}'))
    Gc = [co(-k, 'y'), co(k, 'x'), co(e, 'z')]
    ct, sn = ('\\cos t', '\\sin t')
    Tt = fs(T)
    st = '次の問いに答えよ．' + BR + f'(1) ベクトル場 ${FV} = \\left({jn(Fc)}\\right)$ の発散 $\\nabla \\cdot {FV}$ と回転 $\\nabla \\times {FV}$ を求めよ．' + BR + f"(2) 曲線 $C:\\ \\vec r(t) = \\left({jn([co(a, ct), co(a, sn), co(b, 't')])}\\right)\\ (0 \\leqq t \\leqq {Tt})$ に沿う，ベクトル場 $\\vec G = \\left({jn(Gc)}\\right)$ の線積分 $\\displaystyle \\int_{{C}} \\vec G \\cdot d\\vec r$ を求めよ．" + BR
    sph = f'x^{{2}} + y^{{2}} + z^{{2}} = {R * R}'
    if kind == 'gauss':
        st += f'(3) 球面 $S:\\ {sph}$ の単位法線ベクトル $\\vec n$ を外側に向けてとるとき，(1) の ${FV}$ について，発散定理を用いて $\\displaystyle \\iint_{{S}} {FV} \\cdot \\vec n\\,dS$ を求めよ．'
        res = F(4 * dv * R ** 3, 3)
    else:
        st += f'(3) 半球面 $S:\\ {sph}\\ (z \\geqq 0)$ の単位法線ベクトル $\\vec n$ を，$z$ 成分が $0$ 以上になるようにとるとき，(1) の ${FV}$ について，ストークスの定理を用いて $\\displaystyle \\iint_{{S}} (\\nabla \\times {FV}) \\cdot \\vec n\\,dS$ を求めよ．'
        res = F((q - p) * R * R)
    X = ['x', 'y', 'z']
    pd = lambda i, j: f'\\dfrac{{\\partial F_{{{i + 1}}}}}{{\\partial {X[j]}}}'
    mi = lambda x, y: x if y == '0' else f'-{pn2(y)}' if x == '0' else f'{x} - {pn2(y)}'
    pn2 = lambda t: f'({t})' if t.startswith('-') else t
    cur3 = [mi(dF[2][1], dF[1][2]), mi(dF[0][2], dF[2][0]), mi(dF[1][0], dF[0][1])]
    cl = jn(curl)
    s1 = f'(1) ${FV} = (F_{{1}},\\ F_{{2}},\\ F_{{3}})$ とおくと' + dm(f'\\nabla \\cdot {FV} = {pd(0, 0)} + {pd(1, 1)} + {pd(2, 2)} = {dsum} = {div}') + dm(f'\\nabla \\times {FV} = \\left({pd(2, 1)} - {pd(1, 2)},\\ {pd(0, 2)} - {pd(2, 0)},\\ {pd(1, 0)} - {pd(0, 1)}\\right)') + dm(f'= \\left({jn(cur3)}\\right) = \\left({cl}\\right)')
    A_ = lambda c, f: co(c, f) if c else '0'
    s2 = f"(2) $C$ の上では $x = {co(a, ct)}$，$y = {co(a, sn)}$，$z = {co(b, 't')}$ なので" + dm(f"\\vec G = \\left({jn([co(-k * a, sn), co(k * a, ct), co(e * b, 't')])}\\right),\\qquad \\dfrac{{d\\vec r}}{{dt}} = \\left({jn([co(-a, sn), co(a, ct), str(b)])}\\right)") + '内積を計算すると' + dm(f"\\vec G \\cdot \\dfrac{{d\\vec r}}{{dt}} = {add(co(k * a * a, chr(92) + 'sin^{2} t'), co(k * a * a, chr(92) + 'cos^{2} t'), co(e * b * b, 't'))} = {add(str(k * a * a), co(e * b * b, 't'))}") + 'よって' + dm(f"\\int_{{C}} \\vec G \\cdot d\\vec r = \\int_{{0}}^{{{Tt}}} \\left({add(str(k * a * a), co(e * b * b, 't'))}\\right)dt = \\left[{add(co(k * a * a, 't'), co(c2, 't^{2}'))}\\right]_{{0}}^{{{Tt}}} = {val}")
    if kind == 'gauss':
        s3 = '(3) $S$ で囲まれた球を $V$ とすると，発散定理より' + dm(f'\\iint_{{S}} {FV} \\cdot \\vec n\\,dS = \\iiint_{{V}} \\nabla \\cdot {FV}\\,dV = \\iiint_{{V}} {pn(dv)}\\,dV') + f'これは，発散の値 ${dv}$ と球の体積の積である．球の半径は ${R}$ なので' + dm(f'{dv} \\cdot \\dfrac{{4}}{{3}}\\pi \\cdot {R}^{{3}} = {fs(res)}')
        wr_ = [res / 2, res * 3, F(4 * dv * R * R), res + 1, res * 2]
    else:
        s3 = f'(3) $S$ のふちは，$xy$ 平面上の円 $x^{{2}} + y^{{2}} = {R * R}$，$z = 0$ である．これを $z$ 軸の正の側から見て反時計回りにまわる曲線を $C_{{0}}$ とすると，ストークスの定理より' + dm(f'\\iint_{{S}} (\\nabla \\times {FV}) \\cdot \\vec n\\,dS = \\int_{{C_{{0}}}} {FV} \\cdot d\\vec r') + f"$C_{{0}}$ は $\\vec r = \\left({jn([co(R, ct), co(R, sn), '0'])}\\right)\\ (0 \\leqq t \\leqq 2\\pi)$ と表せる．$C_{{0}}$ の上では" + dm(f"{FV} = \\left({jn([co(p * R, sn), co(q * R, ct), co(w * R * R, ct + sn) if w else '0'])}\\right),\\qquad \\dfrac{{d\\vec r}}{{dt}} = \\left({jn([co(-R, sn), co(R, ct), '0'])}\\right)") + 'なので' + dm(f"\\int_{{C_{{0}}}} {FV} \\cdot d\\vec r = \\int_{{0}}^{{2\\pi}} \\left({add(co(-p * R * R, chr(92) + 'sin^{2} t'), co(q * R * R, chr(92) + 'cos^{2} t'))}\\right)dt") + '$\\displaystyle \\int_{0}^{2\\pi} \\sin^{2} t\\,dt = \\int_{0}^{2\\pi} \\cos^{2} t\\,dt = \\pi$ なので，求める値は' + dm(f'{add(fs(-p * R * R), fs(q * R * R))} = {fs(res)}')
        wr_ = [-res, res * 2, F((p + q) * R * R), res + 1, res * 3]
    ans = [f'\\nabla \\cdot {FV} = {div},\\ \\nabla \\times {FV} = \\left({cl}\\right)', val, fs(res)]
    bad = [(fs(v), '発散の値と球の体積を確かめよう．' if kind == 'gauss' else 'ふちの曲線に沿う線積分を確かめよう．') for v in dict.fromkeys(wr_) if v != res]
    return mk_('ベクトル解析の小問集', st, ans, bad, ['(2) $x$，$y$，$z$ を $t$ で表して，$\\vec G \\cdot \\dfrac{d\\vec r}{dt}$ を計算する．', '(3) 発散は定数なので，体積をかけるだけでよい．' if kind == 'gauss' else '(3) 半球面のふちの円に沿う線積分に直す．'], [s1, s2, s3], rng, {'kind': kind, 'R': R, 'v': (a, b, k, e, T), 'F': (al, be, ga, p, q, r) if kind == 'gauss' else (p, q, s, u, w, g3)})

def arcs(v, P):
    d = np.cross(v.M[0], v.M[1])
    seg, now = ([], None)
    for q in P:
        f = float(np.dot(d, q)) >= 0
        if f != now:
            if seg:
                seg.append(q)
                v.line(*seg, dash=not now, color='blue')
            seg, now = ([q], f)
        else:
            seg.append(q)
    return v.line(*seg, dash=not now, color='blue')

def helix(m, sol):
    a, b, k, e, T = m['v']
    h = 2.6 / (b * T * math.pi)
    v = S3(35, 24, W=3.4, H=4.0, cap='らせん $C$' + ('と，その上での $\\vec G$ の向き(赤い矢印)．$C$ を進む向きと合っているところでは，内積が正になる' if sol else '．矢印は $C$ を進む向き') + '($z$ 軸の目もりは変えてある)')
    P = lambda t: (math.cos(t), math.sin(t), b * t * h)
    v.axes(1.6, 1.5, 3.1)
    v.line(*[P(T * math.pi * i / 90) for i in range(91)], color='blue')
    if sol:
        for i in range(1, 6):
            t = T * math.pi * i / 6
            g = np.array([-k * a * math.sin(t), k * a * math.cos(t), e * b * t * h])
            v.vec(P(t), g / np.linalg.norm(g) * 0.8)
    else:
        t = T * math.pi * 0.45
        v.vec(P(t), np.array([-math.sin(t), math.cos(t), b * h]) * 0.55)
    return v.dot(P(0), '', 'below').dot(P(T * math.pi), '', 'above')

def ball(m, sol):
    hemi = m['kind'] == 'stokes'
    v = S3(35, 24, W=3.6, H=4.0)
    v.axes(1.6, 1.5, 1.6)
    Q = [(math.cos(2 * math.pi * i / 72), math.sin(2 * math.pi * i / 72), 0) for i in range(73)]
    if hemi:
        v.g.line(*[(math.cos(w), math.sin(w)) for w in (math.pi * i / 40 for i in range(41))], color='blue')
    else:
        v.g.circ((0, 0), 1, color='blue')
    arcs(v, Q)
    n = [(-0.2, 0.65, 0.73), (0.75, -0.1, 0.65), (0.55, 0.55, 0.63)] if hemi else [(-0.2, 0.65, 0.73), (0.75, -0.1, 0.65), (0.6, 0.7, -0.4)]
    for i, q in enumerate(n):
        q = np.array(q) / np.linalg.norm(q)
        v.vec(q, q * 0.55, '\\vec n' if i == 0 else '')
    v.text((0, 0, 1), 'S', 'above left')
    if hemi and sol:
        for w in (0.9, 2.6, 4.6):
            t = np.array([-math.sin(w), math.cos(w), 0])
            v.vec((math.cos(w), math.sin(w), 0), t * 0.5)
        v.text((math.cos(0.9), math.sin(0.9), 0), 'C_{0}', 'below')
    R = m['R']
    v.g.cap = f'半球面 $S$(半径 ${R}$)と単位法線ベクトル $\\vec n$' + ('．ふちの円 $C_{0}$ は，$z$ 軸の正の側から見て反時計回り' if sol else '') if hemi else f'球面 $S$(半径 ${R}$)と，外側を向く単位法線ベクトル $\\vec n$' + ('．$S$ を通って外へ出る量は，中の発散の合計になる' if sol else '')
    return v

def two_balls(m):
    d, r1, r2, t, rho = (math.sqrt(m['dd']), m['r1'], math.sqrt(m['r2q']), float(m['t']), math.sqrt(m['rho']))
    c, s = (math.cos(0.35), math.sin(0.35))
    g = G(W=6.0, H=3.6, cap='2つの球面と，交わってできる円(線分 $\\mathrm{AB}$ を横にしてかいた図)')
    g.circ((0, 0), r1, color='blue').circ((d * c, 0), r2, color='gray')
    E = [(t * d * c + rho * s * math.cos(w), rho * math.sin(w)) for w in (2 * math.pi * i / 60 for i in range(61))]
    g.line(*E, color='red', fill=True)
    g.line((0, 0), (d * c, 0), dash=True, color='gray')
    return g.dot((0, 0), '\\mathrm{A}', 'below left').dot((d * c, 0), '\\mathrm{B}', 'below right').text((-r1 * 0.71, r1 * 0.71), 'S_{1}', 'above left').text((d * c + r2 * 0.71, r2 * 0.71), 'S_{2}', 'above right')

def cut(m):
    d, r1, r2, t, rho = (math.sqrt(m['dd']), m['r1'], math.sqrt(m['r2q']), float(m['t']), math.sqrt(m['rho']))
    g = G(W=6.4, H=4.4, cap='直線 $\\mathrm{AB}$ をふくむ平面での切り口．赤い線が，円をふくむ平面．$\\mathrm{P}$ は円の上の点で，$\\triangle\\mathrm{AHP}$ は直角三角形')
    x = t * d
    top = max(r1, r2, rho) * 1.05
    g.circ((0, 0), r1, color='blue').circ((d, 0), r2, color='gray').line((x, -top), (x, top), color='red')
    g.line((min(-r1, d - r2), 0), (max(r1, d + r2), 0), color='gray').line((0, 0), (x, rho), color='blue').line((d, 0), (x, rho), color='gray', dash=True)
    sg = 1 if x < 0 else -1
    g.corner((x, 0), (sg, 0), (0, 1), 0.09 * r1)
    g.dot((0, 0), '\\mathrm{A}', 'below').dot((x, rho), '\\mathrm{P}', 'above right')
    if m['t'] == 1:
        g.dot((d, 0), '\\mathrm{B} = \\mathrm{H}', 'below right')
    else:
        g.dot((d, 0), '\\mathrm{B}', 'below').dot((x, 0), '\\mathrm{H}', 'below right')
    return g.text((x / 2, rho / 2), str(r1), 'above left' if x > 0 else 'above right').text((x, rho / 2), rq(m['rho']), 'right' if x > 0 else 'left')

def with_situation(types, FIG):

    def wrap(t):

        @functools.wraps(t.gen)
        def gen(rng):
            p = t.gen(rng)
            f = FIG[t.key](p.meta)
            p.figure = f if isinstance(f, dict) else f.spec()
            return p
        return dataclasses.replace(t, gen=gen)
    return [wrap(t) for t in types]

def gz(z):
    x, y = (int(z.real), int(z.imag))
    return add(str(x) if x else '', trm(y, 'i') if y else '') or '0'

def czw(c, d, v):
    if c == 0:
        return gz(d)
    t = gz(c)
    h = '' if t == '1' else '-' if t == '-1' else f'({t})' if ' ' in t else t
    return add(h + v, gz(d) if d else '') if ' ' not in gz(d) else h + v + (' + ' if not gz(d).startswith('-') else ' - ') + gz(d).lstrip('-').replace(' - ', ' ~ ').replace(' + ', ' - ' if gz(d).startswith('-') else ' + ').replace(' ~ ', ' + ' if gz(d).startswith('-') else ' - ')

def ri(c, d):
    c, d = (complex(c), complex(d))
    f = lambda *t: tuple((int(round(x)) for x in t))
    return (f(c.real, -c.imag, d.real), f(c.imag, c.real, d.imag))

def lft(L):
    return add(trm(L[0], 'u') if L[0] else '', trm(L[1], 'v') if L[1] else '', str(L[2]) if L[2] else '') or '0'

def sq_(L):
    n = [x for x in L if x]
    if len(n) == 0:
        return ''
    t = lft(L)
    if len(n) == 1 and (not L[2]):
        c = abs(n[0])
        return ('' if c == 1 else str(c * c)) + t.lstrip('-0123456789') + '^{2}'
    return (f'({t})' if len(n) > 1 else str(abs(n[0]))) + '^{2}'

def quad(P, Q, S, T_):
    if P == 0:
        if Q == S == 0:
            raise Retry
        g = math.gcd(math.gcd(Q, S), T_)
        if (Q or S) < 0:
            g = -g
        Q, S, T_ = (Q // g, S // g, T_ // g)
        return ('line', (Q, S, T_))
    a, b = (F(-Q, 2 * P), F(-S, 2 * P))
    r2 = a * a + b * b - F(T_, P)
    if r2 <= 0:
        raise Retry
    return ('circ', (a, b), r2)

def show(q):
    if q[0] == 'line':
        Q, S, T_ = q[1]
        if S == 0:
            return f'u = {dfr(F(-T_, Q))}'
        if Q == 0:
            return f'v = {dfr(F(-T_, S))}'
        return f"v = {add(trm(F(-Q, S), 'u'), trm(F(-T_, S), '') if T_ else '')}"
    a, b = q[1]
    f = lambda v, c: f'{v}^{{2}}' if c == 0 else f"\\left({v} {('-' if c > 0 else '+')} {dfr(abs(c))}\\right)^{{2}}" if c.denominator > 1 else f"({v} {('-' if c > 0 else '+')} {abs(c)})^{{2}}"
    return f"{f('u', a)} + {f('v', b)} = {dfr(q[2])}"

def words(q):
    if q[0] == 'line':
        return f'直線 ${show(q)}$'
    return f'中心 ${gzq(q[1])}$，半径 ${rq(q[2])}$ の円 ${show(q)}$'

def gzq(p):
    return add(dfr(p[0]) if p[0] else '', trm(p[1], 'i') if p[1] else '') or '0'

def g_mobius(rng):
    P = [1, 1, 2, -1, -2, 3, 1j, -1j, 2j, 0]
    al, be, ga, de = (rng.choice(P), rng.choice(P), rng.choice([1, 1, 1, 1j, 2]), rng.choice([1, -1, 1j, -1j, 2, -2, 3]))
    D = al * de - be * ga
    if D == 0 or (al == 0 and be != 0 and (abs(be) > 2)) or (complex(al).imag and complex(be).imag and complex(ga).imag):
        raise Retry
    R = rng.choice([1, 1, 1, 2])
    lab = rng.choice(['im', 're'])
    N1, N2 = ri(de, -be)
    D1, D2 = ri(-ga, al)
    nq = lambda A, B: (A[0] ** 2 + A[1] ** 2 + B[0] ** 2 + B[1] ** 2, [2 * sum((L[i] * L[j] for L in (A, B))) for i, j in ((0, 2), (1, 2))], A[2] ** 2 + B[2] ** 2)
    a, b = (nq(N1, N2), nq(D1, D2))
    e1 = (F(a[0] - R * R * b[0], 2), a[1][0] - R * R * b[1][0], a[1][1] - R * R * b[1][1], a[2] - R * R * b[2])
    c1 = quad(int(e1[0]), *e1[1:]) if e1[0].denominator == 1 else None
    if c1 is None:
        raise Retry
    pr = lambda A, B, C, E, s: [A[0] * B[0] + s * C[0] * E[0], A[1] * B[1] + s * C[1] * E[1], A[0] * B[1] + A[1] * B[0] + s * (C[0] * E[1] + C[1] * E[0]), A[0] * B[2] + A[2] * B[0] + s * (C[0] * E[2] + C[2] * E[0]), A[1] * B[2] + A[2] * B[1] + s * (C[1] * E[2] + C[2] * E[1]), A[2] * B[2] + s * C[2] * E[2]]
    e2 = pr(N1, D1, N2, D2, 1) if lab == 'im' else pr(N2, D1, N1, D2, -1)
    assert e2[0] == e2[1] and e2[2] == 0
    c2 = quad(e2[0], e2[3], e2[4], e2[5])
    ex_ = complex(al) / complex(ga)
    exq = (F(round(ex_.real * 4), 4), F(round(ex_.imag * 4), 4))
    for c in (c1, c2):
        if c[0] == 'circ' and (max(abs(c[1][0]), abs(c[1][1])) > 5 or c[2] > 25 or c[2] < F(1, 9) or (max(c[1][0].denominator, c[1][1].denominator, c[2].denominator) > 9)):
            raise Retry
    if c2 == ('line', (0, 1, 0) if lab == 're' else (1, 0, 0)) or c1[0] == c2[0] == 'line' or (c1[0] == 'circ' and c2[0] == 'circ' and (c1[1:] == c2[1:])):
        raise Retry
    w_ = f"\\dfrac{{{czw(al, be, 'z')}}}{{{czw(ga, de, 'z')}}}"
    n_, d_ = (czw(de, -be, 'w'), czw(-ga, al, 'w'))
    if n_.startswith('-') and d_.startswith('-'):
        n_, d_ = (czw(-de, be, 'w'), czw(ga, -al, 'w'))
        N1, N2, D1, D2 = ([-x for x in L] for L in (N1, N2, D1, D2))
    zz = f'\\dfrac{{{n_}}}{{{d_}}}'
    if n_ == '0' or (al == 0 and be == 0):
        raise Retry
    axis = '虚軸' if lab == 'im' else '実軸'
    st = '複素数 $z$ に対して' + dm(f'w = {w_}') + 'とおく．$w = u + iv$($u$，$v$ は実数)として，次の問いに答えよ．' + BR + '(1) $z$ を $w$ の式で表せ．' + BR + f'(2) $z$ が円 $|z| = {R}$ の上を動くとき，$w$ がえがく図形を，$u$，$v$ の方程式で表せ．' + BR + f'(3) $z$ が{axis}の上を動くとき，$w$ がえがく図形を，$u$，$v$ の方程式で表せ．また，(2) と (3) の図形を複素平面上に図示せよ．'
    par_ = lambda t: f'({t})' if ' ' in t or t.startswith('-') else t
    pairs = lambda A, B: add((f'({lft(A)})' if ' ' in lft(A) else lft(A)) if lft(A) != '0' else '', (f'({lft(B)})i' if ' ' in lft(B) else lft(B) + 'i') if lft(B) != '0' else '')
    lhs = ' + '.join((x for x in (sq_(N1), sq_(N2)) if x))
    rhs = ' + '.join((x for x in (sq_(D1), sq_(D2)) if x))
    if R > 1:
        rhs = f'{R * R}\\left\\{{{rhs}\\right\\}}'
    gen = lambda e: gen_([-x for x in e] if next((x for x in e if x)) < 0 else e)
    gen_ = lambda e: add(trm(e[0], 'u^{2}') if e[0] else '', trm(e[0], 'v^{2}') if e[0] else '', trm(e[1], 'u') if e[1] else '', trm(e[2], 'v') if e[2] else '', str(e[3]) if e[3] else '') + ' = 0'
    pole = -complex(de) / complex(ga)
    note1 = f'(分母を $0$ にする $z = {gzq((F(round(pole.real * 2), 2), F(round(pole.imag * 2), 2)))}$ は，この円の上にあるので，円の像が直線になる．)' if c1[0] == 'line' else ''
    pd_ = lambda A, B: '' if '0' in (lft(A), lft(B)) else f'{par_(lft(A))} \\cdot {par_(lft(B))}'
    pt = lambda A, B, s, C, E: pd_(A, B) + (f' {s} ' if pd_(A, B) and pd_(C, E) else '-' if s == '-' and pd_(C, E) else '') + pd_(C, E) + ' = 0'
    e3 = (e2[0], e2[3], e2[4], e2[5])
    con = pt(N1, D1, '+', N2, D2) if lab == 'im' else pt(N2, D1, '-', N1, D2)
    sol = [f"(1) 両辺に ${czw(ga, de, 'z')}$ をかけて" + dm(f"w\\left({czw(ga, de, 'z')}\\right) = {czw(al, be, 'z')}") + '$z$ について整理して解くと' + dm(f'z = {zz}'), f'(2) $|z| = {R}$ に (1) を代入すると' + dm(f"\\left|{n_}\\right| = {('' if R == 1 else R)}\\left|{d_}\\right|") + f'$w = u + iv$ を代入すると，左辺の中は ${pairs(N1, N2)}$，右辺の中は ${pairs(D1, D2)}$ となる．両辺を2乗して' + dm(f'{lhs} = {rhs}') + '整理すると' + dm(gen((int(e1[0]),) + e1[1:])) + 'つまり' + dm(show(c1)) + ('となる．これは' + (words(c1).split('の円')[0] + 'の円である．' if c1[0] == 'circ' else '直線である．') + note1), f"(3) $z$ が{axis}の上にあるのは，$z$ の{('実部' if lab == 'im' else '虚部')}が $0$ のときである．(1) の分母と分子に，分母の共役複素数をかけると，分母は実数になるので，分子の{('実部' if lab == 'im' else '虚部')}が $0$ になればよい．" + dm(con) + '整理すると' + dm(gen(e3)) + ('つまり' + dm(show(c2)) if gen(e3) != show(c2) else '') + 'となる．これは' + (words(c2).split('の円')[0] + 'の円である．' if c2[0] == 'circ' else '直線である．') + f'ただし，(1) の分母が $0$ になる点 $w = {gzq(exq)}$ は，どんな $z$ にも対応しないので除く．図は下のようになる．']
    ans = [f'z = {zz}', show(c1), f'{show(c2)}\\ \\left(\\text{{点}}\\ {gzq(exq)}\\ \\text{{を除く}}\\right)']
    alt = [show(('circ', (F(1), F(1)), F(2))), show(('circ', (F(-1), F(0)), F(4))), 'u = v', 'u = 3', show(('circ', (F(0), F(3)), F(9)))]
    bad = [(f'{t}\\ \\left(\\text{{点}}\\ {gzq(exq)}\\ \\text{{を除く}}\\right)', '$z = 0$ や $z = \\pm 1$ などに対応する $w$ が，この図形の上にあるか確かめよう．') for t in alt if t not in (show(c1), show(c2))]
    return mk_('1次分数変換による円と直線の像', st, ans, bad, ['(1) $w$ の式を $z$ について解く．', '(2) $|z|$ の条件を $w$ の条件に直す．', f'(3) {axis}の上にあるという条件を，実部・虚部で表す．'], sol, rng, {'kind': c1[0] + '-' + c2[0], 'm': (al, be, ga, de), 'R': R, 'lab': lab, 'c1': c1, 'c2': c2, 'ex': exq})

def f_mobius(m):
    P = [m['ex']]
    for c in (m['c1'], m['c2']):
        if c[0] == 'circ':
            r = math.sqrt(c[2])
            P += [(c[1][0] - r, c[1][1] - r), (c[1][0] + r, c[1][1] + r)]
    xs, ys = ([float(p[0]) for p in P] + [0], [float(p[1]) for p in P] + [0])
    cx, cy = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    h = max(max(xs) - min(xs), max(ys) - min(ys), 1.5) / 2 * 1.3
    g = G(axes=True, W=4, H=4, ticks=True, wide=True, x='u', y='v')
    for c, col, lab, an_ in ((m['c1'], 'blue', '(2)', -0.6), (m['c2'], 'red', '(3)', 2.5)):
        if c[0] == 'circ':
            r = math.sqrt(c[2])
            g.circ((float(c[1][0]), float(c[1][1])), r, color=col)
            g.text((float(c[1][0]) + r * math.cos(an_), float(c[1][1]) + r * math.sin(an_)), lab, 'below right' if an_ < 0 else 'above left')
        else:
            Q, S, T_ = c[1]
            q = []
            for x in (cx - h, cx + h):
                if S and cy - h - 1e-09 <= -(Q * x + T_) / S <= cy + h + 1e-09:
                    q.append((x, -(Q * x + T_) / S))
            for y in (cy - h, cy + h):
                if Q and cx - h - 1e-09 <= -(S * y + T_) / Q <= cx + h + 1e-09:
                    q.append((-(S * y + T_) / Q, y))
            if len(q) >= 2:
                q.sort()
                g.line(q[0], q[-1], color=col)
                e = q[-1] if q[0][0] < q[-1][0] - 1e-06 or q[-1][1] > q[0][1] else q[0]
                g.text((e[0] * 0.92 + q[0][0] * 0.08, e[1] * 0.92 + q[0][1] * 0.08), lab, 'right' if abs(q[-1][0] - q[0][0]) < 1e-06 else 'below')
    return g.dot((float(m['ex'][0]), float(m['ex'][1])), '')

NORM = [(1, 2, 2), (2, 1, 2), (2, 2, 1), (2, 3, 6), (3, 6, 2), (6, 2, 3), (2, 4, 4), (4, 4, 2), (1, 1, 1), (1, 1, 2), (2, 1, 1), (1, 2, 1), (0, 3, 4), (3, 0, 4), (1, 0, 1), (1, 1, 0), (2, 0, 2)]

def g_sph2(rng):
    d = [x * rng.choice([1, -1]) for x in rng.choice(NORM)]
    dd = dot(d, d)
    A = [rng.randint(-3, 3) for _ in range(3)]
    B = [x + y for x, y in zip(A, d)]
    r1 = rng.randint(1, 6)
    r2q = rng.choice([1, 4, 9, 16, 25, 2, 3, 5, 6, 7, 8, 10, 11, 12, 13])
    t = F(dd + r1 * r1 - r2q, 2 * dd)
    rho = r1 * r1 - t * t * dd
    if max(map(abs, B)) > 6 or rho <= 0 or rho.denominator > 3 or (t.denominator > 3) or (t == 0) or (A == [0, 0, 0] and rng.random() < 0.5):
        raise Retry
    if r1 * r1 == dd or r1 * r1 == r2q:
        raise Retry
    M = [x + t * y for x, y in zip(A, d)]
    D_ = rq(F(dd))
    eq = lambda c: ' + '.join((shf(v, x) + '^{2}' for v, x in zip('xyz', c)))
    c = [2 * x for x in d]
    k = dot(B, B) - dot(A, A) + r1 * r1 - r2q
    g = math.gcd(*c, k)
    if next((x for x in c if x)) < 0:
        g = -g
    c1, k1 = ([x // g for x in c], k // g)
    pl = f'{lin3(c1, -k1)} = 0' if k1 else f'{lin3(c1)} = 0'
    lo, hi = (add(D_, str(-r1)) if dd > r1 * r1 else add(str(r1), '-' + D_), add(str(r1), D_))
    if math.isqrt(dd) ** 2 == dd:
        s = math.isqrt(dd)
        lo, hi = (str(abs(s - r1)), str(s + r1))
    st = f'座標空間に，点 $\\mathrm{{A}}{vec(A)}$ を中心とする半径 ${r1}$ の球面 $S_{{1}}$ と，点 $\\mathrm{{B}}{vec(B)}$ を中心とする半径 $r$ の球面 $S_{{2}}$ がある．次の問いに答えよ．' + BR + '(1) 線分 $\\mathrm{AB}$ の長さを求めよ．また，$S_{1}$ と $S_{2}$ が共有点をもつような $r$ の値の範囲を求めよ．' + BR + f'(2) $r = {rq(F(r2q))}$ のとき，$S_{{1}}$ と $S_{{2}}$ が交わってできる円をふくむ平面の方程式を求めよ．' + BR + '(3) (2) の円の中心の座標と半径を求めよ．'
    ex_ = lambda P, q: add('x^{2} + y^{2} + z^{2}', *[trm(-2 * x, v) for x, v in zip(P, 'xyz') if x], trm(dot(P, P) - q, '') if dot(P, P) != q else '') + ' = 0'
    lhs = [2 * (x - y) for x, y in zip(B, A)]
    cst = dot(A, A) - r1 * r1 - dot(B, B) + r2q
    par = [add(str(x) if x else '', trm(y, 's')) if y else str(x) for x, y in zip(A, d)]
    val = dot(c1, A) - k1
    slope_ = dot(c1, d)
    dist = abs(t) * F(1)
    sol = ['(1) 2点の間の距離の公式より' + dm(f"\\mathrm{{AB}} = \\sqrt{{{' + '.join((pn(x) + '^{2}' for x in d))}}} = {D_}") + f'2つの球面が共有点をもつのは，中心の間の距離が，半径の差以上で半径の和以下のときなので' + dm(f'|r - {r1}| \\leqq {D_} \\leqq r + {r1}') + f'$r > 0$ に注意して，これを解くと' + dm(f'{lo} \\leqq r \\leqq {hi}'), f'(2) 2つの球面の方程式は' + dm(f'{eq(A)} = {r1 * r1},\\qquad {eq(B)} = {r2q}') + '展開すると' + dm(ex_(A, r1 * r1)) + dm(ex_(B, r2q)) + '2つの球面の共有点は，上の式から下の式をひいた式もみたすので' + dm(f'{(lin3(lhs, cst) if cst else lin3(lhs))} = 0') + (f'両辺を ${g}$ でわって' + dm(pl) if g != 1 else '') + 'これが，円をふくむ平面の方程式である．', f'(3) 円の中心 $\\mathrm{{H}}$ は，直線 $\\mathrm{{AB}}$ と (2) の平面の交点である．直線 $\\mathrm{{AB}}$ の上の点は，$s$ を実数として' + dm(f'\\left({jn(par)}\\right)') + 'と表せる．(2) の平面の方程式に代入して整理すると' + dm(f"{add(trm(slope_, 's'), trm(val, '') if val else '')} = 0\\quad \\text{{より}}\\quad s = {dfr(t)}") + f"よって，中心は $\\mathrm{{H}}{vec(M)}$ である．$\\mathrm{{AH}} = {('|s|' if t < 0 else 's')}\\,\\mathrm{{AB}}$ なので，$\\mathrm{{AH}}^{{2}} = {dfr(t * t)} \\cdot {dd} = {dfr(t * t * dd)}$ である．三平方の定理より，円の半径は" + dm(f'\\sqrt{{{r1}^{{2}} - \\mathrm{{AH}}^{{2}}}} = \\sqrt{{{r1 * r1} - {dfr(t * t * dd)}}} = {rq(rho)}')]
    del dist
    T = lambda P, q: f'\\text{{中心}}\\ {vec(P)},\\ \\text{{半径}}\\ {q}'
    ans = [f'\\mathrm{{AB}} = {D_},\\ {lo} \\leqq r \\leqq {hi}', pl, T(M, rq(rho))]
    M2 = [(x + y) / F(2) for x, y in zip(A, B)]
    bad = [(T(P, q), '中心は2つの球面の中心を結ぶ直線の上にあり，半径は三平方の定理で求める．') for P, q in ((M, rq(rho + 1)), (M, rq(rho * 4)), (M2 if M2 != M else B, rq(rho)), (B, rq(rho + 2)))]
    return mk_('2つの球面の交わり', st, ans, bad, ['(1) 中心の間の距離と，半径の和・差をくらべる．', '(2) 2つの方程式をひき算すると，2次の項が消える．', '(3) 円の中心は，直線 $\\mathrm{AB}$ の上にある．'], sol, rng, {'kind': None, 'A': A, 'B': B, 't': t, 'dd': dd, 'r1': r1, 'r2q': r2q, 'rho': rho})

LA = [PT('cu_dep', '1次従属の条件・1次結合・垂直な単位ベクトル', often(g_dep, 2000), '連立1次方程式と行列式', 0.6)]

ODE = [PT('cu_ode', '微分方程式の小問集(1階・階数を下げる・2階)', often(g_ode, 200), '微分方程式')]

FO = with_answer_fig([PT('cu_fcoef', '波形のフーリエ係数', g_fcoef, 'フーリエ解析(編入)')], {'cu_fcoef': f_fcoef})

VA = with_situation(with_answer_fig([PT('cu_vint', 'ベクトル解析の小問集(発散・回転・線積分・積分定理)', often(g_vint, 200), 'ベクトル解析(編入)')], {'cu_vint': lambda m: row(helix(m, True), ball(m, True))}), {'cu_vint': lambda m: row(helix(m, False), ball(m, False))})

CX = with_answer_fig([PT('cu_mobius', '1次分数変換による円と直線の像', often(g_mobius, 4000), '複素関数(編入)')], {'cu_mobius': f_mobius})

BASIC = with_situation(with_answer_fig([PT('cu_sph2', '2つの球面の交わり', often(g_sph2, 6000), '基礎数学(編入)')], {'cu_sph2': cut}), {'cu_sph2': two_balls})
