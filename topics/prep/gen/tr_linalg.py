# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .dc_diff import plus
from .ex_core import ProblemType, Retry
from .ia_ch1 import nz
from .ia_poly import ftex
from .la_book import mk, prim
from .la_mat import det, inv, mmul, mtex, unimod
from .radicals import sqrt_rad, tx


XYZW = ['x', 'y', 'z', 'w', 'v']

def cv(v):
    return '\\begin{pmatrix} ' + ' \\\\ '.join((ftex(F(c)) for c in v)) + ' \\end{pmatrix}'

def bset(vs):
    return '\\left\\{ ' + ',\\ '.join((cv(v) for v in vs)) + ' \\right\\}'

def rref(M):
    M = [[F(c) for c in r] for r in M]
    rows, cols = (len(M), len(M[0]))
    piv, r = ([], 0)
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = (M[p], M[r])
        M[r] = [a / M[r][c] for a in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return (M, piv)

def null_basis(M):
    R, piv = rref(M)
    n = len(M[0])
    out = []
    for f in range(n):
        if f in piv:
            continue
        v = [F(0)] * n
        v[f] = F(1)
        for i, p in enumerate(piv):
            v[p] = -R[i][f]
        d = 1
        for c in v:
            d = d * c.denominator // math.gcd(d, c.denominator)
        out.append([c * d for c in v])
    return out

def col(M, j):
    return [r[j] for r in M]

def echelon_matrix(rng, m, n, r, piv=None, lo=-3, hi=3):
    piv = piv or sorted(rng.sample(range(n), r))
    E = [[0] * n for _ in range(m)]
    for i, p in enumerate(piv):
        E[i][p] = 1
        for j in range(p + 1, n):
            if j not in piv:
                E[i][j] = rng.randint(lo, hi)
    return (E, piv)

def disguise(rng, E, cap=9):
    U = unimod(rng, len(E))
    A = [[int(c) for c in r] for r in mmul(U, E)]
    if max((abs(c) for r in A for c in r)) > cap:
        raise Retry
    if any((not any(r) for r in A)) or any((not any(col(A, j)) for j in range(len(A[0])))):
        raise Retry
    return A

def lin_comb(cs, names):
    return plus([(c, n) for c, n in zip(cs, names)])

def vec_names(k, letter='a'):
    return [f'\\boldsymbol{{{letter}}}_{{{i + 1}}}' for i in range(k)]

def norm_vec_tex(v):
    n2 = sum((c * c for c in v))
    r = math.isqrt(n2)
    if r * r == n2:
        return (f'\\frac{{1}}{{{r}}}' if r != 1 else '') + cv(v)
    k = max((i for i in range(1, r + 1) if n2 % (i * i) == 0))
    return f"\\frac{{1}}{{{(k if k > 1 else '')}\\sqrt{{{n2 // (k * k)}}}}}" + cv(v)

def sys_rows(A, names):
    rows = [plus([(a, n) for a, n in zip(r, names)]) + ' &= 0' for r in A]
    return '\\left\\{\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}\\right.'

SUB_YES = [lambda rng: ('plane', (lambda a, b: (f"{plus([(a, 'x'), (b, 'y'), (1, 'z')])} = 0", 2))(nz(rng, -3, 3), nz(rng, -3, 3))), lambda rng: ('line', (lambda a, b: (f"x = {plus([(a, 'z')])},\\ y = {plus([(b, 'z')])}", 1))(nz(rng, -3, 3), nz(rng, -3, 3))), lambda rng: ('plane2', (lambda a: (f"x = {plus([(a, 'y')])}", 2))(nz(rng, -3, 3)))]

SUB_NO = [lambda rng: (lambda a, d: (f"{plus([(a, 'x'), (1, 'y'), (1, 'z')])} = {d}", '零ベクトルを含まない'))(nz(rng, -3, 3), nz(rng, -3, 3)), lambda rng: ('xy = 0', '和について閉じていない(例:$(1, 0, 0) + (0, 1, 0)$)'), lambda rng: (lambda a: (f"x = {plus([(a, 'y^{2}')])}", '和・スカラー倍について閉じていない'))(rng.choice([1, 2, -1])), lambda rng: ('x \\geqq 0', 'スカラー倍について閉じていない($-1$ 倍)'), lambda rng: ('x^{2} = y^{2}', '和について閉じていない(例:$(1, 1, 0) + (1, -1, 0)$)'), lambda rng: (lambda a: (f"x + y + z = 0\\ \\text{{または}}\\ x = {plus([(a, 'y')])}", '和について閉じていない'))(nz(rng, 2, 3)), lambda rng: ('x^{2} + y^{2} = z^{2}', '和について閉じていない')]

LAB = ['ア', 'イ', 'ウ', 'エ']

def g_subspace(rng):
    kind, (yes_tex, dim) = rng.choice(SUB_YES)(rng)
    nos = [f(rng) for f in rng.sample(SUB_NO, 3)]
    sets = [(yes_tex, True, dim)] + [(t, False, why) for t, why in nos]
    rng.shuffle(sets)
    idx = next((i for i, s in enumerate(sets) if s[1]))
    lines = ' \\\\ '.join((f'(\\text{{{LAB[i]}}})&\\ \\ \\left\\{{ (x,\\ y,\\ z) \\in \\mathbb{{R}}^{{3}} \\ \\middle|\\ {t} \\right\\}}' for i, (t, *_) in enumerate(sets)))
    st = f'次の $\\mathbb{{R}}^{{3}}$ の部分集合のうち，$\\mathbb{{R}}^{{3}}$ の部分空間であるものを1つ選び，その次元を求めよ．$$ \\begin{{aligned}} {lines} \\end{{aligned}} $$'
    ans = f'(\\text{{{LAB[idx]}}}),\\ \\text{{次元}}\\ {dim}'
    others = [i for i in range(4) if i != idx]
    wr = [f'(\\text{{{LAB[idx]}}}),\\ \\text{{次元}}\\ {(3 - dim if 3 - dim != dim else 3)}', f'(\\text{{{LAB[others[0]]}}}),\\ \\text{{次元}}\\ 2', f'(\\text{{{LAB[others[1]]}}}),\\ \\text{{次元}}\\ {dim}']
    sol = ['部分空間であるための条件:(i) 零ベクトルを含む，(ii) 和について閉じている，(iii) スカラー倍について閉じている．']
    for i, (t, ok, info) in enumerate(sets):
        if ok:
            sol.append(f'({LAB[i]}) は1次の同次方程式で表されるので部分空間．' + ('1つの式で表される平面で次元 $2$．' if dim == 2 else '2つの式で表される原点を通る直線で次元 $1$．'))
        else:
            sol.append(f'({LAB[i]}) は{info}ので部分空間ではない．')
    return mk('部分空間の判定と次元', '標準', st, ans, wr, ['同次1次方程式で表される集合は部分空間．定数項があるもの・2次の式は反例を探す．'], sol, rng, {'sets': [(t, ok) for t, ok, _ in sets], 'dim': dim})

def _ker_matrix(rng):
    m, n, r = rng.choice([(3, 4, 2), (3, 4, 2), (3, 5, 3), (2, 4, 2)])
    piv = [0, 1] if r == 2 else [0, 1, 2]
    if rng.random() < 0.35:
        piv = sorted([0] + rng.sample(range(1, n), r - 1))
    E, piv = echelon_matrix(rng, m, n, r, piv, -2, 2)
    if all((E[i][j] == 0 for i in range(r) for j in range(n) if j not in piv)):
        raise Retry
    return (disguise(rng, E), E, piv)

def g_kernel(rng):
    A, E, piv = _ker_matrix(rng)
    m, n = (len(A), len(A[0]))
    B = null_basis(A)
    k = len(B)
    names = XYZW[:n]
    if rng.random() < 0.5:
        st = f'線形写像 $f : \\mathbb{{R}}^{{{n}}} \\to \\mathbb{{R}}^{{{m}}}$ を $f(\\boldsymbol{{x}}) = A\\boldsymbol{{x}}$，$A = {mtex(A)}$ で定める．$\\mathrm{{Ker}}\\, f$ の基底と次元を求めよ．'
        what = '\\mathrm{Ker}\\, f'
    else:
        st = f'次の同次連立1次方程式の解空間 $W$ の基底と次元を求めよ．$$ {sys_rows(A, names)} $$'
        what = 'W'
    ans = f'\\text{{基底}}\\ {bset(B)},\\ \\text{{次元}}\\ {k}'
    flip = [[-c if j in piv else c for j, c in enumerate(v)] for v in B]
    wr = [f'\\text{{基底}}\\ {bset(flip)},\\ \\text{{次元}}\\ {k}', f'\\text{{基底}}\\ {bset([col(A, p) for p in piv])},\\ \\text{{次元}}\\ {len(piv)}', f'\\text{{基底}}\\ {bset(B[:1])},\\ \\text{{次元}}\\ 1' if k > 1 else f'\\text{{基底}}\\ {bset(B)},\\ \\text{{次元}}\\ {n - 1}']
    free = [names[j] for j in range(n) if j not in piv]
    params = ['s', 't', 'u'][:k]
    sol = [f'係数行列を行基本変形すると ${mtex(E)}$．階数は ${len(piv)}$．', f"${',\\ '.join((f'{a} = {p}' for a, p in zip(free, params)))}$ とおくと，解は ${plus([(1, p + cv(v)) for p, v in zip(params, B)])}$．", f'よって ${what}$ の基底は ${bset(B)}$，次元は ${k} = {n} - {len(piv)}$．(基底のとり方は1通りではない．)']
    return mk('核(解空間)の基底と次元', '標準', st, ans, wr, ['係数行列を行基本変形し，自由に選べる文字を $s,\\ t$ などとおく．次元 = (未知数の個数) − (階数)．'], sol, rng, {'A': A, 'B': B})

def g_image(rng):
    A, E, piv = _ker_matrix(rng)
    m, n = (len(A), len(A[0]))
    r = len(piv)
    B = [col(A, p) for p in piv]
    st = f'線形写像 $f : \\mathbb{{R}}^{{{n}}} \\to \\mathbb{{R}}^{{{m}}}$ を $f(\\boldsymbol{{x}}) = A\\boldsymbol{{x}}$，$A = {mtex(A)}$ で定める．$\\mathrm{{Im}}\\, f$ の基底と次元を求めよ．'
    ans = f'\\text{{基底}}\\ {bset(B)},\\ \\text{{次元}}\\ {r}'
    std = [[int(i == j) for i in range(m)] for j in range(r)]
    K = null_basis(A)
    wr = [f'\\text{{基底}}\\ {bset(std)},\\ \\text{{次元}}\\ {r}' if bset(std) != bset(B) else f'\\text{{基底}}\\ {bset([col(E, j) for j in range(n) if j not in piv][:r])},\\ \\text{{次元}}\\ {r}', f'\\text{{基底}}\\ {bset(K)},\\ \\text{{次元}}\\ {len(K)}', f'\\text{{基底}}\\ {bset([col(A, j) for j in range(min(n, r + 1))])},\\ \\text{{次元}}\\ {r + 1}']
    rels = []
    for j in range(n):
        if j not in piv:
            cs = [E[i][j] for i in range(r)]
            rels.append(f"f(\\boldsymbol{{e}}_{{{j + 1}}}) = {lin_comb(cs, [f'f(\\boldsymbol{{e}}_{{{p + 1}}})' for p in piv])}")
    sol = ['$\\mathrm{Im}\\, f$ は $A$ の列ベクトル $f(\\boldsymbol{e}_1),\\ \\dots,\\ f(\\boldsymbol{e}_n)$ で生成される．', f"行基本変形で列の間の1次関係は変わらない．$A \\to {mtex(E)}$ より ${',\\ '.join(rels)}$．", f'よって基底は ${bset(B)}$，次元は ${r}$(= $\\mathrm{{rank}}\\, A$)．(基底のとり方は1通りではない．)']
    return mk('像の基底と次元', '標準', st, ans, wr, ['$A$ を行基本変形して，ピボットのある列に対応する $A$ の列ベクトルを選ぶ．'], sol, rng, {'A': A, 'B': B})

def g_linrel(rng):
    m, n, r = rng.choice([(3, 5, 3), (3, 4, 2), (3, 5, 2), (4, 5, 3)])
    piv = sorted([0] + rng.sample(range(1, n), r - 1))
    E, piv = echelon_matrix(rng, m, n, r, piv, -2, 2)
    if any((all((E[i][j] == 0 for i in range(r))) for j in range(n) if j not in piv)):
        raise Retry
    if any((sum((1 for i in range(r) if E[i][j])) < 2 for j in range(n) if j not in piv)):
        raise Retry
    A = disguise(rng, E, 6)
    names = vec_names(n)
    vs = ',\\ '.join((f'{nm} = {cv(col(A, j))}' for nm, j in zip(names, range(n))))
    st = f'次のベクトルの中から1次独立なものをできるだけ多く選び，残りのベクトルをその1次結合で表せ．ただし，番号の小さいものから順に選ぶこと．$$ {vs} $$'
    rels, wrels, wrels2 = ([], [], [])
    for j in range(n):
        if j not in piv:
            cs = [E[i][j] for i in range(r)]
            rels.append(f'{names[j]} = {lin_comb(cs, [names[p] for p in piv])}')
            wrels.append(f'{names[j]} = {lin_comb([-c for c in cs], [names[p] for p in piv])}')
            wrels2.append(f'{names[j]} = {lin_comb(cs[::-1], [names[p] for p in piv])}')
    head = ',\\ '.join((names[p] for p in piv)) + '\\ \\text{が1次独立},\\ '
    ans = head + ',\\ '.join(rels)
    other = [j for j in range(n) if j not in piv]
    alt = sorted(piv[:-1] + [other[-1]]) if other else piv
    wr = [head + ',\\ '.join(wrels), head + ',\\ '.join(wrels2) if wrels2 != rels else head + ',\\ '.join(wrels).replace('=', '= -', 1), ',\\ '.join((names[p] for p in alt)) + '\\ \\text{が1次独立},\\ ' + ',\\ '.join(rels)]
    sol = [f"$({' \\ '.join(names)})$ を並べた行列を行基本変形すると ${mtex(E)}$．", '行基本変形で列の間の1次関係は変わらないので，簡約階段行列の列の関係を読みとる．', f'${ans}$．']
    return mk('1次関係', '標準', st, ans, wr, ['ベクトルを列に並べた行列を簡約階段行列にする．ピボットのない列は，ピボットのある列の1次結合．'], sol, rng, {'A': A, 'E': E, 'piv': piv})

def g_span_param(rng):
    n = rng.choice([3, 4])
    mm = rng.choice([1, 1, 2, -1])
    v = rng.choice(['x', 'a', 'k'])
    names = vec_names(n)

    def comp(i, j):
        return v if i == j else str(mm)
    vs = ',\\ '.join((f'{names[j]} = \\begin{{pmatrix}} ' + ' \\\\ '.join((comp(i, j) for i in range(n))) + ' \\end{pmatrix}' for j in range(n)))
    st = f"次のベクトルについて，行列 $A = ({' \\ '.join(names)})$ の行列式を求めよ．また，{','.join((f'${x}$' for x in names))} が生成する部分空間の次元を ${v}$ の値で場合分けして求めよ．$$ {vs} $$"
    s = (n - 1) * mm
    dt = f"\\left({plus([(1, v), (s, '')])}\\right)\\left({plus([(1, v), (-mm, '')])}\\right)^{{{n - 1}}}"
    ans = f'|A| = {dt},\\ {v} \\neq {mm},\\ {-s}\\ \\text{{のとき}}\\ {n},\\ {v} = {-s}\\ \\text{{のとき}}\\ {n - 1},\\ {v} = {mm}\\ \\text{{のとき}}\\ 1'
    dtw = f"\\left({plus([(1, v), (-s, '')])}\\right)\\left({plus([(1, v), (mm, '')])}\\right)^{{{n - 1}}}"
    wr = [f'|A| = {dtw},\\ {v} \\neq {-mm},\\ {s}\\ \\text{{のとき}}\\ {n},\\ {v} = {s}\\ \\text{{のとき}}\\ {n - 1},\\ {v} = {-mm}\\ \\text{{のとき}}\\ 1', f'|A| = {dt},\\ {v} \\neq {mm},\\ {-s}\\ \\text{{のとき}}\\ {n},\\ {v} = {mm}\\ \\text{{のとき}}\\ {n - 1},\\ {v} = {-s}\\ \\text{{のとき}}\\ 1', f'|A| = {dt},\\ {v} \\neq {mm},\\ {-s}\\ \\text{{のとき}}\\ {n},\\ {v} = {-s},\\ {mm}\\ \\text{{のとき}}\\ {n - 1}']
    sol = [f"すべての行を第1行に加えると第1行の成分はすべて ${plus([(1, v), (s, '')])}$．これをくくり出し，第1行の ${mm}$ 倍を他の行から引くと $|A| = {dt}$．", f'${v} \\neq {mm},\\ {-s}$ のとき $|A| \\neq 0$ なので1次独立で次元 ${n}$．', f'${v} = {-s}$ のとき階数は ${n - 1}$(すべてのベクトルの和が $\\boldsymbol{{0}}$)．${v} = {mm}$ のときすべて同じベクトルで次元 $1$．']
    return mk('文字を含むベクトルが生成する部分空間の次元', '標準', st, ans, wr, ['すべての行の和をとると共通因数がくくり出せる．'], sol, rng, {'n': n, 'm': mm})

def g_repmat(rng):
    n, m = rng.choice([(3, 2), (2, 3), (2, 2), (3, 3)])
    V = unimod(rng, n)
    W = unimod(rng, m)
    Fm = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(m)]
    A = [[int(c) for c in r] for r in mmul(mmul(W, Fm), inv(V))]
    if max((abs(c) for r in A for c in r)) > 9 or max((abs(c) for r in V + W for c in r)) > 4 or sum((1 for r in Fm for c in r if c == 0)) > 2:
        raise Retry
    Vb, Wb = ([col(V, j) for j in range(n)], [col(W, j) for j in range(m)])
    st = f'線形写像 $f : \\mathbb{{R}}^{{{n}}} \\to \\mathbb{{R}}^{{{m}}}$，$f(\\boldsymbol{{x}}) = {mtex(A)}\\boldsymbol{{x}}$ の，次の基底に関する表現行列を求めよ．$$ \\mathbb{{R}}^{{{n}}} : {bset(Vb)},\\qquad \\mathbb{{R}}^{{{m}}} : {bset(Wb)} $$'
    ans = mtex(Fm)
    AV = mmul(A, V)
    wr = [mtex(AV) if mtex(AV) != ans else mtex([[-c for c in r] for r in Fm]), mtex(mmul(inv(W), A)) if n == m else mtex([[c + (1 if (i + j) % 2 == 0 else 0) for j, c in enumerate(r)] for i, r in enumerate(Fm)]), mtex([[-c for c in r] for r in Fm]) if mtex(AV) != ans else mtex([[c + 1 for c in r] for r in Fm])]
    sol = [f'表現行列を $F$ とすると $(f(\\boldsymbol{{v}}_1)\\ \\cdots\\ f(\\boldsymbol{{v}}_{n})) = (\\boldsymbol{{w}}_1\\ \\cdots\\ \\boldsymbol{{w}}_{m})F$，すなわち $AV = WF$．', f'$AV = {mtex(AV)}$，$W^{{-1}} = {mtex(inv(W))}$ より $F = W^{{-1}}AV = {ans}$．']
    return mk('基底に関する表現行列', '標準', st, ans, wr, ['$(f(\\boldsymbol{v}_1)\\ \\cdots) = (\\boldsymbol{w}_1\\ \\cdots)F$ が表現行列の定義．'], sol, rng, {'A': A, 'V': V, 'W': W, 'F': Fm})

