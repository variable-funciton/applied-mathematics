# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math
import numpy as np

from .ex_core import Retry
from .fig_kit import G, S3, with_answer_fig
from .hen_book import trm
from .hen_book13 import with_situation
from .hen_book2 import PT
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .vb_book import add


nz = lambda rng, a, b: rng.choice([x for x in range(a, b + 1) if x])

PROOF = '\\text{(証明は解説のとおり)}'

def ex(k, v='x'):
    return '' if k == 0 else f'e^{{{co(k, v)}}}'

def xp(n, v='x'):
    return '' if n == 0 else v if n == 1 else f'{v}^{{{n}}}'

def mono(c, n, v='x'):
    c = F(c)
    if n >= 0:
        return trm(c, xp(n, v))
    d = ('' if c.denominator == 1 else str(c.denominator)) + xp(-n, v)
    return ('-' if c < 0 else '') + f'\\dfrac{{{abs(c.numerator)}}}{{{d}}}'

def fw(r, n):
    r = F(r)
    return f'{r}^{{{n}}}' if r.denominator == 1 and r > 0 else f'\\left({dfr(r)}\\right)^{{{n}}}'

def c_lim(rng):
    a, b = (nz(rng, -3, 4), rng.randint(1, 4))
    ax, bx = (co(a, 'x'), co(b, 'x'))
    par = lambda s: f'\\left({s}\\right)'
    o = rng.choice([2, 2, 3])
    sq = lambda c, n: '' if n == 0 else xp(n) if c == 1 else f"({co(c, 'x')})^{{{n}}}"
    if o == 2:
        N = {'exp': (add(ex(a), '-1', co(-a, 'x')), F(a * a, 2), f"e^{{{ax}}} = {add('1', ax, trm(F(a * a, 2), 'x^{2}'))} + \\cdots"), 'cos': (f'1 - \\cos {bx}', F(b * b, 2), f"\\cos {bx} = 1 - {trm(F(b * b, 2), 'x^{2}')} + \\cdots"), 'log': (f'{bx} - \\log(1 + {bx})', F(b * b, 2), f"\\log(1 + {bx}) = {bx} - {trm(F(b * b, 2), 'x^{2}')} + \\cdots"), 'ec': (add(ex(a), f'-\\cos {bx}', co(-a, 'x')), F(a * a + b * b, 2), f"e^{{{ax}}} = {add('1', ax, trm(F(a * a, 2), 'x^{2}'))} + \\cdots,\\qquad \\cos {bx} = 1 - {trm(F(b * b, 2), 'x^{2}')} + \\cdots")}
        k = rng.randint(1, 4)
        kx = co(k, 'x')
        D = {'x2': ('x^{2}', F(1), ''), 'sin': (f'x\\sin {kx}', F(k), f'\\sin {kx} = {kx} - \\cdots'), 'e1': (f'x\\left(e^{{{kx}}} - 1\\right)', F(k), f'e^{{{kx}}} = 1 + {kx} + \\cdots'), 'lg': (f'x\\log(1 + {kx})', F(k), f'\\log(1 + {kx}) = {kx} - \\cdots'), 'co': (f'1 - \\cos {kx}', F(k * k, 2), f"\\cos {kx} = 1 - {trm(F(k * k, 2), 'x^{2}')} + \\cdots")}
    else:
        N = {'sin': (f'{bx} - \\sin {bx}', F(b ** 3, 6), f"\\sin {bx} = {bx} - {trm(F(b ** 3, 6), 'x^{3}')} + \\cdots"), 'atan': (f'{bx} - \\tan^{{-1}} {bx}', F(b ** 3, 3), f"\\tan^{{-1}} {bx} = {bx} - {trm(F(b ** 3, 3), 'x^{3}')} + \\cdots")}
        k = rng.randint(1, 3)
        kx = co(k, 'x')
        D = {'x3': ('x^{3}', F(1), ''), 'xs': (f'x^{{2}}\\sin {kx}', F(k), f'\\sin {kx} = {kx} - \\cdots'), 'xc': (f'x\\left(1 - \\cos {kx}\\right)', F(k * k, 2), f"\\cos {kx} = 1 - {trm(F(k * k, 2), 'x^{2}')} + \\cdots")}
    n, d = (rng.choice(list(N)), rng.choice(list(D)))
    if (n, d) in (('cos', 'co'), ('cos', 'x2'), ('exp', 'e1'), ('log', 'lg')):
        raise Retry
    (nt, nc, ne), (dt, dc, de) = (N[n], D[d])
    v = nc / dc
    if v.denominator > 12 or abs(v) > 30:
        raise Retry
    x_ = f'x^{{{o}}}'
    s = 'マクローリン展開を使う．' + dm(ne) + ('また' + dm(de) if de else '') + 'なので' + dm(f"\\text{{分子}} = {trm(nc, x_)} + \\cdots,\\qquad \\text{{分母}} = {trm(dc, x_)}{(' + ' + chr(92) + 'cdots' if de else '')}") + f'分子と分母を ${x_}$ でわって' + dm(f"\\lim_{{x \\to 0}} \\dfrac{{{nt}}}{{{dt}}} = {dfr(nc) + (f' {chr(92)}div {dfr(dc)} = {dfr(v)}' if dc != 1 else '')}")
    return (f'\\lim_{{x \\to 0}} \\dfrac{{{nt}}}{{{dt}}}', dfr(v), s, (n, d))

def c_int(rng):
    k = rng.choice(['frac', 'frac', 'log', 'part', 'atan'])
    if k == 'frac':
        a, b = rng.sample(range(-5, 6), 2)
        A, B = (nz(rng, -4, 5), nz(rng, -4, 5))
        a, b = sorted((a, b))
        p, q = (A + B, A * b + B * a)
        if p < 0 or (p == 0 and q < 0) or A == B or (not q and (not p)) or ((a, b) == (2, 4)) or (0 in (a, b) and rng.random() < 0.7):
            raise Retry
        lg = lambda c, s: trm(c, f"\\log|{(add('x', str(s)) if s else 'x')}|")
        den, fa = (add('x^{2}', trm(a + b, 'x'), str(a * b)), ''.join((f"({add('x', str(s))})" if s else 'x' for s in (a, b))))
        num = add(trm(p, 'x'), str(q))
        t = lambda c, s: ('-' if c < 0 else '') + f"\\dfrac{{{abs(c)}}}{{{(add('x', str(s)) if s else 'x')}}}"
        r = add(lg(A, a), lg(B, b)) + ' + C'
        l1, l2 = (add('x', str(s)) if s else 'x' for s in (a, b))
        s = '分母を因数分解して，部分分数に分ける．' + dm(f'\\dfrac{{{num}}}{{{fa}}} = \\dfrac{{A}}{{{l1}}} + \\dfrac{{B}}{{{l2}}}') + 'とおき，分母をはらうと' + dm(f'{num} = A({l2}) + B({l1})') + f'$x = {-a}$，$x = {-b}$ を代入して，$A = {A}$，$B = {B}$ となるので' + dm(f'\\int \\dfrac{{{num}}}{{{den}}}\\,dx = \\int \\left({add(t(A, a), t(B, b))}\\right)dx = {r}')
        return (f'\\int \\dfrac{{{num}}}{{{den}}}\\,dx', r, s, k)
    if k == 'log':
        n = rng.choice([2, 3, 4, -2, -3])
        f = f'{xp(n)}\\log x' if n > 0 else f'\\dfrac{{\\log x}}{{{xp(-n)}}}'
        m = n + 1
        r = f'\\dfrac{{1}}{{{m}}}x^{{{m}}}\\log x - \\dfrac{{1}}{{{m * m}}}x^{{{m}}} + C' if m > 0 else f"-\\dfrac{{\\log x}}{{{(xp(-m) if m == -1 else f'{-m}{xp(-m)}')}}} - \\dfrac{{1}}{{{(xp(-m) if m == -1 else f'{m * m}{xp(-m)}')}}} + C"
        g = mono(F(1, m), m)
        first = f'{g}\\log x' if m > 0 else f"-\\dfrac{{\\log x}}{{{('' if m == -1 else -m)}{xp(-m)}}}"
        s = f'${(xp(n) if n > 0 else mono(1, n))}$ を積分し，$\\log x$ を微分する部分積分を使う．' + dm(f'\\int {f}\\,dx = {first} - \\int \\left({g}\\right) \\cdot \\dfrac{{1}}{{x}}\\,dx') + dm(f"= {first} {('-' if m > 0 else '+')} \\int {mono(F(1, abs(m)), m - 1)}\\,dx = {r}")
        return (f'\\int {f}\\,dx', r, s, k)
    if k == 'part':
        a, w = (rng.randint(2, 4), rng.choice(['e', 'sin', 'cos', 'e-']))
        ax = co(a, 'x')
        I = F(1, a)
        if w[0] == 'e':
            a = -a if w == 'e-' else a
            E, I = (ex(a), F(1, a))
            f, u, r = ('x' + E, trm(I, E), add(trm(I, 'x' + E), trm(-I * I, E)) + ' + C')
            s2 = f"{trm(I, 'x' + E)} - \\int \\left({u}\\right)dx"
        elif w == 'sin':
            f, u, r = (f'x\\sin {ax}', f'-\\dfrac{{1}}{{{a}}}\\cos {ax}', f'-\\dfrac{{1}}{{{a}}}x\\cos {ax} + \\dfrac{{1}}{{{a * a}}}\\sin {ax} + C')
            s2 = f'-\\dfrac{{1}}{{{a}}}x\\cos {ax} + \\dfrac{{1}}{{{a}}}\\int \\cos {ax}\\,dx'
        else:
            f, u, r = (f'x\\cos {ax}', f'\\dfrac{{1}}{{{a}}}\\sin {ax}', f'\\dfrac{{1}}{{{a}}}x\\sin {ax} + \\dfrac{{1}}{{{a * a}}}\\cos {ax} + C')
            s2 = f'\\dfrac{{1}}{{{a}}}x\\sin {ax} - \\dfrac{{1}}{{{a}}}\\int \\sin {ax}\\,dx'
        s = f'$x$ を微分し，残りを積分する部分積分を使う(残りの積分は ${u}$)．' + dm(f'\\int {f}\\,dx = {s2} = {r}')
        return (f'\\int {f}\\,dx', r, s, k)
    p, q, c = (nz(rng, -4, 4), rng.randint(1, 5), rng.choice([1, 2, 3]))
    den, l = (add('x^{2}', trm(2 * p, 'x'), str(p * p + q * q)), add('x', str(p)))
    co_ = F(c, q)
    r = trm(co_, f"\\tan^{{-1}} {(f'{chr(92)}dfrac{{{l}}}{{{q}}}' if q > 1 else f'({l})')}") + ' + C'
    s = '分母を平方完成する．' + dm(f"{den} = ({l})^{{2}} + {(q * q if q == 1 else f'{q}^{{2}}')}") + f'$\\displaystyle \\int \\dfrac{{dt}}{{t^{{2}} + a^{{2}}}} = \\dfrac{{1}}{{a}}\\tan^{{-1}} \\dfrac{{t}}{{a}} + C$ で，$t = {l}$，$a = {q}$ とすると' + dm(f'\\int \\dfrac{{{c}}}{{{den}}}\\,dx = {r}')
    return (f'\\int \\dfrac{{{c}}}{{{den}}}\\,dx', r, s, k)

