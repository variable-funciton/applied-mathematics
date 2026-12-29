# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import math
import random

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import _ch, trm
from .hen_book2 import PT
from .hen_book4 import fs
from .hen_book7 import jn, lim_
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .lx_book import fac, mt, tr
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .vb_book import add


L = '\\lambda'

PI = '\\pi'

COS2 = {0: F(1), 30: F(3, 4), 45: F(1, 2), 60: F(1, 4), 90: F(0)}

def xy(m2, deg):
    d = deg % 360
    c, s = (math.cos(math.radians(d)), math.sin(math.radians(d)))
    r = min(d % 180, 180 - d % 180)
    x, y = (m2 * COS2[r], m2 * (1 - COS2[r]))
    im = rq(y) if y else ''
    im = 'i' if im == '1' else im + 'i' if im else ''
    return add(('-' if c < 0 else '') + rq(x) if x else '', ('-' if s < 0 else '') + im if im else '')

def pq(a, u=''):
    t = co(a, u) if u else dfr(a)
    return f'\\left({t}\\right)' if a.denominator > 1 else f'({t})' if u or a < 0 else t

def polar(m2, deg):
    t = fs(F(deg, 180))
    r = '' if m2 == 1 else rq(F(m2))
    arg = lambda f: f'\\{f} {t}' if deg >= 0 else f'\\{f}\\left({t}\\right)'
    return f"{r}\\left({arg('cos')} + i{arg('sin')}\\right)"

BASES = [('i', 1, 90), ('-i', 1, -90), ('-1', 1, 180), ('1 + i', 2, 45), ('1 - i', 2, -45), ('-1 + i', 2, 135), ('\\sqrt{3} + i', 4, 30), ('\\sqrt{3} - i', 4, -30), ('1 + \\sqrt{3}i', 4, 60), ('1 - \\sqrt{3}i', 4, -60), ('-1 + \\sqrt{3}i', 4, 120), ('2i', 4, 90)]

AS = [F(2), F(3), F(4), F(5), F(7), F(5, 4), F(5, 3), F(17, 8), F(13, 5)]

