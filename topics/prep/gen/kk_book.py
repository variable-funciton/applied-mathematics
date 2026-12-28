# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .ex_core import ProblemType, Retry
from .la_book import mk
from .lib_book import dfr, dm
from .ml_book import alt, co, mat, often, two
from .vb_book import add


BR = '  \n'

def g_lim2(rng):
    kind = rng.choice(['xy', 'quad', 'aniso', 'cub', 'cub', 'x2y', 'x2y2', 'para'])
    p = rng.choice([1, 2, 3, 4, 5])
    q = rng.choice([v for v in range(-4, 6) if v not in (0, p)])
    sq = 'x^{2} + y^{2}'
    m1 = '1 + m^{2}'
    fr = lambda n, d: f'\\dfrac{{{n}}}{{{d}}}'
    pol = '$x = r\\cos \\theta$，$y = r\\sin \\theta$ とおくと，$(x,\\ y) \\to (0,\\ 0)$ のとき $r \\to 0$ である．'
    yes = lambda v: f'\\text{{存在して，値は}}\\ {v}'
    CS, SN = ('\\cos^{%d} \\theta', '\\sin^{%d} \\theta')
    if kind == 'xy':
        N, D, al = (co(p, 'xy'), sq, fr(co(p, 'm'), m1))
        red = fr(co(p, 'x \\cdot mx'), 'x^{2} + m^{2}x^{2}')
        why = f'$m = 0$ のとき $0$，$m = 1$ のとき ${dfr(F(p, 2))}$'
    elif kind == 'quad':
        N, D, al = (add(co(p, 'x^{2}'), co(q, 'y^{2}')), sq, fr(add(str(p), co(q, 'm^{2}')), m1))
        red = fr(add(co(p, 'x^{2}'), co(q, 'm^{2}x^{2}')), 'x^{2} + m^{2}x^{2}')
        why = f'$m = 0$ のとき ${p}$，$m = 1$ のとき ${dfr(F(p + q, 2))}$'
    elif kind == 'aniso':
        a, b = (rng.randint(1, 4), rng.randint(2, 5))
        if a == b or math.gcd(a, b) > 1:
            raise Retry
        N, D = (co(p, 'xy'), add(co(a, 'x^{2}'), co(b, 'y^{2}')))
        al = fr(co(p, 'm'), add(str(a), co(b, 'm^{2}')))
        red = fr(co(p, 'x \\cdot mx'), add(co(a, 'x^{2}'), co(b, 'm^{2}x^{2}')))
        why = f'$m = 0$ のとき $0$，$m = 1$ のとき ${dfr(F(p, a + b))}$'
    elif kind == 'cub':
        N, D, al = (add(co(p, 'x^{3}'), co(q, 'y^{3}')), sq, '0')
        red = fr(add(co(p, 'x^{3}'), co(q, 'm^{3}x^{3}')), 'x^{2} + m^{2}x^{2}')
        rr = fr('x(' + add(str(p), co(q, 'm^{3}')) + ')', m1)
        pr, bd = (f'r\\left({add(co(p, CS % 3), co(q, SN % 3))}\\right)', p + abs(q))
    elif kind == 'x2y':
        N, D, al = (co(p, 'x^{2}y'), sq, '0')
        red, rr = (fr(co(p, 'x^{2} \\cdot mx'), 'x^{2} + m^{2}x^{2}'), fr(co(p, 'mx'), m1))
        pr, bd = (f"{co(p, 'r')}{CS % 2} \\sin \\theta", p)
    elif kind == 'x2y2':
        N, D, al = (co(p, 'x^{2}y^{2}'), sq, '0')
        red, rr = (fr(co(p, 'x^{2} \\cdot m^{2}x^{2}'), 'x^{2} + m^{2}x^{2}'), fr(co(p, 'm^{2}x^{2}'), m1))
        pr, bd = (f"{co(p, 'r^{2}')}{CS % 2} {SN % 2}", p)
    else:
        N, D, al = (co(p, 'x^{2}y'), 'x^{4} + y^{2}', '0')
        red, rr = (fr(co(p, 'x^{2} \\cdot mx'), 'x^{4} + m^{2}x^{2}'), fr(co(p, 'mx'), 'x^{2} + m^{2}'))
    f = fr(N, D)
    ex = kind in ('cub', 'x2y', 'x2y2')
    A = al
    B = yes('0') if ex else '\\text{存在しない}'
    st = '関数 $f(x,\\ y)$ を次のように定める．' + dm(f'f(x,\\ y) = {f}') + '(1) 点 $(x,\\ y)$ が直線 $y = mx$($m \\ne 0$)に沿って原点に近づくときの，$f(x,\\ y)$ の極限値を求めよ．' + BR + '(2) 極限 $\\displaystyle\\lim_{(x,\\,y) \\to (0,\\,0)} f(x,\\ y)$ は存在するか．存在するときは，その値を求めよ．'
    if kind in ('xy', 'quad', 'aniso'):
        sol = ['(1) $y = mx$ を代入すると' + dm(f'f(x,\\ mx) = {red} = {al}') + 'これは $x$ によらないので，$x \\to 0$ としたときの極限値も' + dm(al) + 'である．', f'(2) (1) の値は $m$ によって変わる．例えば，{why} である($m = 0$ は $x$ 軸に沿う場合)．近づき方によって違う値に近づくので，極限は存在しない．']
    else:
        s1 = '(1) $y = mx$ を代入すると' + dm(f'f(x,\\ mx) = {red}') + dm(f'= {rr}') + '$x \\to 0$ のとき，これは $0$ に近づく．よって，極限値は $0$ である．'
        if ex:
            sol = [s1, '(2) ' + pol + dm(f'f(x,\\ y) = {pr}') + '$|\\cos \\theta| \\leqq 1$，$|\\sin \\theta| \\leqq 1$ なので' + dm(f"0 \\leqq |f(x,\\ y)| \\leqq {co(bd, 'r^{2}' if kind == 'x2y2' else 'r')}") + '$r \\to 0$ のとき右辺は $0$ に近づくので，はさみうちの原理より，$\\theta$ がどのように変わっても $f(x,\\ y) \\to 0$ である．よって，極限は存在して，値は $0$ である．', '(注意) (1) だけでは，極限が存在することは示せない．直線以外の近づき方もあるからである．']
        else:
            sol = [s1, '(2) 放物線 $y = x^{2}$ に沿って近づくと' + dm(f"f(x,\\ x^{{2}}) = \\dfrac{{{co(p, 'x^{2} ' + chr(92) + 'cdot x^{2}')}}}{{x^{{4}} + x^{{4}}}} = {dfr(F(p, 2))}") + f'となり，極限値は ${dfr(F(p, 2))}$ である．(1) の直線に沿う場合の $0$ と異なるので，極限は存在しない．', '(注意) どの直線に沿って近づいても同じ値になるのに，極限が存在しない例である．']
    wa = [(fr(co(p, 'm'), '2'), '分母も $m$ を使って表そう．'), (dfr(p), '$y = mx$ を代入して約分しよう．') if al != dfr(p) else ('m', '計算を確かめよう．')]
    wb = [('\\text{存在しない}', '極座標を使って，$r$ だけの式ではさんでみよう.'.replace('.', '．'))] if ex else [(yes('0'), 'いろいろな近づき方で値を比べよう．'), (yes(dfr(F(p, 2))), 'いろいろな近づき方で値を比べよう．')]
    return mk('2変数関数の極限', '標準', st, two(A, B), alt(A, B, wa, wb), ['(2) 近づき方によって値が変わるか，極座標で $r \\to 0$ としたときにどうなるかを調べる．'], sol, rng, {})