def ptex(c, v='x'):
    return plus([(c[k], f'{v}^{{{k}}}' if k > 1 else v if k == 1 else '') for k in range(len(c) - 1, -1, -1)])

def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += F(x) * y
    return out

def ppow(a, k):
    out = [F(1)]
    for _ in range(k):
        out = pmul(out, a)
    return out

def pder(a):
    return [F(k) * a[k] for k in range(1, len(a))] or [F(0)]

def padd(*ps):
    n = max((len(p) for p in ps))
    return [sum((F(p[k]) if k < len(p) else F(0) for p in ps)) for k in range(n)]

def pfit(p, n):
    p = list(p) + [F(0)] * n
    if any((c != 0 for c in p[n:])):
        raise Retry
    return p[:n]

def g_repmat_poly(rng):
    deg = rng.choice([2, 2, 3])
    n = deg + 1
    a, b = (nz(rng, -3, 3), nz(rng, -2, 2))
    kind = rng.choice(['shift', 'lin', 'xder', 'der'])
    if kind == 'shift':
        fdef = f"f(p(x)) = p(x {('+' if a > 0 else '-')} {abs(a)})"
        imgs = [pfit(ppow([a, 1], k), n) for k in range(n)]
    elif kind == 'lin':
        fdef = f"f(p(x)) = p({plus([(b, 'x'), (a, '')])})"
        imgs = [pfit(ppow([a, b], k), n) for k in range(n)]
    elif kind == 'xder':
        fdef = f"f(p(x)) = ({plus([(1, 'x'), (a, '')])})p'(x) {('+' if b > 0 else '-')} {(abs(b) if abs(b) != 1 else '')}p(x)"
        imgs = [pfit(padd(pmul([a, 1], pder([0] * k + [1])), [0] * k + [b]), n) for k in range(n)]
    else:
        fdef = f"f(p(x)) = p'(x) {('+' if a > 0 else '-')} {(abs(a) if abs(a) != 1 else '')}p(x)"
        imgs = [pfit(padd(pder([0] * k + [1]), [0] * k + [a]), n) for k in range(n)]
    Mx = [[imgs[j][i] for j in range(n)] for i in range(n)]
    basis = ',\\ '.join(['1', 'x'] + [f'x^{{{k}}}' for k in range(2, n)])
    st = f'{deg} 次以下の実数係数の多項式全体のつくるベクトル空間 $\\mathbb{{R}}[x]_{{{deg}}}$ において，線形変換 $f$ を ${fdef}$ で定める．基底 $\\{{ {basis} \\}}$ に関する $f$ の表現行列を求めよ．'
    ans = mtex(Mx)
    T = [[Mx[j][i] for j in range(n)] for i in range(n)]
    wr = [mtex(T) if mtex(T) != ans else mtex([[-c if i != j else c for j, c in enumerate(r)] for i, r in enumerate(Mx)]), mtex([[c if i <= j else 0 for j, c in enumerate(r)] for i, r in enumerate([[abs(x) for x in rr] for rr in Mx])]) if any((c < 0 for r in Mx for c in r)) else mtex([[c * (2 if i == j else 1) for j, c in enumerate(r)] for i, r in enumerate(Mx)]), mtex([[c + (1 if i == j else 0) for j, c in enumerate(r)] for i, r in enumerate(Mx)])]
    imgs_tex = ',\\ '.join((f'f({b_}) = {ptex(im)}' for b_, im in zip(['1', 'x'] + [f'x^{{{k}}}' for k in range(2, n)], imgs)))
    sol = [f'基底の像を計算すると ${imgs_tex}$．', '像の係数(定数項，$x$ の係数，…)を順に縦に並べたものが表現行列の各列．', f'${ans}$．']
    return mk('多項式の空間での表現行列', '標準', st, ans, wr, ['基底の各元の像を求め，その座標(係数)を列として並べる．'], sol, rng, {'kind': kind, 'a': a, 'b': b, 'deg': deg, 'M': Mx})