def g_cval(rng):
    n = rng.choice([3, 4])
    p2, th = (rng.choice([1, 4, 9]), rng.choice([90, 180, 270])) if n == 3 else (rng.choice([1, 2, 4]), rng.choice([120, 180, 240]))
    if (n, p2, th) in ((3, 1, 270), (4, 2, 120)):
        raise Retry
    m2 = p2 ** n
    w, wa = (xy(F(m2), th), math.isqrt(m2))
    degs = [F(th + 360 * k, n) for k in range(n)]
    zs = [xy(F(p2), int(d)) for d in degs]
    A1 = 'z = ' + jn(zs)
    step = fs(F(2, n), 'k' + PI)
    f, a, neg = (rng.choice(['cos', 'sin']), rng.choice(AS), rng.random() < 0.4)
    s2 = a * a - 1
    s = rq(s2)
    rat = 'sqrt' not in s
    T = dfr(a + F(math.isqrt(s2.numerator), math.isqrt(s2.denominator))) if rat else add(dfr(a), s)
    lT = f'\\log {T}' if rat else f'\\log\\left({T}\\right)'
    aa = -a if neg else a
    base = {('cos', False): f'2n{PI}', ('cos', True): f'(2n + 1){PI}', ('sin', False): f'\\dfrac{{\\pi}}{{2}} + 2n{PI}', ('sin', True): f'-\\dfrac{{\\pi}}{{2}} + 2n{PI}'}[f, neg]
    A2 = f'z = {base} \\pm i{lT}'
    (b, bm, bd), k = (rng.choice(BASES), rng.choice([1, 1, 2, -1]))
    ex = co(k, 'i')
    pb = b if b == 'i' else f'({b})'
    lm = F({1: 0, 2: F(1, 2), 4: 1}[bm])
    lt = fs(lm * abs(k), '\\log 2')
    lp = lt if 'dfrac' in lt else f'({lt})'
    cs = lambda q: '' if not lm else f"\\{{\\cos {lp} {('+' if q > 0 else '-')} i\\sin {lp}\\}}"
    e0 = F(-k * bd, 180)
    ee = lambda q, per=True, sg=1: lim_(f"e^{{{add(fs(q), fs(-2 * k * sg, 'n' + PI) if per else '')}}}".replace('\\dfrac', '\\frac'))
    val = lambda q, c, sg=1: ee(q, True, sg) + cs(c) + ',\\quad \\text{主値は } n = 0 \\text{ のときの値}'
    A3 = val(e0, k)
    st = '$z$ を複素数，$i$ を虚数単位とする．次の問いに答えよ．' + BR + f'(1) $z^{{{n}}} = {w}$ をみたす $z$ をすべて求め，$x + iy$($x$，$y$ は実数)の形で表せ．ただし，三角関数を使わずに表すこと．また，それらを複素平面上に図示せよ．' + BR + f'(2) 複素数の三角関数は' + dm('\\cos z = \\dfrac{e^{iz} + e^{-iz}}{2},\\qquad \\sin z = \\dfrac{e^{iz} - e^{-iz}}{2i}') + f'で定められる．$\\{f} z = {dfr(aa)}$ をみたす $z$ をすべて求めよ．' + BR + '(3) $0$ でない複素数 $\\alpha$ と複素数 $\\beta$ に対して，$\\alpha^{\\beta} = e^{\\beta\\log\\alpha}$ と定める．ここで，$\\log\\alpha = \\log|\\alpha| + i\\arg\\alpha$ であり，偏角 $\\arg\\alpha$ は $2\\pi$ の整数倍だけちがう値をすべて考える．' + f'${pb}^{{{ex}}}$ の値をすべて求めよ．また，その主値($-\\pi < \\arg\\alpha \\leqq \\pi$ としたときの値)を求めよ．'
    r_ = 'r' if p2 != 1 else 'r'
    sol = [f'(1) $z = {r_}(\\cos\\theta + i\\sin\\theta)$($r > 0$，$0 \\leqq \\theta < 2\\pi$)とおく．ド・モアブルの公式より' + dm(f'z^{{{n}}} = r^{{{n}}}(\\cos {n}\\theta + i\\sin {n}\\theta)') + '右辺の数を極形式で表すと' + dm(f'{w} = {polar(m2, th)}'), f'絶対値と偏角をくらべて，$r^{{{n}}} = {wa}$，${n}\\theta = {fs(F(th, 180))} + 2k{PI}$ となる．$r > 0$ なので' + dm(f"r = {rq(F(p2))},\\qquad \\theta = {fs(F(th, 180 * n))} + {step}\\quad (k = {', '.join(map(str, range(n)))})") + f'$k$ に順に代入すると' + ''.join((dm(f'k = {i}:\\quad z = {polar(p2, int(d))} = {z}') for i, (d, z) in enumerate(zip(degs, zs)))) + f'これらは，原点を中心とする半径 ${rq(F(p2))}$ の円周を ${n}$ 等分する点である(参考図)．']
    A_ = dfr(abs(aa))
    if f == 'cos':
        sol.append(f'(2) $e^{{iz}} = t$ とおくと，$e^{{-iz}} = \\dfrac{{1}}{{t}}$ なので，$\\cos z = {dfr(aa)}$ は' + dm(f'\\dfrac{{1}}{{2}}\\left(t + \\dfrac{{1}}{{t}}\\right) = {dfr(aa)}') + '両辺に $2t$ をかけて整理すると' + dm(add('t^{2}', trm(-2 * aa, 't'), '1') + ' = 0') + '解の公式より' + dm(f't = {dfr(aa)} \\pm \\sqrt{{{pq(aa)}^{{2}} - 1}} = {dfr(aa)} \\pm {s}'))
        u, sgn = ('', '-' if neg else '')
    else:
        sol.append(f'(2) $e^{{iz}} = t$ とおくと，$e^{{-iz}} = \\dfrac{{1}}{{t}}$ なので，$\\sin z = {dfr(aa)}$ は' + dm(f'\\dfrac{{1}}{{2i}}\\left(t - \\dfrac{{1}}{{t}}\\right) = {dfr(aa)}') + '両辺に $2it$ をかけて整理すると' + dm(add('t^{2}', co(-2 * aa, 'it'), '-1') + ' = 0') + '解の公式より' + dm(f"t = {co(aa, 'i')} \\pm \\sqrt{{{pq(aa, 'i')}^{{2}} + 1}} = {co(aa, 'i')} \\pm {(s if s != '1' else '')}i"))
        u, sgn = ('i', '-' if neg else '')
    if rat:
        q = F(math.isqrt(s2.numerator), math.isqrt(s2.denominator))
        t1, t2 = (a + q, a - q)
        sol.append(f"つまり，$t = {(co((-1 if neg else 1) * t1, 'i') if u else dfr((-1 if neg else 1) * t1))}$，${(co((-1 if neg else 1) * t2, 'i') if u else dfr((-1 if neg else 1) * t2))}$ である．$\\log {dfr(t2)} = -\\log {dfr(t1)}$ なので，2つの解の絶対値の対数は $\\pm\\log {dfr(t1)}$ とまとめられる．")
    else:
        par = lambda e: f'{sgn}\\left({A_} {e} {s}\\right){u}' if sgn or u else f'{A_} {e} {s}'
        sol.append((f"つまり，$t = {par('+')}$，${par('-')}$ である．" if sgn or u else '') + f'$\\left({A_} + {s}\\right)\\left({A_} - {s}\\right) = 1$ より $\\log\\left({A_} - {s}\\right) = -{lT}$ なので，2つの解の絶対値の対数は $\\pm {lT}$ とまとめられる．')
    arg = {('cos', False): f'正の実数なので，偏角は $2n{PI}$', ('cos', True): f'負の実数なので，偏角は $(2n + 1){PI}$', ('sin', False): f'正の数と $i$ の積なので，偏角は $\\dfrac{{\\pi}}{{2}} + 2n{PI}$', ('sin', True): f'負の数と $i$ の積なので，偏角は $-\\dfrac{{\\pi}}{{2}} + 2n{PI}$'}[f, neg]
    sol.append(f'$t$ は{arg}($n$ は整数)である．' + '$iz = \\log t = \\log|t| + i\\arg t$ なので' + dm(f'iz = \\pm {lT} + ' + (f'{base} i' if f == 'cos' else f'i\\left({base}\\right)')) + '両辺を $i$ でわる．$\\dfrac{1}{i} = -i$ なので，$\\pm$ の順が入れかわるが，2つの解をまとめて' + dm(f'{A2}\\quad (n \\text{{ は整数}})') + f'(実数の範囲では $|\\{f} x| \\leqq 1$ だが，複素数の範囲では $|\\{f} z| > 1$ となる $z$ がある．)')
    th3 = fs(F(bd, 180))
    lo = '' if not lm else fs(lm, '\\log 2')
    logs = add(lo, f"i\\left({add(th3, '2n' + PI)}\\right)")
    absv = rq(F(bm))
    x1 = add(fs(e0), fs(-2 * k, 'n' + PI))
    iL = '' if not lm else fs(lm * k, 'i\\log 2')
    sol.append(f"(3) $\\left|{b}\\right| = {absv}$ で，偏角は ${add(th3, '2n' + PI)}$($n$ は整数)なので" + dm(f'\\log({b}) = {logs or 0}') + ('($\\log \\sqrt{2} = \\dfrac{1}{2}\\log 2$ を使った．)' if bm == 2 else '($\\log 1 = 0$ を使った．)' if bm == 1 else '') + f'これに ${ex}$ をかけると，$i^{{2}} = -1$ より' + dm(f'{ex}\\log({b}) = {add(x1, iL)}') + ('よって' + dm(f'{pb}^{{{ex}}} = {ee(e0)}') + f'値はすべて正の実数で，無数にある．主値は，偏角を ${th3}$ とした $n = 0$ のときの値なので' + dm(ee(e0, False)) if not lm else '$x$，$y$ が実数のとき $e^{x + iy} = e^{x}(\\cos y + i\\sin y)$ なので' + dm(f'{pb}^{{{ex}}} = {ee(e0)}{cs(k)}') + f'主値は，偏角を ${th3}$ とした $n = 0$ のときの値なので' + dm(ee(e0, False) + cs(k))))
    bad = [(val(-e0, k), '$i^{2} = -1$ による負の符号を忘れていないか確かめよう．')]
    if lm:
        bad += [(val(e0, -k), '$e^{iy} = \\cos y + i\\sin y$ の符号を確かめよう．'), (val(-e0, -k), '符号を確かめよう．')]
    else:
        bad += [(val(2 * e0, k), '偏角を確かめよう．'), (val(e0 / 2, k), '偏角を確かめよう．')]
    return mk_('複素数の値と方程式', st, [A1, A2, A3], bad, ['(1) 両辺を極形式で表して，絶対値と偏角をくらべる．', '(2) $e^{iz} = t$ とおくと，$t$ の2次方程式になる．', '(3) まず $\\log\\alpha$ を求める．偏角には $2n\\pi$ をつける．'], sol, rng, {'kind': f, 'n': n, 'p2': p2, 'degs': [int(d) for d in degs], 'zs': zs})

