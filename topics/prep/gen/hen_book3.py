# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import itertools
import math

from .ex_core import Retry
from .hen_book2 import PT, ptex
from .la_mat import inv, mmul, nz, unimod
from .lib_book import dfr, dm
from .lx_book import L, co, cv, fac, frm, mk, mt, prim, tr
from .ml_book import alt, often, pn, two
from .ny_book import BR
from .vb_book import add


B_ = lambda s, i='': f'\\boldsymbol{{{s}}}' + (f'_{{{i}}}' if i != '' else '')

ints = lambda M: [[int(v) for v in r] for r in M]

mx = lambda M: max((abs(v) for r in M for v in r))

vec = lambda M, v: [sum((a * b for a, b in zip(r, v))) for r in M]

minus = lambda A, l: [[A[i][j] - (l if i == j else 0) for j in range(len(A))] for i in range(len(A))]

shE = lambda l, X='A': X if l == 0 else f"{X} {('-' if l > 0 else '+')} {('' if abs(l) == 1 else dfr(abs(l)))}E"

def par(t):
    return f'({t})' if ' + ' in t or ' - ' in t or t.startswith('-') else t

def g_inimage(rng):
    return often(g_im_mat if rng.random() < 0.35 else g_im_cond, 300)(rng)

def aug(A, b):
    return '\\left(\\begin{array}{' + 'c' * len(A[0]) + '|c} ' + ' \\\\ '.join((' & '.join((str(v) for v in list(r) + [c])) for r, c in zip(A, b))) + ' \\end{array}\\right)'

def fpqr(c):
    return add(*[co(k, v) if k else '' for k, v in zip(c, 'pqr')])

def op(i, k, j):
    return '' if k == 0 else f"第{i}行 ${('-' if k > 0 else '+')}$ 第{j}行" + ('' if abs(k) == 1 else f' $\\times {abs(k)}$')

def g_im_cond(rng):
    u, v, w = (rng.randint(-2, 3), rng.randint(-2, 3), nz(rng, -2, 3))
    l2, l3, m = (nz(rng, -2, 3), nz(rng, -2, 3), nz(rng, -2, 2))
    r1, r2 = ([1, u, v], [0, 1, w])
    A = [r1, [l2 * a + b for a, b in zip(r1, r2)], [l3 * a + m * b for a, b in zip(r1, r2)]]
    if mx(A) > 6 or sum((x == 0 for r in A for x in r)) > 2 or any((tr(A)[i] == tr(A)[j] for i, j in ((0, 1), (1, 2), (0, 2)))):
        raise Retry
    c = [m * l2 - l3, -m, 1]
    if not all(c) or max(map(abs, c)) > 5:
        raise Retry
    k = [v - u * w, 0, 0]
    k = [u * w - v, -w, 1]
    quad = rng.random() < 0.4
    if quad:
        e = rng.sample([0, 1, 2], 3)
        pol = [0, 0, 0]
        for i in range(3):
            pol[e[i]] += c[i]
        s, D = (pol[2], pol[1] ** 2 - 4 * pol[0] * pol[2])
        r = next((x for x in range(1, 12) if x * x == D), None)
        if r is None:
            raise Retry
        rts = sorted([F(-pol[1] - r, 2 * s), F(-pol[1] + r, 2 * s)])
        if any((x.denominator > 1 or x == 0 for x in rts)):
            raise Retry
        rts = [int(x) for x in rts]
        b = [['1', 'a', 'a^{2}'][i] for i in e]
        a2 = f'a = {rts[0]},\\ {rts[1]}'
        eq = add(*[co(c[i], b[i]) if e[i] else str(c[i]) for i in range(3)])
        g = s
        nrm = ptex([F(x, g) for x in pol], 'a')
        ask = '(2) ベクトル ' + f"${B_('b')} = {cv(b)}$ が $\\mathrm{{Im}}\\,f$ に入るような，定数 $a$ の値をすべて求めよ．"
        s2 = [f'(2) $p = {b[0]}$，$q = {b[1]}$，$r = {b[2]}$ を (1) の条件に代入すると' + dm(f'{eq} = 0') + (dm(f'{nrm} = 0') if nrm != eq else '') + dm(f"{fac(rts[0], 'a')}{fac(rts[1], 'a')} = 0") + f'よって' + dm(a2)]
        w2 = [(f'a = {-rts[1]},\\ {-rts[0]}', '因数分解したあとの符号を確かめよう．'), (f'a = {rts[1]}', '2次方程式の解は2つある．'), (f'a = {rts[0] - 1},\\ {rts[1]}', '求めた値を条件に代入して確かめよう．')]
        if rts[0] == -rts[1]:
            raise Retry
        meta = {'kind': 'quad', 'roots': rts, 'A': A}
    else:
        x0 = [rng.randint(-2, 3), rng.randint(-2, 3), 0]
        bn = vec(A, x0)
        i = rng.randrange(3)
        if 0 in bn or max(map(abs, bn)) > 9:
            raise Retry
        a0 = bn[i]
        b = ['a' if j == i else str(x) for j, x in enumerate(bn)]
        sub = add(*[co(c[j], 'a') if j == i else f"{('' if c[j] == 1 else '-' if c[j] == -1 else str(c[j]) + ' ' + chr(92) + 'cdot ')}{(str(bn[j]) if j == 0 and c[0] == 1 else pn(bn[j]))}" for j in range(3)])
        rest = sum((c[j] * bn[j] for j in range(3) if j != i))
        lhs = add(co(c[i], 'a'), str(rest) if rest else '')
        gen = f"{B_('x')} = {cv(x0)} + t{cv(k)}\\ (t\\ \\text{{は任意の実数}})"
        a2 = f'a = {a0},\\ \\allowbreak {gen}'
        ask = f"(2) ベクトル ${B_('b')} = {cv(b)}$ が $\\mathrm{{Im}}\\,f$ に入るような，定数 $a$ の値を求めよ．また，そのとき $f({B_('x')}) = {B_('b')}$ となる ${B_('x')}$ をすべて求めよ．"
        p_, q_ = (bn[0], bn[1] - l2 * bn[0])
        e1 = add('x', co(u, 'y') if u else '', co(v, 'z') if v else '')
        e2 = add('y', co(w, 'z'))
        s2 = [f'(2) $p = {b[0]}$，$q = {b[1]}$，$r = {b[2]}$ を (1) の条件に代入すると' + dm(f'{sub} = 0') + dm(f'{lhs} = 0') + f'よって' + dm(f'a = {a0}'), f'このとき，(1) の最後の行列に $p = {bn[0]}$，$q = {bn[1]}$ を代入して，式にもどすと' + dm(f'\\left\\{{\\begin{{array}}{{l}} {e1} = {p_} \\\\ {e2} = {q_} \\end{{array}}\\right.') + f'$z = t$ とおくと' + dm(f"y = {add(str(q_) if q_ else '', co(-w, 't'))},\\qquad x = " + add(str(x0[0]) if x0[0] else '', co(k[0], 't') if k[0] else '')) + 'よって' + dm(gen.split('\\ (t')[0]) + '($t$ は任意の実数)．']
        x1 = [x0[0] + 1, x0[1], 0]
        w2 = [(f'a = {-a0},\\ \\allowbreak {gen}', '移項したときの符号を確かめよう．'), (f'a = {a0},\\ \\allowbreak {gen.replace(cv(k), cv([-k[0], k[1], k[2]]) if k[0] else cv([1, k[1], 1]))}', '$t$ の係数のベクトルは，$A\\boldsymbol{x} = \\boldsymbol{0}$ をみたす．'), (f'a = {a0},\\ \\allowbreak {gen.replace(cv(x0), cv(x1))}', '$A$ にかけて，$\\boldsymbol{b}$ になるか確かめよう．')]
        meta = {'kind': 'lin', 'a': a0, 'A': A}
    f1 = lambda t: f'{fpqr(t)} = 0'
    st = f"行列 $A = {mt(A)}$ で表される線形写像 $f : \\mathbb{{R}}^{{3}} \\to \\mathbb{{R}}^{{3}}$，$f({B_('x')}) = A{B_('x')}$ を考える．" + BR + f"(1) ベクトル ${cv('pqr')}$ が $f$ の像 $\\mathrm{{Im}}\\,f$ に入るための，$p$，$q$，$r$ の条件を求めよ．" + BR + ask
    A2 = [A[0], r2, [m * x for x in r2]]
    q1, r1_ = (add('q', co(-l2, 'p')), add('r', co(-l3, 'p')))
    ops = '，'.join((x for x in (op(2, l2, 1), op(3, l3, 1)) if x))
    sol = [f"(1) ${cv('pqr')}$ が $\\mathrm{{Im}}\\,f$ に入るのは，$A{B_('x')} = {cv('pqr')}$ となる ${B_('x')}$ があるとき，つまり，この連立1次方程式が解をもつときである．$p$，$q$，$r$ を右に並べて，行の基本変形を行う．" + dm(aug(A, 'pqr')) + dm(f"\\longrightarrow {aug(A2, ['p', q1, r1_])}") + f'({ops})' + dm(f"\\longrightarrow {aug([A[0], r2, [0, 0, 0]], ['p', q1, fpqr(c)])}") + f'({op(3, m, 2)})', f'最後の行は，左側の成分がすべて $0$ なので，解をもつ条件は，右側も $0$ になることである．' + dm(f1(c)) + '(参考) $\\mathrm{Im}\\,f$ は，この式で表される原点を通る平面である．'] + s2
    w1 = [(f1([-c[0], c[1], c[2]]), '行の基本変形での符号を確かめよう．'), (f1([c[0], -c[1], c[2]]), '行の基本変形での符号を確かめよう．')]
    return mk('ベクトルが線形写像の像に入る条件', '標準', st, two(f1(c), a2), alt(f1(c), a2, w1, w2), ['(1) $A\\boldsymbol{x} = \\boldsymbol{b}$ が解をもつ条件を調べる．'], sol, rng, meta)

