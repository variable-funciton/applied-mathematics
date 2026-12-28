# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .ex_core import Retry
from .fig_kit import chart, with_answer_fig
from .hen_book2 import PT
from .la_mat import nz
from .lib_book import dfr, dm
from .lx_book import mk
from .ml_book import co, often, pn
from .ny_book import BR
from .vb_book import add


vt = lambda c: '\\left(' + ',\\ '.join((str(x) for x in c)) + '\\right)'

INV = lambda s: f'\\mathcal{{L}}^{{-1}}\\left[{s}\\right]'

def an(*t, start=1):
    return ',\\quad '.join((f'({i})\\ {x}' for i, x in enumerate(t, start)))

def fs(q, s='\\pi'):
    q = F(q)
    if q == 0:
        return '0'
    n = abs(q.numerator)
    top = ('' if n == 1 and s else str(n)) + s
    return ('-' if q < 0 else '') + (top if q.denominator == 1 else f'\\dfrac{{{top}}}{{{q.denominator}}}')

def wr(ans, vs, start=1):
    return [(an(*ans[:-1], v, start=start), w) for v, w in vs]

def ex(k, v='t'):
    return '1' if k == 0 else f'e^{{{co(k, v)}}}'

def g_gauss(rng):
    hemi, quad = (rng.random() < 0.5, rng.random() < 0.4)
    a = rng.randint(1, 3)
    p, q, r = (nz(rng, -2, 4), nz(rng, -2, 4), nz(rng, -2, 4))
    c, k = (nz(rng, -3, 4), p + q + r)
    if k == 0 or len({p, q, r}) == 1:
        raise Retry
    g1, g2 = (rng.choice(['yz', 'z^{2}', 'y^{2}', 'ye^{z}']), rng.choice(['xz', 'z^{2}', 'x^{2}', 'xe^{z}']))
    low = co(c, '(x^{2} + y^{2})') if quad else str(c)
    Fv = vt([add(co(p, 'x'), g1), add(co(q, 'y'), g2), add(co(r, 'z'), low)])
    V = F(2 * a ** 3, 3) if hemi else F(a ** 4, 2)
    dn = -c * F(a ** 4, 2) if quad else F(-c * a * a)
    tot, res = (k * V, k * V - dn)
    if res == 0:
        raise Retry
    a2 = a * a
    Seq = f'x^{{2}} + y^{{2}} + z^{{2}} = {a2}\\ (z \\geqq 0)' if hemi else f'z = {a2} - x^{{2}} - y^{{2}}\\ (z \\geqq 0)'
    st = f'ベクトル場 $\\vec F = {Fv}$ と曲面 $S:\\ {Seq}$ がある．$xy$ 平面上の円板 $x^{{2}} + y^{{2}} \\leqq {a2}$，$z = 0$ を $D$，$S$ と $D$ で囲まれた立体を $V$ とする．' + BR + '(1) $\\vec F$ の発散 $\\nabla \\cdot \\vec F$ を求めよ．' + BR + '(2) $D$ の単位法線ベクトル $\\vec n$ を $V$ の外側に向けてとるとき，$\\displaystyle \\iint_{D} \\vec F \\cdot \\vec n\\,dS$ を求めよ．' + BR + '(3) $S$ の単位法線ベクトル $\\vec n$ を $V$ の外側に向けてとるとき，発散定理を用いて $\\displaystyle \\iint_{S} \\vec F \\cdot \\vec n\\,dS$ を求めよ．'
    polar = f'\\int_{{0}}^{{2\\pi}} \\int_{{0}}^{{{a}}}'
    if quad:
        s2 = dm(f"\\iint_{{D}} \\vec F \\cdot \\vec n\\,dS = {(co(-c, '') if abs(c) != 1 else '-' if c > 0 else '')}\\iint_{{D}} (x^{{2}} + y^{{2}})\\,dxdy") + '極座標 $x = \\rho\\cos\\theta$，$y = \\rho\\sin\\theta$ に直すと' + dm(f"= {co(-c, polar + ' \\rho^{2} \\cdot \\rho\\,d\\rho d\\theta')} = {pn(-c)} \\cdot 2\\pi \\cdot \\dfrac{{{a}^{{4}}}}{{4}} = {fs(dn)}")
    else:
        s2 = dm(f"\\iint_{{D}} \\vec F \\cdot \\vec n\\,dS = {(co(-c, '\\iint_{D} dS') if abs(c) != 1 else ('-' if c > 0 else '') + '\\iint_{D} dS')}") + f'$D$ は半径 ${a}$ の円板で，面積は ${fs(a2)}$ なので' + dm(f'= {pn(-c)} \\cdot {fs(a2)} = {fs(dn)}')
    if hemi:
        vol = f'$V$ は半径 ${a}$ の球の半分なので，体積は' + dm(f'\\dfrac{{1}}{{2}} \\cdot \\dfrac{{4}}{{3}}\\pi \\cdot {a}^{{3}} = {fs(V)}')
    else:
        vol = '$V$ の体積を，極座標を使って求めると' + dm(f"{polar} ({a2} - \\rho^{{2}})\\rho\\,d\\rho d\\theta = 2\\pi\\left[{fs(F(a2, 2), chr(92) + 'rho^{2}')} - \\dfrac{{\\rho^{{4}}}}{{4}}\\right]_{{0}}^{{{a}}} = {fs(V)}")
    sol = ['(1) 各成分を，それぞれ $x$，$y$，$z$ で偏微分して加えると' + dm(f'\\nabla \\cdot \\vec F = {add(str(p), str(q), str(r))} = {k}'), '(2) $D$ で $V$ の外側を向く単位法線ベクトルは，下向きの $\\vec n = (0,\\ 0,\\ -1)$ である．$D$ の上では $z = 0$ なので' + dm(f"\\vec F \\cdot \\vec n = {('-' + low if c > 0 else f'-({low})' + ' = ' + (co(-c, '(x^{2} + y^{2})') if quad else str(-c)))}") + 'よって' + s2, '(3) $S$ だけでは閉じた曲面ではないので，発散定理をそのまま使うことはできない．$D$ をつけ加えると，$S$ と $D$ をあわせた曲面は $V$ を囲む閉曲面になる．発散定理より' + dm('\\iint_{S} \\vec F \\cdot \\vec n\\,dS + \\iint_{D} \\vec F \\cdot \\vec n\\,dS = \\iiint_{V} \\nabla \\cdot \\vec F\\,dV'), vol + f'$\\nabla \\cdot \\vec F = {k}$ は定数なので' + dm(f'\\iiint_{{V}} \\nabla \\cdot \\vec F\\,dV = {k} \\cdot {fs(V)} = {fs(tot)}'), '(2) の値を移項して' + dm(f"\\iint_{{S}} \\vec F \\cdot \\vec n\\,dS = {fs(tot)} - {('(' + fs(dn) + ')' if dn < 0 else fs(dn))} = {fs(res)}")]
    A = [str(k), fs(dn), fs(res)]
    return mk('発散定理と閉じていない曲面', '標準', st, an(*A), wr(A, [(fs(tot), '$D$ を通る分を引く．'), (fs(tot + dn), '移項したときの符号を確かめよう．'), (fs(-res), '法線ベクトルの向きを確かめよう．')]), ['(2) $D$ での外側は，下向きである．', '(3) $S$ に $D$ をつけ加えると，閉曲面になる．'], sol, rng, {'kind': 'hemi' if hemi else 'para', 'a': a, 'pqr': (p, q, r), 'c': c, 'quad': quad, 'g': (g1, g2), 'res': float(res) * math.pi, 'D': float(dn) * math.pi})