def c_ode(rng):
    k = rng.choice(['lin1', 'lin1', 'lin2', 'lin2', 'sep1', 'sep2'])
    if k == 'lin1':
        p, m, h = (rng.randint(1, 3), rng.randint(0, 2), nz(rng, -2, 3))
        c, v = (h * (p + m + 1), rng.randint(-2, 4))
        C = v - h
        if C == 0 or v == 0 or abs(c) > 12:
            raise Retry
        q = f"y' + {mono(p, -1)[:-1] + '}'}y = {(trm(c, xp(m)) if m else c)}"
        y = lambda C: 'y = ' + add(mono(h, m + 1), mono(C, -p))
        s = f'1階線形微分方程式である．積分因子は $e^{{\\int \\frac{{{p}}}{{x}}\\,dx}} = {xp(p)}$ なので，両辺に ${xp(p)}$ をかけると' + dm(f"\\left({xp(p)}y\\right)' = {trm(c, xp(p + m))}") + dm(f'{xp(p)}y = {mono(h, p + m + 1)} + C') + f'$x = 1$ のとき $y = {v}$ なので，${v} = {h} + C$ より $C = {C}$．よって' + dm(y(C))
        return (q, f'y(1) = {v}', y(C), s, [(y(C + 1), '条件を代入して，定数を確かめよう．'), (y(-C), '定数の符号を確かめよう．'), ('y = ' + add(mono(h, m + 1), str(C)), f'定数 $C$ も ${xp(p)}$ でわる．')], k)
    if k == 'lin2':
        p, r, h = (nz(rng, -3, 4), rng.randint(-3, 3), nz(rng, -3, 3))
        if p + r == 0 or abs(h * (p + r)) > 12:
            raise Retry
        v = rng.randint(-3, 5)
        C, c = (v - h, h * (p + r))
        if C == 0:
            raise Retry
        T = lambda c, r: trm(c, ex(r)) if r else str(c)
        y = lambda C: 'y = ' + add(T(h, r), T(C, -p))
        s = f'1階線形微分方程式である．両辺に積分因子 ${ex(p)}$ をかけると' + dm(f"\\left({ex(p)}y\\right)' = {T(c, p + r)}") + dm(f'{ex(p)}y = {T(h, p + r)} + C') + f'$x = 0$ のとき $y = {v}$ なので，${v} = {h} + C$ より $C = {C}$．よって' + dm(y(C))
        return (add("y'", trm(p, 'y')) + f' = {T(c, r)}', f'y(0) = {v}', y(C), s, [(y(C + 1), '条件を代入して，定数を確かめよう．'), (y(-C), '定数の符号を確かめよう．'), ('y = ' + add(T(h, r), str(C)), f'定数 $C$ にも ${ex(-p)}$ をかける．')], k)
    m, j = (rng.randint(0, 3), rng.randint(1, 4))
    K = j * (m + 1)
    INT = lambda c, m: trm(c, xp(m)) if m else str(c)
    if k == 'sep1':
        c = rng.randint(1, 5)
        sg = rng.choice([1, -1])
        y = lambda c, j: f'y = \\dfrac{{1}}{{{add(str(c), trm(-sg * j, xp(m + 1)))}}}'
        s = '変数分離形である．' + dm(f'\\int \\dfrac{{1}}{{y^{{2}}}}\\,dy = \\int {INT(sg * K, m)}\\,dx') + dm(f'-\\dfrac{{1}}{{y}} = {trm(sg * j, xp(m + 1))} + C') + f'$x = 0$ のとき $y = {dfr(F(1, c))}$ なので $C = {-c}$．よって' + dm(y(c, j))
        return (f"y' = {trm(sg * K, xp(m) + 'y^{2}')}", f'y(0) = {dfr(F(1, c))}', y(c, j), s, [(y(c, -j), '符号を確かめよう．'), (y(c + 1, j), '条件を代入して，定数を確かめよう．'), (y(c, j + 1), '右辺の積分を確かめよう．')], k)
    y = lambda c, j: f'y = \\log\\left({add(trm(j, xp(m + 1)), str(c))}\\right)'
    s = '変数分離形である．' + dm(f'\\int e^{{y}}\\,dy = \\int {INT(K, m)}\\,dx') + dm(f'e^{{y}} = {trm(j, xp(m + 1))} + C') + '$x = 0$ のとき $y = 0$ なので，$e^{0} = C$ より $C = 1$．よって' + dm(y(1, j))
    return (f"y' = {trm(K, xp(m) + 'e^{-y}')}", 'y(0) = 0', y(1, j), s, [(y(2, j), '条件を代入して，定数を確かめよう．'), (y(1, j + 1), '右辺の積分を確かめよう．'), (f"y = {add(trm(j, xp(m + 1)), '1')}", '$e^{y}$ を $y$ に直すのを忘れていないか．')], k)

def c_dbl(rng):
    k = rng.choice(['par', 'tri', 'exp', 'tri2'])
    i, j = rng.choice([(1, 0), (0, 1), (1, 1), (2, 0), (0, 2)])
    f = xp(i) + xp(j, 'y')
    if k == 'exp':
        a, b, c = (rng.randint(1, 4), rng.choice([1, 2, 3]), rng.choice([1, -1, 1]))
        f, E = ('e^{x^{2}}' if c > 0 else 'e^{-x^{2}}', lambda n: f'e^{{{c * n}}}' if c * n != 1 else 'e')
        d = f"$y = 0$，$y = {co(a, 'x')}$，$x = {b}$ で囲まれた領域"
        h = F(a, 2)
        lead = '' if h == 1 else dfr(h)
        v = lead + (f'\\left({E(b * b)} - 1\\right)' if c > 0 else f'\\left(1 - {E(b * b)}\\right)') if lead else f'{E(b * b)} - 1' if c > 0 else f'1 - {E(b * b)}'
        s = f"$D$ は $0 \\leqq x \\leqq {b}$，$0 \\leqq y \\leqq {co(a, 'x')}$ と表せる．先に $y$ で積分すると" + dm(f"\\int_{{0}}^{{{b}}} \\left(\\int_{{0}}^{{{co(a, 'x')}}} {f}\\,dy\\right)dx = \\int_{{0}}^{{{b}}} {co(a, 'x')}{f}\\,dx = \\left[ {trm(h * c, f)} \\right]_{{0}}^{{{b}}} = {v}")
        val = a / 2 * c * (math.exp(c * b * b) - 1)
        w = [(v.replace(E(b * b), E(b * b + 1)), '積分の範囲を確かめよう．'), (('' if 2 * h == 1 else dfr(2 * h)) + v[len(lead):] if lead else '2' + f'\\left({v}\\right)', "$\\left(e^{x^{2}}\\right)' = 2xe^{x^{2}}$ の $2$ を忘れていないか．"), (dfr(3 * h) + (v[len(lead):] if lead else f'\\left({v}\\right)'), '計算を確かめよう．')]
        return (f, d, v, s, w, k, val)
    if k == 'par':
        a = rng.randint(1, 3)
        d = f"放物線 $y = x^{{2}}$ と直線 $y = {co(a, 'x')}$ で囲まれた領域"
        J = j + 1
        v = F(a ** J * F(a) ** (i + J + 1), J * (i + J + 1)) - F(a) ** (i + 2 * J + 1) / (J * (i + 2 * J + 1))
        inn = add(trm(F(a ** J, J), xp(i + J)), trm(-F(1, J), xp(i + 2 * J)))
        s = f"$D$ は $0 \\leqq x \\leqq {a}$，$x^{{2}} \\leqq y \\leqq {co(a, 'x')}$ と表せる．" + dm(f"\\int_{{0}}^{{{a}}} \\left(\\int_{{x^{{2}}}}^{{{co(a, 'x')}}} {f}\\,dy\\right)dx = \\int_{{0}}^{{{a}}} \\left({inn}\\right)dx = {dfr(v)}")
    elif k == 'tri':
        a, b = (rng.randint(1, 3), rng.randint(1, 3))
        d = f"$y = 0$，$y = {co(a, 'x')}$，$x = {b}$ で囲まれた領域"
        J = j + 1
        v = F(a ** J, J) * F(b ** (i + J + 1), i + J + 1)
        s = f"$D$ は $0 \\leqq x \\leqq {b}$，$0 \\leqq y \\leqq {co(a, 'x')}$ と表せる．" + dm(f"\\int_{{0}}^{{{b}}} \\left(\\int_{{0}}^{{{co(a, 'x')}}} {f}\\,dy\\right)dx = \\int_{{0}}^{{{b}}} {trm(F(a ** J, J), xp(i + J))}\\,dx = {dfr(v)}")
    else:
        m, q = (rng.randint(1, 3), rng.randint(1, 2))
        c = (m + 1) * q
        i, j = rng.choice([(1, 0), (0, 1), (1, 1)])
        f = xp(i) + xp(j, 'y')
        d = f"$y = 0$，$y = {('x' if m == 1 else f'{chr(92)}dfrac{{x}}{{{m}}}')}$，$y = {c} - x$ で囲まれた領域"
        P = [F(c), F(-(m + 1))] if i == 0 else [F(c * c, 2), F(-c), F(1 - m * m, 2)]
        P = [F(0)] * j + P
        v = sum((z * F(q) ** (n + 1) / (n + 1) for n, z in enumerate(P)))
        inn = add(*[trm(z, xp(n, 'y')) for n, z in enumerate(P)])
        my = co(m, 'y')
        s = f'$D$ は $0 \\leqq y \\leqq {q}$，${my} \\leqq x \\leqq {c} - y$ と表せるので，先に $x$ で積分すると，1つの式で計算できる．' + dm(f'\\int_{{0}}^{{{q}}} \\left(\\int_{{{my}}}^{{{c} - y}} {f}\\,dx\\right)dy = \\int_{{0}}^{{{q}}} \\left({inn}\\right)dy = {dfr(v)}')
    if v.denominator > 60:
        raise Retry
    w = [(dfr(x), '積分の範囲と計算を確かめよう．') for x in (2 * v, v / 2, v + 1, -v) if x != v]
    return (f, d, dfr(v), s, w, k, float(v))

def g_calc(rng):
    kind = rng.choice(['ode', 'ode', 'dbl'])
    q1, a1, s1, k1 = c_lim(rng)
    q2, a2, s2, k2 = c_int(rng)
    val = None
    if kind == 'ode':
        q, c, a3, s3, bad, k3 = c_ode(rng)
        q3 = f'次の微分方程式を，条件 ${c}$ のもとで解け．' + dm(q)
    else:
        f, d, a3, s3, bad, k3, val = c_dbl(rng)
        q3 = f'$D$ を，{d}とするとき，次の2重積分の値を求めよ．' + dm(f'\\iint_{{D}} {f}\\,dxdy')
    st = '次の問いに答えよ．ただし，$\\log$ は自然対数とする．' + BR + '(1) 次の極限値を求めよ．' + dm(q1) + '(2) 次の不定積分を求めよ．' + dm(q2) + '(3) ' + q3
    return mk_('計算の小問集', st, [a1, a2, a3], bad, ['(1) マクローリン展開か，ロピタルの定理を使う．', '(2) 部分分数分解・部分積分・平方完成のどれを使うかを考える．', '(3) 変数分離形か1階線形かを見分ける．' if kind == 'ode' else '(3) 領域の図をかいて，$x$，$y$ の範囲を不等式で表す．'], ['(1) ' + s1, '(2) ' + s2, '(3) ' + s3], rng, {'kind': kind, 'k': (k1, k2, k3), 'val': val})

Cb = lambda a, b: f'{{}}_{{{a}}}\\mathrm{{C}}_{{{b}}}'

