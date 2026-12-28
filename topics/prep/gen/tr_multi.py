# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .dc_diff import ctex, plus
from .ex_core import ProblemType
from .ia_ch1 import nz
from .ia_poly import ftex
from .iii_book import dpart, ptex2
from .la_book import mk
from .la_mat import inv, mmul, mtex, unimod
from .radicals import sqrt_rad, tx


YP, YPP = ("y'", "y''")

CN = '($C$ は任意定数)'

CN2 = '($C_1$，$C_2$ は任意定数)'

def peval(P, x, y):
    return sum((c * F(x) ** i * F(y) ** j for (i, j), c in P.items()))

def pi_mul(v, extra=''):
    v = F(v)
    if v == 0:
        return '0'
    s = '-' if v < 0 else ''
    v = abs(v)
    if v.denominator == 1:
        return s + ('' if v == 1 else str(v.numerator)) + extra + '\\pi'
    return s + f"\\frac{{{('' if v.numerator == 1 else v.numerator)}{extra}\\pi}}{{{v.denominator}}}"

def g_polar_pd(rng):
    while True:
        P = {}
        for key in [(2, 0), (1, 1), (0, 2), (1, 0), (0, 1), (2, 1), (1, 2)]:
            if rng.random() < 0.45:
                P[key] = nz(rng, -3, 3)
        if len(P) >= 2 and (1, 1) in P or len(P) >= 3:
            break
    fx, fy = (dpart(P, 0), dpart(P, 1))
    kind = rng.choice(['q4', 'axis'])
    if kind == 'q4':
        m = rng.choice([1, 2, -1])
        x0 = y0 = m
        r_tex = f'{abs(m)}\\sqrt{{2}}' if abs(m) != 1 else '\\sqrt{2}'
        th = '\\frac{\\pi}{4}' if m > 0 else '\\frac{5\\pi}{4}'
        c = s_ = sqrt_rad(F(1, 2)) * (1 if m > 0 else -1)
        rr = sqrt_rad(F(2)) * abs(m)
    else:
        r0 = rng.randint(1, 3)
        ang = rng.choice([0, 1, 2, 3])
        x0, y0 = [(r0, 0), (0, r0), (-r0, 0), (0, -r0)][ang]
        r_tex = str(r0)
        th = ['0', '\\frac{\\pi}{2}', '\\pi', '\\frac{3\\pi}{2}'][ang]
        c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][ang]
        c, s_ = (sqrt_rad(F(0)) + c, sqrt_rad(F(0)) + s_)
        rr = sqrt_rad(F(0)) + r0
    a, b = (peval(fx, x0, y0), peval(fy, x0, y0))
    zr = c * a + s_ * b
    zt = (s_ * -a + c * b) * rr
    st = f"$z = {ptex2(P, 'x', 'y')}$，$x = r\\cos\\theta,\\ y = r\\sin\\theta$ のとき，$r = {r_tex},\\ \\theta = {th}$ における $\\dfrac{{\\partial z}}{{\\partial r}},\\ \\dfrac{{\\partial z}}{{\\partial \\theta}}$ の値を求めよ．"
    ans = f'\\frac{{\\partial z}}{{\\partial r}} = {tx(zr)},\\ \\frac{{\\partial z}}{{\\partial \\theta}} = {tx(zt)}'
    wr = [f'\\frac{{\\partial z}}{{\\partial r}} = {tx(zr)},\\ \\frac{{\\partial z}}{{\\partial \\theta}} = {(tx(zt / rr) if tx(zt / rr) != tx(zt) else tx(zt + 1))}', f'\\frac{{\\partial z}}{{\\partial r}} = {(tx(c * b + s_ * a) if tx(c * b + s_ * a) != tx(zr) else tx(zr + 1))},\\ \\frac{{\\partial z}}{{\\partial \\theta}} = {tx(zt)}', f'\\frac{{\\partial z}}{{\\partial r}} = {tx(zr)},\\ \\frac{{\\partial z}}{{\\partial \\theta}} = {(tx(-zt) if tx(-zt) != tx(zt) else tx(zt + 2))}']
    sol = ['$\\dfrac{\\partial z}{\\partial r} = z_x\\cos\\theta + z_y\\sin\\theta$，$\\dfrac{\\partial z}{\\partial \\theta} = -z_xr\\sin\\theta + z_yr\\cos\\theta$．', f'点 $(x, y) = ({x0}, {y0})$ で $z_x = {ftex(a)},\\ z_y = {ftex(b)}$．代入して ${ans}$．']
    return mk('極座標への変換と偏導関数', '標準', st, ans, wr, ['合成関数の偏微分 $z_r = z_x x_r + z_y y_r$，$z_\\theta = z_x x_\\theta + z_y y_\\theta$．'], sol, rng, {'P': P, 'x0': x0, 'y0': y0})