def g_im_mat(rng):
    u, v, w = (rng.randint(-2, 2), rng.randint(-2, 3), rng.randint(-2, 2))
    l2, l3, m = (nz(rng, -2, 2), nz(rng, -2, 2), nz(rng, -2, 2))
    al, be = rng.sample([-3, -2, -1, 1, 2, 3], 2)
    if al == -be:
        raise Retry
    k, s, t = (nz(rng, -2, 2), nz(rng, -2, 3), nz(rng, -2, 3))
    g = [al * be, -(al + be), 1]
    h = [-k * al, k]
    A = [[1, u, v], [l2, l2 * u + 1, l2 * v + w], [l3, l3 * u + m, None]]
    c33 = [l3 * v + m * w + g[0], g[1], 1]
    b = [s, l2 * s + t, None]
    b3 = [l3 * s + m * t + h[0], h[1]]
    nums = [x for r in A for x in r if x is not None] + b[:2] + [c33[0], b3[0]]
    if max(map(abs, nums)) > 7 or c33[0] == 0 or b3[0] == 0:
        raise Retry
    As = [A[0], A[1], [A[2][0], A[2][1], ptex(c33, 'a')]]
    bs = [b[0], b[1], ptex(b3, 'a')]
    lo, hi = sorted([al, be])
    f1 = lambda x, y: f'a = {x},\\ {y}'
    f2 = lambda x: f'a = {x}'
    A2 = [A[0], [0, 1, w], [0, m, ptex([m * w + g[0], g[1], 1], 'a')]]
    A3 = [A[0], [0, 1, w], [0, 0, ptex(g, 'a')]]
    st = f"$a$ を定数とする．行列 $A$ で表される線形写像 $f : \\mathbb{{R}}^{{3}} \\to \\mathbb{{R}}^{{3}}$，$f({B_('x')}) = A{B_('x')}$ と，ベクトル ${B_('b')}$ を次のように定める．" + dm(f"A = {mt(As)},\\qquad {B_('b')} = {cv(bs)}") + '(1) $f$ の像 $\\mathrm{Im}\\,f$ の次元が $2$ になるような $a$ の値をすべて求めよ．' + BR + f"(2) (1) で求めた $a$ の値のうち，${B_('b')}$ が $\\mathrm{{Im}}\\,f$ に入るものを求めよ．"
    ops = '，'.join((x for x in (op(2, l2, 1), op(3, l3, 1)) if x))
    ho = lambda x: k * (x - al)
    gb = f"{fac(lo, 'a')}{fac(hi, 'a')}"
    sol = [f"(1) (2) でも使うので，$A$ の右に ${B_('b')}$ を並べて，行の基本変形を行う．" + dm(aug(As, bs)) + dm(f"\\longrightarrow {aug(A2, [s, t, ptex([m * t + h[0], h[1]], 'a')])}") + f'({ops})' + dm(f"\\longrightarrow {aug(A3, [s, t, ptex(h, 'a')])}") + f'({op(3, m, 2)})', '$\\mathrm{Im}\\,f$ の次元は $A$ の階数に等しい．左側の第1行と第2行は1次独立なので，階数が $2$ になるのは，左側の第3行がすべて $0$ になるときなので' + dm(f"{ptex(g, 'a')} = 0") + dm(f'{gb} = 0') + 'よって' + dm(f1(lo, hi)), f"(2) ${B_('b')}$ が $\\mathrm{{Im}}\\,f$ に入るのは，$A{B_('x')} = {B_('b')}$ が解をもつときである．第3行の左側はすべて $0$ なので，右側の ${ptex(h, 'a')}$ も $0$ になればよい．", f"・$a = {al}$ のとき，右側は $0$ になる．${B_('b')}$ は $\\mathrm{{Im}}\\,f$ に入る．", f"・$a = {be}$ のとき，右側は ${ho(be)}$ で，$0$ でない．${B_('b')}$ は $\\mathrm{{Im}}\\,f$ に入らない．", 'よって' + dm(f2(al))]
    return mk('ベクトルが線形写像の像に入る条件', '標準', st, two(f1(lo, hi), f2(al)), alt(f1(lo, hi), f2(al), [(f1(*sorted([-al, -be])), '因数分解したあとの符号を確かめよう．')], [(f2(be), '右側も $0$ になる値を選ぶ．'), (f2('') + f'{lo},\\ {hi}', '右側の成分が $0$ になるかどうかも調べる．')]), ['(1) $\\dim \\mathrm{Im}\\,f = \\mathrm{rank}\\,A$ である．'], sol, rng, {'kind': 'mat'})