def g_stokes(rng):
    al, be, h, a = (rng.randint(-2, 2), rng.randint(-2, 2), rng.randint(1, 4), rng.randint(1, 3))
    b1, c1, a2, c2, a3, b3 = (rng.choice([0, 0, 1, -1, 2, 3, -2]) for _ in range(6))
    cs = [b1, c1, a2, c2, a3, b3]
    if (al, be) == (0, 0) or cs.count(0) not in (2, 3) or (not (b1 or c1)) or (not (a2 or c2)) or (not (a3 or b3)):
        raise Retry
    R = [b3 - c2, c1 - a3, a2 - b1]
    K = -al * R[0] - be * R[1] + R[2]
    if K == 0 or R.count(0) > 1:
        raise Retry
    sq = [rng.random() < 0.5 for _ in range(3)]
    comp = [add('x^{2}' if sq[0] else '', co(b1, 'y') if b1 else '', co(c1, 'z') if c1 else ''), add(co(a2, 'x') if a2 else '', 'y^{2}' if sq[1] else '', co(c2, 'z') if c2 else ''), add(co(a3, 'x') if a3 else '', co(b3, 'y') if b3 else '', 'z^{2}' if sq[2] else '')]
    Fv, pl = (vt(comp), add(co(al, 'x') if al else '', co(be, 'y') if be else '', str(h)))
    res, N = (K * a * a, [-al, -be, 1])
    cr = [f'0 \\cdot {pn(be)} - {pn(al)} \\cdot 1', f'{pn(al)} \\cdot 0 - 1 \\cdot {pn(be)}', '1 \\cdot 1 - 0 \\cdot 0']
    st = f'円柱面 $x^{{2}} + y^{{2}} = {a * a}$ と平面 $z = {pl}$ の交線を $C$ とし，$C$ の向きは，$z$ 軸の正の側から見て反時計回りとする．$C$ で囲まれた平面の部分を $S$ とする．ベクトル場 $\\vec F = {Fv}$ について，次の問いに答えよ．' + BR + '(1) $\\vec F$ の回転 $\\nabla \\times \\vec F$ を求めよ．' + BR + f"(2) $S$ をベクトル関数 $\\vec r(x,\\ y) = {vt(['x', 'y', pl])}$ で表す．$\\dfrac{{\\partial \\vec r}}{{\\partial x}} \\times \\dfrac{{\\partial \\vec r}}{{\\partial y}}$ を求めよ．" + BR + '(3) ストークスの定理を用いて，線積分 $\\displaystyle \\int_{C} \\vec F \\cdot d\\vec r$ を求めよ．'
    sol = ['(1) $\\vec F = (F_{1},\\ F_{2},\\ F_{3})$ とすると' + dm('\\nabla \\times \\vec F = \\left(\\dfrac{\\partial F_{3}}{\\partial y} - \\dfrac{\\partial F_{2}}{\\partial z},\\ \\dfrac{\\partial F_{1}}{\\partial z} - \\dfrac{\\partial F_{3}}{\\partial x},\\ \\dfrac{\\partial F_{2}}{\\partial x} - \\dfrac{\\partial F_{1}}{\\partial y}\\right)') + dm('= ' + vt([f'{b3} - {pn(c2)}', f'{c1} - {pn(a3)}', f'{a2} - {pn(b1)}']) + ' = ' + vt(R)), '(2) $x$，$y$ でそれぞれ偏微分すると' + dm(f'\\dfrac{{\\partial \\vec r}}{{\\partial x}} = {vt([1, 0, al])},\\qquad \\dfrac{{\\partial \\vec r}}{{\\partial y}} = {vt([0, 1, be])}') + 'なので，外積は' + dm(f'\\dfrac{{\\partial \\vec r}}{{\\partial x}} \\times \\dfrac{{\\partial \\vec r}}{{\\partial y}} = {vt(cr)} = {vt(N)}'), '(3) $C$ は $z$ 軸の正の側から見て反時計回りなので，$S$ の法線ベクトルは上向き($z$ 成分が正)にとる．(2) のベクトルは $z$ 成分が $1$ で上向きなので，そのまま使える．ストークスの定理より' + dm('\\int_{C} \\vec F \\cdot d\\vec r = \\iint_{S} (\\nabla \\times \\vec F) \\cdot \\vec n\\,dS = \\iint_{D} (\\nabla \\times \\vec F) \\cdot \\left(\\dfrac{\\partial \\vec r}{\\partial x} \\times \\dfrac{\\partial \\vec r}{\\partial y}\\right)dxdy') + f'ここで $D$ は，$S$ を真上から見た円板 $x^{{2}} + y^{{2}} \\leqq {a * a}$ である．', '内積を計算すると' + dm(f'{vt(R)} \\cdot {vt(N)} = {pn(R[0])} \\cdot {pn(-al)} + {pn(R[1])} \\cdot {pn(-be)} + {pn(R[2])} \\cdot 1 = {K}') + f'$D$ の面積は ${fs(a * a)}$ なので' + dm(f'\\int_{{C}} \\vec F \\cdot d\\vec r = \\iint_{{D}} {pn(K)}\\,dxdy = {pn(K)} \\cdot {fs(a * a)} = {fs(res)}')]
    A = [vt(R), vt(N), fs(res)]
    w = [(fs(-res), '向きを確かめよう．'), (fs(R[2] * a * a), '$S$ は水平ではないので，法線ベクトルの3つの成分をすべて使う．'), (fs(res * 2), '円板の面積を確かめよう．'), (fs(res + a * a), '内積の計算を確かめよう．')]
    return mk('ストークスの定理と円柱・平面の交線', '標準', st, an(*A), wr(A, [x for i, x in enumerate(w) if x[0] != fs(res) and x[0] not in [y[0] for y in w[:i]]][:3]), ['(3) 線積分を直接計算せず，回転の面積分に直す．'], sol, rng, {'a': a, 'pl': (al, be, h), 'cs': cs, 'sq': sq, 'res': res * math.pi})