def g_repmat_mat(rng):
    while True:
        A = [[rng.randint(-3, 3) for _ in range(2)] for _ in range(2)]
        if A[0][1] != 0 or A[1][0] != 0:
            break
    kind = rng.choice(['comm', 'comm', 'left'])
    Es = [[[1, 0], [0, 0]], [[0, 1], [0, 0]], [[0, 0], [1, 0]], [[0, 0], [0, 1]]]
    cols = []
    for E in Es:
        X = mmul(A, E)
        if kind == 'comm':
            Y = mmul(E, A)
            X = [[X[i][j] - Y[i][j] for j in range(2)] for i in range(2)]
        cols.append([X[0][0], X[0][1], X[1][0], X[1][1]])
    Mx = [[int(cols[j][i]) for j in range(4)] for i in range(4)]
    kd = 4 - len(rref(Mx)[1])
    fdef = 'AX - XA' if kind == 'comm' else 'AX'
    st = f'2次の実正方行列全体のつくるベクトル空間 $M$ において，$A = {mtex(A)}$ とし，線形変換 $f : M \\to M$ を $f(X) = {fdef}$ で定める．基底 $E_1 = \\begin{{pmatrix}} 1 & 0 \\\\ 0 & 0 \\end{{pmatrix}},\\ E_2 = \\begin{{pmatrix}} 0 & 1 \\\\ 0 & 0 \\end{{pmatrix}},\\ E_3 = \\begin{{pmatrix}} 0 & 0 \\\\ 1 & 0 \\end{{pmatrix}},\\ E_4 = \\begin{{pmatrix}} 0 & 0 \\\\ 0 & 1 \\end{{pmatrix}}$ に関する $f$ の表現行列 $F$ と，$\\mathrm{{Ker}}\\, f$ の次元を求めよ．'
    ans = f'F = {mtex(Mx)},\\ \\dim \\mathrm{{Ker}}\\, f = {kd}'
    T = [[Mx[j][i] for j in range(4)] for i in range(4)]
    wr = [f'F = {mtex(T)},\\ \\dim \\mathrm{{Ker}}\\, f = {kd}' if T != Mx else f'F = {mtex([[-c for c in r] for r in Mx])},\\ \\dim \\mathrm{{Ker}}\\, f = {kd}', f'F = {mtex(Mx)},\\ \\dim \\mathrm{{Ker}}\\, f = {4 - kd}' if 4 - kd != kd else f'F = {mtex(Mx)},\\ \\dim \\mathrm{{Ker}}\\, f = {kd + 1}', f'F = {(mtex(T) if T != Mx else mtex([[-c for c in r] for r in Mx]))},\\ \\dim \\mathrm{{Ker}}\\, f = {(4 - kd if 4 - kd != kd else kd + 1)}']
    imgs = ',\\ '.join((f"f(E_{{{j + 1}}}) = {plus([(cols[j][i], f'E_{{{i + 1}}}') for i in range(4)])}" for j in range(4)))
    sol = [f'${imgs}$．係数を列に並べて $F = {mtex(Mx)}$．', f'$F$ の階数は ${4 - kd}$ だから $\\dim \\mathrm{{Ker}}\\, f = 4 - {4 - kd} = {kd}$．' + ('(Ker $f$ は $A$ と交換可能な行列全体で，$E$ と $A$ で生成される．)' if kind == 'comm' and kd == 2 else '')]
    return mk('行列の空間での表現行列と核の次元', '発展', st, ans, wr, ['$f(E_j)$ を $E_1,\\ \\dots,\\ E_4$ の1次結合で表し，係数を列に並べる．'], sol, rng, {'A': A, 'kind': kind, 'M': Mx, 'kd': kd})

