# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import dataclasses
import functools
import math

from .dc_diff import plus
from .iii_book import dpart, ptex2
from .la_mat import det, inv, mmul
from .lib_book import dfr, dm
from .lx_book import cv, fac, mt
from .ml_book import pn
from .ny_book import rq
from .radicals import sqrt_rad
from .tr_calc import MAC, apow, combo, epow, nlin, pi_times
from .tr_linalg import _efmt, null_basis, ptex, rref, vec_names
from .tr_multi import TAY2, evec, peval
from .vb_book import add


L = '\\lambda'

def co(c, s):
    c = F(c)
    return '0' if not c else dfr(c) if not s else s if c == 1 else '-' + s if c == -1 else dfr(c) + s

def pw(s, k):
    return '' if k == 0 else s if k == 1 else f'{s}^{{{k}}}'

def ax_(a, v='x'):
    return co(a, v)

def chain(*ts):
    return dm(f'{ts[0]} = {ts[1]}') + ''.join((dm(f'= {t}') for t in ts[2:]))

def s_leibniz(p):
    q, A = (p.meta, p.exam_answer)
    k, a = (q['kind'], q['a'])
    head = 'ライプニッツの公式は' + dm("(uv)^{(n)} = u^{(n)}v + {}_{n}\\mathrm{C}_{1}u^{(n - 1)}v' + {}_{n}\\mathrm{C}_{2}u^{(n - 2)}v'' + \\cdots + uv^{(n)}") + 'である．'
    if k == 'xsin':
        a = abs(a)
        fn, x = ('\\' + q['fn'], ax_(a))
        d = lambda e, m: f'{apow(a, e)}{fn}\\left({x} + \\dfrac{{{m}\\pi}}{{2}}\\right)'
        return [head + f"$u = {fn} {x}$，$v = x$ とする．$v' = 1$，$v'' = 0$ なので，はじめの2項だけが残る．", f'${fn} {x}$ は，1回微分するごとに角が $\\dfrac{{\\pi}}{{2}}$ 進' + (f'み，${a}$ 倍になる' if a != 1 else 'む') + 'ので' + dm(f"({fn} {x})^{{(k)}} = {d('k', 'k')}"), '公式にあてはめると' + dm(f"f^{{(n)}}(x) = {d('n', 'n')} \\cdot x + n \\cdot {d('n - 1', '(n - 1)')} \\cdot 1") + dm(f'= {A}')]
    e = f'e^{{{ax_(a)}}}'
    d = lambda j: f'{apow(a, j)}{e}'
    v = 'x' if k == 'xe' else 'x^{2}'
    s1 = head + f'$u = {e}$，$v = {v}$ とする．$u$ の導関数は' + dm(f"\\left({e}\\right)^{{(k)}} = {d('k')}")
    if k == 'xe':
        return [s1 + "で，$v' = 1$，$v'' = 0$ なので，はじめの2項だけが残る．", '公式にあてはめると' + dm(f"f^{{(n)}}(x) = {d('n')} \\cdot x + n \\cdot {d('n - 1')} \\cdot 1") + f"${d('n - 1')}$ をくくり出すと" + dm(f'f^{{(n)}}(x) = {A}')]
    inn = plus([(a * a, 'x^{2}'), (2 * a, 'nx'), (1, 'n(n - 1)')])
    full = f"{apow(a, 'n - 2')}\\left\\{{{inn}\\right\\}}{e}"
    out = [s1 + "で，$v' = 2x$，$v'' = 2$，$v''' = 0$ なので，はじめの3項だけが残る．", '${}_{n}\\mathrm{C}_{2} = \\dfrac{n(n - 1)}{2}$ なので，公式にあてはめると' + dm(f"f^{{(n)}}(x) = {d('n')} \\cdot x^{{2}} + n \\cdot {d('n - 1')} \\cdot 2x + \\dfrac{{n(n - 1)}}{{2}} \\cdot {d('n - 2')} \\cdot 2") + f"${d('n - 2')}$ をくくり出すと" + dm(f'f^{{(n)}}(x) = {full}')]
    if k == 'x2e0':
        out.append('$x = 0$ を代入すると，$x$ をふくむ項は消えて，$e^{0} = 1$ なので' + dm(f'f^{{(n)}}(0) = {A}'))
    return out

def s_lim_exp(p):
    q, A = (p.meta, p.exam_answer)
    k, a, b, v = (q['kind'], q['a'], q['b'], q['k'])
    one = 'ここで，ロピタルの定理により $\\displaystyle \\lim_{t \\to 0} \\dfrac{\\log(1 + t)}{t} = \\lim_{t \\to 0} \\dfrac{1}{1 + t} = 1$ である．'
    end = lambda x: 'よって，$\\log y \\to ' + dfr(v) + '$ なので，求める極限値は' + dm(f'\\lim_{{x \\to {x}}} y = ' + (f'e^{{{v}}} = ' if v in (0, 1) else '') + A)
    hd = '求める式を $y$ とおいて，両辺の対数をとる．'
    if k == 'inf':
        t = add('1', f"{('-' if a < 0 else '')}\\dfrac{{{abs(a)}}}{{x}}")
        return [hd + dm(f'\\log y = {ax_(b)}\\log\\left({t}\\right)'), f"$t = {('-' if a < 0 else '')}\\dfrac{{{abs(a)}}}{{x}}$ とおくと，$x \\to \\infty$ のとき $t \\to 0$ で，${ax_(b)} = {('-' if a * b < 0 else '')}\\dfrac{{{abs(a * b)}}}{{t}}$ なので" + dm(f"\\log y = {co(a * b, '')} \\cdot \\dfrac{{\\log(1 + t)}}{{t}}"), one, end('\\infty')]
    if k == 'zero':
        u = plus([(1, ''), (a, 'x')])
        return [hd + dm(f"\\log y = \\dfrac{{{co(b, f'{chr(92)}log({u})')}}}{{x}}"), '$x \\to 0$ のとき，分母も分子も $0$ に近づくので，ロピタルの定理を使う．分母と分子をそれぞれ微分すると' + dm(f'\\lim_{{x \\to 0}} \\log y = \\lim_{{x \\to 0}} \\dfrac{{{a * b}}}{{{u}}} = {a * b}'), end('0')]
    if k == 'cos':
        x = ax_(a)
        return [hd + dm(f"\\log y = \\dfrac{{{co(b, f'{chr(92)}log(' + chr(92) + f'cos {x})')}}}{{x^{{2}}}}"), '$x \\to 0$ のとき，分母も分子も $0$ に近づくので，ロピタルの定理を使う．' + f"$\\left\\{{\\log(\\cos {x})\\right\\}}' = {co(-a, chr(92) + 'tan ' + x)}$ なので" + dm(f"\\lim_{{x \\to 0}} \\log y = \\lim_{{x \\to 0}} \\dfrac{{{co(-a * b, chr(92) + 'tan ' + x)}}}{{2x}}"), f'$\\displaystyle \\lim_{{x \\to 0}} \\dfrac{{\\tan {x}}}{{x}} = {a}$ なので' + dm(f'\\lim_{{x \\to 0}} \\log y = {dfr(F(-a * b, 2))} \\cdot {a} = {dfr(v)}'), end('0')]
    if k == 'one':
        return [hd + dm(f"\\log y = \\dfrac{{{co(a, chr(92) + 'log x')}}}{{x - 1}}"), '$x \\to 1$ のとき，分母も分子も $0$ に近づくので，ロピタルの定理を使う．分母と分子をそれぞれ微分すると' + dm(f"\\lim_{{x \\to 1}} \\log y = \\lim_{{x \\to 1}} {('-' if a < 0 else '')}\\dfrac{{{abs(a)}}}{{x}} = {a}"), end('1')]
    d = a - b
    nb, na = (plus([(1, 'x'), (b, '')]), plus([(1, 'x'), (a, '')]))
    fr_ = f"{('-' if d < 0 else '+')} \\dfrac{{{abs(d)}}}{{{nb}}}"
    return ['かっこの中を，分子を分母でわった形に直すと' + dm(f'\\dfrac{{{na}}}{{{nb}}} = 1 {fr_}'), hd + dm(f'\\log y = x\\log\\left(1 {fr_}\\right)'), f"$t = {fr_.lstrip('+ ').replace('- ', '-')}$ とおくと，$x \\to \\infty$ のとき $t \\to 0$ である．$\\dfrac{{1}}{{t}}$ をかけて $t$ をかけた形にすると" + dm(f"\\log y = xt \\cdot \\dfrac{{\\log(1 + t)}}{{t}} = {(co(d, '') if abs(d) != 1 else d)} \\cdot \\dfrac{{x}}{{{nb}}} \\cdot \\dfrac{{\\log(1 + t)}}{{t}}"), one + f'また，$\\displaystyle \\lim_{{x \\to \\infty}} \\dfrac{{x}}{{{nb}}} = 1$ である．', end('\\infty')]

def s_lim_mac(p):
    q, A = (p.meta, p.exam_answer)
    k, a, v = (q['kind'], q['a'], q['v'])
    x = ax_(a)
    ex = next((e for _, _, e, kk in MAC if kk == k))(x).replace('(x)^', 'x^').replace('\\frac', '\\dfrac')
    if k == 'loginv':
        return ['通分すると' + dm(f'\\dfrac{{1}}{{x}} - \\dfrac{{{a}}}{{\\log(1 + {x})}} = \\dfrac{{\\log(1 + {x}) - {x}}}{{x\\log(1 + {x})}}'), 'マクローリン展開は' + dm(ex) + 'である．分子に代入すると，$x$ の1次の項が消えて' + dm(f'\\log(1 + {x}) - {x} = {dfr(F(-a * a, 2))}x^{{2}} + (x^{{3}}\\ \\text{{以上の項}})'), '分母に代入すると' + dm(f"x\\log(1 + {x}) = {co(a, 'x^{2}')} + (x^{{3}}\\ \\text{{以上の項}})"), '分母と分子を $x^{2}$ でわって $x \\to 0$ とすると，$x$ の残る項は $0$ に近づくので' + dm(f'\\left({dfr(F(-a * a, 2))}\\right) \\div {a} = {dfr(v)}') + f'よって，極限値は ${A}$ である．']
    n = {'exp2': 2, 'sin3': 3, 'log2': 2, 'tan3': 3, 'sinh3': 3, 'cos4': 4}[k]
    num = {'exp2': f'e^{{{x}}} - 1 - {x}', 'sin3': f'{x} - \\sin {x}', 'log2': f'{x} - \\log(1 + {x})', 'tan3': f'\\tan {x} - {x}', 'sinh3': f'e^{{{x}}} - e^{{-{x}}} - {2 * a}x', 'cos4': f"\\cos {x} - 1 + {co(F(a * a, 2), 'x^{2}')}"}[k]
    return ['マクローリン展開は' + dm(ex) + 'である．' + ('(複号同順)' if k == 'sinh3' else ''), f'分母が $x^{{{n}}}$ なので，$x^{{{n}}}$ の項まで考えればよい．分子に代入すると，$x^{{{n}}}$ より次数の低い項はすべて消えて' + dm(f"{num} = {co(v, f'x^{{{n}}}')} + (x^{{{n + 1}}}\\ \\text{{以上の項}})"), f'$x^{{{n}}}$ でわると' + dm(f'{dfr(v)} + (x\\ \\text{{以上の項}})') + f'となる．$x \\to 0$ のとき，$x$ の残る項は $0$ に近づくので，極限値は ${A}$ である．']

TH = '$t = \\tan\\dfrac{x}{2}$ とおくと' + dm('\\cos x = \\dfrac{1 - t^{2}}{1 + t^{2}},\\quad \\sin x = \\dfrac{2t}{1 + t^{2}},\\quad dx = \\dfrac{2}{1 + t^{2}}\\,dt')

def s_int_trig(p):
    q, A = (p.meta, p.exam_answer)
    k = q['kind']
    if k in ('cos_pi', 'sin2pi'):
        a, b = (q['a'], q['b'])
        u, w = (a + b, a - b)
        r = rq(F(1, u * w))
        r2 = rq(F(4, u * w))
        dn = lambda v: plus([(a, ''), (b, f'\\cos {v}')])
        out = []
        if k == 'sin2pi':
            out = ['$\\sin x$ は周期 $2\\pi$ の周期関数なので，1周期分の積分は，どこから始めても同じ値になる．$x = u + \\dfrac{\\pi}{2}$ とおくと $\\sin x = \\cos u$ なので，$u$ を $x$ と書き直して' + dm(f"\\int_{{0}}^{{2\\pi}} \\dfrac{{dx}}{{{plus([(a, ''), (b, chr(92) + 'sin x')])}}} = \\int_{{-\\pi}}^{{\\pi}} \\dfrac{{dx}}{{{dn('x')}}} = 2\\int_{{0}}^{{\\pi}} \\dfrac{{dx}}{{{dn('x')}}}"), '右辺の $0$ から $\\pi$ までの積分を $I$ とおく．']
        else:
            out = ['求める積分を $I$ とおく．']
        out += [TH + 'で，$x : 0 \\to \\pi$ のとき $t : 0 \\to \\infty$ である．分母は' + dm(f"{dn('x')} = \\dfrac{{{a}(1 + t^{{2}}) {('+' if b > 0 else '-')} {(abs(b) if abs(b) != 1 else '')}(1 - t^{{2}})}}{{1 + t^{{2}}}} = \\dfrac{{{plus([(u, ''), (w, 't^{2}')])}}}{{1 + t^{{2}}}}"), 'なので' + dm(f"I = \\int_{{0}}^{{\\infty}} \\dfrac{{2}}{{{plus([(u, ''), (w, 't^{2}')])}}}\\,dt"), '$\\displaystyle \\int \\dfrac{dt}{p + qt^{2}} = \\dfrac{1}{\\sqrt{pq}}\\tan^{-1}\\left(\\sqrt{\\dfrac{q}{p}}\\,t\\right) + C$ を使うと' + dm(f"I = {r2}\\left[\\tan^{{-1}}\\left({('' if u == w else rq(F(w, u)) if rq(F(w, u)) != '1' else '')}t\\right)\\right]_{{0}}^{{\\infty}}") + dm(f'= {r2} \\cdot \\dfrac{{\\pi}}{{2}} = {pi_times(sqrt_rad(F(1, u * w)))}')]
        del r
        if k == 'sin2pi':
            out.append('求める値は $2I$ なので' + dm(f'2I = {A}'))
        return out
    if k == 'half':
        b = q['b']
        c = '' if b == 1 else str(b)
        return [TH + 'で，$x : 0 \\to \\dfrac{\\pi}{2}$ のとき $t : 0 \\to 1$ である．分母は' + dm(f"{plus([(2 * b, ''), (b, chr(92) + 'cos x')])} = \\dfrac{{{2 * b}(1 + t^{{2}}) + {c}(1 - t^{{2}})}}{{1 + t^{{2}}}} = \\dfrac{{{(c + '(3 + t^{2})' if c else '3 + t^{2}')}}}{{1 + t^{{2}}}}"), 'なので，求める積分は' + dm(f"{('' if b == 2 else dfr(F(2, b)))}\\int_{{0}}^{{1}} \\dfrac{{dt}}{{3 + t^{{2}}}} = {('' if b == 2 else dfr(F(2, b)))}\\left[\\dfrac{{1}}{{\\sqrt{{3}}}}\\tan^{{-1}}\\dfrac{{t}}{{\\sqrt{{3}}}}\\right]_{{0}}^{{1}}"), '$\\tan^{-1}\\dfrac{1}{\\sqrt{3}} = \\dfrac{\\pi}{6}$ なので' + dm(f"{(dfr(F(2, b)) + ' ' + chr(92) + 'cdot ' if b != 2 else '')} \\dfrac{{1}}{{\\sqrt{{3}}}} \\cdot \\dfrac{{\\pi}}{{6}} = {A}")]
    k = q['k']
    return [TH + 'で，$x : 0 \\to \\dfrac{\\pi}{2}$ のとき $t : 0 \\to 1$ である．分母は' + dm('1 + \\sin x + \\cos x = \\dfrac{(1 + t^{2}) + 2t + (1 - t^{2})}{1 + t^{2}} = \\dfrac{2(1 + t)}{1 + t^{2}}'), 'なので，$1 + t^{2}$ が約分されて，求める積分は' + dm(f"\\int_{{0}}^{{1}} \\dfrac{{{k}}}{{1 + t}}\\,dt = {co(k, f'{chr(92)}left[{chr(92)}log(1 + t){chr(92)}right]')}_{{0}}^{{1}}") + dm(f"= {co(k, '')}(\\log 2 - \\log 1) = {A}" if k > 1 else f'= \\log 2 - \\log 1 = {A}')]

def s_int_irr(p):
    q, A = (p.meta, p.exam_answer)
    pp, lo, hi = (q['p'], F(q['lo']), F(q['hi']))
    sq = lambda s: f'{s}^{{2}}' if s == 'x' else f'({s})^{{2}}'
    if q['kind'] == 'asin':
        r = math.isqrt(q['q'] + pp * pp)
        u = plus([(1, 'x'), (-pp, '')])
        rad = plus([(q['q'], ''), (2 * pp, 'x'), (-1, 'x^{2}')])
        g = lambda v: {F(0): '0', F(1, 2): '\\dfrac{\\pi}{6}', F(-1, 2): '\\left(-\\dfrac{\\pi}{6}\\right)'}[v]
        a, b = ((lo - pp) / r, (hi - pp) / r)
        s1 = '根号の中を平方完成すると' + dm(f"{rad} = {q['q']} - (x^{{2}} {('-' if pp > 0 else '+')} {abs(2 * pp)}x) = {r * r} - {sq(u)}") if pp else f'根号の中は $2$ 乗の差 ${r}^{{2}} - x^{{2}}$ である．'
        return [s1, '公式 $\\displaystyle \\int \\dfrac{dx}{\\sqrt{a^{2} - x^{2}}} = \\sin^{-1}\\dfrac{x}{a} + C$ を使うと' + dm(f'\\int_{{{dfr(lo)}}}^{{{dfr(hi)}}} \\dfrac{{dx}}{{\\sqrt{{{r}^{{2}} - {sq(u)}}}}} = \\left[\\sin^{{-1}}\\dfrac{{{u}}}{{{r}}}\\right]_{{{dfr(lo)}}}^{{{dfr(hi)}}}'), '両端の値を代入すると' + dm(f"\\sin^{{-1}}{dfr(b)} - \\sin^{{-1}}{(pn(a) if a >= 0 else f'{chr(92)}left({dfr(a)}{chr(92)}right)')} = {g(b)} - {g(a)} = {A}")]
    AA = q['A']
    b = int(hi + pp)
    s, sa = (math.isqrt(b * b + AA), math.isqrt(AA))
    t = plus([(1, 'x'), (pp, '')])
    out = []
    if pp:
        out.append('根号の中を平方完成すると' + dm(f"{plus([(1, 'x^{2}'), (2 * pp, 'x'), (pp * pp + AA, '')])} = {sq(t)} + {AA}") + f'$t = {t}$ とおくと，$x : {lo} \\to {hi}$ のとき $t : 0 \\to {b}$ で，$dx = dt$ である．')
    v = 't' if pp else 'x'
    return out + ['公式 $\\displaystyle \\int \\dfrac{dx}{\\sqrt{x^{2} + A}} = \\log\\left|x + \\sqrt{x^{2} + A}\\right| + C$ を使うと' + dm(f'\\int_{{0}}^{{{b}}} \\dfrac{{d{v}}}{{\\sqrt{{{v}^{{2}} + {AA}}}}} = \\left[\\log\\left|{v} + \\sqrt{{{v}^{{2}} + {AA}}}\\right|\\right]_{{0}}^{{{b}}}'), '両端の値を代入すると' + dm(f'\\log\\left({b} + \\sqrt{{{b * b + AA}}}\\right) - \\log\\sqrt{{{AA}}} = \\log {b + s} - \\log {sa} = {A}')]