def g_hole(rng):
    k, m = (nz(rng, -3, 4), nz(rng, -3, 4))
    inside = rng.random() < 0.65
    r2 = 'x^{2} + y^{2}'
    if inside:
        p, q = rng.sample([2, 3, 4, 5], 2)
        cur, res, area = (f'\\dfrac{{x^{{2}}}}{{{p * p}}} + \\dfrac{{y^{{2}}}}{{{q * q}}} = 1', 2 * k + 2 * m * p * q, p * q)
        par = (0, 0, p, q)
    else:
        c, r = (rng.randint(2, 5), rng.randint(1, 4))
        if r >= c:
            raise Retry
        c *= rng.choice([1, -1])
        fx = f"(x {('-' if c > 0 else '+')} {abs(c)})^{{2}} + y^{{2}} = {r * r}"
        fy = f"x^{{2}} + (y {('-' if c > 0 else '+')} {abs(c)})^{{2}} = {r * r}"
        onx = rng.random() < 0.5
        cur, res, area = (fx if onx else fy, 2 * m * r * r, r * r)
        par = (c if onx else 0, 0 if onx else c, r, r)
    if res == 0:
        raise Retry
    H = vt([co(-m, 'y'), co(m, 'x')])
    st = f'$xy$ 平面上の，原点を除いた範囲で，ベクトル場 $\\vec G = \\left(\\dfrac{{-y}}{{{r2}}},\\ \\dfrac{{x}}{{{r2}}}\\right)$ を考える．次の問いに答えよ．' + BR + f'(1) $P = \\dfrac{{-y}}{{{r2}}}$，$Q = \\dfrac{{x}}{{{r2}}}$ とおくとき，$\\dfrac{{\\partial Q}}{{\\partial x}} - \\dfrac{{\\partial P}}{{\\partial y}} = 0$ となることを示せ．' + BR + '(2) $a > 0$ とする．原点を中心とする半径 $a$ の円 $C_{0}$ を反時計回りに1周するとき，$\\displaystyle \\int_{C_{0}} \\vec G \\cdot d\\vec r$ を求めよ．' + BR + f"(3) $\\vec F = {co(k, chr(92) + 'vec G')} + {H}$ とする．曲線 $C:\\ {cur}$ を反時計回りに1周するとき，$\\displaystyle \\int_{{C}} \\vec F \\cdot d\\vec r$ を求めよ．"
    sol = ['(1) 商の微分公式より' + dm(f'\\dfrac{{\\partial Q}}{{\\partial x}} = \\dfrac{{({r2}) - x \\cdot 2x}}{{({r2})^{{2}}}} = \\dfrac{{y^{{2}} - x^{{2}}}}{{({r2})^{{2}}}}') + dm(f'\\dfrac{{\\partial P}}{{\\partial y}} = -\\dfrac{{({r2}) - y \\cdot 2y}}{{({r2})^{{2}}}} = \\dfrac{{y^{{2}} - x^{{2}}}}{{({r2})^{{2}}}}') + 'よって，$\\dfrac{\\partial Q}{\\partial x} - \\dfrac{\\partial P}{\\partial y} = 0$ である．', '(2) $C_{0}$ は原点を囲み，原点では $\\vec G$ が定義されないので，グリーンの定理は使えない．$C_{0}$ を $\\vec r(t) = (a\\cos t,\\ a\\sin t)$ $(0 \\leqq t \\leqq 2\\pi)$ と表して，直接計算する．$C_{0}$ の上では $x^{2} + y^{2} = a^{2}$ なので' + dm('\\vec G = \\left(\\dfrac{-\\sin t}{a},\\ \\dfrac{\\cos t}{a}\\right),\\qquad \\dfrac{d\\vec r}{dt} = (-a\\sin t,\\ a\\cos t)') + dm('\\vec G \\cdot \\dfrac{d\\vec r}{dt} = \\sin^{2} t + \\cos^{2} t = 1') + 'よって' + dm('\\int_{C_{0}} \\vec G \\cdot d\\vec r = \\int_{0}^{2\\pi} dt = 2\\pi')]
    if inside:
        sol.append('(3) $C$ は原点を囲む．(2) の円の半径を $a = 1$ とすると，$C_{0}$ は $C$ の内側にある．$C$ と $C_{0}$ にはさまれた範囲を $D$ とすると，$D$ は原点を含まないので，グリーンの定理が使える．$D$ の境界の向きは，外側の $C$ が反時計回り，内側の $C_{0}$ が時計回りなので' + dm('\\int_{C} \\vec G \\cdot d\\vec r - \\int_{C_{0}} \\vec G \\cdot d\\vec r = \\iint_{D} \\left(\\dfrac{\\partial Q}{\\partial x} - \\dfrac{\\partial P}{\\partial y}\\right)dxdy = 0') + '(2) より' + dm('\\int_{C} \\vec G \\cdot d\\vec r = \\int_{C_{0}} \\vec G \\cdot d\\vec r = 2\\pi'))
        g, reg = (2, f'$C$ で囲まれた図形は楕円で，面積は $\\pi \\cdot {p} \\cdot {q} = {fs(area)}$ である．')
    else:
        sol.append('(3) 円 $C$ の中心と原点の距離は ' + f'${abs(c)}$ で，半径 ${r}$ より大きい．つまり，$C$ とその内側は原点を含まないので，グリーンの定理が使えて' + dm('\\int_{C} \\vec G \\cdot d\\vec r = \\iint_{D} \\left(\\dfrac{\\partial Q}{\\partial x} - \\dfrac{\\partial P}{\\partial y}\\right)dxdy = 0') + 'ここで，$D$ は $C$ で囲まれた範囲である．')
        g, reg = (0, f'$C$ で囲まれた図形は半径 ${r}$ の円で，面積は ${fs(area)}$ である．')
    sol += [f'次に，$\\vec H = {H}$ はすべての点で定義されるので，$C$ の内側全体でグリーンの定理が使える．' + dm(f"\\int_{{C}} \\vec H \\cdot d\\vec r = \\iint \\left(\\dfrac{{\\partial}}{{\\partial x}}({co(m, 'x')}) - \\dfrac{{\\partial}}{{\\partial y}}({co(-m, 'y')})\\right)dxdy = \\iint {pn(2 * m)}\\,dxdy") + reg + 'よって' + dm(f'\\int_{{C}} \\vec H \\cdot d\\vec r = {pn(2 * m)} \\cdot {fs(area)} = {fs(2 * m * area)}'), '2つの結果をあわせて' + dm(f"\\int_{{C}} \\vec F \\cdot d\\vec r = {pn(k)} \\cdot {fs(g)} + {('(' + fs(2 * m * area) + ')' if m < 0 else fs(2 * m * area))} = {fs(res)}")]
    A = ['2\\pi', fs(res)]
    bad = [(fs(2 * m * area + (0 if inside else 2 * k)), '$C$ が原点を囲むかどうかを確かめよう．'), (fs(res - m * area), '$\\vec H$ の部分の計算を確かめよう．'), (fs(-res), '向きを確かめよう．'), (fs(res + 1), '計算を確かめよう．')]
    out = []
    for x in bad:
        if x[0] != fs(res) and x[0] not in [y[0] for y in out]:
            out.append(x)
    return mk('グリーンの定理と原点を囲む閉曲線', '標準', st, an(*A, start=2), wr(A, out[:3], start=2), ['(3) $\\vec G$ の部分と，残りの部分に分ける．', '(3) $C$ が原点を囲むかどうかで，$\\vec G$ の部分の扱いが変わる．'], sol, rng, {'kind': 'in' if inside else 'out', 'k': k, 'm': m, 'par': par, 'res': res * math.pi})

def mono(e):
    return ''.join((v + (f'^{{{n}}}' if n > 1 else '') for v, n in zip('xyz', e) if n))

def pol(P):
    return add(*[co(c, mono(e)) if any(e) else str(c) for e, c in sorted(P.items(), reverse=True) if c])

def dif(P, i):
    out = {}
    for e, c in P.items():
        if e[i]:
            out[tuple((n - (j == i) for j, n in enumerate(e)))] = c * e[i]
    return out

def ev(P, q):
    return sum((c * math.prod((x ** n for x, n in zip(q, e))) for e, c in P.items()))

CURVES = [('t', 0, 1), ('t^{2}', 0, 1), ('t^{3}', 0, 1), ('1 + t', 1, 2), ('2t', 0, 2), ('1 - t', 1, 0), ('2 - t', 2, 1)]