def g_basis_rep(rng):
    B = [[rng.randint(-2, 2) for _ in range(3)] for _ in range(3)]
    if sum((1 for r in B for c in r if c == 0)) > 4 or B == [[B[j][i] for j in range(3)] for i in range(3)]:
        raise Retry
    nb = rng.choice([[[1, 1, 1], [0, 1, 1], [0, 0, 1]], [[1, 0, 0], [1, 1, 0], [1, 1, 1]], [[1, 1, 0], [0, 1, 1], [0, 0, 1]]])
    P = nb
    Bn = mmul(mmul(inv(P), B), P)
    if max((abs(c) for r in Bn for c in r)) > 9:
        raise Retry
    a = vec_names(3)
    bdefs = ',\\ '.join((f'\\boldsymbol{{b}}_{{{j + 1}}} = {lin_comb(col(P, j), a)}' for j in range(3)))
    fdefs = ',\\quad '.join((f'f({a[j]}) = {lin_comb(col(B, j), a)}' for j in range(3)))
    st = f"$\\{{ {', '.join(a)} \\}}$ をベクトル空間 $V$ の基底とし，$V$ の線形変換 $f$ が $$ {fdefs} $$ をみたすとする．(1) 基底 $\\{{ {', '.join(a)} \\}}$ に関する $f$ の表現行列 $A$ を求めよ．(2) ${bdefs}$ とするとき，基底 $\\{{ \\boldsymbol{{b}}_1, \\boldsymbol{{b}}_2, \\boldsymbol{{b}}_3 \\}}$ に関する $f$ の表現行列 $B$ を求めよ．"
    T = [[B[j][i] for j in range(3)] for i in range(3)]
    ans = f'A = {mtex(B)},\\ B = {mtex(Bn)}'
    Bw = mmul(mmul(P, B), inv(P))
    wr = [f'A = {mtex(T)},\\ B = {mtex(mmul(mmul(inv(P), T), P))}', f'A = {mtex(B)},\\ B = {mtex(Bw)}' if Bw != Bn else f'A = {mtex(B)},\\ B = {mtex([[-c for c in r] for r in Bn])}', f'A = {mtex(T)},\\ B = {mtex(Bn)}']
    sol = [f'$(f({a[0]})\\ f({a[1]})\\ f({a[2]})) = ({a[0]}\\ {a[1]}\\ {a[2]})A$ だから，$f({a[0]})$ などの係数を列に並べて $A = {mtex(B)}$．', f'$(\\boldsymbol{{b}}_1\\ \\boldsymbol{{b}}_2\\ \\boldsymbol{{b}}_3) = ({a[0]}\\ {a[1]}\\ {a[2]})P$，$P = {mtex(P)}$(基底の取りかえ行列)．', f'$B = P^{{-1}}AP$，$P^{{-1}} = {mtex(inv(P))}$ より $B = {mtex(Bn)}$．']
    return mk('表現行列と基底の取りかえ', '標準', st, ans, wr, ['係数は行ではなく列に並べる．基底を取りかえると $B = P^{-1}AP$．'], sol, rng, {'A': B, 'P': P, 'B': Bn})

def g_change_basis(rng):
    P = unimod(rng, 3)
    D = [[rng.randint(-2, 3) if i <= j else 0 for j in range(3)] for i in range(3)]
    if rng.random() < 0.5:
        D = [[D[i][j] if i == j else 0 for j in range(3)] for i in range(3)]
    A = [[int(c) for c in r] for r in mmul(mmul(P, D), inv(P))]
    if max((abs(c) for r in A for c in r)) > 9 or max((abs(c) for r in P for c in r)) > 3 or len({D[i][i] for i in range(3)}) < 2:
        raise Retry
    Pb = [col(P, j) for j in range(3)]
    st = f'$\\mathbb{{R}}^{{3}}$ の線形変換 $f(\\boldsymbol{{x}}) = {mtex(A)}\\boldsymbol{{x}}$ の，基底 ${bset(Pb)}$ に関する表現行列を求めよ．'
    ans = mtex(D)
    w1 = mmul(mmul(inv(P), A), inv(P))
    wr = [mtex(mmul(mmul(P, A), inv(P))), mtex([[D[j][i] for j in range(3)] for i in range(3)]) if any((D[i][j] for i in range(3) for j in range(3) if i != j)) else mtex(w1), mtex(mmul(A, P))]
    sol = [f'$P = {mtex(P)}$(基底を並べた行列)とすると，求める表現行列は $P^{{-1}}AP$．', f'$AP = {mtex(mmul(A, P))}$，$P^{{-1}} = {mtex(inv(P))}$ より $P^{{-1}}AP = {ans}$．']
    return mk('基底の取りかえと表現行列', '標準', st, ans, wr, ['基底を並べた行列 $P$ を使って $P^{-1}AP$ を計算する．'], sol, rng, {'A': A, 'P': P, 'D': D})

def _conj3(rng, N, capA=9, capP=3):
    P = unimod(rng, 3)
    if max((abs(c) for r in P for c in r)) > capP:
        raise Retry
    A = [[int(c) for c in r] for r in mmul(mmul(P, N), inv(P))]
    if max((abs(c) for r in A for c in r)) > capA or sum((1 for r in A for c in r if c == 0)) > 4:
        raise Retry
    return (A, P)