def pw_t(c, l, first):
    if c == 0:
        return ''
    s = '-' if c < 0 else '' if first else '+'
    c = abs(c)
    b = f'({l})' if l < 0 else str(l)
    body = str(c) if l == 1 else f'{b}^{{n}}' if c == 1 else f'{c} \\cdot {b}^{{n}}'
    return s + body if first else f' {s} {body}'

def g_spectral(rng):
    p, q = rng.choice([(1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2), (3, 1), (1, 3)])
    N = p * p + q * q
    l1, l2 = (rng.randint(-1, 9), rng.randint(-5, 7))
    if l1 <= l2 or l1 * l2 == 0 or ((l1 - l2) % N and N != 2) or ((l1 - l2) % 2 and N == 2) or (abs(l1) > 9) or (l1 == -l2):
        raise Retry
    U, W = ([[p * p, p * q], [p * q, q * q]], [[q * q, -p * q], [-p * q, p * p]])
    A = [[F(l1 * U[i][j] + l2 * W[i][j], N) for j in range(2)] for i in range(2)]
    if any((v.denominator != 1 for r in A for v in r)):
        raise Retry
    A = [[int(v) for v in r] for r in A]
    fr = f'\\dfrac{{1}}{{{N}}}'
    st = '次の対称行列 $A$ の固有値を $\\lambda_{1}$，$\\lambda_{2}$($\\lambda_{1} > \\lambda_{2}$)とし，大きさ $1$ の固有ベクトルを $\\boldsymbol{u}_{1}$，$\\boldsymbol{u}_{2}$(縦ベクトル)とする．$P_{1} = \\boldsymbol{u}_{1}\\,{}^{t}\\boldsymbol{u}_{1}$，$P_{2} = \\boldsymbol{u}_{2}\\,{}^{t}\\boldsymbol{u}_{2}$ とおくと，次の式が成り立つ(スペクトル分解)．' + dm(f'A = {mat(A)},\\quad A = \\lambda_{{1}}P_{{1}} + \\lambda_{{2}}P_{{2}}') + '(1) $P_{1}$，$P_{2}$ を求めよ．' + BR + '(2) (1) の結果を用いて，$A^{n}$ を求めよ($n$ は自然数)．'
    Af = lambda a, b: f'P_{{1}} = {fr}{mat(a)},\\ P_{{2}} = {fr}{mat(b)}'

    def ent(u, w):
        a = pw_t(u, l1, True)
        return a + pw_t(w, l2, not a) or '0'
    M = [[ent(U[i][j], W[i][j]) for j in range(2)] for i in range(2)]
    M2 = [[ent(W[i][j], U[i][j]) for j in range(2)] for i in range(2)]
    M3 = [[ent(U[i][j], -W[i][j]) for j in range(2)] for i in range(2)]
    A1, B = (Af(U, W), f'A^{{n}} = {fr}{mat(M)}')
    tr, dt = (A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] ** 2)
    v2 = lambda a, b: f'\\begin{{pmatrix}} {a} \\\\ {b} \\end{{pmatrix}}'
    pt = lambda l: f'({l})^{{n}}' if l < 0 else f'{l}^{{n}}'
    sg = lambda l: co(l, 'P_{1}')
    sol = ['(1) 固有方程式は' + dm(f"\\lambda^{{2}} {('-' if tr > 0 else '+')} {co(abs(tr), chr(92) + 'lambda')} {('-' if dt < 0 else '+')} {abs(dt)} = 0" if tr else f'\\lambda^{{2}} - {abs(dt)} = 0') + f'なので，$\\lambda_{{1}} = {l1}$，$\\lambda_{{2}} = {l2}$ である．大きさ $1$ の固有ベクトルは' + dm(f'\\boldsymbol{{u}}_{{1}} = \\dfrac{{1}}{{\\sqrt{{{N}}}}}{v2(p, q)},\\quad \\boldsymbol{{u}}_{{2}} = \\dfrac{{1}}{{\\sqrt{{{N}}}}}{v2(-q, p)}') + 'よって' + dm(f'P_{{1}} = {fr}{v2(p, q)}\\begin{{pmatrix}} {p} & {q} \\end{{pmatrix}} = {fr}{mat(U)}') + dm(f'P_{{2}} = {fr}{v2(-q, p)}\\begin{{pmatrix}} {-q} & {p} \\end{{pmatrix}} = {fr}{mat(W)}'), '(2) $\\boldsymbol{u}_{1}$ と $\\boldsymbol{u}_{2}$ は大きさ $1$ で直交するので' + dm('P_{1}^{2} = P_{1},\\quad P_{2}^{2} = P_{2},\\quad P_{1}P_{2} = P_{2}P_{1} = O') + 'したがって，$(\\lambda_{1}P_{1} + \\lambda_{2}P_{2})^{n}$ を展開すると，$P_{1}P_{2}$ をふくむ項はすべて消えて' + dm(f"A^{{n}} = \\lambda_{{1}}^{{n}}P_{{1}} + \\lambda_{{2}}^{{n}}P_{{2}} = {('' if l1 == 1 else pt(l1))}P_{{1}} + {('' if l2 == 1 else pt(l2))}P_{{2}}") + dm(f'= {fr}{mat(M)}'), '(検算) $n = 1$ とすると，もとの行列 $A$ になる．']
    del sg
    return mk('対称行列のスペクトル分解', '標準', st, two(A1, B), alt(A1, B, [(Af(W, U), '固有値の大きいほうが $P_{1}$ である．')], [(f'A^{{n}} = {fr}{mat(M2)}', '固有値と $P_{1}$，$P_{2}$ の組合せを確かめよう．'), (f'A^{{n}} = {fr}{mat(M3)}', '符号を確かめよう．'), (f'A^{{n}} = {mat(M)}', f'${fr}$ を忘れないようにしよう．'.replace('dfrac', 'frac'))]), ['(2) $P_{1}P_{2} = O$，$P_{1}^{2} = P_{1}$ を使う．'], sol, rng, {})