def g_restrict(rng):
    k = rng.random()
    return often(g_rs_inv if k < 0.45 else g_rs_map if k < 0.75 else g_rs_poly, 1500)(rng)

def plane(n):
    return add(*[co(c, v) if c else '' for c, v in zip(n, 'xyz')]) + ' = 0'

cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

@functools.lru_cache(maxsize=None)
def bank():
    V = [v for v in itertools.product(range(-2, 3), repeat=3) if v.count(0) == 1 and max(v) > 0 and (prim(list(v)) in (list(v), [-x for x in v]))]
    out = []
    for p1, p2 in itertools.permutations(V, 2):
        n = cross(p1, p2)
        if max(map(abs, n)) > 3 or n.count(0) or math.gcd(*n) != 1:
            continue
        if n[0] < 0:
            n = [-x for x in n]
        o = [v for v in itertools.product((-1, 0, 1), repeat=3) if sum((a * b for a, b in zip(n, v))) == 1]
        if o:
            out.append(([list(p1), list(p2)], n, o))
    return out

def basis2(rng):
    p, n, o = rng.choice(bank())
    return (tr([*p, list(rng.choice(o))]), n)

def rs_solve(tgt, q, names, cs):
    rows = [f"{add(*[co(a, s) if a else '' for a, s in zip((q[0][i], q[1][i]), 'st')])} = {tgt[i]}" for i in range(3)]
    return dm(f'\\left\\{{\\begin{{array}}{{l}} ' + ' \\\\ '.join(rows) + ' \\end{array}\\right.') + f'これを解くと，$s = {cs[0]}$，$t = {cs[1]}$ なので'

def g_rs_inv(rng):
    P, n = basis2(rng)
    p = tr(P)
    l1, l2 = rng.sample([-2, -1, 1, 2, 3, 4], 2)
    S = [[1, rng.randint(-1, 2)], [0, 1]]
    S = ints(mmul([[1, 0], [nz(rng, -1, 1), 1]], S))
    if S[0][1] == 0:
        raise Retry
    B = ints(mmul(mmul(S, [[l1, 0], [0, l2]]), inv(S)))
    c = rng.choice([-1, 0, 1, 2])
    M = [[B[0][0], B[0][1], rng.randint(-2, 2)], [B[1][0], B[1][1], rng.randint(-2, 2)], [0, 0, c]]
    A = ints(mmul(mmul(P, M), inv(P)))
    if mx(A) > 7 or mx(B) > 5 or 0 in B[0] + B[1] or (sum((v == 0 for r in A for v in r)) > 3) or (B == tr(B)):
        raise Retry
    f1_, f2_ = (vec(A, p[0]), vec(A, p[1]))
    if max(map(abs, f1_ + f2_)) > 9:
        raise Retry
    ft = lambda a, b: f"f({B_('p', 1)}) = {cv(a)},\\ f({B_('p', 2)}) = {cv(b)}"
    b_ = lambda X: f'B = {mt(X)}'
    st = f"行列 $A = {mt(A)}$ で表される $\\mathbb{{R}}^{{3}}$ の線形変換 $f({B_('x')}) = A{B_('x')}$ と，部分空間" + dm(f'W = \\left\\{{ (x,\\ y,\\ z)\\ \\middle|\\ {plane(n)} \\right\\}}') + f"を考える．$W$ のどのベクトルも，$f$ によって $W$ のベクトルに移る．そこで，$f$ で移すベクトルを $W$ のベクトルだけにした線形変換 $g : W \\to W$，$g({B_('x')}) = f({B_('x')})$ を考える(これを，$f$ の $W$ への制限という)．また，$W$ の基底として次の ${B_('p', 1)}$，${B_('p', 2)}$ をとる．" + dm(f"{B_('p', 1)} = {cv(p[0])},\\qquad {B_('p', 2)} = {cv(p[1])}") + f"(1) $f({B_('p', 1)})$，$f({B_('p', 2)})$ を求めよ．" + BR + f"(2) 基底 $\\{{{B_('p', 1)},\\ {B_('p', 2)}\\}}$ に関する $g$ の表現行列 $B$ を求めよ．"
    return rs_mk(rng, st, A, p[:2], p[:2], 'p', 'p', f1_, f2_, B, ft, b_, n, {'kind': 'inv'})

def rs_mk(rng, st, A, p, q, np_, nq, f1_, f2_, B, ft, b_, n2, meta):
    lc = lambda c: add(*[co(x, B_(nq, i + 1)) if x else '' for i, x in enumerate(c)])
    c1, c2 = ([B[0][0], B[1][0]], [B[0][1], B[1][1]])
    dst = 'W' if np_ == nq else "W'"
    sol = ['(1) 行列 $A$ をかけると' + dm(f'f({B_(np_, 1)}) = {mt(A)}{cv(p[0])} = {cv(f1_)}') + dm(f'f({B_(np_, 2)}) = {mt(A)}{cv(p[1])} = {cv(f2_)}') + f'(検算) どちらの成分も，${dst}$ の式 ${plane(n2)}$ をみたす．', f'(2) 表現行列の第1列は，$f({B_(np_, 1)})$ を ${B_(nq, 1)}$，${B_(nq, 2)}$ の1次結合で表したときの係数である．$f({B_(np_, 1)}) = s{B_(nq, 1)} + t{B_(nq, 2)}$ とおいて，成分をくらべると' + rs_solve(f1_, q, nq, c1) + dm(f'f({B_(np_, 1)}) = {lc(c1)}'), f'同じように，$f({B_(np_, 2)}) = s{B_(nq, 1)} + t{B_(nq, 2)}$ とおくと' + rs_solve(f2_, q, nq, c2) + dm(f'f({B_(np_, 2)}) = {lc(c2)}'), '係数を縦に並べると' + dm(b_(B)) + f'($W$ は2次元なので，表現行列は，3次ではなく2次の正方行列になる．)']
    w = [(b_(tr(B)), '係数は，横ではなく縦に並べる．'), (b_([B[1], B[0]]), '基底の順序をそろえる．')]
    return mk('部分空間に制限した線形写像の表現行列', '標準', st, two(ft(f1_, f2_), b_(B)), alt(ft(f1_, f2_), b_(B), [(ft(f2_, f1_), '行列にかけるベクトルの順序を確かめよう．')], w), ['(2) 移ったベクトルを，基底の1次結合で表す．'], sol, rng, meta)