def g_cons(rng):
    u, v, w = rng.sample(range(3), 3)
    P, Q, R = (nz(rng, -3, 3), nz(rng, -3, 3), nz(rng, -4, 4))
    e = lambda **k: tuple((k.get('uvw'[(u, v, w).index(i)], 0) for i in range(3)))
    e1, e2 = (e(u=2, v=1), rng.choice([e(v=1, w=2), e(v=2, w=1)]))
    phi = {e1: P, e2: Q, e(w=1): R}
    G = [dif(phi, i) for i in range(3)]

    def unknown(ei, s):
        i = rng.choice([j for j in range(3) if ei[j]])
        d = tuple((n - (j == i) for j, n in enumerate(ei)))
        return (i, d, G[i][d], s)
    U = [unknown(e1, 'a'), unknown(e2, 'b')]
    if U[0][0] == U[1][0]:
        raise Retry
    if U[0][0] > U[1][0]:
        U = [(*U[1][:3], 'a'), (*U[0][:3], 'b')]
    av, bv = (U[0][2], U[1][2])

    def ptex(i):
        ts = []
        for d, c in sorted(G[i].items(), reverse=True):
            s = next((x[3] for x in U if x[0] == i and x[1] == d), None)
            ts.append(s + mono(d) if s else co(c, mono(d)) if any(d) else str(c))
        return add(*ts)
    comp = [ptex(i) for i in range(3)]

    def cross(i, j):
        out = {}
        for (r, s), sg in (((i, j), 1), ((j, i), -1)):
            for d, c in G[r].items():
                if d[s]:
                    lab = next((x[3] for x in U if x[0] == r and x[1] == d), None)
                    k = tuple((n - (m == s) for m, n in enumerate(d)))
                    o = out.setdefault(k, [0, 0, 0])
                    o[0 if lab is None else 1 + 'ab'.index(lab)] += sg * d[s] * (c if lab is None else 1)
        t = []
        for k, (c0, ca, cb) in out.items():
            t.append(f"({add(co(ca, 'a') if ca else '', co(cb, 'b') if cb else '', str(c0))}){mono(k)}")
        return (add(*t), out)
    rot = [cross(2, 1), cross(0, 2), cross(1, 0)]
    eqs = []
    for _, o in rot:
        for c0, ca, cb in o.values():
            eqs.append(f"{add(co(ca, 'a') if ca else '', co(cb, 'b') if cb else '', str(c0))} = 0")
    cv = rng.sample(CURVES, 3)
    p0, p1 = ([c[1] for c in cv], [c[2] for c in cv])
    f0, f1 = (ev(phi, p0), ev(phi, p1))
    res = f1 - f0
    if res == 0 or abs(res) > 40:
        raise Retry
    Fn = [pol(g) for g in G]
    st = f'$a$，$b$ を定数とする．ベクトル場 $\\vec F = {vt(comp)}$ について，次の問いに答えよ．' + BR + '(1) $\\nabla \\times \\vec F = \\vec 0$ となるような $a$，$b$ の値を求めよ．' + BR + '(2) (1) のとき，$\\vec F = \\nabla\\varphi$，$\\varphi(0,\\ 0,\\ 0) = 0$ をみたすスカラー場 $\\varphi$ を求めよ．' + BR + f'(3) (1) のとき，曲線 $C:\\ \\vec r(t) = {vt([c[0] for c in cv])}$ $(0 \\leqq t \\leqq 1)$ に沿う線積分 $\\displaystyle \\int_{{C}} \\vec F \\cdot d\\vec r$ を求めよ．'
    Px = {k: c for k, c in phi.items() if k[0]}
    Py = {k: c for k, c in phi.items() if not k[0] and k[1]}
    Pz = {k: c for k, c in phi.items() if not k[0] and (not k[1])}
    pd = lambda s, x: f'\\dfrac{{\\partial {s}}}{{\\partial {x}}}'
    ph = '\\varphi'
    s2 = ['(2) (1) の値を代入すると' + dm(f'\\vec F = {vt(Fn)}') + '$\\vec F = \\nabla\\varphi$ なので' + dm(f"{pd(ph, 'x')} = {Fn[0]}\\quad \\cdots \\text{{①}}") + dm(f"{pd(ph, 'y')} = {Fn[1]}\\quad \\cdots \\text{{②}}") + dm(f"{pd(ph, 'z')} = {Fn[2]}\\quad \\cdots \\text{{③}}")]
    a_ = pol(Px)
    s2.append('①を $x$ で積分する．$y$，$z$ は定数とみるので，積分定数は $y$ と $z$ の関数 $g(y,\\ z)$ になる．' + dm(f"\\varphi = {add(a_, 'g(y,\\ z)')}") + 'これを $y$ で偏微分して，②とくらべると' + dm(f"{add(pol(dif(Px, 1)), pd('g', 'y'))} = {Fn[1]}") + ('よって' + dm(f"{pd('g', 'y')} = {(pol(dif(Py, 1)) if Py else '0')}") if dif(Px, 1) else '') + ('これを $y$ で積分すると，$h(z)$ を $z$ の関数として' + dm(f"g(y,\\ z) = {add(pol(Py), 'h(z)')}") if Py else 'したがって，$g$ は $z$ だけの関数である．$g(y,\\ z) = h(z)$ とおく．'))
    P2 = {**Px, **Py}
    s2.append('したがって' + dm(f"\\varphi = {add(pol(P2), 'h(z)')}") + 'これを $z$ で偏微分して，③とくらべると' + dm(f"{add(pol(dif(P2, 2)), chr(39).join(['h', '(z)']))} = {Fn[2]}") + 'よって' + dm(f"h'(z) = {(pol(dif(Pz, 2)) if Pz else '0')}") + dm(f"h(z) = {add(pol(Pz) if Pz else '', 'c')}") + '$\\varphi(0,\\ 0,\\ 0) = 0$ より $c = 0$ なので' + dm(f'\\varphi = {pol(phi)}'))
    sol = ['(1) $\\nabla \\times \\vec F$ の各成分を計算すると' + dm(f'\\nabla \\times \\vec F = {vt([r[0] for r in rot])}') + 'これが，すべての点で $\\vec 0$ になるのは' + dm(',\\qquad '.join(eqs)) + 'のときである．よって' + dm(f'a = {av},\\quad b = {bv}')] + s2 + ['(3) $\\vec F = \\nabla\\varphi$ なので，線積分は，$C$ の終点と始点での $\\varphi$ の値の差になる．始点($t = 0$)と終点($t = 1$)は' + dm(f'\\vec r(0) = {vt(p0)},\\qquad \\vec r(1) = {vt(p1)}') + 'なので' + dm(f'\\int_{{C}} \\vec F \\cdot d\\vec r = \\varphi{vt(p1)} - \\varphi{vt(p0)} = {f1} - {pn(f0)} = {res}')]
    A = [f'a = {av},\\ b = {bv}', f'\\varphi = {pol(phi)}', str(res)]
    return mk('保存場になる条件とポテンシャル', '標準', st, an(*A), wr(A, [(str(-res), '終点の値から始点の値を引く．'), (str(res + 1), '代入の計算を確かめよう．'), (str(f1 + f0 + (2 if f0 == 0 else 0)), '2つの値の差を求める．')] if len({res, -res, res + 1, f1 + f0 + (2 if f0 == 0 else 0)}) == 4 else [(str(-res), '終点の値から始点の値を引く．'), (str(res + 1), '代入の計算を確かめよう．'), (str(res + 5), '代入の計算を確かめよう．')]), ['(3) 始点と終点での $\\varphi$ の値だけで決まる．'], sol, rng, {'phi': phi, 'cv': [c[0] for c in cv], 'ab': (av, bv), 'res': res})

