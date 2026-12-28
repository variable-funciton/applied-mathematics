# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import itertools
import math
import random

from .ex_core import ProblemType, Retry
from .fig_kit import G, with_answer_fig
from .la_mat import det, inv, mmul, unimod
from .lib_book import dfr, dm
from .lx_book import _char3, co, cv, fac, frm, lin, mk, mt, prim, rref, shift, tr
from .ml_book import alt, often, pn, two
from .ny_book import BR, rq
from .tr_linalg import null_basis
from .vb_book import add


L = '\\lambda'

def trm(c, s):
    return '0' if not c else dfr(c) if not s else co(c, s)

def char_tex(t, m, d):
    return add(f'-{L}^{{3}}', trm(t, f'{L}^{{2}}'), trm(-m, L), trm(d, ''))

def eig_sol(A, ls):
    out = []
    for l in sorted(set(ls)):
        R, piv = rref(shift(A, l))
        eqs = [lin(prim(r), 'xyz') + ' = 0' for r in R if any(r)]
        vs = null_basis(shift(A, l))
        e = ',\\ '.join(eqs)
        head = f'${L} = {l}$ のとき，' + (f"$(A {('-' if l > 0 else '+')} {('' if abs(l) == 1 else abs(l))}E)\\vec{{x}} = \\vec{{0}}$" if l else '$A\\vec{x} = \\vec{0}$')
        out.append(head + (' を整理して，固有ベクトルを求めると' if len(vs) == 1 else ' を整理して，1次独立な固有ベクトルを2つとると') + dm(e + '\\quad \\text{より}\\quad \\vec{x} = ' + ',\\ '.join((cv(prim(v)) for v in vs))))
    return out

def diag(ls):
    return mt([[ls[i] if i == j else 0 for j in range(3)] for i in range(3)])

def pw(l, e='n'):
    return '' if l == 1 else f'{l}^{{{e}}}' if l > 0 else f'({l})^{{{e}}}'

def cpw(c, l):
    c = F(c)
    if l == 1 or abs(c) == 1 or l < 0:
        return trm(c, pw(l))
    if abs(c) == l:
        return ('-' if c < 0 else '') + pw(l, 'n + 1')
    return f'{dfr(c)} \\cdot {pw(l)}'

def g_diag3(rng):
    if rng.random() < 0.3:
        a, b = rng.sample([-1, 1, 2, 3], 2)
        ls = sorted([a, a, b])
    else:
        ls = sorted(rng.sample([-1, 0, 1, 2, 3], 3))
    P0 = unimod(rng, 3)
    A = mmul(mmul(P0, [[ls[i] if i == j else 0 for j in range(3)] for i in range(3)]), inv(P0))
    A = [[int(v) for v in r] for r in A]
    if max((abs(v) for r in A for v in r)) > 6 or sum((v != 0 for r in A for v in r)) < 6 or A == tr(A):
        raise Retry
    cols = []
    for l in sorted(set(ls)):
        cols += [prim(v) for v in null_basis(shift(A, l))]
    P = tr(cols)
    Pi = inv(P)
    if max((abs(v) for r in P for v in r)) > 3 or max((F(v).denominator for r in Pi for v in r)) > 2:
        raise Retry

    def An(Q, Qi, mu):

        def e(i, j):
            c = {}
            for k in range(3):
                c[mu[k]] = c.get(mu[k], 0) + F(Q[i][k]) * Qi[k][j]
            return add(*[cpw(c[l], l) for l in sorted(c, reverse=True) if l and c[l]])
        return mt([[e(i, j) for j in range(3)] for i in range(3)])
    x, y = (An(P, Pi, ls), f'A^{{n}} = {An(P, Pi, ls)}')
    a1 = f'P = {mt(P)},\\ P^{{-1}}AP = {diag(ls)}'
    t, m, d = _ch(A)
    st = '次の行列 $A$ について，問いに答えよ．' + dm(f'A = {mt(A)}') + '(1) $A$ を対角化する行列 $P$ を1つ求めて，$A$ を対角化せよ(固有値は小さい順に並べよ)．' + BR + '(2) $A^{n}$ を求めよ($n$ は自然数)．'
    fs = ''.join((fac(l) + ('^{2}' if ls.count(l) == 2 else '') for l in sorted(set(ls))))
    Dn = mt([[pw(ls[i]) or '1' if i == j and ls[i] else 0 for j in range(3)] for i in range(3)])
    sol = ['(1) 固有方程式は' + dm(f'|A - {L} E| = {char_tex(t, m, d)} = 0') + dm(f'{fs} = 0') + f"なので，固有値は ${L} = {(',' + chr(92) + ' ').join((str(l) + (chr(92) + 'text{(2重解)}' if ls.count(l) == 2 else '') for l in sorted(set(ls))))}$ である．"]
    sol += eig_sol(A, ls)
    sol += ['固有ベクトルを並べた行列を $P$ とすると' + dm(f'P = {mt(P)},\\qquad P^{{-1}}AP = {diag(ls)}') + '(固有ベクトルのとり方で，$P$ はほかの形にもなる．)', '(2) (1) の両辺を $n$ 乗すると $P^{-1}A^{n}P$ が対角行列になるので，左から $P$，右から $P^{-1}$ をかける．' + dm(f'P^{{-1}} = {mt(Pi)}') + dm(f'A^{{n}} = {mt(P)}{Dn}{mt(Pi)}') + dm(f'= {x}'), '(検算) $n = 1$ とすると，もとの行列 $A$ になる．']
    r = ls[1:] + ls[:1]
    wa = [(f'P = {mt(P)},\\ P^{{-1}}AP = {diag(r)}', '固有ベクトルと固有値の順序をそろえる．')]
    wb = [(f'A^{{n}} = {Dn}', '$P$ と $P^{-1}$ をかけてもとにもどす．'), (f'A^{{n}} = {An(P, Pi, r)}', '固有ベクトルと固有値の順序をそろえる．'), (f'A^{{n}} = {An(tr(Pi), tr(P), ls)}', '$P$ と $P^{-1}$ をかける順序を確かめよう．')]
    return mk('3次の行列の対角化とn乗', '標準', st, two(a1, y), alt(a1, y, wa, wb), ['(2) $A^{n} = P(P^{-1}AP)^{n}P^{-1}$ である．'], sol, rng, {})

def _ch(A):
    t = A[0][0] + A[1][1] + A[2][2]
    m = sum((A[i][i] * A[j][j] - A[i][j] * A[j][i] for i, j in ((0, 1), (0, 2), (1, 2))))
    return (t, m, int(det(A)))

@functools.lru_cache(None)
def _sym_bank():
    out = []
    for a, b, c in itertools.product(range(-1, 5), repeat=3):
        for h, g, f in itertools.product((-2, -1, 0, 1, 2), repeat=3):
            if (h, g, f).count(0) > 1:
                continue
            A = [[a, h, g], [h, b, f], [g, f, c]]
            t, m, d = _char3(A)
            rt = [x for x in range(-4, 9) if x ** 3 - t * x * x + m * x - d == 0]
            ls = next((w for w in itertools.combinations_with_replacement(rt, 3) if sum(w) == t and w[0] * w[1] * w[2] == d and (w[0] * w[1] + w[1] * w[2] + w[2] * w[0] == m)), None)
            if ls is None or len(set(ls)) == 1:
                continue
            cols, gs = ([], None)
            for l in sorted(set(ls)):
                B = [prim(v) for v in null_basis(shift(A, l))]
                if len(B) == 2:
                    k = F(sum((x * y for x, y in zip(*B))), sum((x * x for x in B[0])))
                    w = [y - k * x for x, y in zip(*B)]
                    gs = (B, k, w)
                    B = [B[0], prim(w)]
                cols += B
            if max((sum((x * x for x in v)) for v in cols)) <= 6:
                out.append((A, ls, cols, gs))
    return out

def g_symdiag3(rng):
    B = _sym_bank()
    dbl = rng.random() < 0.4
    A, ls, cols, gs = rng.choice([q for q in B if (q[3] is not None) == dbl])
    ls = list(ls)

    def T(cs):
        return mt(tr([[('-' if x < 0 else '') + rq(F(x * x, sum((y * y for y in v)))) if x else '0' for x in v] for v in cs]))
    ev = ',\\ '.join((str(l) + ('\\ (\\text{2重解})' if ls.count(l) == 2 else '') for l in sorted(set(ls))))
    a1 = f'{L} = {ev}'
    a2 = f'T = {T(cols)},\\ {{}}^{{t}}TAT = {diag(ls)}'
    t, m, d = _char3(A)
    fs = ''.join((fac(l) + ('^{2}' if ls.count(l) == 2 else '') for l in sorted(set(ls))))
    st = '次の対称行列 $A$ について，問いに答えよ．' + dm(f'A = {mt(A)}') + '(1) $A$ の固有値を求めよ．' + BR + '(2) $A$ を対角化する直交行列 $T$ を1つ求めて，$A$ を対角化せよ(固有値は小さい順に並べよ)．'
    sol = ['(1) 固有方程式は' + dm(f'|A - {L} E| = {char_tex(t, m, d)} = 0') + dm(f'{fs} = 0') + f'なので，${a1}$ である．', '(2) 固有ベクトルを求める．'] + eig_sol(A, ls)
    if gs:
        (u, v), k, w = gs
        if k:
            sol.append('同じ固有値の2つの固有ベクトルは垂直とは限らないので，グラム・シュミットの方法で垂直にする．' + dm(f'\\vec{{u}} = {cv(u)},\\qquad \\vec{{v}} = {cv(v)}') + dm(f"\\vec{{v}} - \\dfrac{{\\vec{{u}} \\cdot \\vec{{v}}}}{{|\\vec{{u}}|^{{2}}}}\\vec{{u}} = {cv(v)} - {('' if k == 1 else pn(k))}{cv(u)} = {cv(w)}") + ('これを整数倍して，次のベクトルをとる．' + dm(cv(prim(w))) if prim(w) != w else ''))
        else:
            sol.append('同じ固有値の2つの固有ベクトルは，内積が $0$ なので，はじめから垂直である．')
    sol += ['異なる固有値の固有ベクトルは垂直である．それぞれを大きさでわって，大きさを $1$ にして並べると' + dm(f'T = {T(cols)}') + '$T$ は直交行列で，${}^{t}T = T^{-1}$ なので' + dm(f'{{}}^{{t}}TAT = {diag(ls)}') + '(列の符号などのちがいで，$T$ はほかの形にもなる．)']
    r = ls[1:] + ls[:1]
    s = [-l for l in ls]
    wb = [(f'T = {T(cols)},\\ {{}}^{{t}}TAT = {diag(r)}', '固有ベクトルと固有値の順序をそろえる．'), (f'T = {mt(tr(cols))},\\ {{}}^{{t}}TAT = {diag(ls)}', '各列の大きさを $1$ にする．')]
    wa = [(f'{L} = ' + ',\\ '.join((str(l) + ('\\ (\\text{2重解})' if s.count(l) == 2 else '') for l in sorted(set(s)))), '固有値の符号を確かめよう．')]
    return mk('3次の対称行列の対角化', '標準', st, two(a1, a2), alt(a1, a2, wa if sorted(s) != ls else [(f'{L} = {ls[0]},\\ {ls[2] + 1}', '固有方程式を確かめよう．')], wb), ['(2) 大きさ $1$ で互いに垂直な固有ベクトルを並べる．'], sol, rng, {})