def g_rs_map(rng):
    P, n = basis2(rng)
    Q, n2 = basis2(rng)
    if n == n2:
        raise Retry
    p, q = (tr(P), tr(Q))
    B = [[rng.randint(-3, 3) for _ in range(2)] for _ in range(2)]
    if 0 in B[0] + B[1] or B == tr(B) or B[0][0] * B[1][1] == B[0][1] * B[1][0]:
        raise Retry
    M = [[*B[0], rng.randint(-2, 2)], [*B[1], rng.randint(-2, 2)], [0, 0, rng.choice([-1, 1, 1, 2])]]
    A = ints(mmul(mmul(Q, M), inv(P)))
    if mx(A) > 6 or sum((v == 0 for r in A for v in r)) > 3:
        raise Retry
    f1_, f2_ = (vec(A, p[0]), vec(A, p[1]))
    if max(map(abs, f1_ + f2_)) > 9:
        raise Retry
    ft = lambda a, b: f"f({B_('p', 1)}) = {cv(a)},\\ f({B_('p', 2)}) = {cv(b)}"
    b_ = lambda X: f'B = {mt(X)}'
    W = lambda nm, m: f'{nm} = \\left\\{{ (x,\\ y,\\ z)\\ \\middle|\\ {plane(m)} \\right\\}}'
    st = f"行列 $A = {mt(A)}$ で表される $\\mathbb{{R}}^{{3}}$ の線形変換 $f({B_('x')}) = A{B_('x')}$ と，2つの部分空間" + dm(W('W', n) + ',\\qquad ' + W("W'", n2)) + f"を考える．$W$ のどのベクトルも，$f$ によって $W'$ のベクトルに移る．そこで，$f$ で移すベクトルを $W$ のベクトルだけにした線形写像 $g : W \\to W'$，$g({B_('x')}) = f({B_('x')})$ を考える(これを，$f$ の $W$ への制限という)．また，$W$ の基底 ${B_('p', 1)}$，${B_('p', 2)}$ と，$W'$ の基底 ${B_('q', 1)}$，${B_('q', 2)}$ を次のようにとる．" + dm(f"{B_('p', 1)} = {cv(p[0])},\\quad {B_('p', 2)} = {cv(p[1])},\\qquad {B_('q', 1)} = {cv(q[0])},\\quad {B_('q', 2)} = {cv(q[1])}") + f"(1) $f({B_('p', 1)})$，$f({B_('p', 2)})$ を求めよ．" + BR + f"(2) 基底 $\\{{{B_('p', 1)},\\ {B_('p', 2)}\\}}$，$\\{{{B_('q', 1)},\\ {B_('q', 2)}\\}}$ に関する $g$ の表現行列 $B$ を求めよ．"
    return rs_mk(rng, st, A, p[:2], q[:2], 'p', 'q', f1_, f2_, B, ft, b_, n2, {'kind': 'map'})

def g_rs_poly(rng):
    a, c = (nz(rng, -3, 3), rng.choice([-2, -1, 0, 0, 1, 2, 3]))
    xa = ptex([-a, 1], 'x')
    p1, p2 = ([-a, 1, 0], [-a * a, 0, 1])
    if rng.random() < 0.5:
        p2 = [0, -a, 1]
    d = lambda p: [p[1], 2 * p[2]]

    def f(p):
        q = d(p)
        return [-a * q[0] + c * p[0], q[0] - a * q[1] + c * p[1], q[1] + c * p[2]]
    F1, F2 = (f(p1), f(p2))
    B = [[0, 0], [0, 0]]
    for j, v in enumerate((F1, F2)):
        t = v[2]
        s = v[1] - t * p2[1]
        assert v[0] == s * p1[0] + t * p2[0]
        B[0][j], B[1][j] = (s, t)
    if F1 == [0, 0, 0] or B[1][1] == 0:
        raise Retry
    x = lambda p: ptex(p, 'x')
    dfn = f"f(p(x)) = ({xa})p'(x)" + (f" {('+' if c > 0 else '-')} {('' if abs(c) == 1 else abs(c))}p(x)" if c else '')
    ft = lambda u, v: f'f(p_{{1}}(x)) = {x(u)},\\ f(p_{{2}}(x)) = {x(v)}'
    b_ = lambda X: f'B = {mt(X)}'
    st = f'2次以下の実数係数の多項式全体のつくるベクトル空間を $V$ とし，$V$ の線形変換 $f$ を' + dm(dfn) + f'で定める．また，$p({a}) = 0$ となる多項式 $p(x)$ 全体のつくる $V$ の部分空間を $W$ とする．$W$ のどの多項式も，$f$ によって $W$ の多項式に移る．そこで，$f$ で移す多項式を $W$ の多項式だけにした線形変換 $g : W \\to W$，$g(p(x)) = f(p(x))$ を考える(これを，$f$ の $W$ への制限という)．また，$W$ の基底として次の $p_{{1}}(x)$，$p_{{2}}(x)$ をとる．' + dm(f'p_{{1}}(x) = {x(p1)},\\qquad p_{{2}}(x) = {x(p2)}') + '(1) $f(p_{1}(x))$，$f(p_{2}(x))$ を求めよ．' + BR + '(2) 基底 $\\{p_{1}(x),\\ p_{2}(x)\\}$ に関する $g$ の表現行列 $B$ を求めよ．'
    ev_ = lambda p: f'({xa}) \\cdot {par(x(d(p)))}' + (f" {('+' if c > 0 else '-')} {('' if abs(c) == 1 else abs(c))}({x(p)})" if c else '')
    lc = lambda s, t: add(co(s, 'p_{1}(x)') if s else '', co(t, 'p_{2}(x)') if t else '')
    s_, t_ = (B[0][1], B[1][1])
    pr = lambda v: add(co(v[0], 's') if v[0] else '', co(v[1], 't') if v[1] else '')
    sol = [f"(1) $p_{{1}}'(x) = 1$，$p_{{2}}'(x) = {x(d(p2))}$ なので" + dm(f'f(p_{{1}}(x)) = {ev_(p1)} = {x(F1)}') + dm(f'f(p_{{2}}(x)) = {ev_(p2)}') + dm(f'= {x(F2)}') + f'(検算) どちらも，$x = {a}$ を代入すると $0$ になる．', '(2) 表現行列の各列は，$f(p_{1}(x))$，$f(p_{2}(x))$ を $p_{1}(x)$，$p_{2}(x)$ の1次結合で表したときの係数である．まず' + dm(f'f(p_{{1}}(x)) = {lc(B[0][0], B[1][0])}') + f'である．次に，$f(p_{{2}}(x)) = sp_{{1}}(x) + tp_{{2}}(x)$ とおいて，$x^{{2}}$ と $x$ の係数をくらべると' + dm(f't = {F2[2]},\\qquad {pr((1, p2[1]))} = {F2[1]}') + (f'これを解くと，$s = {s_}$，$t = {t_}$ なので' if p2[1] else 'なので') + dm(f'f(p_{{2}}(x)) = {lc(s_, t_)}'), '係数を縦に並べると' + dm(b_(B)) + '($V$ は3次元だが，$W$ は2次元なので，表現行列は2次の正方行列になる．)']
    if s_ == 0:
        raise Retry
    w = [(b_(tr(B)), '係数は，横ではなく縦に並べる．'), (b_([[B[0][0], -s_], B[1]]), '$s$ を求めるときの符号を確かめよう．')]
    G1 = [F1[0], F1[1], F1[2]]
    G2 = [F2[0] + p2[0], F2[1] + p2[1], F2[2] + p2[2]]
    return mk('部分空間に制限した線形写像の表現行列', '標準', st, two(ft(F1, F2), b_(B)), alt(ft(F1, F2), b_(B), [(ft(G1, G2), '$p_{2}(x)$ の微分を確かめよう．')], w), ['(2) 移った多項式を，基底の1次結合で表す．'], sol, rng, {'kind': 'poly', 'a': a, 'c': c})