def g_step(rng):
    if rng.random() < 0.35:
        a, c, m = (rng.randint(1, 4), rng.randint(1, 3), rng.randint(1, 4))
        k = a * m
        w, ct, es, K = (None, str(c), f"e^{{{co(-c, 's')}}}", m)
        lhs, den = (add("y'", co(a, 'y')), f's + {a}')
        ini, G = ('$y(0) = 0$', f'\\dfrac{{1}}{{s({den})}} = \\dfrac{{1}}{{{a}}}\\left(\\dfrac{{1}}{{s}} - \\dfrac{{1}}{{{den}}}\\right)' if a > 1 else f'\\dfrac{{1}}{{s({den})}} = \\dfrac{{1}}{{s}} - \\dfrac{{1}}{{{den}}}')
        g = lambda t: f'1 - e^{{{t}}}'
        gt = g(co(-a, 't'))
        y1 = f'{m}({gt})' if m > 1 else gt
        gsh = f"1 - e^{{{('-' if a == 1 else -a)}(t - {c})}}"
        y2 = ('' if m == 1 else str(m)) + f"\\left(e^{{{a * c}}} - 1\\right)e^{{{co(-a, 't')}}}"
        step = dm(f"y = {('' if m == 1 else m)}\\left({gt}\\right) - {('' if m == 1 else m)}\\left({gsh}\\right)") + dm(f"= {('' if m == 1 else m)}\\left(e^{{{('-' if a == 1 else -a)}(t - {c})}} - e^{{{co(-a, 't')}}}\\right) = {y2}")
        lap = dm(f"sY + {co(a, 'Y')} = F(s)")
        meta = {'kind': 'first', 'a': a, 'c': float(c), 'k': k}
        w3 = [(y1, y1, '$t \\geqq c$ では，引く部分がある．'), (y2, y1, '2つの範囲を取りちがえていないか．'), (y1, '0', '外力がなくなっても，すぐに $0$ にはならない．')]
    else:
        w = rng.choice([1, 2, 3])
        ph = rng.choice([F(1, 2), F(1), F(1), F(3, 2), F(2)])
        c, m = (ph / w, rng.choice([1, 2, 3]))
        k = w * w * m
        ct = fs(c)
        es = f"e^{{-{ct.replace('dfrac', 'frac')} s}}"
        lhs, den = (add("y''", co(w * w, 'y')), f's^{{2}} + {w * w}')
        ini = "$y(0) = 0$，$y'(0) = 0$"
        G = f'\\dfrac{{1}}{{s({den})}} = ' + (f'\\dfrac{{1}}{{{w * w}}}\\left(\\dfrac{{1}}{{s}} - \\dfrac{{s}}{{{den}}}\\right)' if w > 1 else f'\\dfrac{{1}}{{s}} - \\dfrac{{s}}{{{den}}}')
        wt, M = (co(w, 't'), '' if m == 1 else str(m))
        gt = f'1 - \\cos {wt}'
        gsh = f"1 - \\cos {(co(w, '') if w > 1 else '')}\\left(t - {ct}\\right)"
        y1 = f'{m}({gt})' if m > 1 else gt
        sh = {F(1, 2): (f'\\sin {wt}', 1), F(1): (f'-\\cos {wt}', 0), F(3, 2): (f'-\\sin {wt}', -1), F(2): (f'\\cos {wt}', 0)}[ph]
        y2 = {F(1, 2): f'{M}(\\sin {wt} - \\cos {wt})' if m > 1 else f'\\sin {wt} - \\cos {wt}', F(1): f'-{2 * m}\\cos {wt}', F(3, 2): f'-{M}(\\sin {wt} + \\cos {wt})', F(2): '0'}[ph]
        step = dm(f'y = {M}\\left({gt}\\right) - {M}\\left({{{gsh}}}\\right)') + dm(f"= {M}\\left\\{{\\cos {(co(w, '') if w > 1 else '')}\\left(t - {ct}\\right) - \\cos {wt}\\right\\}}") + f"$\\cos {(co(w, '') if w > 1 else '')}\\left(t - {ct}\\right) = \\cos\\left({wt} - {fs(ph)}\\right) = {sh[0]}$ なので" + dm(f'y = {y2}')
        lap = dm(f"s^{{2}}Y + {co(w * w, 'Y')} = F(s)")
        meta = {'kind': 'second', 'w': w, 'c': float(c) * math.pi, 'k': k}
        w3 = [(y1, y1, '$t \\geqq c$ では，引く部分がある．'), (y1, '0' if y2 != '0' else f'\\cos {wt}', '外力がなくなった後の動きを確かめよう．'), (y1, f'-\\cos {wt}' if y2 != f'-\\cos {wt}' else '1', '三角関数の計算を確かめよう．')]
    cas = lambda p, q: f'y = \\left\\{{\\begin{{array}}{{ll}} {p} & (0 \\leqq t < {ct}) \\\\[1ex] {q} & (t \\geqq {ct}) \\end{{array}}\\right.'
    fF = f'\\dfrac{{{k}}}{{s}}\\left(1 - {es}\\right)'
    cp = f'(1 - {es})'
    Y = f"\\dfrac{{{(f'{k}{cp}' if k > 1 else cp[1:-1])}}}{{s({den})}}"
    U = f'U\\left(t - {ct}\\right)'
    k_ = '' if k == 1 else str(k)
    st = f'$f(t)$ を，$0 \\leqq t < {ct}$ のとき $f(t) = {k}$，$t \\geqq {ct}$ のとき $f(t) = 0$ となる関数とする．単位ステップ関数を $U(t)$ とする($t \\geqq 0$ で $U(t) = 1$，$t < 0$ で $U(t) = 0$)．微分方程式' + dm(f'{lhs} = f(t)') + f'を，初期条件 {ini} のもとで解く．$y$ のラプラス変換を $Y(s)$ とする．' + BR + '(1) $f(t)$ を $U(t)$ を使って表し，$f(t)$ のラプラス変換 $F(s)$ を求めよ．' + BR + '(2) $Y(s)$ を求めよ．' + BR + f'(3) $0 \\leqq t < {ct}$ と $t \\geqq {ct}$ に分けて，解 $y$ を求めよ．'
    sol = [f'(1) $t = {ct}$ から後で $1$ になる関数 ${U}$ を引いて，$f(t)$ を表すと' + dm(f'f(t) = {k_}\\left\\{{1 - {U}\\right\\}}' if k > 1 else f'f(t) = 1 - {U}') + f'$\\mathcal{{L}}[1] = \\dfrac{{1}}{{s}}$，$\\mathcal{{L}}\\left[{U}\\right] = \\dfrac{{{es}}}{{s}}$ なので' + dm(f'F(s) = {fF}'), f'(2) 微分方程式の両辺をラプラス変換すると，初期条件より' + lap + dm(f'({den})Y = {fF}') + 'よって' + dm(f'Y = {Y}'), '(3) はじめに，$e^{-cs}$ の形の式がかかっていない部分の逆変換を求める．部分分数に分解すると' + dm(G) + 'なので' + dm(f"{INV(f'\\dfrac{{{k}}}{{s({den})}}')} = {y1}"), f'$e^{{-cs}}$ をかけると，逆変換は「$t$ を $t - c$ におきかえて $U(t - c)$ をかけたもの」になる(第2移動法則)．ここでは $c = {ct}$ なので' + dm(f"y = {y1} - {('' if K_(meta) == 1 else K_(meta))}\\left({{{gsh}}}\\right){U}"), f'$0 \\leqq t < {ct}$ のとき，${U} = 0$ なので' + dm(f'y = {y1}') + f'$t \\geqq {ct}$ のとき，${U} = 1$ なので' + step]
    A = [f'F(s) = {fF}', f'Y(s) = {Y}', cas(y1, y2)]
    return mk('途中で切れる外力と微分方程式', '標準', st, an(*A), wr(A, [(cas(p, q), s) for p, q, s in w3]), [f'(1) $f(t) = {k} \\times \\{{1 - U(t - c)\\}}$ の形になる．', '(3) 第2移動法則を使う．'], sol, rng, meta)

def K_(m):
    return m['k'] // m['a'] if m['kind'] == 'first' else m['k'] // m['w'] ** 2

def f_step(m):
    c = m['c']
    if m['kind'] == 'first':
        a, K = (m['a'], m['k'] / m['a'])
        y = lambda t: K * (1 - math.exp(-a * t)) if t < c else K * (math.exp(a * c) - 1) * math.exp(-a * t)
        T, lab = (c + 3 / a, dfr(F(c).limit_denominator(9)))
    else:
        w, K = (m['w'], m['k'] / m['w'] ** 2)
        y = lambda t: K * (1 - math.cos(w * t)) if t < c else K * (math.cos(w * (t - c)) - math.cos(w * t))
        T, lab = (c + 2 * math.pi / w, fs(F(c / math.pi).limit_denominator(9)))
    ys = [y(T * i / 160) for i in range(161)]
    lo, hi = (min(0, min(ys)), max(ys))
    return chart([{'pts': [(T * i / 160, v) for i, v in enumerate(ys)], 'color': 'blue'}, {'pts': [(c, lo), (c, hi)], 'color': 'gray', 'dash': True}], x='t', xt=[(c, lab)], yt=[(K, dfr(F(K).limit_denominator(9)))], cap='解 $y$ のグラフ．点線の時刻で外力がなくなる')