def s_int_recur(p):
    q = p.meta
    kd, k = (q['kind'], q['k'])
    if kd in ('xe', 'loge'):
        I = [{'e': F(1), '': F(-1)}]
        for n in range(1, k + 1):
            I.append({'e': 1 - n * I[-1]['e'], '': -n * I[-1]['']})
        if kd == 'xe':
            s = ["$e^{x} = \\left(e^{x}\\right)'$ とみて部分積分をすると" + dm('I_{n} = \\left[x^{n}e^{x}\\right]_{0}^{1} - \\int_{0}^{1} nx^{n - 1}e^{x}\\,dx') + dm('= e - nI_{n - 1}')]
            b = 'はじめの値は' + dm('I_{0} = \\int_{0}^{1} e^{x}\\,dx = \\left[e^{x}\\right]_{0}^{1} = e - 1')
        else:
            s = ["$(\\log x)^{n} = (x)'(\\log x)^{n}$ とみて部分積分をすると" + dm('I_{n} = \\left[x(\\log x)^{n}\\right]_{1}^{e} - \\int_{1}^{e} x \\cdot n(\\log x)^{n - 1} \\cdot \\dfrac{1}{x}\\,dx') + dm('= e - nI_{n - 1}')]
            b = 'はじめの値は' + dm('I_{0} = \\int_{1}^{e} dx = e - 1')
        step = lambda n: f"I_{{{n}}} = e - {('' if n == 1 else n)}I_{{{n - 1}}} = e - {('' if n == 1 else n)}({combo(I[n - 1])}) = {combo(I[n])}".replace(f'({combo(I[n - 1])})', combo(I[n - 1]) if combo(I[n - 1]) in ('1', 'e') and n == 1 else f' \\cdot 1' if combo(I[n - 1]) == '1' else f'({combo(I[n - 1])})')
        rng_ = range(1, k + 1)
    elif kd == 'xem':
        I = [{'': F(1), 'e^{-1}': F(-1)}]
        for n in range(1, k + 1):
            I.append({'': n * I[-1][''], 'e^{-1}': -1 + n * I[-1]['e^{-1}']})
        s = ["$e^{-x} = \\left(-e^{-x}\\right)'$ とみて部分積分をすると" + dm('I_{n} = \\left[-x^{n}e^{-x}\\right]_{0}^{1} + \\int_{0}^{1} nx^{n - 1}e^{-x}\\,dx') + dm('= nI_{n - 1} - e^{-1}')]
        b = 'はじめの値は' + dm('I_{0} = \\int_{0}^{1} e^{-x}\\,dx = \\left[-e^{-x}\\right]_{0}^{1} = 1 - e^{-1}')
        step = lambda n: f"I_{{{n}}} = {('' if n == 1 else n)}I_{{{n - 1}}} - e^{{-1}} = {('' if n == 1 else n)}({combo(I[n - 1])}) - e^{{-1}} = {combo(I[n])}"
        rng_ = range(1, k + 1)
    else:
        I = [{'\\pi': F(1, 4)}, {'\\log 2': F(1, 2)}]
        for n in range(2, k + 1):
            d = {b_: -c for b_, c in I[n - 2].items()}
            d[''] = d.get('', 0) + F(1, n - 1)
            I.append(d)
        s = ['$1 + \\tan^{2}x = \\dfrac{1}{\\cos^{2}x}$ を使って，$I_{n}$ と $I_{n - 2}$ をたすと' + dm('I_{n} + I_{n - 2} = \\int_{0}^{\\frac{\\pi}{4}} \\tan^{n - 2}x\\left(\\tan^{2}x + 1\\right)dx = \\int_{0}^{\\frac{\\pi}{4}} \\tan^{n - 2}x \\cdot \\dfrac{1}{\\cos^{2}x}\\,dx'), '$\\tan x = t$ とおくと $\\dfrac{1}{\\cos^{2}x}\\,dx = dt$ で，$t : 0 \\to 1$ なので' + dm('I_{n} + I_{n - 2} = \\int_{0}^{1} t^{n - 2}\\,dt = \\dfrac{1}{n - 1}') + 'よって，$n \\geqq 2$ のとき' + dm('I_{n} = \\dfrac{1}{n - 1} - I_{n - 2}')]
        b = 'はじめの値は' + (dm('I_{0} = \\int_{0}^{\\frac{\\pi}{4}} dx = \\dfrac{\\pi}{4}') if k % 2 == 0 else dm('I_{1} = \\int_{0}^{\\frac{\\pi}{4}} \\dfrac{\\sin x}{\\cos x}\\,dx = \\left[-\\log|\\cos x|\\right]_{0}^{\\frac{\\pi}{4}} = \\dfrac{1}{2}\\log 2'))
        par = lambda s_: f'\\left({s_}\\right)' if ' + ' in s_ or ' - ' in s_ or s_[0] == '-' else s_
        step = lambda n: f'I_{{{n}}} = {dfr(F(1, n - 1))} - I_{{{n - 2}}} = {dfr(F(1, n - 1))} - {par(combo(I[n - 2]))}' + (f' = {combo(I[n])}' if ' + ' in combo(I[n - 2]) or ' - ' in combo(I[n - 2]) or (n - 1 == 1 and False) else '')
        rng_ = range(2 + k % 2, k + 1, 2)
    return s + [b, '漸化式を順に使うと' + ''.join((dm(step(n)) for n in rng_)), f'よって，$I_{{{k}}} = {combo(I[k])}$ である．']

def xq(p):
    p = F(p)
    return 'x' if p == 1 else '\\sqrt{x}' if p == F(1, 2) else '\\sqrt[3]{x}' if p == F(1, 3) else 'x\\sqrt{x}' if p == F(3, 2) else f'x^{{{p}}}' if p.denominator == 1 else f'x^{{\\frac{{{p.numerator}}}{{{p.denominator}}}}}'

def s_improper(p):
    q = p.meta
    k, conv, m, n, pp = (q['kind'], q['conv'], q['m'], q['n'], q['p'])
    end = 'よって，与えられた広義積分は' + ('収束する．' if conv else '発散する．')
    big = '正の値をとる関数では，より大きい関数の積分が収束すれば，もとの積分も収束する．' if conv else '正の値をとる関数では，より小さい関数の積分が発散すれば，もとの積分も発散する．'
    if k == 'rat':
        num = pw('x', m) or '1'
        f = f"\\dfrac{{{num}}}{{{pw('x', n)} + 1}}"
        if conv:
            return [f"$x$ が大きいとき，分母の $+1$ は無視できるほど小さいので，$\\dfrac{{1}}{{{xq(n - m)}}}$ と比べる．$x \\geqq 1$ のとき ${pw('x', n)} + 1 > {pw('x', n)}$ なので" + dm(f"0 < {f} < \\dfrac{{{num}}}{{{pw('x', n)}}}" + (f' = \\dfrac{{1}}{{{xq(n - m)}}}' if m else '')), '比べる積分は' + dm(f"\\int_{{1}}^{{\\infty}} \\dfrac{{dx}}{{{xq(n - m)}}} = \\left[{'-' + chr(92) + 'dfrac{1}{' + ('x' if n - m == 2 else f'{n - m - 1}x^{{{n - m - 1}}}') + '}'}\\right]_{{1}}^{{\\infty}} = {dfr(F(1, n - m - 1))}") + 'となり，収束する．', big + end]
        return [f"$x$ が大きいとき，分母の $+1$ は無視できるほど小さいので，$\\dfrac{{1}}{{x}}$ と比べる．$x \\geqq 1$ のとき ${pw('x', n)} + 1 \\leqq 2{pw('x', n)}$ なので" + dm(f"{f} \\geqq \\dfrac{{{num}}}{{2{pw('x', n)}}} = \\dfrac{{1}}{{2x}}" if m else f'{f} \\geqq \\dfrac{{1}}{{2x}}'), '比べる積分は' + dm('\\int_{1}^{\\infty} \\dfrac{dx}{x} = \\left[\\log x\\right]_{1}^{\\infty} = \\infty') + 'となり，発散する($\\dfrac{1}{2}$ 倍しても発散する)．', big + end]
    if k == 'zero':
        x = xq(pp)
        f = f'\\dfrac{{1}}{{{x}(1 + x)}}'
        if conv:
            return [f'被積分関数は $x \\to +0$ で $\\infty$ になる．$0 < x \\leqq 1$ のとき $1 + x > 1$ なので' + dm(f'0 < {f} < \\dfrac{{1}}{{{x}}}'), '比べる積分は' + dm(f'\\int_{{0}}^{{1}} \\dfrac{{dx}}{{{x}}} = \\left[{dfr(1 / (1 - pp))}{xq(1 - pp)}\\right]_{{0}}^{{1}} = {dfr(1 / (1 - pp))}') + 'となり，収束する．', big + end]
        iv = '\\left[\\log x\\right]_{0}^{1} = \\infty' if pp == 1 else f'\\left[-\\dfrac{{{(1 / (pp - 1)).numerator}}}{{{xq(pp - 1)}}}\\right]_{{0}}^{{1}} = \\infty'
        return [f'被積分関数は $x \\to +0$ で $\\infty$ になる．$0 < x \\leqq 1$ のとき $1 + x \\leqq 2$ なので' + dm(f'{f} \\geqq \\dfrac{{1}}{{2{x}}}'), '比べる積分は' + dm(f'\\int_{{0}}^{{1}} \\dfrac{{dx}}{{{x}}} = {iv}') + 'となり，発散する($\\dfrac{1}{2}$ 倍しても発散する)．', big + end]
    if k == 'log':
        x = xq(pp)
        if conv:
            r = (pp + 1) / 2
            return ['$\\log x$ は，$x$ のどのような正の累乗よりもゆっくり大きくなる．実際に，ロピタルの定理により' + dm(f"\\lim_{{x \\to \\infty}} \\dfrac{{\\log x}}{{{xq(pp - r)}}} = \\lim_{{x \\to \\infty}} \\dfrac{{\\frac{{1}}{{x}}}}{{{dfr(pp - r).replace('dfrac', 'frac')}{xq(pp - r - 1)}}} = \\lim_{{x \\to \\infty}} \\dfrac{{{(1 / (pp - r)).numerator}}}{{{xq(pp - r)}}} = 0"), f'よって，十分大きい $x$ では $\\dfrac{{\\log x}}{{{xq(pp - r)}}} < 1$ となるので' + dm(f'0 \\leqq \\dfrac{{\\log x}}{{{x}}} = \\dfrac{{\\log x}}{{{xq(pp - r)}}} \\cdot \\dfrac{{1}}{{{xq(r)}}} < \\dfrac{{1}}{{{xq(r)}}}'), f'${dfr(r)} > 1$ なので，$\\displaystyle \\int_{{1}}^{{\\infty}} \\dfrac{{dx}}{{{xq(r)}}}$ は収束する．' + big + end]
        iv = '\\left[\\log x\\right]_{1}^{\\infty} = \\infty' if pp == 1 else '\\left[2\\sqrt{x}\\right]_{1}^{\\infty} = \\infty'
        return ['$x \\geqq e$ のとき $\\log x \\geqq 1$ なので' + dm(f'\\dfrac{{\\log x}}{{{x}}} \\geqq \\dfrac{{1}}{{{x}}}'), '比べる積分は' + dm(f'\\int_{{1}}^{{\\infty}} \\dfrac{{dx}}{{{x}}} = {iv}') + 'となり，発散する($e$ から先の積分も発散する)．', big + end]
    if k == 'sin':
        x, s = (xq(pp), {F(1): '\\sin x', F(1, 2): '\\sqrt{\\sin x}', F(2): '\\sin^{2}x'}[pp])
        hd = '被積分関数は $x \\to +0$ で $\\infty$ になる．'
        if conv:
            return [hd + '$y = \\sin x$ のグラフは $0 \\leqq x \\leqq \\dfrac{\\pi}{2}$ で上に凸なので，両端を結ぶ直線より上にあり，$\\sin x \\geqq \\dfrac{2}{\\pi}x$ である．よって' + dm('0 < \\dfrac{1}{\\sqrt{\\sin x}} \\leqq \\sqrt{\\dfrac{\\pi}{2}} \\cdot \\dfrac{1}{\\sqrt{x}}'), '比べる積分は' + dm('\\int_{0}^{1} \\dfrac{dx}{\\sqrt{x}} = \\left[2\\sqrt{x}\\right]_{0}^{1} = 2') + 'となり，収束する(定数倍しても収束する)．', big + end]
        iv = '\\left[\\log x\\right]_{0}^{1} = \\infty' if pp == 1 else '\\left[-\\dfrac{1}{x}\\right]_{0}^{1} = \\infty'
        return [hd + '$0 < x \\leqq \\dfrac{\\pi}{2}$ のとき $0 < \\sin x < x$ なので' + dm(f'\\dfrac{{1}}{{{s}}} > \\dfrac{{1}}{{{x}}}'), '比べる積分は' + dm(f'\\int_{{0}}^{{1}} \\dfrac{{dx}}{{{x}}} = {iv}') + 'となり，発散する．', big + end]
    j = q['k']
    return ['$e^{x}$ は，$x$ のどのような累乗よりも速く大きくなる．ロピタルの定理をくり返し使うと' + dm(f'\\lim_{{x \\to \\infty}} x^{{{j + 2}}}e^{{-x}} = \\lim_{{x \\to \\infty}} \\dfrac{{x^{{{j + 2}}}}}{{e^{{x}}}} = 0'), f'よって，十分大きい $x$ では $x^{{{j + 2}}}e^{{-x}} < 1$ となるので' + dm(f"0 < {pw('x', j)}e^{{-x}} < \\dfrac{{1}}{{x^{{2}}}}"), '$\\displaystyle \\int_{1}^{\\infty} \\dfrac{dx}{x^{2}} = \\left[-\\dfrac{1}{x}\\right]_{1}^{\\infty} = 1$ は収束する．' + big + end, f'(参考) 値はガンマ関数を使うと $\\Gamma({j + 1}) = {j}! = {math.factorial(j)}$ である．']

def s_surface(p):
    q, A = (p.meta, p.exam_answer)
    k = q['kind']
    F1 = '$x$ 軸のまわりの回転体の表面積は' + dm("S = 2\\pi\\int_{a}^{b} y\\sqrt{1 + (y')^{2}}\\,dx")
    F2 = '媒介変数で表された曲線を $x$ 軸のまわりに回転してできる曲面の面積は' + dm('S = 2\\pi\\int_{\\alpha}^{\\beta} y\\sqrt{\\left(\\dfrac{dx}{dt}\\right)^{2} + \\left(\\dfrac{dy}{dt}\\right)^{2}}\\,dt')
    if k == 'sphere':
        r, lo, hi = (q['r'], q['lo'], q['hi'])
        R = r * r
        return [F1 + f"$y = \\sqrt{{{R} - x^{{2}}}}$ を微分すると $y' = -\\dfrac{{x}}{{\\sqrt{{{R} - x^{{2}}}}}}$ なので" + dm(f"1 + (y')^{{2}} = 1 + \\dfrac{{x^{{2}}}}{{{R} - x^{{2}}}} = \\dfrac{{{R}}}{{{R} - x^{{2}}}}"), 'よって' + dm(f"y\\sqrt{{1 + (y')^{{2}}}} = \\sqrt{{{R} - x^{{2}}}} \\cdot \\dfrac{{{r}}}{{\\sqrt{{{R} - x^{{2}}}}}} = {r}") + 'となり，$x$ によらない定数である．', 'したがって' + dm(f'S = 2\\pi\\int_{{{lo}}}^{{{hi}}} {r}\\,dx = {2 * r}\\pi({hi} - {pn(lo)}) = {A}')]
    if k == 'cone':
        c, h = (F(q['k']), q['h'])
        w = rq(1 + c * c)
        return [F1 + f"$y = {co(c, 'x')}$ なので $y' = {dfr(c)}$ で" + dm(f"\\sqrt{{1 + (y')^{{2}}}} = \\sqrt{{1 + {pn(c)}^{{2}}}} = {w}".replace(f'{pn(c)}^{{2}}', f'\\left({dfr(c)}\\right)^{{2}}' if c.denominator > 1 else f'{c}^{{2}}')), 'よって' + dm(f"S = 2\\pi\\int_{{0}}^{{{h}}} {co(c, 'x')} \\cdot {w}\\,dx") + dm(f'= 2\\pi \\cdot {dfr(c)} \\cdot {w}\\left[\\dfrac{{1}}{{2}}x^{{2}}\\right]_{{0}}^{{{h}}} = {A}')]
    if k == 'parab':
        pp, b = (q['p'], q['b'])
        s, sb = (math.isqrt(pp), math.isqrt(b + pp))
        P = '' if pp == 1 else str(pp)
        return [F1 + f"$y = {2 * s}\\sqrt{{x}}$ を微分すると $y' = \\dfrac{{{s}}}{{\\sqrt{{x}}}}$ なので" + dm(f"y\\sqrt{{1 + (y')^{{2}}}} = {2 * s}\\sqrt{{x}} \\cdot \\sqrt{{1 + \\dfrac{{{pp}}}{{x}}}} = {2 * s}\\sqrt{{x + {pp}}}"), 'よって' + dm(f'S = 2\\pi\\int_{{0}}^{{{b}}} {2 * s}\\sqrt{{x + {pp}}}\\,dx = {4 * s}\\pi\\left[\\dfrac{{2}}{{3}}(x + {pp})^{{\\frac{{3}}{{2}}}}\\right]_{{0}}^{{{b}}}'), f'${b + pp}^{{\\frac{{3}}{{2}}}} = {sb}^{{3}} = {sb ** 3}$，${pp}^{{\\frac{{3}}{{2}}}} = {s ** 3}$ なので' + dm(f'S = {dfr(F(8 * s, 3))}\\pi({sb ** 3} - {s ** 3}) = {A}')]
    a = q['a']
    c = '' if a == 1 else str(a)
    if k == 'astroid':
        return [F2 + 'それぞれ微分すると' + dm(f'\\dfrac{{dx}}{{dt}} = -{3 * a}\\cos^{{2}}t\\sin t,\\qquad \\dfrac{{dy}}{{dt}} = {3 * a}\\sin^{{2}}t\\cos t'), '2乗してたすと' + dm(f'{9 * a * a}\\cos^{{2}}t\\sin^{{2}}t\\left(\\cos^{{2}}t + \\sin^{{2}}t\\right) = {9 * a * a}\\cos^{{2}}t\\sin^{{2}}t') + f'なので，根号をとると ${3 * a}|\\sin t\\cos t|$ である．', '曲線は $y$ 軸について対称なので，$0 \\leqq t \\leqq \\dfrac{\\pi}{2}$ の部分を2倍すればよい．' + dm(f'S = 2 \\cdot 2\\pi\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} {c}\\sin^{{3}}t \\cdot {3 * a}\\sin t\\cos t\\,dt') + dm(f'= {12 * a * a}\\pi\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} \\sin^{{4}}t\\cos t\\,dt = {12 * a * a}\\pi\\left[\\dfrac{{1}}{{5}}\\sin^{{5}}t\\right]_{{0}}^{{\\frac{{\\pi}}{{2}}}} = {A}')]
    return [F2 + 'それぞれ微分すると' + dm(f'\\dfrac{{dx}}{{dt}} = {c}(1 - \\cos t),\\qquad \\dfrac{{dy}}{{dt}} = {c}\\sin t'), '2乗してたすと' + dm(f"{('' if a == 1 else a * a)}\\left(1 - 2\\cos t + \\cos^{{2}}t + \\sin^{{2}}t\\right) = {2 * a * a}(1 - \\cos t) = {4 * a * a}\\sin^{{2}}\\dfrac{{t}}{{2}}") + f'$0 \\leqq t \\leqq 2\\pi$ で $\\sin\\dfrac{{t}}{{2}} \\geqq 0$ なので，根号をとると ${2 * a}\\sin\\dfrac{{t}}{{2}}$ である．', f'半角の公式より $y = {c}(1 - \\cos t) = {2 * a}\\sin^{{2}}\\dfrac{{t}}{{2}}$ なので' + dm(f'S = 2\\pi\\int_{{0}}^{{2\\pi}} {2 * a}\\sin^{{2}}\\dfrac{{t}}{{2}} \\cdot {2 * a}\\sin\\dfrac{{t}}{{2}}\\,dt = {8 * a * a}\\pi\\int_{{0}}^{{2\\pi}} \\sin^{{3}}\\dfrac{{t}}{{2}}\\,dt'), '$u = \\dfrac{t}{2}$ とおくと $dt = 2\\,du$，$u : 0 \\to \\pi$ で' + dm('\\int_{0}^{\\pi} \\sin^{3}u\\,du = \\int_{0}^{\\pi} (1 - \\cos^{2}u)\\sin u\\,du = \\left[-\\cos u + \\dfrac{1}{3}\\cos^{3}u\\right]_{0}^{\\pi} = \\dfrac{4}{3}') + 'なので' + dm(f'S = {16 * a * a}\\pi \\cdot \\dfrac{{4}}{{3}} = {A}')]