def mono(i, j):
    return ('' if i == 0 else 'x' if i == 1 else f'x^{{{i}}}') + ('' if j == 0 else 'y' if j == 1 else f'y^{{{j}}}')

def ptx(d):
    ks = sorted(d, key=lambda k: (isinstance(k, str), 0) if isinstance(k, str) else (False, -(k[0] + k[1]), -k[0]))
    ks = [k for k in ks if d[k] and k != (0, 0)] + ([(0, 0)] if d.get((0, 0)) else [])
    t = [f'e^{{{k}}}' if isinstance(k, str) else mono(*k) for k in ks]
    out = [co(d[k], s) if s else str(d[k]) for k, s in zip(ks, t)]
    if out and out[0][0] == '-':
        i = next((i for i, s in enumerate(out) if s[0] != '-'), 0)
        out = [out[i]] + out[:i] + out[i + 1:]
    return add(*out)

def dx(d, w):
    out = {}
    for k, c in d.items():
        if isinstance(k, str):
            if k == 'xy'[w]:
                out[k] = out.get(k, 0) + c
        elif k[w]:
            q = (k[0] - 1, k[1]) if w == 0 else (k[0], k[1] - 1)
            out[q] = out.get(q, 0) + c * k[w]
    return {k: v for k, v in out.items() if v}

def at(d, a, b):
    return sum((c * (1 if isinstance(k, str) else F(a) ** k[0] * F(b) ** k[1]) for k, c in d.items()))

def wp(d):
    t = ptx(d)
    return f'\\left({t}\\right)' if ' + ' in t or ' - ' in t else t

def yp(d, s):
    if set(d) == {(0, 0)}:
        return co(d[0, 0], s)
    return wp(d) + s

def lineq(c, k, v):
    return add(co(c, v), dfr(k) if k else '') + ' = 0'

def g_implicit2(rng):
    return often(g_ip_ext if rng.random() < 0.3 else g_ip_taylor, 3000)(rng)

def ip_diff(d):
    fx, fy = (dx(d, 0), dx(d, 1))
    fxx, fxy, fyy = (dx(fx, 0), dx(fx, 1), dx(fy, 1))
    e1 = add(ptx(fx), yp(fy, "y'")) + ' = 0'
    t2 = [ptx(fxx) if fxx else '']
    if fxy:
        t2.append(yp({k: 2 * v for k, v in fxy.items()}, "y'"))
    if fyy:
        t2.append(yp(fyy, "(y')^{2}"))
    t2.append(yp(fy, "y''"))
    return ((fx, fy, fxx, fxy, fyy), e1, add(*t2) + ' = 0')