TAY2 = [lambda p, q: (f"e^{{{plus([(p, 'x'), (q, 'y')])}}}", 1, (p, q), (p * p, p * q, q * q)), lambda p, q: (f"\\log({plus([(1, ''), (p, 'x'), (q, 'y')])})", 0, (p, q), (-p * p, -p * q, -q * q)), lambda p, q: (f"\\frac{{1}}{{{plus([(1, ''), (-p, 'x'), (-q, 'y')])}}}", 1, (p, q), (2 * p * p, 2 * p * q, 2 * q * q)), lambda p, q: (f"e^{{{('' if p == 1 else p)}x}}\\sin {('' if q == 1 else q)}y", 0, (0, q), (0, p * q, 0)), lambda p, q: (f"e^{{{('' if p == 1 else p)}x}}\\cos {('' if q == 1 else q)}y", 1, (p, 0), (p * p, 0, -q * q)), lambda p, q: (f"\\cos({plus([(p, 'x'), (q, 'y')])})", 1, (0, 0), (-p * p, -p * q, -q * q))]

def g_taylor2(rng):
    i = rng.randrange(len(TAY2))
    p, q = (rng.choice([1, 2, -1]), rng.choice([1, 2, -1, 3])) if i not in (3, 4) else (rng.choice([1, 2, 3]), rng.choice([1, 2, 3]))
    f, c0, (a, b), (A, B, C) = TAY2[i](p, q)

    def poly(c0, a, b, A, B, C):
        return plus([(c0, ''), (a, 'x'), (b, 'y'), (F(A, 2), 'x^{2}'), (B, 'xy'), (F(C, 2), 'y^{2}')]) or '0'
    ans = poly(c0, a, b, A, B, C)
    wr = [poly(c0, a, b, A, 2 * B, C), poly(c0, a, b, 2 * A, 2 * B, 2 * C) if (A, B, C) != (0, 0, 0) else poly(c0, b, a, A, B, C), poly(c0, a, b, A, B / 2 if B else 1, C)]
    wr = [w for w in dict.fromkeys(wr) if w != ans]
    if len(wr) < 3:
        wr.append(poly(c0, -a, -b, A, B, C) if (a, b) != (0, 0) else poly(-c0, a, b, A, B, C))
    st = f'$f(x, y) = {f}$ を原点のまわりで2次の項までテイラー展開せよ．'
    sol = ['$f(x, y) \\fallingdotseq f(0, 0) + f_xx + f_yy + \\dfrac{1}{2}(f_{xx}x^{2} + 2f_{xy}xy + f_{yy}y^{2})$．', f'原点での値は $f = {c0},\\ f_x = {a},\\ f_y = {b},\\ f_{{xx}} = {A},\\ f_{{xy}} = {B},\\ f_{{yy}} = {C}$．よって ${ans}$．']
    return mk('2変数のテイラー展開(2次まで)', '標準', st, ans, wr[:3], ['$xy$ の項の係数は $f_{xy}$($\\frac{1}{2} \\times 2f_{xy}$)．'], sol, rng, {'i': i, 'p': p, 'q': q})

def g_maxmin_disk(rng):
    while True:
        R = rng.choice([1, 2, 3])
        c = rng.choice([2, 3, -1, F(1, 2), -2])
        pp = nz(rng, -4, 4)
        cand = []
        xc = F(-pp, 2)
        if xc * xc < R * R:
            cand.append((xc * xc + pp * xc, f'({ftex(xc)}, 0)'))
        g = lambda x: (1 - c) * x * x + pp * x + c * R * R
        cand.append((g(F(R)), f'({R}, 0)'))
        cand.append((g(F(-R)), f'({-R}, 0)'))
        if c != 1:
            xv = F(-pp, 2 * (1 - c))
            if -R < xv < R:
                cand.append((g(xv), 'boundary'))
        vals = [v for v, _ in cand]
        M, mn = (max(vals), min(vals))
        if M != mn and all((F(v).denominator <= 16 for v in vals)):
            break
    f = plus([(1, 'x^{2}'), (c, 'y^{2}'), (pp, 'x')])
    st = f'領域 $D:\\ x^{{2}} + y^{{2}} \\leqq {R * R}$ における関数 $f(x, y) = {f}$ の最大値と最小値を求めよ．'
    ans = f'\\text{{最大値}}\\ {ftex(M)},\\ \\text{{最小値}}\\ {ftex(mn)}'
    inner = [v for v, w in cand if w.startswith('(') and w != f'({R}, 0)' and (w != f'({-R}, 0)')]
    wr = [f'\\text{{最大値}}\\ {ftex(M)},\\ \\text{{最小値}}\\ {ftex(inner[0] if inner and inner[0] != mn else mn - 1)}', f'\\text{{最大値}}\\ {ftex(g(F(R)) if g(F(R)) != M else g(F(-R)) if g(F(-R)) != M else M + 1)},\\ \\text{{最小値}}\\ {ftex(mn)}', f'\\text{{最大値}}\\ {ftex(-mn)},\\ \\text{{最小値}}\\ {ftex(-M)}' if (-mn, -M) != (M, mn) else f'\\text{{最大値}}\\ {ftex(M + 1)},\\ \\text{{最小値}}\\ {ftex(mn)}']
    sol = ['内部では $f_x = f_y = 0$ となる点を調べ，境界 $x^{2} + y^{2} = ' + str(R * R) + '$ 上では $y^{2} = ' + str(R * R) + ' - x^{2}$ を代入して $x$ の2次関数として調べる．', '候補の値は ' + ',\\ '.join((f'${ftex(v)}$' for v in sorted(set(vals)))) + f'．よって最大値 ${ftex(M)}$，最小値 ${ftex(mn)}$．']
    return mk('閉じた円板での最大・最小', '標準', st, ans, wr, ['内部の停留点と境界上の最大・最小をすべて比べる．'], sol, rng, {'R': R, 'c': c, 'p': pp, 'M': M, 'm': mn})