def f_cval(m):
    g = G(W=5.2, H=4)
    g.line((-1.5, 0), (1.5, 0), color='gray').line((0, -1.35), (0, 1.35), color='gray').circ((0, 0), 1, dash=True)
    q = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in m['degs']]
    g.line(*q, q[0], color='blue')
    for (x, y), z in zip(q, m['zs']):
        g.dot((x, y), z, ('right' if x > 0.1 else 'left') if abs(x) > 0.95 else ('above ' if y > 0 else 'below ') + ('right' if x > -0.1 else 'left'))
    return g.text((0, 0), 'O', 'below left')

def cm(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])

def cd(a, b):
    n = b[0] ** 2 + b[1] ** 2
    x, y = cm(a, (b[0], -b[1]))
    return (F(x) / n, F(y) / n)

def sb(a, b):
    return (a[0] - b[0], a[1] - b[1])

def gi(c):
    x, y = map(F, c)
    if not x and (not y):
        return '0'
    D = math.lcm(x.denominator, y.denominator)
    p, q = (int(x * D), int(y * D))
    if D == 1:
        return add(str(p) if p else '', co(q, 'i') if q else '')
    neg = p < 0 and q <= 0 or (p == 0 and q < 0)
    p, q = (-p, -q) if neg else (p, q)
    return ('-' if neg else '') + f"\\dfrac{{{add(str(p) if p else '', co(q, 'i') if q else '')}}}{{{D}}}"

def pint(r):
    p, q = (F(-2 * r[1]), F(2 * r[0]))
    if not p or not q:
        return fs(p) if p else fs(q, '\\pi i') if q else '0'
    D = math.lcm(p.denominator, q.denominator)
    a, b = (int(p * D), int(q * D))
    g = math.gcd(a, b)
    if a < 0 and b < 0:
        g = -g
    top = co(abs(g), PI) + f'({gi((a // g, b // g))})'
    return ('-' if g < 0 else '') + (top if D == 1 else f'\\dfrac{{{top}}}{{{D}}}')

def zm(w):
    return add('z', *[t for t in (str(-w[0]) if w[0] else '', co(-w[1], 'i') if w[1] else '')])

def pz(w):
    return 'z' if w == (0, 0) else f'({zm(w)})'

def par(t):
    return f'({t})' if t.startswith('-') or ' ' in t else t

CENT = [(x, y) for x in range(-3, 4) for y in range(-3, 4) if (x or y) and abs(x) + abs(y) <= 3]

ab = lambda c: math.hypot(*c)