def g_comb(rng):
    kind = rng.choice(['bag', 'bag', 'seq', 'share'])
    if kind == 'bag':
        m, w = rng.choice([(2, 1), (3, 1), (3, 2)])
        a = rng.choice({(2, 1): [3, 4, 6, 7, 8, 9, 10], (3, 1): [2, 3, 4, 5, 6], (3, 2): [7, 8, 9, 10, 11, 12]}[m, w])
        c1, c2 = rng.choice([('白玉', '赤玉'), ('黒玉', '白玉'), ('青玉', '白玉'), ('赤玉', '青玉')])
        pr = lambda n: F(math.comb(a, w) * math.comb(n, m - w), math.comb(a + n, m))
        N = range(2, 60)
        mx = max(map(pr, N))
        best = [n for n in N if pr(n) == mx]
        if best[0] == 2:
            raise Retry
        n0 = rng.choice([n for n in range(2, 25) if n not in best and F(m * a, n + a).denominator in range(2, 13)] or [0])
        if not n0:
            raise Retry
        E = F(m * a, n0 + a)
        den = f'(n + {a})(n + {a - 1})' + (f"(n{(f' + {a - 2}' if a > 2 else '')})" if m == 3 else '')
        num = {(2, 1): f'{2 * a}n', (3, 1): f'{3 * a}n(n - 1)', (3, 2): f'{3 * a * (a - 1)}n'}[m, w]
        pt = f'\\dfrac{{{num}}}{{{den}}}'
        nn = lambda k: 'n' if k == 0 else f"(n {('+' if k > 0 else '-')} {abs(k)})"
        r1, r2 = {(2, 1): ((1, a - 1), (0, a + 1)), (3, 1): ((1, a - 2), (-1, a + 1)), (3, 2): ((1, a - 2), (0, a + 1))}[m, w]
        ra, rb = (nn(r1[0]) + nn(r1[1]), nn(r2[0]) + nn(r2[1]))
        s, u = ((r1[0] + r1[1], r1[0] * r1[1]), (r2[0] + r2[1], r2[0] * r2[1]))
        k, lim = (u[0] - s[0], F(s[1] - u[1], u[0] - s[0]))
        tie = len(best) == 2
        b0 = best[0]
        st = f'袋の中に，{c1}が ${a}$ 個，{c2}が $n$ 個入っている．ただし，$n$ は $2$ 以上の整数とする．この袋から{m}個の玉を同時に取り出すとき，{c1}が{w}個，{c2}が{m - w}個である確率を $p_{{n}}$ とする．次の問いに答えよ．' + BR + '(1) $p_{n}$ を $n$ の式で表せ．' + BR + '(2) $\\dfrac{p_{n + 1}}{p_{n}}$ と $1$ の大小を調べて，$p_{n}$ が最大になる $n$ の値をすべて求めよ．' + BR + f'(3) 取り出した{c1}の個数の期待値が ${dfr(E)}$ になるとき，$n$ の値を求めよ．'
        T = lambda x, y: f'{Cb(x, y)}'
        s1 = '(1) すべての取り出し方は' + dm(f"{Cb('n + ' + str(a), m)} = \\dfrac{{{den}}}{{{math.factorial(m)}}}") + f"通りで，条件にあう取り出し方は，${T(a, w)} \\cdot {T('n', m - w)}$ 通りなので" + dm(f"p_{{n}} = \\dfrac{{{T(a, w)} \\cdot {T('n', m - w)}}}{{{Cb('n + ' + str(a), m)}}} = {pt}")
        up = add('n^{2}', trm(s[0], 'n'), str(s[1]))
        dn = add('n^{2}', trm(u[0], 'n'), str(u[1]))
        s2 = '(2) $p_{n + 1}$ は，(1) の式の $n$ を $n + 1$ におきかえたものなので，約分すると' + dm(f'\\dfrac{{p_{{n + 1}}}}{{p_{{n}}}} = \\dfrac{{{ra}}}{{{rb}}}') + '$\\dfrac{p_{n + 1}}{p_{n}} > 1$ となるのは' + dm(f'{ra} > {rb}') + dm(f'{up} > {dn}') + dm(f'n < {dfr(lim)}') + 'のときである．' + (f'同じように，$n = {b0}$ のとき $p_{{n + 1}} = p_{{n}}$，$n > {b0}$ のとき $p_{{n + 1}} < p_{{n}}$ となるので' + dm(f'\\cdots < p_{{{b0}}} = p_{{{b0 + 1}}} > p_{{{b0 + 2}}} > \\cdots') if tie else f'$n > {dfr(lim)}$ のとき $p_{{n + 1}} < p_{{n}}$ となるので' + dm(f'\\cdots < p_{{{b0}}} > p_{{{b0 + 1}}} > \\cdots')) + f"よって，最大になるのは $n = {'，'.join(map(str, best))}$ のときである．"
        s3 = f'(3) 取り出した{m}個の玉に番号をつけて考えると，どの1個も，{c1}である確率は $\\dfrac{{{a}}}{{n + {a}}}$ である．期待値は{m}個分の和になるので' + dm(f'{m} \\cdot \\dfrac{{{a}}}{{n + {a}}} = {dfr(E)}') + dm(f'n + {a} = {m * a} \\div {dfr(E)} = {n0 + a}') + f'よって，$n = {n0}$ である．'
        A = [pt, f"n = {',{0} '.format(chr(92)).join(map(str, best))}", f'n = {n0}']
        bad = [(f'n = {x}', w_) for x, w_ in ((n0 + a, f'$n + {a}$ の値になっていないか．'), (n0 + 1, '計算を確かめよう．'), (abs(n0 - a) or n0 + 3, '計算を確かめよう．'), (n0 + 2, '計算を確かめよう．')) if x != n0]
        hints = ['(1) すべての取り出し方は ${}_{n + ' + str(a) + '}\\mathrm{C}_{' + str(m) + '}$ 通りである．', '(2) 比が $1$ より大きい間は，$p_{n}$ がふえつづける．', '(3) 期待値は，1個ずつの期待値の和になる．']
        return mk_('組合せの確率と一般の式', st, A, bad, hints, [s1, s2, s3], rng, {'kind': kind, 'v': (m, w, a, n0)})
    if kind == 'seq':
        N, k = rng.choice([(6, 3), (7, 3), (8, 3), (9, 3), (8, 4), (9, 4), (7, 4), (12, 3), (11, 3)])
        c = rng.randint(1, 3)
        od = rng.random() < 0.5
        e = (N + 1) // 2 if od else N // 2
        if e < k or N - c < k or (N, k, c) == (10, 5, 2):
            raise Retry
        nm = '奇数' if od else '偶数'
        big = rng.random() < 0.5
        p1, p2, p3 = (F(math.comb(e, k), math.comb(N, k)), F(1, math.factorial(k)), F(math.comb(N - c, k), math.comb(N, k)))
        ch = ' < '.join((f'a_{{{i + 1}}}' for i in range(k)))
        if big:
            cond, cset = (f'a_{{{k}}} \\leqq {N - c}', f'$1$ から ${N - c}$ まで')
        else:
            cond, cset = (f'a_{{1}} > {c}', f'${c + 1}$ から ${N}$ まで')
        st = f'$1$ から ${N}$ までの番号が1つずつ書かれた ${N}$ 枚のカードがある．この中から1枚ずつ，もとに戻さないで{k}枚のカードを取り出し，出た番号を順に $' + '$，$'.join((f'a_{{{i + 1}}}' for i in range(k))) + f'$ とする．次の確率を求めよ．' + BR + f'(1) {k}枚とも{nm}である確率' + BR + f'(2) ${ch}$ となる確率' + BR + f'(3) ${ch}$ となったとき，${cond}$ である条件つき確率'
        sol = [f'(1) {k}枚の組合せは全部で ${Cb(N, k)} = {math.comb(N, k)}$ 通りある．{nm}のカードは ${e}$ 枚なので，{k}枚とも{nm}になる組合せは ${Cb(e, k)} = {math.comb(e, k)}$ 通りである．よって' + dm(f'\\dfrac{{{Cb(e, k)}}}{{{Cb(N, k)}}} = \\dfrac{{{math.comb(e, k)}}}{{{math.comb(N, k)}}}' + (f' = {dfr(p1)}' if math.gcd(math.comb(e, k), math.comb(N, k)) > 1 else '')), f'(2) 取り出した{k}枚の組合せを1つ決めると，出る順番は ${k}! = {math.factorial(k)}$ 通りあり，どれも同じ確率で起こる．小さい順に出るのは，そのうちの1通りなので' + dm(dfr(p2)), f'(3) 小さい順に並ぶ取り出し方は，{k}枚の組合せと1対1に対応するので，${Cb(N, k)} = {math.comb(N, k)}$ 通りある．このうち ${cond}$ となるのは，{k}枚とも{cset}の ${N - c}$ 枚から選ばれるときなので，${Cb(N - c, k)} = {math.comb(N - c, k)}$ 通りである．よって' + dm(f'\\dfrac{{{Cb(N - c, k)}}}{{{Cb(N, k)}}} = \\dfrac{{{math.comb(N - c, k)}}}{{{math.comb(N, k)}}}' + (f' = {dfr(p3)}' if math.gcd(math.comb(N - c, k), math.comb(N, k)) > 1 else ''))]
        bad = [(dfr(x), w_) for x, w_ in ((p2 * p3, '条件つき確率では，条件が起こる場合の数でわる．'), (F(N - c, N), '1枚だけでなく，すべてのカードの条件を考える．'), (1 - p3, 'どちらの場合を求めるのかを確かめよう．'), (F(1, 2), '場合の数を数えよう．')) if x != p3]
        return mk_('組合せの確率と一般の式', st, [dfr(p1), dfr(p2), dfr(p3)], bad, ['(1) 順番を考えずに，組合せで数えてよい．', f'(2) 同じ{k}枚が出る順番は，何通りあるか．', '(3) 小さい順に並ぶ取り出し方は，組合せと同じ数だけある．'], sol, rng, {'kind': kind, 'v': (N, k, c, od, big)})
    th, un, who = rng.choice([('あめ', '個', '子ども'), ('鉛筆', '本', '学生'), ('みかん', '個', '子ども'), ('ノート', '冊', '学生')])
    N1, M1, K, M = (rng.choice([3, 4]), rng.randint(5, 9), rng.choice([3, 4]), rng.choice([4, 5, 6]))
    x1 = math.comb(M1 + N1 - 1, N1 - 1)
    g2 = '\\dfrac{(n - 1)(n - 2)}{2}' if K == 3 else '\\dfrac{(n - 1)(n - 2)(n - 3)}{6}'
    full = 3 ** M - 3 * 2 ** M + 3
    p3 = F(full, 3 ** M)
    st = '次の問いに答えよ．' + BR + f'(1) 区別のつかない ${M1}$ {un}の{th}を，${N1}$ 人の{who}に分ける．{th}を1{un}ももらわない人がいてもよいとき，分け方は何通りあるか．' + BR + f'(2) $n$ を ${K}$ 以上の整数とする．区別のつかない $n$ {un}の{th}を，${K}$ 人の{who}に，どの人も少なくとも1{un}はもらうように分ける．分け方は何通りあるか．$n$ の式で表せ．' + BR + f'(3) 区別のつく ${M}$ 個の玉を，1個ずつ，A，B，C の3つの箱のどれかに入れる．どの箱に入る確率も等しいとき，空の箱が1つもない確率を求めよ．'
    s1 = f'(1) ${M1}$ 個の○と，人の区切りを表す ${N1 - 1}$ 本の｜を一列に並べる並べ方と，分け方が1対1に対応する．${M1 + N1 - 1}$ か所から，｜をおく ${N1 - 1}$ か所を選ぶので' + dm(f'{Cb(M1 + N1 - 1, N1 - 1)} = {x1}')
    s2 = f'(2) $n$ 個の○を一列に並べると，○と○の間は $n - 1$ か所ある．この中から異なる ${K - 1}$ か所を選んで｜を入れると，どの人も1{un}以上になるので' + dm(f"{Cb('n - 1', K - 1)} = {g2}")
    s3 = f'(3) 玉の入れ方は全部で $3^{{{M}}} = {3 ** M}$ 通りある．' + f'空の箱が2つになる(1つの箱に全部入る)入れ方は $3$ 通り，空の箱がちょうど1つになる入れ方は，空の箱の選び方が3通りで，残りの2つの箱に入れる入れ方が $2^{{{M}}} - 2 = {2 ** M - 2}$ 通りなので' + dm(f'3 \\cdot {2 ** M - 2} = {3 * (2 ** M - 2)}') + '通りである．よって，空の箱がない入れ方は' + dm(f'{3 ** M} - 3 - {3 * (2 ** M - 2)} = {full}') + '通りで，求める確率は' + dm(f'\\dfrac{{{full}}}{{{3 ** M}}} = {dfr(p3)}')
    bad = [(dfr(x), w_) for x, w_ in ((F(3 ** M - 3 * 2 ** M, 3 ** M), '1つの箱に全部入る入れ方を，2回ひいていないか．'), (1 - p3, '空の箱がある確率になっていないか．'), (F(math.comb(M - 1, 2), math.comb(M + 2, 2)), '玉は区別がつくので，(1)，(2) の数え方は使えない．'), (F(6, 3 ** M), '場合の数を数えよう．')) if x != p3 and 0 < x < 1]
    return mk_('組合せの確率と一般の式', st, [f'{x1}\\ \\text{{通り}}', f'{g2}\\ \\text{{通り}}', dfr(p3)], bad, ['(1) ○と区切りの｜を並べる．', '(2) ○と○の間に，区切りの｜を入れる．', '(3) 空の箱がある場合を数えて，全体からひく．'], [s1, s2, s3], rng, {'kind': kind, 'v': (N1, M1, K, M)})

def lin(r, c, s):
    return add(trm(r, s), dfr(c))