def g_ip_taylor(rng):
    if rng.random() < 0.35:
        d = {rng.choice(['y', 'y', 'x']): rng.choice([1, 1, 2])}
        for k in [(1, 0), (0, 1)] + rng.sample([(2, 0), (1, 1), (0, 2)], rng.choice([1, 2])):
            d[k] = nz(rng, -3, 3)
        a = b = 0
        d = {k: v for k, v in d.items() if v}
    else:
        a, b = (rng.choice([0, 1, 1, -1, 2]), rng.choice([1, 1, -1, 2]))
        ks = rng.choice([[(3, 0), (1, 1), (0, 3)], [(2, 0), (1, 1), (0, 3)], [(3, 0), (1, 1), (0, 2)], [(2, 1), (0, 3), (1, 0)], [(1, 2), (2, 0), (0, 1)], [(3, 0), (0, 2), (1, 0)], [(2, 1), (0, 2), (1, 0)]])
        d = {k: nz(rng, -2, 2) if k[0] + k[1] == 2 else rng.choice([-1, 1, 1]) for k in ks}
    R = at(d, a, b)
    (fx, fy, fxx, fxy, fyy), e1, e2 = ip_diff(d)
    A_, C = (at(fx, a, b), at(fy, a, b))
    if not C or not A_ or (not fyy) or (abs(C) > 4) or (not fy) or (abs(R) > 9):
        raise Retry
    y1 = -A_ / C
    k2 = [at(fxx, a, b), 2 * at(fxy, a, b), at(fyy, a, b)]
    K = k2[0] + k2[1] * y1 + k2[2] * y1 ** 2
    y2 = -K / C
    if y1.denominator > 2 or y2.denominator > 4 or (not y2) or (abs(y1) > 5) or (abs(y2) > 12) or (abs(K) > 30):
        raise Retry
    lead = ptx(d)
    if lead[0] == '-':
        raise Retry
    X = 'x' if a == 0 else f"({ptex([-a, 1], 'x')})"
    T = lambda u, v, w: add(str(b) if b else '', co(u, w) if u else '', co(v / 2, (w if len(w) > 1 else 'x') + '^{2}') if v else '')
    f1 = lambda u, v: f"\\varphi'({a}) = {dfr(u)},\\ \\varphi''({a}) = {dfr(v)}"
    f2 = lambda u, v: f'\\varphi(x) \\fallingdotseq {T(u, v, X)}'
    st = f'方程式' + dm(f'{lead} = {int(R)}') + f'で定まる，$x = {a}$ の近くの陰関数を $y = \\varphi(x)$ とする．ただし，$\\varphi({a}) = {b}$ である．' + BR + f"(1) $\\varphi'({a})$，$\\varphi''({a})$ の値を求めよ．" + BR + f'(2) $\\varphi(x)$ の $x = {a}$ のまわりのテイラー展開を，' + (f'$x^{{2}}$' if a == 0 else f'${X}^{{2}}$') + ' の項まで求めよ．'
    sq = lambda v: f'{pn(v)}^{{2}}' if F(v).denominator == 1 else f'\\left({dfr(v)}\\right)^{{2}}'
    pq = lambda v: pn(v) if F(v).denominator == 1 else f'\\left({dfr(v)}\\right)'
    val = add(str(k2[0]) if k2[0] else '', f'{k2[1]} \\cdot {pq(y1)}' if k2[1] else '', f"{('' if k2[2] == 1 else '-' if k2[2] == -1 else str(k2[2]) + ' ' + chr(92) + 'cdot ')}{sq(y1)}" if k2[2] else '', co(C, "y''"))
    how = []
    if any((isinstance(k, tuple) and k[0] and k[1] for k in d)):
        how.append('$xy$ のような積の項は，積の微分公式を使う')
    if any((k == 'y' or (isinstance(k, tuple) and k[1] > 1) for k in d)):
        how.append("$y$ は $x$ の関数なので，$y$ の式の微分には $y'$ をかける")
    s1 = f'(1) $y$ を $x$ の関数とみて，方程式の両辺を $x$ で微分する' + (f"({'．'.join(how)})" if how else '') + '．' + dm(e1 + '\\quad \\cdots \\text{①}')
    pt = f'$x = {a}$，$y = {b}$ を代入すると'
    s2 = pt + dm(lineq(C, A_, "y'")) + 'なので' + dm(f"\\varphi'({a}) = {dfr(y1)}")
    s3 = '次に，①の両辺を，もう一度 $x$ で微分してまとめると' + dm(e2) + f"$x = {a}$，$y = {b}$，$y' = {dfr(y1)}$ を代入すると" + dm(f'{val} = 0') + (dm(lineq(C, K, "y''")) if K else '') + 'よって' + dm(f"\\varphi''({a}) = {dfr(y2)}")
    s4 = '(2) 2次の項までのテイラー展開は' + dm(f"\\varphi(x) \\fallingdotseq \\varphi({a}) + \\varphi'({a}){X} + \\dfrac{{\\varphi''({a})}}{{2}}{X}^{{2}}") + 'である．(1) の値を代入すると' + dm(f2(y1, y2))
    y0 = -(k2[0] + k2[1] * y1) / C if k2[2] else -(k2[0] + k2[1] * y1 / 2) / C
    w1 = [(f1(-y1, y2), "$y'$ について解くときの符号を確かめよう．"), (f1(y1, y0), "$y'$ も $x$ の関数なので，①の微分では $y'$ をふくむ項がいくつも出る．"), (f1(y1, -y2), "$y''$ について解くときの符号を確かめよう．")]
    return mk('陰関数の2階の微分係数とテイラー展開', '標準', st, two(f1(y1, y2), f2(y1, y2)), alt(f1(y1, y2), f2(y1, y2), w1, [(f2(y1, 2 * y2), "2次の項の係数は $\\dfrac{\\varphi''}{2}$ である．")]), ['(1) $y$ を $x$ の関数とみて，両辺を $x$ で2回微分する．'], [s1, s2, s3, s4], rng, {'kind': 'taylor', 'a': a, 'b': b})

def g_ip_ext(rng):
    A, B, C = (rng.choice([1, 1, 2, 3, 4]), nz(rng, -4, 4), rng.choice([1, 1, 2, 3, 5]))
    x0, y0 = (rng.choice([1, 2, 3, 4]), nz(rng, -4, 4))
    if 2 * A * x0 + B * y0:
        raise Retry
    D = A * x0 * x0 + B * x0 * y0 + C * y0 * y0
    fy = B * x0 + 2 * C * y0
    if D <= 0 or D > 60 or fy == 0:
        raise Retry
    d = {(2, 0): A, (1, 1): B, (0, 2): C}
    _, e1, e2 = ip_diff(d)
    y2 = F(-2 * A, fy)
    if y2.denominator > 6:
        raise Retry
    if B * B - 4 * A * C == 0:
        raise Retry
    kd = lambda v: '極大値' if v < 0 else '極小値'
    f1 = lambda x: f'x = \\pm {x}'
    f2 = lambda s, y: f'x = {x0}\\ \\text{{で{kd(s * y2)}}}\\ {y},\\ \\allowbreak {{x = {-x0}\\ \\text{{で{kd(-s * y2)}}}\\ {-y}}}'
    r = F(-2 * A, B)
    st = '方程式' + dm(f'{ptx(d)} = {D}') + 'で定まる陰関数 $y$ の極値を調べる．' + BR + "(1) $y' = 0$ となる $x$ の値をすべて求めよ．" + BR + "(2) (1) で求めた点での $y''$ の符号を調べて，$y$ の極値を求めよ．"
    ln = add(co(2 * A, 'x'), co(B, 'y'))
    sub = A + B * r + C * r * r
    rt = co(r, 'x')
    sq = f'\\left({rt}\\right)^{{2}}'
    s1 = '(1) $y$ を $x$ の関数とみて，方程式の両辺を $x$ で微分すると' + dm(e1 + '\\quad \\cdots \\text{①}') + "$y' = 0$ とすると" + dm(f'{ln} = 0') + 'つまり' + dm(f'y = {rt}') + 'もとの方程式に代入すると' + dm(f"{add(co(A, 'x^{2}'), co(B, 'x') + (f' {chr(92)}cdot ({rt})' if r < 0 else f' {chr(92)}cdot {rt}'), co(C, sq))} = {D}") + dm(f"{co(sub, 'x^{2}')} = {D}") + (dm(f'x^{{2}} = {x0 * x0}') if sub != 1 else '') + 'よって' + dm(f1(x0))
    s2 = '(2) ①の両辺を，もう一度 $x$ で微分してまとめると' + dm(e2) + "$y' = 0$ となる点では" + dm(add(str(2 * A), yp({(1, 0): B, (0, 1): 2 * C}, "y''")) + ' = 0') + f'・$x = {x0}$ のとき，$y = {y0}$ なので' + dm(f'{add(co(fy, chr(121) + chr(39) * 2), str(2 * A))} = 0') + f"$y'' = {dfr(y2)} {('<' if y2 < 0 else '>')} 0$ なので，{kd(y2)} ${y0}$ をとる．"
    s3 = f'・$x = {-x0}$ のとき，$y = {-y0}$ なので' + dm(f'{add(co(-fy, chr(121) + chr(39) * 2), str(2 * A))} = 0') + f"$y'' = {dfr(-y2)} {('>' if y2 < 0 else '<')} 0$ なので，{kd(-y2)} ${-y0}$ をとる．"
    s4 = "(注意) $y' = 0$ となる点で，$y'' < 0$ なら極大，$y'' > 0$ なら極小である．"
    return mk('陰関数の2階の微分係数とテイラー展開', '標準', st, two(f1(x0), f2(1, y0)), alt(f1(x0), f2(1, y0), [(f'x = {x0}', '$x^{2}$ の方程式の解は，正と負の2つある．')], [(f2(-1, y0), "$y'' < 0$ なら極大である．"), (f2(1, -y0), "$y$ の値は，$y' = 0$ から出る $x$ と $y$ の関係式で求める．")]), ['(1) $y$ を $x$ の関数とみて，両辺を $x$ で微分する．'], [s1, s2, s3, s4], rng, {'kind': 'ext'})

