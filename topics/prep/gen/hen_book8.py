# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import math
import random

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import _ch, char_tex, trm
from .hen_book2 import PT
from .hen_book4 import an, fs
from .hen_book5 import three
from .hen_book7 import jn
from .lib_book import dfr, dm
from .lx_book import amle, cv, fac, lin, mt, prim, rref, shift, tr
from .ml_book import co, often, pn
from .ny_book import BR
from .tr_linalg import null_basis
from .vb_book import add


L = '\\lambda'

def det_(M):
    if len(M) == 1:
        return M[0][0]
    return sum(((-1) ** j * M[0][j] * det_([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)) if M[0][j]))

def mul3(A, B):
    return [[sum((a * b for a, b in zip(r, c))) for c in zip(*B)] for r in A]

def pdp(r, n, ls, m=2):
    while True:
        P = [[r.choice([-m, -1, -1, 0, 0, 1, 1, m]) for _ in range(n)] for _ in range(n)]
        d = det_(P)
        if abs(d) == 1:
            break
    cof = [[(-1) ** (i + j) * det_([q[:i] + q[i + 1:] for k, q in enumerate(P) if k != j]) * d for j in range(n)] for i in range(n)]
    return (mul3([[x * l for x, l in zip(q, ls)] for q in P], cof), tr(P))

def eig_line(A, l, vs='xyz'):
    S = shift(A, l)
    R, _ = rref(S)
    B = [prim(v) for v in null_basis(S)]
    eqs = [lin(prim(r), vs) + ' = 0' for r in R if any(r)]
    return (f'${L} = {l}$ のとき，${amle(F(l))}\\vec{{x}} = \\vec{{0}}$ を整理すると' + dm(jn(eqs)), B)

@functools.lru_cache(None)
def _param_bank():
    r, out, seen = (random.Random(20261229), [], set())
    while len(out) < 400:
        ls = sorted(r.sample([-3, -2, -1, 1, 2, 3, 4, 5, 6], 3))
        A, P = pdp(r, 3, ls)
        if max((abs(x) for q in A for x in q)) > 6 or sum((x == 0 for q in A for x in q)) > 2 or str(A) in seen:
            continue
        seen.add(str(A))
        out.append((A, ls, [prim(v) for v in P]))
    return out