def g_triple(rng):
    kind = rng.choice(['box', 'simplex', 'simplex'])
    p, q, r = (rng.randint(0, 2), rng.randint(0, 2), rng.randint(0, 2))
    if p + q + r == 0:
        p = 1
    integrand = (('x' if p == 1 else f'x^{{{p}}}') if p else '') + (('y' if q == 1 else f'y^{{{q}}}') if q else '') + (('z' if r == 1 else f'z^{{{r}}}') if r else '')
    if kind == 'box':
        a, b, c = (rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 2))
        V = F(a ** (p + 1), p + 1) * F(b ** (q + 1), q + 1) * F(c ** (r + 1), r + 1)
        dom = f'0 \\leqq x \\leqq {a},\\ 0 \\leqq y \\leqq {b},\\ 0 \\leqq z \\leqq {c}'
        wr = [ftex(V * (p + 1)), ftex(V * (q + 1) * (r + 1)) if (q + 1) * (r + 1) != 1 else ftex(V * 2), ftex(F(a ** p * b ** q * c ** r * a * b * c))]
        sol = [f"変数ごとに分けて $\\displaystyle\\int_0^{a}{('x^{' + str(p) + '}' if p else '1')}\\,dx \\cdot \\int_0^{b}{('y^{' + str(q) + '}' if q else '1')}\\,dy \\cdot \\int_0^{c}{('z^{' + str(r) + '}' if r else '1')}\\,dz = {ftex(V)}$．"]
    else:
        a = rng.randint(1, 3)
        n = p + q + r
        V = F(math.factorial(p) * math.factorial(q) * math.factorial(r) * a ** (n + 3), math.factorial(n + 3))
        dom = f'x \\geqq 0,\\ y \\geqq 0,\\ z \\geqq 0,\\ x + y + z \\leqq {a}'
        wr = [ftex(V * (n + 3)), ftex(V * 6) if V * 6 != V * (n + 3) else ftex(V * 2), ftex(F(a ** (n + 3), n + 3))]
        sol = [f'$\\displaystyle\\int_0^{{{a}}}\\int_0^{{{a} - x}}\\int_0^{{{a} - x - y}} {integrand}\\,dz\\,dy\\,dx$ と累次積分に直して順に計算する．', f'値は ${ftex(V)}$．']
    wr = [w for w in dict.fromkeys(wr) if w != ftex(V)]
    while len(wr) < 3:
        wr.append(ftex(V + len(wr) + 1))
    st = f'$V:\\ {dom}$ のとき，3重積分 $\\displaystyle\\iiint_V {integrand}\\,dx\\,dy\\,dz$ を求めよ．'
    return mk('3重積分', '標準', st, ftex(V), wr[:3], ['積分範囲を確かめて累次積分に直す．'], sol, rng, {'kind': kind, 'pqr': (p, q, r), 'a': locals().get('a'), 'b': locals().get('b'), 'c': locals().get('c')})