def g_eigspace(rng):
    lam, mu = rng.sample([-2, -1, 1, 2, 3, 4], 2)
    diag = rng.random() < 0.5
    N = [[lam, 0 if diag else 1, 0], [0, lam, 0], [0, 0, mu]]
    A, P = _conj3(rng, N)
    d1 = 2 if diag else 1
    yn = '\\text{対角化可能}' if diag else '\\text{対角化不可能}'
    no = '\\text{対角化不可能}' if diag else '\\text{対角化可能}'
    st = f'行列 $A = {mtex(A)}$ の固有値と，各固有値に対する固有空間の次元を求めよ．また，$A$ が対角化可能かどうか判定せよ．'
    head = f'\\text{{固有値}}\\ {lam}\\ (\\text{{2重解}}),\\ {mu};\\ \\dim W({lam}) = '
    ans = head + f'{d1},\\ \\dim W({mu}) = 1,\\ {yn}'
    wr = [head + f'{d1},\\ \\dim W({mu}) = 1,\\ {no}', head + f'{3 - d1},\\ \\dim W({mu}) = 1,\\ {no}', f'\\text{{固有値}}\\ {mu}\\ (\\text{{2重解}}),\\ {lam};\\ \\dim W({mu}) = {d1},\\ \\dim W({lam}) = 1,\\ {yn}']
    R1 = rref([[A[i][j] - (lam if i == j else 0) for j in range(3)] for i in range(3)])[0]
    sol = [f'固有多項式は $|A - tE| = -(t - {lam})^{{2}}(t - {mu})$'.replace('- -', '+ ') + '．', f"$A {('-' if lam > 0 else '+')} {(abs(lam) if abs(lam) != 1 else '')}E$ を行基本変形すると ${mtex(R1)}$．階数 ${3 - d1}$ より $\\dim W({lam}) = 3 - {3 - d1} = {d1}$．", '1次独立な固有ベクトルが3つとれるので対角化可能．' if diag else f'固有空間の次元の和が $3$ に足りないので対角化できない．']
    return mk('固有空間の次元と対角化可能性', '標準', st, ans, wr, ['$\\dim W(\\lambda) = 3 - \\mathrm{rank}(A - \\lambda E)$．重解の固有値の固有空間が2次元なら対角化可能．'], sol, rng, {'A': A, 'lam': lam, 'mu': mu, 'diag': diag})

def g_diag_cond(rng):
    lam, mu = rng.sample([-2, -1, 1, 2, 3], 2)
    a0 = rng.randint(-3, 3)
    v = rng.choice(['a', 'k'])
    P = unimod(rng, 3)
    if max((abs(c) for r in P for c in r)) > 2:
        raise Retry
    N0 = [[lam, -a0, 0], [0, lam, 0], [0, 0, mu]]
    E12 = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]
    Pi = inv(P)
    A0 = mmul(mmul(P, N0), Pi)
    A1 = mmul(mmul(P, E12), Pi)
    if max((abs(c) for r in A0 + A1 for c in r)) > 6 or sum((1 for r in A1 for c in r if c)) < 2:
        raise Retry
    ent = [[plus([(A1[i][j], v), (A0[i][j], '')]) for j in range(3)] for i in range(3)]
    Mt = '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join(r) for r in ent)) + ' \\end{pmatrix}'
    st = f'${v}$ を実数とし，$A = {Mt}$ とする．$A$ の固有値を求めよ．また，$A$ が対角化可能となる ${v}$ の値を求めよ．'
    ans = f'\\text{{固有値}}\\ {lam}\\ (\\text{{2重解}}),\\ {mu};\\ {v} = {a0}'
    wr = [f'\\text{{固有値}}\\ {lam}\\ (\\text{{2重解}}),\\ {mu};\\ {v} \\neq {a0}', f'\\text{{固有値}}\\ {lam}\\ (\\text{{2重解}}),\\ {mu};\\ {v} = {(-a0 if a0 else 1)}', f'\\text{{固有値}}\\ {mu}\\ (\\text{{2重解}}),\\ {lam};\\ {v} = {a0}']
    sol = [f'固有多項式を計算すると ${v}$ によらず $-(t - {lam})^{{2}}(t - {mu})$'.replace('- -', '+ ') + f'．固有値は ${lam}$(2重解)と ${mu}$．', f"対角化可能 $\\iff \\dim W({lam}) = 2 \\iff \\mathrm{{rank}}(A {('-' if lam > 0 else '+')} {(abs(lam) if abs(lam) != 1 else '')}E) = 1$．", f"$A {('-' if lam > 0 else '+')} {(abs(lam) if abs(lam) != 1 else '')}E$ の成分は ${v} - {a0}$ の倍数と定数からなり，階数が $1$ になるのは ${v} = {a0}$ のとき．"]
    return mk('対角化可能となる条件', '発展', st, ans, wr, ['重解の固有値 $\\lambda$ について $\\mathrm{rank}(A - \\lambda E) = 1$ となる条件を調べる．'], sol, rng, {'A0': A0, 'A1': A1, 'lam': lam, 'mu': mu, 'a0': a0})

def _efmt(ls):
    return ',\\ '.join((ftex(F(x)) for x in ls))

def g_eig_func(rng):
    ls = sorted(rng.sample([-3, -2, -1, 1, 2, 3, 4], 3))
    c = rng.choice([1, 2, -1, 3])
    k = rng.choice([1, 2, -1, -2])
    kind = rng.choice(['poly', 'inv'])
    if kind == 'poly':
        g = lambda t: t * t - c * t
        gt = plus([(1, 'A^{2}'), (-c, 'A')])
    else:
        g = lambda t: F(1, t) + c
        gt = plus([(1, 'A^{-1}'), (c, 'E')])
    ev = sorted({F(g(t)) for t in ls})
    if len({F(g(t)) for t in ls}) < 3 or any((t + k == 0 for t in ls)):
        raise Retry
    d = 1
    for t in ls:
        d *= t + k
    tr2 = sum((t * t for t in ls))
    st = f'3次正方行列 $A$ の固有値が ${_efmt(ls)}$ であるとき，次を求めよ．(1) ${gt}$ の固有値\u3000(2) $|A + {k}E|$'.replace('+ -', '- ').replace(' 1E', ' E') + '\u3000(3) $\\mathrm{tr}(A^{2})$'
    ans = f'(1)\\ {_efmt(ev)}\\quad (2)\\ {d}\\quad (3)\\ {tr2}'
    wr = [f'(1)\\ {_efmt(ev)}\\quad (2)\\ {-d}\\quad (3)\\ {sum(ls) ** 2}' if sum(ls) ** 2 != tr2 else f'(1)\\ {_efmt(ev)}\\quad (2)\\ {-d}\\quad (3)\\ {tr2 + 2}', f"(1)\\ {_efmt(sorted({F(t * t + c * t) for t in ls}) if kind == 'poly' else sorted({F(t) + c for t in ls}))}\\quad (2)\\ {d}\\quad (3)\\ {tr2}", f'(1)\\ {_efmt(ev)}\\quad (2)\\ {math.prod((t - k for t in ls))}\\quad (3)\\ {tr2}' if math.prod((t - k for t in ls)) != d else f'(1)\\ {_efmt(ev)}\\quad (2)\\ {d + k}\\quad (3)\\ {tr2}']
    sol = [f'$A\\boldsymbol{{x}} = \\lambda\\boldsymbol{{x}}$ なら $({gt})\\boldsymbol{{x}} = g(\\lambda)\\boldsymbol{{x}}$ なので，固有値は $g(\\lambda)$:${_efmt(ev)}$．', f'$A + {k}E$ の固有値は ${_efmt([t + k for t in ls])}$．行列式は固有値の積で ${d}$．'.replace('+ -', '- ').replace(' 1E', ' E'), f'$A^{{2}}$ の固有値は ${_efmt([t * t for t in ls])}$．トレースは固有値の和で ${tr2}$．']
    return mk('固有値の性質(行列の多項式・行列式・トレース)', '標準', st, ans, wr, ['$A$ の固有値が $\\lambda$ なら $A^2,\\ A^{-1},\\ A + kE$ の固有値は $\\lambda^2,\\ 1/\\lambda,\\ \\lambda + k$．$|A|$ は固有値の積，$\\mathrm{tr}\\,A$ は和．'], sol, rng, {'ls': ls, 'c': c, 'k': k, 'kind': kind})