def g_param(rng):
    A, ls, P = rng.choice(_param_bank())
    kind = rng.choice(['vec', 'vec', 'val'])
    k = rng.randrange(3)
    l, v = (ls[k], P[k])
    i, j = (rng.randrange(3), rng.randrange(3))
    t0 = A[i][j]
    if t0 == 0:
        raise Retry
    M = [['t' if (a, b) == (i, j) else A[a][b] for b in range(3)] for a in range(3)]
    mm = lambda X: mt([[x if isinstance(x, str) else dfr(x) for x in q] for q in X])
    rest = [x for x in ls if x != l]
    big = rng.random() < 0.5
    tgt = max(rest) if big else min(rest)
    t, m, d = _ch(A)
    ch = dm(f'|A - {L} E| = {char_tex(t, m, d)} = 0')
    word = '大きい' if big else '小さい'
    if kind == 'vec':
        row = next((a for a in range(3) if a != i and v[a]), None)
        if row is None or v[j] == 0 or max((abs(x) for x in v)) > 3:
            raise Retry
        Av = [add(trm(v[j], 't'), str(sum((A[a][b] * v[b] for b in range(3) if b != j)))) if a == i else str(l * v[a]) for a in range(3)]
        st = '$t$ を実数とする．次の行列 $A$ とベクトル $\\vec{v}$ について，$\\vec{v}$ は $A$ の固有ベクトルである．' + dm(f'A = {mm(M)},\\qquad \\vec{{v}} = {cv(v)}') + '次の問いに答えよ．' + BR + '(1) $t$ の値と，$\\vec{v}$ に対応する $A$ の固有値を求めよ．'
        A1 = f't = {t0},\\ {L} = {l}'
        s1 = ['(1) $\\vec{v}$ に対応する固有値を $k$ とすると，$A\\vec{v} = k\\vec{v}$ である．左辺を計算すると' + dm(f"A\\vec{{v}} = {mt([[x] for x in Av])},\\qquad k\\vec{{v}} = {mt([[co(x, 'k') if x else '0'] for x in v])}"), f'第{row + 1}成分をくらべて' + dm(f"{Av[row]} = {co(v[row], 'k')}") + (f'よって $k = {l}$ である．' if v[row] != 1 else '') + f'第{i + 1}成分をくらべて' + dm(f'{Av[i]} = {l * v[i]}') + f'よって $t = {t0}$ である．']
        hint = '(1) $A\\vec{v} = k\\vec{v}$ の成分をくらべる．固有方程式は使わなくてよい．'
        two_ = '(2) $A$ のほかの固有値をすべて求めよ．'
    else:
        D = lambda x: det_([[(x if (a, b) == (i, j) else A[a][b]) - (l if a == b else 0) for b in range(3)] for a in range(3)])
        c0, c1 = (D(0), D(1) - D(0))
        if c1 == 0:
            raise Retry
        S = [[(('t' if l == 0 else f"t {('-' if l > 0 else '+')} {abs(l)}") if i == j else 't') if (a, b) == (i, j) else A[a][b] - (l if a == b else 0) for b in range(3)] for a in range(3)]
        st = f'$t$ を実数とする．次の行列 $A$ は，${l}$ を固有値にもつ．' + dm(f'A = {mm(M)}') + '次の問いに答えよ．' + BR + '(1) $t$ の値を求めよ．'
        A1 = f't = {t0}'
        s1 = [f"(1) ${l}$ が $A$ の固有値なので，$|A {('-' if l > 0 else '+')} {('' if abs(l) == 1 else abs(l))}E| = 0$ である．左辺を計算すると" + dm(mt([[x if isinstance(x, str) else dfr(x) for x in q] for q in S], 'vmatrix') + f" = {add(trm(c1, 't'), str(c0))}") + dm(f"{add(trm(c1, 't'), str(c0))} = 0") + f'よって $t = {t0}$ である．']
        hint = f'(1) ${l}$ が固有値になる条件は，$|A - {L} E|$ に ${L} = {l}$ を代入した値が $0$ になることである．'
        two_ = f'(2) $A$ の，${l}$ 以外の固有値をすべて求めよ．'
    u = P[ls.index(tgt)]
    st += BR + two_ + BR + f'(3) (2) で求めた固有値のうち，{word}ほうに対応する固有ベクトルを1つ求めよ．'
    e3, B = eig_line(A, tgt)
    sol = s1 + [f'(2) $t = {t0}$ なので，固有方程式は' + ch + f'(1) より ${L} = {l}$ は解の1つなので，${fac(l)}$ でわり切れて' + dm(f"-{''.join((fac(x) for x in [l] + rest))} = 0") + 'よって，ほかの固有値は' + dm(f'{L} = {rest[0]},\\ {rest[1]}'), '(3) ' + e3 + 'よって，固有ベクトルの1つは' + dm(f'\\vec{{x}} = {cv(B[0])}') + '($0$ でない定数倍も固有ベクトルである．)']
    A_ = [A1, f'{L} = {rest[0]},\\ {rest[1]}', cv(B[0])]
    oth = [w for w in P if w != u] + [[u[1], u[0], u[2]], [u[0], u[2], u[1]], [u[0], u[1], -u[2]], [u[0], u[1], u[2] + 1]]
    return mk_('条件から文字を決める固有値の問題', st, A_, [(cv(w), '$A\\vec{x}$ を計算して，$\\vec{x}$ の定数倍になるか確かめよう．') for w in oth if any(w)], [hint, '(2) すでに1つの固有値がわかっているので，固有方程式を因数分解しやすい．'], sol, rng, {'kind': kind, 'l': l, 'big': big})

def mk_(title, st, A, wr, hints, sol, rng, meta):
    from .lx_book import mk
    return mk(title, '標準', st, an(*A), three(A, wr), hints, sol, rng, meta)