def g_conv(rng):
    kind = rng.choice(['log', 'sq', 'root', 'sec'])
    k = rng.choice([1, 2, 3, 4, 5])
    E = lambda l, v='t': '' if l == 0 else ex(l, v)
    if kind == 'sec':
        l, b = (rng.choice([0, 0, 1, -1, 2, -2]), rng.choice([1, 2, 3]))
        bt, btau, bts = (co(b, x) for x in ('t', '\\tau', '(t - \\tau)'))
        q = l * l + b * b
        sq = f's^{{2}} + {q}' if l == 0 else f"(s {('-' if l > 0 else '+')} {abs(l)})^{{2}} + {b * b}"
        g = (f'\\dfrac{{1}}{{{b}}}' if b > 1 else '') + E(l) + f'\\sin {bt}'
        f = f'\\dfrac{{{(co(k, E(l)) if l else k)}}}{{\\cos {bt}}}'
        rngt = f'\\left(0 \\leqq t < {fs(F(1, 2 * b))}\\right)'
        cf = F(k, b)
        body = f't\\sin {bt} + ' + (f'\\dfrac{{1}}{{{b}}}' if b > 1 else '') + f'\\cos {bt}\\log(\\cos {bt})'
        why = '' if l == 0 else f"$(s {('-' if l > 0 else '+')} {abs(l)})^{{2}} + {b * b}$ の形に直し，第1移動法則を使うと"
        inte = [dm(f"""y = \\int_{{0}}^{{t}} {(f'\\dfrac{{1}}{{{b}}}' if b > 1 else '')}{(f"e^{{{co(l, '(t - \\tau)')}}}" if l else '')}\\sin {bts} \\cdot \\dfrac{{{(co(k, E(l, '\\tau')) if l else k)}}}{{\\cos {btau}}}\\,d\\tau = {(co(cf, E(l)) if cf != 1 or l else '')}\\int_{{0}}^{{t}} \\dfrac{{\\sin {bts}}}{{\\cos {btau}}}\\,d\\tau"""), f'加法定理より $\\sin {bts} = \\sin {bt}\\cos {btau} - \\cos {bt}\\sin {btau}$ なので' + dm(f'\\int_{{0}}^{{t}} \\dfrac{{\\sin {bts}}}{{\\cos {btau}}}\\,d\\tau = \\sin {bt}\\int_{{0}}^{{t}} d\\tau - \\cos {bt}\\int_{{0}}^{{t}} \\dfrac{{\\sin {btau}}}{{\\cos {btau}}}\\,d\\tau') + dm(f"= t\\sin {bt} - \\cos {bt}\\left[-{(f'\\dfrac{{1}}{{{b}}}' if b > 1 else '')}\\log(\\cos {btau})\\right]_{{0}}^{{t}} = {body}") + f'(${rngt[6:-7]}$ では $\\cos {bt} > 0$ なので，絶対値はいらない．)']
        bad = [body.replace(' + ', ' - ', 1), f't\\sin {bt}', f't\\cos {bt}']
    else:
        l, b = (rng.choice([-3, -2, -1, 1, 2, 3]), 0)
        q = l * l
        sq = f"(s {('-' if l > 0 else '+')} {abs(l)})^{{2}}"
        g = 't' + ex(l)
        rngt = ''
        why = '分母を因数分解して，第1移動法則を使うと'
        head = lambda fr: dm(f"y = \\int_{{0}}^{{t}} (t - \\tau)e^{{{co(l, '(t - \\tau)')}}} \\cdot {fr}\\,d\\tau")
        if kind == 'log':
            f, cf, body = (f'\\dfrac{{{co(k, ex(l))}}}{{1 + t}}', F(k), '(1 + t)\\log(1 + t) - t')
            inte = [head(f"\\dfrac{{{co(k, ex(l, '\\tau'))}}}{{1 + \\tau}}") + dm(f'= {co(k, ex(l))}\\int_{{0}}^{{t}} \\dfrac{{t - \\tau}}{{1 + \\tau}}\\,d\\tau'), '分子を $t - \\tau = (1 + t) - (1 + \\tau)$ と変形すると' + dm('\\int_{0}^{t} \\dfrac{t - \\tau}{1 + \\tau}\\,d\\tau = (1 + t)\\int_{0}^{t} \\dfrac{1}{1 + \\tau}\\,d\\tau - \\int_{0}^{t} d\\tau = (1 + t)\\log(1 + t) - t')]
            bad = ['(1 + t)\\log(1 + t)', '\\log(1 + t) - t', 't\\log(1 + t)']
        elif kind == 'sq':
            f, cf, body = (f'\\dfrac{{{co(k, ex(l))}}}{{(1 + t)^{{2}}}}', F(k), 't - \\log(1 + t)')
            inte = [head(f"\\dfrac{{{co(k, ex(l, '\\tau'))}}}{{(1 + \\tau)^{{2}}}}") + dm(f'= {co(k, ex(l))}\\int_{{0}}^{{t}} \\dfrac{{t - \\tau}}{{(1 + \\tau)^{{2}}}}\\,d\\tau'), '分子を $t - \\tau = (1 + t) - (1 + \\tau)$ と変形すると' + dm('\\int_{0}^{t} \\dfrac{t - \\tau}{(1 + \\tau)^{2}}\\,d\\tau = (1 + t)\\int_{0}^{t} \\dfrac{1}{(1 + \\tau)^{2}}\\,d\\tau - \\int_{0}^{t} \\dfrac{1}{1 + \\tau}\\,d\\tau') + dm('= (1 + t)\\left(1 - \\dfrac{1}{1 + t}\\right) - \\log(1 + t) = t - \\log(1 + t)')]
            bad = ['t + \\log(1 + t)', '\\log(1 + t)', '\\dfrac{t}{1 + t}']
        else:
            k = rng.choice([1, 2, 3, 5, 15, 30])
            f, cf, body = (co(k, ex(l)) + '\\sqrt{t}', F(4 * k, 15), 't^{2}\\sqrt{t}')
            inte = [head(co(k, ex(l, '\\tau')) + '\\sqrt{\\tau}') + dm(f'= {co(k, ex(l))}\\int_{{0}}^{{t}} (t - \\tau)\\sqrt{{\\tau}}\\,d\\tau'), '$\\sqrt{\\tau} = \\tau^{\\frac{1}{2}}$ として積分すると' + dm('\\int_{0}^{t} \\left(t\\tau^{\\frac{1}{2}} - \\tau^{\\frac{3}{2}}\\right)d\\tau = \\left[\\dfrac{2}{3}t\\tau^{\\frac{3}{2}} - \\dfrac{2}{5}\\tau^{\\frac{5}{2}}\\right]_{0}^{t} = \\left(\\dfrac{2}{3} - \\dfrac{2}{5}\\right)t^{\\frac{5}{2}} = \\dfrac{4}{15}t^{2}\\sqrt{t}')]
            bad = ['t\\sqrt{t}', 't^{2}', 't^{3}\\sqrt{t}']
    pre = co(cf, E(l)) if l else '' if cf == 1 else dfr(cf)
    yy = lambda s: f'y = {pre}' + (s if kind == 'root' or not pre else f'\\left\\{{{s}\\right\\}}')
    lhs = add("y''", co(-2 * l, "y'") if l else '', co(q, 'y'))
    den = add('s^{2}', co(-2 * l, 's') if l else '', str(q))
    st = '$f(t)$ を $t \\geqq 0$ で連続な関数とする．微分方程式' + dm(f'{lhs} = f(t)\\quad \\cdots (*)') + "を，初期条件 $y(0) = 0$，$y'(0) = 0$ のもとで解く．" + BR + f"(1) $g(t) = {INV(f'\\dfrac{{1}}{{{den}}}')}$ を求めよ．" + BR + '(2) (1) の $g(t)$ を用いると，(*) の解は $\\displaystyle y = \\int_{0}^{t} g(t - \\tau)f(\\tau)\\,d\\tau$ と表されることを示せ．' + BR + f'(3) $f(t) = {f}$ のとき，解 $y$ を求めよ．' + (f'ただし，${rngt[6:-7]}$ とする．' if rngt else '')
    sol = [f'(1) ' + why + dm(f'\\dfrac{{1}}{{{den}}} = \\dfrac{{1}}{{{sq}}}' if sq != den else f'\\dfrac{{1}}{{{den}}}' + (f' = \\dfrac{{1}}{{{b}}} \\cdot \\dfrac{{{b}}}{{s^{{2}} + {b}^{{2}}}}' if b > 1 else '')) + 'なので' + dm(f'g(t) = {g}'), '(2) $y$，$f(t)$ のラプラス変換を $Y(s)$，$F(s)$ とする．(*) の両辺をラプラス変換すると，初期条件より' + dm(add('s^{2}Y', co(-2 * l, 'sY') if l else '', co(q, 'Y')) + ' = F(s)') + dm(f'Y = \\dfrac{{1}}{{{den}}} \\cdot F(s)') + '(1) より $\\mathcal{L}[g(t)] = ' + f'\\dfrac{{1}}{{{den}}}$ なので' + dm('Y = \\mathcal{L}[g(t)] \\cdot \\mathcal{L}[f(t)]') + '合成積のラプラス変換は，それぞれのラプラス変換の積になるので，逆変換して' + dm('y = g(t) * f(t) = \\int_{0}^{t} g(t - \\tau)f(\\tau)\\,d\\tau'), '(3) (2) の式に代入すると' + inte[0], inte[1], 'よって' + dm(yy(body))]
    A = [f'g(t) = {g}', yy(body)]
    join = lambda t: f'(1)\\ {A[0]},\\quad (3)\\ {t}'
    return mk('合成積で表す微分方程式の解', '標準', st, join(A[1]), [(join(yy(x)), '積分の計算を確かめよう．') for x in bad], ['(2) 積のラプラス逆変換は，合成積になる．', '(3) $\\tau$ で積分するので，$t$ だけの式は積分の外に出せる．'], sol, rng, {'kind': kind, 'l': l, 'b': b, 'k': k})