def g_cyl_sph(rng):
    kind = rng.choice(['ball_r2', 'ball_z2', 'cyl_r2', 'parab', 'ball_exp'])
    a = rng.choice([1, 2, 3])
    if kind == 'ball_r2':
        integ, dom = ('(x^{2} + y^{2} + z^{2})', f'x^{{2}} + y^{{2}} + z^{{2}} \\leqq {a * a}')
        v = F(4 * a ** 5, 5)
        ans = pi_mul(v)
        wr = [pi_mul(F(4 * a ** 5, 3)), pi_mul(F(4 * a ** 5, 15)), pi_mul(F(a ** 5, 5))]
        how = f'球座標で $dV = r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi$．$\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\pi}}\\int_0^{{{a}}} r^{{4}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi = {ans}$．'
    elif kind == 'ball_z2':
        integ, dom = ('z^{2}', f'x^{{2}} + y^{{2}} + z^{{2}} \\leqq {a * a}')
        v = F(4 * a ** 5, 15)
        ans = pi_mul(v)
        wr = [pi_mul(F(4 * a ** 5, 5)), pi_mul(F(4 * a ** 5, 45)), pi_mul(F(2 * a ** 5, 15))]
        how = f'球座標で $z = r\\cos\\theta$．$\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\pi}}\\int_0^{{{a}}} r^{{4}}\\cos^{{2}}\\theta\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi = {ans}$．'
    elif kind == 'cyl_r2':
        h = rng.randint(1, 4)
        integ, dom = ('(x^{2} + y^{2})', f'x^{{2}} + y^{{2}} \\leqq {a * a},\\ 0 \\leqq z \\leqq {h}')
        v = F(a ** 4 * h, 2)
        ans = pi_mul(v)
        wr = [pi_mul(F(a ** 4 * h, 4)), pi_mul(F(a ** 3 * h * 2, 3)), pi_mul(v * 2)]
        how = f'円柱座標で $dV = r\\,dr\\,d\\theta\\,dz$．$\\displaystyle\\int_0^{{{h}}}\\int_0^{{2\\pi}}\\int_0^{{{a}}} r^{{3}}\\,dr\\,d\\theta\\,dz = {ans}$．'
    elif kind == 'parab':
        h = rng.randint(1, 4)
        integ, dom = ('1', f'x^{{2}} + y^{{2}} \\leqq z \\leqq {h}')
        v = F(h * h, 2)
        ans = pi_mul(v)
        wr = [pi_mul(F(h * h)), pi_mul(F(h * h, 4)), pi_mul(F(h ** 3, 2))]
        how = f'円柱座標で $r^{{2}} \\leqq z \\leqq {h}$．$\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\sqrt{{{h}}}}} ({h} - r^{{2}})r\\,dr\\,d\\theta = {ans}$．'
    else:
        integ, dom = ('e^{-(x^{2} + y^{2} + z^{2})^{\\frac{3}{2}}}', f'x^{{2}} + y^{{2}} + z^{{2}} \\leqq {a * a}')
        ea = f'e^{{-{a ** 3}}}'
        ans = f'\\frac{{4\\pi}}{{3}}\\left(1 - {ea}\\right)'
        wr = [f'4\\pi\\left(1 - {ea}\\right)', f'\\frac{{4\\pi}}{{3}}{ea}', f'\\frac{{2\\pi}}{{3}}\\left(1 - {ea}\\right)']
        how = f'球座標で $\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\pi}}\\int_0^{{{a}}} e^{{-r^{{3}}}}r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi = 4\\pi \\cdot \\frac{{1}}{{3}}\\left(1 - {ea}\\right)$．'
    st = f'$V:\\ {dom}$ のとき，$\\displaystyle\\iiint_V {integ}\\,dx\\,dy\\,dz$ を求めよ．'.replace('\\iiint_V 1\\,', '\\iiint_V ')
    return mk('円柱座標・球座標による3重積分', '標準', st, ans, wr, ['球座標 $dV = r^2\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi$，円柱座標 $dV = r\\,dr\\,d\\theta\\,dz$．'], [how], rng, {'kind': kind, 'a': a, 'h': locals().get('h')})