@functools.lru_cache(None)
def _diag4_bank():
    r, out, seen = (random.Random(20261230), [], set())
    while len(out) < 160:
        k, m, i, j = r.sample(range(4), 4)
        i, j = sorted((i, j))
        C = [r.randint(-3, 4) for _ in range(4)]
        t, d = (C[0] + C[3], C[0] * C[3] - C[1] * C[2])
        h = t * t - 4 * d
        if not C[1] or not C[2] or h <= 0 or (math.isqrt(h) ** 2 != h):
            continue
        l1, l2 = ((t - math.isqrt(h)) // 2, (t + math.isqrt(h)) // 2)
        mu, nu = r.choice([(x, y) for x, y in ((l1, l1 + 1), (l2, l2 - 1), (l1, l2 + 1), (l1 - 1, l2), (l1 - 1, l1 - 1), (l2 + 1, l2 + 1), (l1 + 1, l1 + 1))])
        ev = sorted([l1, l2, mu, nu])
        ls = sorted(set(ev))
        if len(ls) != 3 or max(map(abs, ls)) > 5:
            continue
        A = [[0] * 4 for _ in range(4)]
        A[i][i], A[i][j], A[j][i], A[j][j], A[k][k], A[m][m] = (*C, mu, nu)
        for x, y in ((i, k), (j, k), (i, m), (j, m)):
            A[x][y] = r.choice([0, 0, 1, -1, 2, -2])
        if not 1 <= sum((A[x][y] != 0 for x, y in ((i, k), (j, k), (i, m), (j, m)))) <= 3:
            continue
        E = {l: [prim(v) for v in null_basis(shift(A, l))] for l in ls}
        db = next((l for l in ls if ev.count(l) == 2))
        if len(E[db]) != 2 or max((abs(x) for v in E.values() for w in v for x in w)) > 3 or str(A) in seen:
            continue
        if any((sum((x != 0 for x in q)) > 2 or max(map(abs, prim(q))) > 3 for l in ls for q in rref(shift(A, l))[0] if any(q))):
            continue
        seen.add(str(A))
        out.append((A, k, m, (i, j), ls, db, E))
    return out

def g_diag4(rng):
    A, k, m, (i, j), ls, db, E = rng.choice(_diag4_bank())
    k, m = sorted((k, m))
    mu, nu = (A[k][k], A[m][m])
    t, d = (A[i][i] + A[j][j], A[i][i] * A[j][j] - A[i][j] * A[j][i])
    st = '次の4次の行列 $A$ について，問いに答えよ．' + dm(f'A = {mt(A)}') + '(1) $A$ の固有値をすべて求めよ．' + BR + '(2) $A$ の各固有値に対する固有空間の基底を1組ずつ求めよ．' + BR + '(3) $P^{-1}AP$ が対角行列となる正則行列 $P$ を1つ求め，$A$ を対角化せよ．'
    A1 = f'{L} = ' + jn((f'{l}' + ('\\ (\\text{2重解})' if l == db else '') for l in ls))
    cols = [v for l in ls for v in E[l]]
    dg = [l for l in ls for _ in E[l]]
    Pm = mt(tr(cols))
    Dm = lambda q: mt([[q[a] if a == b else 0 for b in range(4)] for a in range(4)])
    A2 = jn((f'{L} = {l}\\ \\text{{のとき}}\\ ' + jn((cv(v) for v in E[l])) for l in ls))
    A3 = f'P = {Pm},\\ P^{{-1}}AP = {Dm(dg)}'
    en = lambda a, b: A[a][b] if a != b else f'-{L}' if A[a][a] == 0 else f'{A[a][a]} - {L}'
    sub = lambda ix: mt([[en(a, b) for b in ix] for a in ix], 'vmatrix')
    f1 = lambda v: f'({v} - {L})' if v else f'(-{L})'
    r1, r2 = [q for q in ls if q in _r2(t, d)]
    ix = [a for a in range(4) if a != k]
    sol = [f'(1) $A$ の第{k + 1}行は，$({k + 1},\\ {k + 1})$ 成分のほかがすべて $0$ なので，$|A - {L} E|$ を第{k + 1}行で展開すると' + dm(f'|A - {L} E| = {f1(mu)}{sub(ix)}'), f'この3次の行列式の第{ix.index(m) + 1}行も，対角成分のほかがすべて $0$ なので，この行で展開すると' + dm(f'|A - {L} E| = {f1(mu)}{f1(nu)}{sub((i, j))}'), '2次の行列式の部分は' + dm(f"{sub((i, j))} = {add(L + '^{2}', trm(-t, L), str(d))} = {fac(r1)}{fac(r2)}") + 'なので，固有方程式は' + dm(''.join((fac(l) + ('^{2}' if l == db else '') for l in ls)) + ' = 0') + 'よって' + dm(A1)]
    for n, l in enumerate(ls):
        s, _ = eig_line(A, l, 'xyzw')
        vs = E[l]
        sol.append(('(2) ' if n == 0 else '') + ('$\\vec{x} = {}^{t}(x\\ \\ y\\ \\ z\\ \\ w)$ とおく．' if n == 0 else '') + s + ('文字は4つ，式は2つなので，1次独立な解が2つとれる．固有空間の基底は' if len(vs) == 2 else 'よって，固有空間の基底は') + dm(jn((cv(v) for v in vs))))
    sol.append('(3) (2) の4つの固有ベクトルは1次独立なので，$A$ は対角化できる．固有値の順に並べて $P$ とすると' + dm(f'P = {Pm}') + dm(f'P^{{-1}}AP = {Dm(dg)}') + '(固有ベクトルのとり方や並べ方で，$P$ はほかの形にもなる．)')
    A_ = [A1, A2, A3]
    rot = dg[1:] + dg[:1]
    wr = [(f'P = {Pm},\\ P^{{-1}}AP = {Dm(rot)}', '固有ベクトルと固有値の順序をそろえよう．'), (f'P = {Pm},\\ P^{{-1}}AP = {Dm([-x for x in dg])}', '固有値の符号を確かめよう．'), (f'P = {mt(cols)},\\ P^{{-1}}AP = {Dm(dg)}', '固有ベクトルは，$P$ の列に並べる．'), (f'P = {Pm},\\ P^{{-1}}AP = {Dm(dg[::-1])}', '固有ベクトルと固有値の順序をそろえよう．')]
    return mk_('4次の行列の対角化', st, A_, wr, [f'(1) $0$ の多い第{k + 1}行で展開し，続けてもう1回展開すると，2次の行列式になる．', '(2) 2重解の固有値では，固有空間の次元が $2$ になる．'], sol, rng, {'k': k, 'm': m})

def _r2(t, d):
    q = math.isqrt(t * t - 4 * d)
    return ((t - q) // 2, (t + q) // 2)

R3 = '\\sqrt{3}'

ROT = {F(1, 4): ((1, 1), 2), F(3, 4): ((-1, 1), 2), F(-1, 4): ((1, -1), 2), F(-3, 4): ((-1, -1), 2)}

ROT3 = {F(1, 3): (('1', 0), (R3, 1)), F(2, 3): (('-1', 0), (R3, 1)), F(-1, 3): (('1', 0), (R3, -1)), F(1, 6): ((R3, 1), ('1', 0)), F(5, 6): ((R3, -1), ('1', 0)), F(-1, 6): ((R3, 1), ('-1', 0))}

VAL = {F(0): (F(1), F(0)), F(1, 2): (F(0), F(1)), F(1): (F(-1), F(0)), F(-1, 2): (F(0), F(-1))}

def sq3(c):
    return fs(c, R3)

def norm(t):
    t = F(t) % 2
    return t - 2 if t > 1 else t

def g_rot(rng):
    if rng.random() < 0.55:
        if rng.random() < 0.5:
            th, ((c, s), _) = rng.choice(list(ROT.items()))
            q = rng.choice([1, 1, 2, 3])
            a, b, k2, kt = (str(c * q), str(s * q), 2 * q * q, fs(q, '\\sqrt{2}'))
            nb = str(-s * q)
        else:
            th = rng.choice(list(ROT3))
            k = rng.choice([2, 2, 4])
            ca, sa = (math.cos(float(th) * math.pi), math.sin(float(th) * math.pi))
            tx = lambda v: str(round(v)) if abs(v - round(v)) < 1e-09 else sq3(round(v / math.sqrt(3)))
            a, b, nb, k2, kt = (tx(k * ca), tx(k * sa), tx(-k * sa), k * k, str(k))
        A = mt([[a, nb], [b, a]])
        n = rng.choice([n for n in range(3, 13) if norm(n * th) in VAL])
        if k2 ** n > 3 * 10 ** 7:
            raise Retry
        fin = norm(n * th)
        cn, sn = VAL[fin]
        kn = k2 ** F(n, 2)
        if abs(kn - round(kn)) > 1e-09:
            raise Retry
        kn = round(kn)
        An = mt([[int(cn * kn), int(-sn * kn)], [int(sn * kn), int(cn * kn)]])
        m = rng.choice([2, 3])
        x1, y1, x2, y2 = (rng.randint(-3, 4) for _ in range(4))
        dt = abs(x1 * y2 - x2 * y1)
        if not 5 <= dt <= 16 or (0, 0) in ((x1, y1), (x2, y2)):
            raise Retry
        S0 = F(dt, 2)
        S = S0 * k2 ** m
        Tt = fs(th)
        st = f'行列 $A = {A}$ の表す1次変換を $f$ とする．次の問いに答えよ．' + BR + '(1) $f$ は，原点を中心に角 $\\theta$ だけ回転し，さらに原点からの距離を $k$ 倍する変換である．$k$ と $\\theta$ を求めよ．ただし，$k > 0$，$-\\pi < \\theta \\leqq \\pi$ とする．' + BR + f'(2) $A^{{{n}}}$ を求めよ．' + BR + f'(3) 3点 $\\mathrm{{O}}(0,\\ 0)$，$\\mathrm{{P}}({x1},\\ {y1})$，$\\mathrm{{Q}}({x2},\\ {y2})$ を頂点とする三角形に，$f$ を ${m}$ 回くり返して行う．できる三角形の面積を求めよ．'
        s2 = lambda t: f'\\left({t}\\right)^{{2}}' if 'sqrt' in t or t[0] == '-' else f'{t}^{{2}}'
        R = '\\begin{pmatrix} \\cos\\theta & -\\sin\\theta \\\\ \\sin\\theta & \\cos\\theta \\end{pmatrix}'
        sim = {F(1, 4): '\\dfrac{1}{\\sqrt{2}}', F(1, 3): '\\dfrac{\\sqrt{3}}{2}', F(1, 6): '\\dfrac{1}{2}'}
        base = min((abs(th), 1 - abs(th)))
        sv = sim[base]
        cvv = {F(1, 4): '\\dfrac{1}{\\sqrt{2}}', F(1, 3): '\\dfrac{1}{2}', F(1, 6): '\\dfrac{\\sqrt{3}}{2}'}[base]
        cvv, sv = (('-' if abs(th) > F(1, 2) else '') + cvv, ('-' if th < 0 else '') + sv)
        kst = f'\\left({kt}\\right)^{{{n}}}' if 'sqrt' in kt else f'{kt}^{{{n}}}'
        rem = F(n) * th
        ch = fs(rem) if rem else '0'
        sol = ['(1) $f$ を表す行列は' + dm(f'k{R}') + 'である．$A$ の成分とくらべると' + dm(f'k\\cos\\theta = {a},\\qquad k\\sin\\theta = {b}') + '2つの式を2乗してたすと，$\\cos^{2}\\theta + \\sin^{2}\\theta = 1$ より' + dm(f'k^{{2}} = {s2(a)} + {s2(b)} = {k2}') + f'$k > 0$ なので $k = {kt}$ で' + dm(f'\\cos\\theta = {cvv},\\qquad \\sin\\theta = {sv}') + '$-\\pi < \\theta \\leqq \\pi$ なので' + dm(f'\\theta = {Tt}'), f'(2) $f$ を ${n}$ 回くり返すと，回転の角は ${n}\\theta$，拡大の倍率は $k^{{{n}}}$ になる．' + dm(f'{n}\\theta = {ch},\\qquad k^{{{n}}} = {kst} = {kn}') + (f'${ch}$ の回転は，${(fs(fin) if fin else 0)}$ の回転と同じなので' if rem != fin else 'なので') + dm(f'A^{{{n}}} = {kn}{mt([[int(cn), int(-sn)], [int(sn), int(cn)]])} = {An}'), '(3) もとの三角形の面積は' + dm(f'\\dfrac{{1}}{{2}}\\left|{pn(x1)} \\cdot {pn(y2)} - {pn(x2)} \\cdot {pn(y1)}\\right| = {dfr(S0)}') + f'回転では面積は変わらない．長さが $k$ 倍になると，面積は $k^{{2}} = {k2}$ 倍になる．これを ${m}$ 回くり返すので' + dm(f'{dfr(S0)} \\cdot {k2}^{{{m}}} = {dfr(S)}')]
        A_ = [f'k = {kt},\\ \\theta = {Tt}', An, dfr(S)]
        return mk_('回転と拡大を組み合わせた1次変換', st, A_, [(dfr(x), '長さが $k$ 倍になると，面積は $k^{2}$ 倍になる．') for x in (S0 * k2, S0, 2 * S, S0 * m * k2, S + 1)], ['(1) $k\\cos\\theta$，$k\\sin\\theta$ の値を，$A$ の成分から読みとる．', '(2) 回転の角はたし算，倍率はかけ算になる．'], sol, rng, {'kind': 'rot', 'th': float(th) * math.pi, 'k': math.sqrt(k2), 'tri': (x1, y1, x2, y2), 'm': m})
    p, q = rng.sample([1, 2, 3, 4, 5], 2)
    th = rng.choice([F(1, 4), F(1, 3), F(1, 6)])
    N, wc, ws, wx = {F(1, 4): (2, 1, 1, ''), F(1, 3): (4, 1, 3, R3), F(1, 6): (4, 3, 1, R3)}[th]
    Tt = fs(th)
    ax = [['1', '-1'], ['1', '1']] if N == 2 else [['1', f'-{R3}'], [R3, '1']] if wc == 1 else [[R3, '-1'], ['1', R3]]
    pre = '\\dfrac{1}{\\sqrt{2}}' if N == 2 else '\\dfrac{1}{2}'
    inv = [[ax[0][0], ax[1][0]], [ax[0][1], ax[1][1]]]
    e11, e12, e22 = (F(wc * p + ws * q, N), F(p - q, N), F(ws * p + wc * q, N))
    C = mt([[dfr(e11), fs(e12, wx) if wx else dfr(e12)], [fs(e12, wx) if wx else dfr(e12), dfr(e22)]])
    pw = lambda x: '1' if x == 1 else f'{x}^{{n}}'
    w_ = lambda c, x: str(c) if x == 1 else pw(x) if c == 1 else f'{c} \\cdot {pw(x)}'
    pls = lambda c, d: f'{w_(c, p)} + {w_(d, q)}'
    off = f'{pw(p)} - {pw(q)}'
    Cn = f'\\dfrac{{1}}{{{N}}}' + mt([[pls(wc, ws), f'{wx}({off})' if wx else off], [f'{wx}({off})' if wx else off, pls(ws, wc)]])
    dl = f'\\begin{{pmatrix}} {p} & 0 \\\\ 0 & {q} \\end{{pmatrix}}'
    dn = f'\\begin{{pmatrix}} {pw(p)} & 0 \\\\ 0 & {pw(q)} \\end{{pmatrix}}'
    st = '座標平面で，次の3つの変換を，(ア)，(イ)，(ウ) の順に続けて行う1次変換を $f$ とする．' + BR + f'(ア) 原点を中心に $-{Tt}$ だけ回転する．' + BR + f'(イ) $x$ 軸方向に ${p}$ 倍，$y$ 軸方向に ${q}$ 倍する．' + BR + f'(ウ) 原点を中心に ${Tt}$ だけ回転する．' + BR + '次の問いに答えよ．' + BR + '(1) $f$ を表す行列 $C$ を求めよ．' + BR + '(2) $C^{n}$ を求めよ($n$ は自然数)．' + BR + '(3) 円 $x^{2} + y^{2} = 1$ で囲まれた図形は，$f$ によって，ある図形に移る．その面積を求めよ．'
    st = st.replace('$1$ 倍', '$1$ 倍(そのまま)')
    sol = [f'(1) 角 ${Tt}$ の回転を表す行列を $R$ とすると，(ア) は $R^{{-1}}$，(ウ) は $R$ で表される．' + dm(f'R = {pre}{mt(ax)},\\qquad R^{{-1}} = {pre}{mt(inv)}') + '(イ) を表す行列は' + dm(f'D = {dl}') + 'である．先に行う変換の行列を右に書くので' + dm(f'C = RDR^{{-1}} = \\dfrac{{1}}{{{N}}}{mt(ax)}{dl}{mt(inv)}') + dm(f'= {C}'), '(2) $R^{-1}R = E$ なので，$C^{n}$ では，となりあう $R^{-1}R$ が消えて' + dm('C^{n} = (RDR^{-1})(RDR^{-1})\\cdots(RDR^{-1}) = RD^{n}R^{-1}') + dm(f'= \\dfrac{{1}}{{{N}}}{mt(ax)}{dn}{mt(inv)}') + dm(f'= {Cn}'), f'(3) 回転では面積は変わらない．(イ) で，面積は ${p} \\cdot {q} = {p * q}$ 倍になる．もとの円の面積は $\\pi$ なので，求める面積は' + dm(fs(p * q)), f'(検算) 面積の倍率は $|C|$ の絶対値にも等しい．$|C| = |R||D||R^{{-1}}| = |D| = {p * q}$ である．']
    A_ = [C, Cn, fs(p * q)]
    return mk_('回転と拡大を組み合わせた1次変換', st, A_, [(fs(x), '回転では面積は変わらない．(イ) の倍率を考えよう．') for x in (p + q, (p * q) ** 2, F(p * q, N), p * q + 1, p * q + 2)], ['(1) 先に行う変換を表す行列を，右側に書く．', '(2) $C = RDR^{-1}$ の形のまま，$n$ 乗を考える．'], sol, rng, {'kind': 'str', 'p': p, 'q': q, 'th': float(th) * math.pi})

def f_rot(m):
    g = G(axes=True, W=4.4, H=3.4, wide=True, ticks=False)
    c, s = (math.cos(m['th']), math.sin(m['th']))
    if m['kind'] == 'rot':
        x1, y1, x2, y2 = m['tri']
        T = lambda x, y: (m['k'] * (c * x - s * y), m['k'] * (s * x + c * y))
        P, Q = (T(x1, y1), T(x2, y2))
        g.area((0, 0), P, Q, color='red').line((0, 0), (x1, y1), (x2, y2), (0, 0), color='blue')
        g.cap = 'もとの三角形(線だけ)と，1回移した三角形(ぬった部分)'
        return g.text((x1, y1), 'P', 'above').text((x2, y2), 'Q', 'above')
    p, q = (m['p'], m['q'])
    P = [(c * p * math.cos(t) - s * q * math.sin(t), s * p * math.cos(t) + c * q * math.sin(t)) for t in (2 * math.pi * i / 72 for i in range(72))]
    g.area(*P, color='red').circ((0, 0), 1, color='blue').text((1, 0), '1', 'below right')
    g.cap = '円(線)と，移した図形(ぬった部分)'
    return g

C_ = math.comb

cb = lambda n, r: f'{{}}_{{{n}}}\\mathrm{{C}}_{{{r}}}'

def fr_(a, b):
    return f'\\dfrac{{{a}}}{{{b}}}'

def rd(a, b):
    f = F(a, b)
    return fr_(a, b) + ('' if f.denominator == b else f' = {dfr(f)}')

def g_balls(rng):
    kind = rng.choice(['two', 'kinds', 'row'])
    note = 'ただし，答えが分数になるときは，既約分数で答えよ．'
    if kind == 'two':
        a, b = (rng.randint(3, 6), rng.randint(3, 6))
        n = a + b
        if (a, b) in ((3, 5), (5, 3)) or n > 10:
            raise Retry
        sq = rng.choice(['赤白赤', '白赤白', '赤赤白', '白白赤'])
        j = rng.choice([1, 2])
        q = [F(a * b, C_(n, 2)), F(C_(a, 3) + C_(b, 3), C_(n, 3))]
        x = {'赤': a, '白': b}
        cur, prod, tot = (dict(x), [], n)
        for ch in sq:
            prod.append((cur[ch], tot))
            cur[ch] -= 1
            tot -= 1
        q.append(math.prod((F(*z) for z in prod), start=F(1)))
        pr = F(a, n)
        q.append(1 - (1 - pr) ** 3 if j == 1 else 3 * pr ** 2 * (1 - pr))
        ev4 = '少なくとも1回は赤玉が出る' if j == 1 else 'ちょうど2回赤玉が出る'
        st = f'赤玉 ${a}$ 個と白玉 ${b}$ 個が入っている袋がある．次の確率を求めよ．' + note + BR + '(1) 同時に2個の玉を取り出すとき，2個の色が異なる確率' + BR + '(2) 同時に3個の玉を取り出すとき，3個とも同じ色である確率' + BR + f'(3) 1個ずつ順に，もとに戻さないで3個の玉を取り出すとき，{sq[0]}，{sq[1]}，{sq[2]}の順に出る確率' + BR + f'(4) 玉を1個取り出して色を確認し，もとに戻すことを3回くり返すとき，{ev4}確率'
        sol = [f'(1) 2個の取り出し方は ${cb(n, 2)} = {C_(n, 2)}$ 通りある．赤玉と白玉を1個ずつ取り出すのは ${a} \\cdot {b} = {a * b}$ 通りなので' + dm(rd(a * b, C_(n, 2))), f'(2) 3個の取り出し方は ${cb(n, 3)} = {C_(n, 3)}$ 通りある．3個とも赤玉のとき ${cb(a, 3)} = {C_(a, 3)}$ 通り，3個とも白玉のとき ${cb(b, 3)} = {C_(b, 3)}$ 通りで，これらは同時に起こらないので' + dm(fr_(f'{C_(a, 3)} + {C_(b, 3)}', C_(n, 3)) + ' = ' + rd(C_(a, 3) + C_(b, 3), C_(n, 3))), '(3) もとに戻さないので，取り出すごとに，袋の中の玉の数が変わる．確率の乗法定理より' + dm(' \\cdot '.join((fr_(*z) for z in prod)) + f' = {dfr(q[2])}')]
        pt = dfr(pr)
        if j == 1:
            sol.append(f'(4) もとに戻すので，1回ごとの試行は独立で，赤玉が出る確率はいつも ${pt}$ である．余事象は「3回とも白玉が出る」なので' + dm(f'1 - \\left({dfr(1 - pr)}\\right)^{{3}} = {dfr(q[3])}'))
        else:
            sol.append(f'(4) もとに戻すので，1回ごとの試行は独立で，赤玉が出る確率はいつも ${pt}$ である．反復試行の確率より' + dm(f'{cb(3, 2)}\\left({pt}\\right)^{{2}} \\cdot {dfr(1 - pr)} = {dfr(q[3])}'))
        h = ['(2) 3個とも赤玉のときと，3個とも白玉のときに分ける．', '(3)，(4) もとに戻すか戻さないかで，確率の求め方が変わる．']
        wr = [((1 - pr) ** 3 if j == 1 else pr ** 2 * (1 - pr), '余事象や，出る順序の場合の数を確かめよう．'), (1 - pr ** 3, '余事象を確かめよう．'), (pr ** 3, '条件に合う場合をすべて考えたか確かめよう．'), (3 * pr * (1 - pr) ** 2, '赤玉と白玉を取りちがえていないか確かめよう．')]
        meta = {'kind': kind, 'a': a, 'b': b, 'sq': sq, 'j': j}
    elif kind == 'kinds':
        a, b, c = rng.choice([(1, 2, 3), (1, 1, 2), (1, 2, 2), (1, 1, 3), (2, 3, 5), (1, 3, 4), (2, 3, 3), (1, 4, 5), (1, 1, 4)])
        T = [a, b, c]
        rng.shuffle(T)
        a, b, c = T
        n = a + b + c
        p1, p3 = (F(a ** 3 + b ** 3 + c ** 3, n ** 3), F(6 * a * b * c, n ** 3))
        p2 = 1 - p1 - p3
        q = [p1, p3, p2, p1 + 2 * p2 + 3 * p3]
        st = f'赤玉 ${a}$ 個，青玉 ${b}$ 個，白玉 ${c}$ 個が入っている袋がある．この袋から玉を1個取り出し，色を確認してもとに戻すことを3回くり返す．出た玉の色の種類の数を $X$ とする．次の問いに答えよ．' + note + BR + '(1) $X = 1$ となる確率を求めよ．' + BR + '(2) $X = 3$ となる確率を求めよ．' + BR + '(3) $X = 2$ となる確率を求めよ．' + BR + '(4) $X$ の期待値を求めよ．'
        ps = [dfr(F(v, n)) for v in (a, b, c)]
        sol = [f'もとに戻すので，1回ごとの試行は独立である．1回の試行で赤玉，青玉，白玉が出る確率は，順に ${ps[0]}$，${ps[1]}$，${ps[2]}$ である．', '(1) $X = 1$ となるのは，3回とも同じ色が出るときなので' + dm(' + '.join((f'\\left({v}\\right)^{{3}}' for v in ps)) + f' = {dfr(p1)}'), '(2) $X = 3$ となるのは，3つの色が1回ずつ出るときである．色の出る順序は $3! = 6$ 通りあり，どの順序の確率も等しいので' + dm(f'6 \\cdot {ps[0]} \\cdot {ps[1]} \\cdot {ps[2]} = {dfr(p3)}'), '(3) $X$ の値は $1$，$2$，$3$ のどれかなので，(1)，(2) を全体からひいて' + dm(f'1 - {dfr(p1)} - {dfr(p3)} = {dfr(p2)}'), '(4) 期待値の定義より' + dm(f'E(X) = 1 \\cdot {dfr(p1)} + 2 \\cdot {dfr(p2)} + 3 \\cdot {dfr(p3)} = {dfr(q[3])}')]
        h = ['(2) 色の出る順序の数を忘れない．', '(3) 直接数えるより，全体からひくほうが簡単である．']
        wr = [(F(2), '$X$ の値と確率をかけて，たそう．'), (q[3] + p1, '$X = 1$ の確率を確かめよう．'), (p1 + 2 * p2, '$X = 3$ の場合を忘れていないか確かめよう．'), (q[3] + 1, '$X$ の値と確率をかけて，たそう．')]
        meta = {'kind': kind, 'abc': (a, b, c)}
    else:
        a, b = rng.choice([(2, 3), (2, 4), (3, 3), (3, 4), (2, 5), (3, 6), (4, 4), (4, 5), (2, 6), (4, 6)])
        n = a + b
        al = C_(n, a)
        q = [F(C_(a, 2) + C_(b, 2), C_(n, 2)), F(b + 1, al), F(C_(b + 1, a), al), F(C_(b, a), C_(n - 1, a))]
        st = f'赤玉 ${a}$ 個と白玉 ${b}$ 個が入っている袋がある．次の確率を求めよ．' + note + BR + '(1) 同時に2個の玉を取り出すとき，2個が同じ色である確率' + BR + f'(2) 1個ずつすべての玉を取り出し，左から順に一列に並べるとき，赤玉 ${a}$ 個がすべてつづいて並ぶ確率' + BR + '(3) (2) と同じように一列に並べるとき，どの赤玉もとなり合わない確率' + BR + '(4) 1個ずつすべての玉を取り出し，順に円形に並べるとき，どの赤玉もとなり合わない確率'
        sol = [f'(1) 2個の取り出し方は ${cb(n, 2)} = {C_(n, 2)}$ 通りある．2個とも赤玉のとき ${cb(a, 2)} = {C_(a, 2)}$ 通り，2個とも白玉のとき ${cb(b, 2)} = {C_(b, 2)}$ 通りなので' + dm(fr_(f'{C_(a, 2)} + {C_(b, 2)}', C_(n, 2)) + ' = ' + rd(C_(a, 2) + C_(b, 2), C_(n, 2))), f'(2) 並べる場所 ${n}$ か所のうち，赤玉の入る ${a}$ か所の選び方は ${cb(n, a)} = {al}$ 通りあり，どれも同じ確率で起こる．赤玉がすべてつづくのは，赤玉のかたまりを1つのものとみて，左はしの位置を考えると ${n} - {a} + 1 = {b + 1}$ 通りなので' + dm(rd(b + 1, al)), f'(3) 白玉 ${b}$ 個を先に並べると，その間と両はしに，赤玉の入るすき間が ${b + 1}$ か所できる．ここから ${a}$ か所を選んで赤玉を1個ずつ入れると，赤玉はとなり合わない．その選び方は ${cb(b + 1, a)} = {C_(b + 1, a)}$ 通りなので' + dm(rd(C_(b + 1, a), al)), f'(4) 1つの白玉に注目して，その場所を基準に，残りの ${n - 1}$ か所を順に見る．赤玉の入る ${a}$ か所の選び方は ${cb(n - 1, a)} = {C_(n - 1, a)}$ 通りある．円形に並んだ白玉 ${b}$ 個の間には，すき間が ${b}$ か所できるので，赤玉がとなり合わない選び方は ${cb(b, a)} = {C_(b, a)}$ 通りである．よって' + dm(rd(C_(b, a), C_(n - 1, a)))]
        h = ['(2) 赤玉の入る場所の選び方を数える．', '(3)，(4) 白玉を先に並べて，その間に赤玉を入れる．円形では，両はしがない．']
        wr = [(q[2], '円形では，両はしがつながっている．'), (F(C_(b, a), al), '全体の場合の数も，基準の白玉を除いて数えよう．'), (1 - q[3], '求めるのは，となり合わない確率である．'), (q[3] / 2, 'すき間の数を確かめよう．'), (q[1], 'すき間の数を確かめよう．')]
        meta = {'kind': kind, 'a': a, 'b': b}
    if any((v in (0, 1) for v in q[:3])) or q[3].denominator > 1200:
        raise Retry
    A = [dfr(v) for v in q]
    return mk_('玉を取り出す確率', st, A, [(dfr(v), w) for v, w in wr], h, sol, rng, meta)

_e, _p, _v = ('固有値と内積', '確率と統計', 'ベクトル空間と線形写像')

EI = [PT('cu_param', '固有値・固有ベクトルの条件から文字を決める', often(g_param, 80), _e), PT('cu_diag4', '4次の行列の対角化', g_diag4, _e, 0.7)]

VS = with_answer_fig([PT('cu_rot', '回転と拡大を組み合わせた1次変換', often(g_rot, 80), _v)], {'cu_rot': f_rot})

PS = [PT('cu_balls', '玉を取り出す確率(同時・順に・もとに戻す・並べる)', often(g_balls, 60), _p)]