def g_contour(rng):
    kind = rng.choice(['im', 'conj', 'real', 'dbl', 'dbl'])
    al, be = (rng.randint(-3, 3), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
    if math.gcd(al, be) != 1:
        raise Retry
    N = lambda w: (al * w[0] + be, al * w[1])
    num = add(co(al, 'z') if al else '', str(be))
    if kind == 'dbl':
        cand = [(1, 0), (-1, 0), (2, 0), (-2, 0), (0, 1), (0, -1), (0, 2), (0, -2), (3, 0), (-3, 0)]
        a, b = rng.sample(cand, 2)
        d0, S = (a, [b])
        den = f'{pz(a)}^{{2}}{pz(b)}'
    else:
        d0 = (0, 0)
        if kind == 'im':
            c = rng.choice([1, 2, 3])
            S, Q = ([(0, c), (0, -c)], (0, c * c))
        elif kind == 'conj':
            p, q = (rng.choice([-2, -1, 1, 2]), rng.choice([1, 2, 3]))
            if (p, q) == (-2, 2):
                raise Retry
            S, Q = ([(p, q), (p, -q)], (-2 * p, p * p + q * q))
        else:
            a, b = sorted(rng.sample([-3, -2, -1, 1, 2, 3], 2))
            if a == -b:
                raise Retry
            S, Q = ([(a, 0), (b, 0)], (-a - b, a * b))
        qz = add('z^{2}', trm(Q[0], 'z') if Q[0] else '', str(Q[1]))
        den = 'z^{2}' + (f'({qz})' if kind != 'real' else pz(S[0]) + pz(S[1]))
    if any((N(w) == (0, 0) for w in [d0] + S)):
        raise Retry
    res = {}
    for w in S:
        o = [v for v in S if v != w]
        dd = cm(sb(w, d0), sb(w, d0))
        dn = cm(dd, sb(w, o[0])) if o else dd
        res[w] = (cd(N(w), dn), dd, dn, o)
    r0 = (-sum((res[w][0][0] for w in S)), -sum((res[w][0][1] for w in S)))
    if r0 == (0, 0) or any((x.denominator > 12 or abs(x.numerator) > 12 for x in [*r0, *[t for w in S for t in res[w][0]]])):
        raise Retry
    R = {d0: r0, **{w: res[w][0] for w in S}}
    P = [d0] + S
    fz = f'\\dfrac{{{num}}}{{{den}}}'
    cir = {}
    for c in CENT:
        for r in (1, 2, 3, 4):
            ds = [abs(ab(sb(w, c)) - r) for w in P]
            ins = tuple((w for w in P if ab(sb(w, c)) < r))
            if min(ds) > 0.2 and ins and (len(ins) < len(P) or kind == 'dbl'):
                cir.setdefault(ins, []).append((c, r))
    keys = [k for k in cir if not (kind != 'dbl' and k == (d0,))]
    if len(keys) < 2:
        raise Retry
    k1, k2 = sorted(rng.sample(sorted(keys), 2), key=len)
    if kind != 'dbl' and d0 not in k1 + k2:
        raise Retry
    C1, C2 = (rng.choice(cir[k1]), rng.choice(cir[k2]))
    if C1[1] + C2[1] > 6:
        raise Retry
    cz = lambda C: f'|{zm(C[0])}| = {C[1]}'
    tot = lambda ks: (sum((R[w][0] for w in ks)), sum((R[w][1] for w in ks)))
    I1, I2 = (pint(tot(k1)), pint(tot(k2)))
    ms = sorted({w[0] ** 2 + w[1] ** 2 for w in P} - {0})
    mt_ = [rq(F(m)) for m in ms]
    seg = []
    for j in range(len(ms) + 1):
        cond = f'0 < R < {mt_[0]}' if j == 0 else f'{mt_[j - 1]} < R < {mt_[j]}' if j < len(ms) else f'R > {mt_[-1]}'
        seg.append((cond, [w for w in P if w[0] ** 2 + w[1] ** 2 < (ms[j] if j < len(ms) else 10 ** 6)]))
    if kind == 'dbl' and len(ms) < 2:
        raise Retry
    cases = lambda vs: '\\left\\{\\begin{array}{ll} ' + ' \\\\[8pt] '.join((f'{v} & ({c})' for v, (c, _) in zip(vs, seg))) + ' \\end{array}\\right.'
    vs = [pint(tot(w)) for _, w in seg]
    lab = lambda w: f'\\mathrm{{Res}}[f,\\ {gi(w)}]'
    A1 = jn((f'{lab(w)} = {gi(R[w])}' for w in P))
    int_ = lambda c: f'\\int_{{{c}}} f(z)\\,dz'
    st = f'$f(z) = {fz}$ について，次の問いに答えよ．ただし，円はすべて反時計回りに1周するものとし，$i$ は虚数単位とする．' + BR + '(1) $f(z)$ の極をすべて求め，それぞれの位数と留数を求めよ．' + BR + f'(2) 次の積分の値を求めよ．' + BR + f'\u3000(ア) $\\displaystyle {int_(cz(C1))}$\u3000\u3000(イ) $\\displaystyle {int_(cz(C2))}$' + BR + f"(3) $R$ を正の数とし，円 $|z| = R$ は $f(z)$ の極を通らないとする．$\\displaystyle {int_('|z| = R')}$ の値を，$R$ の範囲で場合分けして求めよ．"
    pl = lambda ks: '，'.join((f'${gi(w)}$' for w in ks))
    s = []
    if kind == 'conj':
        s.append(f"(1) ${qz} = 0$ を解くと $z = {-Q[0] // 2} \\pm {('' if S[0][1] == 1 else S[0][1])}i$ なので，極は $z = 0$(2位)と $z = {gi(S[0])}$，${gi(S[1])}$(どちらも1位)である．")
    elif kind == 'im':
        s.append(f'(1) $z^{{2}} + {Q[1]} = {pz(S[0])}{pz(S[1])}$ なので，極は $z = 0$(2位)と $z = {gi(S[0])}$，${gi(S[1])}$(どちらも1位)である．')
    else:
        s.append(f'(1) 分母が $0$ になる点を調べると，極は $z = {gi(d0)}$(2位)と ' + (f'$z = {gi(S[0])}$，${gi(S[1])}$(どちらも1位)である．' if len(S) == 2 else f'$z = {gi(S[0])}$(1位)である．'))
    zt = lambda w: f'\\lim_{{z \\to {gi(w)}}} '
    if kind == 'dbl':
        g = f'\\dfrac{{{num}}}{{{zm(b)}}}'
        cst = N(b)
        ntop = add(co(al, pz(b)) if al else '', f'-({num})' if al else str(-be))
        top2 = gi((-cst[0], -cst[1]))
        d2 = cm(sb(a, b), sb(a, b))
        s.append(f'$z = {gi(a)}$ は2位の極なので，${pz(a)}^{{2}}f(z)$ を1回微分してから極限をとる．商の微分法より' + dm(f"\\left({g}\\right)' = \\dfrac{{{ntop}}}{{{pz(b)}^{{2}}}}" + (f' = \\dfrac{{{top2}}}{{{pz(b)}^{{2}}}}' if ntop != top2 else '')) + 'よって' + dm(f"{lab(a)} = {zt(a)}\\left\\{{{pz(a)}^{{2}}f(z)\\right\\}}'") + dm(f'= \\dfrac{{{top2}}}{{{par(gi(sb(a, b)))}^{{2}}}}' + ('' if abs(d2[0]) == 1 and (not d2[1]) and (gi(sb(a, b)) == '1') else f' = \\dfrac{{{top2}}}{{{gi(d2)}}}') + f' = {gi(R[a])}'))
    else:
        pol = qz if kind != 'real' else pz(S[0]) + pz(S[1])
        dq = add('2z', str(Q[0]) if Q[0] else '')
        tp = f"{(co(al, f'({qz})') if abs(al) != 1 else ('' if al == 1 else '-') + f'({qz})')} - ({num})({dq})" if al else f'{-be}({dq})' if abs(be) != 1 else ('-' if be > 0 else '') + f'({dq})'
        n0, d0_ = (al * Q[1] - be * Q[0], Q[1] ** 2)
        s.append('$z = 0$ は2位の極なので，$z^{2}f(z)$ を1回微分してから極限をとる．' + (f'${pol} = {qz}$ なので，' if kind == 'real' else '') + '商の微分法より' + dm(f"\\left\\{{z^{{2}}f(z)\\right\\}}' = \\left(\\dfrac{{{num}}}{{{qz}}}\\right)'") + dm(f'= \\dfrac{{{tp}}}{{({qz})^{{2}}}}') + '$z \\to 0$ として' + dm(f"{lab(d0)} = {zt(d0)}\\left\\{{z^{{2}}f(z)\\right\\}}' = \\dfrac{{{n0}}}{{{pn(Q[1])}^{{2}}}} = {gi(r0)}"))
    for j, w in enumerate(S):
        rr, dd, dn, o = res[w]
        cx = bool(w[1])
        if kind in ('im', 'conj') and j == 1:
            s.append(f'$f(z)$ の係数はすべて実数なので，$z = {gi(w)}$ での留数は，$z = {gi(S[0])}$ での留数の共役複素数になる．' + dm(f'{lab(w)} = {gi(rr)}'))
            continue
        body = (f'{par(gi(w))}^{{2}}' if d0 == (0, 0) else f'{par(gi(sb(w, d0)))}^{{2}}') + (f' \\cdot {par(gi(sb(w, o[0])))}' if o else '')
        den2 = (pz(d0) + '^{2}' if d0 != (0, 0) else 'z^{2}') + (pz(o[0]) if o else '')
        s.append(f'$z = {gi(w)}$ は1位の極なので' + dm(f'{lab(w)} = {zt(w)}{pz(w)}f(z) = {zt(w)}\\dfrac{{{num}}}{{{den2}}}') + dm(f'= \\dfrac{{{gi(N(w))}}}{{{body}}} = \\dfrac{{{gi(N(w))}}}{{{gi(dn)}}}' + (f' = {gi(rr)}' if dn != (1, 0) and gi(rr) != f'\\dfrac{{{gi(N(w))}}}{{{gi(dn)}}}' else '')) + ('(分母に $i$ があるときは，分母と分子に，分母の共役複素数をかける．)' if dn[1] else ''))
    s.append('(2) 留数定理より，積分の値は，円の内側にある極での留数の和の $2\\pi i$ 倍になる．円の中心から極までの距離と，半径をくらべる．')
    for nm, C, ks, I in (('ア', C1, k1, I1), ('イ', C2, k2, I2)):
        ds = '，'.join((f'$z = {gi(w)}$ までは ${(rq(F(sum((t * t for t in sb(w, C[0]))))) if sb(w, C[0]) != (0, 0) else 0)}$' for w in P))
        t = tot(ks)
        sm = gi(R[ks[0]]) if len(ks) == 1 else ' + '.join((gi(R[w]) if i == 0 or not gi(R[w]).startswith('-') else f'\\left({gi(R[w])}\\right)' for i, w in enumerate(ks)))
        ot = [w for w in P if w not in ks]
        s.append(f"({nm}) 中心は ${gi(C[0])}$，半径は ${C[1]}$ である．中心からの距離は，{ds} なので，内側にある極は {pl(ks)}{(' だけ' if ot else ' のすべて')}である．よって" + dm(f'{int_(cz(C))} = 2\\pi i\\left({sm}\\right)' + (' $$$$ ' if len(ks) > 1 else '') + (f" = 2\\pi i \\cdot {(gi(t) if ' ' not in gi(t) and (not gi(t).startswith('-')) else f'{chr(92)}left({gi(t)}{chr(92)}right)')}" if len(ks) > 1 and any(t) else '') + f' = {I}'))
    s.append('(3) 原点から極までの距離は，' + '，'.join((f'$|{gi(w)}| = {(rq(F(w[0] ** 2 + w[1] ** 2)) if any(w) else 0)}$' for w in P)) + ' である．' + ''.join((BR + f'・${c}$ のとき，内側に' + (f'ある極は {pl(ws)} なので，積分の値は' + dm(f"2\\pi i\\left({' + '.join((gi(R[w]) if i == 0 or not gi(R[w]).startswith('-') else f'{chr(92)}left({gi(R[w])}{chr(92)}right)' for i, w in enumerate(ws)))}\\right)" + (' $$$$ ' if len(ws) > 1 else '') + f' = {v}') if ws else '極はないので，コーシーの積分定理より，積分の値は $0$ である．') for (c, ws), v in zip(seg, vs))) + BR + 'まとめると' + dm(f"{int_('|z| = R')} = {cases(vs)}") + '(すべての極を囲むと $0$ になる．分母の次数が分子の次数より2以上大きい有理関数では，留数の和はいつも $0$ になるので，計算の確かめに使える．)')
    swap = lambda f_: [v if v == '0' else f_(tot(w)) for v, (_, w) in zip(vs, seg)]
    bad = [(cases(swap(lambda t: pint((-t[0], -t[1])))), '留数の符号を確かめよう．'), (cases(swap(lambda t: pint((t[0] / 2, t[1] / 2)))), '留数の和にかけるのは $2\\pi i$ である．'), (cases(vs[:-1] + [pint(R[S[-1]])]), 'すべての極が円の内側にある．留数をすべてたそう．'), (cases(vs[:-1] + [pint((2 * r0[0], 2 * r0[1]))]), 'すべての極が円の内側にある．留数をすべてたそう．')]
    return mk_('積分路と複素積分', st, [A1, f'\\text{{(ア)}}\\ {I1},\\ \\ \\text{{(イ)}}\\ {I2}', cases(vs)], bad, ["(1) 2位の極 $z = a$ での留数は，$\\displaystyle \\lim_{z \\to a} \\left\\{(z - a)^{2}f(z)\\right\\}'$ で求める．", '(2) 円の中心から極までの距離と，半径をくらべる．'], s, rng, {'kind': kind, 'P': [tuple(w) for w in P], 'names': [gi(w) for w in P], 'C': [C1, C2]})

def f_contour(m):
    g = G(W=6.2, H=4.6)
    (c1, r1), (c2, r2) = m['C']
    xs = [c1[0] - r1, c1[0] + r1, c2[0] - r2, c2[0] + r2] + [p[0] for p in m['P']]
    ys = [c1[1] - r1, c1[1] + r1, c2[1] - r2, c2[1] + r2] + [p[1] for p in m['P']]
    g.line((min(xs + [0]) - 0.6, 0), (max(xs + [0]) + 0.6, 0), color='gray').line((0, min(ys + [0]) - 0.6), (0, max(ys + [0]) + 0.6), color='gray')
    for (c, r), s, col, o in ((m['C'][0], 'ア', 'blue', c2), (m['C'][1], 'イ', 'red', c1)):
        g.circ(c, r, color=col)
        d = (c[0] - o[0], c[1] - o[1])
        n = math.hypot(*d) or 1
        d = (d[0] / n, d[1] / n) if any(d) else (0.6, 0.8) if s == 'ア' else (-0.6, 0.8)
        q = (c[0] + r * d[0], c[1] + r * d[1])
        g.text(q, f'\\text{{({s})}}', ('above' if d[1] >= 0.3 else 'below' if d[1] <= -0.3 else '') + (' ' if abs(d[1]) >= 0.3 and abs(d[0]) >= 0.3 else '') + ('right' if d[0] >= 0.3 else 'left' if d[0] <= -0.3 else ''))
    for p, nm in zip(m['P'], m['names']):
        g.dot(p, nm if p != (0, 0) else '\\mathrm{O}', 'above right' if p[1] >= 0 else 'below right')
    return g

EIG = [(-1, 0, 2), (0, 1, 2), (0, 1, 3), (-2, 0, 1), (-1, 0, 3), (0, 2, 3), (-2, 0, 2), (1, 2, 3), (-1, 1, 3), (-2, -1, 1), (-1, 2, 3), (1, 1, 2), (1, 1, 3), (0, 1, 1), (-1, 1, 1), (-2, 1, 1), (1, 2, 2), (-1, -1, 1), (0, 2, 2), (-1, -1, 2), (1, 1, 4)]

@functools.lru_cache(None)
def _ch_bank():
    r, out, seen = (random.Random(20261232), [], {})
    for _ in range(400000):
        a, b, c, d, mu, p, q = (r.randint(-3, 4) for _ in range(7))
        h = (a + d) ** 2 - 4 * (a * d - b * c)
        if 0 in (b, c) or p == q == 0 or h < 0 or (math.isqrt(h) ** 2 != h):
            continue
        ls = tuple(sorted([(a + d - math.isqrt(h)) // 2, (a + d + math.isqrt(h)) // 2, mu]))
        if ls not in EIG or (a, b, c, d, p, q).count(0) > 1 or seen.get(ls, 0) >= 14:
            continue
        e = r.randrange(3)
        i, j = [x for x in range(3) if x != e]
        A = [[0] * 3 for _ in range(3)]
        A[i][i], A[i][j], A[j][i], A[j][j], A[e][e], A[i][e], A[j][e] = (a, b, c, d, mu, p, q)
        if r.random() < 0.5:
            A = tr(A)
        m = next((x for x in ls if ls.count(x) == 2), None)
        if m is not None:
            B, s = ([[A[x][y] - (m if x == y else 0) for y in range(3)] for x in range(3)], next((x for x in ls if x != m)))
            D = [[A[x][y] - (s if x == y else 0) for y in range(3)] for x in range(3)]
            if not any((sum((B[x][t] * D[t][y] for t in range(3))) for x in range(3) for y in range(3))):
                continue
        if any((A == o[0] for o in out)):
            continue
        seen[ls] = seen.get(ls, 0) + 1
        out.append((A, ls, m))
    return out

def cmb(d):
    d = {k: F(v) for k, v in d.items() if v}
    d2 = {}
    for (l, t), v in d.items():
        if t == 0 and l == 0:
            continue
        k = (1, 2) if t == 0 and l == 1 else (1, 1) if t == 1 and l == 1 else (l, t)
        d2[k] = d2.get(k, 0) + v
    d = {k: v for k, v in d2.items() if v}
    if not d:
        return '0'
    D = math.lcm(*[v.denominator for v in d.values()])
    neg = all((v < 0 for v in d.values()))
    out = []
    for (l, t), v in sorted(d.items(), key=lambda x: (x[0][1] == 2, -x[0][1], -abs(x[0][0]), -x[0][0])):
        v = int(v * D) * (-1 if neg else 1)
        if t == 2:
            out.append(str(v))
        elif t == 1:
            out.append(co(v, 'n') if l == 1 else co(v, 'n') + f' \\cdot {pn(l)}^{{n - 1}}')
        else:
            out.append((f'{v} \\cdot ' if abs(v) != 1 else '-' if v < 0 else '') + f'{pn(l)}^{{n}}')
    if out[0].startswith('-') and (k := next((j for j, x in enumerate(out) if not x.startswith('-')), 0)):
        out.insert(0, out.pop(k))
    body = add(*out)
    return ('-' + (f'({body})' if len(out) > 1 and D == 1 else body) if neg and D == 1 else ('-' if neg else '') + f'\\dfrac{{{body}}}{{{D}}}') if D > 1 or neg else body

def lcomb(*ts):
    out = {}
    for c, d in ts:
        for k, v in d.items():
            out[k] = out.get(k, 0) + F(c) * v
    return out

def g_chpow(rng):
    A, ls, m = rng.choice(_ch_bank())
    t, m2, dt = _ch(A)
    dist = m is None
    z = [q.count(0) for q in A] + [q.count(0) for q in tr(A)]
    w = max(range(6), key=lambda x: (z[x], -x))
    if z[w] < 2:
        raise Retry
    e_ = w % 3
    if sum((1 for x in (A[e_] if w < 3 else tr(A)[e_]) if x)) != (1 if A[e_][e_] else 0):
        raise Retry
    wd = f"第{e_ + 1}{('行' if w < 3 else '列')}"
    ix = [i for i in range(3) if i != e_]
    en = lambda i, j: A[i][j] if i != j else f'-{L}' if A[i][i] == 0 else f'{A[i][i]} - {L}'
    B = [[A[i][j] for j in ix] for i in ix]
    t2, d2 = (B[0][0] + B[1][1], B[0][0] * B[1][1] - B[0][1] * B[1][0])
    head = f'({A[e_][e_]} - {L})' if A[e_][e_] else f'(-{L})'
    f = lambda v, one='': add(f'{v}^{{3}}', trm(-t, f'{v}^{{2}}') if t else '', trm(m2, v) if m2 else '', (trm(-dt, one) if one else str(-dt)) if dt else '')
    rhs3 = lambda v: add(trm(t, f'{v}^{{2}}') if t else '', trm(-m2, v) if m2 else '', trm(dt, 'E') if dt else '') or 'O'
    inv = dt != 0
    c4 = (t * t - m2, dt - t * m2, t * dt)
    two = lambda c: add(trm(c[0], 'A^{2}') if c[0] else '', trm(c[1], 'A') if c[1] else '', trm(c[2], 'E') if c[2] else '') or 'O'
    if rhs3('A') == 'O':
        raise Retry
    if inv:
        nn, D = ((1, -t, m2), dt)
        if D < 0:
            nn, D = (tuple((-x for x in nn)), -D)
        q2, a2 = ('$A^{-1}$', f'A^{{-1}} = ' + (two(nn) if D == 1 else f'\\dfrac{{1}}{{{D}}}\\left({two(nn)}\\right)'))
    else:
        q2, a2 = ('$A^{4}$', f'A^{{4}} = {two(c4)}')
    lam = sorted(set(ls))
    pw_ = lambda l: {(l, 0): F(1)}
    P = lambda l: cmb(pw_(l))
    if dist:
        l1, l2, l3 = sorted(ls, key=lambda x: (abs(x), x))
        g2, g3 = (lcomb((F(1, l2 - l1), pw_(l2)), (F(-1, l2 - l1), pw_(l1))), lcomb((F(1, l3 - l1), pw_(l3)), (F(-1, l3 - l1), pw_(l1))))
        an = lcomb((F(1, l3 - l2), g3), (F(-1, l3 - l2), g2))
        bn = lcomb((1, g2), (-(l1 + l2), an))
        r1, r2, r3 = (l1, l2, l3)
    else:
        s_ = next((x for x in ls if x != m))
        l1 = m
        g2 = {(m, 1): F(1)}
        g3 = lcomb((F(1, s_ - m), pw_(s_)), (F(-1, s_ - m), pw_(m)))
        an = lcomb((F(1, s_ - m), g3), (F(-1, s_ - m), g2))
        bn = lcomb((1, g2), (-2 * m, an))
        r1, r2, r3 = (m, m, s_)
    cn = lcomb((1, pw_(l1)), (-l1 * l1, an), (-l1, bn))
    A3 = lambda x, y, z_: f'a_{{n}} = {cmb(x)},\\ b_{{n}} = {cmb(y)},\\ c_{{n}} = {cmb(z_)}'
    mA = mt(A)
    st = f'行列 $A = {mA}$ について，次の問いに答えよ．ただし，$E$ は3次の単位行列，$O$ は零行列とし，次の定理を使ってよい．' + BR + '\u3000**ケーリー・ハミルトンの定理**:$A$ の固有方程式を $\\lambda^{3} + p\\lambda^{2} + q\\lambda + r = 0$ とすると，$A^{3} + pA^{2} + qA + rE = O$ が成り立つ．'.replace('**', '') + BR + '(1) $A$ の固有値をすべて求めよ．' + BR + f'(2) $A^{{3}}$ と {q2} を，それぞれ $A^{{2}}$，$A$，$E$ を用いて表せ．' + BR + '(3) 固有方程式の左辺の $\\lambda$ を $x$ におきかえた3次式を $f(x)$ とし，自然数 $n$ に対して，$x^{n}$ を $f(x)$ でわった余りを $a_{n}x^{2} + b_{n}x + c_{n}$ とする．このとき' + dm('A^{n} = a_{n}A^{2} + b_{n}A + c_{n}E') + 'が成り立つ．$a_{n}$，$b_{n}$，$c_{n}$ を，それぞれ $n$ の式で表せ．'
    rest = list(ls)
    rest.remove(A[e_][e_])
    sq = ''.join((fac(l) for l in rest)) if rest[0] != rest[1] else (L if rest[0] == 0 else fac(rest[0])) + '^{2}'
    sol = [f'(1) {wd}は，対角成分のほかがすべて $0$ なので，$|A - {L} E|$ を{wd}で展開すると' + dm(f"|A - {L} E| = {head}{mt([[en(i, j) for j in ix] for i in ix], 'vmatrix')}") + dm(f"= {head}\\left({add(L + '^{2}', trm(-t2, L) if t2 else '', str(d2) if d2 else '')}\\right) = {head}{sq}") + f'これが $0$ になるので，固有値は ${L} = {jn(map(str, lam))}$ である．' + ('' if dist else f'(${m}$ は2重解)')]
    fx = lambda v: ''.join(((v if l == 0 else fac(l, v)) + ('^{2}' if ls.count(l) == 2 else '') for l in lam))
    sol.append(f'(2) (1) の式の符号を変えて展開すると，固有方程式は' + dm(f'{fx(L)} = {f(L)} = 0') + 'ケーリー・ハミルトンの定理より' + dm(f"{f('A', 'E')} = O") + 'よって' + dm(f"A^{{3}} = {rhs3('A')}"))
    if inv:
        g_ = add('A^{2}', trm(-t, 'A') if t else '', trm(m2, 'E') if m2 else '')
        sol.append(f"また，${f('A', 'E')} = O$ の $E$ の項を右辺に移し，左辺を $A$ でくくると" + dm(f"A\\left({g_}\\right) = {trm(dt, 'E')}") + ('' if dt == 1 else f'両辺を ${dt}$ でわると，' if dt != -1 else '両辺に $-1$ をかけると，') + '$A$ にかけて $E$ になる行列が逆行列なので' + dm(a2))
    else:
        mid = add(trm(t, 'A^{3}') if t else '', trm(-m2, 'A^{2}') if m2 else '', trm(dt, 'A') if dt else '')
        up = add((co(t, f"\\left({rhs3('A')}\\right)") if abs(t) != 1 else ('-' if t < 0 else '') + f"\\left({rhs3('A')}\\right)") if t else '', trm(-m2, 'A^{2}') if m2 else '', trm(dt, 'A') if dt else '')
        sol.append('両辺に $A$ をかけて，もう一度 $A^{3}$ の式を代入すると' + dm(f'A^{{4}} = {mid}' + (f' = {up}' if t else '') + (f' = {two(c4)}' if up != two(c4) else '')))
    quad = lambda l: ' + '.join([]) or add(trm(l * l, 'a_{n}') if l else '', trm(l, 'b_{n}') if l else '', 'c_{n}')
    sol.append(f"(3) $f(x) = {f('x')} = {fx('x')}$ とする．$x^{{n}}$ を $f(x)$ でわった商を $Q(x)$ とすると" + dm('x^{n} = f(x)Q(x) + a_{n}x^{2} + b_{n}x + c_{n}\\quad \\cdots ①') + 'である．($x$ を $A$ に，定数項を $E$ 倍におきかえると，$f(A) = O$ なので，$A^{n} = a_{n}A^{2} + b_{n}A + c_{n}E$ となる．)')
    eqv = lambda l, k: dm(f"{(P(l) if l else '0')} = {quad(l)}\\quad \\cdots {k}")
    lin2 = lambda c: add(trm(c, 'a_{n}') if c else '', 'b_{n}')
    pr = lambda l: f'{pn(l)}^{{n}}' if l not in (0, 1) else str(l)
    one = '($1^{n} = 1$' + ('，$0^{n} = 0$' if 0 in lam else '') + ' を使った．)' if 1 in lam else '($0^{n} = 0$ を使った．)' if 0 in lam else ''
    if dist:
        sol.append(f'$f(x) = 0$ となる $x = {l1}$，${l2}$，${l3}$ を①に代入すると' + eqv(l1, '②') + eqv(l2, '③') + eqv(l3, '④') + one)
        dv = lambda l, a_, b_: (f'{a_} から {b_} をひいて，両辺を ${l - l1}$ でわると' if l - l1 != 1 else f'{a_} から {b_} をひくと') + dm(f"{lin2(l + l1)} = {cmb(g2 if l == l2 else g3)}\\quad \\cdots {('⑤' if l == l2 else '⑥')}")
        sol.append(dv(l2, '③', '②') + dv(l3, '④', '②'))
        k5, last, p2_ = (l1 + l2, '⑥ から ⑤ をひくと', '⑤')
        df = l3 - l2
    else:
        sol.append(f'$f(x) = 0$ となる $x = {m}$，${s_}$ を①に代入すると' + eqv(m, '②') + eqv(s_, '③') + one)
        sol.append(f'式が1つたりないので，①の両辺を $x$ で微分する．' + dm("nx^{n - 1} = f'(x)Q(x) + f(x)Q'(x) + 2a_{n}x + b_{n}") + f"$x = {m}$ は $f(x) = 0$ の2重解なので，$f({m}) = f'({m}) = 0$ である．$x = {m}$ を代入すると" + dm(f'{cmb(g2)} = {lin2(2 * m)}\\quad \\cdots ④'))
        d_ = s_ - m
        sol.append((f'③ から ② をひいて，両辺を ${d_}$ でわると' if d_ != 1 else '③ から ② をひくと') + dm(f'{lin2(s_ + m)} = {cmb(g3)}\\quad \\cdots ⑤'))
        k5, last, p2_, df = (2 * m, '⑤ から ④ をひくと', '④', d_)
    dif = cmb(lcomb((df, an)))
    sol.append(last + dm(f"{trm(df, 'a_{n}')} = {dif}" + (f'\\quad \\text{{より}}\\quad a_{{n}} = {cmb(an)}' if df != 1 else '')) + f'{p2_} に代入して' + dm(f"b_{{n}} = {add(cmb(g2), trm(-k5, 'a_{n}') if k5 else '')}" + (f' = {cmb(bn)}' if k5 else '')) + '② に代入して' + dm(f"c_{{n}} = {add(P(l1), trm(-l1 * l1, 'a_{n}') if l1 else '', trm(-l1, 'b_{n}') if l1 else '') or '0'}" + (f' = {cmb(cn)}' if l1 else '')) + '(検算) $n = 1$ とすると $a_{1} = 0$，$b_{1} = 1$，$c_{1} = 0$，$n = 2$ とすると $a_{2} = 1$，$b_{2} = 0$，$c_{2} = 0$ となり，正しい．')
    neg = lambda d: {k: -v for k, v in d.items()}
    bad = [(A3(an, neg(bn), cn), '$n = 1$ を代入して，$A^{1} = A$ になるか確かめよう．'), (A3(neg(an), bn, cn), '$n = 2$ を代入して，確かめよう．'), (A3(bn, an, cn), '$x^{2}$ の係数と $x$ の係数を取りちがえていないか．'), (A3(neg(an), neg(bn), cn), '$n = 1$ を代入して確かめよう．')]
    return mk_('ケーリー・ハミルトンの定理と行列の n 乗', st, [f'{L} = {jn(map(str, lam))}', f"A^{{3}} = {rhs3('A')},\\ {a2}", A3(an, bn, cn)], bad, ['(1) $0$ の多い行または列で展開する．', '(3) $f(x) = 0$ となる $x$ を代入すると，$a_{n}$，$b_{n}$，$c_{n}$ の連立方程式ができる．'] + ([] if dist else ['(3) 2重解のときは，両辺を微分した式も使う．']), sol, rng, {'kind': 'dist' if dist else 'dbl'})

CX = with_answer_fig([PT('cu_cval', '複素数の累乗根・三角関数の方程式・累乗の値', often(g_cval, 40), '複素関数(編入)'), PT('cu_contour', '積分路と複素積分(2位の極)', often(g_contour, 400), '複素関数(編入)')], {'cu_cval': f_cval, 'cu_contour': f_contour})

EI = [PT('cu_chpow', 'ケーリー・ハミルトンの定理と行列の n 乗', often(g_chpow, 60), '固有値と内積')]