def g_volume(rng):
    kind = rng.choice(['two_cyl', 'viviani', 'parab2', 'cone_ball'])
    a = rng.choice([1, 2, 3])
    if kind == 'two_cyl':
        st = f'2つの円柱 $x^{{2}} + y^{{2}} \\leqq {a * a}$，$x^{{2}} + z^{{2}} \\leqq {a * a}$ の共通部分の体積を求めよ．'
        ans = ftex(F(16 * a ** 3, 3))
        wr = [ftex(F(8 * a ** 3, 3)), pi_mul(F(4 * a ** 3, 3)), ftex(F(16 * a ** 3, 9))]
        how = f'$x$ を固定すると断面は1辺 $2\\sqrt{{{a * a} - x^{{2}}}}$ の正方形．$\\displaystyle\\int_{{-{a}}}^{{{a}}} 4({a * a} - x^{{2}})\\,dx = {ans}$．'
    elif kind == 'viviani':
        st = f"球 $x^{{2}} + y^{{2}} + z^{{2}} \\leqq {a * a}$ のうち，円柱 $x^{{2}} + y^{{2}} \\leqq {(a if a > 1 else '')}x$ の内部にある部分の体積を求めよ．"
        c = F(2 * a ** 3, 9)
        k9 = lambda n, d: '' if F(n, d) == 1 else ftex(F(n, d))
        ans = f'{k9(2 * a ** 3, 9)}(3\\pi - 4)'
        wr = [f'{k9(2 * a ** 3, 3)}(3\\pi - 4)', f'{k9(2 * a ** 3, 9)}(3\\pi - 2)', f'{k9(4 * a ** 3, 9)}(3\\pi - 4)']
        how = f"極座標で円柱は $r \\leqq {(a if a > 1 else '')}\\cos\\theta$($-\\frac{{\\pi}}{{2}} \\leqq \\theta \\leqq \\frac{{\\pi}}{{2}}$)．$\\displaystyle 2\\iint 2\\sqrt{{{a * a} - r^{{2}}}}\\,r\\,dr\\,d\\theta$ を計算して ${ans}$．"
    elif kind == 'parab2':
        p, b = (rng.choice([1, 2]), rng.choice([2, 4, 6]))
        st = f"2つの曲面 $z = {('x^{2} + y^{2}' if p == 1 else f'{p}(x^{{2}} + y^{{2}})')}$，$z = {b} - {('' if p == 1 else p)}(x^{{2}} + y^{{2}})$ で囲まれた立体の体積を求めよ．"
        v = F(b * b, 4 * p)
        ans = pi_mul(v)
        wr = [pi_mul(v * 2), pi_mul(F(b * b, 2 * p)) if F(b * b, 2 * p) != v * 2 else pi_mul(v * 3), pi_mul(v / 2)]
        how = f'交わりは $r^{{2}} = {ftex(F(b, 2 * p))}$．$\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\sqrt{{{ftex(F(b, 2 * p))}}}}} ({b} - {2 * p}r^{{2}})r\\,dr\\,d\\theta = {ans}$．'
    else:
        st = f'球 $x^{{2}} + y^{{2}} + z^{{2}} \\leqq {a * a}$ のうち，円錐 $z \\geqq \\sqrt{{x^{{2}} + y^{{2}}}}$ の内部にある部分の体積を求めよ．'
        c = F(2 * a ** 3, 3)
        ans = f'\\frac{{{(2 * a ** 3 if a > 1 else 2)}\\pi}}{{3}}\\left(1 - \\frac{{\\sqrt{{2}}}}{{2}}\\right)'
        wr = [f'\\frac{{{2 * a ** 3}\\pi}}{{3}}\\left(1 + \\frac{{\\sqrt{{2}}}}{{2}}\\right)', f'\\frac{{{2 * a ** 3}\\pi}}{{3}}\\cdot\\frac{{\\sqrt{{2}}}}{{2}}', f'\\frac{{{4 * a ** 3}\\pi}}{{3}}\\left(1 - \\frac{{\\sqrt{{2}}}}{{2}}\\right)']
        how = f'球座標で $0 \\leqq \\theta \\leqq \\dfrac{{\\pi}}{{4}}$．$\\displaystyle\\int_0^{{2\\pi}}\\int_0^{{\\frac{{\\pi}}{{4}}}}\\int_0^{{{a}}} r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi = {ans}$．'
    return mk('いろいろな立体の体積', '発展', st, ans, wr, ['断面積を積分するか，円柱座標・球座標に直す．'], [how], rng, {'kind': kind, 'a': a, 'p': locals().get('p'), 'b': locals().get('b')})

def xp(r):
    return '' if r == 0 else 'x' if r == 1 else f'x^{{{r}}}'

def g_euler(rng):
    kind = rng.choice(['dist', 'dist', 'double', 'nonhom'])
    if kind == 'double':
        r = rng.choice([1, 2, -1, 3])
        a, b = (1 - 2 * r, r * r)
        hom = f'x^{{{r}}}(C_1 + C_2\\log x)'.replace('x^{1}', 'x')
        ode = plus([(1, f'x^{{2}}{YPP}')] + ([(a, 'x' + YP)] if a else []) + [(b, 'y')]) + ' = 0'
        ans = f'y = {hom}'
        wr = [f'y = C_1x^{{{r}}} + C_2x^{{{-r}}}'.replace('x^{1}', 'x'), f'y = (C_1 + C_2x)e^{{{r}x}}'.replace('{1x}', '{x}').replace('{-1x}', '{-x}'), f'y = x^{{{-r}}}(C_1 + C_2\\log x)'.replace('x^{1}', 'x')]
        rhs_part = None
    else:
        r1, r2 = rng.sample([-2, -1, 1, 2, 3], 2)
        a = 1 - (r1 + r2)
        b = r1 * r2
        hom = ' + '.join((f"C_{i + 1}{(xp(r) if r >= 0 else f'x^{{{r}}}')}" for i, r in enumerate(sorted([r1, r2]))))
        rhs, part = ('0', None)
        if kind == 'nonhom':
            kexp = rng.choice([v for v in (0, 1, 2, 3, 4) if v not in (r1, r2)])
            den = kexp * (kexp - 1) + a * kexp + b
            K = den * nz(rng, -2, 2)
            rhs = ctex(K, xp(kexp)) if kexp else str(K)
            part = ctex(F(K, den), xp(kexp)) if kexp else ftex(F(K, den))
        terms = [f'x^{{2}}{YPP}']
        if a:
            terms.append(ctex(a, 'x' + YP))
        if b:
            terms.append(ctex(b, 'y'))
        ode = plus([(1, f'x^{{2}}{YPP}')] + ([(a, 'x' + YP)] if a else []) + ([(b, 'y')] if b else [])) + f' = {rhs}'
        ans = f'y = {hom}' + (f' + {part}' if part else '')
        neg = ' + '.join((f"C_{i + 1}{(xp(-r) if -r >= 0 else f'x^{{{-r}}}')}" for i, r in enumerate(sorted([r1, r2]))))
        wr = [f'y = {neg}' + (f' + {part}' if part else ''), f'y = C_1e^{{{r1}x}} + C_2e^{{{r2}x}}'.replace('{1x}', '{x}') + (f' + {part}' if part else ''), f'y = {hom}' + (f' + {(ctex(-F(K, den), xp(kexp)) if kexp else ftex(-F(K, den)))}' if part else f' + C_3')]
        if not part:
            wr[2] = f"y = {hom.replace('C_2', '')}"
    ans = ans.replace('+ -', '- ')
    wr = [w.replace('+ -', '- ') for w in wr]
    st = f'$x > 0$ で，次のオイラー型の微分方程式の一般解を求めよ{CN2}．$$ {ode} $$'
    sol = ['$x = e^{t}$ とおくと $x\\dfrac{dy}{dx} = \\dfrac{dy}{dt},\\ x^{2}\\dfrac{d^{2}y}{dx^{2}} = \\dfrac{d^{2}y}{dt^{2}} - \\dfrac{dy}{dt}$ で定数係数になる(または $y = x^{m}$ を代入)．', f'一般解は ${ans}$．']
    return mk('オイラー型の微分方程式', '標準', st, ans, wr, ['$y = x^m$ を代入して $m(m-1) + am + b = 0$ を解く．'], sol, rng, {'ode': ode, 'kind': kind, 'a': a, 'b': b, 'rs': (r, r) if kind == 'double' else (r1, r2), 'K': K if kind == 'nonhom' else 0, 'e': kexp if kind == 'nonhom' else 0})