def g_eig_n(rng):
    a = rng.randint(-2, 4)
    b = nz(rng, -2, 2)
    if a == b:
        raise Retry
    st = f'$n$ 次正方行列 $A$ の対角成分がすべて ${a}$，それ以外の成分がすべて ${b}$ であるとき，$A$ の固有値と $|A|$ を求めよ．ただし $n \\geqq 2$ とする．'
    l1 = ftex(F(a - b))
    l2 = plus([(b, 'n'), (a - b, '')])

    def mkans(x, y, e='n - 1'):
        if x == '1':
            return f'{x}\\ (n - 1\\ \\text{{重解}}),\\ {y};\\quad |A| = {y}'
        xb = f'({x})' if x.startswith('-') else x
        return f'{x}\\ (n - 1\\ \\text{{重解}}),\\ {y};\\quad |A| = ({y}){xb}^{{{e}}}'
    ans = mkans(l1, l2)
    wr = [mkans(l1, plus([(b, 'n'), (a, '')])), mkans(ftex(F(a + b)), plus([(-b, 'n'), (a + b, '')])), mkans(l1, l2, 'n')]
    if a - b == 1:
        wr[2] = f'{l1}\\ (n\\ \\text{{重解}});\\quad |A| = 1'
    sol = [f"$A = {plus([(a - b, 'E'), (b, 'J')])}$($J$ は成分がすべて $1$ の行列)．", '$J$ の固有値は $0$($n - 1$ 重解)と $n$(固有ベクトル $(1, 1, \\dots, 1)$)．', f"よって $A$ の固有値は ${l1}$($n - 1$ 重解)と ${plus([(a - b, ''), (b, 'n')])} = {l2}$．", f'$|A|$ は固有値の積．']
    return mk('n 次の行列の固有値', '発展', st, ans, wr, ['すべての行を第1行に加える，または $A = cE + bJ$ と分けて考える．'], sol, rng, {'a': a, 'b': b})

def _orth3(rng):
    while True:
        u1 = [rng.randint(-2, 2) for _ in range(3)]
        if sum((1 for c in u1 if c)) < 2:
            continue
        u2 = [rng.randint(-2, 2) for _ in range(3)]
        d, n2 = (sum((x * y for x, y in zip(u1, u2))), sum((x * x for x in u1)))
        u2 = prim([n2 * y - d * x for x, y in zip(u1, u2)])
        if not any(u2) or max((abs(c) for c in u2)) > 3:
            continue
        u3 = prim([u1[1] * u2[2] - u1[2] * u2[1], u1[2] * u2[0] - u1[0] * u2[2], u1[0] * u2[1] - u1[1] * u2[0]])
        if max((abs(c) for c in u3)) > 4:
            continue
        return (u1, u2, u3)

def g_gram(rng):
    if rng.random() < 0.7:
        u = list(_orth3(rng))
        k, l, m = (nz(rng, -1, 2), rng.randint(-1, 1), nz(rng, -1, 1))
        a = [u[0], [y + k * x for x, y in zip(u[0], u[1])], [z + l * x + m * y for x, y, z in zip(u[0], u[1], u[2])]]
        space = '\\mathbb{R}^{3}'
    else:
        while True:
            u1 = [rng.randint(-1, 2) for _ in range(4)]
            u2 = [rng.randint(-2, 2) for _ in range(4)]
            d, n2 = (sum((x * y for x, y in zip(u1, u2))), sum((x * x for x in u1)))
            if n2 == 0:
                continue
            u2 = prim([n2 * y - d * x for x, y in zip(u1, u2)])
            if any(u2) and max((abs(c) for c in u2)) <= 3 and (sum((1 for c in u1 if c)) >= 2):
                break
        u = [u1, u2]
        k = nz(rng, -1, 2)
        a = [u1, [y + k * x for x, y in zip(u1, u2)]]
        space = '\\mathbb{R}^{4}'
    if max((abs(c) for v in a for c in v)) > 5 or any((sum((1 for c in v if c)) < 2 for v in a)):
        raise Retry
    n = len(a)
    an, bn = (vec_names(n), vec_names(n, 'b'))
    vs = ',\\ '.join((f'{x} = {cv(v)}' for x, v in zip(an, a)))
    st = f'${space}$ のベクトル ${vs}$ をグラム・シュミットの方法で正規直交化せよ．'
    ans = ',\\ '.join((f'{x} = {norm_vec_tex(v)}' for x, v in zip(bn, u)))
    wr = [',\\ '.join((f'{x} = {cv(v)}' for x, v in zip(bn, u))), ',\\ '.join((f'{x} = {norm_vec_tex(v)}' for x, v in zip(bn, a))), ',\\ '.join((f'{x} = {norm_vec_tex(v if i != 1 else [-c for c in v])}' for i, (x, v) in enumerate(zip(bn, [u[0], [y - k * x for x, y in zip(u[0], a[1])]] + u[2:]))))]
    if wr[2] == ans:
        wr[2] = ',\\ '.join((f'{x} = {norm_vec_tex(v if i != 1 else [c + (1 if j == 0 else 0) for j, c in enumerate(v)])}' for i, (x, v) in enumerate(zip(bn, u))))
    sol = [f'$\\boldsymbol{{b}}_1 = \\dfrac{{{an[0]}}}{{|{an[0]}|}} = {norm_vec_tex(u[0])}$．', f'${an[1]} - ({an[1]}, \\boldsymbol{{b}}_1)\\boldsymbol{{b}}_1 = {cv([F(c) for c in u[1]])}$ を正規化して $\\boldsymbol{{b}}_2 = {norm_vec_tex(u[1])}$．']
    if n == 3:
        sol.append(f'${an[2]} - ({an[2]}, \\boldsymbol{{b}}_1)\\boldsymbol{{b}}_1 - ({an[2]}, \\boldsymbol{{b}}_2)\\boldsymbol{{b}}_2 = {cv(u[2])}$ を正規化して $\\boldsymbol{{b}}_3 = {norm_vec_tex(u[2])}$．')
    return mk('グラム・シュミットの正規直交化', '標準', st, ans, wr, ['$\\boldsymbol{a}_2$ から $\\boldsymbol{b}_1$ 方向の成分 $(\\boldsymbol{a}_2, \\boldsymbol{b}_1)\\boldsymbol{b}_1$ を引いてから大きさを $1$ にする．'], sol, rng, {'a': a, 'u': u})

def g_poly_gs(rng):
    lo, hi = rng.choice([(-1, 1), (0, 1), (0, 2), (-2, 2), (0, 3)])

    def ip(p, q):
        r = pmul(p, q)
        return sum((F(c) * (F(hi) ** (k + 1) - F(lo) ** (k + 1)) / (k + 1) for k, c in enumerate(r)))
    q0 = [F(1)]
    q1 = padd([0, 1], [-ip([0, 1], q0) / ip(q0, q0)])
    x2 = [0, 0, 1]
    q2 = padd(x2, [-ip(x2, q0) / ip(q0, q0) * c for c in q0], [-ip(x2, q1) / ip(q1, q1) * c for c in q1])
    out = []
    for q in (q0, q1, q2):
        s = sqrt_rad(1 / ip(q, q))
        out.append((s, q))

    def ftx(s, q):
        body = ptex(q)
        if len([c for c in q if c != 0]) == 1 and body in ('1',):
            return tx(s)
        return f'{tx(s)}\\left({body}\\right)' if len([c for c in q if c != 0]) > 1 else f'{tx(s)}{body}'
    st = f'2次以下の実数係数の多項式全体のつくるベクトル空間 $\\mathbb{{R}}[x]_2$ に内積 $(f, g) = \\displaystyle\\int_{{{lo}}}^{{{hi}}} f(x)g(x)\\,dx$ を定める．基底 $\\{{ 1,\\ x,\\ x^{{2}} \\}}$ をグラム・シュミットの方法で正規直交化せよ．'
    ans = ',\\ '.join((f'e_{{{i}}} = {ftx(s, q)}' for i, (s, q) in enumerate(out)))
    wr = [',\\ '.join((f"e_{{{i}}} = {(ptex(q) if i else '1')}" for i, (s, q) in enumerate(out))), ',\\ '.join((f'e_{{{i}}} = {ftx(s, q)}' for i, (s, q) in enumerate(out[:2]))) + f',\\ e_{{2}} = {ftx(out[2][0], pfit(x2, 3) if out[2][1] != [0, 0, 1] else [1, 0, 1])}', ',\\ '.join((f'e_{{{i}}} = {(ftx(s * s, q) if i else ftx(s, q))}' for i, (s, q) in enumerate(out)))]
    sol = [f'$(1, 1) = {ftex(ip(q0, q0))}$ より $e_0 = {ftx(*out[0])}$．', f'$x - (x, e_0)e_0 = {ptex(q1)}$，$({ptex(q1)}, {ptex(q1)}) = {ftex(ip(q1, q1))}$ より $e_1 = {ftx(*out[1])}$．', f'$x^{{2}} - (x^{{2}}, e_0)e_0 - (x^{{2}}, e_1)e_1 = {ptex(q2)}$，その大きさの2乗は ${ftex(ip(q2, q2))}$ より $e_2 = {ftx(*out[2])}$．']
    return mk('多項式の空間の正規直交化', '発展', st, ans, wr, ['内積は積分で計算する．引いてから大きさで割る手順は数ベクトルのときと同じ．'], sol, rng, {'lo': lo, 'hi': hi})