def g_walk(rng):
    kind = rng.choice(['ring', 'full', 'two', 'two'])
    if kind == 'ring':
        p = rng.choice([F(3, 4), F(1, 4), F(3, 5), F(2, 5), F(4, 5), F(1, 5), F(5, 6), F(1, 6), F(1, 3)])
        q = 1 - p
        r, c, k = (2 * p * q, p * p + q * q, 2 * p * q - p * p - q * q)
        t, mv = rng.choice([('駒', '駒を1つとなりの場所へ動かす'), ('ロボット', 'ロボットがとなりの場所へ動く')])
        x = lambda m: F(1, 2) + F(1, 2) * k ** m
        st = f'円の形に並んだ4つの場所 A，B，C，D がある(時計回りに，A，B，C，D の順)．はじめ，{t}は A にある．1回の操作では，確率 ${dfr(p)}$ で時計回りに，確率 ${dfr(q)}$ で反時計回りに，{mv}．$2m$ 回の操作のあとで{t}が A にある確率を $x_{{m}}$ とする($m = 0,\\ 1,\\ 2,\\ \\cdots$，$x_{{0}} = 1$)．次の問いに答えよ．' + BR + f'(1) 2回の操作のあとで{t}が A にある確率 $x_{{1}}$ と，C にある確率を求めよ．' + BR + '(2) $x_{m + 1}$ を $x_{m}$ で表せ．' + BR + '(3) $x_{m}$ を $m$ の式で表せ．'
        A3 = lambda s='+', b=k: f"x_{{m}} = \\dfrac{{1}}{{2}} {s} \\dfrac{{1}}{{2}}{fw(b, 'm')}"
        sol = [f'(1) A にもどるのは，時計回りと反時計回りが1回ずつのときで，順番は2通りある．C にあるのは，同じ向きに2回動いたときである．よって' + dm(f'x_{{1}} = 2 \\cdot {dfr(p)} \\cdot {dfr(q)} = {dfr(r)}') + dm(f'\\left({dfr(p)}\\right)^{{2}} + \\left({dfr(q)}\\right)^{{2}} = {dfr(c)}'), f'(2) 1回動くごとに，A・C と B・D が入れかわるので，$2m$ 回のあとでは，A か C にある．A にある確率は $x_{{m}}$，C にある確率は $1 - x_{{m}}$ である．次の2回の操作で，A から A にもどる確率は ${dfr(r)}$，C から A に移る確率は，(1) と同じように考えて ${dfr(c)}$ なので' + dm(f'x_{{m + 1}} = {dfr(r)}x_{{m}} + {dfr(c)}(1 - x_{{m}})') + dm(f"x_{{m + 1}} = {lin(k, c, 'x_{m}')}"), '(3) $\\alpha = ' + lin(k, c, '\\alpha') + '$ を解くと $\\alpha = \\dfrac{1}{2}$ なので，(2) の式は' + dm(f'x_{{m + 1}} - \\dfrac{{1}}{{2}} = {dfr(k)}\\left(x_{{m}} - \\dfrac{{1}}{{2}}\\right)') + f'と変形できる．数列 $\\left\\{{x_{{m}} - \\dfrac{{1}}{{2}}\\right\\}}$ は，はじめの項 $x_{{0}} - \\dfrac{{1}}{{2}} = \\dfrac{{1}}{{2}}$，公比 ${dfr(k)}$ の等比数列なので' + dm(A3())]
        bad = [(A3('-'), '$m = 0$ のとき $1$ になるか確かめよう．'), (A3(b=-k), '公比の符号を確かめよう．'), (A3(b=r), '(2) の式の $x_{m}$ の係数を確かめよう．')]
        if k == -k or r in (k, -k):
            raise Retry
        return mk_('推移の確率', st, [f'x_{{1}} = {dfr(r)},\\ \\text{{C}}: {dfr(c)}', f"x_{{m + 1}} = {lin(k, c, 'x_{m}')}", A3()], bad, ['(1) 2回の動きの組み合わせを書き出す．', '(2) $2m$ 回のあとで A，C のどちらにあるかで，場合を分ける．', '(3) $x_{m + 1} - \\alpha = r(x_{m} - \\alpha)$ の形に変形する．'], sol, rng, {'kind': kind, 'v': (p,)})
    if kind == 'full':
        K, p = rng.choice([(3, F(1, 2)), (3, F(1, 4)), (3, F(1, 5)), (3, F(2, 5)), (3, F(1, 6)), (4, F(1, 3)), (4, F(1, 5)), (4, F(1, 6)), (4, F(1, 8)), (3, F(1, 10)), (4, F(1, 10)), (3, F(3, 8)), (4, F(3, 10))])
        sh, V = {3: ('正三角形 ABC の頂点', 'ABC'), 4: ('正四面体 ABCD の頂点', 'ABCD')}[K]
        stay = 1 - (K - 1) * p
        t = rng.choice(['点P', '虫'])
        r = stay - p
        al = F(1, K)
        x1, x2 = (stay, stay * stay + p * (1 - stay))
        st = f'{t}が，{sh}の上を，1秒ごとに次のように動く．いまいる頂点から，ほかの{K - 1}つの頂点に，それぞれ確率 ${dfr(p)}$ で移' + ('る．' if stay == 0 else f'り，確率 ${dfr(stay)}$ でその場にとどまる．') + f'はじめ，{t}は頂点 A にいる．$n$ 秒後に{t}が頂点 A にいる確率を $x_{{n}}$ とする．次の問いに答えよ．' + BR + '(1) $x_{1}$，$x_{2}$ を求めよ．' + BR + '(2) $x_{n + 1}$ を $x_{n}$ で表せ．' + BR + '(3) $x_{n}$ を $n$ の式で表し，$n \\to \\infty$ のときの極限値を求めよ．'
        X = lambda a, b, r: f"x_{{n}} = {add(dfr(a), trm(b, fw(r, 'n')) if F(b) != 1 else fw(r, 'n'))},\\ \\text{{極限値}}\\ {dfr(a)}"
        sol = [f'(1) はじめは A にいるので' + dm(f'x_{{1}} = {dfr(stay)}') + f'2秒後に A にいるのは，1秒後に A にいてとどまるときと，1秒後にほかの頂点にいて A に移るときなので' + dm(f'x_{{2}} = {dfr(x1)} \\cdot {dfr(stay)} + \\left(1 - {dfr(x1)}\\right) \\cdot {dfr(p)} = {dfr(x2)}'), f'(2) $n$ 秒後に A にいる確率は $x_{{n}}$，ほかの頂点にいる確率は $1 - x_{{n}}$ なので' + dm(f"x_{{n + 1}} = {(dfr(stay) + 'x_{n} + ' if stay else '')}{dfr(p)}(1 - x_{{n}})") + dm(f"x_{{n + 1}} = {lin(r, p, 'x_{n}')}"), f"(3) $\\alpha = {lin(r, p, chr(92) + 'alpha')}$ を解くと $\\alpha = {dfr(al)}$ なので，(2) の式は" + dm(f'x_{{n + 1}} - {dfr(al)} = {dfr(r)}\\left(x_{{n}} - {dfr(al)}\\right)') + f'と変形できる．$x_{{0}} = 1$ なので' + dm(f"x_{{n}} - {dfr(al)} = {dfr(1 - al)}{fw(r, 'n')}") + dm(f"x_{{n}} = {add(dfr(al), trm(1 - al, fw(r, 'n')))}") + f'$\\left|{dfr(r)}\\right| < 1$ なので，$n \\to \\infty$ のとき $x_{{n}} \\to {dfr(al)}$ である．']
        bad = [(X(al, al, r), '$n = 0$ のとき $1$ になるか確かめよう．'), (X(al, 1 - al, -r), '公比の符号を確かめよう．'), (X(F(1, 2), F(1, 2), r), '$\\alpha$ の値を確かめよう．')]
        return mk_('推移の確率', st, [f'x_{{1}} = {dfr(x1)},\\ x_{{2}} = {dfr(x2)}', f"x_{{n + 1}} = {lin(r, p, 'x_{n}')}", X(al, 1 - al, r)], bad, ['(1) 1秒後の場所で場合を分ける．', '(2) $n$ 秒後に A にいるときと，いないときに分ける．', '(3) $x_{n + 1} - \\alpha = r(x_{n} - \\alpha)$ の形に変形する．'], sol, rng, {'kind': kind, 'v': (K, p)})
    a, b = (rng.choice([F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(4, 5), F(5, 6), F(2, 5), F(1, 3)]), rng.choice([F(1, 2), F(1, 3), F(1, 4), F(2, 5), F(1, 5), F(1, 6), F(2, 3)]))
    r = a - b
    if r <= 0 or (a, b) == (F(2, 3), F(1, 4)):
        raise Retry
    al = b / (1 - r)
    P = [F(1)]
    for _ in range(3):
        P.append(r * P[-1] + b)
    if al.denominator > 9 or r.denominator > 10 or P[2].denominator > 100:
        raise Retry
    st0, ev = rng.choice([(f'A，B の2人が卓球をする．1回目は A がサーブをし，2回目からは，その前の回に点を取ったほうがサーブをする．A がサーブをしたとき，A が点を取る確率は ${dfr(a)}$ である．B がサーブをしたとき，A が点を取る確率は ${dfr(b)}$ である．$n$ 回目に A がサーブをする確率を $P_{{n}}$ とする．', ('回目に A がサーブをする', 'A がサーブをする回数')), (f'ある機械は，1日ごとに，運転する日と休む日がある．1日目は運転する．運転した日の次の日に運転する確率は ${dfr(a)}$，休んだ日の次の日に運転する確率は ${dfr(b)}$ である．$n$ 日目に運転する確率を $P_{{n}}$ とする．', ('日目に運転する', '運転する日数')), (f'ある学生は，昼食をA食堂かB食堂のどちらかでとる．1日目はA食堂に行く．A食堂に行った日の次の日にA食堂に行く確率は ${dfr(a)}$，B食堂に行った日の次の日にA食堂に行く確率は ${dfr(b)}$ である．$n$ 日目にA食堂に行く確率を $P_{{n}}$ とする．', ('日目にA食堂に行く', 'A食堂に行く日数'))])
    c = (1 - al) / (1 - r)
    pn_ = f"P_{{n}} = {add(dfr(al), trm(1 - al, fw(r, 'n - 1')))}"
    Et = lambda al, c, r: add(trm(al, 'n'), dfr(c) if c != 1 else '') + f" - {(fw(r, 'n') if c == 1 else trm(c, fw(r, 'n')))}" if c != 1 else add(trm(al, 'n'), '1') + f" - {fw(r, 'n')}"
    E = Et(al, c, r)
    u = ev[0][:2] if ev[0].startswith('日目') else '回目'
    st = st0 + '次の問いに答えよ．' + BR + '(1) $P_{2}$，$P_{3}$ を求めよ．' + BR + '(2) $P_{n + 1}$ を $P_{n}$ で表し，$P_{n}$ を $n$ の式で表せ．' + BR + f'(3) 1{u}から $n$ {u}までに，{ev[1]}の期待値を $n$ の式で表せ．'
    sol = [f'(1) $P_{{1}} = 1$ なので $P_{{2}} = {dfr(a)}$ である．3{u}は，2{u}がどちらであったかで場合を分けて' + dm(f'P_{{3}} = {dfr(a)} \\cdot {dfr(a)} + \\left(1 - {dfr(a)}\\right) \\cdot {dfr(b)} = {dfr(P[2])}'), '(2) (1) と同じように場合を分けると' + dm(f'P_{{n + 1}} = {dfr(a)}P_{{n}} + {dfr(b)}(1 - P_{{n}})') + dm(f"P_{{n + 1}} = {lin(r, b, 'P_{n}')}") + f"$\\alpha = {lin(r, b, chr(92) + 'alpha')}$ を解くと $\\alpha = {dfr(al)}$ なので" + dm(f'P_{{n + 1}} - {dfr(al)} = {dfr(r)}\\left(P_{{n}} - {dfr(al)}\\right)') + f'$P_{{1}} - {dfr(al)} = {dfr(1 - al)}$ なので' + dm(pn_), f'(3) $k$ {u}に起これば $1$，起こらなければ $0$ とする確率変数を $X_{{k}}$ とすると，$E(X_{{k}}) = P_{{k}}$ である．求める期待値は，これらの和なので' + dm(f"P_{{1}} + P_{{2}} + \\cdots + P_{{n}} = {trm(al, 'n')} + {dfr(1 - al)}\\left\\{{1 + {dfr(r)} + \\cdots + {fw(r, 'n - 1')}\\right\\}}") + dm(f"= {trm(al, 'n')} + {dfr(1 - al)} \\cdot \\dfrac{{1 - {fw(r, 'n')}}}{{1 - {dfr(r)}}}") + dm(f'= {E}')]
    bad = [(Et(al, c * 2, r), '$n = 1$ のとき $1$ になるか確かめよう．'), (Et(al, 1 - al, r) if 1 - al != c else Et(al, 3 * c, r), '等比数列の和の公式の分母を確かめよう．'), (trm(al, 'n'), '$P_{n}$ の2つめの項の和も考える．'), (Et(1 - al, c, r), '$\\alpha$ の値を確かめよう．')]
    return mk_('推移の確率', st, [f'P_{{2}} = {dfr(P[1])},\\ P_{{3}} = {dfr(P[2])}', f"P_{{n + 1}} = {lin(r, b, 'P_{n}')},\\ {pn_}", E], bad, [f"(1) 前の{('回' if u == '回目' else '日')}の結果で場合を分ける．", '(2) $P_{n + 1} - \\alpha = r(P_{n} - \\alpha)$ の形に変形する．', '(3) 回数の期待値は，各回の確率の和になる．'], sol, rng, {'kind': kind, 'v': (a, b)})