VP = [(f'{YPP} + y = \\frac{{1}}{{\\cos x}}', 'y = C_1\\cos x + C_2\\sin x + \\cos x\\log|\\cos x| + x\\sin x', ['y = C_1\\cos x + C_2\\sin x - \\cos x\\log|\\cos x| + x\\sin x', 'y = C_1\\cos x + C_2\\sin x + \\sin x\\log|\\cos x| + x\\cos x', 'y = C_1\\cos x + C_2\\sin x + x\\sin x']), (f'{YPP} + y = \\frac{{1}}{{\\sin x}}', 'y = C_1\\cos x + C_2\\sin x + \\sin x\\log|\\sin x| - x\\cos x', ['y = C_1\\cos x + C_2\\sin x - \\sin x\\log|\\sin x| - x\\cos x', 'y = C_1\\cos x + C_2\\sin x + \\sin x\\log|\\sin x| + x\\cos x', 'y = C_1\\cos x + C_2\\sin x - x\\cos x']), (f'{YPP} - 2{YP} + y = \\frac{{e^{{x}}}}{{x}}', 'y = (C_1 + C_2x)e^{x} + xe^{x}\\log|x|', ['y = (C_1 + C_2x)e^{x} - xe^{x}\\log|x|', 'y = (C_1 + C_2x)e^{x} + e^{x}\\log|x|', 'y = C_1e^{x} + C_2e^{-x} + xe^{x}\\log|x|']), (f'{YPP} - 2{YP} + y = \\frac{{e^{{x}}}}{{x^{{2}}}}', 'y = (C_1 + C_2x)e^{x} - e^{x}\\log|x|', ['y = (C_1 + C_2x)e^{x} + e^{x}\\log|x|', 'y = (C_1 + C_2x)e^{x} - xe^{x}\\log|x|', 'y = (C_1 + C_2x)e^{x} + \\frac{e^{x}}{x}']), (f'{YPP} - y = \\frac{{2}}{{e^{{x}} + 1}}', 'y = C_1e^{x} + C_2e^{-x} - 1 + e^{x}\\log(1 + e^{-x}) - e^{-x}\\log(1 + e^{x})', ['y = C_1e^{x} + C_2e^{-x} - 1 - e^{x}\\log(1 + e^{-x}) + e^{-x}\\log(1 + e^{x})', 'y = C_1e^{x} + C_2e^{-x} + 1 + e^{x}\\log(1 + e^{-x}) - e^{-x}\\log(1 + e^{x})', 'y = C_1e^{x} + C_2e^{-x} - 1 + e^{x}\\log(1 + e^{x}) - e^{-x}\\log(1 + e^{-x})'])]