@functools.lru_cache(None)
def _case_bank():
    r = random.Random(20261228)
    out, seen = ([], set())
    while len(out) < 160:
        pos = tuple(sorted(r.sample([(i, j) for i in range(3) for j in range(3)], r.choice([2, 2, 3]))))
        M = [[0 if (i, j) in pos else r.choice([-2, -1, 0, 1, 1, 1, 2, 3]) for j in range(3)] for i in range(3)]
        at = lambda a: [[a if (i, j) in pos else M[i][j] for j in range(3)] for i in range(3)]
        f0, f1, f2, f3 = [int(det(at(a))) for a in (0, 1, -1, 2)]
        c2 = F(f1 + f2, 2) - f0
        c1 = F(f1 - f2, 2)
        if c2 == 0 or abs(c2) > 2 or 4 * c2 + 2 * c1 + f0 != f3:
            continue
        rt = [a for a in range(-4, 6) if c2 * a * a + c1 * a + f0 == 0]
        if len(rt) != 2 or sum((v == 0 for q in M for v in q)) - len(pos) > 1:
            continue
        for _ in range(12):
            b = [r.randint(-3, 5) for _ in range(3)]
            K = {}
            for a in rt:
                R, piv = rref([q + [v] for q, v in zip(at(a), b)])
                K[a] = ('none' if 3 in piv else 'inf' if len(piv) == 2 else 'x', R)
            kinds = [K[a][0] for a in rt]
            if sorted(kinds) != ['inf', 'none'] or not any(b):
                continue
            p, q = (rt[kinds.index('none')], rt[kinds.index('inf')])
            if any((F(v).denominator > 1 or abs(v) > 6 for w in K[q][1] for v in w)):
                continue
            key = (pos, str(M))
            if key not in seen:
                seen.add(key)
                out.append((pos, M, b, p, q, (int(c2) if F(c2).denominator == 1 else c2, c1, f0)))
            break
    return out

def aug(M, b):
    R = [' & '.join((str(v) if isinstance(v, str) else dfr(v) for v in list(q) + [w])) for q, w in zip(M, b)]
    return '\\left(\\begin{array}{ccc|c} ' + (' \\\\[8pt] ' if 'dfrac' in ''.join(R) else ' \\\\ ').join(R) + ' \\end{array}\\right)'

def g_case(rng):
    pos, M, b, p, q, (c2, c1, c0) = rng.choice(_case_bank())
    v = rng.choice('ak')
    at = lambda a: [[a if (i, j) in pos else M[i][j] for j in range(3)] for i in range(3)]
    rows = [add(*[(z if (i, j) in pos else trm(M[i][j], z)) if (i, j) not in pos else v + z for j, z in enumerate('xyz')]) + f' &= {b[i]}' for i in range(3)]
    st = f'${v}$ を定数とする．次の連立1次方程式について，問いに答えよ．' + dm('\\left\\{\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}\\right.') + f'(1) 解がただ1組に決まるための ${v}$ の条件を求めよ．' + BR + f'(2) 解が存在しないような ${v}$ の値を求めよ．' + BR + f'(3) 解が無数にあるような ${v}$ の値と，そのときの解を求めよ．'
    Rq, pv = rref([w + [x] for w, x in zip(at(q), b)])
    Rp, _ = rref([w + [x] for w, x in zip(at(p), b)])
    fr = next((j for j in range(3) if j not in pv))
    xs = {fr: 't'}
    for i, j in enumerate(pv):
        xs[j] = add(trm(Rq[i][3], ''), trm(-Rq[i][fr], 't')) if -Rq[i][fr] or Rq[i][3] else '0'
    S = ',\\ '.join((f'{z} = {xs[j]}' for j, z in enumerate('xyz')))
    lo, hi = sorted((p, q))
    ans = lambda x, y: f'(1)\\ {v} \\neq {lo},\\ {v} \\neq {hi},\\quad (2)\\ {v} = {x},\\quad (3)\\ {v} = {y},\\ {S}\\ (t\\ \\text{{は任意}})'
    D = add(trm(c2, f'{v}^{{2}}'), trm(c1, v), trm(c0, ''))
    fx = ('' if c2 == 1 else '-' if c2 == -1 else dfr(c2)) + fac(lo, v) + fac(hi, v)
    vm = mt([[v if (i, j) in pos else M[i][j] for j in range(3)] for i in range(3)], 'vmatrix')
    red = lambda a, R: dm(f'{aug(at(a), b)} \\longrightarrow {aug([w[:3] for w in R], [w[3] for w in R])}')
    sol = ['(1) 解がただ1組に決まるのは，係数行列の行列式が $0$ でないときである．' + dm(f'{vm} = {D} = {fx}') + f'なので，条件は ${v} \\neq {lo}$ かつ ${v} \\neq {hi}$ である．', f'${v} = {lo}$，${v} = {hi}$ のときは，拡大係数行列に行の基本変形を行って調べる．', f'(2) ${v} = {p}$ のとき' + red(p, Rp) + 'となる．第3行は $0x + 0y + 0z = 1$ を表すので，解は存在しない．', f'(3) ${v} = {q}$ のとき' + red(q, Rq) + 'となる．この行列は次の式を表す．' + dm(',\\quad '.join((f"{lin(w[:3], 'xyz')} = {dfr(w[3])}" for w in Rq[:2]))) + f"${'xyz'[fr]} = t$ とおくと，解は無数にあり" + dm(S + '\\quad (t\\ \\text{は任意の数})')]
    wr = [(ans(q, p), '拡大係数行列を変形して，解があるかどうかを確かめよう．'), (f'(1)\\ {v} \\neq {p},\\quad (2)\\ {v} = {p},\\quad (3)\\ {v} = {q},\\ {S}\\ (t\\ \\text{{は任意}})', '行列式が $0$ になる値は2つある．'), (f'(1)\\ {v} \\neq {-hi},\\ {v} \\neq {-lo},\\quad (2)\\ {v} = {-p},\\quad (3)\\ {v} = {-q},\\ {S}\\ (t\\ \\text{{は任意}})', '行列式の因数分解の符号を確かめよう．')]
    if -hi == lo:
        wr[2] = (f'(1)\\ {v} \\neq {q},\\quad (2)\\ {v} = {p},\\quad (3)\\ {v} = {q},\\ {S}\\ (t\\ \\text{{は任意}})', '行列式が $0$ になる値は2つある．')
    return mk('文字を含む連立1次方程式の場合分け', '標準', st, ans(p, q), wr, ['係数行列の行列式が $0$ になる値を，先に求める．'], sol, rng, {})

def g_cont2(rng):
    c = rng.choice([1, 2, 3, 4, 5, -1, -2, -3])
    k = rng.choice(['d0', 'd1a', 'd1a', 'd1b', 'd1c', 'd1r', 'd2a', 'd2b', 'd2c'])
    Q, r2 = ('x^{2} + y^{2}', '\\sqrt{x^{2} + y^{2}}')
    fx = fy = 0
    if k == 'd0':
        p, q = rng.choice([(1, 1), (1, 2), (2, 1), (1, 3), (3, 1)])
        num, den = (co(c, 'xy'), add(co(p, 'x^{2}'), co(q, 'y^{2}')))
    elif k == 'd1a':
        a, b = rng.choice([(a, b) for a in range(-3, 5) for b in range(-3, 5) if a and b and a + b])
        num, den, fx, fy = (add(co(a, 'x^{3}'), co(b, 'y^{3}')), Q, a, b)
        lim, pol, K = (F(-(a + b), 4), add(co(a, '\\cos^{3}\\theta'), co(b, '\\sin^{3}\\theta')), abs(a) + abs(b))
    else:
        mono, pol, lim = {'d1b': ('x^{2}y', '\\cos^{2}\\theta \\sin\\theta', F(c, 4)), 'd1c': ('xy^{2}', '\\cos\\theta \\sin^{2}\\theta', F(c, 4)), 'd1r': ('xy', '\\cos\\theta \\sin\\theta', F(c, 2)), 'd2a': ('x^{2}y^{2}', '\\cos^{2}\\theta \\sin^{2}\\theta', 0), 'd2b': ('xy\\left(x^{2} - y^{2}\\right)', '\\cos\\theta \\sin\\theta \\left(\\cos^{2}\\theta - \\sin^{2}\\theta\\right)', 0), 'd2c': ('x^{3}y', '\\cos^{3}\\theta \\sin\\theta', 0)}[k]
        num, den, pol, K = (co(c, mono), r2 if k == 'd1r' else Q, co(c, pol), abs(c))
    cont, dif = (k != 'd0', k[1] == '2')
    body = f'\\dfrac{{{num}}}{{{den}}}'
    st = '次の関数 $f(x,\\ y)$ について，問いに答えよ．' + dm(f'f(x,\\ y) = \\begin{{cases}} {body} & ((x,\\ y) \\neq (0,\\ 0)) \\\\[8pt] 0 & ((x,\\ y) = (0,\\ 0)) \\end{{cases}}') + '(1) $f(x,\\ y)$ は原点で連続か．' + BR + '(2) 偏微分係数 $f_{x}(0,\\ 0)$，$f_{y}(0,\\ 0)$ を求めよ．' + BR + '(3) $f(x,\\ y)$ は原点で全微分可能か．'
    yn = lambda z, w: f"\\text{{{w}{('である' if z else 'でない')}}}"
    ans = lambda u, a, b, w: f"(1)\\ {yn(u, '連続')},\\quad (2)\\ f_{{x}}(0,\\ 0) = {a},\\ f_{{y}}(0,\\ 0) = {b},\\quad (3)\\ {yn(w, '全微分可能')}"
    dq = lambda v, z: dm(f"f_{{{z}}}(0,\\ 0) = \\lim_{{h \\to 0}} \\dfrac{{{('f(h,' + chr(92) + ' 0)' if z == 'x' else 'f(0,' + chr(92) + ' h)')} - f(0,\\ 0)}}{{h}} = \\lim_{{h \\to 0}} \\dfrac{{{trm(v, 'h')} - 0}}{{h}} = {v}")
    s2 = '(2) 偏微分係数の定義にあてはめる．' + dq(fx, 'x') + dq(fy, 'y')
    if not cont:
        s1 = '(1) 直線 $y = mx$ に沿って原点に近づけると' + dm(f"f(x,\\ mx) = \\dfrac{{{co(c, 'mx^{2}')}}}{{{add(co(p, 'x^{2}'), co(q, 'm^{2}x^{2}'))}}} = \\dfrac{{{co(c, 'm')}}}{{{add(str(p), co(q, 'm^{2}'))}}}") + 'となり，$m$ によって値が変わる．極限値が存在しないので，原点で連続でない．'
        s3 = '(3) 全微分可能ならば連続である．(1) より原点で連続でないので，全微分可能でない．(偏微分係数があっても，連続とは限らない．)'
    else:
        rr = 'r' if k[1] == '1' else 'r^{2}'
        s1 = '(1) $x = r\\cos\\theta$，$y = r\\sin\\theta$ とおくと' + dm(f"f(x,\\ y) = {(rr if not pol.startswith('-') and k != 'd1a' else rr)}\\left({pol}\\right)") + 'なので' + dm(f'|f(x,\\ y)| \\leqq {co(K, rr)} \\to 0 \\quad (r \\to 0)') + 'である．極限値が $f(0,\\ 0) = 0$ に等しいので，原点で連続である．'
        E = 'f(h,\\ k)' + (f" - \\left({add(trm(fx, 'h'), trm(fy, 'k'))}\\right)" if fx or fy else '')
        s3 = '(3) 次の値が $(h,\\ k) \\to (0,\\ 0)$ のとき $0$ に近づけば，全微分可能である．' + dm(f'g(h,\\ k) = \\dfrac{{f(h,\\ k) - f(0,\\ 0) - f_{{x}}(0,\\ 0)h - f_{{y}}(0,\\ 0)k}}{{\\sqrt{{h^{{2}} + k^{{2}}}}}} = \\dfrac{{{E}}}{{\\sqrt{{h^{{2}} + k^{{2}}}}}}')
        if dif:
            s3 += '$h = r\\cos\\theta$，$k = r\\sin\\theta$ とおくと，(1) より' + dm(f"|g(h,\\ k)| \\leqq \\dfrac{{{co(K, 'r^{2}')}}}{{r}} = {co(K, 'r')} \\to 0 \\quad (r \\to 0)") + 'なので，全微分可能である．'
        else:
            val = dfr(lim) if k == 'd1r' else ('-' if lim < 0 else '') + rq(2 * F(lim) ** 2)
            ft = F(fx + fy, 2) if k == 'd1a' else F(c, 2)
            if k == 'd1r':
                fv = f"\\dfrac{{{co(c, 't^{2}')}}}{{\\sqrt{{2}}t}}"
            else:
                fv = trm(ft, 't') + (f' - {pn(fx + fy)}t' if k == 'd1a' and fx + fy != 1 else ' - t' if k == 'd1a' else '')
            s3 += '$h = k = t$($t > 0$)として原点に近づけると' + dm(f'g(t,\\ t) = \\dfrac{{1}}{{\\sqrt{{2}}t}}\\left({fv}\\right) = {val}') + 'となり，$0$ に近づかない．よって，全微分可能でない．'
    wr = [(ans(not cont, fx, fy, dif), '(1) 極座標で表して，$r \\to 0$ としてみよう．'), (ans(cont, fx, fy, not dif), '(3) 全微分可能の定義にあてはめてみよう．'), (ans(cont, fx + 1, fy + 1, dif), '(2) 偏微分係数の定義にあてはめよう．')]
    return mk('原点での連続性と全微分可能性', '発展', st, ans(cont, fx, fy, dif), wr, ['(1) $x = r\\cos\\theta$，$y = r\\sin\\theta$ とおくか，$y = mx$ に沿って近づけてみる．'], [s1, s2, s3], rng, {})