def gam(x):
    x = F(x)
    if x.denominator == 1:
        return str(math.factorial(int(x) - 1))
    c = F(1)
    while x > F(1, 2):
        x -= 1
        c *= x
    return co(c, '\\sqrt{\\pi}')

def s_beta(p):
    q, A = (p.meta, p.exam_answer)
    k, m = (q['kind'], q['m'])
    if k == 'poly':
        n = q['n']
        return ['ベータ関数は' + dm('B(p,\\ q) = \\int_{0}^{1} x^{p - 1}(1 - x)^{q - 1}\\,dx = \\dfrac{\\Gamma(p)\\Gamma(q)}{\\Gamma(p + q)}') + f'である．$p - 1 = {m}$，$q - 1 = {n}$ なので，$p = {m + 1}$，$q = {n + 1}$ とする．', '自然数 $n$ について $\\Gamma(n + 1) = n!$ なので' + dm(f'B({m + 1},\\ {n + 1}) = \\dfrac{{\\Gamma({m + 1})\\Gamma({n + 1})}}{{\\Gamma({m + n + 2})}} = \\dfrac{{{m}!\\,{n}!}}{{{m + n + 1}!}}') + dm(f'= \\dfrac{{{math.factorial(m)} \\cdot {math.factorial(n)}}}{{{math.factorial(m + n + 1)}}} = {A}')]
    half = '$\\Gamma(s + 1) = s\\Gamma(s)$ と $\\Gamma\\left(\\dfrac{1}{2}\\right) = \\sqrt{\\pi}$ を使って，ガンマ関数の値を求める．'
    g = lambda x: f'\\Gamma({x})' if F(x).denominator == 1 else f'\\Gamma\\left({dfr(x)}\\right)'
    vals = lambda xs: dm(',\\quad '.join((f'{g(x)} = {gam(x)}' for x in dict.fromkeys(xs))))
    if k == 'trig':
        n = q['n']
        a, b = (F(m + 1, 2), F(n + 1, 2))
        gx = gam(a) + (' \\cdot ' + gam(b))
        return ['$x = \\sin^{2}\\theta$ とおきかえたベータ関数の公式は' + dm('\\int_{0}^{\\frac{\\pi}{2}} \\sin^{2p - 1}\\theta\\cos^{2q - 1}\\theta\\,d\\theta = \\dfrac{1}{2}B(p,\\ q) = \\dfrac{\\Gamma(p)\\Gamma(q)}{2\\Gamma(p + q)}') + f'である．$2p - 1 = {m}$，$2q - 1 = {n}$ より $p = {dfr(a)}$，$q = {dfr(b)}$ とする．', (half if a.denominator > 1 or b.denominator > 1 else '自然数 $n$ について $\\Gamma(n + 1) = n!$ なので') + vals([a, b, a + b]), 'よって，求める値は' + dm(f'\\dfrac{{1}}{{2}} \\times {gx} \\div {pn2(gam(a + b))} = {A}')]
    a, b = (F(m + 1), F(1, 2))
    return ['$\\dfrac{1}{\\sqrt{1 - x}} = (1 - x)^{-\\frac{1}{2}}$ なので，ベータ関数' + dm('B(p,\\ q) = \\int_{0}^{1} x^{p - 1}(1 - x)^{q - 1}\\,dx = \\dfrac{\\Gamma(p)\\Gamma(q)}{\\Gamma(p + q)}') + f'で $p = {m + 1}$，$q = \\dfrac{{1}}{{2}}$ とする．', half + vals([a, b, a + b]), 'よって，求める値は' + dm(f'{gam(a)} \\times {gam(b)} \\div {pn2(gam(a + b))} = {A}')]

def pn2(s):
    return f'\\left({s}\\right)' if 'dfrac' in s else s

def n0(s):
    return s if s == 'n' else f'({s})'

def s_series(p):
    q, A = (p.meta, p.exam_answer)
    k = q['kind']
    inv_ = lambda t: f'\\dfrac{{1}}{{{t}}}'
    lim = '$N \\to \\infty$ とすると'
    if k == 'tel':
        a, j = (q['p'], q['k'])
        x, y = (nlin(1, a), nlin(1, a + j))
        N = lambda i: nlin(1, a + i).replace('n', 'N')
        wr = lambda t: t if j == 1 else f'{inv_(j)}\\left({t}\\right)'
        f1 = ' + '.join((inv_(a + i) for i in range(1, j + 1)))
        f1 = f1.replace('\\dfrac{1}{1}', '1')
        f2 = ' - '.join((inv_(N(i)) for i in range(1, j + 1)))
        return ['一般項を部分分数に分解すると' + dm(f"\\dfrac{{1}}{{{n0(x)}{n0(y)}}} = {wr(f'{inv_(x)} - {inv_(y)}')}"), f'$n = 1$ から $N$ までたすと，途中の項が打ち消しあって，はじめの ${j}$ 項と終わりの ${j}$ 項だけが残る．' + dm(f"S_{{N}} = {wr(f'{f1} - {f2}')}"), lim + '，$N$ をふくむ項は $0$ に近づくので' + dm(f'{inv_(j)}\\left({f1}\\right) = {A}' if j > 1 else f'S = {A}')]
    if k == 'tel2':
        a, b = (q['a'], q['b'])
        x, y = (nlin(a, b), nlin(a, a + b))
        return ['一般項を部分分数に分解すると' + dm(f'\\dfrac{{1}}{{({x})({y})}} = \\dfrac{{1}}{{{a}}}\\left({inv_(x)} - {inv_(y)}\\right)'), '$n = 1$ から $N$ までたすと，途中の項が打ち消しあって' + dm(f"S_{{N}} = \\dfrac{{1}}{{{a}}}\\left({dfr(F(1, a + b))} - {inv_(y.replace('n', 'N'))}\\right)"), lim + '，' + f"$ {inv_(y.replace('n', 'N'))} \\to 0$ なので" + dm(f'\\dfrac{{1}}{{{a}}} \\cdot {dfr(F(1, a + b))} = {A}')]
    if k == 'tri':
        a = q['p']
        x, y, z = [n0(nlin(1, a + i)) for i in range(3)]
        Y, Z = (y.replace('n', 'N'), z.replace('n', 'N'))
        return ['分母の3つの数を，となりあう2つずつの組に分けて分解すると' + dm(f'\\dfrac{{1}}{{{x}{y}{z}}} = \\dfrac{{1}}{{2}}\\left(\\dfrac{{1}}{{{x}{y}}} - \\dfrac{{1}}{{{y}{z}}}\\right)') + '(右辺を通分すると，分子は $\\dfrac{1}{2}\\left\\{' + f'{z} - {x}' + '\\right\\} = 1$ になる．)', '$n = 1$ から $N$ までたすと，途中の項が打ち消しあって' + dm(f'S_{{N}} = \\dfrac{{1}}{{2}}\\left(\\dfrac{{1}}{{{a + 1} \\cdot {a + 2}}} - \\dfrac{{1}}{{{Y}{Z}}}\\right)'), lim + dm(f'\\dfrac{{1}}{{2}} \\cdot \\dfrac{{1}}{{{a + 1} \\cdot {a + 2}}} = {A}')]
    c, a, b = (q['c'], q['a'], q['b'])
    t = lambda n: a * n + b
    r = F(c - 1, c)
    rhs = F(t(1), c) + F(a, c * (c - 1))
    f0 = lambda e: f"\\dfrac{{{t(e)}}}{{{c}{('' if e == 1 else f'^{{{e}}}')}}}"
    return ['部分和を $S_{N}$ とする．' + dm(f"S_{{N}} = {f0(1)} + {f0(2)} + {f0(3)} + \\cdots + \\dfrac{{{nlin(a, b).replace('n', 'N')}}}{{{c}^{{N}}}}"), f'両辺に，等比数列の部分の公比 $\\dfrac{{1}}{{{c}}}$ をかけると' + dm(f"\\dfrac{{1}}{{{c}}}S_{{N}} = \\dfrac{{{t(1)}}}{{{c}^{{2}}}} + \\dfrac{{{t(2)}}}{{{c}^{{3}}}} + \\cdots + \\dfrac{{{nlin(a, b).replace('n', 'N')}}}{{{c}^{{N + 1}}}}"), f'上の式から下の式をひくと，分子の差がどれも ${a}$ になるので' + dm(f"{dfr(r)}S_{{N}} = {f0(1)} + {(co(a, '') if a > 1 else '')}\\left(\\dfrac{{1}}{{{c}^{{2}}}} + \\dfrac{{1}}{{{c}^{{3}}}} + \\cdots + \\dfrac{{1}}{{{c}^{{N}}}}\\right) - \\dfrac{{{nlin(a, b).replace('n', 'N')}}}{{{c}^{{N + 1}}}}"), lim + f'，最後の項は $0$ に近づく．かっこの中は，初項 $\\dfrac{{1}}{{{c * c}}}$，公比 $\\dfrac{{1}}{{{c}}}$ の無限等比級数なので' + dm(f'\\dfrac{{1}}{{{c * c}}} \\div \\left(1 - \\dfrac{{1}}{{{c}}}\\right) = {dfr(F(1, c * (c - 1)))}'), 'よって，和を $S$ とすると' + dm(f'{dfr(r)}S = {dfr(F(t(1), c))} + {pn(a)} \\cdot {dfr(F(1, c * (c - 1)))}') + dm(f'{dfr(r)}S = {dfr(rhs)}') + dm(f'S = {A}')]

def s_conv_test(p):
    i, c, conv = (p.meta['i'], p.meta['c'], p.meta['conv'])
    e = '$\\displaystyle \\lim_{n \\to \\infty} \\left(1 + \\dfrac{1}{n}\\right)^{n} = e$'
    R = lambda *t: '一般項を $a_{n}$ として，となりあう項の比を調べる．' + chain('\\dfrac{a_{n + 1}}{a_{n}}', *t)
    Q = lambda *t: '一般項を $a_{n}$ として，$n$ 乗根を調べる．' + chain('\\sqrt[n]{a_{n}}', *t)
    da = lambda v, s: f"極限値 ${v}$ は $1$ より{s}ので，ダランベールの判定法により，級数は{('収束' if s == '小さい' else '発散')}する．"
    if i == 0:
        d = c + 1
        return [R(f"\\dfrac{{{pw('(n + 1)', c)}}}{{{d}^{{n + 1}}}} \\cdot \\dfrac{{{d}^{{n}}}}{{{pw('n', c)}}}", f"\\dfrac{{1}}{{{d}}}{pw(chr(92) + 'left(1 + ' + chr(92) + 'dfrac{1}{n}' + chr(92) + 'right)', c)}"), f'$n \\to \\infty$ とすると，比は $\\dfrac{{1}}{{{d}}}$ に近づく．' + da(f'\\dfrac{{1}}{{{d}}}', '小さい')]
    if i == 1:
        return [R(f'\\dfrac{{{c + 1}^{{n + 1}}}}{{(n + 1)!}} \\cdot \\dfrac{{n!}}{{{c + 1}^{{n}}}}', f'\\dfrac{{{c + 1}}}{{n + 1}}'), '$n \\to \\infty$ とすると，比は $0$ に近づく．' + da('0', '小さい')]
    if i == 2:
        k = lambda x: '' if c == 1 else f'{c}^{{{x}}}'
        cc = '' if c == 1 else str(c)
        return [R(f"\\dfrac{{{k('n + 1')}(n + 1)!}}{{(n + 1)^{{n + 1}}}} \\cdot \\dfrac{{n^{{n}}}}{{{k('n')}n!}}", f'{cc}\\left(\\dfrac{{n}}{{n + 1}}\\right)^{{n}}', f'{c} \\div \\left(1 + \\dfrac{{1}}{{n}}\\right)^{{n}}'), e + f' なので，比は $\\dfrac{{{c}}}{{e}}$ に近づく($e = 2.718\\cdots$)．' + da(f'\\dfrac{{{c}}}{{e}}', '小さい' if conv else '大きい')]
    if i == 3:
        d = c + 2
        return [R(f'\\dfrac{{(2n + 2)!}}{{\\{{(n + 1)!\\}}^{{2}}{d}^{{n + 1}}}} \\cdot \\dfrac{{(n!)^{{2}}{d}^{{n}}}}{{(2n)!}}', f'\\dfrac{{(2n + 2)(2n + 1)}}{{{d}(n + 1)^{{2}}}}', f'\\dfrac{{2(2n + 1)}}{{{d}(n + 1)}}'), f'$n \\to \\infty$ とすると，比は $\\dfrac{{4}}{{{d}}}$ に近づく．' + da(f'\\dfrac{{4}}{{{d}}}', '小さい' if conv else '大きい')]
    ko = lambda v, s: f"極限値 ${v}$ は $1$ より{s}ので，コーシーの判定法により，級数は{('収束' if s == '小さい' else '発散')}する．"
    pe = '$\\displaystyle \\lim_{n \\to \\infty} \\left(1 + \\dfrac{' + str(c) + '}{n}\\right)^{n} = ' + epow(c) + '$'
    if i == 4:
        return [Q(f'\\left(\\dfrac{{n}}{{n + {c}}}\\right)^{{n}}', f'1 \\div \\left(1 + \\dfrac{{{c}}}{{n}}\\right)^{{n}}'), pe + f' なので，$n$ 乗根は ${epow(-c)}$ に近づく．' + ko(epow(-c), '小さい')]
    if i == 5:
        return [Q(f'\\left(1 + \\dfrac{{{c}}}{{n}}\\right)^{{n}}'), pe + f' なので，$n$ 乗根は ${epow(c)}$ に近づく．' + ko(epow(c), '大きい')]
    cmp_ = '比較判定法により，' + ('より大きい級数が収束するので，もとの級数も収束する．' if conv else 'より小さい級数が発散するので，もとの級数も発散する．')
    if i == 6:
        nm = pw('n', c - 1) or '1'
        return [f'$n$ が大きいとき，分母の $+1$ は無視できるほど小さい．$n^{{{c + 1}}} + 1 > n^{{{c + 1}}}$ なので' + dm(f'0 < \\dfrac{{{nm}}}{{n^{{{c + 1}}} + 1}} < \\dfrac{{{nm}}}{{n^{{{c + 1}}}}}' + (' = \\dfrac{1}{n^{2}}' if c > 1 else '')), '$\\displaystyle \\sum_{n = 1}^{\\infty} \\dfrac{1}{n^{p}}$ は $p > 1$ のとき収束するので，$\\displaystyle \\sum_{n = 1}^{\\infty} \\dfrac{1}{n^{2}}$ は収束する．' + cmp_]
    har = '$\\displaystyle \\sum_{n = 1}^{\\infty} \\dfrac{1}{n}$ は発散し，正の定数倍しても発散する．'
    if i == 7:
        return [f'$n \\geqq 1$ のとき $1 \\leqq n^{{{c + 1}}}$ なので，$n^{{{c + 1}}} + 1 \\leqq 2n^{{{c + 1}}}$ である．よって' + dm(f"\\dfrac{{{pw('n', c)}}}{{n^{{{c + 1}}} + 1}} \\geqq \\dfrac{{{pw('n', c)}}}{{2n^{{{c + 1}}}}} = \\dfrac{{1}}{{2n}}"), har + cmp_]
    return [f"$n \\geqq 1$ のとき ${c} \\leqq {co(c, 'n^{2}')}$ なので，$n^{{2}} + {c} \\leqq {c + 1}n^{{2}}$ である．よって" + dm(f"\\dfrac{{1}}{{\\sqrt{{n^{{2}} + {c}}}}} \\geqq \\dfrac{{1}}{{\\sqrt{{{c + 1}n^{{2}}}}}} = \\dfrac{{1}}{{{rq(c + 1)}{(chr(92) + ',' if rq(c + 1) != '1' else '')}n}}"), har + cmp_]

def s_radius(p):
    k, c, A = (p.meta['kind'], p.meta['c'], p.exam_answer)
    R = lambda *t: '$x^{n}$ の係数を $a_{n}$ とし，となりあう係数の比を調べる．' + chain('\\left|\\dfrac{a_{n + 1}}{a_{n}}\\right|', *t)
    end = lambda v: f'$n \\to \\infty$ とすると，比は ${v}$ に近づく．収束半径は，この極限値の逆数なので' + dm(f'r = {A}')
    if k == 'poly':
        import re
        j = int((re.search('n\\^\\{(\\d)\\}\\}\\{', p.statement) or [0, 1])[1])
        return [R(f"\\dfrac{{{pw('(n + 1)', j)}}}{{{c}^{{n + 1}}}} \\cdot \\dfrac{{{c}^{{n}}}}{{{pw('n', j)}}}", f"\\dfrac{{1}}{{{c}}}{pw(chr(92) + 'left(1 + ' + chr(92) + 'dfrac{1}{n}' + chr(92) + 'right)', j)}"), end(f'\\dfrac{{1}}{{{c}}}')]
    if k == 'fact':
        return [R(f'\\dfrac{{{c}^{{n + 1}}}}{{(n + 1)!}} \\cdot \\dfrac{{n!}}{{{c}^{{n}}}}', f'\\dfrac{{{c}}}{{n + 1}}'), '$n \\to \\infty$ とすると，比は $0$ に近づく．このとき，どのような $x$ についても収束するので，収束半径は' + dm('r = \\infty')]
    if k == 'cent':
        return [R('\\dfrac{(2n + 2)!}{\\{(n + 1)!\\}^{2}} \\cdot \\dfrac{(n!)^{2}}{(2n)!}', '\\dfrac{(2n + 2)(2n + 1)}{(n + 1)^{2}}', '\\dfrac{2(2n + 1)}{n + 1}'), end('4')]
    if k == 'inv':
        return [R('\\dfrac{\\{(n + 1)!\\}^{2}}{(2n + 2)!} \\cdot \\dfrac{(2n)!}{(n!)^{2}}', '\\dfrac{(n + 1)^{2}}{(2n + 2)(2n + 1)}', '\\dfrac{n + 1}{2(2n + 1)}'), end('\\dfrac{1}{4}')]
    if k == 'nn':
        return [R('\\dfrac{(n + 1)!}{(n + 1)^{n + 1}} \\cdot \\dfrac{n^{n}}{n!}', '\\left(\\dfrac{n}{n + 1}\\right)^{n}', '1 \\div \\left(1 + \\dfrac{1}{n}\\right)^{n}'), '$\\displaystyle \\lim_{n \\to \\infty} \\left(1 + \\dfrac{1}{n}\\right)^{n} = e$ なので，' + end('\\dfrac{1}{e}')]
    if k == 'x2':
        return [f'$x$ の奇数次の項がないので，$X = x^{{2}}$ とおいて，$X$ の整級数' + dm(f'\\sum_{{n = 1}}^{{\\infty}} \\dfrac{{X^{{n}}}}{{{c}^{{n}}}} = \\sum_{{n = 1}}^{{\\infty}} \\left(\\dfrac{{X}}{{{c}}}\\right)^{{n}}') + 'とみる．', f'これは公比 $\\dfrac{{X}}{{{c}}}$ の等比級数なので，$|X| < {c}$ のとき収束し，$|X| > {c}$ のとき発散する．$X = x^{{2}}$ なので，$x^{{2}} < {c}$，つまり $|x| < {A}$ のとき収束する．よって' + dm(f'r = {A}')]
    if k == 'root':
        return ['$x^{n}$ の係数を $a_{n}$ とし，$n$ 乗根を調べる．' + chain('\\sqrt[n]{|a_{n}|}', f'\\left(1 + \\dfrac{{{c}}}{{n}}\\right)^{{n}}'), f'$n \\to \\infty$ とすると，${epow(c)}$ に近づく．収束半径は，この極限値の逆数なので' + dm(f'r = \\dfrac{{1}}{{{epow(c)}}} = {A}')]
    return [R(f'\\dfrac{{{c}^{{n}}\\sqrt{{n}}}}{{{c}^{{n + 1}}\\sqrt{{n + 1}}}}', f'\\dfrac{{1}}{{{c}}}\\sqrt{{\\dfrac{{n}}{{n + 1}}}}'), end(f'\\dfrac{{1}}{{{c}}}')]