def g_powproj(rng):
    k = rng.random()
    return often(g_pw2 if k < 0.45 else g_pw3 if k < 0.75 else g_pwd, 600)(rng)

pl = lambda l, n='n': '' if l == 1 else f'{pn(l)}^{{{n}}}'

def Anf(l1, l2):
    return f'A^{{n}} = {pl(l1)}P + {pl(l2)}Q'

NAT = 'すべての自然数 $n$ について，次の式が成り立つような，$n$ によらない行列 $P$，$Q$ を求めよ．'

def pw_sol(A, l1, l2, num):
    M1, M2 = (minus(A, l2), minus(A, l1))
    d = l1 - l2
    ck = lambda l, X: X if l == 1 else f'{pn(l)}^{{n}}{X}'
    P, Q = ([[F(v, d) for v in r] for r in M1], [[F(-v, d) for v in r] for r in M2])
    a, b = (f'({shE(l2)})', f'({shE(l1)})')
    s = [f'①を書き直すと' + dm(f'A{a} = {co(l1, a)},\\qquad A{b} = {co(l2, b)}') + f'となる．つまり，${a}$ に $A$ を左から1回かけるごとに ${l1}$ 倍，${b}$ に $A$ を左から1回かけるごとに ${l2}$ 倍になる．$n$ 回かけると' + dm(f'A^{{n}}{a} = {ck(l1, a)}') + dm(f'A^{{n}}{b} = {ck(l2, b)}'), f"上の式から下の式をひく．左辺は $A^{{n}}\\left\\{{{a} - {b}\\right\\}} = {co(d, 'A^{n}')}$ なので" + dm(f"{co(d, 'A^{n}')} = {ck(l1, a)} - {ck(l2, b)}") + (f'両辺を ${d}$ でわって，${Anf(l1, l2)}$ とくらべると' if d != 1 else f'${Anf(l1, l2)}$ とくらべると') + dm(f"P = {('' if d == 1 else '-' if d == -1 else f'{chr(92)}dfrac{{1}}{{{d}}}' if d > 0 else f'-{chr(92)}dfrac{{1}}{{{-d}}}')}{(shE(l2) if d == 1 else a)} = {frm(P)}") + dm(f"Q = {('-' if d == 1 else '' if d == -1 else f'-{chr(92)}dfrac{{1}}{{{d}}}' if d > 0 else f'{chr(92)}dfrac{{1}}{{{-d}}}')}{(shE(l1) if d == -1 else b)} = {frm(Q)}"), f"(検算) $n = 1$ のとき ${add(co(l1, 'P'), co(l2, 'Q'))} = A$，また $P + Q = E$ となっている．" + ('$P^{2} = P$，$Q^{2} = Q$，$PQ = O$ も成り立つ．' if num == 2 else '')]
    return (P, Q, s)

def pq_(P, Q):
    return f'P = {frm(P)},\\ Q = {frm(Q)}'

def g_pw2(rng):
    l1, l2 = rng.sample([-3, -2, -1, 1, 2, 3, 4, 5], 2)
    S = ints(unimod(rng, 2)) if rng.random() < 0.6 else [[rng.randint(-2, 3) for _ in range(2)] for _ in range(2)]
    D = S[0][0] * S[1][1] - S[0][1] * S[1][0]
    if not D or l1 < l2 or l1 == -l2:
        raise Retry
    A = mmul(mmul(S, [[l1, 0], [0, l2]]), inv(S))
    if any((F(v).denominator > 1 for r in A for v in r)):
        raise Retry
    A = ints(A)
    if mx(A) > 9 or 0 in A[0] + A[1] or A == tr(A):
        raise Retry
    t, D = (l1 + l2, l1 * l2)
    P, Q, s = pw_sol(A, l1, l2, 2)
    f1 = lambda x, y: f'{L} = {x},\\ {y}'
    ce = add(f'{L}^{{2}}', co(-t, L) if t else '', str(D))
    ca = add('A^{2}', co(-t, 'A') if t else '', co(D, 'E'))
    st = f'行列 $A = {mt(A)}$ について，次の問いに答えよ．' + BR + '(1) $A$ の固有値を求めよ．' + BR + '(2) ' + NAT + dm(Anf(l1, l2))
    sol = ['(1) 固有方程式は' + dm(f"\\begin{{vmatrix}} {add(str(A[0][0]), '-' + L)} & {A[0][1]} \\\\ {A[1][0]} & {add(str(A[1][1]), '-' + L)} \\end{{vmatrix}} = 0") + dm(f'{ce} = 0') + dm(f'{fac(l1)}{fac(l2)} = 0') + 'よって' + dm(f1(l1, l2)), '(2) ケイリー・ハミルトンの定理より' + dm(f'{ca} = O') + '因数分解すると' + dm(f'({shE(l1)})({shE(l2)}) = O\\quad \\cdots \\text{{①}}')] + s
    return pw_mk(st, f1(l1, l2), f1(-l1, -l2), P, Q, sol, rng, 'two')

