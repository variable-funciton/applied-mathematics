# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import itertools
import math
import random

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import _ch, trm
from .hen_book2 import PT
from .hen_book4 import fs
from .hen_book6 import pw
from .hen_book7 import jn, lim_
from .hen_book8 import eig_line, mk_
from .lib_book import dfr, dm
from .lx_book import cv, fac, mt, prim, tr
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .tr_linalg import null_basis
from .vb_book import add


L = '\\lambda'

R3 = '\\sqrt{3}'

S1, C1_ = ('\\sin t', '\\cos t')

def g_curve(rng):
    kind, a = (rng.choice(['cyc', 'cyc', 'ast', 'card']), rng.randint(1, 6))
    A = lambda s: co(a, s)
    a2 = a * a
    if kind == 'cyc':
        t0, m, mt_, sn, cs = rng.choice([(F(1, 2), '', '1', '1', F(0)), (F(1, 3), R3, R3, '\\dfrac{\\sqrt{3}}{2}', F(1, 2)), (F(2, 3), '\\dfrac{\\sqrt{3}}{3}', '\\dfrac{\\sqrt{3}}{3}', '\\dfrac{\\sqrt{3}}{2}', F(-1, 2))])
        q3 = rng.choice(['len', 'len', 'vol'])
        ph = rng.choice([F(2), F(1), F(2, 3), F(4, 3)])
        X, Y = (f"{('' if a == 1 else a)}(t - {S1})" if a > 1 else f't - {S1}', f'{a}(1 - {C1_})' if a > 1 else f'1 - {C1_}')
        T, P = (fs(t0), fs(ph))
        y0 = a * (1 - cs)
        x0 = add(fs(t0 * a), '-' + (str(a) if t0 == F(1, 2) else fs(F(a, 2), R3)))
        b = {F(1, 2): fs(F(a, 2)), F(1, 3): fs(F(a, 3), '\\sqrt{3}\\pi'), F(2, 3): fs(F(2 * a, 9), '\\sqrt{3}\\pi')}[t0]
        tan_ = f'y = {m}x + {2 * a} - {b}'
        rng_ = '(0 \\leqq t \\leqq 2\\pi)'
        st = '媒介変数 $t$ で表された曲線(サイクロイド)' + dm(f'x = {X},\\qquad y = {Y}\\qquad {rng_}') + 'について，次の問いに答えよ．' + BR + f'(1) $t = {T}$ に対応する点における接線の方程式を求めよ．' + BR + '(2) この曲線と $x$ 軸で囲まれた図形の面積を求めよ．' + BR + (f'(3) この曲線の $0 \\leqq t \\leqq {P}$ の部分の長さを求めよ．' if q3 == 'len' else '(3) (2) の図形を，$x$ 軸のまわりに1回転してできる立体の体積を求めよ．')
        dx = Y
        dy = A(S1)
        sol = ['(1) $t$ で微分すると' + dm(f'\\dfrac{{dx}}{{dt}} = {dx},\\qquad \\dfrac{{dy}}{{dt}} = {dy}') + 'なので' + dm(f'\\dfrac{{dy}}{{dx}} = \\dfrac{{{dy}}}{{{dx}}} = \\dfrac{{{S1}}}{{1 - {C1_}}}' if a > 1 else f'\\dfrac{{dy}}{{dx}} = \\dfrac{{{S1}}}{{1 - {C1_}}}') + f'$t = {T}$ では，$\\sin t = {sn}$，$\\cos t = {dfr(cs)}$ なので，傾きは ${mt_}$ で，接点の座標は' + dm(f'\\left({x0},\\ {dfr(y0)}\\right)') + 'よって，接線の方程式は' + dm(f'y - {dfr(y0)} = ' + (f'{m}\\left\\{{x - \\left({x0}\\right)\\right\\}}' if m else f'x - \\left({x0}\\right)')) + '整理すると' + dm(tan_), f"(2) $0 \\leqq t \\leqq 2\\pi$ で $y \\geqq 0$ であり，$t$ が $0$ から $2\\pi$ まで動くと，$x$ は $0$ から ${fs(2 * a)}$ まで増加する．$dx = {('(' + dx + ')' if a == 1 else dx)}\\,dt$ なので" + dm(f"\\int_{{0}}^{{{fs(2 * a)}}} y\\,dx = \\int_{{0}}^{{2\\pi}} {('' if a == 1 else a2)}(1 - {C1_})^{{2}}\\,dt = {('' if a == 1 else a2)}\\int_{{0}}^{{2\\pi}} \\left(1 - 2{C1_} + \\cos^{{2}} t\\right)dt"), '$\\displaystyle \\int_{0}^{2\\pi} \\cos t\\,dt = 0$，$\\displaystyle \\int_{0}^{2\\pi} \\cos^{2} t\\,dt = \\int_{0}^{2\\pi} \\dfrac{1 + \\cos 2t}{2}\\,dt = \\pi$ なので，面積は' + dm((f'{a2}' if a > 1 else '') + f'(2\\pi - 0 + \\pi) = {fs(3 * a2)}')]
        A2 = fs(3 * a2)
        if q3 == 'len':
            c = {F(2): F(-1), F(1): F(0), F(2, 3): F(1, 2), F(4, 3): F(-1, 2)}[ph]
            v = 4 * a * (1 - c)
            sol += ['(3) 半角の公式 $1 - \\cos t = 2\\sin^{2}\\dfrac{t}{2}$ を使うと' + dm(f"\\left(\\dfrac{{dx}}{{dt}}\\right)^{{2}} + \\left(\\dfrac{{dy}}{{dt}}\\right)^{{2}} = {('' if a == 1 else a2)}\\left\\{{(1 - {C1_})^{{2}} + \\sin^{{2}} t\\right\\}}") + dm(f"= {('' if a == 1 else a2)}(2 - 2{C1_}) = {4 * a2}\\sin^{{2}}\\dfrac{{t}}{{2}}"), f'$0 \\leqq t \\leqq {P}$ では $\\sin\\dfrac{{t}}{{2}} \\geqq 0$ なので，求める長さは' + dm(f'\\int_{{0}}^{{{P}}} {2 * a}\\sin\\dfrac{{t}}{{2}}\\,dt = \\left[-{4 * a}\\cos\\dfrac{{t}}{{2}}\\right]_{{0}}^{{{P}}}') + dm(f'= -{4 * a}\\left(\\cos {fs(ph / 2)} - 1\\right) = {dfr(v)}')]
            A3, bad = (dfr(v), [dfr(x) for x in (2 * v, v / 2, v + a, v + 2 * a, v + 3 * a)])
        else:
            v = 5 * a ** 3
            sol += ['(3) 体積は $\\displaystyle \\pi\\int y^{2}\\,dx$ なので' + dm(f'\\pi\\int_{{0}}^{{{fs(2 * a)}}} y^{{2}}\\,dx = {fs(a ** 3)}\\int_{{0}}^{{2\\pi}} (1 - {C1_})^{{3}}\\,dt') + dm(f'= {fs(a ** 3)}\\int_{{0}}^{{2\\pi}} \\left(1 - 3{C1_} + 3\\cos^{{2}} t - \\cos^{{3}} t\\right)dt'), '$\\cos^{3} t = (1 - \\sin^{2} t)\\cos t$ なので $\\displaystyle \\int_{0}^{2\\pi} \\cos^{3} t\\,dt = \\left[\\sin t - \\dfrac{\\sin^{3} t}{3}\\right]_{0}^{2\\pi} = 0$ である．よって，体積は' + dm(f"{fs(a ** 3)}(2\\pi - 0 + 3\\pi - 0) = {fs(v, chr(92) + 'pi^{2}')}")]
            A3, bad = (fs(v, '\\pi^{2}'), [fs(x, '\\pi^{2}') for x in (v * 2, F(v, 2), 3 * a ** 3, v + 1)])
        ans = [tan_, A2, A3]
        meta = {'q': q3, 't0': float(t0) * math.pi, 'ph': float(ph) * math.pi}
        hint = ['(1) $\\dfrac{dy}{dx} = \\dfrac{dy}{dt} \\div \\dfrac{dx}{dt}$ を使う．', '(3) 長さでは $1 - \\cos t = 2\\sin^{2}\\dfrac{t}{2}$ を使う．' if q3 == 'len' else '(3) $(1 - \\cos t)^{3}$ を展開して，項ごとに積分する．']
    elif kind == 'ast':
        q3 = rng.choice(['area', 'vol'])
        Xa, Ya = (A('\\cos^{3} t'), A('\\sin^{3} t'))
        H = '\\dfrac{\\pi}{2}'
        st = '媒介変数 $t$ で表された曲線(アステロイド)' + dm(f'x = {Xa},\\qquad y = {Ya}\\qquad (0 \\leqq t \\leqq 2\\pi)') + 'について，次の問いに答えよ．' + BR + f'(1) $0 < t < {H}$ のとき，$t$ に対応する点における接線と，$x$ 軸，$y$ 軸の交点を，それぞれ $\\mathrm{{P}}$，$\\mathrm{{Q}}$ とする．$\\mathrm{{P}}$，$\\mathrm{{Q}}$ の座標を $t$ で表し，線分 $\\mathrm{{PQ}}$ の長さが $t$ によらず一定であることを示せ．' + BR + '(2) この曲線の全体の長さを求めよ．' + BR + ('(3) この曲線で囲まれた図形の面積を求めよ．' if q3 == 'area' else '(3) この曲線で囲まれた図形を，$x$ 軸のまわりに1回転してできる立体の体積を求めよ．')
        cx, sx = (A(C1_), A(S1))
        sol = ['(1) $t$ で微分すると' + dm(f'\\dfrac{{dx}}{{dt}} = -{3 * a}\\cos^{{2}} t\\sin t,\\qquad \\dfrac{{dy}}{{dt}} = {3 * a}\\sin^{{2}} t\\cos t') + 'なので' + dm('\\dfrac{dy}{dx} = -\\dfrac{\\sin t}{\\cos t}') + 'よって，接線の方程式は' + dm(f'y - {Ya} = -\\dfrac{{\\sin t}}{{\\cos t}}\\left(x - {Xa}\\right)'), f"$y = 0$ とすると，$x = {Xa} + {A(chr(92) + 'sin^{2} t' + chr(92) + 'cos t')} = {cx}$ である．$x = 0$ とすると，$y = {Ya} + {A(chr(92) + 'sin t' + chr(92) + 'cos^{2} t')} = {sx}$ である．よって" + dm(f'\\mathrm{{P}}({cx},\\ 0),\\qquad \\mathrm{{Q}}(0,\\ {sx})') + dm(f"\\mathrm{{PQ}} = \\sqrt{{{(A(chr(92) + 'cos^{2} t') if a == 1 else str(a2) + chr(92) + 'cos^{2} t')} + {('' if a == 1 else a2)}\\sin^{{2}} t}} = {a}") + 'となり，$t$ によらず一定である．', f'(2) 曲線は $x$ 軸，$y$ 軸について対称なので，$0 \\leqq t \\leqq {H}$ の部分の長さを4倍すればよい．' + dm(f'\\left(\\dfrac{{dx}}{{dt}}\\right)^{{2}} + \\left(\\dfrac{{dy}}{{dt}}\\right)^{{2}} = {9 * a2}\\sin^{{2}} t\\cos^{{2}} t\\left(\\cos^{{2}} t + \\sin^{{2}} t\\right) = {9 * a2}\\sin^{{2}} t\\cos^{{2}} t') + f'$0 \\leqq t \\leqq {H}$ では $\\sin t\\cos t \\geqq 0$ なので，全体の長さは' + dm(f'4\\int_{{0}}^{{{H}}} {3 * a}\\sin t\\cos t\\,dt = {12 * a}\\left[\\dfrac{{\\sin^{{2}} t}}{{2}}\\right]_{{0}}^{{{H}}} = {6 * a}')]
        W = lambda n: F(math.prod(range(n - 1, 0, -2)), math.prod(range(n, 0, -2)))
        if q3 == 'area':
            v = F(3 * a2, 8)
            sol += [f'(3) 対称なので，第1象限の部分の面積を4倍すればよい．$x$ が $0$ から ${a}$ まで動くとき，$t$ は ${H}$ から $0$ まで動くので' + dm(f'4\\int_{{0}}^{{{a}}} y\\,dx = 4\\int_{{{H}}}^{{0}} {Ya} \\cdot \\left(-{3 * a}\\cos^{{2}} t\\sin t\\right)dt = {12 * a2}\\int_{{0}}^{{{H}}} \\sin^{{4}} t\\cos^{{2}} t\\,dt'), f'$\\sin^{{4}} t\\cos^{{2}} t = \\sin^{{4}} t - \\sin^{{6}} t$ で，$\\displaystyle \\int_{{0}}^{{{H}}} \\sin^{{4}} t\\,dt = \\dfrac{{3}}{{4}} \\cdot \\dfrac{{1}}{{2}} \\cdot \\dfrac{{\\pi}}{{2}} = {fs(W(4) / 2)}$，$\\displaystyle \\int_{{0}}^{{{H}}} \\sin^{{6}} t\\,dt = \\dfrac{{5}}{{6}} \\cdot \\dfrac{{3}}{{4}} \\cdot \\dfrac{{1}}{{2}} \\cdot \\dfrac{{\\pi}}{{2}} = {fs(W(6) / 2)}$ なので' + dm(f'{12 * a2}\\left({fs(W(4) / 2)} - {fs(W(6) / 2)}\\right) = {fs(v)}')]
            bad = [fs(x) for x in (v / 4, v * 2, 3 * v, v + 1)]
        else:
            v = F(32 * a ** 3, 105)
            sol += [f'(3) $y$ 軸について対称なので，$x \\geqq 0$ の部分の体積を2倍すればよい．$x$ が $0$ から ${a}$ まで動くとき，$t$ は ${H}$ から $0$ まで動くので' + dm(f"2\\pi\\int_{{0}}^{{{a}}} y^{{2}}\\,dx = 2\\pi\\int_{{{H}}}^{{0}} {co(a2, chr(92) + 'sin^{6} t')} \\cdot \\left(-{3 * a}\\cos^{{2}} t\\sin t\\right)dt") + dm(f'= {fs(6 * a ** 3)}\\int_{{0}}^{{{H}}} \\sin^{{7}} t\\cos^{{2}} t\\,dt'), f'$\\sin^{{7}} t\\cos^{{2}} t = \\sin^{{7}} t - \\sin^{{9}} t$ で，$\\displaystyle \\int_{{0}}^{{{H}}} \\sin^{{7}} t\\,dt = \\dfrac{{6}}{{7}} \\cdot \\dfrac{{4}}{{5}} \\cdot \\dfrac{{2}}{{3}} = \\dfrac{{16}}{{35}}$，$\\displaystyle \\int_{{0}}^{{{H}}} \\sin^{{9}} t\\,dt = \\dfrac{{8}}{{9}} \\cdot \\dfrac{{16}}{{35}} = \\dfrac{{128}}{{315}}$ なので' + dm(f'{fs(6 * a ** 3)}\\left(\\dfrac{{16}}{{35}} - \\dfrac{{128}}{{315}}\\right) = {fs(v)}')]
            bad = [fs(x) for x in (v / 2, v * 2, 3 * v, v + 1)]
        ans = [f'\\mathrm{{P}}({cx},\\ 0),\\ \\mathrm{{Q}}(0,\\ {sx}),\\ \\mathrm{{PQ}} = {a}', str(6 * a), fs(v)]
        meta = {'q': q3}
        hint = ['(1) 接線の方程式で $y = 0$，$x = 0$ とおく．', '(2)，(3) 対称性を使って，第1象限の部分だけを計算する．']
    else:
        s, ver_ = (rng.choice([1, -1]), rng.random() < 0.5)
        pm, cs = ('+' if s > 0 else '-', '\\cos\\theta')
        r_ = f"{('' if a == 1 else a)}(1 {pm} {cs})" if a > 1 else f'1 {pm} {cs}'
        rk = f'({r_})' if a == 1 else r_
        Dx = f"-{('' if a == 1 else a)}(1 {pm} 2{cs})\\sin\\theta"
        Dy = f"{('' if a == 1 else a)}(2\\cos^{{2}}\\theta + {cs} - 1)" if s > 0 else f"-{('' if a == 1 else a)}(2\\cos^{{2}}\\theta - {cs} - 1)"
        if a == 1:
            Dy = f'2\\cos^{{2}}\\theta + {cs} - 1' if s > 0 else f'1 + {cs} - 2\\cos^{{2}}\\theta'
        axis = 'y' if ver_ else 'x'
        th = (F(2, 3) if s > 0 else F(1, 3)) if ver_ else F(1, 3) if s > 0 else F(2, 3)
        px, py = (F(-s * a, 4), F(a, 4)) if ver_ else (F(3 * s * a, 4), F(3 * a, 4))
        pt = f'\\left({dfr(px)},\\ {fs(py, R3)}\\right)'
        v = F(3 * a2, 2)
        cv0 = F(1, 2) if th == F(1, 3) else F(-1, 2)
        st = f'極方程式 $r = {r_}$ $(0 \\leqq \\theta \\leqq 2\\pi)$ で表される曲線(カージオイド)について，次の問いに答えよ．' + BR + '(1) 曲線上の点の直交座標 $x$，$y$ を $\\theta$ で表し，$\\dfrac{dx}{d\\theta}$，$\\dfrac{dy}{d\\theta}$ を求めよ．' + BR + f'(2) $0 < \\theta < \\pi$ の範囲で，接線が ${axis}$ 軸に平行になる点の直交座標を求めよ．' + BR + '(3) この曲線で囲まれた図形の面積を求めよ．'
        fy = f"(2{cs} {('-' if s > 0 else '+')} 1)({cs} {('+' if s > 0 else '-')} 1)"
        sol = ['(1) $x = r\\cos\\theta$，$y = r\\sin\\theta$ なので' + dm(f'x = {rk}\\cos\\theta,\\qquad y = {rk}\\sin\\theta') + '積の微分公式で微分すると' + dm(f"\\dfrac{{dx}}{{d\\theta}} = {('-' if s > 0 else '')}{co(a, chr(92) + 'sin' + chr(92) + 'theta')}\\cos\\theta - {rk}\\sin\\theta = {Dx}") + dm(f"\\dfrac{{dy}}{{d\\theta}} = {('-' if s > 0 else '')}{co(a, chr(92) + 'sin^{2}' + chr(92) + 'theta')} + {rk}\\cos\\theta = {Dy}") + '($\\sin^{2}\\theta = 1 - \\cos^{2}\\theta$ を使った．)']
        if ver_:
            sol.append('(2) 接線が $y$ 軸に平行になるのは，$\\dfrac{dx}{d\\theta} = 0$，$\\dfrac{dy}{d\\theta} \\neq 0$ となる点である．$0 < \\theta < \\pi$ では $\\sin\\theta \\neq 0$ なので' + dm(f'1 {pm} 2{cs} = 0') + dm(f'\\cos\\theta = {dfr(cv0)},\\qquad \\theta = {fs(th)}'))
            sol.append(f'このとき，$\\dfrac{{dy}}{{d\\theta}} = {dfr(-s * a)} \\neq 0$ である．')
        else:
            sol.append('(2) 接線が $x$ 軸に平行になるのは，$\\dfrac{dy}{d\\theta} = 0$，$\\dfrac{dx}{d\\theta} \\neq 0$ となる点である．$\\dfrac{dy}{d\\theta} = 0$ を因数分解すると' + dm(f'{fy} = 0') + '$0 < \\theta < \\pi$ では $-1 < \\cos\\theta < 1$ なので' + dm(f'\\cos\\theta = {dfr(cv0)},\\qquad \\theta = {fs(th)}'))
            sol.append(f'このとき，$\\sin\\theta \\neq 0$，$1 {pm} 2\\cos\\theta = 2$ なので，$\\dfrac{{dx}}{{d\\theta}} \\neq 0$ である．')
        rr = a * (1 + s * cv0)
        sol[-1] += f'$r = {dfr(rr)}$ なので，求める点は' + dm(f'\\left({dfr(rr)}\\cos {fs(th)},\\ {dfr(rr)}\\sin {fs(th)}\\right) = {pt}')
        sol += ['(3) 極座標での面積の公式 $\\displaystyle \\dfrac{1}{2}\\int_{0}^{2\\pi} r^{2}\\,d\\theta$ より' + dm(f"\\dfrac{{1}}{{2}}\\int_{{0}}^{{2\\pi}} {('' if a == 1 else a2)}(1 {pm} \\cos\\theta)^{{2}}\\,d\\theta = {dfr(F(a2, 2))}\\int_{{0}}^{{2\\pi}} \\left(1 {pm} 2\\cos\\theta + \\cos^{{2}}\\theta\\right)d\\theta") + '$\\displaystyle \\int_{0}^{2\\pi} \\cos\\theta\\,d\\theta = 0$，$\\displaystyle \\int_{0}^{2\\pi} \\cos^{2}\\theta\\,d\\theta = \\pi$ なので' + dm(f'{dfr(F(a2, 2))}(2\\pi + \\pi) = {fs(v)}')]
        ans = [f'x = {rk}\\cos\\theta,\\ y = {rk}\\sin\\theta,\\ \\dfrac{{dx}}{{d\\theta}} = {Dx},\\ \\dfrac{{dy}}{{d\\theta}} = {Dy}', pt, fs(v)]
        bad = [fs(x) for x in (2 * v, v / 2, F(a2), v + 1)]
        meta = {'s': s, 'ver': ver_}
        hint = ['(2) $\\dfrac{dx}{d\\theta}$ と $\\dfrac{dy}{d\\theta}$ のどちらが $0$ になるときかを考える．', '(3) $\\dfrac{1}{2}\\displaystyle\\int r^{2}\\,d\\theta$ を使う．']
    return mk_('サイクロイド・アステロイド・カージオイド', st, ans, [(x, '係数と，積分の範囲を確かめよう．') for x in bad], hint, [lim_(x) for x in sol], rng, {'kind': kind, 'a': a, **meta})