def s_conv_domain(p):
    q, A = (p.meta, p.exam_answer)
    a, c, pp, al, lo, hi = (q['a'], q['c'], q['p'], q['alt'], q['lo'], q['hi'])
    pt = {F(1, 2): '\\sqrt{n}', F(1): 'n', F(2): 'n^{2}'}[pp]
    pt1 = {F(1, 2): '\\sqrt{n + 1}', F(1): '(n + 1)', F(2): '(n + 1)^{2}'}[pp]
    X = plus([(1, 'x'), (-a, '')])
    ck = lambda e: '' if c == 1 else f'{c}^{{{e}}}'
    lead = '' if a == 0 else f'$X = {X}$ とおいて，$X$ の整級数とみる．'
    v = 'x' if a == 0 else 'X'

    def end(x, sgn):
        ser = f"\\sum_{{n = 1}}^{{\\infty}} \\dfrac{{{('(-1)^{n}' if sgn else '1')}}}{{{pt}}}"
        if sgn:
            why = 'これは交代級数で，$\\dfrac{1}{' + pt + '}$ は単調に減少して $0$ に近づくので，収束する．' if pp <= 1 else '$\\displaystyle \\sum \\dfrac{1}{n^{2}}$ が収束する(絶対収束)ので，収束する．'
        else:
            why = '$\\displaystyle \\sum \\dfrac{1}{n^{p}}$ は $p > 1$ のとき収束し，$p \\leqq 1$ のとき発散する．' + f"$p = {dfr(pp)}$ なので，{('収束' if pp > 1 else '発散')}する．"
        return f'・$x = {x}$ のとき' + (f'，${v} = {x - a}$ なので' if a else '') + dm(ser) + why
    return [lead + '$' + v + '^{n}$ の係数を $a_{n}$ とすると' + dm(f"\\left|\\dfrac{{a_{{n + 1}}}}{{a_{{n}}}}\\right| = \\dfrac{{{ck('n')}{pt}}}{{{ck('n + 1')}{pt1}}} \\to {dfr(F(1, c))} \\quad (n \\to \\infty)") + f'なので，収束半径は ${c}$ である．', f'よって，$|{X}| < {c}$，つまり ${lo} < x < {hi}$ のとき収束し，$|{X}| > {c}$ のとき発散する．両端の点は，別に調べる必要がある．', end(hi, al), end(lo, not al), '以上をまとめると，収束域は' + dm(A)]

def s_power_sum(p):
    k, c, A = (p.meta['kind'], p.meta['c'], p.exam_answer)
    x = F(1, c)
    g = '$|x| < 1$ のとき，等比級数の和の公式より' + dm('\\sum_{n = 0}^{\\infty} x^{n} = 1 + x + x^{2} + \\cdots = \\dfrac{1}{1 - x}')
    sub = f'$x = \\dfrac{{1}}{{{c}}}$ を代入すると'
    r = 1 - x
    d1 = '両辺を $x$ で微分すると(左辺は項別に微分できる)' + dm('\\sum_{n = 1}^{\\infty} nx^{n - 1} = \\dfrac{1}{(1 - x)^{2}}')
    if k == 'n':
        return [g, d1, '両辺に $x$ をかけると' + dm('\\sum_{n = 1}^{\\infty} nx^{n} = \\dfrac{x}{(1 - x)^{2}}'), sub + dm(f'{dfr(x)} \\div \\left({dfr(r)}\\right)^{{2}} = {dfr(x / r ** 2)}')]
    if k == 'np1':
        return [g, d1, '左辺は $1 + 2x + 3x^{2} + \\cdots$ なので，$n$ を $n + 1$ に書きかえると' + dm('\\sum_{n = 0}^{\\infty} (n + 1)x^{n} = \\dfrac{1}{(1 - x)^{2}}'), sub + dm(f'1 \\div \\left({dfr(r)}\\right)^{{2}} = {dfr(1 / r ** 2)}')]
    if k == 'n2':
        return [g, d1 + '両辺に $x$ をかけると' + dm('\\sum_{n = 1}^{\\infty} nx^{n} = \\dfrac{x}{(1 - x)^{2}}'), 'もう一度，両辺を $x$ で微分する．右辺は商の微分をして' + dm('\\dfrac{(1 - x)^{2} + 2x(1 - x)}{(1 - x)^{4}} = \\dfrac{1 + x}{(1 - x)^{3}}'), '両辺に $x$ をかけると' + dm('\\sum_{n = 1}^{\\infty} n^{2}x^{n} = \\dfrac{x(1 + x)}{(1 - x)^{3}}'), sub + dm(f'{dfr(x)} \\cdot {dfr(1 + x)} \\div \\left({dfr(r)}\\right)^{{3}} = {dfr(x * (1 + x) / r ** 3)}')]
    val = A.split(',\\ ')[-1]
    if k == 'inv_n':
        return [g, '両辺を $0$ から $x$ まで積分する(左辺は項別に積分できる)．' + dm('\\sum_{n = 0}^{\\infty} \\dfrac{x^{n + 1}}{n + 1} = \\int_{0}^{x} \\dfrac{dt}{1 - t} = \\left[-\\log(1 - t)\\right]_{0}^{x}'), '$n + 1$ を $n$ に書きかえると' + dm('\\sum_{n = 1}^{\\infty} \\dfrac{x^{n}}{n} = -\\log(1 - x)'), sub + dm(f'-\\log\\left(1 - {dfr(x)}\\right) = -\\log {dfr(r)} = {val}')]
    return ['$|x| < 1$ のとき，公比 $-x$ の等比級数の和の公式より' + dm('1 - x + x^{2} - x^{3} + \\cdots = \\sum_{n = 1}^{\\infty} (-1)^{n - 1}x^{n - 1} = \\dfrac{1}{1 + x}'), '両辺を $0$ から $x$ まで積分する(左辺は項別に積分できる)．' + dm('\\sum_{n = 1}^{\\infty} \\dfrac{(-1)^{n - 1}x^{n}}{n} = \\int_{0}^{x} \\dfrac{dt}{1 + t} = \\log(1 + x)'), sub + dm(f'\\log\\left(1 + {dfr(x)}\\right) = {val}')]

SOL = {'tr_leibniz': s_leibniz, 'tr_lim_exp': s_lim_exp, 'tr_lim_mac': s_lim_mac, 'tr_int_trig': s_int_trig, 'tr_int_irr': s_int_irr, 'tr_int_recur': s_int_recur, 'tr_improper_conv': s_improper, 'tr_surface': s_surface, 'tr_beta': s_beta, 'tr_series_sum': s_series, 'tr_conv_test': s_conv_test, 'tr_radius': s_radius, 'tr_conv_domain': s_conv_domain, 'tr_power_sum': s_power_sum}

def dval(P, x, y):
    ts = []
    for (i, j), c in sorted(P.items(), key=lambda t: (-sum(t[0]), -t[0][0])):
        fs = [pn(x) + (f'^{{{i}}}' if i > 1 else '')] * (i > 0) + [pn(y) + (f'^{{{j}}}' if j > 1 else '')] * (j > 0)
        t = ' \\cdot '.join(([dfr(c)] if abs(c) != 1 or not fs else []) + fs)
        ts.append('-' + t if c == -1 and fs else t)
    return add(*ts) if ts else '0'

def s_polar_pd(p):
    q = p.meta
    P, x0, y0 = (q['P'], q['x0'], q['y0'])
    fx, fy = (dpart(P, 0), dpart(P, 1))
    a, b = (peval(fx, x0, y0), peval(fy, x0, y0))
    r = rq(x0 * x0 + y0 * y0)
    zr, zt = [t.split(' = ')[1] for t in p.exam_answer.split(',\\ ')]
    ev = lambda g, s, v: f"{s} = {ptex2(g, 'x', 'y')}" + (f' = {dval(g, x0, y0)}' if any((k != (0, 0) for k in g)) and dval(g, x0, y0) != dfr(v) else '') + (f' = {dfr(v)}' if ptex2(g, 'x', 'y') != dfr(v) else '')
    return ['合成関数の偏微分の公式より' + dm('\\dfrac{\\partial z}{\\partial r} = z_{x}\\dfrac{\\partial x}{\\partial r} + z_{y}\\dfrac{\\partial y}{\\partial r} = z_{x}\\cos\\theta + z_{y}\\sin\\theta') + dm('\\dfrac{\\partial z}{\\partial \\theta} = z_{x}\\dfrac{\\partial x}{\\partial \\theta} + z_{y}\\dfrac{\\partial y}{\\partial \\theta} = -z_{x}r\\sin\\theta + z_{y}r\\cos\\theta'), f'問題の $r$，$\\theta$ の値を代入すると，$x = r\\cos\\theta = {x0}$，$y = r\\sin\\theta = {y0}$ である．この点での偏導関数の値は' + dm(ev(fx, 'z_{x}', a)) + dm(ev(fy, 'z_{y}', b)), f'$\\cos\\theta = \\dfrac{{x}}{{r}}$，$\\sin\\theta = \\dfrac{{y}}{{r}}$ なので' + dm(f'\\dfrac{{\\partial z}}{{\\partial r}} = \\dfrac{{z_{{x}}x + z_{{y}}y}}{{r}} = \\dfrac{{{pn(a)} \\cdot {pn(x0)} + {pn(b)} \\cdot {pn(y0)}}}{{{r}}} = {zr}'), f'また，$r\\cos\\theta = x$，$r\\sin\\theta = y$ なので' + dm(f'\\dfrac{{\\partial z}}{{\\partial \\theta}} = -z_{{x}}y + z_{{y}}x = -{pn(a)} \\cdot {pn(y0)} + {pn(b)} \\cdot {pn(x0)} = {zt}')]

def s_taylor2(p):
    i, a, b = (p.meta['i'], p.meta['p'], p.meta['q'])
    _, c0, (fx, fy), (A, B, C) = TAY2[i](a, b)
    ax, by = (co(a, 'x'), co(b, 'y'))
    u = plus([(a, 'x'), (b, 'y')])
    if i == 0:
        E = f'e^{{{u}}}'
        D = [co(k, E) for k in (a, b, a * a, a * b, b * b)]
    elif i in (1, 2):
        w = plus([(1, ''), (a, 'x'), (b, 'y')]) if i == 1 else plus([(1, ''), (-a, 'x'), (-b, 'y')])
        f = lambda k, n: ('-' if k < 0 else '') + f"\\dfrac{{{abs(k)}}}{{{('(' + w + f')^{{{n}}}' if n > 1 else w)}}}"
        D = [f(a, 1), f(b, 1), f(-a * a, 2), f(-a * b, 2), f(-b * b, 2)] if i == 1 else [f(a, 2), f(b, 2), f(2 * a * a, 3), f(2 * a * b, 3), f(2 * b * b, 3)]
    elif i in (3, 4):
        e, S, K = (f'e^{{{ax}}}', f'\\sin {by}', f'\\cos {by}')
        D = [co(a, e + S), co(b, e + K), co(a * a, e + S), co(a * b, e + K), co(-b * b, e + S)] if i == 3 else [co(a, e + K), co(-b, e + S), co(a * a, e + K), co(-a * b, e + S), co(-b * b, e + K)]
    else:
        S, K = (f'\\sin({u})', f'\\cos({u})')
        D = [co(-a, S), co(-b, S), co(-a * a, K), co(-a * b, K), co(-b * b, K)]
    V = [fx, fy, A, B, C]
    nm = ['f_{x}', 'f_{y}', 'f_{xx}', 'f_{xy}', 'f_{yy}']
    return ['原点のまわりの2次の項までのテイラー展開は' + dm('f(x,\\ y) \\fallingdotseq f(0,\\ 0) + f_{x}(0,\\ 0)x + f_{y}(0,\\ 0)y') + dm('\\qquad + \\dfrac{1}{2}\\left\\{f_{xx}(0,\\ 0)x^{2} + 2f_{xy}(0,\\ 0)xy + f_{yy}(0,\\ 0)y^{2}\\right\\}') + 'である．', '偏導関数は' + dm(f'{nm[0]} = {D[0]},\\qquad {nm[1]} = {D[1]}') + dm(f'{nm[2]} = {D[2]},\\qquad {nm[3]} = {D[3]}') + dm(f'{nm[4]} = {D[4]}'), '$x = 0$，$y = 0$ を代入すると，原点での値は' + dm(f'f = {c0},\\quad f_{{x}} = {V[0]},\\quad f_{{y}} = {V[1]}') + dm(f'f_{{xx}} = {V[2]},\\quad f_{{xy}} = {V[3]},\\quad f_{{yy}} = {V[4]}'), '公式に代入すると($xy$ の係数は $\\dfrac{1}{2} \\cdot 2f_{xy} = f_{xy}$ である)' + dm(f"f(x,\\ y) \\fallingdotseq {p.exam_answer.replace('frac', 'dfrac')}")]

def s_maxmin(p):
    q = p.meta
    R, c, b, M, m = (q['R'], F(q['c']), q['p'], q['M'], q['m'])
    f = plus([(1, 'x^{2}'), (c, 'y^{2}'), (b, 'x')])
    xc = F(-b, 2)
    cand = []
    s1 = f'(i) 円の内部を調べる．$f(x,\\ y) = {f}$ を偏微分して $0$ とおくと' + dm(f"f_{{x}} = {plus([(2, 'x'), (b, '')])} = 0,\\qquad f_{{y}} = {co(2 * c, 'y')} = 0") + f'なので，$(x,\\ y) = \\left({dfr(xc)},\\ 0\\right)$ である．'
    if xc * xc < R * R:
        v = xc * xc + b * xc
        s1 += 'この点は円の内部にあり，値は' + dm(f'f\\left({dfr(xc)},\\ 0\\right) = {dfr(v)}')
        cand.append(v)
    else:
        s1 += 'この点は円の内部にないので，候補にならない．'
    g = lambda x: (1 - c) * x * x + b * x + c * R * R
    G = plus([(1 - c, 'x^{2}'), (b, 'x'), (c * R * R, '')])
    s2 = f'(ii) 円周の上を調べる．$x^{{2}} + y^{{2}} = {R * R}$ より $y^{{2}} = {R * R} - x^{{2}}$ なので，代入すると' + dm(f"f = x^{{2}} + {pn(c)}({R * R} - x^{{2}}) {('+' if b > 0 else '-')} {ax_(abs(b))} = {G}") + f'となる．$-{R} \\leqq x \\leqq {R}$ の範囲で，この2次関数の値を調べる．両端では' + dm(f'x = {R}:\\ f = {dfr(g(F(R)))},\\qquad x = -{R}:\\ f = {dfr(g(F(-R)))}')
    cand += [g(F(R)), g(F(-R))]
    xv = F(-b, 2 * (1 - c))
    if -R < xv < R:
        s2 += '2次関数の軸(微分して $0$ になる点)は $x = ' + dfr(xv) + '$ で，範囲に入っている．そこでの値は' + dm(f'f = {dfr(g(xv))}')
        cand.append(g(xv))
    else:
        s2 += '2次関数の軸(微分して $0$ になる点)は $x = ' + dfr(xv) + '$ で，範囲の' + ('外にある．' if abs(xv) > R else '端にある．')
    del M, m
    return ['最大値・最小値は，円の内部で $f_{x} = f_{y} = 0$ となる点か，円周の上でとる．', s1, s2, '(iii) 候補の値 ' + '，'.join((f'${dfr(v)}$' for v in sorted(set(cand)))) + ' を比べると' + dm(p.exam_answer.replace('frac', 'dfrac'))]

def beta_int(a_tex, q, s, w):
    cs = [(math.comb(q, i) * (-1) ** i, q - i, s + i) for i in range(q + 1)]
    ex = add(*[co(c, (pw(a_tex, k) if not a_tex.isdigit() else '') + pw(w, j)) if not a_tex.isdigit() else co(c * int(a_tex) ** k, pw(w, j)) for c, k, j in cs])
    coef = sum((F(c, j + 1) for c, k, j in cs))
    prim = add(*[co(F(c, j + 1), pw(a_tex, k) + pw(w, j + 1)) if not a_tex.isdigit() else co(F(c * int(a_tex) ** k, j + 1), pw(w, j + 1)) for c, k, j in cs])
    return (ex, prim, coef)

def s_triple(p):
    q = p.meta
    P, Q, R = q['pqr']
    A = p.exam_answer.replace('frac', 'dfrac')
    if q['kind'] == 'box':
        a, b, c = (q['a'], q['b'], q['c'])
        one = lambda v, k, h: f'\\int_{{0}}^{{{h}}} {pw(v, k)}\\,d{v}' if k else f'\\int_{{0}}^{{{h}}} d{v}'
        val = [F(h ** (k + 1), k + 1) for h, k in ((a, P), (b, Q), (c, R))]
        dv = lambda v, k, h, r: dm(f'{one(v, k, h)} = \\left[{co(F(1, k + 1), pw(v, k + 1))}\\right]_{{0}}^{{{h}}} = {dfr(r)}')
        return ['積分範囲が直方体で，被積分関数が $x$，$y$，$z$ それぞれの式の積なので，3つの積分の積になる．' + dm(f"{one('x', P, a)} \\cdot {one('y', Q, b)} \\cdot {one('z', R, c)}"), 'それぞれを計算すると' + dv('x', P, a, val[0]) + dv('y', Q, b, val[1]) + dv('z', R, c, val[2]), 'よって，求める値は' + dm(f'{dfr(val[0])} \\cdot {dfr(val[1])} \\cdot {dfr(val[2])} = {A}')]
    a = q['a']
    f = pw('x', P) + pw('y', Q) + pw('z', R)
    out = [f'$x$ と $y$ を決めると，$z$ は $0 \\leqq z \\leqq {a} - x - y$ を動く．$z$ の範囲があるのは $x + y \\leqq {a}$ のときなので，累次積分に直すと' + dm(f'\\int_{{0}}^{{{a}}} \\left\\{{\\int_{{0}}^{{{a} - x}} \\left(\\int_{{0}}^{{{a} - x - y}} {f}\\,dz\\right)dy\\right\\}}dx')]
    s = R + 1
    xy = pw('x', P) + pw('y', Q)
    out.append('まず $z$ で積分すると' + dm(f"\\int_{{0}}^{{{a} - x - y}} {f}\\,dz = {co(F(1, s), xy)}{('(' if xy or s > 1 or True else '')}{a} - x - y){('' if s == 1 else f'^{{{s}}}')}"))
    ex, pr, k2 = beta_int('u', Q, s, 'w')
    out.append(f'次に $y$ で積分する．$u = {a} - x$，$w = u - y$ とおくと，$y : 0 \\to u$ のとき $w : u \\to 0$，$dy = -dw$ なので' + dm(f"\\int_{{0}}^{{u}} {pw('y', Q)}(u - y){('' if s == 1 else f'^{{{s}}}')}\\,dy = \\int_{{0}}^{{u}} {pw('(u - w)', Q)}{pw('w', s)}\\,dw") + ((dm(f'= \\int_{{0}}^{{u}} \\left({ex}\\right)dw') if Q else '') + dm(f"= \\left[{pr}\\right]_{{0}}^{{u}} = {co(k2, pw('u', Q + s + 1))}")))
    e = Q + s + 1
    k = F(1, s) * k2
    ex, pr, k3 = beta_int(str(a), P, e, 'u')
    V = k * k3 * a ** (P + e + 1)
    out.append(f'最後に $x$ で積分する．$x = {a} - u$，$dx = -du$ なので' + dm(f"{dfr(k)}\\int_{{0}}^{{{a}}} {pw('x', P)}({a} - x)^{{{e}}}\\,dx = {dfr(k)}\\int_{{0}}^{{{a}}} {pw(f'({a} - u)', P)}u^{{{e}}}\\,du") + (dm(f'= {dfr(k)}\\int_{{0}}^{{{a}}} \\left({ex}\\right)du') if P else '') + dm(f'= {dfr(k)}\\left[{pr}\\right]_{{0}}^{{{a}}}') + dm(f'= {dfr(k)} \\cdot {dfr(k3 * a ** (P + e + 1))} = {A}'))
    assert dfr(V) == A
    return out