SYM2 = [(a, b, c) for a in range(-4, 8) for b in range(-4, 5) for c in range(-4, 8) if b != 0]

def _sym2(rng):
    while True:
        a, b, c = rng.choice(SYM2)
        tr, dt = (a + c, a * c - b * b)
        disc = tr * tr - 4 * dt
        s = math.isqrt(disc)
        if s * s == disc and s > 0 and ((tr + s) % 2 == 0):
            l1, l2 = ((tr - s) // 2, (tr + s) // 2)
            return (a, b, c, l1, l2)

def g_qform_max(rng):
    a, b, c, l1, l2 = _sym2(rng)
    Q = plus([(a, 'x^{2}'), (2 * b, 'xy'), (c, 'y^{2}')])

    def vec(l):
        return prim([b, l - a])
    v1, v2 = (vec(l1), vec(l2))
    st = f'$x^{{2}} + y^{{2}} = 1$ のとき，$Q = {Q}$ の最大値と最小値を求めよ．'
    ans = f'\\text{{最大値}}\\ {l2},\\ \\text{{最小値}}\\ {l1}'
    wr = [f'\\text{{最大値}}\\ {max(a, c)},\\ \\text{{最小値}}\\ {min(a, c)}' if (max(a, c), min(a, c)) != (l2, l1) else f'\\text{{最大値}}\\ {l2 + 1},\\ \\text{{最小値}}\\ {l1}', f'\\text{{最大値}}\\ {l2},\\ \\text{{最小値}}\\ {(-l2 if -l2 != l1 else l1 - 1)}', f'\\text{{最大値}}\\ {-l1},\\ \\text{{最小値}}\\ {-l2}' if (-l1, -l2) != (l2, l1) else f'\\text{{最大値}}\\ {l2 + 2},\\ \\text{{最小値}}\\ {l1 - 1}']
    sol = [f'$Q = (x\\ \\ y){mtex([[a, b], [b, c]])}\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}}$．この対称行列の固有値は ${l1},\\ {l2}$．', f"直交行列で $(x, y)$ を $(X, Y)$ に変換すると $Q = {plus([(l1, 'X^{2}'), (l2, 'Y^{2}')])}$，$X^{{2}} + Y^{{2}} = 1$．", f'よって最大値 ${l2}$，最小値 ${l1}$．最大値をとるのは $(x, y)$ が ${cv(v2)}$ 方向の単位ベクトルのとき，最小値をとるのは ${cv(v1)}$ 方向のとき．']
    return mk('2次形式の最大・最小', '標準', st, ans, wr, ['2次形式の行列の固有値が，単位円上での最大値・最小値．'], sol, rng, {'abc': (a, b, c)})

def cvs(vs):
    return '\\begin{pmatrix} ' + ' \\\\ '.join(vs) + ' \\end{pmatrix}'

SIGN = {'pos': '正値', 'neg': '負値', 'ind': '不定', 'semi': '半正値'}

def _definite_mat(rng, n, cls):
    for _ in range(20000):
        A = [[0] * n for _ in range(n)]
        for i in range(n):
            A[i][i] = rng.randint(-5, -1) if cls == 'neg' else rng.randint(-3 if cls == 'ind' else 1, 5)
            for j in range(i + 1, n):
                A[i][j] = A[j][i] = rng.randint(-3, 3)
        if sum((1 for i in range(n) for j in range(i + 1, n) if A[i][j])) < n - 1:
            continue
        D = [int(det([r[:k] for r in A[:k]])) for k in range(1, n + 1)]
        if 0 in D[:-1]:
            continue
        pos = all((d > 0 for d in D))
        neg = all((d * (-1) ** (k + 1) > 0 for k, d in enumerate(D)))
        got = ('semi' if all((d > 0 for d in D[:-1])) else None) if D[-1] == 0 else 'pos' if pos else 'neg' if neg else 'ind'
        if got == cls:
            return (A, D)
    raise Retry

def g_definite(rng):
    n = rng.choice([2, 3, 3])
    cls = rng.choice(['pos', 'neg', 'ind', 'semi'])
    A, D = _definite_mat(rng, n, cls)
    vs = ['x', 'y', 'z'][:n]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    Q = plus([(A[i][i], f'{vs[i]}^{{2}}') for i in range(n)] + [(2 * A[i][j], vs[i] + vs[j]) for i, j in pairs])
    var, zero = ('(' + ',\\ '.join(vs) + ')', '(' + ',\\ '.join('0' * n) + ')')
    st = f'2次形式 $Q$ は，${var} \\ne {zero}$ のときの値の符号によって次のように分類される．\n\n・正値:つねに $Q > 0$\n\n・負値:つねに $Q < 0$\n\n・不定:$Q > 0$ となることも $Q < 0$ となることもある\n\n・半正値:つねに $Q \\geqq 0$ で，${zero}$ 以外にも $Q = 0$ となる点がある\n\n$Q = {Q}$ について，次の問いに答えよ．(1) $Q = {{}}^{{t}}\\boldsymbol{{x}}A\\boldsymbol{{x}}$ となる対称行列 $A$ を求めよ．ただし，$\\boldsymbol{{x}} = {cvs(vs)}$ とする．(2) $Q$ は正値・負値・不定・半正値のどれであるか判定せよ．'
    ans = f'A = {mtex(A)},\\ \\text{{{SIGN[cls]}}}'
    others = [c for c in SIGN if c != cls]
    rng.shuffle(others)
    A2 = [[A[i][j] * (1 if i == j else 2) for j in range(n)] for i in range(n)]
    wr = [f'A = {mtex(A)},\\ \\text{{{SIGN[c]}}}' for c in others[:2]] + [f'A = {mtex(A2)},\\ \\text{{{SIGN[cls]}}}']
    L, dd, W = ([[F(int(i == j)) for j in range(n)] for i in range(n)], [], [[F(c) for c in r] for r in A])
    for k in range(n):
        dd.append(W[k][k])
        for i in range(k + 1, n):
            L[i][k] = W[i][k] / W[k][k] if W[k][k] else F(0)
        W = [[W[i][j] - L[i][k] * dd[k] * L[j][k] if i > k and j > k else W[i][j] for j in range(n)] for i in range(n)]

    def sq(k):
        e = plus([(L[i][k], vs[i]) for i in range(k, n)]).replace('\\frac', '\\dfrac')
        return f'\\left({e}\\right)^{{2}}' if e != vs[k] else e + '^{2}'
    full = plus([(dd[k], sq(k)) for k in range(n) if dd[k]]).replace('\\frac', '\\dfrac')
    names = [f'D_{k + 1}' for k in range(n)]
    minors = ' $$ $$ '.join((f'D_{k + 1} = ' + (str(A[0][0]) if k == 0 else f'\\begin{{vmatrix}} ' + ' \\\\ '.join((' & '.join((str(c) for c in r[:k + 1])) for r in A[:k + 1])) + f' \\end{{vmatrix}} = {D[k]}') for k in range(n)))
    alt = 'D_1 < 0,\\ D_2 > 0' + (',\\ D_3 < 0' if n == 3 else '')
    allp = ',\\ '.join((f'{d} > 0' for d in names))
    concl = {'pos': f'${allp}$ なので，(ア) より**正値**である．', 'neg': f'${alt}$ なので，(イ) より**負値**である．', 'ind': f'$D_{n} \\ne 0$ で，(ア) にも (イ) にもあてはまらないので，(ウ) より**不定**である．', 'semi': f'$D_{n} = 0$ なので，上の判定法だけでは決まらない．次のように平方完成して調べる．'}[cls]
    sol = [f"(1) 対角成分は ${'$，$'.join((v + '^{2}' for v in vs))}$ の係数，それ以外の成分は ${'$，$'.join((vs[i] + vs[j] for i, j in pairs))}$ の係数の半分である(係数を2つの成分に等しく分ける)．よって $A = {mtex(A)}$．", f'(2) 行列の左上の $k$ 行 $k$ 列だけを取り出した行列式 $D_k$ を**首座小行列式**という．対称行列 $A$ の2次形式の符号は，首座小行列式を使って次のように判定できることが知られている．', f'(ア) ${allp}$(すべて正) ならば正値', f'(イ) ${alt}$(負から始まって符号が交互に変わる) ならば負値', f'(ウ) $D_{n} = |A| \\ne 0$ で (ア)，(イ) のどちらでもなければ不定', f'この問題では $$ {minors} $$ ' + concl]
    why = {'pos': f'どの平方の係数も正なので $Q \\geqq 0$ で，$Q = 0$ となるのは ${var} = {zero}$ のときだけ．確かに正値である．', 'neg': f'どの平方の係数も負なので $Q \\leqq 0$ で，$Q = 0$ となるのは ${var} = {zero}$ のときだけ．確かに負値である．', 'ind': '係数が正の平方と負の平方があるので，$Q$ は正の値も負の値もとる．確かに不定である．'}
    sol.append(('(平方完成)' if cls == 'semi' else '(平方完成による確かめ)') + f'$x$ から順に平方完成すると $$ Q = {full} $$ ')
    if cls == 'semi':
        v = [F(0)] * n
        v[n - 1] = F(1)
        for k in range(n - 2, -1, -1):
            v[k] = -sum((L[i][k] * v[i] for i in range(k + 1, n)))
        m = math.lcm(*(c.denominator for c in v))
        nv = prim([int(c * m) for c in v])
        sol.append(f"平方の係数はすべて正なので，つねに $Q \\geqq 0$．また，${var} = ({(',' + chr(92) + ' ').join(map(str, nv))})$ のとき平方の中がすべて $0$ になり $Q = 0$．よって**半正値**である．")
    else:
        sol.append(why[cls])
    return mk('2次形式の符号の判定', '標準', st, ans, wr, ['左上から順に取り出した行列式(首座小行列式)$D_1,\\ D_2,\\ \\dots$ の符号を調べる．平方完成して係数の符号を見てもよい．'], sol, rng, {'A': A, 'cls': cls, 'sq': full})

def g_conic(rng):
    ang = rng.choice([45, 30, 60])
    while True:
        l1, l2 = rng.sample(range(1, 10), 2)
        if ang == 45 and (l1 + l2) % 2 == 0:
            break
        if ang != 45 and (l1 - l2) % 4 == 0:
            break
    if ang == 45:
        a = c = F(l1 + l2, 2)
        b = F(l1 - l2, 2)
        xy = plus([(a, 'x^{2}'), (2 * b, 'xy'), (c, 'y^{2}')])
        bmat = ftex(b)
    else:
        cs = F(3, 4) if ang == 30 else F(1, 4)
        a = l1 * cs + l2 * (1 - cs)
        c = l1 * (1 - cs) + l2 * cs
        bb = F(l1 - l2, 4)
        xy = plus([(a, 'x^{2}'), (2 * bb, '\\sqrt{3}\\,xy'), (c, 'y^{2}')])
        bmat = (ftex(bb) if abs(bb) != 1 else '-' if bb < 0 else '') + '\\sqrt{3}'
    if a.denominator != 1 or c.denominator != 1:
        raise Retry
    k = l1 * l2 * rng.choice([1, 1, 2]) if rng.random() < 0.5 else math.lcm(l1, l2)
    st = f'2次曲線 ${xy} = {k}$ を，原点のまわりの回転によって標準形に直し，どのような曲線か答えよ．'

    def sq(V, d):
        return f'{V}^{{2}}' if d == 1 else f'\\frac{{{V}^{{2}}}}{{{ftex(F(d))}}}'
    std = f"{sq('X', F(k, l1))} + {sq('Y', F(k, l2))} = 1"
    ans = f'{std}\\ (\\text{{楕円を原点のまわりに}}\\ {ang}^{{\\circ}}\\ \\text{{回転したもの}})'
    std2 = f"{sq('X', F(k, l2))} + {sq('Y', F(k, l1))} = 1"
    wr = [f'{std2}\\ (\\text{{楕円を原点のまわりに}}\\ {ang}^{{\\circ}}\\ \\text{{回転したもの}})', f'{std}\\ (\\text{{楕円を原点のまわりに}}\\ {(90 - ang if ang != 45 else 135)}^{{\\circ}}\\ \\text{{回転したもの}})', f"{sq('X', F(k, l1))} - {sq('Y', F(k, l2))} = 1\\ (\\text{{双曲線を原点のまわりに}}\\ {ang}^{{\\circ}}\\ \\text{{回転したもの}})"]
    Mt = f'\\begin{{pmatrix}} {ftex(a)} & {bmat} \\\\ {bmat} & {ftex(c)} \\end{{pmatrix}}'
    sol = [f'2次形式の行列は ${Mt}$．固有値は ${l1},\\ {l2}$．', f"固有値 ${l1}$ の固有ベクトルの向きは $x$ 軸を ${ang}^{{\\circ}}$ 回転した向き．回転 $$ \\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = \\begin{{pmatrix}} \\cos {ang}^{{\\circ}} & -\\sin {ang}^{{\\circ}} \\\\ \\sin {ang}^{{\\circ}} & \\cos {ang}^{{\\circ}} \\end{{pmatrix}}\\begin{{pmatrix}} X \\\\ Y \\end{{pmatrix}} $$ で ${plus([(l1, 'X^{2}'), (l2, 'Y^{2}')])} = {k}$．", f'よって ${std}$ で，楕円を原点のまわりに ${ang}^{{\\circ}}$ 回転した曲線．']
    return mk('2次曲線の標準形(回転)', '発展', st, ans, wr, ['2次の項の行列の固有値・固有ベクトルを求め，固有ベクトルの向きに座標軸を回転させる．'], sol, rng, {'ang': ang, 'l': (l1, l2), 'abc': (a, c), 'k': k})

U = ['ベクトル空間と線形写像(編入対策)', '固有値と内積(編入対策)']

def _s(key, name, gen, unit, level='標準', points=10, height=1 / 3):
    return ProblemType(key, name, level, gen, intro='', points=points, height=height, unit=unit)

VS = [_s('tr_subspace', '部分空間の判定と次元', g_subspace, U[0]), _s('tr_kernel', '核(解空間)の基底と次元', g_kernel, U[0]), _s('tr_image', '像の基底と次元', g_image, U[0]), _s('tr_linrel', '1次関係', g_linrel, U[0]), _s('tr_span_param', '文字を含むベクトルが生成する部分空間の次元', g_span_param, U[0]), _s('tr_repmat', '基底に関する表現行列', g_repmat, U[0]), _s('tr_repmat_poly', '多項式の空間での表現行列', g_repmat_poly, U[0]), _s('tr_repmat_mat', '行列の空間での表現行列と核の次元', g_repmat_mat, U[0], level='発展'), _s('tr_basis_rep', '表現行列と基底の取りかえ', g_basis_rep, U[0]), _s('tr_change_basis', '基底の取りかえと表現行列(行列で与えられた変換)', g_change_basis, U[0])]

EI = [_s('tr_eigspace', '固有空間の次元と対角化可能性', g_eigspace, U[1]), _s('tr_diag_cond', '対角化可能となる条件', g_diag_cond, U[1], level='発展'), _s('tr_eig_func', '固有値の性質(行列の多項式・行列式・トレース)', g_eig_func, U[1]), _s('tr_eig_n', 'n 次の行列の固有値', g_eig_n, U[1], level='発展'), _s('tr_gram', 'グラム・シュミットの正規直交化', g_gram, U[1]), _s('tr_poly_gs', '多項式の空間の正規直交化', g_poly_gs, U[1], level='発展'), _s('tr_qform_max', '2次形式の最大・最小', g_qform_max, U[1]), _s('ev_definite', '2次形式の符号の判定', g_definite, U[1]), _s('tr_conic', '2次曲線の標準形(回転)', g_conic, U[1], level='発展')]