def g_ode2x(rng):
    kind = rng.choice(['exp', 'x', 'div', 'div'])
    if kind == 'exp':
        a, h = (rng.choice([1, 2, 3, -2, -3]), nz(rng, -3, 3))
        c = 2 * a * h
        if abs(c) > 12:
            raise Retry
        E = ex(a)
        l1, l2 = (add(co(a, 'x'), '1'), add(co(a, 'x'), '-1')) if a > 0 else (add(co(-a, 'x'), '-1'), add(co(-a, 'x'), '1'))
        A1 = f"-({add(co(a, 'x'), '1')})" if a > 0 else f"({add(co(-a, 'x'), '-1')})"
        L0 = add("xy''", A1 + "y'", trm(a, 'y'))
        R = trm(c, 'x^{2}' + E)
        y1 = E
        eq = "xu''" + (f" + ({add(co(a, 'x'), '-1')})" if a > 0 else f" - ({add(co(-a, 'x'), '1')})") + "u'" + f" = {trm(c, 'x^{2}')}"
        s1 = f"(1) $y = {E}$ のとき $y' = {trm(a, E)}$，$y'' = {trm(a * a, E)}$ なので" + dm(f"""{add(trm(a * a, 'x' + E), A1 + f" \\cdot {(trm(a, E) if a > 0 else f'({trm(a, E)})')}", trm(a, E))} = {E}\\left({add(trm(a * a, 'x'), trm(-a * a, 'x'), str(-a), str(a))}\\right) = 0""") + 'となり，①の右辺を $0$ とした方程式をみたす．'
        s2 = f'(2) $y = u{E}$ を微分すると' + dm(f"y' = {E}\\left({add(chr(117) + chr(39), trm(a, 'u'))}\\right),\\qquad y'' = {E}\\left({add(chr(117) + chr(39) * 2, trm(2 * a, chr(117) + chr(39)), trm(a * a, 'u'))}\\right)") + f'①に代入して，両辺を ${E}$ でわると，$u$ の項は消えて' + dm(eq)
        s3 = f"(3) $v = u'$ とおくと，(2) の式は $v$ の1階線形微分方程式になる．両辺を $x$ でわると" + dm(f"v' {('+' if a > 0 else '-')} \\left({abs(a)} {('-' if a > 0 else '+')} \\dfrac{{1}}{{x}}\\right)v = {trm(c, 'x')}") + f'両辺に積分因子 $\\dfrac{{{E}}}{{x}}$ をかけると' + dm(f"\\left(\\dfrac{{{E}}}{{x}}v\\right)' = {trm(c, E)}") + dm(f'\\dfrac{{{E}}}{{x}}v = {trm(2 * h, E)} + C') + dm(f"u' = v = {add(trm(2 * h, 'x'), 'Cx' + ex(-a))}") + f"もう一度積分する．$\\displaystyle \\int x{ex(-a)}\\,dx = {('-' if a > 0 else '')}{('' if a * a == 1 else f'{chr(92)}dfrac{{1}}{{{a * a}}}')}({l1}){ex(-a)}$ なので，定数を $C_{{1}}$，$C_{{2}}$ とおき直すと" + dm(f"u = {add(trm(h, 'x^{2}'), f'C_{{1}}({l1}){ex(-a)}')} + C_{{2}}") + f'$y = u{E}$ なので' + dm(f"y = C_{{1}}({l1}) + {add(f'C_{{2}}{E}', trm(h, 'x^{2}' + E))}")
        Y = lambda h, l, e=E: f"y = C_{{1}}({l}) + {add(f'C_{{2}}{E}', trm(h, 'x^{2}' + e))}"
        A3 = Y(h, l1)
        bad = [(Y(h, l2), '部分積分の符号を確かめよう．'), (Y(2 * h, l1), '最後の積分を確かめよう．'), (Y(-h, l1), '符号を確かめよう．')]
        v = (a, h)
    elif kind == 'x':
        b, h = (rng.choice([1, 2, 3, -1, -2, -3]), nz(rng, -3, 4))
        c = -b * h
        if abs(c) > 12:
            raise Retry
        q = add(co(b, 'x'), '2') if b > 0 else add(co(-b, 'x'), '-2')
        s_, t_ = ('-', '+') if b > 0 else ('+', '-')
        L0 = f"x^{{2}}y'' {s_} x({q})y' {t_} ({q})y"
        R = trm(c, 'x^{3}')
        y1 = 'x'
        up = "u'"
        eq = add("u''", trm(-b, up)) + f' = {c}'
        s1 = "(1) $y = x$ のとき $y' = 1$，$y'' = 0$ なので" + dm(f'x^{{2}} \\cdot 0 {s_} x({q}) \\cdot 1 {t_} ({q}) \\cdot x = 0') + 'となり，①の右辺を $0$ とした方程式をみたす．'
        s2 = '(2) $y = ux$ を微分すると' + dm("y' = u'x + u,\\qquad y'' = u''x + 2u'") + '①に代入すると' + dm(f"x^{{2}}(u''x + 2u') {s_} x({q})(u'x + u) {t_} ({q})ux = {R}") + "整理すると，$u$ の項と $2x^{2}u'$ の項は消えて" + dm(add("x^{3}u''", trm(-b, "x^{3}u'")) + f' = {R}') + '両辺を $x^{3}$ でわって' + dm(eq)
        s3 = f"(3) (2) の式の右辺を $0$ とした方程式の特性方程式は $\\lambda^{{2}} {('-' if b > 0 else '+')} {co(abs(b), chr(92) + 'lambda')} = 0$ で，解は $\\lambda = 0,\\ {b}$ である．右辺が定数で，$\\lambda = 0$ が解なので，特殊解を $u = Ax$ とおくと" + dm(f"{co(-b, 'A')} = {c}\\quad \\text{{より}}\\quad A = {h}") + 'よって' + dm(f"u = C_{{1}} + {add(f'C_{{2}}{ex(b)}', trm(h, 'x'))}") + '$y = ux$ なので' + dm(f"y = C_{{1}}x + {add(f'C_{{2}}x{ex(b)}', trm(h, 'x^{2}'))}")
        Y = lambda h, e, n=2: f"y = C_{{1}}x + {add(f'C_{{2}}{e}', trm(h, xp(n)))}"
        A3 = Y(h, 'x' + ex(b))
        bad = [(Y(-h, 'x' + ex(b)), '特殊解の符号を確かめよう．'), (Y(h, ex(b)), '$u$ に $x$ をかけるのを忘れていないか．'), (Y(h, 'x' + ex(-b)), '特性方程式の解を確かめよう．')]
        v = (b, h)
    if kind != 'div':
        st = '$x > 0$ で，微分方程式' + dm(f'{L0} = {R}\\qquad \\cdots ①') + 'を考える．次の問いに答えよ．' + BR + f'(1) $y = {y1}$ は，①の右辺を $0$ とした方程式の解であることを示せ．' + BR + f'(2) $y = u{y1}$($u$ は $x$ の関数)とおくとき，$u$ がみたす微分方程式を求めよ．' + BR + '(3) ①の一般解を求めよ．ただし，$C_{1}$，$C_{2}$ を任意定数とする．' + ("$u' = v$ とおいてよい．" if kind == 'exp' else '')
        return mk_('係数が x の式の2階の微分方程式', st, [PROOF, eq, A3], bad, ["(1) $y'$，$y''$ を求めて代入する．", "(2) 積の微分で $y'$，$y''$ を求めて代入する．$u$ の項は消える．", "(3) (2) の式には $u$ がなく，$u'$ と $u''$ だけがある．"], [s1, s2, s3], rng, {'kind': kind, 'v': v})
    w, sg, h = (rng.randint(1, 4), rng.choice([1, -1]), rng.choice([0, 1, -1, 2, 3, -2]))
    k = sg * w * w
    c = k * h
    m = h + rng.choice([x for x in range(-6, 7) if x and (x % w == 0 or rng.random() < 0.3)])
    if (k, h) == (-4, 0) or abs(c) > 30 or m == 0:
        raise Retry
    q = add("xy''", "2y'", trm(k, 'xy')) + f" = {(trm(c, 'x') if c else 0)}"
    eq = add("u''", trm(k, 'u')) + f" = {(trm(c, 'x') if c else 0)}"
    wx = co(w, 'x')
    d = m - h
    if sg > 0:
        U = add(f'C_{{1}}\\cos {wx}', f'C_{{2}}\\sin {wx}', trm(h, 'x'))
        Y2 = add(f'\\dfrac{{C_{{1}}\\cos {wx} + C_{{2}}\\sin {wx}}}{{x}}', str(h) if h else '')
        C = F(d, w)
        fr = lambda C: ('-' if C < 0 else '') + f"\\dfrac{{{('' if abs(C.numerator) == 1 else abs(C.numerator))}\\sin {wx}}}{{{('' if C.denominator == 1 else C.denominator)}x}}"
        s3 = f'$x \\to +0$ のとき，$\\dfrac{{\\cos {wx}}}{{x}}$ は限りなく大きくなり，$\\dfrac{{\\sin {wx}}}{{x}} \\to {w}$ である．よって，極限値をもつのは $C_{{1}} = 0$ のときで' + dm(f"\\lim_{{x \\to +0}} y = {add(co(w, 'C_{2}'), str(h) if h else '')} = {m}\\quad \\text{{より}}\\quad C_{{2}} = {dfr(C)}")
        hom = f'$u = C_{{1}}\\cos {wx} + C_{{2}}\\sin {wx}$'
    else:
        U = add(f'C_{{1}}{ex(w)}', f'C_{{2}}{ex(-w)}', trm(h, 'x'))
        Y2 = add(f'\\dfrac{{C_{{1}}{ex(w)} + C_{{2}}{ex(-w)}}}{{x}}', str(h) if h else '')
        C = F(d, 2 * w)
        fr = lambda C: ('-' if C < 0 else '') + (f"\\dfrac{{{('' if abs(C.numerator) == 1 else abs(C.numerator))}\\left({ex(w)} - {ex(-w)}\\right)}}{{{('' if C.denominator == 1 else C.denominator)}x}}" if abs(C.numerator) != 1 else f"\\dfrac{{{ex(w)} - {ex(-w)}}}{{{('' if C.denominator == 1 else C.denominator)}x}}")
        s3 = f'$x \\to +0$ のとき，分母は $0$ に近づくので，極限値をもつには，分子の極限 $C_{{1}} + C_{{2}}$ が $0$，つまり $C_{{2}} = -C_{{1}}$ でなければならない．このとき，ロピタルの定理より' + dm(f'\\lim_{{x \\to +0}} \\dfrac{{C_{{1}}\\left({ex(w)} - {ex(-w)}\\right)}}{{x}} = \\lim_{{x \\to +0}} C_{{1}}\\left({trm(w, ex(w))} + {trm(w, ex(-w))}\\right) = {2 * w}C_{{1}}') + 'なので' + dm(f"{add(f'{2 * w}C_{{1}}', str(h) if h else '')} = {m}\\quad \\text{{より}}\\quad C_{{1}} = {dfr(C)}")
        hom = f'$u = C_{{1}}{ex(w)} + C_{{2}}{ex(-w)}$'
    Z = lambda C, h: 'y = ' + add(fr(C), str(h) if h else '')
    st = '$x > 0$ で，微分方程式' + dm(f'{q}\\qquad \\cdots ①') + 'を考える．次の問いに答えよ．' + BR + '(1) $y = \\dfrac{u}{x}$($u$ は $x$ の関数)とおくとき，$u$ がみたす微分方程式を求めよ．' + BR + '(2) ①の一般解を求めよ．ただし，$C_{1}$，$C_{2}$ を任意定数とする．' + BR + f'(3) ①の解のうち，$\\displaystyle \\lim_{{x \\to +0}} y = {m}$ となるものを求めよ．'
    sol = ['(1) $u = xy$ なので，両辺を $x$ で2回微分すると' + dm("u' = y + xy',\\qquad u'' = 2y' + xy''") + "①の左辺の $xy'' + 2y'$ は $u''$，$xy$ は $u$ なので" + dm(eq), '(2) (1) の式の右辺を $0$ とした方程式の一般解は，' + hom + '($C_{1}$，$C_{2}$ は任意定数)である．' + (f"特殊解を $u = Ax$ とおいて代入すると，${co(k, 'A')} = {c}$ より $A = {h}$ なので" + dm(f'u = {U}') if h else '') + '$y = \\dfrac{u}{x}$ なので' + dm(f'y = {Y2}'), '(3) ' + s3 + 'したがって' + dm(Z(C, h))]
    bad = [(Z(-C, h), '定数の符号を確かめよう．'), (Z(2 * C, h), '極限値の計算を確かめよう．'), (Z(C, h + 1), '条件の極限値になるか確かめよう．'), (Z(3 * C, h), '計算を確かめよう．')]
    return mk_('係数が x の式の2階の微分方程式', st, [eq, f'y = {Y2}', Z(C, h)], bad, ['(1) $u = xy$ を2回微分してみる．', '(2) $u$ の式は，定数係数の2階線形微分方程式である．', '(3) 分母が $0$ に近づくので，分子も $0$ に近づかなければならない．'], sol, rng, {'kind': kind, 'v': (w, sg, h, m)})