def g_def(rng):
    kind = rng.choice(['sin', 'cos', 'sin2', 'cos2'])
    a, b = (nz(rng, -4, 4), rng.randint(1, 5))
    S = f"(s {('-' if a > 0 else '+')} {abs(a)})"
    ea, bt, b2 = (ex(a), co(b, 't'), b * b)
    if kind in ('sin', 'cos'):
        tr = f'\\{kind} {bt}'
        F0 = f"\\dfrac{{{(b if kind == 'sin' else 's')}}}{{s^{{2}} + {b2}}}"
        if kind == 'sin':
            r2, r3 = (f"\\dfrac{{{co(2 * b, 's')}}}{{(s^{{2}} + {b2})^{{2}}}}", f'\\dfrac{{{co(2 * b, S)}}}{{\\left\\{{{S}^{{2}} + {b2}\\right\\}}^{{2}}}}')
            d = dm(f'\\mathcal{{L}}[t\\sin {bt}] = -\\dfrac{{d}}{{ds}}\\left(\\dfrac{{{b}}}{{s^{{2}} + {b2}}}\\right) = \\dfrac{{{b} \\cdot 2s}}{{(s^{{2}} + {b2})^{{2}}}} = {r2}')
            bad = [f"\\dfrac{{{co(2 * b, 's')}}}{{\\left\\{{{S}^{{2}} + {b2}\\right\\}}^{{2}}}}", f'\\dfrac{{{co(2 * b, S)}}}{{{S}^{{2}} + {b2}}}', f'-{r3}']
        else:
            r2, r3 = (f'\\dfrac{{s^{{2}} - {b2}}}{{(s^{{2}} + {b2})^{{2}}}}', f'\\dfrac{{{S}^{{2}} - {b2}}}{{\\left\\{{{S}^{{2}} + {b2}\\right\\}}^{{2}}}}')
            d = dm(f'\\mathcal{{L}}[t\\cos {bt}] = -\\dfrac{{d}}{{ds}}\\left(\\dfrac{{s}}{{s^{{2}} + {b2}}}\\right) = -\\dfrac{{(s^{{2}} + {b2}) - s \\cdot 2s}}{{(s^{{2}} + {b2})^{{2}}}} = {r2}')
            bad = [f'\\dfrac{{s^{{2}} - {b2}}}{{\\left\\{{{S}^{{2}} + {b2}\\right\\}}^{{2}}}}', f'\\dfrac{{{S}^{{2}} + {b2}}}{{\\left\\{{{S}^{{2}} + {b2}\\right\\}}^{{2}}}}', f'-{r3}']
        st = '$t \\geqq 0$ で定義された関数 $f(t)$ のラプラス変換を $\\displaystyle F(s) = \\int_{0}^{\\infty} e^{-st}f(t)\\,dt$ とする．次の問いに答えよ．' + BR + '(1) $a$ を定数とするとき，$\\mathcal{L}[e^{at}f(t)] = F(s - a)$ となることを，ラプラス変換の定義から示せ．' + BR + f"(2) $\\mathcal{{L}}[tf(t)] = -F'(s)$ となることを用いて，$\\mathcal{{L}}[t{tr}]$ を求めよ．" + BR + f'(3) $\\mathcal{{L}}[t{ea}{tr}]$ を求めよ．'
        sol = ['(1) 定義の $f(t)$ を $e^{at}f(t)$ におきかえて，指数法則を使うと' + dm('\\mathcal{L}[e^{at}f(t)] = \\int_{0}^{\\infty} e^{-st} \\cdot e^{at}f(t)\\,dt = \\int_{0}^{\\infty} e^{-(s - a)t}f(t)\\,dt') + '最後の積分は，$F(s)$ の定義の $s$ を $s - a$ におきかえたものである．よって' + dm('\\mathcal{L}[e^{at}f(t)] = F(s - a)'), f'(2) $f(t) = {tr}$ とすると' + dm(f'F(s) = {F0}') + 'なので，商の微分公式より' + d, f'(3) (1) の $f(t)$ を $t{tr}$，$a$ を ${a}$ とすると，(2) の $s$ を $s - {pn(a)}$' + (f'，つまり $s + {-a}$' if a < 0 else '') + ' におきかえればよいので' + dm(f'\\mathcal{{L}}[t{ea}{tr}] = {r3}')]
        hint = '(3) (1) と (2) を組み合わせる．'
    else:
        sn = kind == 'sin2'
        tr = f'\\{kind[:3]}^{{2}} {bt}'
        q = 4 * b2
        r2 = f'\\dfrac{{{2 * b2}}}{{s(s^{{2}} + {q})}}' if sn else f'\\dfrac{{s^{{2}} + {2 * b2}}}{{s(s^{{2}} + {q})}}'
        r3 = f'\\dfrac{{{2 * b2}}}{{{S}\\left\\{{{S}^{{2}} + {q}\\right\\}}}}' if sn else f'\\dfrac{{{S}^{{2}} + {2 * b2}}}{{{S}\\left\\{{{S}^{{2}} + {q}\\right\\}}}}'
        bad = [f'\\dfrac{{{2 * b2}}}{{s\\left\\{{{S}^{{2}} + {q}\\right\\}}}}', f'\\dfrac{{{b2}}}{{{S}\\left\\{{{S}^{{2}} + {b2}\\right\\}}}}', f'-{r3}']
        st = "$f(t)$ は $t \\geqq 0$ で微分可能で，$f'(t)$ は連続であるとする．$f(t)$ のラプラス変換を $\\displaystyle F(s) = \\int_{0}^{\\infty} e^{-st}f(t)\\,dt$ とし，$\\displaystyle \\lim_{t \\to \\infty} e^{-st}f(t) = 0$ が成り立つとする．次の問いに答えよ．" + BR + "(1) $\\mathcal{L}[f'(t)] = sF(s) - f(0)$ となることを，ラプラス変換の定義と部分積分を用いて示せ．" + BR + f'(2) $f(t) = {tr}$ の導関数を考えて，(1) を用いて $\\mathcal{{L}}[{tr}]$ を求めよ．' + BR + f'(3) $\\mathcal{{L}}[{ea}{tr}]$ を求めよ．'
        t2 = co(2 * b, 't')
        fp = f"{(co(1 if sn else -1, '') if False else '' if sn else '-')}{('' if b == 1 else b)}\\sin {t2}"
        lf = f"{('' if sn else '-')}\\dfrac{{{2 * b2}}}{{s^{{2}} + {q}}}"
        sol = ["(1) 定義にあてはめて，$e^{-st}$ を微分するほう，$f'(t)$ を積分するほうとして部分積分を行うと" + dm("\\mathcal{L}[f'(t)] = \\int_{0}^{\\infty} e^{-st}f'(t)\\,dt = \\left[e^{-st}f(t)\\right]_{0}^{\\infty} - \\int_{0}^{\\infty} (-s)e^{-st}f(t)\\,dt") + '$\\displaystyle \\lim_{t \\to \\infty} e^{-st}f(t) = 0$ で，$t = 0$ のとき $e^{-st}f(t) = f(0)$ なので' + dm("\\mathcal{L}[f'(t)] = 0 - f(0) + s\\int_{0}^{\\infty} e^{-st}f(t)\\,dt = sF(s) - f(0)"), f'(2) $f(t) = {tr}$ を微分して，2倍角の公式を使うと' + dm(f"f'(t) = {('' if sn else '-')}2 \\cdot {b}\\sin {bt}\\cos {bt} = {fp}") + f'$\\mathcal{{L}}[\\sin {t2}] = \\dfrac{{{2 * b}}}{{s^{{2}} + {q}}}$ なので' + dm(f"\\mathcal{{L}}[f'(t)] = {lf}"), f'また，$f(0) = {(0 if sn else 1)}$ である．(1) より' + dm(f"sF(s){('' if sn else ' - 1')} = {lf}") + ('よって' if sn else f'なので' + dm(f'sF(s) = 1 - \\dfrac{{{2 * b2}}}{{s^{{2}} + {q}}} = \\dfrac{{s^{{2}} + {2 * b2}}}{{s^{{2}} + {q}}}') + 'よって') + dm(f'\\mathcal{{L}}[{tr}] = {r2}'), f'(3) 第1移動法則 $\\mathcal{{L}}[e^{{at}}f(t)] = F(s - a)$ を使う．(2) の $s$ を $s - {pn(a)}$' + (f'，つまり $s + {-a}$' if a < 0 else '') + ' におきかえて' + dm(f'\\mathcal{{L}}[{ea}{tr}] = {r3}')]
        hint = '(3) 第1移動法則を使う．'
    A = [r2, r3]
    return mk('ラプラス変換の公式の証明と利用', '標準', st, an(*A, start=2), wr(A, [(x, '$s$ のおきかえを確かめよう．') for x in bad], start=2), ['(1) 定義の積分の式を書くところから始める．', hint], sol, rng, {'kind': kind, 'a': a, 'b': b})