SPH = '球座標 $x = r\\sin\\theta\\cos\\varphi$，$y = r\\sin\\theta\\sin\\varphi$，$z = r\\cos\\theta$ を使う．$dx\\,dy\\,dz = r^{2}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi$ である．'

CYL = '円柱座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$，$z = z$ を使う．$dx\\,dy\\,dz = r\\,dr\\,d\\theta\\,dz$ である．'

TWOPI = '\\int_{0}^{2\\pi} d\\varphi = 2\\pi'

def s_cyl_sph(p):
    q, A = (p.meta, p.exam_answer.replace('frac', 'dfrac'))
    k, a, h = (q['kind'], q['a'], q['h'])
    rg = f'積分範囲は $0 \\leqq r \\leqq {a}$，$0 \\leqq \\theta \\leqq \\pi$，$0 \\leqq \\varphi \\leqq 2\\pi$ になる．'
    r5 = f'\\int_{{0}}^{{{a}}} r^{{4}}\\,dr = \\left[\\dfrac{{1}}{{5}}r^{{5}}\\right]_{{0}}^{{{a}}} = {dfr(F(a ** 5, 5))}'
    si = '\\int_{0}^{\\pi} \\sin\\theta\\,d\\theta = \\left[-\\cos\\theta\\right]_{0}^{\\pi} = 2'
    if k == 'ball_r2':
        return [SPH + rg, '$x^{2} + y^{2} + z^{2} = r^{2}$ なので，求める積分は' + dm(f'\\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{\\pi}}\\int_{{0}}^{{{a}}} r^{{2}} \\cdot r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi') + '$r$，$\\theta$，$\\varphi$ それぞれの式の積なので，3つの積分の積になる．' + dm(r5) + dm(si) + dm(TWOPI), 'よって，求める値は' + dm(f'{dfr(F(a ** 5, 5))} \\cdot 2 \\cdot 2\\pi = {A}')]
    if k == 'ball_z2':
        return [SPH + rg, '$z^{2} = r^{2}\\cos^{2}\\theta$ なので，求める積分は' + dm(f'\\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{\\pi}}\\int_{{0}}^{{{a}}} r^{{2}}\\cos^{{2}}\\theta \\cdot r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi') + '$r$，$\\theta$，$\\varphi$ それぞれの式の積なので，3つの積分の積になる．' + dm(r5) + dm('\\int_{0}^{\\pi} \\cos^{2}\\theta\\sin\\theta\\,d\\theta = \\left[-\\dfrac{1}{3}\\cos^{3}\\theta\\right]_{0}^{\\pi} = \\dfrac{2}{3}') + dm(TWOPI), 'よって，求める値は' + dm(f'{dfr(F(a ** 5, 5))} \\cdot \\dfrac{{2}}{{3}} \\cdot 2\\pi = {A}')]
    if k == 'cyl_r2':
        return [CYL + f'積分範囲は $0 \\leqq r \\leqq {a}$，$0 \\leqq \\theta \\leqq 2\\pi$，$0 \\leqq z \\leqq {h}$ になる．', '$x^{2} + y^{2} = r^{2}$ なので，求める積分は' + dm(f'\\int_{{0}}^{{{h}}}\\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{{a}}} r^{{2}} \\cdot r\\,dr\\,d\\theta\\,dz') + 'それぞれの積分の積になるので' + dm(f'\\int_{{0}}^{{{a}}} r^{{3}}\\,dr = \\left[\\dfrac{{1}}{{4}}r^{{4}}\\right]_{{0}}^{{{a}}} = {dfr(F(a ** 4, 4))}') + dm(f'\\int_{{0}}^{{2\\pi}} d\\theta = 2\\pi,\\qquad \\int_{{0}}^{{{h}}} dz = {h}'), 'よって，求める値は' + dm(f'{dfr(F(a ** 4, 4))} \\cdot 2\\pi \\cdot {h} = {A}')]
    if k == 'parab':
        R = rq(h)
        return [CYL + f'$x^{{2}} + y^{{2}} = r^{{2}}$ なので，$z$ の範囲は $r^{{2}} \\leqq z \\leqq {h}$ である．この範囲があるのは $r^{{2}} \\leqq {h}$，つまり $0 \\leqq r \\leqq {R}$ のときである．', f'$z$ で先に積分すると，${h} - r^{{2}}$ になるので' + dm(f"\\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{{R}}} \\left({h} - r^{{2}}\\right)r\\,dr\\,d\\theta = 2\\pi\\int_{{0}}^{{{R}}} \\left({co(h, 'r')} - r^{{3}}\\right)dr"), '計算すると' + dm(f"2\\pi\\left[{co(F(h, 2), 'r^{2}')} - \\dfrac{{1}}{{4}}r^{{4}}\\right]_{{0}}^{{{R}}} = 2\\pi\\left({dfr(F(h * h, 2))} - {dfr(F(h * h, 4))}\\right) = {A}")]
    a3 = a ** 3
    return [SPH + rg, '$\\left(x^{2} + y^{2} + z^{2}\\right)^{\\frac{3}{2}} = r^{3}$ なので，求める積分は' + dm(f'\\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{\\pi}}\\int_{{0}}^{{{a}}} e^{{-r^{{3}}}}r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi') + "それぞれの積分の積になる．$\\left(e^{-r^{3}}\\right)' = -3r^{2}e^{-r^{3}}$ なので" + dm(f'\\int_{{0}}^{{{a}}} e^{{-r^{{3}}}}r^{{2}}\\,dr = \\left[-\\dfrac{{1}}{{3}}e^{{-r^{{3}}}}\\right]_{{0}}^{{{a}}} = \\dfrac{{1}}{{3}}\\left(1 - e^{{-{a3}}}\\right)') + dm(si) + dm(TWOPI), 'よって，求める値は' + dm(f'\\dfrac{{1}}{{3}}\\left(1 - e^{{-{a3}}}\\right) \\cdot 2 \\cdot 2\\pi = {A}')]

def s_volume(p):
    q, A = (p.meta, p.exam_answer.replace('frac', 'dfrac'))
    k, a = (q['kind'], q['a'])
    s = a * a
    if k == 'two_cyl':
        r = f'\\sqrt{{{s} - x^{{2}}}}'
        return ['$x$ 軸に垂直な平面で切った切り口の面積を求めて，$x$ で積分する．' + f'$x$($-{a} \\leqq x \\leqq {a}$)を決めると，$y^{{2}} \\leqq {s} - x^{{2}}$，$z^{{2}} \\leqq {s} - x^{{2}}$ なので' + dm(f'-{r} \\leqq y \\leqq {r},\\qquad -{r} \\leqq z \\leqq {r}'), f'切り口は，1辺の長さが $2{r}$ の正方形で，その面積は' + dm(f'\\left(2{r}\\right)^{{2}} = 4\\left({s} - x^{{2}}\\right)'), 'よって，体積は($x$ の偶関数なので，$0$ 以上の部分を2倍する)' + dm(f"V = 2\\int_{{0}}^{{{a}}} 4\\left({s} - x^{{2}}\\right)dx = 8\\left[{co(s, 'x')} - \\dfrac{{1}}{{3}}x^{{3}}\\right]_{{0}}^{{{a}}}") + dm(f'= 8\\left({a ** 3} - {dfr(F(a ** 3, 3))}\\right) = {A}')]
    if k == 'viviani':
        ac = co(a, '\\cos\\theta')
        return [f"球は $z = \\pm\\sqrt{{{s} - x^{{2}} - y^{{2}}}}$ の間の部分なので，底面 $D:\\ x^{{2}} + y^{{2}} \\leqq {co(a, 'x')}$ の上で高さは $2\\sqrt{{{s} - x^{{2}} - y^{{2}}}}$ である．極座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$ を使うと，$D$ は $r^{{2}} \\leqq {co(a, 'r' + chr(92) + 'cos' + chr(92) + 'theta')}$ より" + dm(f'0 \\leqq r \\leqq {ac},\\qquad -\\dfrac{{\\pi}}{{2}} \\leqq \\theta \\leqq \\dfrac{{\\pi}}{{2}}'), '$x$ 軸について対称なので，$0 \\leqq \\theta \\leqq \\dfrac{\\pi}{2}$ の部分を2倍すると' + dm(f'V = 4\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}}\\int_{{0}}^{{{ac}}} \\sqrt{{{s} - r^{{2}}}}\\,r\\,dr\\,d\\theta'), '内側の積分は' + dm(f'\\left[-\\dfrac{{1}}{{3}}\\left({s} - r^{{2}}\\right)^{{\\frac{{3}}{{2}}}}\\right]_{{0}}^{{{ac}}} = {dfr(F(a ** 3, 3))}\\left(1 - \\sin^{{3}}\\theta\\right)') + f"(${s} - {co(s, chr(92) + 'cos^{2}' + chr(92) + 'theta')} = {co(s, chr(92) + 'sin^{2}' + chr(92) + 'theta')}$ を使った．)", '$\\displaystyle \\int_{0}^{\\frac{\\pi}{2}} \\sin^{3}\\theta\\,d\\theta = \\dfrac{2}{3}$ なので' + dm(f'V = {dfr(F(4 * a ** 3, 3))}\\left(\\dfrac{{\\pi}}{{2}} - \\dfrac{{2}}{{3}}\\right) = {A}')]
    if k == 'parab2':
        c, b = (q['p'], q['b'])
        R2 = F(b, 2 * c)
        cc = co(c, 'r^{2}')
        return [CYL + f'2つの曲面は $z = {cc}$，$z = {b} - {cc}$ と表される．交わるところでは ${cc} = {b} - {cc}$ なので' + dm(f'r^{{2}} = {dfr(R2)}'), f'$0 \\leqq r \\leqq {rq(R2)}$ の範囲で，立体の高さは' + dm(f"\\left({b} - {cc}\\right) - {cc} = {b} - {co(2 * c, 'r^{2}')}"), 'よって，体積は' + dm(f"V = \\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{{rq(R2)}}} \\left({b} - {co(2 * c, 'r^{2}')}\\right)r\\,dr\\,d\\theta = 2\\pi\\left[{co(F(b, 2), 'r^{2}')} - {co(F(c, 2), 'r^{4}')}\\right]_{{0}}^{{{rq(R2)}}}") + dm(f'= 2\\pi\\left({dfr(F(b, 2) * R2)} - {dfr(F(c, 2) * R2 ** 2)}\\right) = {A}')]
    return [SPH + f'球の条件は $0 \\leqq r \\leqq {a}$ である．', '円錐 $z = \\sqrt{x^{2} + y^{2}}$ の上では $r\\cos\\theta = r\\sin\\theta$，つまり $\\theta = \\dfrac{\\pi}{4}$ である．円錐の内部は $z$ 軸に近い側なので $0 \\leqq \\theta \\leqq \\dfrac{\\pi}{4}$ となる．よって' + dm(f'V = \\int_{{0}}^{{2\\pi}}\\int_{{0}}^{{\\frac{{\\pi}}{{4}}}}\\int_{{0}}^{{{a}}} r^{{2}}\\sin\\theta\\,dr\\,d\\theta\\,d\\varphi'), 'それぞれの積分の積になるので' + dm(f'\\int_{{0}}^{{{a}}} r^{{2}}\\,dr = {dfr(F(a ** 3, 3))}') + dm('\\int_{0}^{\\frac{\\pi}{4}} \\sin\\theta\\,d\\theta = \\left[-\\cos\\theta\\right]_{0}^{\\frac{\\pi}{4}} = 1 - \\dfrac{\\sqrt{2}}{2}') + dm(TWOPI), 'かけ合わせると' + dm(f'V = {A}')]

def s_euler(p):
    q, A = (p.meta, p.exam_answer)
    a, b, rs, K, e = (q['a'], q['b'], q['rs'], q['K'], q['e'])
    m2 = plus([(1, 'm^{2}'), (a - 1, 'm'), (b, '')])
    lhs = add('m(m - 1)', co(a, 'm') if a else '0', co(b, '') if b else '0')
    fs = ''.join((fac(r, 'm') for r in sorted(rs))) if rs[0] != rs[1] else fac(rs[0], 'm') + '^{2}'
    if rs[0] != rs[1] and 0 in rs:
        fs = ''.join((fac(r, 'm') for r in sorted(rs, key=lambda t: t != 0)))
    s0 = [('右辺を $0$ とした方程式を，先に解く．' if K else '') + "$y = x^{m}$ とおくと $y' = mx^{m - 1}$，$y'' = m(m - 1)x^{m - 2}$ なので，$x^{2}y'' = m(m - 1)x^{m}$，$xy' = mx^{m}$ となる．代入して $x^{m}$ でわると" + dm(f'{lhs} = 0') + (dm(f'{m2} = 0') if m2 != lhs else '') + dm(f'{fs} = 0')]
    if rs[0] == rs[1]:
        r = rs[0]
        x = pw('x', r)
        return s0 + [f'$m = {r}$(2重解)なので，$y = {x}$ は解である．もう1つの解は，$x = e^{{t}}$ とおいて求める．' + dm("xy' = \\dfrac{dy}{dt},\\qquad x^{2}y'' = \\dfrac{d^{2}y}{dt^{2}} - \\dfrac{dy}{dt}") + 'なので，$t$ についての定数係数の微分方程式' + dm(add('\\dfrac{d^{2}y}{dt^{2}}', co(a - 1, '\\dfrac{dy}{dt}') if a != 1 else '0', co(b, 'y')) + ' = 0') + 'になる．', f"特性方程式の解は $m = {r}$(2重解)なので，解は $y = (C_{{1}} + C_{{2}}t)e^{{{co(r, 't')}}}$ である．$t = \\log x$ にもどすと，一般解は" + dm(A)]
    r1, r2 = sorted(rs)
    hom = f"C_{{1}}{pw('x', r1)} + C_{{2}}{pw('x', r2)}"
    s0.append(f'$m = {r1},\\ {r2}$ なので，' + ('右辺を $0$ とした方程式の' if K else '') + '一般解は' + dm(f'y = {hom}'))
    if K:
        den = e * (e - 1) + a * e + b
        x = pw('x', e)
        s0.append((f'右辺が ${co(K, x)}$ なので，特殊解を $y = A{x}$ とおいて代入すると' if e else f'右辺が定数 ${K}$ なので，特殊解を $y = A$(定数)とおいて代入すると') + (dm(f"\\left\\{{{add(f'{e} ' + chr(92) + f'cdot {e - 1}' if e > 1 else '0', pn(a) + ' ' + chr(92) + f'cdot {e}' if a else '0', co(b, '') if b else '0')}\\right\\}}A{x} = {co(K, x)}") if e else '') + dm(f"{co(den, 'A')} = {K}") + f'なので，$A = {dfr(F(K, den))}$ である．')
        s0.append('よって，一般解は' + dm(A))
    return s0

def s_var_param(p):
    ode = p.meta['ode']
    hd = "右辺を $0$ とした方程式の基本解を $y_{1}$，$y_{2}$ とする．$y = u_{1}y_{1} + u_{2}y_{2}$($u_{1}$，$u_{2}$ は $x$ の関数)とおき，$u_{1}'y_{1} + u_{2}'y_{2} = 0$ という条件をつけると，$u_{1}'$，$u_{2}'$ は次の連立方程式で決まる($R$ は右辺)．" + dm("\\left\\{\\begin{aligned} u_{1}'y_{1} + u_{2}'y_{2} &= 0 \\\\ u_{1}'y_{1}' + u_{2}'y_{2}' &= R \\end{aligned}\\right.") + 'これを解くと' + dm("u_{1}' = -\\dfrac{y_{2}R}{W},\\quad u_{2}' = \\dfrac{y_{1}R}{W},\\quad W = y_{1}y_{2}' - y_{1}'y_{2}")
    A = '$y = u_{1}y_{1} + u_{2}y_{2}$ に代入すると，一般解は' + dm(p.exam_answer)
    if 'cos x' in ode or 'sin x' in ode:
        s = ['特性方程式 $\\lambda^{2} + 1 = 0$ の解は $\\lambda = \\pm i$ なので，$y_{1} = \\cos x$，$y_{2} = \\sin x$ とする．' + dm('W = \\cos x \\cdot \\cos x - (-\\sin x) \\cdot \\sin x = 1')]
        if 'cos x' in ode:
            s += ['$R = \\dfrac{1}{\\cos x}$ なので' + dm("u_{1}' = -\\dfrac{\\sin x}{\\cos x},\\qquad u_{2}' = \\dfrac{\\cos x}{\\cos x} = 1"), '積分すると($C_{1}$，$C_{2}$ は積分定数)' + dm('u_{1} = \\log|\\cos x| + C_{1},\\qquad u_{2} = x + C_{2}')]
        else:
            s += ['$R = \\dfrac{1}{\\sin x}$ なので' + dm("u_{1}' = -\\dfrac{\\sin x}{\\sin x} = -1,\\qquad u_{2}' = \\dfrac{\\cos x}{\\sin x}"), '積分すると($C_{1}$，$C_{2}$ は積分定数)' + dm('u_{1} = -x + C_{1},\\qquad u_{2} = \\log|\\sin x| + C_{2}')]
        return [hd] + s + [A]
    if '- y =' in ode and "2y'" not in ode:
        return [hd, '特性方程式 $\\lambda^{2} - 1 = 0$ の解は $\\lambda = \\pm 1$ なので，$y_{1} = e^{x}$，$y_{2} = e^{-x}$ とする．' + dm('W = e^{x} \\cdot \\left(-e^{-x}\\right) - e^{x} \\cdot e^{-x} = -2'), '$R = \\dfrac{2}{e^{x} + 1}$ なので' + dm("u_{1}' = \\dfrac{e^{-x}}{e^{x} + 1},\\qquad u_{2}' = -\\dfrac{e^{x}}{e^{x} + 1}"), "$u_{1}'$ は，分母と分子に $e^{-x}$ をかけて変形すると" + dm('\\dfrac{e^{-2x}}{1 + e^{-x}} = e^{-x} - \\dfrac{e^{-x}}{1 + e^{-x}}') + 'となるので，積分すると' + dm('u_{1} = -e^{-x} + \\log(1 + e^{-x}) + C_{1}') + dm('u_{2} = -\\log(e^{x} + 1) + C_{2}'), A]
    sq = 'x^{2}' in ode
    s = [hd, '特性方程式 $\\lambda^{2} - 2\\lambda + 1 = 0$ の解は $\\lambda = 1$(2重解)なので，$y_{1} = e^{x}$，$y_{2} = xe^{x}$ とする．' + dm('W = e^{x} \\cdot (1 + x)e^{x} - e^{x} \\cdot xe^{x} = e^{2x}')]
    if sq:
        s += ['$R = \\dfrac{e^{x}}{x^{2}}$ なので' + dm("u_{1}' = -\\dfrac{xe^{x}}{e^{2x}} \\cdot \\dfrac{e^{x}}{x^{2}} = -\\dfrac{1}{x},\\qquad u_{2}' = \\dfrac{e^{x}}{e^{2x}} \\cdot \\dfrac{e^{x}}{x^{2}} = \\dfrac{1}{x^{2}}"), '積分すると' + dm('u_{1} = -\\log|x| + C_{1},\\qquad u_{2} = -\\dfrac{1}{x} + C_{2}'), '$y = u_{1}y_{1} + u_{2}y_{2}$ に代入すると' + dm('y = \\left(-\\log|x| + C_{1}\\right)e^{x} + \\left(-\\dfrac{1}{x} + C_{2}\\right)xe^{x}') + '$-e^{x}$ の項は $C_{1}e^{x}$ にまとめられるので，一般解は' + dm(p.exam_answer)]
    else:
        s += ['$R = \\dfrac{e^{x}}{x}$ なので' + dm("u_{1}' = -\\dfrac{xe^{x}}{e^{2x}} \\cdot \\dfrac{e^{x}}{x} = -1,\\qquad u_{2}' = \\dfrac{e^{x}}{e^{2x}} \\cdot \\dfrac{e^{x}}{x} = \\dfrac{1}{x}"), '積分すると' + dm('u_{1} = -x + C_{1},\\qquad u_{2} = \\log|x| + C_{2}'), '$y = u_{1}y_{1} + u_{2}y_{2}$ に代入すると' + dm('y = \\left(-x + C_{1}\\right)e^{x} + \\left(\\log|x| + C_{2}\\right)xe^{x}') + '$-xe^{x}$ の項は $C_{2}xe^{x}$ にまとめられるので，一般解は' + dm(p.exam_answer)]
    return s