def g_curveode(rng):
    kind = rng.choice(['icept', 'icept', 'orth', 'orth', 'dist', 'area'])
    if kind == 'icept':
        w = rng.choice(['x', 'x2', 'y', 'xy'])
        k, b = (nz(rng, -3, 4), rng.randint(1, 5))
        base = '$x > 0$ の範囲にある曲線 $C:\\ y = f(x)$ がある．$C$ の上の点 $\\mathrm{P}(x,\\ y)$ における接線と $y$ 軸との交点を $\\mathrm{Q}$ とする．どの点 $\\mathrm{P}$ でも，$\\mathrm{Q}$ の $y$ 座標は，'
        if w == 'y':
            k = rng.choice([2, 3, -1, -2, F(1, 2), 4])
            cond = f'$\\mathrm{{P}}$ の $y$ 座標の ${dfr(k)}$ 倍に等しい．'
            e = 1 - F(k)
            ode = f"y' = {('-' if e < 0 else '')}\\dfrac{{{('' if abs(e.numerator) == 1 else abs(e.numerator))}y}}{{{('' if e.denominator == 1 else e.denominator)}x}}"
            Y = lambda b, e: 'y = ' + (f"{('' if b == 1 else b)}\\sqrt{{x}}" if e == F(1, 2) else mono(b, int(e)))
            rhs, t = (trm(k, 'y'), f"y - xy' = {trm(k, 'y')}")
            s3 = '(3) (2) は変数分離形である．' + dm(f"\\int \\dfrac{{1}}{{y}}\\,dy = \\int {('-' if e < 0 else '')}\\dfrac{{{abs(e.numerator)}}}{{{('' if e.denominator == 1 else e.denominator)}x}}\\,dx") + dm(f"\\log|y| = {trm(e, chr(92) + 'log x')} + c") + dm(f"y = C{(chr(92) + 'sqrt{x}' if e == F(1, 2) else xp(int(e)) if e > 0 else '')}" if e > 0 else f'y = \\dfrac{{C}}{{{xp(-int(e))}}}') + f'点 $(1,\\ {b})$ を通るので，$C = {b}$ である．よって'
            Y3 = Y(b, e)
            bad = [(Y(b, 1 - e) if e != F(1, 2) and 1 - e != e else f'y = {b}x^{{2}}', '(2) の式の係数を確かめよう．'), (Y(b + 1, e), '通る点を代入して確かめよう．'), ('y = ' + mono(b, int(-e)) if e.denominator == 1 else f'y = {b}x', '指数を確かめよう．')]
        else:
            cond = {'x': f'$\\mathrm{{P}}$ の $x$ 座標の ${k}$ 倍に等しい．', 'x2': f'$\\mathrm{{P}}$ の $x$ 座標の2乗の ${k}$ 倍に等しい．', 'xy': f'$\\mathrm{{P}}$ の $x$ 座標と $y$ 座標の積の ${k}$ 倍に等しい．'}[w]
            if k == 1:
                cond = cond.replace('の $1$ 倍', '')
            rhs = trm(k, {'x': 'x', 'x2': 'x^{2}', 'xy': 'xy'}[w])
            t = f"y - xy' = {rhs}"
            ode = {'x': f"y' - \\dfrac{{1}}{{x}}y = {-k}", 'x2': f"y' - \\dfrac{{1}}{{x}}y = {trm(-k, 'x')}", 'xy': f"y' = \\left({add(chr(92) + 'dfrac{1}{x}', str(-k))}\\right)y"}[w]
            if w == 'x':
                Y = lambda b, k: f"y = {add(co(b, 'x') if b else '', trm(-k, chr(120) + chr(92) + 'log x'))}"
                s3 = f'(3) 1階線形微分方程式である．両辺に積分因子 $\\dfrac{{1}}{{x}}$ をかけると' + dm(f"\\left(\\dfrac{{y}}{{x}}\\right)' = {mono(-k, -1)}") + dm(f"\\dfrac{{y}}{{x}} = {trm(-k, chr(92) + 'log x')} + C") + f'点 $(1,\\ {b})$ を通るので，$C = {b}$ である．よって'
            elif w == 'x2':
                Y = lambda b, k: 'y = ' + add(trm(-k, 'x^{2}'), trm(b + k, 'x'))
                s3 = f'(3) 1階線形微分方程式である．両辺に積分因子 $\\dfrac{{1}}{{x}}$ をかけると' + dm(f"\\left(\\dfrac{{y}}{{x}}\\right)' = {-k}") + dm(f"\\dfrac{{y}}{{x}} = {trm(-k, 'x')} + C") + f'点 $(1,\\ {b})$ を通るので，${b} = {-k} + C$ より $C = {b + k}$ である．よって'
                if b + k == 0:
                    raise Retry
            else:
                Y = lambda b, k: 'y = ' + trm(b, f"xe^{{{add(str(k), trm(-k, 'x'))}}}")
                s3 = '(3) (2) は変数分離形である．' + dm(f"\\int \\dfrac{{1}}{{y}}\\,dy = \\int \\left({add(chr(92) + 'dfrac{1}{x}', str(-k))}\\right)dx") + dm(f"\\log|y| = {add(chr(92) + 'log x', trm(-k, 'x'))} + c") + dm(f'y = Cx{ex(-k)}') + f"点 $(1,\\ {b})$ を通るので，${b} = Ce^{{{-k}}}$ より $C = {trm(b, f'e^{{{k}}}')}$ である．よって"
            Y3 = Y(b, k)
            bad = [(Y(b, -k), '符号を確かめよう．'), (Y(b + 1, k), '通る点を代入して確かめよう．'), (Y(b, k + 1) if k != -1 else Y(b, k - 1), '(2) の式の係数を確かめよう．')]
            if w == 'x2' and b == k:
                raise Retry
        st = base + cond + '次の問いに答えよ．' + BR + "(1) $\\mathrm{Q}$ の $y$ 座標を，$x$，$y$，$y'$ を用いて表せ．" + BR + "(2) $y$ がみたす微分方程式を，$y'$ について解いた形か，1階線形微分方程式の形で表せ．" + BR + f'(3) $C$ が点 $(1,\\ {b})$ を通るとき，$C$ の方程式を求めよ．'
        sol = ['(1) 接線の上の点を $(X,\\ Y)$ とすると，接線の方程式は' + dm("Y - y = y'(X - x)") + '$X = 0$ を代入して' + dm("Y = y - xy'"), '(2) 条件は' + dm(t) + '整理すると' + dm(ode), s3 + dm(Y3)]
        return mk_('曲線の条件から作る微分方程式', st, ["y - xy'", ode, Y3], bad, ['(1) 接線の方程式を，$(x,\\ y)$ とは別の文字 $(X,\\ Y)$ で書く．', '(2) (1) の式を，条件の式に等しいとおく．', '(3) 変数分離形か1階線形微分方程式になる．'], sol, rng, {'kind': kind, 'w': w, 'v': (float(k), b)})
    if kind == 'orth':
        w = rng.choice(['pow', 'sq', 'ell'])
        a, b = rng.choice([(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (3, 1), (2, 3)])
        if w == 'pow':
            m = rng.choice([2, 3, 4, -1, -2])
            fam = 'y = ' + (co(1, 'c' + xp(m)) if m > 0 else f'\\dfrac{{c}}{{{xp(-m)}}}')
            o1, o2 = (f"y' = {('-' if m < 0 else '')}\\dfrac{{{('' if abs(m) == 1 else abs(m))}y}}{{x}}", f"y' = {('' if m < 0 else '-')}\\dfrac{{x}}{{{('' if abs(m) == 1 else abs(m))}y}}")
            q = f"y' = {('c' if m == 1 else str(m) + 'c' + xp(m - 1) if m > 0 else '-' + chr(92) + 'dfrac{' + ('' if m == -1 else str(-m)) + 'c}{' + xp(1 - m) + '}')}"
            el = f"$c = {('yx' if m == -1 else 'yx^{%d}' % -m if m < 0 else chr(92) + 'dfrac{y}{' + xp(m) + '}')}$"
            P, Q = (1, m)
        elif w == 'sq':
            m = rng.choice([1, 3])
            fam = f'y^{{2}} = c{xp(m)}'
            o1 = f"y' = \\dfrac{{{('' if m == 1 else m)}y}}{{2x}}"
            o2 = f"y' = -\\dfrac{{2x}}{{{('' if m == 1 else m)}y}}"
            q = f"2yy' = {('c' if m == 1 else '3cx^{2}')}"
            el = f'$c = \\dfrac{{y^{{2}}}}{{{xp(m)}}}$'
            P, Q = (2, m)
        else:
            m = rng.choice([2, 3, 4])
            fam = f'x^{{2}} + {m}y^{{2}} = c'
            o1, o2 = (f"y' = -\\dfrac{{x}}{{{m}y}}", f"y' = \\dfrac{{{m}y}}{{x}}")
            q = f"2x + {2 * m}yy' = 0"
            el = ''
            P = Q = None
        dom = '$x > 0$，$y > 0$ の範囲で，$c$ を正の定数とする曲線の集まり'
        st = dom + dm(f'{fam}\\qquad \\cdots ①') + 'を考える($c$ の値を変えると，いろいろな曲線になる)．次の問いに答えよ．' + BR + '(1) ①の両辺を $x$ で微分し，$c$ を消去して，①のすべての曲線がみたす微分方程式を求めよ．' + BR + '(2) ①のどの曲線とも直交する(交点での接線が垂直に交わる)曲線がみたす微分方程式を求めよ．' + BR + f'(3) ①のどの曲線とも直交する曲線のうち，点 $({a},\\ {b})$ を通るものの方程式を求めよ．'
        s1 = '(1) ①の両辺を $x$ で微分すると' + dm(q) + (f'①から {el} なので，代入して' if el else "$y'$ について解くと") + dm(o1)
        s2 = "(2) 垂直に交わる2直線の傾きの積は $-1$ なので，求める曲線の $y'$ は，(1) の右辺の逆数に $-1$ をかけたものになる．" + dm(o2)
        if w == 'ell':
            C = F(b, a ** m)
            T = lambda C, m: 'y = ' + mono(C, m)
            A3 = T(C, m)
            s3 = '(3) (2) は変数分離形である．' + dm(f'\\int \\dfrac{{1}}{{y}}\\,dy = \\int \\dfrac{{{m}}}{{x}}\\,dx') + dm(f'\\log y = {m}\\log x + C_{{0}}\\quad \\text{{つまり}}\\quad y = Cx^{{{m}}}') + f'点 $({a},\\ {b})$ を通るので，$C = {dfr(C)}$ である．よって'
            bad = [(T(C, m + 1), '指数を確かめよう．'), (T(C + 1, m), '通る点を代入して確かめよう．'), (f'x^{{2}} + {m}y^{{2}} = {a * a + m * b * b}', 'もとの曲線の集まりの1つになっていないか．')]
        else:
            K = P * a * a + Q * b * b
            T = lambda P, Q, K: add(trm(P, 'x^{2}'), trm(Q, 'y^{2}')) + f' = {K}'
            A3 = T(P, Q, K)
            l = '' if abs(m) == 1 else abs(m)
            s3 = '(3) (2) は変数分離形である．' + dm(f"\\int {l}y\\,dy = {('' if m < 0 else '-')}\\int {('2x' if P == 2 else 'x')}\\,dx") + '両辺を積分し，両辺を2倍して移項すると' + dm(add('x^{2}', trm(Q, 'y^{2}')) + ' = C' if P == 1 else add('2x^{2}', trm(Q, 'y^{2}')) + ' = C') + f"点 $({a},\\ {b})$ を通るので，$C = {add(trm(P * a * a, ''), trm(Q * b * b, ''))} = {K}$ である．よって"
            if K == 0:
                raise Retry
            bad = [(T(P, -Q, P * a * a - Q * b * b), '傾きの積が $-1$ になるか確かめよう．'), (T(P, Q, K + 1), '通る点を代入して確かめよう．'), (T(P + 1, Q, K + a * a), '両辺の積分を確かめよう．')]
        return mk_('曲線の条件から作る微分方程式', st, [o1, o2, A3], bad, ['(1) $c$ を，①を使って $x$ と $y$ で表す．', '(2) 傾きの積が $-1$ になる．', '(3) 変数分離形である．'], [s1, s2, s3 + dm(A3)], rng, {'kind': kind, 'w': w, 'm': m, 'v': (a, b)})
    p2 = 'p^{2}'
    if kind == 'dist':
        k = rng.choice([1, 3, 4, 5, 6])
        ksq = k * k
        st = '$y > 0$ の範囲にある曲線 $C:\\ y = f(x)$ は，直線ではなく，どの点 $\\mathrm{P}(x,\\ y)$ で接線を引いても，原点と接線との距離が ' + f"${k}$ になる．$y' = p$ とおくとき，次の問いに答えよ．ただし，接線の $y$ 切片は正とする．" + BR + '(1) 点 $\\mathrm{P}$ における接線の $y$ 切片と，原点と接線との距離を，$x$，$y$，$p$ を用いて表せ．' + BR + '(2) $y$ を $x$ と $p$ の式で表し，その両辺を $x$ で微分して，$p$ がみたす式を求めよ．' + BR + '(3) $C$ の方程式を求めよ．'
        rt = '\\sqrt{1 + p^{2}}'
        kr = co(k, rt)
        kp = co(k, 'p')
        A = [f'\\text{{切片}}\\ y - px,\\ \\text{{距離}}\\ \\dfrac{{y - px}}{{{rt}}}', f"y = px + {kr},\\ p'\\left(x + \\dfrac{{{kp}}}{{{rt}}}\\right) = 0", f'y = \\sqrt{{{ksq} - x^{{2}}}}']
        sol = ['(1) 接線の上の点を $(X,\\ Y)$ とすると，接線の方程式は $Y - y = p(X - x)$，つまり' + dm('pX - Y + (y - px) = 0') + 'である．$X = 0$ を代入して，$y$ 切片は $y - px$ である．点と直線の距離の公式より(切片は正なので，絶対値ははずれる)' + dm(f'\\dfrac{{|y - px|}}{{\\sqrt{{p^{{2}} + (-1)^{{2}}}}}} = \\dfrac{{y - px}}{{{rt}}}'), f'(2) 距離が ${k}$ なので' + dm(f'y = px + {kr}\\qquad \\cdots ①') + f"両辺を $x$ で微分すると，左辺は $y' = p$ なので" + dm(f"p = p'x + p + \\dfrac{{{kp}}}{{{rt}}} \\cdot p'") + dm(f"p'\\left(x + \\dfrac{{{kp}}}{{{rt}}}\\right) = 0"), "(3) $p' = 0$ のときは，$p$ が定数なので直線になる．$C$ は直線ではないので" + dm(f'x = -\\dfrac{{{kp}}}{{{rt}}}') + '①に代入すると' + dm(f'y = -\\dfrac{{{co(k, p2)}}}{{{rt}}} + {kr} = \\dfrac{{{k}}}{{{rt}}}') + '$p$ を消去するために，$x$ と $y$ の2乗の和を計算すると' + dm(f'x^{{2}} + y^{{2}} = \\dfrac{{{trm(ksq, p2)} + {ksq}}}{{1 + p^{{2}}}} = {ksq}') + '$y > 0$ なので' + dm(A[2])]
        bad = [(f'y = \\sqrt{{{ksq + 1} - x^{{2}}}}', '半径を確かめよう．'), (f'y = \\sqrt{{{ksq} + x^{{2}}}}', '$x$ と $y$ の2乗の和を計算しよう．'), (f'y = {k} - x', '$C$ は直線ではない．')]
        v = (k,)
    else:
        n = rng.choice([1, 2, 3, 4, 5, 6])
        S = 2 * n
        s4 = rq(4 * n)
        st = '$x > 0$，$y > 0$ の範囲にある曲線 $C:\\ y = f(x)$ は，直線ではなく，どの点 $\\mathrm{P}(x,\\ y)$ で接線を引いても，接線の傾きは負で，接線と $x$ 軸，$y$ 軸で囲まれた三角形の面積が ' + f"${S}$ になる．$y' = p$ とおくとき，次の問いに答えよ．" + BR + '(1) 点 $\\mathrm{P}$ における接線の $x$ 切片と $y$ 切片を，$x$，$y$，$p$ を用いて表せ．' + BR + '(2) $y$ を $x$ と $p$ の式で表し，その両辺を $x$ で微分して，$p$ がみたす式を求めよ．' + BR + '(3) $C$ の方程式を求めよ．'
        c2 = 2 * S
        A = ['x\\text{切片}\\ x - \\dfrac{y}{p},\\ y\\text{切片}\\ y - px', None, f'y = \\dfrac{{{n}}}{{x}}']
        r1 = s4 + '\\sqrt{-p}' if s4 != '1' else '\\sqrt{-p}'
        h4 = rq(F(n))
        d1 = f'\\dfrac{{{h4}}}{{\\sqrt{{-p}}}}'
        A[1] = f"y = px + {r1},\\ p'\\left(x - {d1}\\right) = 0"
        sol = ['(1) 接線の上の点を $(X,\\ Y)$ とすると，接線の方程式は $Y - y = p(X - x)$ である．$Y = 0$，$X = 0$ をそれぞれ代入して' + dm('X = x - \\dfrac{y}{p},\\qquad Y = y - px'), '(2) $x$ 切片は $x - \\dfrac{y}{p} = -\\dfrac{y - px}{p}$ と書けるので，面積の条件は' + dm(f'\\dfrac{{1}}{{2}} \\cdot \\left(-\\dfrac{{y - px}}{{p}}\\right) \\cdot (y - px) = {S}') + dm(f'(y - px)^{{2}} = {-c2}p') + '$y - px > 0$，$p < 0$ なので' + dm(f'y = px + {r1}\\qquad \\cdots ①') + "両辺を $x$ で微分すると，左辺は $y' = p$ なので" + dm(f"p = p'x + p - {d1} \\cdot p'") + dm(f"p'\\left(x - {d1}\\right) = 0"), "(3) $p' = 0$ のときは，$p$ が定数なので直線になる．$C$ は直線ではないので" + dm(f'x = {d1}\\quad \\text{{つまり}}\\quad p = -\\dfrac{{{n}}}{{x^{{2}}}}') + f'①に代入すると，$\\sqrt{{-p}} = \\dfrac{{{h4}}}{{x}}$ なので' + dm(f"y = -\\dfrac{{{n}}}{{x^{{2}}}} \\cdot x + {(s4 + ' ' + chr(92) + 'cdot ' if s4 != '1' else '')}\\dfrac{{{h4}}}{{x}} = -\\dfrac{{{n}}}{{x}} + \\dfrac{{{2 * n}}}{{x}} = \\dfrac{{{n}}}{{x}}")]
        bad = [(f'y = \\dfrac{{{S}}}{{x}}', '三角形の面積の $\\dfrac{1}{2}$ を確かめよう．'), (f'y = \\dfrac{{{4 * n}}}{{x}}', '計算を確かめよう．'), (f'y = {S} - x', '$C$ は直線ではない．')]
        v = (n,)
    return mk_('曲線の条件から作る微分方程式', st, A, bad, ['(1) 接線の方程式を，$(x,\\ y)$ とは別の文字 $(X,\\ Y)$ で書く．', "(2) $p$ も $x$ の関数なので，$px$ の微分は $p'x + p$ になる．", "(3) $p' = 0$ のときは直線になる．もう1つの場合を考える．"], sol, rng, {'kind': kind, 'v': v})

def f_curveode(m):
    k, v = (m['kind'], m['v'])
    if k in ('dist', 'area'):
        n = v[0]
        if k == 'dist':
            g = G(W=5.4, H=3.4, cap=f'曲線 $C$(半円)と接線．原点から接線までの距離は，どこでも ${n}$')
            C = [(math.cos(math.pi * i / 60), math.sin(math.pi * i / 60)) for i in range(61)]
            T = [(math.cos(t), math.sin(t)) for t in (0.9, 2.0)]
            g.line((-1.35, 0), (1.5, 0), color='gray').line((0, -0.15), (0, 1.5), color='gray').line(*C, color='red')
            for i, (x, y) in enumerate(T):
                e = (-y, x)
                a, b = (-0.85, 0.85) if i == 0 else (-0.85, 0.45)
                g.line((x + a * e[0], y + a * e[1]), (x + b * e[0], y + b * e[1]), color='blue').line((0, 0), (x, y), dash=True, color='gray').dot((x, y), '')
            g.dot((T[0][0], T[0][1]), '\\mathrm{P}', 'above right')
            return g.text((1.5, 0), 'x', 'below').text((0, 1.5), 'y', 'left').text((0, 0), '\\mathrm{O}', 'below left').text((-0.97, 0.2), 'C', 'left')
        g = G(W=5.0, H=3.8, cap=f'曲線 $C$ と接線．接線と座標軸で囲まれた三角形の面積は，どこでも ${2 * n}$')
        g.line((-0.2, 0), (3.4, 0), color='gray').line((0, -0.2), (0, 3.4), color='gray')
        g.line(*[(x, 1 / x) for x in (0.31 * 10.5 ** (i / 50) for i in range(51))], color='red')
        for i, a in enumerate((0.7, 1.4)):
            g.line((0, 2 / a), (2 * a, 0), color='blue').dot((a, 1 / a), '\\mathrm{P}' if i == 0 else '', 'above right')
        return g.text((3.4, 0), 'x', 'below').text((0, 3.4), 'y', 'left').text((0, 0), '\\mathrm{O}', 'below left').text((0.36, 2.75), 'C', 'right')
    if k == 'orth':
        a, b = v
        w, n = (m['w'], m['m'])
        R = 1.9 * max(a, b)
        g = G(W=4.8, H=4.0, cap='①の曲線(細い線)と，点を通る直交する曲線(太い線)')
        g.line((-0.05 * R, 0), (1.1 * R, 0), color='gray').line((0, -0.05 * R), (0, 1.1 * R), color='gray')

        def clip(P):
            out, cur = ([], [])
            for x, y in P:
                if 0 <= x <= R and 0 <= y <= R:
                    cur.append((x, y))
                elif cur:
                    out.append(cur)
                    cur = []
            return [c for c in out + [cur] if len(c) > 2]
        X = [R * i / 240 for i in range(1, 241)]
        if w == 'ell':
            fam = lambda c: [(c * math.cos(t), c * math.sin(t) / math.sqrt(n)) for t in (math.pi * i / 120 for i in range(61))]
            F1 = [fam(R * q) for q in (0.3, 0.5, 0.7, 0.9, 1.1, 1.4)]
            O = [(x, b * (x / a) ** n) for x in X]
        else:
            e = n if w == 'pow' else n / 2
            F1 = [[(x, y0 * (x / x0) ** e) for x in X] for x0, y0 in ((R * p, R * q) for p, q in ((0.25, 0.8), (0.4, 0.65), (a / R, b / R), (0.7, 0.45), (0.85, 0.25)))]
            P, Q = (1, n) if w == 'pow' else (2, n)
            K = P * a * a + Q * b * b
            if Q > 0:
                O = [(math.sqrt(K / P) * math.cos(t), math.sqrt(K / Q) * math.sin(t)) for t in (math.pi * i / 480 for i in range(241))]
            else:
                O = [(x, math.sqrt((P * x * x - K) / -Q)) for x in X if P * x * x >= K]
        for f in F1:
            for c in clip(f):
                g.line(*c[::4] + [c[-1]], color='blue')
        for c in clip(O):
            for s in (-0.004, 0.004):
                g.line(*[(x + s * R, y + s * R) for x, y in c[::3] + [c[-1]]], color='red')
        g.dot((a, b), f'({a},\\ {b})', 'above right')
        return g.text((1.1 * R, 0), 'x', 'below').text((0, 1.1 * R), 'y', 'left').text((0, 0), '\\mathrm{O}', 'below left')
    k_, b = v
    w = m['w']
    f = {'x': lambda x: x * (b - k_ * math.log(x)), 'x2': lambda x: -k_ * x * x + (b + k_) * x, 'y': lambda x: b * x ** (1 - k_), 'xy': lambda x: b * x * math.exp(k_ * (1 - x))}[w]
    X = [0.06 + 2.5 * i / 120 for i in range(121)]
    P = [(x, f(x)) for x in X]
    x0 = 1.3 if w != 'y' else 1.4
    y0, d = (f(x0), (f(x0 + 1e-05) - f(x0 - 1e-05)) / 2e-05)
    q = y0 - d * x0
    top = max(b, y0, q) * 1.35 + 0.3
    lo = min(0, y0, q) * 1.35 - 0.3
    P = [p for p in P if lo < p[1] < top]
    H = 3.2 / (top - lo)
    s = lambda p: (p[0], p[1] * H)
    g = G(W=5.0, H=3.8, cap='曲線 $C$ と，点 $\\mathrm{P}$ での接線．縦と横の目もりはそろえていない')
    g.line((-0.3, 0), (2.8, 0), color='gray').line(s((0, lo)), s((0, top)), color='gray').line(*map(s, P), color='red')
    x1 = 2.4
    y1 = q + d * x1
    if not lo < y1 < top:
        x1 = ((top if y1 > top else lo) - q) / d
    g.line(s((0, q)), s((x1, q + d * x1)), color='blue').dot(s((x0, y0)), '\\mathrm{P}', 'above right').dot(s((0, q)), '\\mathrm{Q}', 'left').dot(s((1, b)), f'(1,\\ {b})', 'above left')
    return g.text((2.8, 0), 'x', 'below').text(s((0, top)), 'y', 'left').text((0, 0), '\\mathrm{O}', 'below left')

def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

pt3 = lambda p: '(' + ',\\ '.join(map(str, p)) + ')'

def g_tri(rng):
    kind = rng.choice(['O', 'axes'])
    if kind == 'O':
        P, Q = ([rng.randint(-2, 3) for _ in range(3)] for _ in range(2))
        V, N = ([[0, 0, 0], P, Q], 'OPQ')
        if max(map(abs, P + Q)) < 2 or P.count(0) > 1 or Q.count(0) > 1 or ((P, Q) == ([1, 1, 1], [1, -1, 2])):
            raise Retry
    else:
        a, b, c = (rng.randint(1, 4) for _ in range(3))
        V, N = ([[a, 0, 0], [0, b, 0], [0, 0, c]], 'PQR')
        if a == b == c == 1:
            raise Retry
    u, v = ([V[i][j] - V[0][j] for j in range(3)] for i in (1, 2))
    n = cross(u, v)
    g = math.gcd(*n)
    nn = sum((x * x for x in n))
    if nn == 0 or n[2] == 0 or max(map(abs, n)) > 16 or (nn // g ** 2 > 200):
        raise Retry
    if n[2] < 0:
        V[1], V[2] = (V[2], V[1])
        u, v, n = (v, u, [-x for x in n])
    e = [x // g for x in n]
    m2 = sum((x * x for x in e))
    p, q, r, s, t, w = (rng.randint(-3, 3) for _ in range(6))
    rot = [w - s, q - t, r - p]
    ph = rng.choice([(('2xz', '2yz', 'x^{2} + y^{2}'), 1), (('yz', 'zx', 'xy'), 1), (('2xy', 'x^{2} + z^{2}', '2yz'), 1), (('2x', '2y', '2z'), 1), (('y^{2}', '2xy + z^{2}', '2yz'), 1), (('z^{2}', '2yz', '2xz + y^{2}'), 2)])[0]
    if rot.count(0) > 1 or [p, q, r, s, t, w].count(0) > 3:
        raise Retry
    lam = sum((x * y for x, y in zip(rot, n)))
    if lam == 0 or abs(lam) > 60:
        raise Retry
    Fv = [add(ph[0], trm(p, 'y'), trm(q, 'z')), add(ph[1], trm(r, 'x'), trm(s, 'z')), add(ph[2], trm(t, 'x'), trm(w, 'y'))]
    I = F(lam, 2)
    mm = [f'\\mathrm{{{c}}}' for c in N]
    pts = '，'.join((f'${mm[i]}{pt3(V[i])}$' for i in range(3)))
    PD = {('2xz', '2yz', 'x^{2} + y^{2}'): (('2y', '2y'), ('2x', '2x'), ('0', '0')), ('yz', 'zx', 'xy'): (('x', 'x'), ('y', 'y'), ('z', 'z')), ('2xy', 'x^{2} + z^{2}', '2yz'): (('2z', '2z'), ('0', '0'), ('2x', '2x')), ('2x', '2y', '2z'): (('0', '0'),) * 3, ('y^{2}', '2xy + z^{2}', '2yz'): (('2z', '2z'), ('0', '0'), ('2y', '2y')), ('z^{2}', '2yz', '2xz + y^{2}'): (('2y', '2y'), ('2z', '2z'), ('0', '0'))}[ph]
    L = [(w, s), (q, t), (r, p)]
    comp = ',\\ '.join(((f'({add(x, str(a_))})' if a_ else x) + ' - ' + (f'({add(y, str(b_))})' if b_ else y) if x != '0' else f'{a_} - {pn(b_)}' for (x, y), (a_, b_) in zip(PD, L)))
    one = '' if m2 == 1 else f'\\dfrac{{1}}{{{rq(m2)}}}'
    nt = one + pt3(e)
    S = rq(F(nn, 4))
    rn = sum((x * y for x, y in zip(rot, e)))
    st = 'ベクトル場' + dm('\\vec F = \\left(' + ',\\ '.join(Fv) + '\\right)') + f'と，3点 {pts} がある．三角形 $\\mathrm{{{N}}}$ を $S$，その周を ${mm[0]} \\to {mm[1]} \\to {mm[2]} \\to {mm[0]}$ の順に1周する曲線を $C$ とする．次の問いに答えよ．' + BR + '(1) $\\vec F$ の回転 $\\nabla \\times \\vec F$ を求めよ．' + BR + '(2) $S$ の単位法線ベクトル $\\vec n$($z$ 成分が正のもの)と，$S$ の面積を求めよ．' + BR + '(3) ストークスの定理を用いて，線積分 $\\displaystyle \\int_{C} \\vec F \\cdot d\\vec r$ の値を求めよ．'
    ab = [f'\\overrightarrow{{\\mathrm{{{N[0]}{N[i]}}}}}' for i in (1, 2)]
    sol = ['(1) $\\vec F = (F_{1},\\ F_{2},\\ F_{3})$ とすると' + dm('\\nabla \\times \\vec F = \\left(\\dfrac{\\partial F_{3}}{\\partial y} - \\dfrac{\\partial F_{2}}{\\partial z},\\ \\dfrac{\\partial F_{1}}{\\partial z} - \\dfrac{\\partial F_{3}}{\\partial x},\\ \\dfrac{\\partial F_{2}}{\\partial x} - \\dfrac{\\partial F_{1}}{\\partial y}\\right)') + dm(f'= \\left({comp}\\right) = {pt3(rot)}'), f'(2) ${ab[0]} = {pt3(u)}$，${ab[1]} = {pt3(v)}$ の外積は' + dm(f'{ab[0]} \\times {ab[1]} = {pt3(n)}' + (f' = {g}{pt3(e)}' if g > 1 else '')) + f'で，大きさは $\\sqrt{{{nn}}}' + (f' = {rq(nn)}' if rq(nn) != f'\\sqrt{{{nn}}}' else '') + '$ である．$z$ 成分は正なので' + dm(f'\\vec n = {nt}') + '面積は，外積の大きさの半分なので' + dm(f'\\dfrac{{1}}{{2}} \\cdot {rq(nn)} = {S}'), '(3) $C$ は，$\\vec n$ の向きに進む右ねじを回す向きになっているので，ストークスの定理より' + dm('\\int_{C} \\vec F \\cdot d\\vec r = \\iint_{S} (\\nabla \\times \\vec F) \\cdot \\vec n\\,dS') + '$\\nabla \\times \\vec F$ も $\\vec n$ も定ベクトルなので，内積も定数で' + dm(f"(\\nabla \\times \\vec F) \\cdot \\vec n = {one + ('(' if one else '')}{' + '.join((f'{pn(x)} {chr(92)}cdot {pn(y)}' for x, y in zip(rot, e)))}{(')' if one else '')} = {frt(rn, m2)}") + 'よって，この値に面積をかけて' + dm(f'{frt(rn, m2)} \\cdot {S} = {dfr(I)}')]
    bad = [(dfr(x), w_) for x, w_ in ((2 * I, '三角形の面積は，外積の大きさの半分である．'), (-I, '曲線の向きと法線の向きの関係を確かめよう．'), (I / 2, '計算を確かめよう．'), (I + 1, '計算を確かめよう．')) if x != I]
    return mk_('三角形の周に沿う線積分', st, [pt3(rot), f'\\vec n = {nt},\\ \\text{{面積}}\\ {S}', dfr(I)], bad, ['(1) 2次の項は打ち消し合って，回転は定ベクトルになる．', '(2) 2つの辺のベクトルの外積を使う．', '(3) $(\\nabla \\times \\vec F) \\cdot \\vec n$ は定数なので，面積をかけるだけでよい．'], sol, rng, {'kind': kind, 'P': [list(map(int, x)) for x in V], 'names': N, 'rot': rot, 'I': float(I)})

def frt(c, m):
    r = rq(m)
    if r.isdigit():
        return dfr(F(c, int(r)))
    return ('-' if c < 0 else '') + f'\\dfrac{{{abs(c)}}}{{{r}}}' if c else '0'

def f_tri(m):
    P = [np.array(p, float) for p in m['P']]
    n = np.cross(P[1] - P[0], P[2] - P[0])
    n /= np.linalg.norm(n)
    R = max((np.linalg.norm(p) for p in P))
    best = None
    for az in (-55, -35, 20, 35, 50, 65, 115):
        for el in (20, 32):
            v = S3(az, el, W=5.4, H=4.0, cap='三角形 $S$ と単位法線ベクトル $\\vec n$．矢印は $C$ を進む向き')
            q = [np.array(v(p)) for p in P]
            ar = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
            s = min(ar, 0.5 * R * R) + 0.5 * R * np.linalg.norm(np.array(v(n)) - np.array(v((0, 0, 0))))
            if best is None or s > best[0] + 1e-09:
                best = (s, v)
    v = best[1]
    lo = [max(0, -min((p[i] for p in P))) + 0.15 * R for i in range(3)]
    hi = [max(0, max((p[i] for p in P))) + 0.35 * R for i in range(3)]
    for i, c in enumerate('xyz'):
        e = np.eye(3)[i]
        v.g.line(v(-lo[i] * e), v(hi[i] * e), color='gray')
        v.text(hi[i] * e, c, 'above' if i == 2 else 'below')
    c = sum(P) / 3
    v.g.line(*[v(p) for p in P + P[:1]], color='blue', fill=True)
    for i in range(3):
        a, b = (np.array(v(P[i])), np.array(v(P[(i + 1) % 3])))
        d = b - a
        L = np.linalg.norm(d)
        d, s, o = (d / L, 0.1 * R, a + 0.56 * (b - a))
        e = np.array([-d[1], d[0]])
        v.g.line(tuple(o - s * d + 0.5 * s * e), tuple(o), tuple(o - s * d - 0.5 * s * e), color='blue')
    v.vec(c, n * 0.55 * R, '\\vec n')
    o = np.array(v(c))
    for p, s in zip(P, m['names']):
        d = np.array(v(p)) - o
        v.dot(p, f'\\mathrm{{{s}}}', ('above' if d[1] > 0 else 'below') + (' right' if d[0] > 0 else ' left'))
    return v

WX = [PT('cu_calc', '計算の小問集(極限・不定積分・微分方程式・2重積分)', often(g_calc, 200), '微分積分')]

PS = [PT('cu_comb', '組合せの確率と一般の式', often(g_comb, 100), '確率と統計'), PT('cu_walk', '推移の確率(漸化式と回数の期待値)', often(g_walk, 100), '確率と統計')]

DE = with_answer_fig([PT('cu_ode2x', '係数が x の式の2階の微分方程式', often(g_ode2x, 60), '微分方程式'), PT('cu_curveode', '曲線の条件から作る微分方程式', often(g_curveode, 60), '微分方程式')], {'cu_curveode': f_curveode})

VA = with_situation([PT('cu_tri', '三角形の周に沿う線積分とストークスの定理', often(g_tri, 400), 'ベクトル解析(編入)')], {'cu_tri': f_tri})