def g_var_param(rng):
    ode, ans, wr = rng.choice(VP)
    st = f'定数変化法を用いて，次の微分方程式の一般解を求めよ{CN2}．$$ {ode} $$'
    sol = ["同次方程式の基本解 $y_1,\\ y_2$ を求め，$y = u_1y_1 + u_2y_2$,$u_1'y_1 + u_2'y_2 = 0$,$u_1'y_1' + u_2'y_2' = R(x)$ から $u_1',\\ u_2'$ を求める．", "ロンスキアン $W = y_1y_2' - y_1'y_2$ を使うと $u_1' = -\\dfrac{y_2R}{W},\\ u_2' = \\dfrac{y_1R}{W}$．積分して " + f'${ans}$．']
    return mk('定数変化法(2階)', '発展', st, ans, wr, ['右辺が多項式・指数関数・三角関数でないときは定数変化法を使う．'], sol, rng, {'ode': ode})

def g_subst(rng):
    kind = rng.choice(['sq', 'cos'])
    c = rng.randint(-3, 3)
    if kind == 'sq':
        inner = plus([(1, 'x'), (1, 'y'), (c, '')])
        ode = f'{YP} = ({inner})^{{2}}'
        ans = 'y = \\tan(x + C) - x' + (f" {('-' if c > 0 else '+')} {abs(c)}" if c else '')
        wr = [f'y = \\tan(x + C) + x' + (f" {('-' if c > 0 else '+')} {abs(c)}" if c else ''), f'y = \\tan x + C - x' + (f" {('-' if c > 0 else '+')} {abs(c)}" if c else ''), f'y = \\frac{{1}}{{C - x}} - x' + (f" {('-' if c > 0 else '+')} {abs(c)}" if c else '')]
        how = [f"$u = {inner}$ とおくと $u' = 1 + {YP} = 1 + u^{{2}}$．", f'変数分離して $\\tan^{{-1}}u = x + C$，$u = \\tan(x + C)$．よって ${ans}$．']
    else:
        ode = f'{YP} = \\cos(x - y)'
        ans = 'x + \\frac{1}{\\tan\\dfrac{x - y}{2}} = C'
        wr = ['x - \\frac{1}{\\tan\\dfrac{x - y}{2}} = C', 'x + \\tan\\frac{x - y}{2} = C', 'x + \\frac{1}{\\sin\\dfrac{x - y}{2}} = C']
        how = ["$u = x - y$ とおくと $u' = 1 - \\cos u = 2\\sin^{2}\\dfrac{u}{2}$．", '変数分離して $\\displaystyle\\int \\frac{du}{2\\sin^{2}(u/2)} = -\\frac{1}{\\tan(u/2)} = x + C$．よって ' + f'${ans}$(符号は $C$ に含める)．']
    st = f'適当な変数変換を用いて，次の微分方程式の一般解を求めよ{CN}．$$ {ode} $$'
    return mk('変数変換による微分方程式の解法', '標準', st, ans, wr, ['$x + y$ や $x - y$ のかたまりを $u$ とおく．'], how, rng, {'kind': kind, 'c': c})

def eig2(rng):
    while True:
        l1, l2 = rng.sample([-3, -2, -1, 1, 2, 3, 4], 2)
        P = unimod(rng, 2)
        if max((abs(c) for r in P for c in r)) > 3:
            continue
        A = [[int(c) for c in r] for r in mmul(mmul(P, [[l1, 0], [0, l2]]), inv(P))]
        if max((abs(c) for r in A for c in r)) <= 6 and all((A[i][j] for i in range(2) for j in range(2) if i != j)):
            return (A, P, l1, l2)

def evec(v):
    return f'\\begin{{pmatrix}} {v[0]} \\\\ {v[1]} \\end{{pmatrix}}'

def g_sys_ode(rng):
    A, P, l1, l2 = eig2(rng)
    v1, v2 = ([P[0][0], P[1][0]], [P[0][1], P[1][1]])

    def et(l):
        return 'e^{t}' if l == 1 else 'e^{-t}' if l == -1 else f'e^{{{l}t}}'
    eqs = '\\left\\{\\begin{aligned} \\frac{dx}{dt} &= ' + plus([(A[0][0], 'x'), (A[0][1], 'y')]) + ' \\\\ \\frac{dy}{dt} &= ' + plus([(A[1][0], 'x'), (A[1][1], 'y')]) + ' \\end{aligned}\\right.'
    ans = f'\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = C_1{et(l1)}{evec(v1)} + C_2{et(l2)}{evec(v2)}'
    wr = [f'\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = C_1{et(l2)}{evec(v1)} + C_2{et(l1)}{evec(v2)}', f'\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = C_1{et(-l1)}{evec(v1)} + C_2{et(-l2)}{evec(v2)}', f'\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = C_1{et(l1)}{evec([v1[1], v1[0]])} + C_2{et(l2)}{evec([v2[1], v2[0]])}']
    st = f'次の連立微分方程式の一般解を，係数行列の固有値・固有ベクトルを用いて求めよ{CN2}．$$ {eqs} $$'
    sol = [f'係数行列 $A = {mtex(A)}$ の固有値は ${l1},\\ {l2}$，固有ベクトルはそれぞれ ${evec(v1)},\\ {evec(v2)}$(の定数倍)．', f'一般解は ${ans}$(固有ベクトルのとり方で見かけは変わる)．']
    return mk('連立線形微分方程式(固有値)', '標準', st, ans, wr, ["$\\boldsymbol{x}' = A\\boldsymbol{x}$ の解は $e^{\\lambda t}\\boldsymbol{v}$($A\\boldsymbol{v} = \\lambda\\boldsymbol{v}$)の重ね合わせ．"], sol, rng, {'A': A, 'P': P, 'l': (l1, l2)})