def s_subst(p):
    k, c, A = (p.meta['kind'], p.meta['c'], p.exam_answer)
    if k == 'sq':
        u = plus([(1, 'x'), (1, 'y'), (c, '')])
        return [f'右辺が ${u}$ のかたまりだけの式なので，$u = {u}$ とおく．両辺を $x$ で微分すると' + dm("u' = 1 + y'") + "もとの方程式より $y' = u^{2}$ なので" + dm('\\dfrac{du}{dx} = 1 + u^{2}'), '変数を分離して積分すると' + dm('\\int \\dfrac{1}{1 + u^{2}}\\,du = \\int dx') + dm('\\tan^{-1}u = x + C') + dm('u = \\tan(x + C)'), f'$u = {u}$ にもどすと' + dm(f'{u} = \\tan(x + C)') + 'よって，一般解は' + dm(A)]
    return ['右辺が $x - y$ のかたまりだけの式なので，$u = x - y$ とおく．両辺を $x$ で微分すると' + dm("u' = 1 - y'") + "もとの方程式より $y' = \\cos u$ なので，半角の公式を使って" + dm('\\dfrac{du}{dx} = 1 - \\cos u = 2\\sin^{2}\\dfrac{u}{2}'), '変数を分離して積分すると' + dm('\\int \\dfrac{1}{2\\sin^{2}\\dfrac{u}{2}}\\,du = \\int dx'), "$\\left(\\dfrac{1}{\\tan\\dfrac{u}{2}}\\right)' = -\\dfrac{1}{2\\sin^{2}\\dfrac{u}{2}}$ なので" + dm('-\\dfrac{1}{\\tan\\dfrac{u}{2}} = x + c') + '$-c = C$ とおいて $u = x - y$ にもどすと，一般解は' + dm(A), '(注意) $\\sin\\dfrac{u}{2} = 0$，つまり $x - y = 2n\\pi$($n$ は整数)も解である．']

def eig2_sol(A, ls, vs):
    (a, b), (c, d) = A
    t, D = (a + d, a * d - b * c)
    out = [f'係数行列を $A = {mt(A)}$ とする．固有方程式は' + dm(f"|A - {L} E| = {mt([[add(str(a), '-' + L) if a else '-' + L, str(b)], [str(c), add(str(d), '-' + L) if d else '-' + L]], 'vmatrix')} = 0") + dm(f"{add(L + '^{2}', co(-t, L), co(D, ''))} = 0") + dm(f'{fac(ls[0])}{fac(ls[1])} = 0') + f'なので，固有値は ${L} = {ls[0]},\\ {ls[1]}$ である．']
    for l, v in zip(ls, vs):
        M = [[a - l, b], [c, d - l]]
        r = next((r for r in M if any(r)))
        g = math.gcd(*r) * (-1 if next((x for x in r if x)) < 0 else 1)
        out.append(f"${L} = {l}$ のとき，$(A {('-' if l > 0 else '+')} {('' if abs(l) == 1 else abs(l))}E)\\vec{{x}} = \\vec{{0}}$ は".replace('(A + 0E)', 'A') + dm(f"{plus([(r[0] // g, 'x'), (r[1] // g, 'y')])} = 0") + f'になるので，固有ベクトルの1つは ${evec(v)}$ である．')
    return out

def s_sys_ode(p):
    q = p.meta
    P, ls = (q['P'], q['l'])
    vs = [[int(P[0][j]), int(P[1][j])] for j in range(2)]
    return eig2_sol(q['A'], ls, vs) + [f'$\\vec{{v}}$ が固有値 ${L}$ の固有ベクトルのとき，$\\vec{{x}} = e^{{{L} t}}\\vec{{v}}$ は $\\dfrac{{d\\vec{{x}}}}{{dt}} = {L} e^{{{L} t}}\\vec{{v}} = A\\vec{{x}}$ をみたすので，解である．一般解は，2つの解の1次結合である．' + dm(p.exam_answer), '(固有ベクトルのとり方によって，見かけのちがう形になることもある．)']

def ett(l, v='t'):
    return '1' if l == 0 else f'e^{{{co(l, v)}}}'