def f_curve(m):
    a, k = (m['a'], m['kind'])
    T = [2 * math.pi * i / 120 for i in range(121)]
    if k == 'cyc':
        P = [(t - math.sin(t), 1 - math.cos(t)) for t in T]
        g = G(axes=True, W=5.4, H=2.4, ticks=False, wide=True).area(*P, color='blue')
        t = m['t0']
        q = (t - math.sin(t), 1 - math.cos(t))
        s = math.sin(t) / (1 - math.cos(t))
        d = 0.9 / math.hypot(1, s)
        return g.line((q[0] - d, q[1] - d * s), (q[0] + d, q[1] + d * s), color='red').dot(q, '').text((2 * math.pi, 0), fs(2 * a), 'below')
    g = G(axes=True, W=4.2, H=3.2, ticks=False, wide=True)
    if k == 'ast':
        g.area(*[(math.cos(t) ** 3, math.sin(t) ** 3) for t in T], color='blue').line((math.cos(0.9), 0), (0, math.sin(0.9)), color='red')
        return g.text((math.cos(0.9), 0), '\\mathrm{P}', 'below').text((0, math.sin(0.9)), '\\mathrm{Q}', 'left').text((1, 0), str(a), 'below right').text((0, 1), str(a), 'above left')
    R_ = lambda t: 1 + m['s'] * math.cos(t)
    g.area(*[(R_(t) * math.cos(t), R_(t) * math.sin(t)) for t in T], color='blue')
    s = m['s']
    q, d = ((-s / 4, math.sqrt(3) / 4), (0, 0.55)) if m['ver'] else ((3 * s / 4, 3 * math.sqrt(3) / 4), (0.6, 0))
    return g.line((q[0] - d[0], q[1] - d[1]), (q[0] + d[0], q[1] + d[1]), color='red').dot(q, '').text((2 * s, 0), str(2 * a * s), 'below right' if s > 0 else 'below left')