def g_matexp(rng):
    kind = rng.choice(['diag', 'diag', 'jordan'])

    def et(l):
        return 'e^{t}' if l == 1 else 'e^{-t}' if l == -1 else '1' if l == 0 else f'e^{{{l}t}}'
    if kind == 'diag':
        A, P, l1, l2 = eig2(rng)
        Pi = inv(P)
        cells = [[plus([(P[i][0] * Pi[0][j], et(l1)), (P[i][1] * Pi[1][j], et(l2))]) or '0' for j in range(2)] for i in range(2)]
        wcells = [[plus([(P[i][0] * Pi[0][j], et(l2)), (P[i][1] * Pi[1][j], et(l1))]) or '0' for j in range(2)] for i in range(2)]
        tcells = [[cells[j][i] for j in range(2)] for i in range(2)]
        meta = {'A': A}
    else:
        l = rng.choice([1, 2, -1, 3])
        n = nz(rng, -3, 3)
        A = [[l, n], [0, l]] if rng.random() < 0.5 else [[l, 0], [n, l]]
        e = et(l)
        cells = [[e if i == j else '0' if A[i][j] == 0 else ctex(n, 't' + e) for j in range(2)] for i in range(2)]
        wcells = [[e if i == j else '0' if A[i][j] == 0 else ctex(n, e) for j in range(2)] for i in range(2)]
        tcells = [[cells[j][i] for j in range(2)] for i in range(2)]
        meta = {'A': A}

    def mt(c):
        return '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join(r) for r in c)) + ' \\end{pmatrix}'
    ans = mt(cells)
    wr = [mt(wcells), mt(tcells) if mt(tcells) != ans else mt([[c.replace('e^{', 'e^{-') if c not in ('0',) else c for c in r] for r in cells]), mt([['1' if i == j else c for j, c in enumerate(r)] for i, r in enumerate(cells)])]
    st = f'$A = {mtex(A)}$ のとき，行列の指数関数 $e^{{tA}}$ を求めよ．'
    sol = [f'$A$ を対角化すると $A = P\\begin{{pmatrix}} \\lambda_1 & 0 \\\\ 0 & \\lambda_2 \\end{{pmatrix}}P^{{-1}}$ で，$e^{{tA}} = P\\begin{{pmatrix}} e^{{\\lambda_1t}} & 0 \\\\ 0 & e^{{\\lambda_2t}} \\end{{pmatrix}}P^{{-1}}$．', f'計算して $e^{{tA}} = {ans}$．'] if kind == 'diag' else [f"$A = {ctex(A[0][0], 'E')} + N$($N^{{2}} = O$)と分けると $e^{{tA}} = {et(A[0][0])}(E + tN)$．", f'よって $e^{{tA}} = {ans}$．']
    return mk('行列の指数関数', '発展', st, ans, wr, ['対角化できれば $Pe^{tD}P^{-1}$．$A = \\lambda E + N$($N$ はべき零)なら $e^{\\lambda t}(E + tN + \\cdots)$．'], sol, rng, meta)

U = ['偏微分・重積分(編入対策)', '微分方程式(編入対策)']

def _s(key, name, gen, unit, level='標準', points=10, height=1 / 3):
    return ProblemType(key, name, level, gen, intro='', points=points, height=height, unit=unit)

PDI = [_s('tr_polar_pd', '極座標への変換と偏導関数', g_polar_pd, U[0]), _s('tr_taylor2', '2変数のテイラー展開(2次まで)', g_taylor2, U[0], height=1 / 4), _s('tr_maxmin_disk', '閉じた円板での最大・最小', g_maxmin_disk, U[0]), _s('tr_triple', '3重積分', g_triple, U[0], height=1 / 4), _s('tr_cyl_sph', '円柱座標・球座標による3重積分', g_cyl_sph, U[0]), _s('tr_volume', 'いろいろな立体の体積', g_volume, U[0], level='発展')]

ODE = [_s('tr_euler', 'オイラー型の微分方程式', g_euler, U[1]), _s('tr_var_param', '定数変化法(2階)', g_var_param, U[1], level='発展'), _s('tr_subst', '変数変換による微分方程式の解法', g_subst, U[1], height=1 / 4), _s('tr_sys_ode', '連立線形微分方程式(固有値)', g_sys_ode, U[1]), _s('tr_matexp', '行列の指数関数', g_matexp, U[1], level='発展')]