def s_matexp(p):
    A = [[int(x) for x in r] for r in p.meta['A']]
    B = p.exam_answer
    (a, b), (c, d) = A
    if b and c or a != d:
        t, D = (a + d, a * d - b * c)
        s = math.isqrt(t * t - 4 * D)
        ls = [(t - s) // 2, (t + s) // 2]
        vs = [[int(x) for x in null_basis([[a - l, b], [c, d - l]])[0]] for l in ls]
        vs = [[x // math.gcd(*v) for x in v] for v in vs]
        P = [[vs[0][0], vs[1][0]], [vs[0][1], vs[1][1]]]
        Pi = inv(P)
        E = f'\\begin{{pmatrix}} {ett(ls[0])} & 0 \\\\ 0 & {ett(ls[1])} \\end{{pmatrix}}'
        s = eig2_sol(A, ls, vs)
        s[0] = s[0].replace('係数行列を $A = ' + mt(A) + '$ とする．', '')
        return s + [f'固有ベクトルを並べて $P = {mt(P)}$ とおくと' + dm(f'P^{{-1}}AP = {mt([[ls[0], 0], [0, ls[1]]])},\\qquad P^{{-1}} = {mt(Pi)}'), '$A^{n} = P(P^{-1}AP)^{n}P^{-1}$ なので，$e^{tA} = E + tA + \\dfrac{t^{2}}{2!}A^{2} + \\cdots$ も，対角成分ごとに計算できて' + dm(f'e^{{tA}} = P{E}P^{{-1}}') + dm(f'= {mt(P)}{E}{mt(Pi)}') + dm(f'= {B}'), '(検算) $t = 0$ とすると，単位行列になる．']
    N = [[0, b], [c, 0]]
    n = b or c
    return [f'$A$ を，単位行列の定数倍と残りの部分に分ける．' + dm(f"A = {co(a, 'E')} + N,\\qquad N = {mt(N)}") + '$N$ を2乗すると' + dm(f'N^{{2}} = {mt([[0, 0], [0, 0]])}') + 'なので，$N^{2}$ 以降はすべて零行列である．', '$E$ と $N$ は積の順序を入れかえられるので' + dm(f"e^{{tA}} = e^{{{co(a, 't')}E}}e^{{tN}} = {ett(a)}\\left(E + tN + \\dfrac{{t^{{2}}}}{{2!}}N^{{2}} + \\cdots\\right)") + dm(f'= {ett(a)}(E + tN)'), 'よって' + dm(f"e^{{tA}} = {ett(a)}\\begin{{pmatrix}} 1 & {(co(n, 't') if b else 0)} \\\\ {(co(n, 't') if c else 0)} & 1 \\end{{pmatrix}} = {B}")]

def s_eq_linear(p):
    (a, b), (c, d) = p.meta['A']
    k = p.meta['cl']
    t, D = (a + d, a * d - b * c)
    disc = t * t - 4 * D
    lam, name = p.exam_answer.split(',\\ \\text{')
    name = name.rstrip('}')
    pol = add(L + '^{2}', co(-t, L), co(D, ''))
    why = {'sn': '2つの固有値はどちらも負の実数なので，解は平衡点に近づく', 'un': '2つの固有値はどちらも正の実数なので，解は平衡点から遠ざかる', 'sad': '固有値は正と負の実数なので，近づく方向と遠ざかる方向がある', 'ss': '固有値は虚数で，実部が負なので，解は平衡点のまわりを回りながら近づく', 'us': '固有値は虚数で，実部が正なので，解は平衡点のまわりを回りながら遠ざかる', 'c': '固有値は純虚数(実部が $0$)なので，解は平衡点のまわりを回り続ける'}[k]
    s = math.isqrt(abs(disc))
    if disc > 0 and s * s == disc:
        l1, l2 = ((t - s) // 2, (t + s) // 2)
        how = dm(f'{fac(l1)}{fac(l2)} = 0')
    else:
        how = '解の公式より' + dm(f"{L} = \\dfrac{{{(t if t else '')}{(' ' if t else '')}\\pm \\sqrt{{{(f'{pn(t)}^{{2}}' if t else '')}{(' - ' if t else '-') + '4 ' + chr(92) + 'cdot ' + pn(D)}}}}}{{2}} = \\dfrac{{{(t if t else '')}{(' ' if t else '')}\\pm \\sqrt{{{disc}}}}}{{2}}")
    return [f'係数行列は $A = {mt([[a, b], [c, d]])}$ である．固有方程式は' + dm(f"|A - {L} E| = {mt([[add(str(a), '-' + L) if a else '-' + L, str(b)], [str(c), add(str(d), '-' + L) if d else '-' + L]], 'vmatrix')} = 0") + dm(f'{pol} = 0') + how + f'なので，固有値は ${lam}$ である．', '平衡点の種類は，固有値で次のように決まる．', '・2つとも実数で，同じ符号：結節点(負なら安定，正なら不安定)', '・2つとも実数で，異なる符号：鞍点', '・虚数：渦状点(実部が負なら安定，正なら不安定)．実部が $0$ なら渦心点', f'この問題では，{why}．よって，{name}である．']

def s_eq_model(p):
    q, A = (p.meta, p.exam_answer.replace('frac', 'dfrac'))
    k = q['kind']
    if k == 'lv':
        a, b, c, d = q['abcd']
        X, Y = (F(c, d), F(a, b))
        f, g = (plus([(a, 'x'), (-b, 'xy')]), plus([(-c, 'y'), (d, 'xy')]))
        ev = A.split('\\lambda = ')[1]
        return ['平衡点では，どちらの右辺も $0$ になる．$x > 0$，$y > 0$ なので，かっこの中が $0$ である．' + dm(f"{a} - {co(b, 'y')} = 0,\\qquad -{c} + {co(d, 'x')} = 0") + f'よって，平衡点は $\\left({dfr(X)},\\ {dfr(Y)}\\right)$ である．', f'右辺を $f = {f}$，$g = {g}$ とおく．線形化した方程式の係数行列は，偏導関数を並べたヤコビ行列である．' + dm(f"\\begin{{pmatrix}} f_{{x}} & f_{{y}} \\\\ g_{{x}} & g_{{y}} \\end{{pmatrix}} = \\begin{{pmatrix}} {plus([(a, ''), (-b, 'y')])} & {co(-b, 'x')} \\\\ {co(d, 'y')} & {plus([(-c, ''), (d, 'x')])} \\end{{pmatrix}}"), '平衡点の座標を代入すると' + dm(mt([[0, -b * X], [d * Y, 0]])) + '固有方程式は' + dm(f'{L}^{{2}} - {pn(-b * X)} \\cdot {pn(d * Y)} = 0') + dm(f'{L}^{{2}} = {-a * c}') + f'なので，固有値は ${L} = {ev}$ である．', '固有値が純虚数なので，平衡点の近くの解は，平衡点のまわりを周期的に回る．']
    if k == 'rich':
        a, b, c, d, g, h = q['abcdgh']
        D = a * d - b * c
        X, Y = (F(d * g + b * h, D), F(c * g + a * h, D))
        t = -(a + d)
        ds = t * t - 4 * D
        rt = rq(ds) if ds >= 0 else ''
        return ['平衡点では，どちらの右辺も $0$ になる．' + dm(f"\\left\\{{\\begin{{aligned}} {plus([(-a, 'x'), (b, 'y')])} &= {-g} \\\\ {plus([(c, 'x'), (-d, 'y')])} &= {-h} \\end{{aligned}}\\right."), f'係数の行列式は $(-{a}) \\cdot (-{d}) - {b} \\cdot {c} = {D}$ なので，クラメルの公式より' + dm(f"x = \\dfrac{{1}}{{{D}}}{mt([[-g, b], [-h, -d]], 'vmatrix')} = {dfr(X)},\\qquad y = \\dfrac{{1}}{{{D}}}{mt([[-a, -g], [c, -h]], 'vmatrix')} = {dfr(Y)}"), f'平衡点からのずれは，係数行列 ${mt([[-a, b], [c, -d]])}$ の連立微分方程式に従う．固有方程式は' + dm(f"{add(L + '^{2}', co(-t, L), co(D, ''))} = 0") + dm(f'{L} = \\dfrac{{{t} \\pm {rt}}}{{2}}'), f'2つの固有値の積は ${D} > 0$，和は ${t} < 0$ なので，どちらの固有値も負である．ずれは時間とともに $0$ に近づくので，平衡点は安定である．' if D > 0 else f'2つの固有値の積は ${D} < 0$ なので，固有値の1つは正である．その方向のずれは時間とともに大きくなるので，平衡点は不安定である．']
    be, ga, S0 = (q['beta'], q['gamma'], q['S0'])
    rho = ga / be
    return ['感染者数 $I$ の変化は，$I$ をくくり出すと' + dm(f'\\dfrac{{dI}}{{dt}} = I\\left({dfr(be)}S - {dfr(ga)}\\right)') + 'となる．$I > 0$ なので，かっこの中の符号で増減が決まる．', 'かっこの中が $0$ になるのは' + dm(f'S = {dfr(ga)} \\div {dfr(be)} = {dfr(rho)}') + f'のときである．$S$ がこの値(閾値)より大きければ $I$ は増加し，小さければ減少する．', f"$S_{{0}} = {S0} {('>' if S0 > rho else '<')} {dfr(rho)}$ なので，はじめに $I$ は{('増加' if S0 > rho else '減少')}する．"]

SOL |= {'tr_polar_pd': s_polar_pd, 'tr_taylor2': s_taylor2, 'tr_maxmin_disk': s_maxmin, 'tr_triple': s_triple, 'tr_cyl_sph': s_cyl_sph, 'tr_volume': s_volume, 'tr_euler': s_euler, 'tr_var_param': s_var_param, 'tr_subst': s_subst, 'tr_sys_ode': s_sys_ode, 'tr_matexp': s_matexp, 'tr_eq_linear': s_eq_linear, 'tr_eq_model': s_eq_model}

def elim(A):
    M = [[F(x) for x in r] for r in A]
    out, r = ([], 0)
    for j in range(len(M[0])):
        c = [i for i in range(r, len(M)) if M[i][j]]
        if not c:
            continue
        i = min(c, key=lambda k: (abs(M[k][j]) != 1, abs(M[k][j]), k))
        M[r], M[i] = (M[i], M[r])
        M[r] = [x / M[r][j] for x in M[r]]
        for k in range(len(M)):
            if k != r and M[k][j]:
                f = M[k][j]
                M[k] = [x - f * y for x, y in zip(M[k], M[r])]
        out.append((j + 1, [list(x) for x in M]))
        r += 1
        if r == len(M):
            break
    return out

def elim_tex(A):
    prev, out = (mt(A), dm(mt(A)))
    for j, M in elim(A):
        if mt(M) != prev:
            out += dm(f'\\longrightarrow {mt(M)}\\quad (\\text{{第{j}列を掃き出す}})')
        prev = mt(M)
    return out

def bv(s, i=None):
    return f'\\boldsymbol{{{s}}}' + ('' if i is None else f'_{{{i}}}')

def bs(vs):
    return '\\left\\{ ' + ',\\ '.join((cv(v) for v in vs)) + ' \\right\\}'

def s_subspace(p):
    sets, dim = (p.meta['sets'], p.meta['dim'])
    lab = ['ア', 'イ', 'ウ', 'エ']
    v = lambda *t: '(' + ',\\ '.join(map(str, t)) + ')'
    out = ['部分空間であるための条件は，次の3つである．', '(i) 零ベクトル $(0,\\ 0,\\ 0)$ をふくむ．', '(ii) 2つの要素の和も，その集合に入る．', '(iii) 要素を何倍しても，その集合に入る．']

    def bad(t):
        if 'または' in t:
            a = int(t.split('x = ')[1].replace('y', '') or 1)
            return f'$(1,\\ -1,\\ 0)$ と $({a},\\ 1,\\ 0)$ はどちらも入るが，和 $({a + 1},\\ 0,\\ 0)$ は，どちらの式もみたさないので入らない．(ii) が成り立たない．'
        if t == 'xy = 0':
            return '$(1,\\ 0,\\ 0)$ と $(0,\\ 1,\\ 0)$ は入るが，和 $(1,\\ 1,\\ 0)$ は $xy = 1$ となって入らない．(ii) が成り立たない．'
        if 'geqq' in t:
            return '$(1,\\ 0,\\ 0)$ は入るが，$-1$ 倍した $(-1,\\ 0,\\ 0)$ は入らない．(iii) が成り立たない．'
        if t.startswith('x^{2} = y'):
            return '$(1,\\ 1,\\ 0)$ と $(1,\\ -1,\\ 0)$ は入るが，和 $(2,\\ 0,\\ 0)$ は $x^{2} = 4$，$y^{2} = 0$ となって入らない．(ii) が成り立たない．'
        if 'z^{2}' in t:
            return '$(1,\\ 0,\\ 1)$ と $(0,\\ 1,\\ 1)$ は入るが，和 $(1,\\ 1,\\ 2)$ は $x^{2} + y^{2} = 2$，$z^{2} = 4$ となって入らない．(ii) が成り立たない．'
        if 'y^{2}' in t:
            a = {'': 1, '-': -1}.get(t.split('x = ')[1].replace('y^{2}', '')) or int(t.split('x = ')[1].replace('y^{2}', ''))
            return f'${v(a, 1, 0)}$ は入るが，$2$ 倍した ${v(2 * a, 2, 0)}$ は，$y = 2$ のとき $x = {4 * a}$ でなければならないので入らない．(iii) が成り立たない．'
        return '$(0,\\ 0,\\ 0)$ を代入すると左辺が $0$ になり，式をみたさない．(i) が成り立たない．'
    for i, (t, ok) in enumerate(sets):
        if not ok:
            out.append(f'({lab[i]}) ' + bad(t))
    i = next((i for i, s in enumerate(sets) if s[1]))
    t = sets[i][0]
    out.append(f'({lab[i]}) ${t}$ は，定数項のない1次式である．(i)，(ii)，(iii) がすべて成り立つので，部分空間である．')
    if dim == 1:
        a, b = [int({'': 1, '-': -1}.get(z, z)) for z in (t.split(',\\ ')[0][4:-1], t.split(',\\ ')[1][4:-1])]
        out.append(f'$z = t$ とおくと' + dm(f'\\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}} = t{cv([a, b, 1])}') + 'と表され，1つのベクトルで生成されるので，次元は $1$ である．(図形としては，原点を通る直線である．)')
    elif ' = 0' in t:
        a, b = _plane(t)
        out.append(f'$x = s$，$y = t$ とおくと' + dm(f'\\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}} = s{cv([1, 0, -a])} + t{cv([0, 1, -b])}') + 'と表され，1次独立な2つのベクトルで生成されるので，次元は $2$ である．(図形としては，原点を通る平面である．)')
    else:
        a = int({'': 1, '-': -1}.get(t[4:-1], t[4:-1]))
        out.append(f'$y = s$，$z = t$ とおくと' + dm(f'\\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}} = s{cv([a, 1, 0])} + t{cv([0, 0, 1])}') + 'と表され，1次独立な2つのベクトルで生成されるので，次元は $2$ である．(図形としては，原点を通る平面である．)')
    return out

def _plane(t):
    import re
    g = re.fullmatch('(-?\\d*)x ([+-]) (\\d*)y \\+ z = 0', t)
    return (int({'': 1, '-': -1}.get(g[1], g[1])), int(g[3] or 1) * (1 if g[2] == '+' else -1))

NM = ['x', 'y', 'z', 'w', 'v']

def s_kernel(p):
    A, B = (p.meta['A'], p.meta['B'])
    n = len(A[0])
    E, piv = rref(A)
    free = [j for j in range(n) if j not in piv]
    ps = ['s', 't', 'u'][:len(B)]
    nm = NM[:n]
    W = '\\mathrm{Ker}\\, f' if 'Ker' in p.statement else 'W'
    intro = '$\\mathrm{Ker}\\, f$ は，$f(\\boldsymbol{x}) = A\\boldsymbol{x} = \\boldsymbol{0}$ となる $\\boldsymbol{x}$ の全体，つまり同次連立1次方程式の解の全体である．' if W != 'W' else ''
    eqs = [f'{plus([(c, x) for c, x in zip(r, nm)])} = 0' for r in E if any(r)]
    unk = '\\begin{pmatrix} ' + ' \\\\ '.join(nm) + ' \\end{pmatrix}'
    lets = '，'.join((f'${nm[j]} = {co(B[k][j], ps[k])}$' for k, j in enumerate(free)))
    vec = ' + '.join((ps[k] + cv(v) for k, v in enumerate(B)))
    return [intro + '係数行列に行の基本変形を行う．' + elim_tex(A), '最後の行列を式にもどすと' + ''.join((dm(e) for e in eqs)), f"各行のはじめの $1$ がない列の文字 {'，'.join((f'${nm[j]}$' for j in free))} は，自由に値を決められる．{lets} とおくと" + dm(f'{unk} = {vec}'), f'この {len(B)} つのベクトルは1次独立で，すべての解がその1次結合で表される．よって，基底は'.replace(' 1 つのベクトルは1次独立で', 'ベクトルは $\\boldsymbol{0}$ でなく').replace('この ', 'この').replace(' つの', 'つの') + dm(bs(B)) + f'で，次元は ${len(B)}$ である．(次元は $n - \\mathrm{{rank}}\\,A = {n} - {len(piv)}$ と一致する．基底のとり方は1通りではない．)']

def s_image(p):
    A, B = (p.meta['A'], p.meta['B'])
    n, m = (len(A[0]), len(A))
    E, piv = rref(A)
    a = lambda j: bv('a', j + 1)
    rel = [f'{a(j)} = {plus([(E[i][j], a(q)) for i, q in enumerate(piv)])}' for j in range(n) if j not in piv]
    ip = '，'.join((f'${a(q)}$' for q in piv))
    return [f'$A$ の列ベクトルを順に ${a(0)},\\ \\cdots,\\ {a(n - 1)}$ とする．' + dm(f'f(\\boldsymbol{{x}}) = A\\boldsymbol{{x}} = ' + ' + '.join((f'{NM[j]}{a(j)}' for j in range(n)))) + 'なので，$\\mathrm{Im}\\, f$ は，$A$ の列ベクトルの1次結合の全体である．', '列ベクトルの中から1次独立なものを選ぶために，$A$ に行の基本変形を行う．' + elim_tex(A), f"行の基本変形をしても，列ベクトルの間の1次関係は変わらない．最後の行列では，各行のはじめの $1$ がある列(第{'，'.join((str(q + 1) for q in piv))}列)が1次独立で，ほかの列はその1次結合で表される．もとの列ベクトルでも同じ関係が成り立つので" + ''.join((dm(x) for x in rel)), f'よって，$\\mathrm{{Im}}\\, f$ は {ip} で生成される．この{len(piv)}つは1次独立なので，基底は' + dm(bs(B)) + f'で，次元は ${len(piv)}$ である．($\\mathrm{{rank}}\\,A$ と一致する．基底のとり方は1通りではない．基底には，変形したあとの行列の列ではなく，もとの $A$ の列をとることに注意する．)' + ('' if len(piv) < m else f'次元が ${m}$ なので，$\\mathrm{{Im}}\\, f$ は $\\mathbb{{R}}^{{{m}}}$ 全体である．')]

def s_linrel(p):
    A, E, piv = (p.meta['A'], p.meta['E'], p.meta['piv'])
    n = len(A[0])
    a = vec_names(n)
    rel = [f'{a[j]} = {plus([(E[i][j], a[q]) for i, q in enumerate(piv)])}' for j in range(n) if j not in piv]
    return ['ベクトルを列に並べた行列に，行の基本変形を行う．' + elim_tex(A), f"行の基本変形をしても，列ベクトルの間の1次関係は変わらない．最後の行列で，各行のはじめの $1$ がある列は，第{'，'.join((str(q + 1) for q in piv))}列である．よって，{'，'.join((f'${a[q]}$' for q in piv))} は1次独立である．", 'ほかの列は，成分がそのまま1次結合の係数になっている．もとのベクトルでも同じ関係が成り立つので' + ''.join((dm(x) for x in rel)), '(検算) もとのベクトルの成分を代入して確かめておくとよい．']

def s_span(p):
    import re
    n, m = (p.meta['n'], p.meta['m'])
    v = re.search('次元を \\$(\\w)\\$', p.statement)[1]
    s = (n - 1) * m
    T = plus([(1, v), (s, '')])
    U = plus([(1, v), (-m, '')])
    M = lambda f: f'\\begin{{vmatrix}} ' + ' \\\\ '.join((' & '.join((str(f(i, j)) for j in range(n))) for i in range(n))) + ' \\end{vmatrix}'
    names = vec_names(n)
    fc = lambda x: x if len(x) == 1 else f'({x})'
    return ['行列式は' + dm(f'|A| = {M(lambda i, j: v if i == j else m)}') + f'どの列も，成分の和は ${T}$ である．第2行から第{n}行までを第1行に加えると，第1行の成分がすべて ${T}$ になるので，くくり出すと' + dm(f'|A| = {fc(T)}{M(lambda i, j: 1 if i == 0 else v if i == j else m)}'), f'第1行の ${m}$ 倍を，ほかの行からひくと' + dm(f'|A| = {fc(T)}{M(lambda i, j: 1 if i == 0 else U if i == j else 0)}') + dm(f'= {fc(T)}{fc(U)}^{{{n - 1}}}'), f'(i) ${v} \\neq {m}$ かつ ${v} \\neq {-s}$ のとき，$|A| \\neq 0$ なので，{n}つのベクトルは1次独立である．よって，次元は ${n}$ である．', f"(ii) ${v} = {-s}$ のとき，各成分の和が $0$ なので ${' + '.join(names)} = \\boldsymbol{{0}}$ となり，1次独立でない．最後の1つを除いた{n - 1}つは1次独立なので，次元は ${n - 1}$ である．", f'(iii) ${v} = {m}$ のとき，すべてのベクトルが同じで $\\boldsymbol{{0}}$ でないので，次元は $1$ である．']

def ints(M):
    return [[int(x) if F(x).denominator == 1 else F(x) for x in r] for r in M]

def s_repmat(p):
    q = p.meta
    A, V, W, f = (q['A'], ints(q['V']), ints(q['W']), q['F'])
    n, m = (len(V), len(W))
    Wi = ints(inv(W))
    AV = ints(mmul(A, V))
    nm = lambda c, k: ',\\ '.join((f'\\boldsymbol{{{c}}}_{{{i + 1}}}' for i in range(k)))
    return [f"はじめの基底を順に ${nm('v', n)}$，あとの基底を順に ${nm('w', m)}$ とする．表現行列 $F$ は，$f(\\boldsymbol{{v}}_{{j}})$ を ${nm('w', m)}$ の1次結合で表したときの係数を，第 $j$ 列に並べた行列である．", f'基底のベクトルを列に並べた行列を' + dm(f'V = {mt(V)},\\qquad W = {mt(W)}') + 'とおく．$f(\\boldsymbol{v}_{j}) = A\\boldsymbol{v}_{j}$ なので，上の定義は' + dm('AV = WF') + 'と表される．左から $W^{-1}$ をかけると' + dm('F = W^{-1}AV'), 'まず，$f(\\boldsymbol{v}_{1}),\\ \\cdots$ を並べた行列を計算する．' + dm(f'AV = {mt(A)}{mt(V)} = {mt(AV)}'), '$W$ の逆行列は' + dm(f'W^{{-1}} = {mt(Wi)}') + 'なので' + dm(f'F = {mt(Wi)}{mt(AV)} = {mt(f)}'), f"(検算) 第1列は，$f(\\boldsymbol{{v}}_{{1}}) = {plus([(f[i][0], bv('w', i + 1)) for i in range(m)])}$ を表す．".replace('{w}}_{', '{w}_{') if any((f[i][0] for i in range(m))) else '(検算) 第1列は，$f(\\boldsymbol{v}_{1}) = \\boldsymbol{0}$ を表す．']

def s_repmat_poly(p):
    q = p.meta
    k, a, b, d, M = (q['kind'], q['a'], q['b'], q['deg'], q['M'])
    n = d + 1
    B = ['1', 'x'] + [f'x^{{{i}}}' for i in range(2, n)]
    der = ['0', '1'] + [co(i, pw('x', i - 1)) for i in range(2, n)]
    lines = []
    X = plus([(1, 'x'), (a, '')])
    Y = plus([(b, 'x'), (a, '')])
    for i in range(n):
        r = ptex([M[j][i] for j in range(n)])
        if k == 'shift':
            mid = '' if i == 0 else f"({X}){('' if i == 1 else f'^{{{i}}}')}"
        elif k == 'lin':
            mid = '' if i == 0 else f"({Y}){('' if i == 1 else f'^{{{i}}}')}"
        elif k == 'xder':
            mid = f"({X}) \\cdot {der[i]} {('+' if b > 0 else '-')} {(co(abs(b), B[i]) if i else abs(b))}"
        else:
            mid = f"{der[i]} {('+' if a > 0 else '-')} {(co(abs(a), B[i]) if i else abs(a))}"
        lines.append(dm(f'f({B[i]}) = ' + (f'{mid} = ' if mid and mid.strip('()') != r else '') + r))
    e = lambda i: f"$f({B[i]})$ の係数を，$1,\\ x,\\ x^{{2}}{(',' + chr(92) + ' x^{3}' if n == 4 else '')}$ の順に縦に並べると" + dm(cv([M[j][i] for j in range(n)]))
    return ['表現行列の第 $j$ 列は，$j$ 番目の基底の像を，基底の1次結合で表したときの係数である．まず，基底のそれぞれの像を計算する．' + ''.join(lines), '例えば，' + e(n - 1) + 'となり，これが表現行列の最後の列である．', 'ほかの列も同じように並べると，表現行列は' + dm(mt(M)), '(注意) 係数を横に並べると，転置した行列になってしまう．']

def s_repmat_mat(p):
    q = p.meta
    A, k, M, kd = (q['A'], q['kind'], q['M'], q['kd'])
    Es = [[[1, 0], [0, 0]], [[0, 1], [0, 0]], [[0, 0], [1, 0]], [[0, 0], [0, 1]]]
    out = []
    for j, E in enumerate(Es):
        AE, EA = (mmul(A, E), mmul(E, A))
        R = [[M[0][j], M[1][j]], [M[2][j], M[3][j]]]
        com = plus([(M[i][j], f'E_{{{i + 1}}}') for i in range(4)])
        out.append(dm(f'f(E_{{{j + 1}}}) = ' + (f'AE_{{{j + 1}}} - E_{{{j + 1}}}A = {mt(ints(AE))} - {mt(ints(EA))} = ' if k == 'comm' else f'AE_{{{j + 1}}} = ') + f'{mt(R)}') + dm(f'= {com}' if com != '0' else '= O'))
    E, piv = rref(M)
    r = len(piv)
    return ['基底のそれぞれの像を計算して，$E_{1}$，$E_{2}$，$E_{3}$，$E_{4}$ の1次結合で表す．' + ''.join(out), '係数を縦に並べたものが，表現行列の各列である．' + dm(f'F = {mt(M)}'), '核の次元を求めるために，$F$ に行の基本変形を行う．' + elim_tex(M), f'$\\mathrm{{rank}}\\,F = {r}$ なので' + dm(f'\\dim \\mathrm{{Ker}}\\, f = 4 - {r} = {kd}')] + (['(参考) $\\mathrm{Ker}\\, f$ は，$AX = XA$ となる行列 $X$ の全体で，$E$ と $A$ で生成される．'] if k == 'comm' and kd == 2 else [])

def s_basis_rep(p):
    A, P, B = (ints(p.meta['A']), ints(p.meta['P']), ints(p.meta['B']))
    Pi = ints(inv(P))
    a, b = (vec_names(3), vec_names(3, 'b'))
    row = lambda t: f"\\left({(chr(92) + ' ' + chr(92) + ' ').join(t)}\\right)"
    AP = ints(mmul(A, P))
    return [f'(1) 表現行列は，$f({a[0]})$，$f({a[1]})$，$f({a[2]})$ を基底の1次結合で表したときの係数を，縦に並べたものである．' + dm(f"{row([f'f({x})' for x in a])} = {row(a)}A") + '問題の式の係数を，それぞれ列に並べると' + dm(f'A = {mt(A)}'), '(2) 新しい基底も，係数を縦に並べて表すと' + dm(f'{row(b)} = {row(a)}P,\\qquad P = {mt(P)}') + 'となる．この $P$ を，基底の取りかえ行列という．', '$f$ は線形写像なので' + dm(f"{row([f'f({x})' for x in b])} = {row([f'f({x})' for x in a])}P = {row(a)}AP") + f'また，${row(a)} = {row(b)}P^{{-1}}$ なので' + dm(f"{row([f'f({x})' for x in b])} = {row(b)}P^{{-1}}AP"), 'よって，$B = P^{-1}AP$ である．' + dm(f'P^{{-1}} = {mt(Pi)}') + dm(f'AP = {mt(A)}{mt(P)} = {mt(AP)}') + dm(f'B = {mt(Pi)}{mt(AP)} = {mt(B)}')]

def s_change(p):
    A, P, D = (ints(p.meta['A']), ints(p.meta['P']), ints(p.meta['D']))
    Pi = ints(inv(P))
    AP = ints(mmul(A, P))
    b = [bv('p', i) for i in (1, 2, 3)]
    f1 = plus([(D[i][0], b[i]) for i in range(3)])
    return [f'行列を $A$，基底を順に ${b[0]}$，${b[1]}$，${b[2]}$ とし，基底を列に並べた行列を $P$ とする．' + dm(f'P = {mt(P)}') + f'表現行列 $B$ は，$f({b[0]})$，$f({b[1]})$，$f({b[2]})$ を基底の1次結合で表したときの係数を，縦に並べた行列なので' + dm('AP = PB') + '左から $P^{-1}$ をかけると' + dm('B = P^{-1}AP'), '$P$ の逆行列は' + dm(f'P^{{-1}} = {mt(Pi)}'), 'まず $AP$ を計算すると' + dm(f'AP = {mt(A)}{mt(P)} = {mt(AP)}'), 'よって' + dm(f'B = {mt(Pi)}{mt(AP)} = {mt(D)}'), f"(検算) 第1列は，$f({b[0]}) = {(f1 if f1 != '0' else chr(92) + 'boldsymbol{0}')}$ を表す．$AP$ の第1列と比べて確かめられる．"]

def chpoly(A):
    A = ints(A)
    t = A[0][0] + A[1][1] + A[2][2]
    m = sum((A[i][i] * A[j][j] - A[i][j] * A[j][i] for i, j in ((0, 1), (0, 2), (1, 2))))
    return add(f'-{L}^{{3}}', co(t, L + '^{2}'), co(-m, L), co(int(det(A)), ''))

def sh(A, l):
    return [[A[i][j] - (l if i == j else 0) for j in range(len(A))] for i in range(len(A))]

def amE(l):
    return f"A {('-' if l > 0 else '+')} {('' if abs(l) == 1 else abs(l))}E"

def s_eigspace(p):
    q = p.meta
    A, l, m, dg = (q['A'], q['lam'], q['mu'], q['diag'])
    R, piv = rref(sh(A, l))
    r = len(piv)
    B = null_basis(sh(A, l))
    B2 = null_basis(sh(A, m))
    s = [f'固有方程式は' + dm(f'|A - {L} E| = {chpoly(A)} = 0') + dm(f'{fac(l)}^{{2}}{fac(m)} = 0') + f'なので，固有値は ${l}$(2重解)と ${m}$ である．', f'固有値 ${l}$ の固有空間 $W({l})$ は，$({amE(l)})\\boldsymbol{{x}} = \\boldsymbol{{0}}$ の解の全体である．行の基本変形を行うと' + elim_tex(sh(A, l)), f'階数は ${r}$ なので' + dm(f'\\dim W({l}) = 3 - {r} = {3 - r}') + f"固有ベクトルとして {'，'.join(('$' + cv(v) + '$' for v in B))} がとれる．", f'固有値 ${m}$ は重解でないので，$\\dim W({m}) = 1$ である．固有ベクトルとして ${cv(B2[0])}$ がとれる．']
    s.append(f'固有空間の次元の和は $2 + 1 = 3$ で，1次独立な固有ベクトルが3つとれる．よって，$A$ は対角化可能である．' if dg else f'固有空間の次元の和は $1 + 1 = 2$ で，1次独立な固有ベクトルは2つしかとれない．対角化するには3つ必要なので，$A$ は対角化不可能である．')
    return s

def s_diag_cond(p):
    import re
    q = p.meta
    A0, A1, l, m, a0 = (ints(q['A0']), ints(q['A1']), q['lam'], q['mu'], q['a0'])
    v = re.match('\\$(\\w)\\$', p.statement)[1]
    X = [[plus([(A1[i][j], v), (A0[i][j] - (l if i == j else 0), '')]) for j in range(3)] for i in range(3)]
    Mx = '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join(r) for r in X)) + ' \\end{pmatrix}'
    N = [[A0[i][j] + a0 * A1[i][j] - (l if i == j else 0) for j in range(3)] for i in range(3)]
    from itertools import combinations
    best = None
    for rs in combinations(range(3), 2):
        for cs in combinations(range(3), 2):
            f = lambda t: (A1[rs[0]][cs[0]] * t + A0[rs[0]][cs[0]] - (l if rs[0] == cs[0] else 0)) * (A1[rs[1]][cs[1]] * t + A0[rs[1]][cs[1]] - (l if rs[1] == cs[1] else 0)) - (A1[rs[0]][cs[1]] * t + A0[rs[0]][cs[1]] - (l if rs[0] == cs[1] else 0)) * (A1[rs[1]][cs[0]] * t + A0[rs[1]][cs[0]] - (l if rs[1] == cs[0] else 0))
            k = f(a0 + 1)
            if k and f(a0 + 2) == 2 * k and (f(a0 - 1) == -k) and (best is None or abs(k) < abs(best[2])):
                best = (rs, cs, k)
    rs, cs, k = best
    mn = '\\begin{vmatrix} ' + ' \\\\ '.join((' & '.join((X[i][j] for j in cs)) for i in rs)) + ' \\end{vmatrix}'
    fv = v if a0 == 0 else f"({v} {('-' if a0 > 0 else '+')} {abs(a0)})"
    return [f'固有方程式を計算すると，${v}$ をふくむ項は打ち消しあって' + dm(f'|A - {L} E| = {chpoly([[A0[i][j] for j in range(3)] for i in range(3)])} = 0') + dm(f'{fac(l)}^{{2}}{fac(m)} = 0') + f'となる．固有値は，${v}$ の値によらず ${l}$(2重解)と ${m}$ である．', f'対角化可能であるためには，1次独立な固有ベクトルが3つ必要である．固有値 ${m}$ からは1つとれるので，2重解の固有値 ${l}$ から2つとれればよい．その条件は' + dm(f'\\dim W({l}) = 3 - \\mathrm{{rank}}\\,({amE(l)}) = 2') + f'つまり，$\\mathrm{{rank}}\\,({amE(l)}) = 1$ である．', '行列は' + dm(f'{amE(l)} = {Mx}') + f'階数が $1$ のとき，2次の小行列式はすべて $0$ になる．第{rs[0] + 1}行・第{rs[1] + 1}行と第{cs[0] + 1}列・第{cs[1] + 1}列を取り出すと' + dm(f'{mn} = {co(k, fv)} = 0') + f'なので，${v} = {a0}$ でなければならない．', f'逆に，${v} = {a0}$ のとき' + dm(f'{amE(l)} = {mt(N)}') + f'となり，どの行も1つの行の定数倍なので，階数は $1$ である．よって，対角化可能となるのは ${v} = {a0}$ のときである．']

def s_eig_func(p):
    q = p.meta
    ls, c, k, kd = (q['ls'], q['c'], q['k'], q['kind'])
    ls = [int(x) for x in ls]
    kE = f"{('+' if k > 0 else '-')} {('' if abs(k) == 1 else abs(k))}E"
    if kd == 'poly':
        g = plus([(1, 'A^{2}'), (-c, 'A')])
        G = plus([(1, L + '^{2}'), (-c, L)])
        val = lambda t: (f"{pn(t)}^{{2}} {('-' if c > 0 else '+')} {('' if abs(c) == 1 else str(abs(c)) + ' ' + chr(92) + 'cdot ')}{pn(t)}", F(t * t - c * t))
    else:
        g = plus([(1, 'A^{-1}'), (c, 'E')])
        G = f"\\dfrac{{1}}{{{L}}} {('+' if c > 0 else '-')} {abs(c)}"
        val = lambda t: (f"{dfr(F(1, t))} {('+' if c > 0 else '-')} {abs(c)}", F(1, t) + c)
    pre = '固有ベクトルを $\\boldsymbol{x}$ とすると $A\\boldsymbol{x} = ' + L + ' \\boldsymbol{x}$ である．' + ('もう一度 $A$ をかけると $A^{2}\\boldsymbol{x} = ' + L + '^{2}\\boldsymbol{x}$ なので' if kd == 'poly' else '両辺に $A^{-1}$ をかけて整理すると $A^{-1}\\boldsymbol{x} = \\dfrac{1}{' + L + '}\\boldsymbol{x}$ なので')
    es = [t + k for t in ls]
    d = math.prod(es)
    return ['(1) ' + pre + dm(f'({g})\\boldsymbol{{x}} = \\left({G}\\right)\\boldsymbol{{x}}') + f'つまり，${g}$ の固有値は ${G}$ である．' + ''.join((dm(f'{L} = {t}:\\quad {val(t)[0]} = {dfr(val(t)[1])}') for t in ls)), f"(2) 同じように，$A {kE}$ の固有値は ${L} {('+' if k > 0 else '-')} {abs(k)}$ なので，${_efmt(es)}$ である．行列式は，固有値の積に等しいので" + dm(f"|A {kE}| = {(' ' + chr(92) + 'cdot ').join((pn(x) for x in es))} = {d}"), f'(3) $A^{{2}}$ の固有値は ${L}^{{2}}$ なので，${_efmt([t * t for t in ls])}$ である．トレース(対角成分の和)は，固有値の和に等しいので' + dm(f"\\mathrm{{tr}}(A^{{2}}) = {' + '.join((str(t * t) for t in ls))} = {sum((t * t for t in ls))}")]

def s_eig_n(p):
    a, b = (p.meta['a'], p.meta['b'])
    d = a - b
    A = p.exam_answer
    l2 = plus([(b, 'n'), (d, '')])
    J = plus([(d, 'E'), (b, 'J')])
    return [f'成分がすべて $1$ の $n$ 次正方行列を $J$ とすると' + dm(f'A = {J}') + f"と表される(対角成分は ${d} {('+' if b > 0 else '-')} {abs(b)} = {a}$，それ以外の成分は ${b}$ になる)．".replace(f'${d} +', f'${d} +'), '$J$ の固有値を求める．$x_{1} + x_{2} + \\cdots + x_{n} = 0$ をみたすベクトル $\\boldsymbol{x}$ は' + dm('J\\boldsymbol{x} = \\boldsymbol{0}') + 'をみたすので，固有値 $0$ の固有ベクトルである．このようなベクトルは，1次独立なものが $n - 1$ 個とれるので，固有値 $0$ は $n - 1$ 重解である．', 'また，成分がすべて $1$ のベクトル $\\boldsymbol{u}$ は，どの成分の和も $n$ になるので' + dm('J\\boldsymbol{u} = n\\boldsymbol{u}') + 'をみたし，固有値 $n$ の固有ベクトルである．', f"$J$ の固有値を $\\mu$ とすると，$A = {J}$ の固有値は ${plus([(d, ''), (b, chr(92) + 'mu')])}$ である．" + dm(f'\\mu = 0:\\quad {L} = {d}\\quad (n - 1\\ \\text{{重解}})') + dm(f'\\mu = n:\\quad {L} = {l2}'), '行列式は，固有値の積に等しいので' + dm('|A| = ' + A.split('|A| = ')[1])]

def nv(v):
    n2 = sum((x * x for x in v))
    r = rq(n2)
    return cv(v) if r == '1' else f'\\dfrac{{1}}{{{r}}}{cv(v)}'

def s_gram(p):
    a, u = ([ints([v])[0] for v in p.meta['a']], [ints([v])[0] for v in p.meta['u']])
    dot = lambda x, y: sum((s * t for s, t in zip(x, y)))
    A, B = ([bv('a', i + 1) for i in range(len(a))], [bv('b', i + 1) for i in range(len(a))])
    ip = lambda x, y: ' + '.join((f'{pn(s)} \\cdot {pn(t)}' for s, t in zip(x, y)))
    n1 = dot(u[0], u[0])
    out = [f'(i) ${A[0]}$ を，大きさでわって単位ベクトルにする．' + dm(f"|{A[0]}| = \\sqrt{{{' + '.join((pn(x) + '^{2}' for x in a[0]))}}} = {rq(n1)}") + dm(f'{B[0]} = {nv(u[0])}')]
    d = dot(a[1], u[0])

    def sub(k, v):
        return '' if k == 0 else f" {('-' if k > 0 else '+')} {('' if abs(k) == 1 else dfr(abs(k)))}{v}"
    w = [x - F(d, n1) * y for x, y in zip(a[1], u[0])]
    n2 = dot(u[1], u[1])
    out.append(f'(ii) ${A[1]}$ から，${B[0]}$ の向きの成分をひくと，${B[0]}$ に垂直なベクトルになる．ひく成分は，${A[0]}$ を使って計算すると' + dm(f'({A[1]},\\ {B[0]}){B[0]} = \\dfrac{{({A[1]},\\ {A[0]})}}{{|{A[0]}|^{{2}}}}{A[0]}') + f'$({A[1]},\\ {A[0]}) = {ip(a[1], a[0])} = {d}$ なので' + dm(f'{A[1]}{sub(F(d, n1), A[0])} = {cv(a[1])}{sub(F(d, n1), cv(a[0]))} = {cv(w)}') + '大きさでわって' + dm(f'{B[1]} = {nv(u[1])}'))
    if len(a) == 3:
        d1, d2 = (dot(a[2], u[0]), dot(a[2], u[1]))
        k1, k2 = (F(d1, n1), F(d2, n2))
        w = [x - k1 * y - k2 * z for x, y, z in zip(a[2], u[0], u[1])]
        c2 = cv(u[1])
        out.append(f'(iii) ${A[2]}$ から，${B[0]}$ の向きの成分と ${B[1]}$ の向きの成分をひく．同じように，それぞれの向きのベクトル ${cv(u[0])}$，${c2}$ を使って計算する．内積は，それぞれ ${d1}$，${d2}$ で，大きさの2乗は ${n1}$，${n2}$ である．内積を大きさの2乗でわった数をベクトルにかけてひくと' + dm(f"{cv(a[2])}{sub(k1, cv(u[0]))}{sub(k2, c2)}{(' = ' + cv(w) if k1 or k2 else '')}") + '大きさでわって' + dm(f'{B[2]} = {nv(u[2])}'))
    out.append('(検算) どの2つの内積も $0$ で，それぞれの大きさは $1$ である．')
    return out

def s_poly_gs(p):
    lo, hi = (p.meta['lo'], p.meta['hi'])
    from .tr_linalg import padd, pmul

    def ip(f, g):
        r = pmul(f, g)
        return sum((F(c) * (F(hi) ** (k + 1) - F(lo) ** (k + 1)) / (k + 1) for k, c in enumerate(r)))
    one, x, x2 = ([F(1)], [F(0), F(1)], [F(0), F(0), F(1)])
    a0, a1, a2 = (ip(one, one), ip(x, one), ip(x2, one))
    q1 = padd(x, [-a1 / a0])
    n1 = ip(q1, q1)
    b1 = ip(x2, q1)
    q2 = padd(x2, [-a2 / a0], [-b1 / n1 * c for c in q1])
    n2 = ip(q2, q2)
    J = lambda f: f'\\int_{{{lo}}}^{{{hi}}} {f}\\,dx'
    P = lambda f: ptex(f).replace('frac', 'dfrac')
    par = lambda f: f'\\left({P(f)}\\right)' if len([c for c in f if c]) > 1 else P(f)
    es = [t.split(' = ')[1].replace('frac', 'dfrac') for t in p.exam_answer.split(',\\ e')]
    s1 = '(ii) $x$ から，$1$ の向きの成分 $\\dfrac{(x,\\ 1)}{(1,\\ 1)} \\cdot 1$ をひく．' + dm(f"(x,\\ 1) = {J('x')} = {dfr(a1)}") + 'なので' + dm(f"q_{{1}} = x - {(dfr(a1 / a0) if a1 >= 0 else f'({dfr(a1 / a0)})')} " if a1 else 'q_{1} = x') + dm(f"(q_{{1}},\\ q_{{1}}) = {J(par(q1) + '^{2}')} = {dfr(n1)}") + '大きさでわると' + dm(f'e_{{1}} = {es[1]}')
    s2 = '(iii) $x^{2}$ から，$1$ の向きの成分と $q_{1}$ の向きの成分をひく．' + dm(f"(x^{{2}},\\ 1) = {J('x^{2}')} = {dfr(a2)}") + dm(f"(x^{{2}},\\ q_{{1}}) = {J('x^{2}' + par(q1) if a1 else 'x^{3}')} = {dfr(b1)}") + 'なので' + dm(f'q_{{2}} = x^{{2}} - {dfr(a2 / a0)} - {co(b1 / n1, par(q1))}' if b1 else f'q_{{2}} = x^{{2}} - {dfr(a2 / a0)}') + (dm(f'= {P(q2)}') if b1 else '') + dm(f"(q_{{2}},\\ q_{{2}}) = {J(par(q2) + '^{2}')} = {dfr(n2)}") + '大きさでわると' + dm(f'e_{{2}} = {es[2]}')
    return ['数ベクトルのときと同じ手順で，内積だけを積分で計算する．関数 $f$ の大きさは $\\sqrt{(f,\\ f)}$ である．', '(i) はじめの $1$ の大きさを $1$ にする．' + dm(f"(1,\\ 1) = {J('')} = {dfr(a0)}".replace('} \\,dx', '} dx')) + 'なので' + dm(f'e_{{0}} = \\dfrac{{1}}{{\\sqrt{{{dfr(a0)}}}}}' + (f' = {es[0]}' if es[0] != f'\\dfrac{{1}}{{\\sqrt{{{dfr(a0)}}}}}' else '')), s1, s2]

def s_qform_max(p):
    a, b, c = p.meta['abc']
    t, D = (a + c, a * c - b * b)
    s = math.isqrt(t * t - 4 * D)
    l1, l2 = ((t - s) // 2, (t + s) // 2)
    v = lambda l: [x // math.gcd(b, l - a) for x in (b, l - a)]
    M = [[a, b], [b, c]]
    vs = [v(l1), v(l2)]
    u = lambda w: f'\\pm {nv(w)}'
    xy = '\\begin{pmatrix} x \\\\ y \\end{pmatrix}'
    s_ = eig2_sol(M, (l1, l2), vs)
    s_[0] = s_[0].replace('係数行列を', '$x^{2}$，$y^{2}$ の係数を対角成分に，$xy$ の係数の半分を残りの成分に並べた対称行列を').replace('とする．', 'とすると' + dm(f'Q = \\begin{{pmatrix}} x & y \\end{{pmatrix}}{mt(M)}{xy}') + 'である．', 1)
    return s_ + ['対称行列なので，2つの固有ベクトルは垂直である．それぞれを大きさでわって並べた直交行列を $T$ とし，' + dm(f'{xy} = T\\begin{{pmatrix}} X \\\\ Y \\end{{pmatrix}}') + 'とおくと' + dm(f"Q = {plus([(l1, 'X^{2}'), (l2, 'Y^{2}')])}") + 'となる．直交行列をかけても大きさは変わらないので，$X^{2} + Y^{2} = x^{2} + y^{2} = 1$ である．', f'$X^{{2}} = 1 - Y^{{2}}$ を代入すると' + dm(f"Q = {plus([(l1, ''), (l2 - l1, 'Y^{2}')])}") + f'$0 \\leqq Y^{{2}} \\leqq 1$ なので，$Y^{{2}} = 1$ のとき最大値 ${l2}$，$Y^{{2}} = 0$ のとき最小値 ${l1}$ をとる．(固有値の大きいほうが最大値，小さいほうが最小値になる．)', f'最大値をとるのは ${xy} = {u(vs[1])}$，最小値をとるのは ${xy} = {u(vs[0])}$ のときである．']

def s_conic(p):
    q = p.meta
    g, (l1, l2), (a, c), k = (q['ang'], q['l'], q['abc'], q['k'])
    a, c = (int(a), int(c))
    h = F(l1 - l2, 2) if g == 45 else F(l1 - l2, 4)
    r3 = '' if g == 45 else '\\sqrt{3}'
    off = co(h, r3) if r3 else dfr(h)
    C, S = {45: ('\\dfrac{1}{\\sqrt{2}}', '\\dfrac{1}{\\sqrt{2}}'), 30: ('\\dfrac{\\sqrt{3}}{2}', '\\dfrac{1}{2}'), 60: ('\\dfrac{1}{2}', '\\dfrac{\\sqrt{3}}{2}')}[g]
    M = f'\\begin{{pmatrix}} {a} & {off} \\\\ {off} & {c} \\end{{pmatrix}}'
    t, D = (l1 + l2, l1 * l2)
    v = {45: '\\begin{pmatrix} 1 \\\\ 1 \\end{pmatrix}', 30: '\\begin{pmatrix} \\sqrt{3} \\\\ 1 \\end{pmatrix}', 60: '\\begin{pmatrix} 1 \\\\ \\sqrt{3} \\end{pmatrix}'}[g]
    std = p.exam_answer.split('\\ (\\text')[0].replace('frac', 'dfrac')
    b2 = h * h * (3 if r3 else 1)
    return ['左辺の2次式を，対称行列を使って表す．$x^{2}$，$y^{2}$ の係数を対角成分に，$xy$ の係数の半分を残りの成分に並べると' + dm(f'A = {M}'), '固有方程式は' + dm(f'({a} - {L})({c} - {L}) - {dfr(b2)} = 0') + dm(f"{add(L + '^{2}', co(-t, L), co(D, ''))} = 0") + dm(f'{fac(min(l1, l2))}{fac(max(l1, l2))} = 0') + f'なので，固有値は ${min(l1, l2)}$，${max(l1, l2)}$ である．', f'固有値 ${l1}$ の固有ベクトルは，$({a} - {l1})x + {pn(h)}{r3}y = 0$ より ${v}$ である．この向きは，$x$ 軸の正の向きから ${g}^{{\\circ}}$ 回転した向きである．固有値 ${l2}$ の固有ベクトルは，これに垂直な向きである．'.replace('+ 1' + ('\\sqrt' if r3 else 'y'), '+ ' + ('\\sqrt' if r3 else 'y')), f'そこで，座標軸を ${g}^{{\\circ}}$ 回転した新しい座標 $(X,\\ Y)$ を使う．' + dm(f'\\begin{{pmatrix}} x \\\\ y \\end{{pmatrix}} = \\begin{{pmatrix}} {C} & -{S} \\\\ {S} & {C} \\end{{pmatrix}}\\begin{{pmatrix}} X \\\\ Y \\end{{pmatrix}}') + 'これを代入すると，$XY$ の項が消えて，$X^{2}$，$Y^{2}$ の係数は固有値になる．' + dm(f"{plus([(l1, 'X^{2}'), (l2, 'Y^{2}')])} = {k}"), f'両辺を ${k}$ でわると' + dm(std), f'これは楕円を表す．もとの曲線は，この楕円を原点のまわりに ${g}^{{\\circ}}$ 回転したものである．']

SOL |= {'tr_subspace': s_subspace, 'tr_kernel': s_kernel, 'tr_image': s_image, 'tr_linrel': s_linrel, 'tr_span_param': s_span, 'tr_repmat': s_repmat, 'tr_repmat_poly': s_repmat_poly, 'tr_repmat_mat': s_repmat_mat, 'tr_basis_rep': s_basis_rep, 'tr_change_basis': s_change, 'tr_eigspace': s_eigspace, 'tr_diag_cond': s_diag_cond, 'tr_eig_func': s_eig_func, 'tr_eig_n': s_eig_n, 'tr_gram': s_gram, 'tr_poly_gs': s_poly_gs, 'tr_qform_max': s_qform_max, 'tr_conic': s_conic}

def with_sol(types):

    def wrap(t):
        f = SOL.get(t.key)
        if f is None:
            return t

        @functools.wraps(t.gen)
        def gen(rng):
            p = t.gen(rng)
            p.solution = f(p)
            return p
        return dataclasses.replace(t, gen=gen)
    return [wrap(t) for t in types]