def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

dot = lambda a, b: sum((x * y for x, y in zip(a, b)))

vec = lambda v: '(' + jn((dfr(x) for x in v)) + ')'

lin3 = lambda n, d=0: add(*[trm(c, v) for c, v in zip(n, 'xyz')], trm(d, ''))

sub = lambda a, b: [x - y for x, y in zip(a, b)]

ov = lambda s: f'\\overrightarrow{{\\mathrm{{{s}}}}}'

def shf(v, c):
    return f"({v} {('-' if c > 0 else '+')} {abs(c)})" if c else v

@functools.lru_cache(None)
def _same_norm():
    D = {}
    for v in itertools.product(range(-4, 5), repeat=3):
        D.setdefault(dot(v, v), []).append(v)
    return {k: v for k, v in D.items() if k in (6, 9, 11, 14, 17, 18, 21)}

def g_space(rng):
    return often(g_tri if rng.random() < 0.55 else g_sph, 3000)(rng)

def g_tri(rng):
    A, B, C = ([rng.randint(-2, 3) for _ in range(3)] for _ in range(3))
    N = cross(sub(B, A), sub(C, A))
    if not any(N):
        raise Retry
    n = prim(N)
    if dot(n, n) not in (3, 6, 9, 11, 14) or n.count(0) or max(map(abs, N)) > 12:
        raise Retry
    d, g = (dot(n, A), next((x // y for x, y in zip(N, n) if y)))
    n2 = dot(n, n)
    k = rng.choice([-2, -1, 1, 2])
    H = [rng.randint(-2, 3) for _ in range(3)]
    if dot(n, H) != d:
        raise Retry
    D = [h + k * c for h, c in zip(H, n)]
    if max(map(abs, D)) > 7 or not any(D) or (not any(H)):
        raise Retry
    area2, V = (g * g * n2, F(abs(g * k) * n2, 6))
    dist, pl = (rq(F(k * k * n2)), f'{lin3(n, -d)} = 0')
    AB, AC = (sub(B, A), sub(C, A))
    st = f'座標空間に4点 $\\mathrm{{A}}{vec(A)}$，$\\mathrm{{B}}{vec(B)}$，$\\mathrm{{C}}{vec(C)}$，$\\mathrm{{D}}{vec(D)}$ がある．次の問いに答えよ．' + BR + '(1) 3点 $\\mathrm{A}$，$\\mathrm{B}$，$\\mathrm{C}$ を通る平面 $\\alpha$ の方程式を求めよ．' + BR + '(2) $\\mathrm{D}$ から平面 $\\alpha$ に下ろした垂線と $\\alpha$ の交点を $\\mathrm{H}$ とする．$\\mathrm{H}$ の座標と，線分 $\\mathrm{DH}$ の長さを求めよ．' + BR + '(3) 四面体 $\\mathrm{ABCD}$ の体積を求めよ．'
    S = rq(F(area2, 4))
    td = lambda c, x: f'{x}' if not c else add(str(x) if x else '0', co(c, 't'))
    Pt = [td(c, x) for c, x in zip(n, D)]
    sol = [f"(1) ${ov('AB')} = {vec(AB)}$，${ov('AC')} = {vec(AC)}$ の両方に垂直なベクトルは，外積で求められる．" + dm(f"{ov('AB')} \\times {ov('AC')} = {vec(N)}") + (f'これは ${vec(n)}$ に平行なので，' if g != 1 else '') + f'法線ベクトルを ${vec(n)}$ とする．$\\alpha$ は $\\mathrm{{A}}{vec(A)}$ を通るので' + dm(add(*[co(c, shf(v, x)) if x or abs(c) == 1 or (not c) else trm(c, v) for c, v, x in zip(n, 'xyz', A) if c]) + ' = 0') + '整理すると' + dm(pl), f'(2) 直線 $\\mathrm{{DH}}$ は法線ベクトルに平行なので，$t$ を実数として $\\mathrm{{H}}({jn(Pt)})$ と表せる．$\\mathrm{{H}}$ は $\\alpha$ の上にあるので，(1) の式に代入して' + dm(f"{add(*[co(c, '(' + p + ')') if ' ' in p or p[:2] == '-t' or ('-' in p and 't' in p) else trm(c, p) if 't' in p else str(c * int(p)) for c, p in zip(n, Pt) if c], str(-d))} = 0") + dm(f"{co(n2, 't')} {('+' if k > 0 else '-')} {abs(k) * n2} = 0") + f'よって $t = {-k}$ なので' + dm(f'\\mathrm{{H}}{vec(H)}') + ('$\\mathrm{DH}$ の長さは，法線ベクトルの大きさに等しいので' if abs(k) == 1 else f'$\\mathrm{{DH}}$ の長さは，法線ベクトルの大きさの ${abs(k)}$ 倍なので') + dm(f"\\mathrm{{DH}} = {('' if abs(k) == 1 else abs(k))}\\sqrt{{{' + '.join((f'{pn(c)}^{{2}}' for c in n))}}} = {dist}"), '(3) 三角形 $\\mathrm{ABC}$ の面積は，外積の大きさの半分なので' + dm(f"\\dfrac{{1}}{{2}}\\left|{ov('AB')} \\times {ov('AC')}\\right| = \\dfrac{{1}}{{2}}\\sqrt{{{' + '.join((f'{pn(c)}^{{2}}' for c in N))}}} = {S}") + 'これを底面とみると，高さは $\\mathrm{DH}$ なので，体積は' + dm(f'\\dfrac{{1}}{{3}} \\cdot {S} \\cdot {dist} = {dfr(V)}')]
    ans = [pl, f'\\mathrm{{H}}{vec(H)},\\ \\mathrm{{DH}} = {dist}', dfr(V)]
    bad = [dfr(x) for x in (2 * V, 3 * V, 6 * V, V / 2, V + 1)]
    return mk_('空間の平面・直線・球面', st, ans, [(x, '三角形の面積は外積の大きさの $\\dfrac{1}{2}$，体積は底面積×高さの $\\dfrac{1}{3}$ である．') for x in bad], ['(1) $\\overrightarrow{\\mathrm{AB}} \\times \\overrightarrow{\\mathrm{AC}}$ は，平面に垂直である．', '(2) 直線 $\\mathrm{DH}$ は，平面の法線ベクトルに平行である．'], sol, rng, {'kind': 'tri', 'pts': (A, B, C, D)})

def g_sph(rng):
    N2 = rng.choice(list(_same_norm()))
    vs = rng.sample(_same_norm()[N2], 3)
    c = [rng.randint(-3, 4) for _ in range(3)]
    P, Q1, Q2 = ([x + y for x, y in zip(c, v)] for v in vs)
    if vs[1] == [-x for x in vs[2]] or 0 in c[:2] or max((abs(x) for q in (P, Q1, Q2) for x in q)) > 6:
        raise Retry
    u = prim(sub(Q2, Q1))
    k = next((x // y for x, y in zip(sub(Q2, Q1), u) if y))
    if k < 0:
        Q1, Q2, k = (Q2, Q1, -k)
    M = [x - y for x, y in zip(Q1, u)]
    if k > 4 or u.count(0) > 1 or max(map(abs, M)) > 7:
        raise Retry
    e = dot(c, c) - N2
    R, u2 = (rq(F(N2)), dot(u, u))
    sq = ' + '.join((f'{v}^{{2}}' for v in 'xyz'))
    eqS = add(sq, *[trm(-2 * x, v) for x, v in zip(c, 'xyz')], trm(e, '')) + ' = 0'
    v = vs[0]
    nv = prim(list(v))
    tp = f'{lin3(nv, -dot(nv, P))} = 0'
    ln = jn((add(str(m_) if m_ else '0', co(w, 't')) if w else str(m_) for m_, w in zip(M, u)))
    ln2 = ',\\quad '.join((f"{n_} = {(add(str(m_) if m_ else '0', co(w, 't')) if w else m_)}" for n_, m_, w in zip('xyz', M, u)))
    st = f'球面 $S:\\ {eqS}$ について，次の問いに答えよ．' + BR + '(1) $S$ の中心の座標と半径を求めよ．' + BR + f'(2) $S$ の上の点 $\\mathrm{{P}}{vec(P)}$ における $S$ の接平面の方程式を求めよ．' + BR + f'(3) 点 $\\mathrm{{M}}{vec(M)}$ を通り，方向ベクトルが ${vec(u)}$ の直線と，$S$ の2つの交点の座標を求めよ．また，その2点の間の距離を求めよ．'
    dl = rq(F(k * k * u2))
    MC = sub(M, c)
    b1 = 2 * dot(MC, u)
    c1 = dot(MC, MC) - N2
    qd = add(co(u2, 't^{2}'), trm(b1, 't'), str(c1))
    ls = add(*[co(1, shf(n_, x)) + '^{2}' for n_, x in zip('xyz', c)])
    tt = lambda m_, w: add(co(w, 't'), str(m_)) if w else str(m_)
    sq3 = ' + '.join((f'({tt(m_, w)})^{{2}}' if ' ' in tt(m_, w) or '-' in tt(m_, w) or len(tt(m_, w)) > 1 else f'{tt(m_, w)}^{{2}}' for m_, w in zip(MC, u)))
    sol = ['(1) $x$，$y$，$z$ のそれぞれについて平方完成すると' + dm(f"{ls} = {' + '.join((f'{x * x}' for x in c if x))} {('-' if e > 0 else '+')} {abs(e)} = {N2}" if e else f'{ls} = {N2}') + 'よって' + dm(f'\\text{{中心}}\\ {vec(c)},\\quad \\text{{半径}}\\ {R}'), f"(2) 中心を $\\mathrm{{C}}$ とすると，接平面は ${ov('CP')} = {vec(v)}$ に垂直である．" + (f'これは ${vec(nv)}$ に平行なので，法線ベクトルを ${vec(nv)}$ とする．' if list(v) != nv else '') + f'$\\mathrm{{P}}{vec(P)}$ を通るので' + dm(add(*[co(a_, shf(n_, x)) if x or abs(a_) == 1 else trm(a_, n_) for a_, n_, x in zip(nv, 'xyz', P) if a_]) + ' = 0') + '整理すると' + dm(tp), '(3) 直線の上の点は，$t$ を実数として' + dm(ln2) + 'と表せる．これを (1) の平方完成した式に代入すると' + dm(f'{sq3} = {N2}') + '展開して整理すると' + dm(f'{qd} = 0') + dm(f"{co(u2, '(t - 1)')}(t - {k + 1}) = 0"), f'よって $t = 1,\\ {k + 1}$ で，交点の座標は' + dm(f'{vec(Q1)},\\qquad {vec(Q2)}') + ('2点の間の距離は，方向ベクトルの大きさに等しいので' if k == 1 else f'2点の間の距離は，方向ベクトルの大きさの ${k}$ 倍なので') + dm(f"{('' if k == 1 else k)}\\sqrt{{{' + '.join((f'{pn(x)}^{{2}}' for x in u))}}} = {dl}")]
    del ln
    ans = [f'\\text{{中心}}\\ {vec(c)},\\ \\text{{半径}}\\ {R}', tp, f'{vec(Q1)},\\ {vec(Q2)},\\ \\text{{距離}}\\ {dl}']
    G3 = lambda p, q, s: f'{vec(p)},\\ {vec(q)},\\ \\text{{距離}}\\ {s}'
    return mk_('空間の平面・直線・球面', st, ans, [(G3(Q1, Q2, rq(F((k + 1) ** 2 * u2))), '2つの $t$ の差を考えよう．'), (G3(M, Q2, dl), '求めた点が，球面の式をみたすか確かめよう．'), (G3(Q1, [x + y for x, y in zip(Q2, u)], dl), '求めた点が，球面の式をみたすか確かめよう．')], ['(2) 接平面は，中心と接点を結ぶ直線に垂直である．', '(3) 直線の上の点を $t$ で表して，球面の式に代入する．'], sol, rng, {'kind': 'sph', 'C': c, 'r2': N2, 'P': P, 'M': M, 'u': u})

RV, NB = ('\\vec{r}', '\\nabla')

def rn(c, n, v=''):
    c = F(c)
    if c == 0:
        return '0'
    s, c = ('-' if c < 0 else '', abs(c))
    top = '' if c == 1 else dfr(c)
    if n >= 0:
        t = '' if n == 0 else 'r' if n == 1 else f'r^{{{n}}}'
        t = top + t + v
        return s + (t or '1')
    d = 'r' if n == -1 else f'r^{{{-n}}}'
    return s + f"\\dfrac{{{top or '1'}}}{{{d}}}{v}"

def g_rvec(rng):
    kind = rng.choice(['pow', 'pow', 'flux', 'flux', 'rot'])
    head = '$\\vec{r} = (x,\\ y,\\ z)$ とし，$r = |\\vec{r}| = \\sqrt{x^{2} + y^{2} + z^{2}}$ とする．ただし，$r \\neq 0$ とする．'
    drx = '\\dfrac{\\partial r}{\\partial x} = \\dfrac{2x}{2\\sqrt{x^{2} + y^{2} + z^{2}}} = \\dfrac{x}{r}'
    if kind == 'pow':
        c, n = (rng.choice([1, 1, 2, 3, 4]), rng.choice([-5, -4, -3, -2, -1, 3, 4, 5, 6]))
        f = rn(c, n)
        g1, g2, g3 = (rn(c * n, n - 2, RV), rn(c * (n + 3), n), rn(c * n * (n + 1), n - 2))
        st = head + '次のものを求めよ．' + BR + f'(1) 勾配 $\\displaystyle {NB}\\left({f}\\right)$' + BR + f'(2) 発散 $\\displaystyle {NB} \\cdot \\left({rn(c, n, RV)}\\right)$' + BR + f'(3) $\\displaystyle {NB} \\cdot {NB}\\left({f}\\right)$'
        sol = ['(1) $r$ を $x$ で偏微分すると' + dm(drx) + 'である．合成関数の微分より' + dm(f"\\dfrac{{\\partial}}{{\\partial x}}\\left({f}\\right) = {rn(c * n, n - 1)} \\cdot \\dfrac{{x}}{{r}} = {rn(c * n, n - 2, 'x')}") + '$y$，$z$ についても同じなので，3つの成分をまとめて' + dm(f'{NB}\\left({f}\\right) = {g1}'), '(2) 第1成分 $' + rn(c, n, 'x') + '$ を $x$ で偏微分すると，積の微分公式と (1) より' + dm(f"\\dfrac{{\\partial}}{{\\partial x}}\\left({rn(c, n, 'x')}\\right) = {add(rn(c, n), rn(c * n, n - 2, 'x^{2}'))}") + '$y$，$z$ についても同じように計算してたすと，$x^{2} + y^{2} + z^{2} = r^{2}$ なので' + dm(f"{NB} \\cdot \\left({rn(c, n, RV)}\\right) = {add(rn(3 * c, n), rn(c * n, n - 2) + '(x^{2} + y^{2} + z^{2})')}") + dm(f'= {add(rn(3 * c, n), rn(c * n, n))} = {g2}'), f'(3) (1) より，${NB} \\cdot \\left({g1}\\right)$ を求めればよい．これは，(2) の計算で，$r$ の指数を ${n}$ から ${n - 2}$ に，係数を ${c}$ から ${c * n}$ にかえたものなので' + dm(f'{NB} \\cdot {NB}\\left({f}\\right) = {add(rn(3 * c * n, n - 2), rn(c * n * (n - 2), n - 2))} = {g3}')]
        ans = [g1, g2, g3]
        bad = [rn(c * n * x, n - 2) for x in (n - 1, n + 3, n + 2, n)] + [rn(c * n * (n + 1), n)]
        w, hint = ('(2) の計算を，指数と係数をかえて使おう．', ['(1) $\\dfrac{\\partial r}{\\partial x} = \\dfrac{x}{r}$ を使う．', '(3) (1) の結果は，(2) と同じ形のベクトル場である．'])
        meta = {'c': c, 'n': n}
    elif kind == 'flux':
        c, n, a = (rng.choice([1, 2, 3, 4]), rng.choice([-5, -4, -3, -2, -1, 1, 2, 3]), rng.randint(2, 4))
        if (c, n) == (1, 2):
            raise Retry
        Fv = rn(c, n, RV)
        dv = rn(c * (n + 3), n)
        fl = 4 * c * F(a) ** (n + 3)
        v = fl - 4 * c
        st = head + f'ベクトル場 $\\vec{{F}} = {Fv}$ について，次の問いに答えよ．' + BR + f'(1) 発散 ${NB} \\cdot \\vec{{F}}$ を $r$ で表せ．' + BR + f'(2) 原点を中心とする半径 ${a}$ の球面を $S$，その外向きの単位法線ベクトルを $\\vec{{n}}$ とする．面積分 $\\displaystyle \\iint_{{S}} \\vec{{F}} \\cdot \\vec{{n}}\\,dS$ の値を求めよ．' + BR + f'(3) 2つの球面 $r = 1$ と $r = {a}$ ではさまれた部分を $V$ とする．$\\displaystyle \\iiint_{{V}} {NB} \\cdot \\vec{{F}}\\,dV$ の値を求めよ．'
        sol = ['(1) $r$ を $x$ で偏微分すると' + dm(drx) + f"なので，$\\vec{{F}}$ の第1成分 ${rn(c, n, 'x')}$ を $x$ で偏微分すると" + dm(f"\\dfrac{{\\partial}}{{\\partial x}}\\left({rn(c, n, 'x')}\\right) = {rn(c, n)} + x \\cdot {(chr(92) + 'left(' + rn(c * n, n - 1) + chr(92) + 'right)' if n < 0 else rn(c * n, n - 1))} \\cdot \\dfrac{{x}}{{r}} = {add(rn(c, n), rn(c * n, n - 2, 'x^{2}'))}") + '$y$，$z$ についても同じように計算してたすと，$x^{2} + y^{2} + z^{2} = r^{2}$ なので' + dm(f'{NB} \\cdot \\vec{{F}} = {add(rn(3 * c, n), rn(c * n, n))} = {dv}'), f'(2) $S$ の上では $r = {a}$ で，$\\vec{{n}} = \\dfrac{{\\vec{{r}}}}{{r}}$ である．$\\vec{{r}} \\cdot \\vec{{r}} = r^{{2}}$ なので' + dm(f'\\vec{{F}} \\cdot \\vec{{n}} = {rn(c, n - 1)}\\,\\vec{{r}} \\cdot \\vec{{r}} = {rn(c, n + 1)}' + ('' if n == -1 else f' = {dfr(c * F(a) ** (n + 1))}') if n != 1 else f"\\vec{{F}} \\cdot \\vec{{n}} = {('' if c == 1 else c)}\\vec{{r}} \\cdot \\vec{{r}} = {rn(c, 2)} = {c * a * a}") + f'これは $S$ の上で一定なので，$S$ の面積 $4\\pi \\cdot {a}^{{2}} = {4 * a * a}\\pi$ をかけて' + dm(f'\\iint_{{S}} \\vec{{F}} \\cdot \\vec{{n}}\\,dS = {dfr(c * F(a) ** (n + 1))} \\cdot {4 * a * a}\\pi = {fs(fl)}')]
        if n == -3:
            sol.append(f'(3) (1) より，$V$ の中では ${NB} \\cdot \\vec{{F}} = 0$ なので' + dm(f'\\iiint_{{V}} {NB} \\cdot \\vec{{F}}\\,dV = 0') + f'(検算) $V$ に発散定理を使うと，外側の球面での面積分 ${fs(fl)}$ から，内側の球面 $r = 1$ での面積分 ${fs(4 * c)}$ をひいた値になり，$0$ と一致する．')
        else:
            p_ = n + 2
            k = 4 * c * (n + 3)
            pr = '\\log r' if p_ == -1 else f'\\dfrac{{r^{{{p_ + 1}}}}}{{{p_ + 1}}}' if p_ > 0 else 'r' if p_ == 0 else f"-\\dfrac{{1}}{{{(-(p_ + 1) if p_ < -2 else '')}r{('^{' + str(-p_ - 1) + '}' if p_ < -2 else '')}}}"
            sol.append('(3) 半径 $r$ と $r + dr$ の球面にはさまれた部分の体積は，$4\\pi r^{2}\\,dr$ と考えられる(球座標で，角の部分を先に積分しても同じ式になる)．よって' + dm(f"\\iiint_{{V}} {NB} \\cdot \\vec{{F}}\\,dV = \\int_{{1}}^{{{a}}} {(chr(92) + 'left(' + dv + chr(92) + 'right)' if dv[0] == '-' else dv)} \\cdot 4\\pi r^{{2}}\\,dr = {fs(k)}\\int_{{1}}^{{{a}}} {rn(1, p_)}\\,dr".replace('} 1\\,dr', '} dr')) + dm(f'= {fs(k)}\\left[{pr}\\right]_{{1}}^{{{a}}} = {fs(v)}'))
            sol.append(f'(検算) $V$ に発散定理を使うと，外側の球面での面積分 ${fs(fl)}$ から，内側の球面 $r = 1$ での面積分 ${fs(4 * c)}$ をひいた値になり，一致する．')
        ans = [dv, fs(fl), fs(v)]
        bad = [fs(x) for x in (fl, v / 3, v + 4 * c, 2 * v, v + 1, v + 2, v + 3)]
        w, hint = ('積分の範囲は，原点からの距離が $1$ から外側の球面の半径までである．', ['(1) $\\dfrac{\\partial r}{\\partial x} = \\dfrac{x}{r}$ を使う．', '(2) 球面では $\\vec{n} = \\dfrac{\\vec{r}}{r}$ である．'])
        meta = {'c': c, 'n': n, 'a': a}
    else:
        p, q, s = (rng.randint(-3, 4) for _ in range(3))
        if (p, q, s).count(0) > 1 or len({abs(p), abs(q), abs(s)}) == 1:
            raise Retry
        W = [p, q, s]
        v = [add(trm(-s, 'y'), trm(q, 'z')), add(trm(s, 'x'), trm(-p, 'z')), add(trm(-q, 'x'), trm(p, 'y'))]
        ip = lin3(W)
        vt = lambda t: '\\left(' + jn(t) + '\\right)'
        st = '$\\vec{r} = (x,\\ y,\\ z)$，' + f'$\\vec{{\\omega}} = {vec(W)}$ とし，$\\vec{{v}} = \\vec{{\\omega}} \\times \\vec{{r}}$ とする．次の問いに答えよ．' + BR + '(1) $\\vec{v}$ の成分を求めよ．' + BR + f'(2) 発散 ${NB} \\cdot \\vec{{v}}$ と，回転 ${NB} \\times \\vec{{v}}$ を求めよ．' + BR + f'(3) $g = \\vec{{\\omega}} \\cdot \\vec{{r}}$ とする．勾配 ${NB} g$ と，発散 ${NB} \\cdot (g\\vec{{r}})$ を求めよ．'
        cr = [(p, p), (q, q), (s, s)]
        d3 = f"{co(4, '(' + ip + ')')}"
        sol = ['(1) 外積の定義より' + dm(f'\\vec{{v}} = \\vec{{\\omega}} \\times \\vec{{r}} = {vt(v)}'), '(2) 第1成分は $x$ を，第2成分は $y$ を，第3成分は $z$ をふくまないので' + dm(f'{NB} \\cdot \\vec{{v}} = 0 + 0 + 0 = 0') + '$\\vec{v} = (v_{1},\\ v_{2},\\ v_{3})$ とすると，回転は' + dm(f'{NB} \\times \\vec{{v}} = \\left(\\dfrac{{\\partial v_{{3}}}}{{\\partial y}} - \\dfrac{{\\partial v_{{2}}}}{{\\partial z}},\\ \\dfrac{{\\partial v_{{1}}}}{{\\partial z}} - \\dfrac{{\\partial v_{{3}}}}{{\\partial x}},\\ \\dfrac{{\\partial v_{{2}}}}{{\\partial x}} - \\dfrac{{\\partial v_{{1}}}}{{\\partial y}}\\right)') + dm('= ' + vt((f'{x} - {pn(-y)}' for x, y in cr)) + f' = {vec([2 * x for x in W])}') + 'これは $2\\vec{\\omega}$ に等しい．', f'(3) $g = {ip}$ なので' + dm(f'{NB} g = {vec(W)}') + f"$g\\vec{{r}}$ の第1成分 $gx$ を $x$ で偏微分すると，積の微分公式より $\\dfrac{{\\partial g}}{{\\partial x}}x + g = {add(trm(p, 'x'), 'g')}$ である．$y$，$z$ についても同じように計算してたすと" + dm(f'{NB} \\cdot (g\\vec{{r}}) = ({ip}) + 3g = 4g = {d3}')]
        ans = [vt(v), f'0,\\ {vec([2 * x for x in W])}', f'{vec(W)},\\ {d3}']
        bad = [f"{vec(W)},\\ {co(k, '(' + ip + ')')}" for k in (3, 2, 5)]
        w, hint = ('$g\\vec{r}$ の発散では，$g$ も偏微分する．', ['(2) 成分ごとに，どの文字をふくむかに注意する．', '(3) $g\\vec{r}$ の各成分は，$g$ と $x$，$y$，$z$ の積である．'])
        meta = {'w': W}
    return mk_('位置ベクトルの勾配・発散・回転', st, ans, [(x, w) for x in bad], hint, sol, rng, {'kind': kind, **meta})

PASTM = {((1, 2, 2), (1, 0, -1), (1, 1, 2)), ((2, 3, 0), (2, -3, -2), (3, 3, -1)), ((0, 1, 1), (1, 0, 1), (1, 1, 0)), ((2, 1, 0), (1, 2, 0), (1, 1, 1))}

@functools.lru_cache(None)
def _rec_bank():
    r, out, seen = (random.Random(20261231), [], set())
    for _ in range(60000):
        a, b, c, d, mu, p, q = (r.randint(-3, 4) for _ in range(7))
        h = (a + d) ** 2 - 4 * (a * d - b * c)
        if 0 in (b, c, mu, p) or h <= 0 or math.isqrt(h) ** 2 != h:
            continue
        ls = sorted([(a + d - math.isqrt(h)) // 2, (a + d + math.isqrt(h)) // 2, mu])
        if len(set(ls)) < 3 or 0 in ls or max(map(abs, ls)) > 4 or ((a, b, c, d, p, q).count(0) > 1):
            continue
        e = r.randrange(3)
        i, j = [x for x in range(3) if x != e]
        A = [[0] * 3 for _ in range(3)]
        A[i][i], A[i][j], A[j][i], A[j][j], A[e][e], A[i][e], A[j][e] = (a, b, c, d, mu, p, q)
        if r.random() < 0.5:
            A = tr(A)
        P = [prim(null_basis([[A[x][y] - (l if x == y else 0) for y in range(3)] for x in range(3)])[0]) for l in ls]
        key = tuple(map(tuple, A))
        if max((abs(x) for v in P for x in v)) > 2 or key in seen | PASTM:
            continue
        seen.add(key)
        out.append((A, ls, P))
    return out

@functools.lru_cache(None)
def _move_bank():
    out = []
    for ab, ac, ba, bc, ca, cb in itertools.product(range(5), repeat=6):
        off = (ab, ac, ba, bc, ca, cb)
        M = [[10 - ba - ca, ab, ac], [ba, 10 - ab - cb, bc], [ca, cb, 10 - ac - bc]]
        if off.count(0) not in (1, 2, 3) or min((M[i][i] for i in range(3))) < 4:
            continue
        t, m, d = _ch(M)
        s2, p2 = (t - 10, d // 10)
        h = s2 * s2 - 4 * p2
        if h <= 0 or math.isqrt(h) ** 2 != h or (s2 + math.isqrt(h)) % 2:
            continue
        ls = [10, (s2 + math.isqrt(h)) // 2, (s2 - math.isqrt(h)) // 2]
        if ls[2] <= 0 or ls[1] >= 10 or any((10 % l and l not in (4, 6, 8) for l in ls)):
            continue
        P = [prim(null_basis([[M[i][j] - (l if i == j else 0) for j in range(3)] for i in range(3)])[0]) for l in ls]
        if min(P[0]) <= 0 or max((abs(x) for v in P for x in v)) > 3:
            continue
        out.append((M, ls, P))
    return out

def comb3(c, P):
    return [sum((a * v[i] for a, v in zip(c, P))) for i in range(3)]

def g_rec3(rng):
    X = cv(['x_{n}', 'y_{n}', 'z_{n}'])
    X1, X0 = (cv(['x_{n + 1}', 'y_{n + 1}', 'z_{n + 1}']), cv(['x_{0}', 'y_{0}', 'z_{0}']))
    nm = 'xyz'
    if rng.random() < 0.55:
        A, ls, P = rng.choice(_rec_bank())
        c = [rng.choice([-2, -1, 1, 2, 3]) for _ in range(3)]
        v0 = comb3(c, P)
        if max(map(abs, v0)) > 7 or not any(v0):
            raise Retry
        rows = [f'{a}_{{n + 1}} = ' + add(*[trm(x, f'{b}_{{n}}') for x, b in zip(r, nm)]) for a, r in zip(nm, A)]
        z = [q.count(0) for q in A] + [q.count(0) for q in tr(A)]
        w = z.index(2)
        e_, wd = (w % 3, f"第{w % 3 + 1}{('行' if w < 3 else '列')}")
        if A[e_][e_] == 0:
            raise Retry
        ix = [i for i in range(3) if i != e_]
        en = lambda i, j: A[i][j] if i != j else f'-{L}' if A[i][i] == 0 else f'{A[i][i]} - {L}'
        t2, d2 = (A[ix[0]][ix[0]] + A[ix[1]][ix[1]], A[ix[0]][ix[0]] * A[ix[1]][ix[1]] - A[ix[0]][ix[1]] * A[ix[1]][ix[0]])
        rest = [l for l in ls if l != A[e_][e_]]
        gen = [add(*[pw(k * v[i], l) for k, v, l in zip(c, P, ls) if v[i]]) for i in range(3)]
        st = ('数列 $\\{x_{n}\\}$，$\\{y_{n}\\}$，$\\{z_{n}\\}$ が，$n = 0,\\ 1,\\ 2,\\ \\cdots$ に対して次の式をみたすとする．' + dm('\\left\\{\\begin{array}{l} ' + ' \\\\ '.join(rows) + ' \\end{array}\\right.') + f'ただし，$x_{{0}} = {v0[0]}$，$y_{{0}} = {v0[1]}$，$z_{{0}} = {v0[2]}$ とする．次の問いに答えよ．' + BR + '(1) $\\left\\{x_{n + 1},\\ y_{n + 1},\\ z_{n + 1}\\right\\}$ の式を' + dm(f'{X1} = A{X}') + 'と表すとき，行列 $A$ を求め，その固有値をすべて求めよ．' + BR + '(2) $A$ の各固有値に対する固有ベクトルを1つずつ求めよ．' + BR + '(3) $x_{n}$，$y_{n}$，$z_{n}$ を，それぞれ $n$ の式で表せ．').replace('$\\left\\{x_{n + 1},\\ y_{n + 1},\\ z_{n + 1}\\right\\}$ の式', '上の3つの式')
        sol = ['(1) 係数を並べて' + dm(f'A = {mt(A)}') + f'{wd}は，対角成分のほかがすべて $0$ なので，$|A - {L} E|$ を{wd}で展開すると' + dm(f"|A - {L} E| = ({A[e_][e_]} - {L}){mt([[en(i, j) for j in ix] for i in ix], 'vmatrix')}") + dm(f"= ({A[e_][e_]} - {L})\\left({add(L + '^{2}', trm(-t2, L), str(d2))}\\right) = ({A[e_][e_]} - {L}){''.join((fac(l) for l in rest))}") + f'これが $0$ になるので，固有値は ${L} = {jn(map(str, ls))}$ である．']
        for i, l in enumerate(ls):
            s, B = eig_line(A, l)
            sol.append(('(2) ' if i == 0 else '') + s + 'よって，固有ベクトルの1つは' + dm(f'\\vec{{p}}_{{{i + 1}}} = {cv(P[i])}'))
        A1 = f'A = {mt(A)},\\ {L} = {jn(map(str, ls))}'
        A2 = jn((f'{L} = {l}\\ \\text{{のとき}}\\ {cv(v)}' for l, v in zip(ls, P)))
        com = add(*[co(k, f'\\vec{{p}}_{{{i + 1}}}') for i, k in enumerate(c)])
        pl = add(*[pw(k, l) + f'\\,\\vec{{p}}_{{{i + 1}}}' if pw(k, l) not in ('1', '-1') else co(k, f'\\vec{{p}}_{{{i + 1}}}') for i, (k, l) in enumerate(zip(c, ls))])
        sol += ['(3) はじめの値を，固有ベクトルの1次結合で表す．$a\\vec{p}_{1} + b\\vec{p}_{2} + c\\vec{p}_{3}$ とおいて成分をくらべると' + dm(',\\quad '.join((f"{add(*[co(v[i], s_) for v, s_ in zip(P, 'abc') if v[i]])} = {v0[i]}" for i in range(3)))) + f'これを解くと $a = {c[0]}$，$b = {c[1]}$，$c = {c[2]}$ なので' + dm(f'{X0} = {com}'), f'$A\\vec{{p}}_{{i}} = {L}_{{i}}\\vec{{p}}_{{i}}$ なので，$A$ を1回かけるごとに，それぞれの固有ベクトルは固有値倍になる．よって' + dm(f'{X} = A^{{n}}{X0} = {pl}') + '成分ごとに書くと' + dm(f'x_{{n}} = {gen[0]}') + dm(f'y_{{n}} = {gen[1]}') + dm(f'z_{{n}} = {gen[2]}'), '(検算) $n = 0$ とすると，はじめの値になる．']
        T = lambda g: f'x_{{n}} = {g[0]},\\ y_{{n}} = {g[1]},\\ z_{{n}} = {g[2]}'
        alt = lambda cc: T([add(*[pw(k * v[i], l) for k, v, l in zip(cc, P, ls) if v[i] and k]) for i in range(3)])
        bad = [alt((c[0], c[1], -c[2])), alt((-c[0], c[1], c[2])), alt((c[0], -c[1], c[2]))]
        return mk_('3つの数列の連立漸化式と行列', st, [A1, A2, T(gen)], [(x, '$n = 0$ を代入して，はじめの値になるか確かめよう．') for x in bad], ['(3) はじめの値を，固有ベクトルの1次結合で表す．', '(3) $A\\vec{p} = \\lambda\\vec{p}$ なら $A^{n}\\vec{p} = \\lambda^{n}\\vec{p}$ である．'], sol, rng, {'kind': 'seq'})
    M, ls, P = rng.choice(_move_bank())
    c = [rng.choice([4, 5, 6, 8, 10, 12]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])]
    v0 = comb3(c, P)
    if min(v0) <= 0 or max(v0) > 60:
        raise Retry
    f10 = lambda k: dfr(F(k, 10))
    T3 = 'ABC'
    mv = [f'{T3[j]}町の人口の ' + '，'.join((f'${f10(M[i][j])}$ が{T3[i]}町' for i in range(3) if i != j and M[i][j])) + 'へ移る．' for j in range(3) if any((M[i][j] for i in range(3) if i != j))]
    sty = [T3[j] for j in range(3) if not any((M[i][j] for i in range(3) if i != j))]
    if sty:
        raise Retry
    lam = [dfr(F(l, 10)) for l in ls]
    pwf = lambda l: f'\\left({dfr(F(l, 10))}\\right)^{{n}}'
    AM = f'\\dfrac{{1}}{{10}}{mt(M)}'
    one = lambda i, cc=c: add(str(cc[0] * P[0][i]), *[f'{k * v[i]}{pwf(l)}' if abs(k * v[i]) != 1 else ('-' if k * v[i] < 0 else '') + pwf(l) for k, v, l in zip(cc[1:], P[1:], ls[1:]) if v[i]])
    lim = [c[0] * x for x in P[0]]
    st = 'A町，B町，C町の3つの町の間で，毎年，次の割合で人が引っ越しをする．' + BR + BR.join(('・' + s for s in mv)) + BR + 'ほかの人は，同じ町に住み続ける．3つの町の人口の合計は変わらないものとする．$n$ 年後のA町，B町，C町の人口(単位は千人)を，それぞれ $x_{n}$，$y_{n}$，$z_{n}$ とし，' + f'$x_{{0}} = {v0[0]}$，$y_{{0}} = {v0[1]}$，$z_{{0}} = {v0[2]}$ とする．次の問いに答えよ．' + BR + '(1) 次の式をみたす行列 $A$ を求めよ．' + dm(f'{X1} = A{X}') + f'(2) $A$ の固有値は ${lam[0]}$，${lam[1]}$，${lam[2]}$ である．それぞれに対する固有ベクトルを1つずつ求めよ．' + BR + '(3) $x_{n}$，$y_{n}$，$z_{n}$ を $n$ の式で表し，$n \\to \\infty$ のときのそれぞれの極限値を求めよ．'
    ro = [add(*[f'{f10(M[i][j])}{nm[j]}_{{n}}' for j in range(3) if M[i][j]]) for i in range(3)]
    sol = ['(1) 翌年にA町に住むのは，A町に残った人と，ほかの町からA町に移ってきた人である．B町，C町も同じように考えると' + ''.join((dm(f'{nm[i]}_{{n + 1}} = {ro[i]}') for i in range(3))) + 'よって' + dm(f'A = {AM}') + '(人口の合計が変わらないので，どの列の和も $1$ になる．)']
    for i, l in enumerate(ls):
        s, B = eig_line(M, l)
        eq = s[s.index('整理すると') + 5:]
        sol.append(('(2) ' if i == 0 else '') + f"${L} = {lam[i]}$ のとき，$(A - {('' if l == 10 else lam[i])}E)\\vec{{x}} = \\vec{{0}}$ の両辺を10倍して整理すると" + eq + 'よって，固有ベクトルの1つは' + dm(f'\\vec{{p}}_{{{i + 1}}} = {cv(P[i])}'))
    com = add(*[co(k, f'\\vec{{p}}_{{{i + 1}}}') for i, k in enumerate(c)])
    pl = add(co(c[0], '\\vec{p}_{1}'), *[co(k, pwf(l)) + f'\\vec{{p}}_{{{i + 2}}}' for i, (k, l) in enumerate(zip(c[1:], ls[1:]))])
    g = [one(i) for i in range(3)]
    sol += ['(3) はじめの人口を，固有ベクトルの1次結合で表す．$a\\vec{p}_{1} + b\\vec{p}_{2} + c\\vec{p}_{3}$ とおいて成分をくらべると' + dm(',\\quad '.join((f"{add(*[co(v[i], s_) for v, s_ in zip(P, 'abc') if v[i]])} = {v0[i]}" for i in range(3)))) + f'これを解くと $a = {c[0]}$，$b = {c[1]}$，$c = {c[2]}$ なので' + dm(f'{X0} = {com}'), '$A$ を1回かけるごとに，それぞれの固有ベクトルは固有値倍になるので' + dm(f'{X} = A^{{n}}{X0} = {pl}') + '成分ごとに書くと' + ''.join((dm(f'{nm[i]}_{{n}} = {g[i]}') for i in range(3))), f'$n \\to \\infty$ のとき，${pwf(ls[1])} \\to 0$，${pwf(ls[2])} \\to 0$ なので' + dm(',\\quad '.join((f'\\lim_{{n \\to \\infty}} {nm[i]}_{{n}} = {lim[i]}' for i in range(3)))) + f'(検算) 極限値の合計 ${sum(lim)}$ は，はじめの人口の合計に等しい．']
    T = lambda gg, ll: f'x_{{n}} = {gg[0]},\\ y_{{n}} = {gg[1]},\\ z_{{n}} = {gg[2]},\\ \\text{{極限値は順に}}\\ {jn(map(str, ll))}'
    A2 = jn((f'{L} = {l}\\ \\text{{のとき}}\\ {cv(v)}' for l, v in zip(lam, P)))
    alt = lambda s, q: T([one(i, (c[0], s * c[1], q * c[2])) for i in range(3)], lim)
    return mk_('3つの数列の連立漸化式と行列', st, [f'A = {AM}', A2, T(g, lim)], [(x, '$n = 0$ を代入して，はじめの人口になるか確かめよう．') for x in (alt(-1, 1), alt(1, -1), alt(-1, -1))], ['(1) 「翌年A町に住む人」は，どの町から来た人かを考える．', '(3) はじめの人口を，固有ベクトルの1次結合で表す．'], sol, rng, {'kind': 'move'})

CALC = with_answer_fig([PT('cu_curve', 'サイクロイド・アステロイド・カージオイド', g_curve, '1変数の微分積分')], {'cu_curve': f_curve})

BASIC = [PT('cu_space', '空間の平面・直線・球面', g_space, '基礎数学')]

VA = [PT('cu_rvec', '位置ベクトルの勾配・発散・回転', often(g_rvec, 40), 'ベクトル解析')]

EI = [PT('cu_rec3', '3つの数列の連立漸化式と行列', often(g_rec3, 200), '固有値と内積', 0.6)]