def pw_mk(st, a1, w1, P, Q, sol, rng, kind):
    neg = lambda M: [[-v for v in r] for r in M]
    return mk('行列のn乗を2つの行列で表す', '標準', st, two(a1, pq_(P, Q)), alt(a1, pq_(P, Q), [(w1, '計算を確かめよう．')], [(pq_(Q, P), '$n = 1$ を代入して，$A$ になるか確かめよう．'), (pq_(neg(P), neg(Q)), '$n = 1$ を代入して，$A$ になるか確かめよう．')]), ['(2) 因数分解した式から，$A$ をかけるたびに何倍になるかを調べる．'], sol, rng, {'kind': kind})

def g_pw3(rng):
    u, v = ([rng.randint(-2, 2) for _ in range(3)], [rng.randint(-2, 2) for _ in range(3)])
    N = sum((a * b for a, b in zip(u, v)))
    if N not in (1, 2, 3, -1, -2, -3) or u.count(0) > 1 or v.count(0) > 1 or (next((x for x in u if x)) < 0):
        raise Retry
    l2 = rng.choice([-2, -1, 1, 1, 2, 3])
    l1 = l2 + N
    if l1 == 0 or l1 == -l2 or abs(l1) > 5:
        raise Retry
    A = [[(l2 if i == j else 0) + u[i] * v[j] for j in range(3)] for i in range(3)]
    if mx(A) > 7 or A == tr(A) or sum((x == 0 for r in A for x in r)) > 3:
        raise Retry
    lo, hi = (l1, l2)
    A2 = ints(mmul(A, A))
    if mx(A2) > 30:
        raise Retry
    s, t = (l1 + l2, -l1 * l2)
    if s == 0:
        raise Retry
    P, Q, so = pw_sol(A, lo, hi, 3)
    f1 = lambda x, y: f's = {x},\\ t = {y}'
    st = f'行列 $A = {mt(A)}$ について，次の問いに答えよ．' + BR + '(1) $A^{2} = sA + tE$ となる定数 $s$，$t$ の値を求めよ．' + BR + '(2) ' + NAT + dm(Anf(lo, hi))
    i, j = next(((i, j) for i in range(3) for j in range(3) if i != j and A[i][j]))
    rhs = add(co(s, 'A'), co(t, 'E'))
    ca = add('A^{2}', co(-s, 'A'), co(-t, 'E'))
    sol = ['(1) $A^{2}$ を計算すると' + dm(f'A^{{2}} = {mt(A)}{mt(A)} = {mt(A2)}') + f'$({i + 1},\\ {j + 1})$ 成分と $(1,\\ 1)$ 成分をくらべると' + dm(f"{co(A[i][j], 's')} = {A2[i][j]}") + dm(f"{add(co(A[0][0], 's') if A[0][0] else '', 't')} = {A2[0][0]}") + 'よって' + dm(f1(s, t)) + f'このとき，ほかの成分も等しくなることが確かめられる．', f'(2) (1) より $A^{{2}} = {rhs}$ なので' + dm(f'{ca} = O') + '因数分解すると' + dm(f'({shE(lo)})({shE(hi)}) = O\\quad \\cdots \\text{{①}}')] + so
    return pw_mk(st, f1(s, t), f1(-s, -t), P, Q, sol, rng, 'three')

def g_pwd(rng):
    l = rng.choice([-3, -2, -1, 2, 3, 4])
    p, q = (rng.randint(-3, 3), rng.randint(-3, 3))
    if not p or not q:
        raise Retry
    k = rng.choice([-1, 1])
    N = [[k * p * q, -k * p * p], [k * q * q, -k * p * q]]
    A = [[(l if i == j else 0) + N[i][j] for j in range(2)] for i in range(2)]
    if mx(A) > 9 or 0 in A[0] + A[1]:
        raise Retry
    E2 = [[1, 0], [0, 1]]
    f1 = lambda x: f'{L} = {x}\\ \\text{{(2重解)}}'
    form = f'A^{{n}} = {pn(l)}^{{n}}P + n \\cdot {pn(l)}^{{n - 1}}Q'
    st = f'行列 $A = {mt(A)}$ について，次の問いに答えよ．' + BR + '(1) $A$ の固有値を求めよ．' + BR + '(2) ' + NAT + dm(form)
    ce = add(f'{L}^{{2}}', co(-2 * l, L), str(l * l))
    sol = ['(1) 固有方程式は' + dm(f"\\begin{{vmatrix}} {add(str(A[0][0]), '-' + L)} & {A[0][1]} \\\\ {A[1][0]} & {add(str(A[1][1]), '-' + L)} \\end{{vmatrix}} = 0") + dm(f'{ce} = 0') + dm(f'{fac(l)}^{{2}} = 0') + 'よって' + dm(f1(l)), '(2) ケイリー・ハミルトンの定理より' + dm(f'({shE(l)})^{{2}} = O') + f'$N = {shE(l)}$ とおくと' + dm(f'N = {mt(N)},\\qquad N^{{2}} = O') + f"で，$A = {add(co(l, 'E'), 'N')}$ である．", f'$E$ と $N$ は積の順序を入れかえられるので，二項定理が使える．$N^{{2}}$ 以降は $O$ なので，はじめの2項だけが残って' + dm(f"A^{{n}} = \\left({add(co(l, 'E'), 'N')}\\right)^{{n}} = {pn(l)}^{{n}}E + n \\cdot {pn(l)}^{{n - 1}}N"), '問題の式とくらべると' + dm(f'P = E = {mt(E2)},\\qquad Q = N = {mt(N)}') + f"(検算) $n = 1$ のとき ${add(co(l, 'P'), 'Q')} = A$ となっている．"]
    return mk('行列のn乗を2つの行列で表す', '標準', st, two(f1(l), pq_(E2, N)), alt(f1(l), pq_(E2, N), [(f1(-l), '固有方程式の因数分解を確かめよう．')], [(pq_(N, E2), '$n = 1$ を代入して，$A$ になるか確かめよう．'), (pq_(E2, A), '$n = 1$ を代入して，$A$ になるか確かめよう．')]), [f'(2) $N = {shE(l)}$ とおくと，$N^{{2}} = O$ である．'], sol, rng, {'kind': 'double'})

VS = [PT('hn_inimage', 'ベクトルが線形写像の像に入る条件', g_inimage, 'ベクトル空間と線形写像'), PT('hn_restrict', '部分空間に制限した線形写像の表現行列', g_restrict, 'ベクトル空間と線形写像')]

PD = [PT('hn_implicit2', '陰関数の2階の微分係数(テイラー展開・極値)', g_implicit2, '偏微分・重積分', 0.48)]

EI = [PT('hn_powproj', '行列のn乗を2つの行列で表す', g_powproj, '固有値と内積', 0.48)]