def g_tvar(rng):
    kind = rng.choice(['one', 'two', 'sinc'])
    a, c = (nz(rng, -4, 4), nz(rng, -5, 6))
    sa = f"s {('-' if a > 0 else '+')} {abs(a)}"
    if kind == 'sinc':
        w, c = (rng.randint(1, 6), rng.randint(1, 6))
        eq, ini, y0 = (add("ty''", "2y'", co(w * w, 'ty')), f'$y(0) = {c}$', c)
        y2 = "-2sY - s^{2}Y' + " + str(c)
        lt = [f'({y2}) + 2(sY - {c}) - {co(w * w, chr(89) + chr(39))} = 0', f"-(s^{{2}} + {w * w})Y' - {c} = 0"]
        de = f"Y' = -\\dfrac{{{c}}}{{s^{{2}} + {w * w}}}"
        yy = f"y = \\dfrac{{{(co(c, '') if c > 1 else '')}\\sin {co(w, 't')}}}{{{co(w, 't')}}}"
        q = F(c, w)
        yy = f"y = \\dfrac{{{('' if q.numerator == 1 else q.numerator)}\\sin {co(w, 't')}}}{{{co(q.denominator, 't')}}}"
        s3 = ["(3) $\\mathcal{L}[ty] = -Y'$ なので，(2) の結果より" + dm(f'\\mathcal{{L}}[ty] = \\dfrac{{{c}}}{{s^{{2}} + {w * w}}}' + (f' = {dfr(q)} \\cdot \\dfrac{{{w}}}{{s^{{2}} + {w}^{{2}}}}' if w > 1 else '')) + '逆変換すると' + dm(f"ty = {co(q, f'\\sin {co(w, chr(116))}')}") + 'よって，$t > 0$ で' + dm(yy) + f'(検算) $t \\to 0$ のとき $y \\to {c}$ となり，初期条件に合う．']
        bad = [f"y = {co(c, f'\\sin {co(w, chr(116))}')}", f"y = \\dfrac{{{(co(c, '') if c > 1 else '')}\\cos {co(w, 't')}}}{{t}}", f"y = {co(c, f't\\sin {co(w, chr(116))}')}"]
        meta = {'kind': kind, 'w': w, 'c': c}
        l3 = f"\\mathcal{{L}}[2y'] = 2(sY - {c})$，$\\mathcal{{L}}[{co(w * w, 'ty')}] = {co(-w * w, chr(89) + chr(39))}"
    else:
        one = kind == 'one'
        y0 = 0
        eq = add("ty''", co(-a, "ty'") if one else f"-({add(co(a, 't'), '1')})y'", co(-a, 'y'))
        ini = f"$y(0) = 0$，$y'(0) = {c}$" if one else f"$y(0) = 0$，$y''(0) = {c}$"
        n = 2 if one else 3
        mid = add(co(a, "(Y + sY')"), '' if one else '-sY', co(-a, 'Y'))
        lt = [f"-2sY - s^{{2}}Y' {('- ' + mid[1:] if mid.startswith('-') else '+ ' + mid)} = 0", f"-s({sa})Y' - {n}sY = 0"]
        de = f"Y' = -\\dfrac{{{n}}}{{{sa}}}Y"
        Yc = f'\\dfrac{{C}}{{({sa})^{{{n}}}}}'
        q = F(c) if one else F(c, 2)
        yy = f"y = {co(q, ('t' if one else 't^{2}') + ex(a))}"
        yc = f'Ct{ex(a)}' if one else f'\\dfrac{{C}}{{2}}t^{{2}}{ex(a)}'
        d = "y'" if one else "y''"
        dv = f"C({add('1', co(a, 't'))}){ex(a)}" if one else f"\\dfrac{{C}}{{2}}\\left({add('2', co(4 * a, 't'), co(a * a, 't^{2}'))}\\right){ex(a)}"
        s3 = ['(3) (2) は変数分離形なので' + dm(f'\\int \\dfrac{{1}}{{Y}}\\,dY = -\\int \\dfrac{{{n}}}{{{sa}}}\\,ds') + dm(f'\\log|Y| = -{n}\\log|{sa}| + c_{{1}}') + 'よって，$C$ を任意定数として' + dm(f'Y = {Yc}') + '逆変換すると' + dm(f'y = {yc}'), f'これを微分すると' + dm(f'{d} = {dv}') + f'なので，${d}(0) = C$ である．初期条件より $C = {c}$ なので' + dm(yy)]
        bad = [f'y = {co(q, ex(a))}', f"y = {co(q, ('t^{2}' if one else 't') + ex(a))}", f"y = {co(q, ('t' if one else 't^{2}') + ex(-a))}"]
        meta = {'kind': kind, 'a': a, 'c': c}
        l3 = ''
    st = '$y$ のラプラス変換を $Y(s)$ とし，$\\mathcal{L}[tf(t)] = -\\dfrac{d}{ds}\\mathcal{L}[f(t)]$ であることを用いて，微分方程式' + dm(f'{eq} = 0\\quad (t > 0)') + f'の，{ini} をみたす解を求める．' + BR + ("(1) $\\mathcal{L}[ty'']$ を $s$，$Y$，$Y'$ で表せ．" if kind == 'sinc' else "(1) $\\mathcal{L}[ty']$，$\\mathcal{L}[ty'']$ を $s$，$Y$，$Y'$ で表せ．") + "ただし，$Y' = \\dfrac{dY}{ds}$ とする．" + BR + "(2) $Y'$ を $s$" + ('' if kind == 'sinc' else '，$Y$') + ' の式で表せ．' + BR + '(3) 解 $y$ を求めよ．'
    r2t = f"-2sY - s^{{2}}Y'" + (f' + {y0}' if y0 else '')
    if kind == 'sinc':
        s1 = f"(1) $\\mathcal{{L}}[y''] = s^{{2}}Y - sy(0) - y'(0) = s^{{2}}Y - {co(c, 's')} - y'(0)$ なので，$y'(0)$ が定数であることに注意して $s$ で微分すると" + dm(f"\\mathcal{{L}}[ty''] = -\\dfrac{{d}}{{ds}}\\left\\{{s^{{2}}Y - {co(c, 's')} - y'(0)\\right\\}} = {r2t}")
        a1 = f"\\mathcal{{L}}[ty''] = {r2t}"
    else:
        s1 = "(1) $y(0) = 0$ より $\\mathcal{L}[y'] = sY$，$\\mathcal{L}[y''] = s^{2}Y - y'(0)$ である．$y'(0)$ は定数なので，積の微分公式より" + dm("\\mathcal{L}[ty'] = -\\dfrac{d}{ds}(sY) = -Y - sY'") + dm(f"\\mathcal{{L}}[ty''] = -\\dfrac{{d}}{{ds}}\\left\\{{s^{{2}}Y - y'(0)\\right\\}} = {r2t}")
        a1 = f"\\mathcal{{L}}[ty'] = -Y - sY',\\ \\mathcal{{L}}[ty''] = {r2t}"
    sol = [s1, '(2) 微分方程式の両辺をラプラス変換する．' + (f'${l3}$ なので' if l3 else '(1) を代入すると') + dm(lt[0]) + '整理すると' + dm(lt[1]) + 'よって' + dm(de)] + s3
    A = [a1, de, yy]
    return mk('係数に t をふくむ微分方程式とラプラス変換', '標準', st, an(*A), wr(A, [(x, '求めた解を，微分方程式に代入して確かめよう．') for x in bad]), ["(1) $\\mathcal{L}[y'']$ の式を $s$ で微分する．"], sol, rng, meta)

_v, _l = ('ベクトル解析', 'ラプラス変換')

VA = [PT('vk_gauss', '発散定理と閉じていない曲面', often(g_gauss, 200), _v), PT('vk_stokes', 'ストークスの定理と円柱・平面の交線', often(g_stokes, 400), _v), PT('vk_hole', 'グリーンの定理と原点を囲む閉曲線', often(g_hole, 60), _v), PT('vk_cons', '保存場になる条件とポテンシャル', often(g_cons, 200), _v)]

LT = with_answer_fig([PT('lk_step', '途中で切れる外力と微分方程式', g_step, _l), PT('lk_conv', '合成積で表す微分方程式の解', g_conv, _l), PT('lk_def', 'ラプラス変換の公式の証明と利用', g_def, _l), PT('lk_tvar', '係数に t をふくむ微分方程式とラプラス変換', often(g_tvar, 60), _l)], {'lk_step': f_step})
