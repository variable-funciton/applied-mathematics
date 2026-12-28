# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import itertools
import math

from .ex_core import ProblemType, Retry
from .fig_kit import G, S3, ring, with_answer_fig
from .la_book import mk as mk0
from .lib_book import dfr, dm
from .ml_book import J, alt, co, often, pn, two
from .ny_book import BR, quad, rq
from .vb_book import add


L = '\\lambda'

def mk(title, level, st, ans, wrongs, hints, sol, rng, meta=None):
    return mk0(title, level, st, ans, wrongs, hints, [q for t in sol for q in t.split(BR)], rng, meta)

def mul(A, B):
    return [[sum((A[i][k] * B[k][j] for k in range(len(B)))) for j in range(len(B[0]))] for i in range(len(A))]

def app(A, v):
    return [sum((a * x for a, x in zip(r, v))) for r in A]

def tr(A):
    return [list(r) for r in zip(*A)]

def det2(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]

def inv2(A):
    d = F(det2(A))
    return [[A[1][1] / d, -A[0][1] / d], [-A[1][0] / d, A[0][0] / d]]

def dot(a, b):
    return sum((x * y for x, y in zip(a, b)))

def rref(M):
    M = [[F(v) for v in r] for r in M]
    r, piv = (0, [])
    for c in range(len(M[0])):
        k = next((i for i in range(r, len(M)) if M[i][c]), None)
        if k is None:
            continue
        M[r], M[k] = (M[k], M[r])
        M[r] = [v / M[r][c] for v in M[r]]
        for i in range(len(M)):
            if i != r:
                M[i] = [a - M[i][c] * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == len(M):
            break
    return (M, piv)

def prim(v):
    m = math.lcm(*[F(x).denominator for x in v])
    v = [int(x * m) for x in v]
    g = math.gcd(*v)
    if g == 0:
        return v
    g *= 1 if next((x for x in v if x)) > 0 else -1
    return [x // g for x in v]

def s_(v):
    return v if isinstance(v, str) else dfr(v)

def mt(A, env='pmatrix'):
    R = [[s_(v) for v in r] for r in A]
    nl = ' \\\\[8pt] ' if any(('dfrac' in v for r in R for v in r)) else ' \\\\ '
    return f'\\begin{{{env}}} ' + nl.join((' & '.join(r) for r in R)) + f' \\end{{{env}}}'

def cv(v):
    return mt([[x] for x in v])

def frm(A):
    n = math.lcm(*[F(v).denominator for r in A for v in r])
    return mt(A) if n == 1 else f'\\dfrac{{1}}{{{n}}}' + mt([[v * n for v in r] for r in A])

def neg(A):
    return [[-v for v in r] for r in A]

def lin(cs, vs):
    return add(*[co(c, v) if c else '0' for c, v in zip(cs, vs)])

def rowcol(r, v):
    return ' + '.join((f'{pn(a)} \\cdot {pn(b)}' for a, b in zip(r, v)))

def ent(a):
    return f'-{L}' if a == 0 else f'{dfr(a)} - {L}'

def fac(l, v=L):
    if l == 0:
        return v
    t = f"{v} {('-' if l > 0 else '+')} {dfr(abs(F(l)))}"
    return f'\\left({t}\\right)' if 'dfrac' in t else f'({t})'

def shift(A, l):
    return [[A[i][j] - (l if i == j else 0) for j in range(len(A))] for i in range(len(A))]

def amle(l, nm='A'):
    if l == 0:
        return nm
    t = f"{nm} {('-' if l > 0 else '+')} {('' if abs(l) == 1 else dfr(abs(F(l))))}E"
    return f'\\left({t}\\right)' if 'dfrac' in t else f'({t})'

V2 = [(1, 0), (0, 1), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1), (1, 3), (3, 1), (1, -3), (3, -1), (2, 3), (3, 2), (2, -3), (3, -2)]

def nz(rng, a, b):
    return rng.choice([v for v in range(a, b + 1) if v])

def g_lsq(rng):
    a1, a2 = ([rng.randint(-1, 2) for _ in range(3)], [rng.randint(-2, 2) for _ in range(3)])
    n = [a1[1] * a2[2] - a1[2] * a2[1], a1[2] * a2[0] - a1[0] * a2[2], a1[0] * a2[1] - a1[1] * a2[0]]
    if not any(n) or a1.count(0) > 1 or a2.count(0) > 1 or ((0, 0) in zip(a1, a2)):
        raise Retry
    n = prim(n)
    A = tr([a1, a2])
    x = [nz(rng, -3, 3), nz(rng, -3, 3)]
    k = rng.choice([-2, -1, 1, 2])
    Ax, r = (app(A, x), [k * v for v in n])
    b = [u + v for u, v in zip(Ax, r)]
    d2 = dot(r, r)
    if max(map(abs, b)) > 9 or d2 > 30:
        raise Retry
    S, c = (mul(tr(A), A), app(tr(A), b))
    if S[0][1] == 0:
        raise Retry
    st = '次の行列 $A$ とベクトル $\\vec{b}$ について，連立1次方程式 $A\\vec{x} = \\vec{b}$ は解をもたない．' + dm(f'A = {mt(A)},\\quad \\vec{{b}} = {cv(b)}') + 'そこで，$|A\\vec{x} - \\vec{b}|$ が最小になる $\\vec{x}$(最小2乗解)を考える．この $\\vec{x}$ は，$A\\vec{x} - \\vec{b}$ が $A$ のすべての列と直交すること，つまり ${}^{t}A(A\\vec{x} - \\vec{b}) = \\vec{0}$ から求められる．' + BR + '(1) ${}^{t}AA$ と ${}^{t}A\\vec{b}$ を求めよ．' + BR + '(2) 最小2乗解 $\\vec{x}$ と，そのときの $|A\\vec{x} - \\vec{b}|$ の値を求めよ．'
    Af = lambda s, v: f'{{}}^{{t}}AA = {mt(s)},\\ {{}}^{{t}}A\\vec{{b}} = {cv(v)}'
    Bf = lambda v, d: f'\\vec{{x}} = {cv(v)},\\ |A\\vec{{x}} - \\vec{{b}}| = {d}'
    an, bn = (Af(S, c), Bf(x, rq(d2)))
    D = det2(S)
    sol = ['(1)' + dm(f'{{}}^{{t}}AA = {mt(tr(A))}{mt(A)}') + dm(f'= {mt(S)}') + dm(f'{{}}^{{t}}A\\vec{{b}} = {mt(tr(A))}{cv(b)}') + dm(f'= {cv(c)}'), '(2) ${}^{t}AA\\vec{x} = {}^{t}A\\vec{b}$ より' + dm(f"{mt(S)}{cv(['x', 'y'])} = {cv(c)}") + f'$|{{}}^{{t}}AA| = {D}$ なので' + dm(f'\\vec{{x}} = \\dfrac{{1}}{{{D}}}{mt([[S[1][1], -S[0][1]], [-S[1][0], S[0][0]]])}{cv(c)} = {cv(x)}') + 'このとき' + dm(f'A\\vec{{x}} - \\vec{{b}} = {cv(Ax)} - {cv(b)} = {cv([-v for v in r])}') + dm(f"|A\\vec{{x}} - \\vec{{b}}| = \\sqrt{{{' + '.join((f'{pn(-v)}^{{2}}' for v in r))}}} = {rq(d2)}"), '(検算) $A\\vec{x} - \\vec{b}$ と $A$ の各列との内積は，どちらも $0$ になる．']
    wb = [(Bf(x, str(d2)) if rq(d2) != str(d2) else Bf(x, str(d2 + 1)), '最後に平方根をとる．'), (Bf([x[0], -x[1]], rq(d2)), '連立方程式に代入して確かめよう．')]
    return mk('最小2乗解', '標準', st, two(an, bn), alt(an, bn, [(Af(S, [c[0], c[1] + 1]), '${}^{t}A\\vec{b}$ の計算を確かめよう．'), (Af([[S[0][0], -S[0][1]], [-S[0][1], S[1][1]]], c), '積の計算を確かめよう．')], wb), ['(2) ${}^{t}AA\\vec{x} = {}^{t}A\\vec{b}$ を解く．'], sol, rng, {})

def f_lsq(m):
    g = G(False, W=4.4, H=3.2, cap='$A\\vec{x}$ の全体は平面になる．$\\vec{b}$ に最も近い点は，$\\vec{b}$ から平面に下ろした垂線の足')
    g.area((0, 0), (4.2, 0), (5.6, 1.7), (1.4, 1.7), color='blue')
    g.line((0, 0), (4.2, 0), (5.6, 1.7), (1.4, 1.7), (0, 0), color='gray')
    o, h, t = ((1.3, 0.5), (3.9, 1.05), (3.9, 3.2))
    g.vec(o, (h[0] - o[0], h[1] - o[1]), 'A\\vec{x}')
    g.vec(o, (t[0] - o[0], t[1] - o[1]), '\\vec{b}')
    g.line(h, t, dash=True)
    g.line((3.9, 1.3), (3.66, 1.25), (3.66, 1.0))
    return g

def basis(vs):
    return '\\left\\{ ' + ',\\ '.join((cv(v) for v in vs)) + ' \\right\\}'

ARR = '\\longrightarrow\\ '

def g_sumint(rng):
    dm_ = lambda s, c: f'\\dim(W_{{1}} + W_{{2}}) = {s},\\ \\dim(W_{{1}} \\cap W_{{2}}) = {c}'
    va = ['\\vec{a}_{1}', '\\vec{a}_{2}']
    if rng.random() < 0.5:
        a1, a2, b1 = [[rng.randint(-1, 2) for _ in range(4)] for _ in range(3)]
        s, t, u, e = (nz(rng, -2, 2), nz(rng, -2, 2), nz(rng, -2, 2), rng.choice([1, -1]))
        c = [s * x + t * y for x, y in zip(a1, a2)]
        b2 = [e * (z - u * w) for z, w in zip(c, b1)]
        M = tr([a1, a2, b1, b2])
        R, pv = rref(M)
        if pv != [0, 1, 2] or max(map(abs, b2)) > 4 or max((v.denominator for r in R for v in r)) > 1 or (b2.count(0) > 2) or (prim(c) in (prim(a1), prim(a2), prim(b1), prim(b2))) or any((v.count(0) > 2 for v in (a1, a2, b1))):
            raise Retry
        k = [-R[i][3] for i in range(3)] + [1]
        w = prim([k[0] * x + k[1] * y for x, y in zip(a1, a2)])
        S, C, n = (3, 1, 4)
        st = '4次元の数ベクトル空間 $\\mathbb{R}^{4}$ の部分空間 $W_{1}$ は $\\vec{a}_{1}$，$\\vec{a}_{2}$ で生成され，$W_{2}$ は $\\vec{b}_{1}$，$\\vec{b}_{2}$ で生成される．' + dm(f'\\vec{{a}}_{{1}} = {cv(a1)},\\ \\vec{{a}}_{{2}} = {cv(a2)},\\ \\vec{{b}}_{{1}} = {cv(b1)},\\ \\vec{{b}}_{{2}} = {cv(b2)}')
        sol = ['(1) $\\vec{a}_{1}$，$\\vec{a}_{2}$ は1次独立，$\\vec{b}_{1}$，$\\vec{b}_{2}$ も1次独立なので，$\\dim W_{1} = \\dim W_{2} = 2$ である．$W_{1} + W_{2}$ は4つのベクトルで生成されるので，これらを並べた行列を行基本変形すると' + dm(mt(M)) + dm(ARR + mt(R)) + '階数は $3$ なので，$\\dim(W_{1} + W_{2}) = 3$ である．次元の公式より' + dm('\\dim(W_{1} \\cap W_{2}) = \\dim W_{1} + \\dim W_{2} - \\dim(W_{1} + W_{2})') + dm('= 2 + 2 - 3 = 1'), '(2) (1) の行列から，$x_{1}\\vec{a}_{1} + x_{2}\\vec{a}_{2} + x_{3}\\vec{b}_{1} + x_{4}\\vec{b}_{2} = \\vec{0}$ の解の1つは' + dm(',\\quad '.join((f'x_{{{i + 1}}} = {dfr(z)}' for i, z in enumerate(k)))) + 'である．$W_{1}$ のベクトルを左辺に，$W_{2}$ のベクトルを右辺に集めると' + dm(f"{lin(k[:2], va)} = {lin([-z for z in k[2:]], [chr(92) + 'vec{b}_{1}', chr(92) + 'vec{b}_{2}'])}") + 'この両辺は，$W_{1}$ と $W_{2}$ の両方に含まれるベクトルを表す．計算すると' + dm(f'{lin(k[:2], va)} = {cv([k[0] * x + k[1] * y for x, y in zip(a1, a2)])}') + 'なので，共通部分の基底は' + dm(basis([w]))]
        wd = [(dm_(4, 0), '4つのベクトルが1次独立かどうか確かめよう．'), (dm_(2, 2), '階数を確かめよう．')]
        o = prim(b1)
    else:
        n = rng.choice([3, 4])
        a1, a2 = [[rng.randint(-2, 3) for _ in range(n)] for _ in range(2)]
        c = [rng.randint(-2, 3) for _ in range(n)]
        d1, d2 = (dot(c, a1), dot(c, a2))
        if c.count(0) > 1 or prim(a1) == prim(a2) or d1 * d2 == 0 or (max(abs(d1), abs(d2)) > 9) or any((v.count(0) > 1 for v in (a1, a2))) or (prim(c) != c):
            raise Retry
        g = math.gcd(d1, d2)
        s, t = (d2 // g, -d1 // g)
        w0 = [s * x + t * y for x, y in zip(a1, a2)]
        w = prim(w0)
        S, C = (n, 1)
        if max(map(abs, w)) > 9 or max(abs(s), abs(t)) > 4:
            raise Retry
        X = ['x', 'y', 'z', 'w'][:n]
        st = f'$\\mathbb{{R}}^{{{n}}}$ の部分空間 $W_{{1}}$ は，次の $\\vec{{a}}_{{1}}$，$\\vec{{a}}_{{2}}$ で生成される．' + dm(f'\\vec{{a}}_{{1}} = {cv(a1)},\\ \\vec{{a}}_{{2}} = {cv(a2)}') + f"また，$W_{{2}}$ は，次の方程式を満たすベクトル ${{}}^{{t}}({' '.join((chr(92) + ' ' + q for q in X)).strip(chr(92) + ' ')})$ の全体である．" + dm(f'{lin(c, X)} = 0')
        sol = [f'(1) $\\vec{{a}}_{{1}}$，$\\vec{{a}}_{{2}}$ は1次独立なので $\\dim W_{{1}} = 2$，$W_{{2}}$ は $1$ つの方程式の解空間なので $\\dim W_{{2}} = {n} - 1 = {n - 1}$ である．$\\vec{{a}}_{{1}}$ の成分を方程式の左辺に代入すると' + dm(f'{rowcol(c, a1)} = {d1} \\ne 0') + f'なので，$\\vec{{a}}_{{1}}$ は $W_{{2}}$ に含まれない．よって，$W_{{1}} + W_{{2}}$ の次元は ${n - 1}$ より大きく' + dm(f'\\dim(W_{{1}} + W_{{2}}) = {n}') + '次元の公式より' + dm('\\dim(W_{1} \\cap W_{2}) = \\dim W_{1} + \\dim W_{2} - \\dim(W_{1} + W_{2})') + dm(f'= 2 + {n - 1} - {n} = 1'), '(2) $W_{1}$ のベクトルは $s\\vec{a}_{1} + t\\vec{a}_{2}$ と表される．これが $W_{2}$ に含まれる条件は，方程式の左辺に $\\vec{a}_{2}$ を代入した値が ' + f'${d2}$ であることから' + dm(f"{lin([d1, d2], ['s', 't'])} = 0") + f'これを満たす $s = {s}$，$t = {t}$ をとると' + dm(f'{lin([s, t], va)} = {cv(w0)}') + 'なので，共通部分の基底は' + dm(basis([w]))]
        wd = [(dm_(n - 1, 2), '$\\vec{a}_{1}$ が $W_{2}$ に含まれるかどうか確かめよう．'), (dm_(n + 1, 0), '和の次元は，全体の次元をこえない．')]
        o = prim(a1)
    sol[1] += 'である．(基底のとり方は1通りではない．)'
    st += '(1) 和 $W_{1} + W_{2}$ と，共通部分 $W_{1} \\cap W_{2}$ の次元を求めよ．' + BR + '(2) $W_{1} \\cap W_{2}$ の基底を1組求めよ．'
    bf = lambda v: J('基底') + '\\ ' + basis([v])
    an, bn = (dm_(S, C), bf(w))
    w2 = w[:-1] + [w[-1] + 1]
    return mk('部分空間の和と共通部分', '標準', st, two(an, bn), alt(an, bn, wd, [(bf(o), '$W_{1}$ と $W_{2}$ の両方に含まれることを確かめよう．'), (bf(w2), '計算を確かめよう．')]), ['(1) $\\dim(W_{1} + W_{2}) + \\dim(W_{1} \\cap W_{2}) = \\dim W_{1} + \\dim W_{2}$'], sol, rng, {})

def g_orthcomp(rng):
    a1, a2 = [[rng.randint(-2, 2) for _ in range(4)] for _ in range(2)]
    if dot(a1, a2) or not any(a1) or (not any(a2)) or (a1.count(0) > 2) or (a2.count(0) > 2) or (dot(a1, a1) > 10) or (dot(a2, a2) > 10) or (prim(a1) == prim(a2)) or (a1.count(0) + a2.count(0) > 3):
        raise Retry
    R, pv = rref([a1, a2])
    if any((v.denominator > 1 for r in R for v in r)):
        raise Retry
    fr = [i for i in range(4) if i not in pv]
    ns = []
    for f_ in fr:
        v = [0] * 4
        v[f_] = 1
        for r, c in zip(R, pv):
            v[c] = int(-r[f_])
        ns.append(v)
    al, be = (nz(rng, -2, 2), nz(rng, -2, 2))
    g_, d_ = (rng.randint(-2, 2), nz(rng, -2, 2))
    w = [al * x + be * y for x, y in zip(a1, a2)]
    z = [g_ * x + d_ * y for x, y in zip(*ns)]
    v = [x + y for x, y in zip(w, z)]
    if max(map(abs, v)) > 7 or max(map(abs, z)) > 6 or (not any(z)) or (v == w):
        raise Retry
    X = ['x_{1}', 'x_{2}', 'x_{3}', 'x_{4}']
    st = '$\\mathbb{R}^{4}$ の部分空間 $W$ は，次の $\\vec{a}_{1}$，$\\vec{a}_{2}$ で生成される．$W$ のすべてのベクトルと直交するベクトルの全体を $W$ の直交補空間といい，$W^{\\perp}$ で表す．' + dm(f'\\vec{{a}}_{{1}} = {cv(a1)},\\quad \\vec{{a}}_{{2}} = {cv(a2)},\\quad \\vec{{v}} = {cv(v)}') + '(1) $W^{\\perp}$ の基底を1組求めよ．' + BR + '(2) $\\vec{v}$ を，$W$ のベクトル $\\vec{w}$ と，$W^{\\perp}$ のベクトル $\\vec{u}$ の和 $\\vec{v} = \\vec{w} + \\vec{u}$ で表せ．'
    Af = lambda q: J('基底') + '\\ ' + basis(q)
    Bf = lambda p, q: f'\\vec{{w}} = {cv(p)},\\ \\vec{{u}} = {cv(q)}'
    an, bn = (Af(ns), Bf(w, z))
    dq = lambda a, i: f'\\dfrac{{\\vec{{v}} \\cdot \\vec{{a}}_{{{i}}}}}{{|\\vec{{a}}_{{{i}}}|^{{2}}}}'
    sol = ['(1) $\\vec{x} = {}^{t}(x_{1}\\ \\ x_{2}\\ \\ x_{3}\\ \\ x_{4})$ が $W^{\\perp}$ に含まれる条件は，$\\vec{a}_{1} \\cdot \\vec{x} = 0$，$\\vec{a}_{2} \\cdot \\vec{x} = 0$ である．この連立方程式の係数の行列を行基本変形すると' + dm(f'{mt([a1, a2])} {ARR}{mt(R)}') + 'なので' + dm(',\\quad '.join((f'{lin([int(q) for q in r], X)} = 0' for r in R))) + f'${X[fr[0]]} = s$，${X[fr[1]]} = t$ とおくと' + dm(f'\\vec{{x}} = s{cv(ns[0])} + t{cv(ns[1])}') + 'よって，基底は' + dm(basis(ns)) + 'である．(基底のとり方は1通りではない．)', '(2) $\\vec{a}_{1} \\cdot \\vec{a}_{2} = 0$ なので，$\\vec{w}$ は $\\vec{v}$ の $\\vec{a}_{1}$ 方向と $\\vec{a}_{2}$ 方向への正射影の和である．' + dm(f'\\vec{{v}} \\cdot \\vec{{a}}_{{1}} = {dot(v, a1)},\\quad |\\vec{{a}}_{{1}}|^{{2}} = {dot(a1, a1)}') + dm(f'\\vec{{v}} \\cdot \\vec{{a}}_{{2}} = {dot(v, a2)},\\quad |\\vec{{a}}_{{2}}|^{{2}} = {dot(a2, a2)}') + dm(f'\\vec{{w}} = {dq(a1, 1)}\\vec{{a}}_{{1}} + {dq(a2, 2)}\\vec{{a}}_{{2}}') + dm(f"= {lin([al, be], [chr(92) + 'vec{a}_{1}', chr(92) + 'vec{a}_{2}'])} = {cv(w)}") + dm(f'\\vec{{u}} = \\vec{{v}} - \\vec{{w}} = {cv(v)} - {cv(w)} = {cv(z)}'), '(検算) $\\vec{u} \\cdot \\vec{a}_{1} = 0$，$\\vec{u} \\cdot \\vec{a}_{2} = 0$ となることを確かめるとよい．']
    sw = [[-x for x in ns[0][:2]] + ns[0][2:], ns[1]]
    return mk('直交補空間', '標準', st, two(an, bn), alt(an, bn, [(Af([a1, a2]), '$W$ の基底になっている．'), (Af(sw) if sw != ns else Af([ns[0], [x + (i == 0) for i, x in enumerate(ns[1])]]), '内積が $0$ になるか確かめよう．')], [(Bf(z, w), '$\\vec{w}$ が $W$ のベクトルである．'), (Bf([al * x for x in a1], [x - al * y for x, y in zip(v, a1)]), '$\\vec{a}_{2}$ 方向の成分も必要である．')]), ['(1) 2つのベクトルとの内積が，どちらも $0$ になる条件を連立方程式で表す．'], sol, rng, {})

def pwl(l, k=0):
    e = 'n' if not k else f'n - {k}'
    return '' if l == 1 else f'({l})^{{{e}}}' if l < 0 else f'{l}^{{{e}}}'

def g_jordan(rng):
    l = rng.choice([1, 2, 3, -1, -2, 1, 2, 4])
    a, b = rng.choice([v for v in V2 if v[0] * v[1]])
    e = rng.choice([1, -1])
    N = [[e * a * b, -e * a * a], [e * b * b, -e * a * b]]
    A = [[l + N[0][0], N[0][1]], [N[1][0], l + N[1][1]]]
    if 0 in A[0] + A[1] and rng.random() < 0.5:
        raise Retry
    p2 = min(((x, y) for x in range(-3, 4) for y in range(-3, 4) if e * (b * x - a * y) == 1), key=lambda z: (abs(z[0]) + abs(z[1]), -z[0], -z[1]))
    P = tr([(a, b), p2])
    ode = rng.random() < 0.4
    st = '次の行列 $A$ について，問いに答えよ．' + dm(f'A = {mt(A)}') + f'(1) $A$ の固有値は $1$ つだけ(2重解)である．この固有値 ${L}$ と固有ベクトル $\\vec{{p}}_{{1}}$，および $(A - {L} E)\\vec{{p}}_{{2}} = \\vec{{p}}_{{1}}$ を満たす $\\vec{{p}}_{{2}}$ を1つずつ求めよ．' + BR
    Jn = mt([[l, 1], [0, l]])
    an_ = lambda u, v, w: f'{L} = {u},\\ \\vec{{p}}_{{1}} = {cv(v)},\\ \\vec{{p}}_{{2}} = {cv(w)}'
    an = an_(l, (a, b), p2)
    Pi = [[int(v) for v in r] for r in inv2(P)]
    s1 = '(1) 固有方程式は' + dm(f'{quad(1, -2 * l, l * l, L)} = 0') + dm(f'{fac(l)}^{{2}} = 0') + f'なので，${L} = {l}$(2重解)である．${amle(l)}\\vec{{x}} = \\vec{{0}}$ は' + dm(f"{mt(N)}{cv(['x', 'y'])} = {cv([0, 0])}") + dm(f"{lin(prim([b, -a]), 'xy')} = 0") + 'なので，固有ベクトルは $\\vec{p}_{1}$ を次のようにとればよい．' + dm(f'\\vec{{p}}_{{1}} = {cv((a, b))}') + f'${amle(l)}\\vec{{p}}_{{2}} = \\vec{{p}}_{{1}}$ は' + dm(f"{mt(N)}{cv(['x', 'y'])} = {cv((a, b))}") + dm(f"{lin([e * b, -e * a], 'xy')} = 1") + 'なので，例えば' + dm(f'\\vec{{p}}_{{2}} = {cv(p2)}') + 'である．(とり方は1通りではない．)'
    s0 = f"(2) $P = \\begin{{pmatrix}} \\vec{{p}}_{{1}} & \\vec{{p}}_{{2}} \\end{{pmatrix}}$ とすると，$A\\vec{{p}}_{{1}} = {co(l, chr(92) + 'vec{p}_{1}')}$，$A\\vec{{p}}_{{2}} = \\vec{{p}}_{{1}} {('+' if l > 0 else '-')} {('' if abs(l) == 1 else abs(l))}\\vec{{p}}_{{2}}$ なので" + dm(f'P^{{-1}}AP = {Jn}') + 'となる(ジョルダン標準形)．'
    if not ode:
        c1 = lambda k: '0' if k == 0 else co(k, 'n') + ('' if l == 1 else f' \\cdot {pwl(l, 1)}')
        ot = f'{pwl(l, 1)}'
        inner = [[add(str(l) if i == j else '0', co(N[i][j], 'n')) for j in range(2)] for i in range(2)]
        Mn = lambda Z: ot + mt([[add(str(l) if i == j else '0', co(Z[i][j], 'n')) for j in range(2)] for i in range(2)])
        st += '(2) (1) の結果を用いて，$A^{n}$ を求めよ($n$ は自然数)．'
        bn = f'A^{{n}} = {Mn(N)}'
        jn = mt([[pwl(l) or '1', c1(1)], ['0', pwl(l) or '1']])
        sol = [s1, s0 + 'この行列を $n$ 乗すると' + dm(f'{Jn}^{{n}} = {jn}') + 'なので' + dm(f'A^{{n}} = P{Jn}^{{n}}P^{{-1}}') + dm(f'= {mt(P)}{jn}{mt(Pi)}') + dm(f'= {ot}{mt(inner)}'), '(検算) $n = 1$ とすると，もとの行列 $A$ になる．']
        wb = [(f'A^{{n}} = {Mn(neg(N))}', '符号を確かめよう．'), (f"A^{{n}} = {pwl(l) or ''}{mt([[1 + N[0][0], N[0][1]], [N[1][0], 1 + N[1][1]]])}", '対角線の上の成分にも $n$ が現れる．')]
    else:
        x0 = [rng.randint(-2, 3), rng.randint(-2, 3)]
        n0 = app(N, x0)
        if not any(x0) or not any(n0) or max(map(abs, n0)) > 12:
            raise Retry
        ex = f"e^{{{co(l, 't')}}}"
        c2, c1_ = (app(Pi, x0)[1], app(Pi, x0)[0])
        Mx = lambda n1: ex + cv([add(str(x) if x else '0', co(y, 't')) for x, y in zip(x0, n1)])
        st += '(2) 次の連立微分方程式の解を，(1) の結果を用いて求めよ．' + dm(f'\\dfrac{{d\\vec{{x}}}}{{dt}} = A\\vec{{x}},\\quad \\vec{{x}}(0) = {cv(x0)}')
        bn = f'\\vec{{x}} = {Mx(n0)}'
        c1t = add(str(c1_) if c1_ else '0', co(c2, 't'))
        sol = [s1, s0 + '$\\vec{x} = P\\vec{y}$，$\\vec{y} = {}^{t}(y_{1}\\ \\ y_{2})$ とおくと' + dm(f"\\dfrac{{dy_{{1}}}}{{dt}} = {co(l, 'y_{1}')} + y_{{2}},\\quad \\dfrac{{dy_{{2}}}}{{dt}} = {co(l, 'y_{2}')}") + '2番目の式から $y_{2}$ を求め，1番目の式に代入して解くと' + dm(f'y_{{2}} = c_{{2}}{ex},\\quad y_{{1}} = (c_{{1}} + c_{{2}}t){ex}') + '$t = 0$ とすると' + dm(f"{cv(['c_{1}', 'c_{2}'])} = P^{{-1}}\\vec{{x}}(0) = {mt(Pi)}{cv(x0)} = {cv([c1_, c2])}") + 'よって' + dm(f'\\vec{{x}} = P\\vec{{y}} = {ex}{mt(P)}{cv([c1t, c2])}') + dm(f'= {Mx(n0)}'), '(検算) $t = 0$ とすると，初期条件を満たす．']
        wb = [(f'\\vec{{x}} = {Mx([-v for v in n0])}', '符号を確かめよう．'), (f'\\vec{{x}} = {ex}{cv(x0)}', '$t$ をかけた項も必要である．')]
    wa = [(an_(-l, (a, b), p2), '固有値の符号を確かめよう．'), (an_(l, p2, (a, b)), '$\\vec{p}_{1}$ が固有ベクトルである．')]
    return mk('2次の行列のジョルダン標準形', '標準', st, two(an, bn), alt(an, bn, wa, wb), ['(2) $\\vec{p}_{1}$，$\\vec{p}_{2}$ を並べた行列 $P$ で，$A$ を簡単な形にする．'], sol, rng, {})

def _char3(A):
    t = A[0][0] + A[1][1] + A[2][2]
    m = sum((A[i][i] * A[j][j] - A[i][j] ** 2 for i, j in ((0, 1), (0, 2), (1, 2))))
    a, b, c, h, g, f = (A[0][0], A[1][1], A[2][2], A[0][1], A[0][2], A[1][2])
    d = a * b * c + 2 * f * g * h - a * f * f - b * g * g - c * h * h
    return (t, m, d)

SURF = {(3, 0, 0): '楕円面', (2, 1, 0): '一葉双曲面', (1, 2, 0): '二葉双曲面', (2, 0, 1): '楕円柱面', (1, 1, 1): '双曲柱面'}

@functools.lru_cache(None)
def _quadrics():
    out = {}
    for a, b, c in itertools.product(range(-2, 5), repeat=3):
        for h, g, f in itertools.product(range(-2, 3), repeat=3):
            if (h, g, f).count(0) > 1:
                continue
            A = [[a, h, g], [h, b, f], [g, f, c]]
            t, m, d = _char3(A)
            rt = [x for x in range(-6, 10) if x ** 3 - t * x * x + m * x - d == 0]
            for u, v, w in itertools.combinations_with_replacement(rt[::-1], 3):
                if u + v + w == t and u * v + v * w + w * u == m and (u * v * w == d):
                    k = (sum((z > 0 for z in (u, v, w))), sum((z < 0 for z in (u, v, w))), sum((z == 0 for z in (u, v, w))))
                    if k in SURF and max(map(abs, (u, v, w))) <= 7:
                        out.setdefault(k, []).append((A, (u, v, w)))
    return out

def g_quadric(rng):
    k = rng.choice(list(SURF))
    A, e = rng.choice(_quadrics()[k])
    e = sorted(e, reverse=True)
    if k == (1, 1, 1):
        e = [e[0], e[2], 0]
    d = rng.choice([1, 1, 2, 3, 4, 6])
    X = ['x^{2}', 'y^{2}', 'z^{2}', 'xy', 'yz', 'zx']
    cs = [A[0][0], A[1][1], A[2][2], 2 * A[0][1], 2 * A[1][2], 2 * A[0][2]]
    st = '次の方程式が表す2次曲面を考える．' + dm(f'{lin(cs, X)} = {d}') + '(1) 左辺を，対称行列 $A$ を用いて ${}^{t}\\vec{x}A\\vec{x}$ と表す．ただし，$\\vec{x} = {}^{t}(x\\ \\ y\\ \\ z)$ とする．$A$ とその固有値を求めよ．' + BR + '(2) 直交行列による座標の変換で，方程式を $\\alpha X^{2} + \\beta Y^{2} + \\gamma Z^{2} = ' + str(d) + '$ の形に直せ．ただし，$\\alpha \\geqq \\beta \\geqq \\gamma$ とする．また，曲面の種類を，楕円面・一葉双曲面・二葉双曲面・楕円柱面・双曲柱面の中から選べ．'
    des = sorted(e, reverse=True)
    es = lambda q: f'A = {mt(q[0])},\\ {L} = {J2(q[1])}'

    def J2(v):
        u = sorted(set(v), reverse=True)
        return ',\\ '.join((f'{x}' + (f"\\ {J('(2重解)')}" if list(v).count(x) == 2 else f"\\ {J('(3重解)')}" if list(v).count(x) == 3 else '') for x in u))
    sf = lambda v: f"{lin(v, ['X^{2}', 'Y^{2}', 'Z^{2}'])} = {d}"
    Bf = lambda v, n: f'{sf(v)},\\ {J(n)}'
    an, bn = (es((A, des)), Bf(des, SURF[k]))
    t, m, dt_ = _char3(A)
    vm = mt([[ent(A[0][0]), A[0][1], A[0][2]], [A[0][1], ent(A[1][1]), A[1][2]], [A[0][2], A[1][2], ent(A[2][2])]], 'vmatrix')
    pol = add(f'-{L}^{{3}}', co(t, f'{L}^{{2}}') if t else '0', co(-m, L) if m else '0', str(dt_) if dt_ else '0')
    ft = ''.join((fac(x) + (f'^{{{des.count(x)}}}' if des.count(x) > 1 else '') for x in sorted(set(des), key=lambda z: (z != 0, -z))))
    sgn = {(3, 0, 0): '3つとも正', (2, 1, 0): '2つが正，1つが負', (1, 2, 0): '1つが正，2つが負', (2, 0, 1): '2つが正，1つが $0$', (1, 1, 1): '1つが正，1つが負，1つが $0$'}[k]
    sol = ['(1) $xy$，$yz$，$zx$ の係数は，半分ずつ2つの成分に分けるので' + dm(f'A = {mt(A)}') + '固有方程式は' + dm(f'|A - {L} E| = {vm}') + dm(f'= {pol}') + dm(f'= -{ft} = 0') + f'なので，固有値は ${L} = {J2(des)}$ である．', '(2) 固有ベクトルからつくった直交行列 $P$ を用いて $\\vec{x} = P\\vec{X}$，$\\vec{X} = {}^{t}(X\\ \\ Y\\ \\ Z)$ とおくと，固有値が係数になるので' + dm(sf(des)) + f'固有値は{sgn}なので，この曲面は{SURF[k]}である．' + ('(ふくまれない文字の軸の方向には，同じ切り口が続く．)' if k[2] else '')]
    nx = {'楕円面': '一葉双曲面', '一葉双曲面': '二葉双曲面', '二葉双曲面': '一葉双曲面', '楕円柱面': '楕円面', '双曲柱面': '二葉双曲面'}[SURF[k]]
    A2 = [[A[i][j] if i == j else 2 * A[i][j] for j in range(3)] for i in range(3)]
    return mk('2次曲面の分類', '標準', st, two(an, bn), alt(an, bn, [(es((A2, des)), '$xy$ などの係数は，半分ずつ分ける．'), (es((A, [-x for x in des[::-1]])), '固有値の符号を確かめよう．')], [(Bf(des, nx), '固有値の符号の個数を確かめよう．')]), ['(1) $xy$ の係数の半分が，$(1,\\ 2)$ 成分と $(2,\\ 1)$ 成分になる．'], sol, rng, {'k': list(k)})

def f_quadric(m):
    k = tuple(m['k'])
    cap = {(3, 0, 0): '楕円面', (2, 1, 0): '一葉双曲面($Z$ 軸が中心)', (1, 2, 0): '二葉双曲面($X$ 軸が中心)', (2, 0, 1): '楕円柱面($Z$ 軸の方向に続く)', (1, 1, 1): '双曲柱面($Z$ 軸の方向に続く)'}[k] + 'のおおよその形'
    g = G(False, W=3.6, H=3.6, cap=cap)
    ell = lambda y, r, b=True: (g.line(*ring((0, y), r, 180, 360, ry=0.28 * r)), g.line(*ring((0, y), r, 0, 180, ry=0.28 * r), **{'dash': True} if b else {}))
    ax = lambda a, b, s: (g.line((0, a), (0, b), color='gray'), g.text((0, b), s, 'above'))
    if k == (3, 0, 0):
        g.line(*ring((0, 0), 1.6, ry=1.15))
        g.line(*ring((0, 0), 1.6, 180, 360, ry=0.4))
        g.line(*ring((0, 0), 1.6, 0, 180, ry=0.4), dash=True)
    elif k == (2, 1, 0):
        f = lambda z: 0.75 * math.sqrt(1 + z * z)
        zs = [-1.6 + 3.2 * i / 40 for i in range(41)]
        for s in (1, -1):
            g.line(*[(s * f(z), z) for z in zs])
        ell(1.6, f(1.6), False)
        ell(0, f(0))
        ell(-1.6, f(1.6))
        ax(1.6, 2.6, 'Z')
    elif k == (1, 2, 0):
        f = lambda x: 0.55 * math.sqrt(1 + (x / 0.6) ** 2)
        r = 1.5
        for s in (1, -1):
            g.line(*[(x, s * f(x)) for x in [-r + 2 * r * i / 40 for i in range(41)]])
            ell(s * f(r), r, s < 0)
        ax(-0.55, 0.55, '')
        ax(f(r), f(r) + 1.0, 'X')
    elif k == (2, 0, 1):
        for s in (1, -1):
            g.line((s * 1.2, -1.5), (s * 1.2, 1.5))
        ell(1.5, 1.2, False)
        ell(-1.5, 1.2)
        ax(1.5, 2.5, 'Z')
    else:
        q = S3(az=62, el=26, W=3.8, H=3.8, cap=cap)
        for s in (1, -1):
            c = [(s * 0.55 * math.sqrt(1 + (y / 0.55) ** 2), y) for y in [-1.1 + 2.2 * i / 30 for i in range(31)]]
            for z in (-1.0, 1.0):
                q.line(*[(x, y, z) for x, y in c])
            for x, y in (c[0], c[15], c[-1]):
                q.line((x, y, -1.0), (x, y, 1.0), **{'color': 'gray'} if y == c[15][1] else {})
        q.line((0, 0, -1.3), (0, 0, 1.7), color='gray')
        q.text((0, 0, 1.7), 'Z', 'above')
        return q
    return g

def cz(p, q):
    return str(p) if q == 0 else (str(p) if p else '') + (('-' if q < 0 else '') if not p else ' - ' if q < 0 else ' + ') + ('' if abs(q) == 1 else str(abs(q))) + 'i'

@functools.lru_cache(None)
def _herm():
    out = []
    for a, b, p, q in itertools.product(range(-3, 7), range(-3, 7), range(-3, 4), range(-3, 4)):
        if q == 0:
            continue
        k = (a - b) ** 2 + 4 * (p * p + q * q)
        r = math.isqrt(k)
        if r * r != k or (a + b + r) % 2:
            continue
        l1, l2 = ((a + b + r) // 2, (a + b - r) // 2)
        if max(abs(l1), abs(l2)) <= 9:
            out.append((a, b, p, q, l1, l2))
    return out

def g_herm(rng):
    a, b, p, q, l1, l2 = rng.choice(_herm())

    def vec(l):
        g = math.gcd(p, q, l - a)
        return (p // g, q // g, (l - a) // g)
    v1, v2 = (vec(l1), vec(l2))
    cz_ = lambda v: f'\\begin{{pmatrix}} {cz(v[0], v[1])} \\\\ {v[2]} \\end{{pmatrix}}'
    par = lambda s: f'({s})' if ' ' in s or s.startswith('-') else s
    z, zb = (cz(p, q), cz(p, -q))
    H = f'\\begin{{pmatrix}} {a} & {z} \\\\ {zb} & {b} \\end{{pmatrix}}'
    st = '複素数を成分とする次の行列 $H$ は，転置して各成分を共役な複素数にすると，もとの $H$ にもどる(エルミート行列)．' + dm(f'H = {H}') + f'(1) $H$ の固有値 ${L}_{{1}}$，${L}_{{2}}$(${L}_{{1}} > {L}_{{2}}$)を求めよ．' + BR + '(2) それぞれの固有値に対する固有ベクトル $\\vec{p}_{1}$，$\\vec{p}_{2}$ を1つずつ求めよ．'
    Af = lambda u, v: f'{L}_{{1}} = {u},\\ {L}_{{2}} = {v}'
    Bf = lambda u, v: f'\\vec{{p}}_{{1}} = {cz_(u)},\\ \\vec{{p}}_{{2}} = {cz_(v)}'
    an, bn = (Af(l1, l2), Bf(v1, v2))
    n2 = p * p + q * q

    def one(i, l, v):
        g = math.gcd(p, q, l - a)
        c0 = a - l
        return f"${L}_{{{i}}} = {l}$ のとき，${amle(l, 'H')}\\vec{{x}} = \\vec{{0}}$ の第1行は" + dm(f"{co(c0, 'x')} + {par(z)}y = 0") + f'なので，$x = {z}$，$y = {-c0}$ とすると成り立つ．' + (f'${abs(g)}$ でわって簡単にすると' if g > 1 else 'よって') + dm(f'\\vec{{p}}_{{{i}}} = {cz_(v)}')
    ip = v1[0] * v2[0] + v1[1] * v2[1]
    sol = ['(1) 固有方程式は' + dm(f'|H - {L} E| = \\begin{{vmatrix}} {ent(a)} & {z} \\\\ {zb} & {ent(b)} \\end{{vmatrix}}') + dm(f'= ({ent(a)})({ent(b)}) - {par(z)}{par(zb)}') + f'ここで，${par(z)}{par(zb)} = {n2}$ なので' + dm(f'{quad(1, -(a + b), a * b - n2, L)} = 0') + dm(f'{fac(l1)}{fac(l2)} = 0' if l1 or not l2 else f'{fac(l1)}{fac(l2)} = 0') + f'よって，${an}$ である．', '(2) ' + one(1, l1, v1) + one(2, l2, v2) + 'である．(固有ベクトルは，$0$ でない複素数を何倍しても固有ベクトルなので，表し方は1通りではない．)', '(参考) エルミート行列の固有値は，必ず実数になる．また，異なる固有値に対する固有ベクトルは直交する．複素数のベクトルの内積では一方を共役な複素数にするので，ここでは' + dm(f"{par(cz(v1[0], -v1[1]))} \\cdot {par(cz(v2[0], v2[1]))} + {pn(v1[2])} \\cdot {pn(v2[2])} = {ip} {('-' if v1[2] * v2[2] < 0 else '+')} {abs(v1[2] * v2[2])} = 0") + 'となる．']
    cj = lambda v: (v[0], -v[1], v[2])
    return mk('エルミート行列の固有値', '標準', st, two(an, bn), alt(an, bn, [(Af(-l2, -l1), '因数分解の符号を確かめよう．'), (Af(l1 + 1, l2 - 1), '固有方程式の定数項を確かめよう．')], [(Bf(v2, v1), '固有値と固有ベクトルの組合せを確かめよう．'), (Bf(cj(v1), cj(v2)), '$i$ の符号を確かめよう．')]), [f'(1) ${par(z)}{par(zb)} = {n2}$ は実数になる．'], sol, rng, {})

PT = lambda k, nm, g, u, h=0.45, pts=5: ProblemType(k, nm, '標準', g, intro='', points=pts, height=h, unit=u)

FIG = {'lx_lsq': f_lsq, 'lx_quadric': f_quadric}

W_ = lambda *t: with_answer_fig([PT(*t)], FIG)

PREP_VS = [PT('lx_sumint', '部分空間の和と共通部分', often(g_sumint, 200), 'ベクトル空間と線形写像(編入対策)', 0.5, 10)]

PREP_EI = [PT('lx_orthcomp', '直交補空間', often(g_orthcomp, 400), '固有値と内積(編入対策)', 0.5, 10)] + W_('lx_lsq', '最小2乗解', often(g_lsq, 40), '固有値と内積(編入対策)', 0.5, 10) + [PT('lx_jordan', '2次の行列のジョルダン標準形', often(g_jordan, 10), '固有値と内積(編入対策)', 0.5, 10)] + W_('lx_quadric', '2次曲面の分類', g_quadric, '固有値と内積(編入対策)', 0.5, 10) + [PT('lx_herm', 'エルミート行列の固有値', g_herm, '固有値と内積(編入対策)', 0.45, 10)]