def dco_(v):
    return '' if v == 1 else '-' if v == -1 else dfr(v)

def g_detn(rng):
    p, q = rng.choice([(2, 1), (3, 1), (3, 2), (4, 1), (2, -1), (3, -1), (4, 2), (3, -2), (4, 3), (5, 2), (1, 1), (2, 2), (3, 3), (1, -2), (1, -3)])
    s, m = (p + q, p * q)
    b, c = rng.choice([(x, m // x) for x in range(-6, 7) if x and m % x == 0])
    if max(abs(b), abs(c)) > 6:
        raise Retry
    e = lambda *r: ' & '.join((str(x) for x in r))
    cd, vd, dd = ('\\cdots', '\\vdots', '\\ddots')
    M = ' \\\\ '.join([e(s, b, 0, cd, 0), e(c, s, b, dd, vd), e(0, c, s, dd, 0), e(vd, dd, dd, dd, b), e(0, cd, 0, c, s)])
    st = f'対角成分がすべて ${s}$，その右上に並ぶ成分がすべて ${b}$，左下に並ぶ成分がすべて ${c}$，ほかの成分がすべて $0$ である $n$ 次の行列式を $D_{{n}}$ とする．' + dm(f'D_{{n}} = \\begin{{vmatrix}} {M} \\end{{vmatrix}}') + f'ただし，$D_{{1}} = {s}$ とする．次の問いに答えよ．' + BR + '(1) $D_{n + 2}$ を $D_{n + 1}$ と $D_{n}$ で表せ．' + BR + '(2) $D_{n}$ を $n$ の式で表せ．'
    rec = lambda u, v: 'D_{n + 2} = ' + add(trm(u, 'D_{n + 1}'), trm(v, 'D_{n}'))
    up = lambda x, k: (str(x) if x >= 0 else f'({x})') + f'^{{{k}}}' if x != 1 else '1'
    if p != q:
        cl = lambda k: f'D_{{n}} = ' + (f'\\dfrac{{{up(p, k)} - {up(q, k)}}}{{{p - q}}}' if p - q != 1 else f'{up(p, k)} - {up(q, k)}')
        a2, w2 = (cl('n + 1'), [(cl('n'), '$D_{1}$，$D_{2}$ の値にあてはめて確かめよう．'), (cl('n + 1').replace(' - ', ' + ', 1), '$D_{1}$，$D_{2}$ の値にあてはめて確かめよう．')])
    else:
        g = '' if p == 1 else f'{p}^{{n}}'
        a2 = f"D_{{n}} = {('n + 1' if p == 1 else '(n + 1)' + chr(92) + 'cdot ' + g)}"
        w2 = [(a2.replace('n + 1', 'n', 1) if p > 1 else 'D_{n} = n', '$D_{1}$ の値にあてはめて確かめよう．'), (f"D_{{n}} = {('2n' if p == 1 else '2' + chr(92) + 'cdot ' + g)}", '$D_{2}$ の値にあてはめて確かめよう．')]
    a1 = rec(s, -m)
    v = lambda x: '' if x == 1 else '-' if x == -1 else str(x)
    df = lambda x: 'D_{n + 1} - D_{n}' if x == 1 else 'D_{n + 1} ' + ('- ' if x > 0 else '+ ') + v(abs(x)) + 'D_{n}'
    sol = [f'(1) $D_{{n + 2}}$ を第1行で展開する．第1行は ${s}$ と ${b}$ だけが $0$ でない．${s}$ の余因子は $D_{{n + 1}}$ である．${b}$ の小行列式は，第1列が上から ${c}, 0, 0, \\cdots$ なので，第1列で展開すると ${v(c)}D_{{n}}$ になる．' + dm(f"D_{{n + 2}} = {(co(s, 'D_{n + 1}') if s else '0')} - {pn(b)} \\cdot {pn(c)}D_{{n}}") + dm(f"= {a1.split(' = ')[1]}"), f'(2) はじめの2つの値は' + dm(f'D_{{1}} = {s},\\qquad D_{{2}} = {pn(s)}^{{2}} - {pn(b)} \\cdot {pn(c)} = {s * s - m}')]
    cq = add('t^{2}', trm(-s, 't'), trm(m, ''))
    ff = fac(p, 't') + fac(q, 't') if p != q else fac(p, 't') + '^{2}'
    sol[-1] += '漸化式の特性方程式は' + dm(f'{cq} = 0') + dm(f'{ff} = 0') + f'なので，$t = {p}' + (f',\\ {q}$ である．' if p != q else '$(2重解)である．')
    if p != q:
        g_ = lambda x, y: dm(f"{df(x)} = {up(y, 'n - 1')}\\left(D_{{2}} {('-' if x > 0 else '+')} {v(abs(x))}D_{{1}}\\right) = {(up(y, 'n - 1') + ' ' + chr(92) + 'cdot ' if y != 1 else '')}{pn(s * s - m - x * s)}" + (f" = {up(y, 'n + 1')}" if y != 1 else '')).replace('1\\left(', '\\left(' if y == 1 else '1\\left(')
        sol += ['漸化式を2通りに変形すると，公比が残りの解の等比数列になる．' + g_(q, p) + g_(p, q), '上の式から下の式をひくと' + dm(f"{v(p - q)}D_{{n}} = {up(p, 'n + 1')} - {up(q, 'n + 1')}") + ('よって' + dm(a2) if p - q != 1 else '')]
    else:
        sol += ['漸化式を変形すると，等比数列になる．' + dm(f'{df(p)} = ' + (f"{up(p, 'n - 1')}\\left(D_{{2}} - {v(p)}D_{{1}}\\right) = {up(p, 'n + 1')}" if p > 1 else 'D_{2} - D_{1} = 1')) + ('両辺を $' + up(p, 'n + 1') + '$ でわると' + dm(f"\\dfrac{{D_{{n + 1}}}}{{{up(p, 'n + 1')}}} - \\dfrac{{D_{{n}}}}{{{up(p, 'n')}}} = 1") + f"なので，$\\dfrac{{D_{{n}}}}{{{up(p, 'n')}}}$ は初項 $\\dfrac{{D_{{1}}}}{{{p}}} = 2$，公差 $1$ の等差数列で，一般項は $n + 1$ である．" if p > 1 else 'なので，$D_{n}$ は初項 $2$，公差 $1$ の等差数列である．') + 'よって' + dm(a2)]
    sol.append('(検算) $n = 1$，$n = 2$ とすると，$D_{1}$，$D_{2}$ の値に一致する．')
    wa = [(rec(s, m), '符号を確かめよう．')] + ([(rec(-s, -m), '符号を確かめよう．')] if s else [])
    return mk('n次の行列式(漸化式)', '発展', st, two(a1, a2), alt(a1, a2, wa, w2), ['(1) 第1行で展開し，出てきた小行列式を第1列で展開する．'], sol, rng, {})

def ipow(k, a, b):
    return ((F(2), F(2)) if F(b, a) == 4 else (F(1), F(b, a))) if k == -1 else (F(F(b) ** (k + 1) - F(a) ** (k + 1), k + 1), None)

def uv(i, j, c=1):
    f = lambda z, k: '' if k == 0 else z if k == 1 else f'{z}^{{{k}}}'
    n, d = (f('u', max(i, 0)) + f('v', max(j, 0)), f('u', max(-i, 0)) + f('v', max(-j, 0)))
    c = F(c)
    if not d:
        return co(c, n) if n else dfr(c)
    p, q = ('' if c.numerator == 1 and n else str(c.numerator), '' if c.denominator == 1 else str(c.denominator))
    return f'\\dfrac{{{p}{n}}}{{{q}{d}}}'

CHG = {'ratio': ('xy', '\\dfrac{y}{x}', '\\dfrac{2y}{x}', '2v', [['y', 'x'], ['-\\dfrac{y}{x^{2}}', '\\dfrac{1}{x}']], 'y \\cdot \\dfrac{1}{x} - x \\cdot \\left(-\\dfrac{y}{x^{2}}\\right)', {'1': (0, -1), 'xy': (1, -1), 'x^{2}y^{2}': (2, -1), 'y^{2}': (1, 0), 'x^{2}': (1, -2)}, {'y^{2}': 'y^{2} = xy \\cdot \\dfrac{y}{x} = uv', 'x^{2}': 'x^{2} = xy \\div \\dfrac{y}{x} = \\dfrac{u}{v}'}, 2), 'para': ('xy', '\\dfrac{y}{x^{2}}', '\\dfrac{3y}{x^{2}}', '3v', [['y', 'x'], ['-\\dfrac{2y}{x^{3}}', '\\dfrac{1}{x^{2}}']], 'y \\cdot \\dfrac{1}{x^{2}} - x \\cdot \\left(-\\dfrac{2y}{x^{3}}\\right)', {'1': (0, -1), 'xy': (1, -1), 'x^{2}y^{2}': (2, -1), 'y^{3}': (2, 0), 'x^{3}': (1, -2)}, {'y^{3}': 'y^{3} = (xy)^{2} \\cdot \\dfrac{y}{x^{2}} = u^{2}v', 'x^{3}': 'x^{3} = xy \\div \\dfrac{y}{x^{2}} = \\dfrac{u}{v}'}, 3), 'hyp': ('x^{2} - y^{2}', 'xy', '2\\left(x^{2} + y^{2}\\right)', '2\\left(x^{2} + y^{2}\\right)', [['2x', '-2y'], ['y', 'x']], '2x \\cdot x - (-2y) \\cdot y', {'\\left(x^{2} + y^{2}\\right)': (0, 0), 'xy\\left(x^{2} + y^{2}\\right)': (0, 1), '\\left(x^{4} - y^{4}\\right)': (1, 0), 'x^{2}y^{2}\\left(x^{2} + y^{2}\\right)': (0, 2), 'xy\\left(x^{4} - y^{4}\\right)': (1, 1)}, {}, 2)}

def g_chg(rng):
    kd = rng.choice(list(CHG))
    U, V, Jt, Jv, Jm, Je, fs, why, k0 = CHG[kd]
    f = rng.choice(list(fs))
    i, j = fs[f]
    a, b = rng.choice([(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (1, 5)])
    c, d = rng.choice([(1, 2), (1, 3), (2, 4), (1, 4)] if kd != 'hyp' else [(1, 2), (1, 3), (2, 3), (2, 4)])
    m = rng.choice([1, 1, 2, 3, 4, 6])
    (p, _), (q, lg) = (ipow(i, a, b), ipow(j, c, d))
    v = F(m, k0) * p * q
    if v.denominator > 9:
        raise Retry
    tex = lambda z: co(z, f'\\log {lg}') if lg else dfr(z)
    ff = co(m, f) if f != '1' else '' if m == 1 else str(m)
    fd = (ff + '\\,' if ff else '') + 'dx\\,dy'
    if kd == 'hyp':
        dom = f'{a} \\leqq x^{{2}} - y^{{2}} \\leqq {b},\\ {c} \\leqq xy \\leqq {d}'
    else:
        w = 'x' if kd == 'ratio' else 'x^{2}'
        dom = f'{a} \\leqq xy \\leqq {b},\\ {co(c, w)} \\leqq y \\leqq {co(d, w)}'
    st = f'$x > 0$，$y > 0$ の範囲で，領域 $D$ を' + dm(f'D = \\left\\{{(x,\\ y)\\ \\middle|\\ {dom}\\right\\}}') + 'とする．' + dm(f'u = {U},\\qquad v = {V}') + 'とおくとき，次の問いに答えよ．' + BR + '(1) ヤコビアン $\\dfrac{\\partial(u,\\ v)}{\\partial(x,\\ y)}$ を $x$，$y$ で表せ．' + BR + '(2) 次の2重積分の値を求めよ．' + dm(f'\\iint_D {fd}')
    g = lambda: uv(i, j, F(m, k0))
    anti = lambda z, k, lo, hi: f"\\left[{(chr(92) + 'log ' + z if k == -1 else co(F(1, k + 1), z if k == 0 else f'{z}^{{{k + 1}}}'))}\\right]_{{{lo}}}^{{{hi}}}" if k >= -1 else f'\\left[-\\dfrac{{1}}{{{z}}}\\right]_{{{lo}}}^{{{hi}}}'
    s2 = '(2) $\\dfrac{\\partial(x,\\ y)}{\\partial(u,\\ v)}$ は (1) の逆数になるので' + dm('dx\\,dy = ' + f'\\dfrac{{1}}{{{Jv}}}\\,du\\,dv') + (f'である．また，$\\displaystyle {why[f]}$ である．' if f in why else 'である．' if f == '1' or kd == 'hyp' else f'である．また，${f} = {uv(i, 0)}$ である．')
    if kd == 'hyp':
        s2 += '$x^{2} + y^{2}$ は約分されて消える．' + ('($x^{4} - y^{4} = \\left(x^{2} + y^{2}\\right)\\left(x^{2} - y^{2}\\right)$ を使う．)' if 'x^{4}' in f else '')
    s2 += f'$D$ は $uv$ 平面の長方形 ${a} \\leqq u \\leqq {b}$，${c} \\leqq v \\leqq {d}$ にうつるので'
    s2 += dm(f'\\iint_D {fd} = \\int_{{{c}}}^{{{d}}}\\left(\\int_{{{a}}}^{{{b}}} {g()}\\,du\\right)dv')
    h = '' if F(m, k0) == 1 else dfr(F(m, k0))
    s2 += dm(f"= {h}{anti('u', i, a, b)}{anti('v', j, c, d)}") + dm(f"= {(h + ' ' + chr(92) + 'cdot ' if h else '')}{dfr(p)} \\cdot {(chr(92) + 'log ' + str(lg) if lg else dfr(q))} = {tex(v)}")
    sol = ['(1) ヤコビアンの定義から' + dm(f"\\dfrac{{\\partial(u,\\ v)}}{{\\partial(x,\\ y)}} = {mt(Jm, 'vmatrix')} = {Je} = {Jt}"), s2]
    inv_ = f'\\dfrac{{x}}{{2y}}' if kd == 'ratio' else '\\dfrac{x^{2}}{3y}' if kd == 'para' else '\\dfrac{1}{2\\left(x^{2} + y^{2}\\right)}'
    a2 = tex(v)
    wa = [(inv_, '$\\dfrac{\\partial(x,\\ y)}{\\partial(u,\\ v)}$ と逆になっている．'), ('0' if kd != 'hyp' else '2\\left(x^{2} - y^{2}\\right)', '行列式の符号を確かめよう．')]
    wb = [(tex(v * k0), 'ヤコビアンの係数を忘れている．'), (tex(v * k0 * k0), 'ヤコビアンは，かけるのではなく，わる．')]
    return mk('1次式でない変数変換', '標準', st, two(Jt, a2), alt(Jt, a2, wa, wb), ['$dx\\,dy = \\left|\\dfrac{\\partial(u,\\ v)}{\\partial(x,\\ y)}\\right|^{-1}du\\,dv$ である．'], sol, rng, {})

def ex(k, v='t'):
    return '' if k == 0 else f'e^{{{co(k, v)}}}'

def lt(p1, p0, v='t'):
    return add(trm(p1, v), trm(p0, ''))

def g_sysnh(rng):
    a, d, b = (rng.randint(-4, 4), rng.randint(-4, 4), rng.choice([1, 1, -1]))
    c = rng.choice([x for x in range(-6, 7) if x])
    T, M = (a + d, a * d - b * c)
    r = math.isqrt(max(T * T - 4 * M, 0))
    if r == 0 or r * r != T * T - 4 * M or (not M):
        raise Retry
    l1, l2 = ((T + r) // 2, (T - r) // 2)
    if max(abs(l1), abs(l2)) > 4 or (a == 0 and d == 0):
        raise Retry
    if rng.random() < 0.6:
        k = rng.choice([1, 2, -1, -2, 3])
        al, be = (rng.choice([0, 0, 1, 2, 3, 4, -2, 6]), rng.choice([0, 1, 2, 3, -3, 4, 6]))
        ch = k * k - T * k + M
        R = (k - d) * al + b * be
        if ch == 0 or R == 0 or R % ch:
            raise Retry
        xp = R // ch
        yp = F(k * xp - a * xp - al, b)
        f, g, Rt = [trm(z, ex(k)) for z in (al, be, R)]
        Xp, Yp = (trm(xp, ex(k)), trm(yp, ex(k)))
        how = f'$x = A{ex(k)}$ とおいて代入すると' + dm(f"({add(str(k * k), trm(-T * k, ''), trm(M, ''))})A{ex(k)} = {Rt}") + f'なので，$A = {xp}$ である．'
    else:
        f1, f0, g1, g0 = [rng.randint(-3, 4) for _ in range(4)]
        r1, r0 = (-d * f1 + b * g1, f1 - d * f0 + b * g0)
        A_ = F(r1, M)
        B_ = (r0 + T * A_) / M
        if not r1 or (f1, f0) == (0, 0) or (g1, g0) == (0, 0) or (A_.denominator * B_.denominator != 1) or (abs(B_) > 9):
            raise Retry
        f, g, Rt = (lt(f1, f0), lt(g1, g0), lt(r1, r0))
        y1, y0 = (F(-a * A_ - f1, b), F(A_ - a * B_ - f0, b))
        Xp, Yp = (lt(A_, B_), lt(y1, y0))
        k1 = add(trm(M, 'At'), trm(-T, 'A'), trm(M, 'B'))
        how = '$x = At + B$ とおいて代入すると' + dm(f'{k1} = {Rt}') + f'なので，係数を比べて $A = {dfr(A_)}$，$B = {dfr(B_)}$ である．'
        xp = 1
    if f == g == '0' or max((abs(F(z)) for z in ((l1 - a) * b, (l2 - a) * b))) > 6:
        raise Retry
    dt = lambda z: f'\\dfrac{{d{z}}}{{dt}}'
    dd = '\\dfrac{d^{2}x}{dt^{2}}'
    eqs = '\\left\\{\\begin{aligned} ' + f"{dt('x')} &= {add(trm(a, 'x'), trm(b, 'y'), f)}" + ' \\\\[4pt] ' + f"{dt('y')} &= {add(trm(c, 'x'), trm(d, 'y'), g)}" + ' \\end{aligned}\\right.'
    st = '次の連立微分方程式について，問いに答えよ．' + dm(eqs) + '(1) $y$ を消去して，$x$ だけの2階の微分方程式をつくれ．' + BR + '(2) 一般解 $x$，$y$ を求めよ($C_{1}$，$C_{2}$ は任意定数)．'
    ode = lambda t_, m_, r_: add(dd, trm(-t_, dt('x')), trm(m_, 'x')) + f' = {r_}'
    a1 = ode(T, M, Rt)

    def sol_(u1, u2, X, Y):
        x = add('C_{1}' + ex(l1), 'C_{2}' + ex(l2), X)
        return f"x = {x},\\ y = {add(trm(u1, 'C_{1}' + ex(l1)), trm(u2, 'C_{2}' + ex(l2)), Y)}"
    u1, u2 = ((l1 - a) * b, (l2 - a) * b)
    a2 = sol_(u1, u2, Xp, Yp)
    ysl = add(dt('x') if b == 1 else '-' + dt('x'), trm(-a * b, 'x'), nt(f) if b == 1 else f)
    dysl = add(dd if b == 1 else '-' + dd, trm(-a * b, dt('x')), dts(f, -b))
    sol = ['(1) 第1式を $y$ について解くと' + dm(f'y = {ysl}') + '両辺を $t$ で微分すると' + dm(f"{dt('y')} = {dysl}") + 'この2つを第2式に代入して整理すると' + dm(a1), '(2) (1) の右辺を $0$ とした方程式の特性方程式は' + dm(f"{add(L + '^{2}', trm(-T, L), trm(M, ''))} = 0") + dm(f'{fac(l1)}{fac(l2)} = 0') + f'なので，${L} = {l1},\\ {l2}$ である．次に，特殊解を1つ求める．' + how + 'よって' + dm(f"x = {add('C_{1}' + ex(l1), 'C_{2}' + ex(l2), Xp)}"), '(1) で求めた $y$ の式に代入すると' + dm(f'y = {ysl}') + dm(f"= {add(trm(u1, 'C_{1}' + ex(l1)), trm(u2, 'C_{2}' + ex(l2)), Yp)}"), '(検算) $x$，$y$ をもとの第2式に代入すると，成り立つことが確かめられる．']
    wa = [(ode(-T, M, Rt), '符号を確かめよう．')] if T else [(ode(T, -M, Rt), '符号を確かめよう．')]
    wb = [(sol_(u1, u2, '0', '0'), '特殊解を加える．'), (sol_(1, 1, Xp, Yp), '$y$ は，(1) の式に $x$ を代入して求める．'), (sol_(-u1, -u2, Xp, Yp), '$y$ の式の符号を確かめよう．')]
    return mk('連立微分方程式(右辺に関数があるもの)', '標準', st, two(a1, a2), alt(a1, a2, wa, wb), ['(1) 第1式を $y$ について解き，微分して第2式に代入する．'], sol, rng, {})

def nt(s):
    if s in ('', '0'):
        return '0'
    out, dep = ([], 0)
    s = s if s.startswith('-') else '+' + s
    for i, ch in enumerate(s):
        dep += (ch == '{') - (ch == '}')
        out.append({'+': '-', '-': '+'}[ch] if dep == 0 and ch in '+-' else ch)
    s = ''.join(out)
    return s[1:] if s[0] == '+' else s

def dts(s, k):
    if s == '0':
        return '0'
    if 'e^' in s:
        c, m = s.split('e^{')
        m = m[:-1]
        num = lambda z: F(1) if z == '' else F(-1) if z == '-' else F(z)
        return trm(num(c) * num(m.replace('t', '')) * k, 'e^{' + m + '}')
    if 't' not in s:
        return '0'
    c = s.split('t')[0].replace(' ', '')
    return trm(F({'': 1, '-': -1}.get(c, c)) * k, '')

def g_ode3(rng):
    kind = rng.choice(['real', 'real', 'dbl', 'cpx', 'cpx'])
    rhs = rng.choice(['0', '0', 'exp', 'lin'])
    R0 = [-3, -2, -1, 1, 2, 3] + ([0] if rhs == '0' else [])
    ce = lambda i, r: f'C_{{{i}}}' + ex(r, 'x')
    if kind == 'cpx':
        r, al, be = (rng.choice(R0), rng.randint(-2, 2), rng.randint(1, 3))
        s, p = (2 * al, al * al + be * be)
        w = f"C_{{2}}\\cos {co(be, 'x')} + C_{{3}}\\sin {co(be, 'x')}"
        hom = add(ce(1, r), ex(al, 'x') + f'\\left({w}\\right)' if al else w)
        im = 'i' if be == 1 else f'{be}i'
        rts = f"t = {r},\\ {(al if al else '')}{(' ' if al else '')}\\pm {im}"
        bad = add(ce(1, r), (ex(-al, 'x') if al else ex(be, 'x')) + f'\\left({w}\\right)')
        q = add('t^{2}', trm(-s, 't'), trm(p, ''))
        fact = fac(r, 't') + f'\\left({q}\\right)'
    else:
        if kind == 'real':
            r, x, y = sorted(rng.sample(R0, 3), key=abs)
            hom, bad = (add(ce(1, r), ce(2, x), ce(3, y)), add(ce(1, -r), ce(2, -x), ce(3, -y)))
            rts = f't = {r},\\ {x},\\ {y}'
            fact = fac(r, 't') + fac(x, 't') + fac(y, 't')
        else:
            r, x = rng.sample(R0, 2)
            y = x
            hom, bad = (add(ce(1, r), f"\\left(C_{{2}} + C_{{3}}x\\right){ex(x, 'x')}"), add(ce(1, r), ce(2, x), ce(3, x)))
            rts = f't = {r},\\ {x}\\ (\\text{{2重解}})'
            fact = fac(r, 't') + fac(x, 't') + '^{2}'
        s, p = (x + y, x * y)
        q = add('t^{2}', trm(-s, 't'), trm(p, ''))
    P, Q, R = (-(r + s), r * s + p, -r * p)
    if max(abs(P), abs(Q), abs(R)) > 18:
        raise Retry
    lhs = lambda v: add(v[0], trm(P, v[1]), trm(Q, v[2]), trm(R, v[3]))
    Lh = lhs(["y'''", "y''", "y'", 'y'])
    yp, g, how = ('0', '0', '')
    if rhs == 'exp':
        k = rng.choice([1, 2, -1, -2, 3])
        h = k ** 3 + P * k * k + Q * k + R
        if not h or abs(h) > 40:
            raise Retry
        A = rng.choice([1, 2, -1, 3])
        g, yp = (trm(A * h, ex(k, 'x')), trm(A, ex(k, 'x')))
        how = f"右辺が ${g}$ なので，特殊解を $y = A{ex(k, 'x')}$ とおいて代入すると" + dm(f"\\left({add(str(k ** 3), trm(P * k * k, ''), trm(Q * k, ''), trm(R, ''))}\\right)A{ex(k, 'x')} = {g}") + f'なので，$A = {A}$ である．'
    elif rhs == 'lin':
        A, B = (rng.choice([1, 2, -1, 3]), rng.randint(-3, 3))
        g, yp = (lt(R * A, Q * A + R * B, 'x'), lt(A, B, 'x'))
        how = f"右辺が1次式なので，特殊解を $y = Ax + B$ とおいて代入すると($y'' = y''' = 0$)" + dm(f"{add(trm(Q, 'A'), f'{dco_(F(R))}(Ax + B)')} = {g}") + f'なので，係数を比べて $A = {A}$，$B = {B}$ である．'
    Y = lambda z, w: f'y = {add(z, w)}'
    ans = Y(hom, yp)
    st = '次の微分方程式の一般解を求めよ($C_{1}$，$C_{2}$，$C_{3}$ は任意定数)．' + dm(f'{Lh} = {g}')
    ct = add('t^{3}', trm(P, 't^{2}'), trm(Q, 't'), trm(R, ''))
    sol = [('' if rhs == '0' else '右辺を $0$ とした方程式を，先に解く．') + '特性方程式は' + dm(f'{ct} = 0') + (f"$t = {r}$ を代入すると左辺が $0$ になるので，因数定理により ${fac(r, 't')}$ で割り切れる．" if r else '左辺は $t$ でくくれる．') + dm(f"{fac(r, 't')}{chr(92)}left({q}{chr(92)}right) = 0") + (dm(f'{fact} = 0') if kind != 'cpx' else '') + f'よって，${rts}$ である．']
    note = {'real': '3つの解が異なるので', 'dbl': '2重解には，$x$ をかけた項も必要なので', 'cpx': '虚数解 $\\alpha \\pm \\beta i$ には $e^{\\alpha x}\\cos \\beta x$，$e^{\\alpha x}\\sin \\beta x$ が対応するので'}[kind]
    sol[0] += note + ('，一般解は' if rhs == '0' else '，右辺を $0$ とした方程式の一般解は') + dm(f'y = {hom}')
    if how:
        sol += [how, 'よって，一般解は' + dm(ans)]
    wr = [(Y(bad, yp), '特性方程式の解と，解の形の対応を確かめよう．')]
    if rhs != '0':
        wr += [(Y(hom, '0'), '特殊解を加える．'), (Y(hom, nt(yp)), '特殊解の符号を確かめよう．')]
    else:
        two_ = add(ce(1, r), 'C_{2}' + (ex(-r, 'x') if r else ex(1, 'x')))
        wr += [(Y(two_, '0'), '3階なので，任意定数は3つある．'), (Y(hom.replace('C_{1}', 'C_{1}x', 1), '0'), '2重解でない解には，$x$ をかけない．')]
    return mk('3階の定数係数線形微分方程式', '標準', st, ans, wr, ['特性方程式は3次方程式になる．因数定理で1つの解を見つける．'], sol, rng, {})

def g_proj(rng):
    a, b = ([rng.randint(-1, 2) for _ in range(3)], [rng.randint(-2, 2) for _ in range(3)])
    n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    if not any(n) or a.count(0) > 1 or b.count(0) > 1:
        raise Retry
    n = prim(n)
    N = sum((v * v for v in n))
    A = tr([a, b])
    S = mmul(tr(A), A)
    D = int(S[0][0] * S[1][1] - S[0][1] ** 2)
    if N not in (2, 3, 5, 6, 9) or D > 30 or S[0][1] == 0:
        raise Retry
    s, t, k = (rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2]))
    p = [s * x + t * y for x, y in zip(a, b)]
    q = [k * v for v in n]
    c = [x + y for x, y in zip(p, q)]
    if max(map(abs, c)) > 8 or not any(p):
        raise Retry
    adj = [[S[1][1], -S[0][1]], [-S[1][0], S[0][0]]]
    P = [[F(int(i == j)) - F(n[i] * n[j], N) for j in range(3)] for i in range(3)]
    Q = [[F(n[i] * n[j], N) for j in range(3)] for i in range(3)]
    dist = rq(F(k * k * N))
    A1 = lambda M: f'{{}}^{{t}}AA = {mt(S)},\\ P = {frm(M)}'
    mean = '\\text{平面}\\ \\pi\\ \\text{への正射影を表す}'
    ans = lambda M, v, w, d: f'(1)\\ {A1(M)},\\quad (2)\\ \\vec{{p}} = {cv(v)},\\quad (3)\\ {w},\\ \\text{{距離は}}\\ {d}'
    st = '空間のベクトル' + dm(f'\\vec{{a}} = {cv(a)},\\quad \\vec{{b}} = {cv(b)},\\quad \\vec{{c}} = {cv(c)}') + 'がある．原点を通り，$\\vec{a}$ と $\\vec{b}$ に平行な平面を $\\pi$ とする．また，$\\vec{a}$，$\\vec{b}$ を列とする行列 $A$ から，行列 $P$ を次のようにつくる．' + dm(f'A = {mt(A)},\\qquad P = A\\left({{}}^{{t}}AA\\right)^{{-1}}\\,{{}}^{{t}}A') + '(1) ${}^{t}AA$ と $P$ を求めよ．' + BR + '(2) $\\vec{p} = P\\vec{c}$ を求めよ．また，$\\vec{c} - \\vec{p}$ が $\\vec{a}$，$\\vec{b}$ の両方に垂直であることを示せ．' + BR + '(3) $\\vec{c}$ を原点を始点とする位置ベクトルとし，その終点を $\\mathrm{C}$ とする．$P$ をかけることの図形的な意味を述べよ．また，点 $\\mathrm{C}$ と平面 $\\pi$ の距離を求めよ．'
    ip = lambda u, v: ' + '.join((f'{pn(x)} \\cdot {pn(y)}' for x, y in zip(u, v)))
    K = mmul(A, adj)
    Di = '' if D == 1 else f'\\dfrac{{1}}{{{D}}}'
    M3 = mmul(K, tr(A))
    P1 = f'{Di}{mt(M3)}'
    sol = ['(1) 行列の積を計算すると' + dm(f'{{}}^{{t}}AA = {mt(tr(A))}{mt(A)} = {mt(S)}') + f'行列式は $|{{}}^{{t}}AA| = {pn(S[0][0])} \\cdot {pn(S[1][1])} - {pn(S[0][1])}^{{2}} = {D}$ なので' + dm(f'\\left({{}}^{{t}}AA\\right)^{{-1}} = {Di}{mt(adj)}') + '左から $A$，右から ${}^{t}A$ をかける．' + dm(f'P = {Di}{mt(A)}{mt(adj)}{mt(tr(A))}') + dm(f'= {Di}{mt(K)}{mt(tr(A))}') + dm(f'= {P1}' + (f' = {frm(P)}' if frm(P) != P1 else '')), '(2) $P$ と $\\vec{c}$ の積を計算すると' + dm(f'\\vec{{p}} = P\\vec{{c}} = {frm(P)}{cv(c)} = {cv(p)}') + dm(f'\\vec{{c}} - \\vec{{p}} = {cv(c)} - {cv(p)} = {cv(q)}') + '内積を計算すると' + dm(f'\\vec{{a}} \\cdot (\\vec{{c}} - \\vec{{p}}) = {ip(a, q)} = 0') + dm(f'\\vec{{b}} \\cdot (\\vec{{c}} - \\vec{{p}}) = {ip(b, q)} = 0') + 'なので，$\\vec{c} - \\vec{p}$ は $\\vec{a}$，$\\vec{b}$ の両方に垂直である．', '(3) $\\vec{p} = A\\left\\{\\left({}^{t}AA\\right)^{-1}\\,{}^{t}A\\vec{c}\\right\\}$ は，$A$ とベクトルの積なので，$\\vec{a}$ と $\\vec{b}$ の1次結合である(計算すると ' + f"$\\vec{{p}} = {add(co(s, chr(92) + 'vec{a}'), co(t, chr(92) + 'vec{b}'))}$)．" + 'よって，$\\vec{p}$ の終点は平面 $\\pi$ 上にある．さらに (2) より，$\\vec{c} - \\vec{p}$ は平面 $\\pi$ に垂直である．つまり，$\\vec{p}$ の終点は，点 $\\mathrm{C}$ から平面 $\\pi$ に下ろした垂線の足である．', 'どのようなベクトル $\\vec{x}$ についても' + dm('{}^{t}A(\\vec{x} - P\\vec{x}) = {}^{t}A\\vec{x} - {}^{t}AA\\left({}^{t}AA\\right)^{-1}\\,{}^{t}A\\vec{x} = \\vec{0}') + 'なので，同じことが成り立つ．したがって，$P$ をかけることは，ベクトルを平面 $\\pi$ に垂直に下ろすこと(平面 $\\pi$ への正射影)を表す．', '点 $\\mathrm{C}$ と平面 $\\pi$ の距離は，垂線の長さなので，' + f"$|\\vec{{c}} - \\vec{{p}}| = \\sqrt{{{' + '.join((f'{pn(v)}^{{2}}' for v in q))}}} = {dist}$ である．", '(検算) $P\\vec{a} = \\vec{a}$，$P\\vec{b} = \\vec{b}$ となる(平面 $\\pi$ 上のベクトルは変わらない)．']
    wr = [(ans(Q, q, '\\text{平面}\\ \\pi\\ \\text{に垂直な成分をとり出す}', rq(F(sum((v * v for v in p))))), '$P\\vec{a} = \\vec{a}$ になるかどうかを確かめよう．'), (ans(P, p, '\\text{平面}\\ \\pi\\ \\text{についての対称移動を表す}', dist), '対称移動では，移した点は平面の反対側にある．'), (ans(P, p, mean, rq(F(sum((v * v for v in p))))), '距離は $|\\vec{c} - \\vec{p}|$ である．')]
    return mk('平面への正射影と行列', '標準', st, ans(P, p, mean, dist), wr, ['(3) $\\vec{p}$ の終点は平面 $\\pi$ 上にあり，$\\vec{c} - \\vec{p}$ は平面 $\\pi$ に垂直である．'], sol, rng, {})

def f_proj(m):
    g = G(False, W=4.4, H=3.2, cap='点 $\\mathrm{C}$ から平面 $\\pi$ に下ろした垂線の足が，$\\vec{p} = P\\vec{c}$ の終点')
    g.area((0, 0), (4.2, 0), (5.6, 1.7), (1.4, 1.7), color='blue')
    g.line((0, 0), (4.2, 0), (5.6, 1.7), (1.4, 1.7), (0, 0), color='gray')
    o, h, t = ((1.3, 0.5), (3.9, 1.05), (3.9, 3.2))
    g.vec(o, (h[0] - o[0], h[1] - o[1]), '\\vec{p}', 0.6, 'below')
    g.vec(o, (t[0] - o[0], t[1] - o[1]), '\\vec{c}', 0.6, 'above left')
    g.line(h, t, dash=True)
    g.line((3.9, 1.3), (3.66, 1.25), (3.66, 1.0))
    g.dot(t, '\\mathrm{C}', 'right')
    g.text((4.95, 1.3), '\\pi', 'center')
    return g

def _ch2(r1, r2):
    return add('t^{2}', trm(-(r1 + r2), 't'), trm(r1 * r2, ''))

def _lhs2(p, q):
    return add("y''", trm(p, "y'"), trm(q, 'y'))

def pin(k, b):
    v = F(k, b)
    n = '' if v.numerator == 1 else str(v.numerator)
    return '0' if v == 0 else f'{n}\\pi' if v.denominator == 1 else f'\\dfrac{{{n}\\pi}}{{{v.denominator}}}'

def c_osc(rng):
    a, b = rng.choice([(1, 2), (1, 3), (1, 4), (1, 5), (2, 5), (2, 6)])
    A, cs = (rng.choice([1, 2, 3, -1, -2]), rng.random() < 0.5)
    if cs and (a, b, A) == (1, 4, 1):
        raise Retry
    e, fn = (ex(-a, 'x'), f"\\{('cos' if cs else 'sin')} {b}x")
    y0, v0 = (A, -a * A) if cs else (0, A * b)
    y = f'y = {co(A, e)}{fn}'
    n1 = ('(2n + 1)' + '\\pi', 2 * b) if cs else ('n\\pi', b)
    z = f'x = \\dfrac{{{n1[0]}}}{{{n1[1]}}}\\ (n = 0,\\ 1,\\ 2,\\ \\cdots)'
    zb = f'x = \\dfrac{{n\\pi}}{{{b}}}\\ (n = 0,\\ 1,\\ 2,\\ \\cdots)' if cs else f'x = \\dfrac{{(2n + 1)\\pi}}{{{2 * b}}}\\ (n = 0,\\ 1,\\ 2,\\ \\cdots)'
    C = 'C_{1}\\cos ' + f'{b}x' + ' + C_{2}\\sin ' + f'{b}x'
    s1 = '(1) 特性方程式は' + dm(f"{add('t^{2}', trm(2 * a, 't'), str(a * a + b * b))} = 0") + f'なので，$t = {-a} \\pm {b}i$ である．よって，一般解は' + dm(f'y = {e}\\left({C}\\right)') + f'$y(0) = {y0}$ より $C_{{1}} = {y0}$ である．微分すると' + dm(f"y' = {trm(-a, e)}\\left({C}\\right)") + dm(f'\\qquad + {e}\\left(-{b}C_{{1}}\\sin {b}x + {b}C_{{2}}\\cos {b}x\\right)') + f"なので，$y'(0) = {trm(-a, 'C_{1}')} + {b}C_{{2}} = {v0}$ より $C_{{2}} = {(0 if cs else A)}$ である．したがって" + dm(y)
    s2 = f'(2) ${e} > 0$ なので，$y = 0$ となるのは ${fn} = 0$ のときである．' + dm(z)
    s3 = [f'(3) $-1 \\leqq {fn} \\leqq 1$ なので，グラフは2つの曲線 $y = {co(abs(A), e)}$ と $y = {co(-abs(A), e)}$ の間にある．$x \\to \\infty$ のとき ${e} \\to 0$ なので，振動しながら $0$ に近づく．', f"$y(0) = {y0}$，$y'(0) = {v0}$ なので，点 $(0,\\ {y0})$ から" + ('増加' if v0 > 0 else '減少') + 'しながら出発する．(2) の点で $x$ 軸と交わるようにかくと，図のようになる．']
    return dict(ode=f'{_lhs2(2 * a, a * a + b * b)} = 0', ic=[y0, v0], y=y, q2='$x \\geqq 0$ で，解のグラフと $x$ 軸の共有点の $x$ 座標をすべて求めよ．', a2=z, dom='$x \\geqq 0$ の範囲で', sol=[s1, s2] + s3, w1=[(y.replace(e, ex(a, 'x')), '特性方程式の解の実部の符号を確かめよう．'), (y.replace(f'{b}x', f'{a * a + b * b}x'), '特性方程式の解の虚部を確かめよう．')], w2=[(zb, '$0$ になる角を確かめよう．')], fig=('osc', a, b, A, cs), hint='(3) $x$ 軸との共有点と，$x \\to \\infty$ のときのようすを使う．')

def c_dbl(rng):
    a, p, q = (rng.choice([1, 1, 2, 3]), rng.randint(-2, 3), rng.choice([1, 2, 3, 4, -1, -2]))
    x0 = F(1, a) - F(p, q)
    if x0 <= 0 or x0.denominator > 2 or x0 > 3:
        raise Retry
    e, v0 = (ex(-a, 'x'), q - a * p)
    if abs(F(q, a)) * math.exp(-a * x0) < 0.2 * abs(p):
        raise Retry
    lin_ = add(str(p), trm(q, 'x')) if q < 0 < p else lt(q, p, 'x')
    y = f'y = {lin_}{e}' if p == 0 else f'y = ({lin_}){e}'
    ye = lambda c, z: trm(c, f"e^{{{dfr(z).replace('dfrac', 'frac')}}}")
    M, mx = (ye(F(q, a), -a * x0), '極大値' if q > 0 else '極小値')
    a2 = f'{{x = {dfr(x0)}}}\\ \\allowbreak \\text{{のとき{mx}}}\\ {M}'
    s1 = '(1) 特性方程式は' + dm(f'{_ch2(-a, -a)} = 0') + f'なので，$t = {-a}$(2重解)である．よって，一般解は' + dm(f'y = (C_{{1}} + C_{{2}}x){e}') + f'$y(0) = {p}$ より $C_{{1}} = {p}$ である．微分すると' + dm(f"y' = C_{{2}}{e} {('-' if a == 1 else f'- {a}')}(C_{{1}} + C_{{2}}x){e}") + f"なので，$y'(0) = C_{{2}} - {trm(a, 'C_{1}')} = {v0}$ より $C_{{2}} = {q}$ である．したがって" + dm(y)
    s2 = '(2) 微分すると' + dm(f"y' = {trm(q, e)} {('-' if a == 1 else f'- {a}')}({lin_}){e} = ({lt(-a * q, v0, 'x')}){e}") + f"なので，$y' = 0$ となるのは $x = {dfr(x0)}$ のときである．" + f"$y'$ の符号は，この前後で{('正から負' if q > 0 else '負から正')}に変わる．よって，{mx}をとり，その値は" + dm(f"y = \\left({add(trm(q * x0, ''), trm(p, ''))}\\right){ex(1, dfr(-a * x0).replace('dfrac', 'frac'))} = {M}")
    z = F(-p, q)
    s3 = ['(3) $x \\to \\infty$ のとき $' + e + f' \\to 0$，$x{e} \\to 0$ なので，$y \\to 0$ となり，$x$ 軸に近づく．' + (f'$x$ 軸と交わるのは $x = {dfr(z)}$ のときである．' if z > 0 else '' if z == 0 else '$x \\geqq 0$ では $x$ 軸と交わらない．'), f'点 $(0,\\ {p})$ から出発し，(2) の点で{mx}をとってから $x$ 軸に近づくようにかくと，図のようになる．']
    return dict(ode=f'{_lhs2(2 * a, a * a)} = 0', ic=[p, v0], y=y, q2='$x \\geqq 0$ で，解の極値とそのときの $x$ の値を求めよ．', a2=a2, dom=f'$x \\geqq 0$ の範囲で', note=f'必要ならば，$\\displaystyle \\lim_{{x \\to \\infty}} x{e} = 0$ を使ってよい．', sol=[s1, s2] + s3, w1=[(f"y = ({lt(v0, p, 'x')}){e}" if v0 != q else f"y = ({lt(q + 1, p, 'x')}){e}", "$y'(0)$ の計算では，積の微分をする．"), (y.replace(e, ex(a, 'x')), '特性方程式の解の符号を確かめよう．')], w2=[(a2.replace(mx, '極小値' if q > 0 else '極大値'), "$y'$ の符号の変化を調べよう．")], fig=('dbl', a, p, q), hint="(2) 積の微分をして，$y' = 0$ となる $x$ を求める．")

def c_two(rng):
    a = rng.choice([1, 1, 2])
    A, B = rng.choice([(1, 1), (2, 2), (4, 4), (3, 3), (2, 3), (4, 6), (1, 2), (6, 9), (8, 6), (4, 3), (2, 4)])
    r = F(2 * B, A)
    e1, e2 = (ex(-a, 'x'), ex(-2 * a, 'x'))
    y0, v0 = (A - B, -a * A + 2 * a * B)
    y = f'y = {trm(A, e1)} - {trm(B, e2)}'
    lg = f'\\log {dfr(r)}' if r != 4 else '2\\log 2'
    xt = lg if a == 1 else f'\\dfrac{{1}}{{{a}}}{lg}' if r != 4 else '\\log 2'
    M = dfr(F(A * A, 4 * B))
    a2 = f'{{x = {xt}}}\\ \\allowbreak \\text{{のとき極大値}}\\ {M}'
    s1 = '(1) 特性方程式は' + dm(f'{_ch2(-a, -2 * a)} = 0') + f'なので，$t = {-a},\\ {-2 * a}$ である．よって，一般解は' + dm(f'y = C_{{1}}{e1} + C_{{2}}{e2}') + '初期条件より' + dm(f"\\left\\{{\\begin{{aligned}} C_{{1}} + C_{{2}} &= {y0} \\\\ {trm(-a, 'C_{1}')} - {2 * a}C_{{2}} &= {v0} \\end{{aligned}}\\right.") + f'なので，$C_{{1}} = {A}$，$C_{{2}} = {-B}$ である．したがって' + dm(y)
    s2 = '(2) 微分すると' + dm(f"y' = {trm(-a * A, e1)} + {trm(2 * a * B, e2)} = {trm(a, e2)}\\left({2 * B} - {trm(A, ex(a, 'x'))}\\right)") + f"なので，$y' = 0$ となるのは ${ex(a, 'x')} = {dfr(r)}$，つまり $x = {xt}$ のときである．$y'$ の符号は，この前後で正から負に変わるので，極大値をとる．${e1} = {dfr(1 / r)}$，${e2} = {dfr(1 / r ** 2)}$ なので，その値は" + dm(f"y = {('' if A == 1 else f'{A} ' + chr(92) + 'cdot ')}{dfr(1 / r)} - {('' if B == 1 else f'{B} ' + chr(92) + 'cdot ')}{dfr(1 / r ** 2)} = {M}")
    s3 = [f'(3) $x \\to \\infty$ のとき ${e1} \\to 0$，${e2} \\to 0$ なので，$y \\to 0$ となり，$x$ 軸に近づく．', f'点 $(0,\\ {y0})$ から増加し，(2) の点で極大値をとってから $x$ 軸に近づくようにかくと，図のようになる．']
    return dict(ode=f'{_lhs2(3 * a, 2 * a * a)} = 0', ic=[y0, v0], y=y, q2='$x \\geqq 0$ で，解の極値とそのときの $x$ の値を求めよ．', a2=a2, dom='$x \\geqq 0$ の範囲で', sol=[s1, s2] + s3, w1=[(f"y = {trm(A, ex(a, 'x'))} - {trm(B, ex(2 * a, 'x'))}", '特性方程式の解の符号を確かめよう．'), (f'y = {trm(A, e2)} - {trm(B, e1)}', '初期条件にあてはめて確かめよう．')], w2=[(a2.replace('極大値', '極小値'), "$y'$ の符号の変化を調べよう．")], fig=('two', a, A, B), hint="(2) $y' = 0$ を，$" + ex(a, 'x') + '$ についての式に直す．')

def c_logis(rng):
    M, c = rng.choice([(1, 1), (1, 2), (1, 3), (2, 1), (2, 3), (3, 2), (4, 1), (4, 3), (6, 1), (6, 2), (6, 5), (3, 5)])
    unit = M > 2 or rng.random() < 0.5
    k = F(1, M) if unit else F(1)
    r = k * M
    y0 = F(M, 1 + c)
    e = ex(-r, 'x')
    y = f'y = \\dfrac{{{M}}}{{1 + {trm(c, e)}}}'
    rhs = (f'y\\left(1 - \\dfrac{{y}}{{{M}}}\\right)' if unit else f'y({M} - y)') if M > 1 else 'y(1 - y)'
    lm = lambda s, v: f'\\lim_{{x \\to {s}\\infty}} y = {v}'
    a2 = f"{lm('', M)},\\ {lm('-', 0)}"
    s1 = '(1) 変数を分離する．' + (f'${rhs} = \\dfrac{{y({M} - y)}}{{{M}}}$ なので' if unit and M > 1 else '') + dm(f'\\int \\dfrac{{{(M if unit else 1)}}}{{y({M} - y)}}\\,dy = \\int dx') + '左辺を部分分数に分解すると' + dm(('\\dfrac{1}{%d}' % M if r == M and M > 1 else '') + f'\\int \\left(\\dfrac{{1}}{{y}} + \\dfrac{{1}}{{{M} - y}}\\right)dy = \\int dx') + dm(('\\dfrac{1}{%d}' % M if r == M and M > 1 else '') + f'\\log \\left|\\dfrac{{y}}{{{M} - y}}\\right| = x + c') + f"よって，$\\dfrac{{y}}{{{M} - y}} = C{ex(r, 'x')}$ となる．$y(0) = {dfr(y0)}$ より $C = {dfr(F(1, c))}$ なので" + dm(f"\\dfrac{{y}}{{{M} - y}} = {('' if c == 1 else dfr(F(1, c)))}{ex(r, 'x')}") + '$y$ について解くと' + dm(y)
    s2 = f'(2) $x \\to \\infty$ のとき ${e} \\to 0$，$x \\to -\\infty$ のとき ${e} \\to \\infty$ なので' + dm(f"{lm('', M)},\\qquad {lm('-', 0)}")
    s3 = [f"(3) $0 < y < {M}$ なので，微分方程式より $y' > 0$ であり，解はつねに増加する．(2) より，直線 $y = {M}$ と $x$ 軸が漸近線になる．", f"$y' = {rhs}$ は，$y$ の2次関数として $y = {dfr(F(M, 2))}$ のとき最大なので，この高さで増え方がもっとも急になる．点 $\\left(0,\\ {dfr(y0)}\\right)$ を通るようにかくと，図のようなS字形の曲線になる．"]
    return dict(ode=f'\\dfrac{{dy}}{{dx}} = {rhs}', ic=[dfr(y0)], y=y, q2='(1) の解について，$x \\to \\infty$ と $x \\to -\\infty$ のときの $y$ の極限値を求めよ．', a2=a2, dom='', sol=[s1, s2] + s3, w1=[(f"y = \\dfrac{{{M}}}{{1 + {trm(c, ex(r, 'x'))}}}", '$y$ が増加するかどうかを確かめよう．'), (f"y = {trm(y0, ex(r, 'x'))}", '右辺には $y^{2}$ の項もある．')], w2=[(f"{lm('', 0)},\\ {lm('-', M)}", '指数関数の極限を確かめよう．')], fig=('logis', M, c, float(r)), hint='(1) 変数を分離して，$\\dfrac{1}{y(' + str(M) + ' - y)}$ を部分分数に分解する．')

def c_line(rng):
    b, m = (rng.choice([1, 1, 2, 3]), rng.choice([2, 3, 4]))
    d = rng.randint(-1, 3)
    C, n = (b * m, d - b)
    y0 = n + C
    if C > 6 or abs(y0) > 6:
        raise Retry
    e, l = (ex(-1, 'x'), lt(b, n, 'x'))
    y = f'y = {add(l, trm(C, e))}'
    lg = '2\\log 2' if m == 4 else f'\\log {m}'
    mv = add(dfr(d) if d else '', trm(2 * b, '\\log 2') if m == 4 else trm(b, lg))
    a2 = f'\\text{{漸近線}}\\ y = {l},\\ {{x = {lg}}}\\ \\allowbreak \\text{{のとき極小値}}\\ {mv}'
    g = lt(b, d, 'x')
    s1 = '(1) 1階線形微分方程式である．' + f'両辺に $e^{{x}}$ をかけると' + dm(f"\\left(e^{{x}}y\\right)' = {(g if d == 0 else f'({g})')}e^{{x}}") + '右辺を部分積分すると' + dm(f"e^{{x}}y = {(g if d == 0 else f'({g})')}e^{{x}} - {('' if b == 1 else b)}e^{{x}} + C") + 'なので，一般解は' + dm(f"y = {add(l, 'C' + e)}") + f'$y(0) = {y0}$ より $C = {C}$ である．したがって' + dm(y)
    s2 = f'(2) $x \\to \\infty$ のとき ${e} \\to 0$ なので，解は直線 $y = {l}$ に近づく．これが漸近線である．微分すると' + dm(f"y' = {b} - {trm(C, e)}") + f"なので，$y' = 0$ となるのは ${e} = {dfr(F(1, m))}$，つまり $x = {lg}$ のときである．$y'$ の符号は，この前後で負から正に変わるので，極小値をとる．その値は" + dm(f"y = {add(trm(b, lg) if m != 4 or b == 1 else f'{b} ' + chr(92) + 'cdot ' + lg, trm(n, ''))} + {('' if C == 1 else f'{C} ' + chr(92) + 'cdot ')}{dfr(F(1, m))} = {mv}")
    s3 = [f'(3) 点 $(0,\\ {y0})$ から減少し，(2) の点で極小値をとったあと増加する．${co(C, e)} > 0$ なので，グラフは漸近線より上にある．漸近線に近づくようにかくと，図のようになる．']
    return dict(ode=f"y' + y = {g}", ic=[y0], y=y, q2='(1) の解のグラフについて，$x \\to \\infty$ のときの漸近線を求めよ．また，$x \\geqq 0$ での極値とそのときの $x$ の値を求めよ．', a2=a2, dom='$x \\geqq 0$ の範囲で', sol=[s1, s2] + s3, w1=[(f"y = {add(l, trm(C, ex(1, 'x')))}", '右辺を $0$ とした方程式の解を確かめよう．'), (f'y = {add(g, trm(y0 - d if y0 != d else 1, e))}', '微分方程式に代入して確かめよう．')], w2=[(a2.replace('極小値', '極大値'), "$y'$ の符号の変化を調べよう．")], fig=('line', b, n, C, m), hint='(1) 両辺に $e^{x}$ をかけると，左辺は積の微分の形になる．')

def c_gauss(rng):
    a2_, A = (rng.choice([1, 2, 4, 8]), rng.choice([1, 2, 3, 4]))
    h = F(a2_, 2)
    e = f"e^{{{(dfr(-h).replace('dfrac', 'frac') if h != 1 else '-')}x^{{2}}}}" if h != 1 else 'e^{-x^{2}}'
    y = f'y = {trm(A, e)}'
    s = rq(F(1, a2_))
    v = trm(A, 'e^{-\\frac{1}{2}}')
    pts = lambda x, w: f'\\left(\\pm {x},\\ {w}\\right)'
    ans2 = f'\\text{{極大値}}\\ {A}\\ (x = 0),\\ \\text{{変曲点}}\\ {pts(s, v)}'
    k = '' if a2_ == 1 else str(a2_)
    s1 = '(1) 変数を分離すると' + dm(f'\\int \\dfrac{{1}}{{y}}\\,dy = -\\int {k}x\\,dx') + dm(f"\\log |y| = -{('' if h == 1 else dfr(h))}x^{{2}} + c") + f'なので，一般解は $y = C{e}$ である．$y(0) = {A}$ より $C = {A}$ なので' + dm(y)
    s2 = f"(2) $y > 0$ なので，$y' = -{k}xy$ の符号は $x = 0$ の前後で正から負に変わる．よって，$x = 0$ で極大値 ${A}$ をとる．さらに微分すると" + dm(f"y'' = -{k}y - {k}xy' = {co(a2_, 'y')}\\left({k}x^{{2}} - 1\\right)") + f"なので，$y'' = 0$ となるのは $x = \\pm {s}$ のときで，この前後で $y''$ の符号が変わる．このとき" + dm(f'y = {v}')
    s3 = [f'(3) $y(-x) = y(x)$ なので，グラフは $y$ 軸について対称である．$x \\to \\pm\\infty$ のとき $y \\to 0$ なので，$x$ 軸に近づく．変曲点の間では上に凸，その外側では下に凸になるようにかくと，図のようなつりがね形の曲線になる．']
    return dict(ode=f'\\dfrac{{dy}}{{dx}} = -{k}xy', ic=[A], y=y, q2='(1) の解のグラフの極値と変曲点を求めよ．', a2=ans2, dom='', sol=[s1, s2] + s3, w1=[(y.replace('e^{-', 'e^{'), '指数の符号を確かめよう．'), (f"y = {trm(A, f'e^{{-{k}x}}')}", '$x$ の積分を確かめよう．')], w2=[(f"\\text{{極大値}}\\ {A}\\ (x = 0),\\ \\text{{変曲点}}\\ {pts(rq(F(1, a2_) * 4), trm(A, 'e^{-2}'))}", "$y'' = 0$ を解いて確かめよう．")], fig=('gauss', float(h), A, a2_), hint="(2) $y''$ は，微分方程式の両辺を $x$ で微分して求める．")

def c_circ(rng):
    x0, y0 = (rng.randint(1, 5), rng.randint(1, 5))
    C = F(x0 * x0 + y0 * y0, x0)
    if C.denominator > 2 or C > 13:
        raise Retry
    r = C / 2
    y = f"x^{{2}} + y^{{2}} = {trm(C, 'x')}\\ (y > 0)"
    cen = lambda p, q: f'\\text{{中心}}\\ \\left({p},\\ {q}\\right),\\ \\text{{半径}}\\ '
    a2 = cen(dfr(r), 0) + dfr(r)
    s1 = '(1) 右辺の分母と分子を $x^{2}$ でわると，$\\dfrac{y}{x} = u$ の式になる．$y = xu$ より $\\dfrac{dy}{dx} = u + x\\dfrac{du}{dx}$ なので' + dm('u + x\\dfrac{du}{dx} = \\dfrac{u^{2} - 1}{2u}') + dm('x\\dfrac{du}{dx} = -\\dfrac{u^{2} + 1}{2u}') + '変数を分離すると' + dm('\\int \\dfrac{2u}{u^{2} + 1}\\,du = -\\int \\dfrac{1}{x}\\,dx') + dm('\\log \\left(u^{2} + 1\\right) = -\\log x + c') + 'よって，$x\\left(u^{2} + 1\\right) = C$ となる．$u = \\dfrac{y}{x}$ を代入して整理すると，一般解は' + dm('x^{2} + y^{2} = Cx') + f"$x = {x0}$ のとき $y = {y0}$ なので，${x0 * x0} + {y0 * y0} = {co(x0, 'C')}$ より $C = {dfr(C)}$ である．したがって" + dm(y)
    s2 = '(2) $x$ について平方完成すると' + dm(f"\\left(x - {dfr(r)}\\right)^{{2}} + y^{{2}} = {(f'{dfr(r)}^{{2}}' if r.denominator == 1 else f'{chr(92)}left({dfr(r)}{chr(92)}right)^{{2}}')}") + f'なので，中心が $\\left({dfr(r)},\\ 0\\right)$，半径が ${dfr(r)}$ の円である．'
    s3 = [f'(3) $y > 0$ なので，解曲線は (2) の円の上半分である．$y = 0$ では微分方程式の右辺の分母が $0$ になるので，$x$ 軸上の両端の点は含まない．点 $({x0},\\ {y0})$ を通ることに注意してかくと，図のようになる．']
    return dict(ode='\\dfrac{dy}{dx} = \\dfrac{y^{2} - x^{2}}{2xy}\\quad (x > 0,\\ y > 0)', ic=(x0, y0), y=y, q2='(1) の解は，円の一部を表す．この円の中心と半径を求めよ．', a2=a2, dom='', how='$y = xu$ とおいて，', sol=[s1, s2] + s3, w1=[(f"x^{{2}} - y^{{2}} = {trm(F(x0 * x0 - y0 * y0, x0), 'x')}\\ (y > 0)", '$u$ の式の符号を確かめよう．'), (f'x^{{2}} + y^{{2}} = {x0 * x0 + y0 * y0}\\ (y > 0)', '積分した式を整理しなおそう．')], w2=[(cen(0, dfr(r)) + dfr(r), '$x$ について平方完成する．')], fig=('circ', float(r), dfr(r), dfr(C), x0, y0), hint='(2) $x$ について平方完成する．')

CURVES = {'osc': c_osc, 'dbl': c_dbl, 'two': c_two, 'logis': c_logis, 'line': c_line, 'gauss': c_gauss, 'circ': c_circ}

def g_solcurve(rng):
    q = often(CURVES[rng.choice(['osc', 'osc', 'dbl', 'dbl', 'two', 'logis', 'line', 'gauss', 'circ'])], 60)(rng)
    ic = q['ic']
    con = f'y({ic[0]}) = {ic[1]}' if isinstance(ic, tuple) else f'y(0) = {ic[0]}' + (f",\\quad y'(0) = {ic[1]}" if len(ic) > 1 else '')
    st = '次の微分方程式について，問いに答えよ．' + dm(q['ode']) + '(1) ' + q.get('how', '') + '次の初期条件をみたす解を求めよ．' + dm(con) + '(2) ' + q['q2'] + BR + '(3) ' + q['dom'] + ('，' if q['dom'] else '') + '(1) の解のグラフ(解曲線)の概形をかけ．' + (BR + q['note'] if q.get('note') else '')
    ans = lambda a, b: f'(1)\\ {a},\\quad (2)\\ {b},\\quad (3)\\ \\text{{概形は図のとおり}}'
    return mk('微分方程式の解と解曲線の概形', '標準', st, ans(q['y'], q['a2']), [(ans(w, q['a2']), h) for w, h in q['w1']] + [(ans(q['y'], w), h) for w, h in q['w2']], [q['hint']], q['sol'], rng, {'curve': q['fig']})

def f_solcurve(m):
    s = _solcurve(m)
    s['texts'] = [t for t in s['texts'] if t[2]]
    return s

def _solcurve(m):
    from .ap_fig import P, graph, seg
    sf = lambda s: s.replace('dfrac', 'frac')
    k, *v = m['curve']
    dash = dict(color='gray', dash=True)
    if k == 'osc':
        a, b, A, cs = v
        f = lambda x: A * math.exp(-a * x) * (math.cos(b * x) if cs else math.sin(b * x))
        en = lambda x: abs(A) * math.exp(-a * x)
        X = min(4.2 * math.pi / b, 4.2 / a)
        zs = [F(2 * n + 1, 2 * b) if cs else F(n, b) for n in range(9)]
        zs = [z for z in zs if 0 < float(z) * math.pi < X * 0.98][:2]
        xt = [(float(z) * math.pi, '') for z in zs]
        up = lambda t: f(t + 0.01) > 0
        tx = [(float(z) * math.pi, 0, sf(pin(z.numerator, z.denominator)), 'below right' if up(float(z) * math.pi) else 'above right') for z in zs]
        yt = [(s * abs(A), str(s * abs(A))) for s in (1, -1)]
        return graph([P(f, 0, X, 240), P(en, 0, X, **dash), P(lambda x: -en(x), 0, X, **dash)], 0, X, xt, yt, texts=tx, cap=f"破線は $y = \\pm {co(abs(A), ex(-a, 'x'))}$．その間を振動しながら $0$ に近づく", H=3.0)
    if k == 'dbl':
        a, p, q = v
        f = lambda x: (p + q * x) * math.exp(-a * x)
        x0 = F(1, a) - F(p, q)
        X = float(x0) + 4.5 / a
        ye = f(float(x0))
        return graph([P(f, 0, X, 200), seg((x0, 0), (x0, ye)), seg((0, ye), (x0, ye))], 0, X, [(float(x0), '')], ([(p, str(p))] if p else []) + [(ye, trm(F(q, a), f'e^{{{sf(dfr(-a * x0))}}}').replace('dfrac', 'frac'))] * (abs(ye - p) > 0.12 * (max(ye, p, 0) - min(ye, p, 0))), texts=[(float(x0), 0, sf(dfr(x0)), 'above' if ye < 0 else 'below')], cap='極値をとったあと，$x$ 軸に近づく', points=[(0, p, '', 'right'), (float(x0), ye, '', 'above')])
    if k == 'two':
        a, A, B = v
        f = lambda x: A * math.exp(-a * x) - B * math.exp(-2 * a * x)
        r = F(2 * B, A)
        x0, M = (math.log(r) / a, F(A * A, 4 * B))
        X = x0 + 4 / a
        lg = f'\\log {sf(dfr(r))}' if r != 4 else '2\\log 2'
        lg = lg if a == 1 else f'\\frac{{1}}{{{a}}}{lg}' if r != 4 else '\\log 2'
        return graph([P(f, 0, X, 200), seg((x0, 0), (x0, M)), seg((0, M), (x0, M))], 0, X, [(x0, lg)], ([(A - B, str(A - B))] if A != B else []) + [(float(M), sf(dfr(M)))], cap='極大値をとったあと，$x$ 軸に近づく', points=[(0, A - B, '', 'right'), (x0, float(M), '', 'above')])
    if k == 'logis':
        M, c, r = v
        f = lambda x: M / (1 + c * math.exp(-r * x))
        w, y0 = (math.log(c) / r, F(M, 1 + c))
        lo, hi = (-5 / r, w + 4.5 / r)
        yt = [(M, ''), (float(y0), '')]
        return graph([P(f, lo, hi, 200), seg((lo, M), (hi, M))], lo, hi, [], yt, cap=f'直線 $y = {M}$ と $x$ 軸が漸近線．$y = {sf(dfr(F(M, 2)))}$ の高さで，増え方がもっとも急になる', texts=[(0, M, str(M), 'above left'), (0, float(y0), sf(dfr(y0)), 'below right' if c > 1 else 'right')], points=[(0, float(y0), '', 'right')], hi=M * 1.12)
    if k == 'line':
        b, n, C, m_ = v
        f = lambda x: b * x + n + C * math.exp(-x)
        x0 = math.log(m_)
        X = x0 + 2.6
        return graph([P(f, 0, X, 200), P(lambda x: b * x + n, 0, X, **dash), seg((x0, 0), (x0, f(x0)))], 0, X, [(x0, '')], [(t, str(t)) for t in (n + C, n) if t], texts=[(x0, 0, '2\\log 2' if m_ == 4 else f'\\log {m_}', 'below' if f(x0) > -1e-09 else 'above')], cap=f"破線は漸近線 $y = {lt(b, n, 'x')}$", points=[(0, n + C, '', 'right'), (x0, f(x0), '', 'above')], H=3.0)
    if k == 'gauss':
        h, A, q = v
        f = lambda x: A * math.exp(-h * x * x)
        s = 1 / math.sqrt(2 * h)
        X = 3.2 * s
        ts = sf(rq(F(1, q)))
        return graph([P(f, -X, X, 200), seg((s, 0), (s, f(s))), seg((-s, 0), (-s, f(s)))], -X, X, [(s, ts), (-s, '-' + ts)], [], texts=[(0, A, str(A), 'above left')], cap='黒丸の2点が変曲点．$y$ 軸について対称', points=[(s, f(s), '', 'above'), (-s, f(s), '', 'above')], hi=A * 1.12)
    r, tr_, tc, x0, y0 = v
    c = {'pts': [(r - r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(0, 181, 3)], 'color': 'blue'}
    X = 2 * r * 1.1
    return graph([c, seg((x0, 0), (x0, y0)), seg((0, y0), (x0, y0))], 0, X, [(2 * r, sf(tc))] + [(x0, str(x0))], [(y0, str(y0))], cap=f'中心 $\\left({sf(tr_)},\\ 0\\right)$，半径 ${sf(tr_)}$ の円の上半分．白丸の点は含まない', W=4.6, H=4.6 * 1.08 * r / X, points=[(x0, y0, '', 'above')], white=[(0, 0), (2 * r, 0)])

PT = lambda k, nm, g, u, h=0.5, pts=10: ProblemType(k, nm, '標準', g, intro='', points=pts, height=h, unit=u + '(編入対策)')

PD = [PT('hn_cont2', '原点での連続性・偏微分係数・全微分可能性', g_cont2, '偏微分・重積分', 0.48), PT('hn_chg', '1次式でない変数変換(u = xy など)', often(g_chg, 20), '偏微分・重積分')]

ODE = [PT('hn_sysnh', '連立微分方程式(右辺に関数があるもの)', often(g_sysnh, 3000), '微分方程式'), PT('hn_ode3', '3階の定数係数線形微分方程式', often(g_ode3, 60), '微分方程式', 0.4), PT('hn_solcurve', '微分方程式の解と解曲線の概形', g_solcurve, '微分方程式', 0.5)]

LA = [PT('hn_case', '文字を含む連立1次方程式の場合分け', g_case, '連立1次方程式と行列式', 0.48), PT('hn_detn', 'n 次の行列式(漸化式)', often(g_detn, 40), '連立1次方程式と行列式')]

EI = [PT('hn_diag3', '3次の行列の対角化と n 乗', often(g_diag3, 400), '固有値と内積', 0.48), PT('hn_symdiag3', '3次の対称行列の直交行列による対角化', g_symdiag3, '固有値と内積', 0.48), PT('hn_proj', '平面への正射影と射影の行列の意味', often(g_proj, 300), '固有値と内積', 0.5)]

FIG = {'hn_proj': f_proj, 'hn_solcurve': f_solcurve}

ODE, EI = (with_answer_fig(ODE, FIG), with_answer_fig(EI, FIG))