def g_nilp(rng):
    k, a, c, b = (rng.choice([1, 1, 2, 3, -1]), rng.choice([-2, -1, 1, 2, 3]), rng.choice([-2, -1, 1, 2, 3]), rng.choice([0, 0, 1, 2, -1]))
    low = rng.random() < 0.35
    T = lambda m: [list(r) for r in zip(*m)] if low else m
    A = T([[k, a, b], [0, k, c], [0, 0, k]])
    N1 = T([[0, a, b], [0, 0, c], [0, 0, 0]])
    N2 = T([[0, 0, a * c], [0, 0, 0], [0, 0, 0]])
    K = f'({k})' if k < 0 else str(k)
    kp = lambda j: '' if k == 1 else f'{K}^{{n}}' if j == 0 else f'{K}^{{n - {j}}}'
    e0 = '1' if k == 1 else kp(0)

    def lin(v):
        return '0' if v == 0 else co(v, 'n') + ('' if k == 1 else ' \\cdot ' + kp(1))

    def qd(v):
        v = F(v, 2)
        h = ('-' if v < 0 else '') + (dfr(abs(v)) if v.denominator > 1 else '' if abs(v) == 1 else str(abs(v)))
        return h + 'n(n - 1)' + ('' if k == 1 else ' \\cdot ' + kp(2))
    M = T([[e0, lin(a), add(lin(b), qd(a * c))], ['0', e0, lin(c)], ['0', '0', e0]])
    Mw = T([[e0, lin(a), lin(b) if b else lin(a * c)], ['0', e0, lin(c)], ['0', '0', e0]])
    Mx = T([[e0, lin(a), add(lin(b), qd(2 * a * c))], ['0', e0, lin(c)], ['0', '0', e0]])
    ke = {1: 'E', -1: '-E'}.get(k, f'{k}E')
    st = f'行列 $A$ を $A = {ke} + N$($E$ は単位行列)と表す．' + dm(f'A = {mat(A)}') + '(1) $N^{2}$，$N^{3}$ を求めよ．' + BR + '(2) (1) の結果を用いて，$A^{n}$ を求めよ($n$ は $2$ 以上の整数)．'
    A1, B = (f'N^{{2}} = {mat(N2)},\\ N^{{3}} = O', f'A^{{n}} = {mat(M)}')
    t = lambda s, j: s if k == 1 else kp(j) + s
    sol = ['(1) $N$ を取り出して計算すると' + dm(f'N = {mat(N1)}') + dm(f'N^{{2}} = {mat(N1)}{mat(N1)}') + dm(f'= {mat(N2)}') + dm('N^{3} = N^{2}N = O'), f'(2) $E$ と $N$ は積の順序を入れかえられるので，$({ke} + N)^{{n}}$ は二項定理で展開できる．$N^{{3}} = O$ なので，$N^{{3}}$ 以降の項はすべて消えて' + dm(f"A^{{n}} = {t('E', 0)} + n{(chr(92) + 'cdot ' + kp(1) if k != 1 else '')}N + \\dfrac{{n(n - 1)}}{{2}}{(chr(92) + 'cdot ' + kp(2) if k != 1 else '')}N^{{2}}") + 'よって' + dm(B), '(注意) この行列は固有値が1つだけで，対角化できない．そのため，対角化を使わずに累乗を求めている．(何乗かすると $O$ になる行列を，べき零行列という．)']
    N2w = T([[0, 0, a * c + (b or 1)], [0, 0, 0], [0, 0, 0]])
    return mk('べき零行列を使う行列の累乗', '標準', st, two(A1, B), alt(A1, B, [(f'N^{{2}} = {mat(N2w)},\\ N^{{3}} = O', '行列の積を確かめよう．')], [(f'A^{{n}} = {mat(Mw)}', '$N^{2}$ の項も必要である．'), (f'A^{{n}} = {mat(Mx)}', '二項係数は $\\dfrac{n(n - 1)}{2}$ である．')]), ['(2) 二項定理で展開し，$N^{3} = O$ を使う．'], sol, rng, {})

PT = lambda k, nm, g, u, h=0.45, pts=5: ProblemType(k, nm, '標準', g, intro='', points=pts, height=h, unit=u)

PREP_PD = [PT('tr_lim2', '2変数関数の極限', g_lim2, '偏微分・重積分(編入対策)', 0.45)]

PREP_EI = [PT('tr_spectral', '対称行列のスペクトル分解', often(g_spectral, 5), '固有値と内積(編入対策)', 0.45), PT('tr_nilp', 'べき零行列を使う行列の累乗', g_nilp, '固有値と内積(編入対策)', 0.45)]
