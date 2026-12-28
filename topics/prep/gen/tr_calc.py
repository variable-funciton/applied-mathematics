# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math
import re

from .dc_diff import plus
from .ex_core import ProblemType, Retry
from .ia_ch1 import nz
from .ia_poly import ftex
from .la_book import mk
from .radicals import sqrt_rad, tx


def apow(a, e):
    if a == 1:
        return ''
    if a < 0:
        return f'({a})^{{{e}}}'
    return f'{a}^{{{e}}}'

def epow(k):
    k = F(k)
    if k == 0:
        return '1'
    if k == 1:
        return 'e'
    if k.denominator == 1:
        return f'e^{{{k}}}'
    return f"e^{{{('-' if k < 0 else '')}\\frac{{{abs(k.numerator)}}}{{{k.denominator}}}}}"

def pi_times(s):
    t = tx(s)
    neg = t.startswith('-')
    t = t.lstrip('-')
    if t == '1':
        out = '\\pi'
    elif t.startswith('\\frac{1}{'):
        out = '\\frac{\\pi}{' + t[len('\\frac{1}{'):]
    elif t.startswith('\\frac{'):
        m = re.match('\\\\frac\\{(.*)\\}\\{(\\d+)\\}$', t)
        out = f'\\frac{{{m.group(1)}\\pi}}{{{m.group(2)}}}'
    else:
        out = t + '\\pi'
    return ('-' if neg else '') + out

def combo(d):
    order = ['e', '\\pi', '\\log 2', 'e^{-1}', '']
    return plus([(d.get(b, 0), b) for b in order])

def frac_tex(q):
    return ftex(F(q))

def g_leibniz(rng):
    a = rng.choice([1, 2, 3, -1, -2])
    kind = rng.choice(['xe', 'x2e', 'x2e0', 'xsin'])
    ea = 'x' if a == 1 else '-x' if a == -1 else f'{a}x'
    if kind == 'xe':
        f = f'xe^{{{ea}}}'
        ans = f"{apow(a, 'n - 1')}({plus([(a, 'x'), (1, 'n')])})e^{{{ea}}}"
        wr = [f"{apow(a, 'n')}({plus([(a, 'x'), (1, 'n')])})e^{{{ea}}}", f"{apow(a, 'n - 1')}({plus([(a, 'x'), (1, '')])})e^{{{ea}}}", f"{apow(a, 'n - 1')}({plus([(a, 'x'), (-1, 'n')])})e^{{{ea}}}"]
        sol = [f"$(x)' = 1,\\ (x)'' = 0$，$(e^{{{ea}}})^{{(k)}} = {apow(a, 'k')}e^{{{ea}}}$．", f"ライプニッツの公式より $f^{{(n)}}(x) = x \\cdot {apow(a, 'n')}e^{{{ea}}} + {{}}_n\\mathrm{{C}}_1 \\cdot 1 \\cdot {apow(a, 'n - 1')}e^{{{ea}}} = {ans}$．"]
        q = '$f^{(n)}(x)$ を求めよ．'
    elif kind in ('x2e', 'x2e0'):
        f = f'x^{{2}}e^{{{ea}}}'
        inner = plus([(a * a, 'x^{2}'), (2 * a, 'nx'), (1, 'n(n - 1)')])
        ans = f"{apow(a, 'n - 2')}\\left\\{{ {inner} \\right\\}}e^{{{ea}}}"
        if kind == 'x2e0':
            q = '$f^{(n)}(0)$ を求めよ．ただし $n \\geqq 2$ とする．'
            ans = f"n(n - 1){apow(a, 'n - 2')}"
            wr = [f"\\frac{{n(n - 1)}}{{2}}{apow(a, 'n - 2')}", f"n(n - 1){apow(a, 'n')}" if a != 1 else 'n^{2}', f"n{apow(a, 'n - 1')}" if a != 1 else '2n']
        else:
            q = '$f^{(n)}(x)$ を求めよ．ただし $n \\geqq 2$ とする．'
            wi = plus([(a * a, 'x^{2}'), (2 * a, 'nx'), (F(1, 2), 'n(n - 1)')])
            wr = [f"{apow(a, 'n - 2')}\\left\\{{ {wi} \\right\\}}e^{{{ea}}}", f"{apow(a, 'n - 2')}\\left\\{{ {plus([(a * a, 'x^{2}'), (a, 'nx'), (1, 'n(n - 1)')])} \\right\\}}e^{{{ea}}}", f"{apow(a, 'n')}\\left\\{{ {inner} \\right\\}}e^{{{ea}}}"]
        sol = [f"$(x^{{2}})' = 2x,\\ (x^{{2}})'' = 2,\\ (x^{{2}})''' = 0$，$(e^{{{ea}}})^{{(k)}} = {apow(a, 'k')}e^{{{ea}}}$．", f"ライプニッツの公式より $f^{{(n)}}(x) = x^{{2}} \\cdot {apow(a, 'n')}e^{{{ea}}} + n \\cdot 2x \\cdot {apow(a, 'n - 1')}e^{{{ea}}} + \\frac{{n(n - 1)}}{{2}} \\cdot 2 \\cdot {apow(a, 'n - 2')}e^{{{ea}}}$．", f'整理して ${ans}$．' if kind == 'x2e' else f'$x = 0$ を代入して $f^{{(n)}}(0) = {ans}$．']
    else:
        a = abs(a)
        fn = rng.choice(['sin', 'cos'])
        ax = 'x' if a == 1 else f'{a}x'
        f = f'x\\{fn} {ax}'
        ans = f"{apow(a, 'n')}x\\{fn}\\left({ax} + \\frac{{n\\pi}}{{2}}\\right) + n{apow(a, 'n - 1')}\\{fn}\\left({ax} + \\frac{{(n - 1)\\pi}}{{2}}\\right)"
        wr = [f"{apow(a, 'n')}x\\{fn}\\left({ax} + \\frac{{n\\pi}}{{2}}\\right) + {apow(a, 'n - 1')}\\{fn}\\left({ax} + \\frac{{(n - 1)\\pi}}{{2}}\\right)", f"{apow(a, 'n')}x\\{fn}\\left({ax} + \\frac{{n\\pi}}{{2}}\\right) + n{apow(a, 'n - 1')}\\{fn}\\left({ax} + \\frac{{n\\pi}}{{2}}\\right)", f"{apow(a, 'n')}x\\{fn}\\left({ax} + n\\pi\\right) + n{apow(a, 'n - 1')}\\{fn}\\left({ax} + (n - 1)\\pi\\right)"]
        sol = [f"$(\\{fn} {ax})^{{(k)}} = {apow(a, 'k')}\\{fn}\\left({ax} + \\frac{{k\\pi}}{{2}}\\right)$，$(x)' = 1$，$(x)'' = 0$．", f'ライプニッツの公式より $f^{{(n)}}(x) = {ans}$．']
        q = '$f^{(n)}(x)$ を求めよ．'
    st = f'$f(x) = {f}$ のとき，ライプニッツの公式を用いて{q}'
    return mk('ライプニッツの公式', '標準', st, ans, wr, ['$(fg)^{(n)} = \\sum_{k=0}^{n} {}_n\\mathrm{C}_k f^{(n-k)} g^{(k)}$．$x^2$ は3回微分すると $0$．'], sol, rng, {'kind': kind, 'a': a, 'fn': fn if kind == 'xsin' else None})

def g_lim_exp(rng):
    kind = rng.choice(['inf', 'zero', 'cos', 'one', 'ratio'])
    a, b = (nz(rng, -3, 3), nz(rng, -3, 3))
    if kind == 'inf':
        ex = f"\\lim_{{x \\to \\infty}} \\left(1 + \\frac{{{a}}}{{x}}\\right)^{{{('' if b == 1 else '-' if b == -1 else b)}x}}".replace('+ \\frac{-', '- \\frac{')
        k = F(a * b)
        w = [F(a + b), F(b, a) if a != b else F(a * b + 1), -k]
        sol = f'$\\log$ をとると ${b}x\\log\\left(1 + \\frac{{{a}}}{{x}}\\right) = {a * b} \\cdot \\frac{{\\log(1 + t)}}{{t}}$($t = \\frac{{{a}}}{{x}} \\to 0$)$\\to {a * b}$．'
    elif kind == 'zero':
        ex = f"\\lim_{{x \\to 0}} ({plus([(1, ''), (a, 'x')])})^{{\\frac{{{b}}}{{x}}}}".replace('\\frac{-', '-\\frac{')
        k = F(a * b)
        w = [F(a + b), F(b, a) if F(b, a) != k else F(a * b + 1), -k]
        sol = f"$\\log$ をとると $\\frac{{{b}}}{{x}}\\log({plus([(1, ''), (a, 'x')])}) \\to {b} \\cdot {a} = {a * b}$(ロピタルの定理または $\\log(1 + t) \\fallingdotseq t$)．"
    elif kind == 'cos':
        a = abs(a)
        b = rng.choice([1, 2, 4, -2, -1])
        ax = 'x' if a == 1 else f'{a}x'
        ex = f'\\lim_{{x \\to 0}} (\\cos {ax})^{{\\frac{{{abs(b)}}}{{x^{{2}}}}}}' if b > 0 else f'\\lim_{{x \\to 0}} (\\cos {ax})^{{-\\frac{{{abs(b)}}}{{x^{{2}}}}}}'
        k = F(-a * a * b, 2)
        w = [F(-a * b, 2) if F(-a * b, 2) != k else F(a * a * b), -k, F(-a * a * b)]
        sol = f'$\\log$ をとると $\\frac{{{b}\\log(\\cos {ax})}}{{x^{{2}}}}$．ロピタルの定理を2回使うか $\\log(\\cos {ax}) \\fallingdotseq -\\frac{{{a * a}x^{{2}}}}{{2}}$ より ${frac_tex(k)}$ に収束．'
    elif kind == 'one':
        ex = f'\\lim_{{x \\to 1}} x^{{\\frac{{{a}}}{{x - 1}}}}'.replace('\\frac{-', '-\\frac{')
        k = F(a)
        w = [F(-a), F(0) if a != 0 else F(1), F(a, 2)]
        sol = f'$\\log$ をとると $\\frac{{{a}\\log x}}{{x - 1}}$．ロピタルの定理より $\\frac{{{a}/x}}{{1}} \\to {a}$．'
    else:
        if a == b:
            raise Retry
        ex = f"\\lim_{{x \\to \\infty}} \\left(\\frac{{{plus([(1, 'x'), (a, '')])}}}{{{plus([(1, 'x'), (b, '')])}}}\\right)^{{x}}"
        k = F(a - b)
        w = [F(a + b), F(b - a), F(a * b) if a * b != a - b else F(a - b + 1)]
        sol = f'$\\frac{{x + {a}}}{{x + {b}}} = 1 + \\frac{{{a - b}}}{{x + {b}}}$ と変形し，$\\left(1 + \\frac{{1}}{{t}}\\right)^{{t}} \\to e$ を使うと $e^{{{a - b}}}$．'.replace('+ -', '- ')
    ans = epow(k)
    wr = [epow(x) for x in w if epow(x) != ans]
    wr = list(dict.fromkeys(wr + ['1', '\\infty', 'e']))
    wr = [x for x in wr if x != ans][:3]
    st = f'次の極限値を求めよ．$$ {ex} $$'
    return mk('指数の形の不定形の極限', '標準', st, ans, wr, ['$y = f(x)^{g(x)}$ は $\\log y = g(x)\\log f(x)$ の極限を調べる．'], [sol, f'よって極限値は ${ans}$．'], rng, {'kind': kind, 'a': a, 'b': b, 'k': k})

MAC = [(lambda a, ax: f'\\frac{{e^{{{ax}}} - 1 - {ax}}}{{x^{{2}}}}', lambda a: F(a * a, 2), lambda ax: f'e^{{{ax}}} = 1 + {ax} + \\frac{{({ax})^{{2}}}}{{2}} + \\cdots', 'exp2'), (lambda a, ax: f'\\frac{{{ax} - \\sin {ax}}}{{x^{{3}}}}', lambda a: F(a ** 3, 6), lambda ax: f'\\sin {ax} = {ax} - \\frac{{({ax})^{{3}}}}{{6}} + \\cdots', 'sin3'), (lambda a, ax: f'\\frac{{{ax} - \\log(1 + {ax})}}{{x^{{2}}}}', lambda a: F(a * a, 2), lambda ax: f'\\log(1 + {ax}) = {ax} - \\frac{{({ax})^{{2}}}}{{2}} + \\cdots', 'log2'), (lambda a, ax: f'\\frac{{\\tan {ax} - {ax}}}{{x^{{3}}}}', lambda a: F(a ** 3, 3), lambda ax: f'\\tan {ax} = {ax} + \\frac{{({ax})^{{3}}}}{{3}} + \\cdots', 'tan3'), (lambda a, ax: f'\\frac{{e^{{{ax}}} - e^{{-{ax}}} - {2 * a}x}}{{x^{{3}}}}', lambda a: F(a ** 3, 3), lambda ax: f'e^{{\\pm {ax}}} = 1 \\pm {ax} + \\frac{{({ax})^{{2}}}}{{2}} \\pm \\frac{{({ax})^{{3}}}}{{6}} + \\cdots', 'sinh3'), (lambda a, ax: f"\\frac{{\\cos {ax} - 1 + {('' if a == 1 else a * a)}\\frac{{x^{{2}}}}{{2}}}}{{x^{{4}}}}".replace('+ 4\\frac{x^{2}}{2}', '+ 2x^{2}'), lambda a: F(a ** 4, 24), lambda ax: f'\\cos {ax} = 1 - \\frac{{({ax})^{{2}}}}{{2}} + \\frac{{({ax})^{{4}}}}{{24}} - \\cdots', 'cos4'), (lambda a, ax: f'\\left(\\frac{{1}}{{x}} - \\frac{{{a}}}{{\\log(1 + {ax})}}\\right)', lambda a: F(-a, 2), lambda ax: f'\\log(1 + {ax}) = {ax} - \\frac{{({ax})^{{2}}}}{{2}} + \\cdots', 'loginv')]

def g_lim_mac(rng):
    i = rng.randrange(len(MAC))
    exf, val, expl, kind = MAC[i]
    a = rng.choice([1, 2, 3]) if kind != 'cos4' else rng.choice([1, 2])
    ax = 'x' if a == 1 else f'{a}x'
    ex = exf(a, ax)
    v = val(a)
    ans = frac_tex(v)
    wr = [frac_tex(-v), frac_tex(v * 2) if v * 2 != -v else frac_tex(v + 1), frac_tex(v / a) if a != 1 else frac_tex(v * 3)]
    wr = [w for w in dict.fromkeys(wr + [frac_tex(v + 1), '0']) if w != ans][:3]
    st = f'マクローリン展開を用いて，次の極限値を求めよ．$$ \\lim_{{x \\to 0}} {ex} $$'
    sol = [f'${expl(ax)}$ を代入すると，最も低い次数の項が残る．'.replace('(x)^', 'x^'), f'極限値は ${ans}$．']
    return mk('マクローリン展開を使う極限', '標準', st, ans, wr, ['分母の次数まで展開して代入する．'], sol, rng, {'kind': kind, 'a': a, 'v': v})

TRIG_AB = [(5, 3), (5, 4), (5, -3), (5, -4), (13, 5), (13, 12), (10, 8), (10, 6), (17, 8), (2, 1), (3, 1), (3, 2), (2, -1), (4, 2)]

def g_int_trig(rng):
    kind = rng.choice(['cos_pi', 'cos_pi', 'sin2pi', 'half', 'sc'])
    if kind in ('cos_pi', 'sin2pi'):
        a, b = rng.choice(TRIG_AB)
        d = a * a - b * b
        fn = 'cos' if kind == 'cos_pi' else 'sin'
        hi = '\\pi' if kind == 'cos_pi' else '2\\pi'
        bt = plus([(a, ''), (b, f'\\{fn} x')])
        ex = f'\\int_{{0}}^{{{hi}}} \\frac{{dx}}{{{bt}}}'
        s = sqrt_rad(F(1, d)) * (1 if kind == 'cos_pi' else 2)
        ans = pi_times(s)
        wr = [pi_times(sqrt_rad(F(1, d)) * (2 if kind == 'cos_pi' else 1)), pi_times(F(1, d)), pi_times(F(1, a + abs(b)) * 2)]
        sol = ['$t = \\tan\\dfrac{x}{2}$ とおくと $\\cos x = \\dfrac{1 - t^{2}}{1 + t^{2}},\\ \\sin x = \\dfrac{2t}{1 + t^{2}},\\ dx = \\dfrac{2}{1 + t^{2}}dt$．', f'$\\displaystyle\\int_{{0}}^{{\\pi}} \\frac{{dx}}{{a + b\\cos x}} = \\int_{{0}}^{{\\infty}} \\frac{{2\\,dt}}{{(a + b) + (a - b)t^{{2}}}} = \\frac{{\\pi}}{{\\sqrt{{a^{{2}} - b^{{2}}}}}}$ を使う($a = {a},\\ b = {b}$).' + ('' if kind == 'cos_pi' else '$\\sin$ の場合は $0$ から $2\\pi$ までで，$\\cos$ の場合の2倍になる．'), f'値は ${ans}$．']
        meta = {'kind': kind, 'a': a, 'b': b}
    elif kind == 'half':
        b = rng.choice([1, 2, 3])
        ex = f"\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} \\frac{{dx}}{{{plus([(2 * b, ''), (b, '\\cos x')])}}}"
        ans = pi_times(sqrt_rad(F(1, 27 * b * b)))
        wr = [pi_times(sqrt_rad(F(1, 3 * b * b))), pi_times(F(1, 6 * b)), pi_times(sqrt_rad(F(1, 12 * b * b)))]
        bt = '' if b == 1 else str(b)
        sol = ['$t = \\tan\\dfrac{x}{2}$ とおくと $x : 0 \\to \\dfrac{\\pi}{2}$ のとき $t : 0 \\to 1$．', f'$\\displaystyle\\int_{{0}}^{{1}} \\frac{{2\\,dt}}{{{bt}(3 + t^{{2}})}} = \\frac{{2}}{{{bt}\\sqrt{{3}}}}\\tan^{{-1}}\\frac{{1}}{{\\sqrt{{3}}}} = {ans}$．']
        meta = {'kind': kind, 'b': b}
    else:
        k = rng.choice([1, 2, 3, 4])
        ex = f'\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} \\frac{{{(k if k > 1 else 1)}}}{{1 + \\sin x + \\cos x}}\\,dx'
        ans = plus([(k, '\\log 2')])
        wr = [plus([(k, '\\log 3')]), plus([(F(k, 2), '\\log 2')]), pi_times(F(k, 4))]
        sol = ['$t = \\tan\\dfrac{x}{2}$ とおくと $1 + \\sin x + \\cos x = \\dfrac{2(1 + t)}{1 + t^{2}}$，$dx = \\dfrac{2}{1 + t^{2}}dt$．', f'$\\displaystyle\\int_{{0}}^{{1}} \\frac{{{k}}}{{1 + t}}\\,dt = {ans}$．'.replace('{1}{1 + t}', '{1}{1 + t}')]
        meta = {'kind': kind, 'k': k}
    st = f'次の定積分を求めよ．$$ {ex} $$'
    return mk('三角関数の有理式の定積分(tan(x/2) の置換)', '標準', st, ans, wr, ['$t = \\tan\\dfrac{x}{2}$ とおくと有理関数の積分になる．'], sol, rng, meta)

LOG_BA = [(3, 16, 2), (4, 9, 3), (12, 25, 5), (3, 4, None), (8, 36, 3), (24, 49, 7), (15, 64, 3), (5, 144, None)]

def g_int_irr(rng):
    kind = rng.choice(['asin', 'asin', 'log'])
    if kind == 'asin':
        r = rng.choice([2, 4, 6])
        p = rng.randint(-2, 2)
        q = r * r - p * p
        rad = plus([(q, ''), (2 * p, 'x'), (-1, 'x^{2}')])
        mode = rng.choice(['half', 'sym'])
        lo, hi = (p, F(p) + F(r, 2)) if mode == 'half' else (F(p) - F(r, 2), F(p) + F(r, 2))
        ex = f'\\int_{{{frac_tex(lo)}}}^{{{frac_tex(hi)}}} \\frac{{dx}}{{\\sqrt{{{rad}}}}}'
        ans = '\\frac{\\pi}{6}' if mode == 'half' else '\\frac{\\pi}{3}'
        wr = [x for x in ['\\frac{\\pi}{6}', '\\frac{\\pi}{3}', '\\frac{\\pi}{2}', '\\frac{\\pi}{4}', '\\frac{2\\pi}{3}'] if x != ans][:3]
        xp = plus([(1, 'x'), (-p, '')])
        sol = [f'根号の中を平方完成すると ${rad} = {r * r} - ({xp})^{{2}}$．'.replace('(x)^{2}', 'x^{2}'), f'$\\displaystyle\\int \\frac{{dx}}{{\\sqrt{{{r}^{{2}} - ({xp})^{{2}}}}}} = \\sin^{{-1}}\\frac{{{xp}}}{{{r}}} + C$ より，値は ${ans}$．'.replace('(x)^{2}', 'x^{2}')]
        meta = {'kind': kind, 'q': q, 'p': p, 'lo': lo, 'hi': hi}
    else:
        b, A, _ = rng.choice([t for t in LOG_BA if t[2]])
        s = math.isqrt(b * b + A)
        sa = math.isqrt(A)
        val = F(b + s, sa)
        p = rng.randint(-2, 2)
        rad = plus([(1, 'x^{2}'), (2 * p, 'x'), (p * p + A, '')])
        lo, hi = (-p, b - p)
        ex = f'\\int_{{{lo}}}^{{{hi}}} \\frac{{dx}}{{\\sqrt{{{rad}}}}}'
        ans = f'\\log {frac_tex(val)}' if val.denominator == 1 else f'\\log \\frac{{{val.numerator}}}{{{val.denominator}}}'
        wr = [f'\\log {s + b}', f'\\log {s}', f'\\sin^{{-1}} \\frac{{{b}}}{{{s}}}']
        xp = plus([(1, 'x'), (p, '')])
        sol = [f'根号の中は $({xp})^{{2}} + {A}$．'.replace('(x)^{2}', 'x^{2}'), f'$\\displaystyle\\int \\frac{{dx}}{{\\sqrt{{t^{{2}} + A}}}} = \\log\\left|t + \\sqrt{{t^{{2}} + A}}\\right| + C$($t = {xp}$)．', f'値は $\\log({b} + {s}) - \\log {sa} = {ans}$．']
        meta = {'kind': kind, 'p': p, 'A': A, 'lo': lo, 'hi': hi}
    st = f'次の定積分を求めよ．$$ {ex} $$'
    return mk('無理関数の定積分(平方完成)', '標準', st, ans, wr, ['根号の中を平方完成し，$\\sin^{-1}$ または $\\log|x + \\sqrt{x^2 + A}|$ の公式を使う．'], sol, rng, meta)

def g_int_recur(rng):
    kind = rng.choice(['xe', 'loge', 'tan', 'xem'])
    k = rng.randint(2, 4) if kind != 'tan' else rng.randint(2, 5)
    if kind in ('xe', 'loge'):
        I = [{'e': F(1), '': F(-1)}]
        for n in range(1, k + 1):
            prev = I[-1]
            I.append({'e': 1 - n * prev.get('e', 0), '': -n * prev.get('', 0)})
        df = '\\int_{0}^{1} x^{n}e^{x}\\,dx' if kind == 'xe' else '\\int_{1}^{e} (\\log x)^{n}\\,dx'
        rec, wrec = ('I_{n} = e - nI_{n - 1}', 'I_{n} = e + nI_{n - 1}')
        ex = '部分積分により' + ('$\\displaystyle\\int_{0}^{1} x^{n}e^{x}dx = \\Big[x^{n}e^{x}\\Big]_{0}^{1} - n\\int_{0}^{1} x^{n - 1}e^{x}dx$．' if kind == 'xe' else '$\\displaystyle\\int_{1}^{e} (\\log x)^{n}dx = \\Big[x(\\log x)^{n}\\Big]_{1}^{e} - n\\int_{1}^{e} (\\log x)^{n - 1}dx$．')
        base = 'I_{0} = e - 1'
    elif kind == 'xem':
        I = [{'': F(1), 'e^{-1}': F(-1)}]
        for n in range(1, k + 1):
            prev = I[-1]
            I.append({'': n * prev.get('', 0), 'e^{-1}': -1 + n * prev.get('e^{-1}', 0)})
        df = '\\int_{0}^{1} x^{n}e^{-x}\\,dx'
        rec, wrec = ('I_{n} = nI_{n - 1} - e^{-1}', 'I_{n} = -nI_{n - 1} + e^{-1}')
        ex = '部分積分により $\\displaystyle\\int_{0}^{1} x^{n}e^{-x}dx = \\Big[-x^{n}e^{-x}\\Big]_{0}^{1} + n\\int_{0}^{1} x^{n - 1}e^{-x}dx$．'
        base = 'I_{0} = 1 - e^{-1}'
    else:
        I = [{'\\pi': F(1, 4)}, {'\\log 2': F(1, 2)}]
        for n in range(2, k + 1):
            prev = I[n - 2]
            d = {b: -c for b, c in prev.items()}
            d[''] = d.get('', 0) + F(1, n - 1)
            I.append(d)
        df = '\\int_{0}^{\\frac{\\pi}{4}} \\tan^{n}x\\,dx'
        rec, wrec = ('I_{n} = \\frac{1}{n - 1} - I_{n - 2}', 'I_{n} = \\frac{1}{n - 1} + I_{n - 2}')
        ex = '$\\tan^{n}x = \\tan^{n - 2}x\\left(\\dfrac{1}{\\cos^{2}x} - 1\\right)$ より $\\displaystyle I_{n} + I_{n - 2} = \\int_{0}^{\\frac{\\pi}{4}} \\tan^{n - 2}x \\cdot \\frac{dx}{\\cos^{2}x} = \\frac{1}{n - 1}$．'
        base = 'I_{0} = \\frac{\\pi}{4},\\ I_{1} = \\frac{1}{2}\\log 2'
    v = combo(I[k])
    st = f'$I_{{n}} = \\displaystyle {df}$($n = 0, 1, 2, \\dots$)とする．$I_{{n}}$ が満たす漸化式を求め，$I_{{{k}}}$ の値を求めよ．'
    ans = f'{rec},\\ I_{{{k}}} = {v}'
    alt = combo(I[k - 1])
    wv = combo({b: -c for b, c in I[k].items()})
    wr = [f'{wrec},\\ I_{{{k}}} = {v}', f'{rec},\\ I_{{{k}}} = {alt}' if alt != v else f'{rec},\\ I_{{{k}}} = {wv}', f'{rec},\\ I_{{{k}}} = {wv}']
    if wr[1] == wr[2]:
        wr[2] = f'{wrec},\\ I_{{{k}}} = {alt}'
    steps = ',\\ '.join((f'I_{{{n}}} = {combo(I[n])}' for n in range(len(I))))
    sol = [ex, f'よって ${rec}$．${base}$ から順に ${steps}$．']
    return mk('定積分の漸化式', '標準', st, ans, wr, ['部分積分(または式変形)で $I_n$ を $I_{n-1}$ や $I_{n-2}$ で表す．'], sol, rng, {'kind': kind, 'k': k, 'val': I[k]})

def g_improper_conv(rng):
    kind = rng.choice(['rat', 'zero', 'log', 'sin', 'exp'])
    if kind == 'rat':
        m = rng.randint(0, 2)
        n = rng.randint(m + 1, m + 3)
        num = '1' if m == 0 else 'x' if m == 1 else f'x^{{{m}}}'
        ex = f'\\int_{{1}}^{{\\infty}} \\frac{{{num}}}{{x^{{{n}}} + 1}}\\,dx'.replace('x^{1}', 'x')
        p = n - m
        conv = p > 1
        cmp_ = f'\\int_{{1}}^{{\\infty}} \\frac{{dx}}{{x^{{{p}}}}}' if p > 1 else '\\int_{1}^{\\infty} \\frac{dx}{x}'
        why = f'$x \\to \\infty$ で被積分関数は $\\dfrac{{1}}{{x^{{{p}}}}}$ と同じ程度．'.replace('x^{1}', 'x')
    elif kind == 'zero':
        p = rng.choice([F(1, 2), F(1), F(3, 2), F(1, 3), F(2)])
        pt = 'x' if p == 1 else '\\sqrt{x}' if p == F(1, 2) else '\\sqrt[3]{x}' if p == F(1, 3) else f'x\\sqrt{{x}}' if p == F(3, 2) else 'x^{2}'
        ex = f'\\int_{{0}}^{{1}} \\frac{{dx}}{{{pt}(1 + x)}}'
        conv = p < 1
        cmp_ = f'\\int_{{0}}^{{1}} \\frac{{dx}}{{{pt}}}'
        why = f'$x \\to +0$ で被積分関数は $\\dfrac{{1}}{{{pt}}}$ と同じ程度で，$\\displaystyle\\int_0^1 \\frac{{dx}}{{x^p}}$ は $p < 1$ のとき収束．'
    elif kind == 'log':
        p = rng.choice([F(1), F(2), F(3, 2), F(1, 2)])
        pt = 'x' if p == 1 else '\\sqrt{x}' if p == F(1, 2) else f'x\\sqrt{{x}}' if p == F(3, 2) else 'x^{2}'
        ex = f'\\int_{{1}}^{{\\infty}} \\frac{{\\log x}}{{{pt}}}\\,dx'
        conv = p > 1
        q = (p + 1) / 2 if p > 1 else F(1)
        qt = 'x' if q == 1 else f'x^{{\\frac{{{q.numerator}}}{{{q.denominator}}}}}' if q.denominator > 1 else f'x^{{{q}}}'
        cmp_ = f'\\int_{{1}}^{{\\infty}} \\frac{{dx}}{{{qt}}}'
        why = '$\\log x$ は $x$ のどんな正の累乗よりもゆっくり増えるので，' + (f'十分大きい $x$ で $\\dfrac{{\\log x}}{{{pt}}} < \\dfrac{{1}}{{{qt}}}$．' if conv else f'$x \\geqq e$ で $\\dfrac{{\\log x}}{{{pt}}} \\geqq \\dfrac{{1}}{{{pt}}}$ で，$\\displaystyle\\int_{{e}}^{{\\infty}} \\frac{{dx}}{{{pt}}}$ は発散．')
        if not conv:
            cmp_ = f'\\int_{{1}}^{{\\infty}} \\frac{{dx}}{{{pt}}}'
    elif kind == 'sin':
        p = rng.choice([F(1, 2), F(1), F(2)])
        pt = '\\sin x' if p == 1 else '\\sqrt{\\sin x}' if p == F(1, 2) else '\\sin^{2}x'
        ex = f'\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} \\frac{{dx}}{{{pt}}}'
        conv = p < 1
        xt = 'x' if p == 1 else '\\sqrt{x}' if p == F(1, 2) else 'x^{2}'
        cmp_ = f'\\int_{{0}}^{{1}} \\frac{{dx}}{{{xt}}}'
        why = f'$x \\to +0$ で $\\sin x \\fallingdotseq x$ なので被積分関数は $\\dfrac{{1}}{{{xt}}}$ と同じ程度．'
    else:
        k = rng.randint(1, 4)
        ex = f'\\int_{{0}}^{{\\infty}} x^{{{k}}}e^{{-x}}\\,dx'.replace('x^{1}', 'x')
        conv = True
        cmp_ = '\\int_{1}^{\\infty} \\frac{dx}{x^{2}}'
        why = f'$\\displaystyle\\lim_{{x \\to \\infty}} x^{{{k + 2}}}e^{{-x}} = 0$ より十分大きい $x$ で $x^{{{k}}}e^{{-x}} < \\dfrac{{1}}{{x^{{2}}}}$．(値は ${k}! = {math.factorial(k)}$．)'
    yes, no = ('\\text{収束する}', '\\text{発散する}')
    near0 = kind in ('zero', 'sin')
    if near0:
        alt_cmp = '\\int_{0}^{1} \\frac{dx}{\\sqrt{x}}' if not conv else '\\int_{0}^{1} \\frac{dx}{x}'
    else:
        alt_cmp = '\\int_{1}^{\\infty} \\frac{dx}{x}' if conv else '\\int_{1}^{\\infty} \\frac{dx}{x^{2}}'
    if alt_cmp == cmp_:
        alt_cmp = '\\int_{1}^{\\infty} \\frac{dx}{x^{3}}' if not near0 else '\\int_{0}^{1} \\frac{dx}{x^{2}}'
    ans = f'{(yes if conv else no)}\\ \\left({cmp_}\\ \\text{{と比較}}\\right)'
    wr = [f'{(no if conv else yes)}\\ \\left({cmp_}\\ \\text{{と比較}}\\right)', f'{(yes if conv else no)}\\ \\left({alt_cmp}\\ \\text{{と比較}}\\right)', f'{(no if conv else yes)}\\ \\left({alt_cmp}\\ \\text{{と比較}}\\right)']
    st = f'次の広義積分の収束・発散を，比較する積分を示して判定せよ．$$ {ex} $$'
    sol = [why, f"${cmp_}$ は{('収束' if conv else '発散')}するので，与えられた広義積分も{('収束' if conv else '発散')}する．"]
    return mk('広義積分の収束・発散の判定', '標準', st, ans, wr, ['$\\int_1^\\infty dx/x^p$ は $p > 1$，$\\int_0^1 dx/x^p$ は $p < 1$ のとき収束．これと比べる．'], sol, rng, {'kind': kind, 'conv': conv, 'm': locals().get('m'), 'n': locals().get('n'), 'p': locals().get('p'), 'k': locals().get('k')})

def g_surface(rng):
    kind = rng.choice(['sphere', 'cone', 'parab', 'astroid', 'cycloid'])
    a = rng.choice([1, 2, 3])
    if kind == 'sphere':
        r = rng.choice([2, 3, 4, 5])
        lo = rng.randint(-r, r - 1)
        hi = rng.randint(lo + 1, r)
        curve = f'y = \\sqrt{{{r * r} - x^{{2}}}}\\ ({lo} \\leqq x \\leqq {hi})'
        val = (F(2 * r * (hi - lo)), 'pi')
        sol = [f"$y' = -\\dfrac{{x}}{{\\sqrt{{{r * r} - x^{{2}}}}}}$ より $y\\sqrt{{1 + (y')^{{2}}}} = {r}$．", f'$\\displaystyle S = 2\\pi\\int_{{{lo}}}^{{{hi}}} {r}\\,dx = {2 * r * (hi - lo)}\\pi$．']
        meta = {'kind': kind, 'r': r, 'lo': lo, 'hi': hi}
    elif kind == 'cone':
        k = rng.choice([1, 2, 3, F(1, 2), F(3, 4)])
        h = rng.choice([1, 2, 3, 4])
        curve = f"y = {plus([(k, 'x')])}\\ (0 \\leqq x \\leqq {h})"
        s = sqrt_rad(1 + k * k) * (k * h * h)
        val = (s, 'pi')
        sol = [f"$\\sqrt{{1 + (y')^{{2}}}} = \\sqrt{{{frac_tex(1 + k * k)}}}$．", f"$\\displaystyle S = 2\\pi\\int_{{0}}^{{{h}}} {plus([(k, 'x')])}\\sqrt{{{frac_tex(1 + k * k)}}}\\,dx = {pi_times(s)}$．"]
        meta = {'kind': kind, 'k': k, 'h': h}
    elif kind == 'parab':
        p, b = rng.choice([(1, 3), (1, 8), (1, 15), (4, 5), (4, 12), (9, 7)])
        curve = f'y = {2 * math.isqrt(p)}\\sqrt{{x}}\\ (0 \\leqq x \\leqq {b})'
        sp, sb = (math.isqrt(p), math.isqrt(b + p))
        v = F(8 * sp, 3) * (sb ** 3 - sp ** 3)
        val = (v, 'pi')
        sol = [f"$y' = \\dfrac{{{('1' if p == 1 else sp)}}}{{\\sqrt{{x}}}}$ より $y\\sqrt{{1 + (y')^{{2}}}} = 2\\sqrt{{{('' if p == 1 else p)}x}}\\sqrt{{1 + \\frac{{{p}}}{{x}}}} = {(2 * sp if sp > 1 else 2)}\\sqrt{{x + {p}}}$．", f'$\\displaystyle S = 2\\pi\\int_{{0}}^{{{b}}} {2 * sp}\\sqrt{{x + {p}}}\\,dx = \\frac{{{8 * sp}\\pi}}{{3}}\\Big[(x + {p})^{{\\frac{{3}}{{2}}}}\\Big]_{{0}}^{{{b}}} = {pi_times(v)}$．']
        meta = {'kind': kind, 'p': p, 'b': b}
    elif kind == 'astroid':
        curve = f"x = {('' if a == 1 else a)}\\cos^{{3}}t,\\ y = {('' if a == 1 else a)}\\sin^{{3}}t\\ (0 \\leqq t \\leqq \\pi)"
        val = (F(12 * a * a, 5), 'pi')
        sol = [f'$\\sqrt{{\\left(\\dfrac{{dx}}{{dt}}\\right)^{{2}} + \\left(\\dfrac{{dy}}{{dt}}\\right)^{{2}}}} = {3 * a}|\\sin t\\cos t|$．', f'$\\displaystyle S = 2 \\cdot 2\\pi\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} {a}\\sin^{{3}}t \\cdot {3 * a}\\sin t\\cos t\\,dt = {12 * a * a}\\pi\\left[\\frac{{\\sin^{{5}}t}}{{5}}\\right]_{{0}}^{{\\frac{{\\pi}}{{2}}}} = {pi_times(val[0])}$．'.replace('{1}\\sin', '\\sin')]
        meta = {'kind': kind, 'a': a}
    else:
        curve = f"x = {('' if a == 1 else a)}(t - \\sin t),\\ y = {('' if a == 1 else a)}(1 - \\cos t)\\ (0 \\leqq t \\leqq 2\\pi)"
        val = (F(64 * a * a, 3), 'pi')
        sol = [f'$\\sqrt{{\\left(\\dfrac{{dx}}{{dt}}\\right)^{{2}} + \\left(\\dfrac{{dy}}{{dt}}\\right)^{{2}}}} = {2 * a}\\sin\\dfrac{{t}}{{2}}$，$y = {2 * a}\\sin^{{2}}\\dfrac{{t}}{{2}}$．', f'$\\displaystyle S = 2\\pi\\int_{{0}}^{{2\\pi}} {4 * a * a}\\sin^{{3}}\\frac{{t}}{{2}}\\,dt = {pi_times(val[0])}$．']
        meta = {'kind': kind, 'a': a}
    v = val[0]
    ans = pi_times(v)
    wr = [pi_times(v / 2), pi_times(v * 2), pi_times(v * F(3, 4)) if kind != 'sphere' else pi_times(v * F(3, 2))]
    st = f'曲線 ${curve}$ を $x$ 軸のまわりに1回転してできる曲面の面積を求めよ．'
    meta['S'] = v
    return mk('回転体の表面積', '標準', st, ans, wr, ["$S = 2\\pi\\int y\\sqrt{1 + (y')^2}\\,dx$．媒介変数なら $2\\pi\\int y\\sqrt{\\dot x^2 + \\dot y^2}\\,dt$．"], sol, rng, meta)

def wallis(m, n):
    if m >= 2:
        q, pi = wallis(m - 2, n)
        return (q * F(m - 1, m + n), pi)
    if n >= 2:
        q, pi = wallis(m, n - 2)
        return (q * F(n - 1, m + n), pi)
    return {(0, 0): (F(1, 2), True), (1, 0): (F(1), False), (0, 1): (F(1), False), (1, 1): (F(1, 2), False)}[m, n]

def g_beta(rng):
    kind = rng.choice(['poly', 'trig', 'sqrt'])
    if kind == 'poly':
        m, n = (rng.randint(1, 4), rng.randint(1, 3))
        ex = f'\\int_{{0}}^{{1}} x^{{{m}}}(1 - x)^{{{n}}}\\,dx'.replace('x^{1}', 'x').replace('(1 - x)^{1}', '(1 - x)')
        v = F(math.factorial(m) * math.factorial(n), math.factorial(m + n + 1))
        ans = frac_tex(v)
        wr = [frac_tex(F(math.factorial(m) * math.factorial(n), math.factorial(m + n))), frac_tex(F(math.factorial(m) * math.factorial(n), math.factorial(m + n + 2))), frac_tex(F(1, (m + 1) * (n + 1)))]
        sol = [f'ベータ関数 $B(p, q) = \\displaystyle\\int_0^1 x^{{p-1}}(1 - x)^{{q-1}}dx = \\frac{{\\Gamma(p)\\Gamma(q)}}{{\\Gamma(p + q)}}$ で $p = {m + 1},\\ q = {n + 1}$．', f'$B({m + 1}, {n + 1}) = \\dfrac{{{m}! \\cdot {n}!}}{{{m + n + 1}!}} = {ans}$．']
        meta = {'kind': kind, 'm': m, 'n': n, 'v': float(v)}
    elif kind == 'trig':
        m, n = (rng.randint(1, 5), rng.randint(1, 4))
        if m + n < 3:
            raise Retry
        ex = f'\\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} \\sin^{{{m}}}x\\cos^{{{n}}}x\\,dx'.replace('\\sin^{1}', '\\sin ').replace('\\cos^{1}', '\\cos ')
        q, pi = wallis(m, n)
        ans = pi_times(q) if pi else frac_tex(q)
        q2, pi2 = wallis(m + 1, n) if (m + n) % 2 else wallis(m, n + 1)
        wr = [frac_tex(q) if pi else pi_times(q), pi_times(q2) if pi2 else frac_tex(q2), pi_times(q * 2) if pi else frac_tex(q * 2)]
        sol = ['$\\displaystyle\\int_0^{\\frac{\\pi}{2}} \\sin^{2p-1}x\\cos^{2q-1}x\\,dx = \\frac{1}{2}B(p, q)$ を使う(部分積分で次数を2ずつ下げてもよい)．', f'$p = \\frac{{{m + 1}}}{{2}},\\ q = \\frac{{{n + 1}}}{{2}}$ として計算すると ${ans}$．']
        meta = {'kind': kind, 'm': m, 'n': n}
    else:
        m = rng.randint(1, 4)
        ex = f'\\int_{{0}}^{{1}} \\frac{{x^{{{m}}}}}{{\\sqrt{{1 - x}}}}\\,dx'.replace('x^{1}', 'x')
        df = 1
        for j in range(1, 2 * m + 2, 2):
            df *= j
        v = F(math.factorial(m) * 2 ** (m + 1), df)
        ans = frac_tex(v)
        wr = [frac_tex(v / 2), frac_tex(F(math.factorial(m) * 2 ** m, df)) if F(math.factorial(m) * 2 ** m, df) != v / 2 else frac_tex(v * 2), frac_tex(F(2, m + 1))]
        sol = [f'$B\\left({m + 1}, \\frac{{1}}{{2}}\\right) = \\dfrac{{\\Gamma({m + 1})\\Gamma(\\frac{{1}}{{2}})}}{{\\Gamma({m} + \\frac{{3}}{{2}})}}$ を使う(または $\\sqrt{{1 - x}} = t$ と置換)．', f'値は ${ans}$．']
        meta = {'kind': kind, 'm': m}
    wr = [w for w in dict.fromkeys(wr) if w and w != ans]
    if len(wr) < 3:
        raise Retry
    st = f'ベータ関数を用いて，次の定積分を求めよ．$$ {ex} $$'
    return mk('ベータ関数を使う定積分', '標準', st, ans, wr[:3], ['$B(p, q) = \\int_0^1 x^{p-1}(1-x)^{q-1}dx = 2\\int_0^{\\pi/2}\\sin^{2p-1}\\theta\\cos^{2q-1}\\theta\\,d\\theta = \\Gamma(p)\\Gamma(q)/\\Gamma(p+q)$．'], sol, rng, meta)

def nlin(a, b):
    return plus([(a, 'n'), (b, '')])

def g_series_sum(rng):
    kind = rng.choice(['tel', 'tel2', 'tri', 'srs'])
    if kind == 'tel':
        p, k = (rng.randint(0, 2), rng.randint(1, 3))
        term = f'\\frac{{1}}{{({nlin(1, p)})({nlin(1, p + k)})}}'.replace('(n)', 'n')
        v = F(1, k) * sum((F(1, p + j) for j in range(1, k + 1)))
        sol = f'$\\dfrac{{1}}{{({nlin(1, p)})({nlin(1, p + k)})}} = \\dfrac{{1}}{{{k}}}\\left(\\dfrac{{1}}{{{nlin(1, p)}}} - \\dfrac{{1}}{{{nlin(1, p + k)}}}\\right)$ より部分和の大部分が消え，${frac_tex(v)}$ に収束．'.replace('(n)', 'n')
        meta = {'kind': kind, 'p': p, 'k': k}
    elif kind == 'tel2':
        a, b = rng.choice([(2, -1), (2, 1), (3, -1), (3, 1), (3, -2), (4, -1)])
        term = f'\\frac{{1}}{{({nlin(a, b)})({nlin(a, a + b)})}}'
        v = F(1, a * (a + b))
        sol = f'$\\dfrac{{1}}{{({nlin(a, b)})({nlin(a, a + b)})}} = \\dfrac{{1}}{{{a}}}\\left(\\dfrac{{1}}{{{nlin(a, b)}}} - \\dfrac{{1}}{{{nlin(a, a + b)}}}\\right)$ より和は $\\dfrac{{1}}{{{a}}} \\cdot \\dfrac{{1}}{{{a + b}}} = {frac_tex(v)}$．'
        meta = {'kind': kind, 'a': a, 'b': b}
    elif kind == 'tri':
        p = rng.randint(0, 2)
        term = f'\\frac{{1}}{{({nlin(1, p)})({nlin(1, p + 1)})({nlin(1, p + 2)})}}'.replace('(n)', 'n')
        v = F(1, 2 * (p + 1) * (p + 2))
        sol = f'$\\dfrac{{1}}{{({nlin(1, p)})({nlin(1, p + 1)})({nlin(1, p + 2)})}} = \\dfrac{{1}}{{2}}\\left(\\dfrac{{1}}{{({nlin(1, p)})({nlin(1, p + 1)})}} - \\dfrac{{1}}{{({nlin(1, p + 1)})({nlin(1, p + 2)})}}\\right)$ より ${frac_tex(v)}$．'.replace('(n)', 'n')
        meta = {'kind': kind, 'p': p}
    else:
        c = rng.choice([2, 3, 4])
        a, b = (rng.randint(1, 3), rng.randint(-1, 2))
        term = f'\\frac{{{nlin(a, b)}}}{{{c}^{{n}}}}'
        r = F(1, c)
        v = a * r / (1 - r) ** 2 + b * r / (1 - r)
        sol = f'部分和 $S_N$ と $\\frac{{1}}{{{c}}}S_N$ の差をとる($S - rS$ 法)と等比数列の和になる．$N \\to \\infty$ で ${frac_tex(v)}$．'
        meta = {'kind': kind, 'c': c, 'a': a, 'b': b}
    ans = frac_tex(v)
    wr = [frac_tex(v * 2), frac_tex(v / 2), frac_tex(v + F(1, 2)) if kind != 'srs' else frac_tex(v - 1)]
    wr = [w for w in dict.fromkeys(wr) if w != ans]
    st = f'次の無限級数の和を求めよ．$$ \\sum_{{n=1}}^{{\\infty}} {term} $$'
    meta['v'] = v
    return mk('無限級数の和(部分分数・S − rS)', '標準', st, ans, wr, ['部分和 $S_N$ を求めてから $N \\to \\infty$ とする．'], [sol], rng, meta)

CONV = [lambda c: (f'\\frac{{n^{{{c}}}}}{{{c + 1}^{{n}}}}'.replace('n^{1}', 'n'), True, 'ratio', f'$\\dfrac{{a_{{n+1}}}}{{a_n}} \\to \\dfrac{{1}}{{{c + 1}}} < 1$'), lambda c: (f'\\frac{{{c + 1}^{{n}}}}{{n!}}', True, 'ratio', '$\\dfrac{a_{n+1}}{a_n} = \\dfrac{' + str(c + 1) + '}{n + 1} \\to 0 < 1$'), lambda c: (f"\\frac{{{('' if c == 1 else f'{c}^{{n}}')}n!}}{{n^{{n}}}}", c < 3, 'ratio', f"$\\dfrac{{a_{{n+1}}}}{{a_n}} = {c}\\left(\\dfrac{{n}}{{n + 1}}\\right)^{{n}} \\to \\dfrac{{{c}}}{{e}}$ {('< 1' if c < 3 else '> 1')}"), lambda c: (f'\\frac{{(2n)!}}{{(n!)^{{2}}{c + 2}^{{n}}}}', c + 2 > 4, 'ratio', f"$\\dfrac{{a_{{n+1}}}}{{a_n}} = \\dfrac{{(2n + 1)(2n + 2)}}{{(n + 1)^{{2}} \\cdot {c + 2}}} \\to \\dfrac{{4}}{{{c + 2}}}$ {('< 1' if c + 2 > 4 else '> 1')}"), lambda c: (f'\\left(\\frac{{n}}{{n + {c}}}\\right)^{{n^{{2}}}}', True, 'root', f'$\\sqrt[n]{{a_n}} = \\left(1 + \\dfrac{{{c}}}{{n}}\\right)^{{-n}} \\to e^{{-{c}}} < 1$'), lambda c: (f'\\left(1 + \\frac{{{c}}}{{n}}\\right)^{{n^{{2}}}}', False, 'root', f'$\\sqrt[n]{{a_n}} = \\left(1 + \\dfrac{{{c}}}{{n}}\\right)^{{n}} \\to e^{{{c}}} > 1$'), lambda c: (f'\\frac{{n^{{{c - 1}}}}}{{n^{{{c + 1}}} + 1}}'.replace('n^{0}', '1').replace('n^{1}', 'n'), True, 'comp', f'$a_n < \\dfrac{{1}}{{n^{{2}}}}$ で $\\sum \\dfrac{{1}}{{n^{{2}}}}$ は収束'), lambda c: (f'\\frac{{n^{{{c}}}}}{{n^{{{c + 1}}} + 1}}'.replace('n^{1}', 'n'), False, 'comp', f'$a_n \\geqq \\dfrac{{1}}{{2n}}$ で $\\sum \\dfrac{{1}}{{n}}$ は発散'), lambda c: (f'\\frac{{1}}{{\\sqrt{{n^{{2}} + {c}}}}}', False, 'comp', f'$a_n \\geqq \\dfrac{{1}}{{\\sqrt{{{c + 1}}}\\,n}}$ で $\\sum \\dfrac{{1}}{{n}}$ は発散')]

METH = {'ratio': 'ダランベールの判定法', 'root': 'コーシーの判定法', 'comp': '比較判定法'}

def g_conv_test(rng):
    i = rng.randrange(len(CONV))
    c = rng.randint(1, 4) if i not in (6, 7) else rng.randint(1, 3)
    if i == 3 and c == 2:
        c = rng.choice([1, 3, 4])
    term, conv, meth, why = CONV[i](c)
    yes, no = ('\\text{収束する}', '\\text{発散する}')
    other = [m for m in METH if m != meth]
    ans = f'{(yes if conv else no)}\\ (\\text{{{METH[meth]}}})'
    wr = [f'{(no if conv else yes)}\\ (\\text{{{METH[meth]}}})', f'{(yes if conv else no)}\\ (\\text{{{METH[other[0]]}}})', f'{(no if conv else yes)}\\ (\\text{{{METH[other[1]]}}})']
    st = f'次の正項級数の収束・発散を調べよ．また，用いた判定法を答えよ．$$ \\sum_{{n=1}}^{{\\infty}} {term} $$'
    sol = [why + '．', f"{METH[meth]}により{('収束' if conv else '発散')}する．"]
    return mk('正項級数の収束・発散の判定', '標準', st, ans, wr, ['$n!$ や $c^n$ はダランベール，$n$ 乗の形はコーシー，有理式は $\\sum 1/n^p$ と比較．'], sol, rng, {'i': i, 'c': c, 'conv': conv})

def g_radius(rng):
    kind = rng.choice(['poly', 'fact', 'cent', 'nn', 'x2', 'root', 'sqrtn', 'inv'])
    c = rng.randint(2, 5)
    if kind == 'poly':
        k = rng.randint(1, 3)
        term, ans = (f'\\frac{{n^{{{k}}}}}{{{c}^{{n}}}}x^{{n}}'.replace('n^{1}', 'n'), str(c))
    elif kind == 'fact':
        term, ans = (f'\\frac{{{c}^{{n}}}}{{n!}}x^{{n}}', '\\infty')
    elif kind == 'cent':
        term, ans = ('\\frac{(2n)!}{(n!)^{2}}x^{n}', '\\frac{1}{4}')
    elif kind == 'inv':
        term, ans = ('\\frac{(n!)^{2}}{(2n)!}x^{n}', '4')
    elif kind == 'nn':
        term, ans = ('\\frac{n!}{n^{n}}x^{n}', 'e')
    elif kind == 'x2':
        term, ans = (f'\\frac{{x^{{2n}}}}{{{c}^{{n}}}}', f'\\sqrt{{{c}}}')
        if c == 4:
            ans = '2'
    elif kind == 'root':
        term, ans = (f'\\left(1 + \\frac{{{c}}}{{n}}\\right)^{{n^{{2}}}}x^{{n}}', f'e^{{-{c}}}')
    else:
        term, ans = (f'\\frac{{x^{{n}}}}{{{c}^{{n}}\\sqrt{{n}}}}', str(c))
    pool = [str(c), f'\\frac{{1}}{{{c}}}', '1', '\\infty', '0', '\\frac{1}{4}', '4', 'e', '\\frac{1}{e}', f'\\sqrt{{{c}}}', f'e^{{{c}}}', f'e^{{-{c}}}', '2']
    wr = [w for w in pool if w != ans]
    rng.shuffle(wr)
    pref = {'poly': [f'\\frac{{1}}{{{c}}}'], 'fact': ['0', str(c)], 'cent': ['4'], 'inv': ['\\frac{1}{4}'], 'nn': ['\\frac{1}{e}'], 'x2': [str(c)], 'root': [f'e^{{{c}}}'], 'sqrtn': [f'\\frac{{1}}{{{c}}}']}[kind]
    wr = list(dict.fromkeys([w for w in pref if w != ans] + wr))[:3]
    st = f'次の整級数の収束半径を求めよ．$$ \\sum_{{n=1}}^{{\\infty}} {term} $$'
    why = {'poly': '係数の比 $|a_n / a_{n+1}| \\to ' + str(c) + '$', 'fact': '係数の比 $|a_n / a_{n+1}| = (n + 1)/' + str(c) + ' \\to \\infty$', 'cent': '$|a_{n+1}/a_n| = (2n+1)(2n+2)/(n+1)^2 \\to 4$', 'inv': '$|a_{n+1}/a_n| \\to 1/4$', 'nn': '$|a_{n+1}/a_n| = (n/(n+1))^n \\to 1/e$', 'x2': f'$x^2 = X$ とおくと $\\sum X^n/{c}^n$ の収束半径は ${c}$ なので $|x| < \\sqrt{{{c}}}$', 'root': f'$\\sqrt[n]{{|a_n|}} = (1 + {c}/n)^n \\to e^{{{c}}}$', 'sqrtn': f'$|a_n/a_{{n+1}}| = {c}\\sqrt{{(n+1)/n}} \\to {c}$'}[kind]
    sol = [why + '．', f'収束半径は ${ans}$．']
    return mk('整級数の収束半径', '標準', st, ans, wr, ['$r = \\lim |a_n/a_{n+1}|$ または $1/\\lim \\sqrt[n]{|a_n|}$．'], sol, rng, {'kind': kind, 'c': c})

def g_conv_domain(rng):
    c = rng.randint(1, 4)
    a = rng.randint(-2, 2)
    p = rng.choice([F(1, 2), F(1), F(2)])
    alt = rng.random() < 0.4
    pt = '\\sqrt{n}' if p == F(1, 2) else 'n' if p == 1 else 'n^{2}'
    xa = plus([(1, 'x'), (-a, '')])
    xa_t = xa if a == 0 else f'({xa})'
    den = pt if c == 1 else f'{c}^{{n}}{pt}'
    term = f"\\frac{{{('(-1)^{n}' if alt else '')}{xa_t}^{{n}}}}{{{den}}}"
    lo, hi = (a - c, a + c)
    right_ok = p > 1 or alt
    left_ok = p > 1 or not alt

    def iv(l_ok, r_ok):
        return f"{lo} {('\\leqq' if l_ok else '<')} x {('\\leqq' if r_ok else '<')} {hi}"
    ans = iv(left_ok, right_ok)
    cands = [iv(lo_, hi_) for lo_ in (True, False) for hi_ in (True, False)]
    wr = [w for w in cands if w != ans]
    if len(wr) > 3:
        wr = wr[:3]
    if len(wr) < 3:
        wr.append(f'{a - 1} < x < {a + 1}' if c != 1 else f'{a - 2} < x < {a + 2}')
    st = f'次の整級数の収束域を求めよ．$$ \\sum_{{n=1}}^{{\\infty}} {term} $$'
    sol = [f'係数の比から収束半径は ${c}$．よって $|{xa}| < {c}$ で収束し，$|{xa}| > {c}$ で発散．', f"$x = {hi}$ のとき $\\sum {('(-1)^{n}' if alt else '')}\\frac{{1}}{{{pt}}}$ は{('収束' if right_ok else '発散')}" + ('(交代級数)' if alt and p <= 1 else '') + '．', f"$x = {lo}$ のとき $\\sum {('' if alt else '(-1)^{n}')}\\frac{{1}}{{{pt}}}$ は{('収束' if left_ok else '発散')}" + ('(交代級数)' if not alt and p <= 1 else '') + '．', f'よって収束域は ${ans}$．']
    return mk('整級数の収束域', '標準', st, ans, wr, ['収束半径を求めたあと，両端で $\\sum 1/n^p$(交代級数なら $p > 0$ で収束)を調べる．'], sol, rng, {'a': a, 'c': c, 'p': p, 'alt': alt, 'lo': lo, 'hi': hi, 'lok': left_ok, 'rok': right_ok})

def g_power_sum(rng):
    kind = rng.choice(['n', 'n2', 'inv_n', 'alt', 'np1'])
    c = rng.choice([2, 3, 4, 5])
    x = F(1, c)
    if kind == 'n':
        S, fx = ('\\sum_{n=1}^{\\infty} nx^{n}', '\\frac{x}{(1 - x)^{2}}')
        tgt, v = (f'\\sum_{{n=1}}^{{\\infty}} \\frac{{n}}{{{c}^{{n}}}}', frac_tex(x / (1 - x) ** 2))
        wrong_f = '\\frac{1}{(1 - x)^{2}}'
        how = '$\\sum x^{n} = \\dfrac{1}{1 - x}$ を微分して $x$ をかける．'
    elif kind == 'np1':
        S, fx = ('\\sum_{n=0}^{\\infty} (n + 1)x^{n}', '\\frac{1}{(1 - x)^{2}}')
        tgt, v = (f'\\sum_{{n=0}}^{{\\infty}} \\frac{{n + 1}}{{{c}^{{n}}}}', frac_tex(1 / (1 - x) ** 2))
        wrong_f = '\\frac{x}{(1 - x)^{2}}'
        how = '$\\sum x^{n+1} = \\dfrac{x}{1 - x}$ を微分する．'
    elif kind == 'n2':
        S, fx = ('\\sum_{n=1}^{\\infty} n^{2}x^{n}', '\\frac{x(1 + x)}{(1 - x)^{3}}')
        tgt, v = (f'\\sum_{{n=1}}^{{\\infty}} \\frac{{n^{{2}}}}{{{c}^{{n}}}}', frac_tex(x * (1 + x) / (1 - x) ** 3))
        wrong_f = '\\frac{x}{(1 - x)^{3}}'
        how = '$\\sum nx^{n} = \\dfrac{x}{(1 - x)^{2}}$ を微分して $x$ をかける．'
    elif kind == 'inv_n':
        S, fx = ('\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n}', '-\\log(1 - x)')
        q = F(c, c - 1)
        tgt, v = (f'\\sum_{{n=1}}^{{\\infty}} \\frac{{1}}{{n \\cdot {c}^{{n}}}}', f'\\log {frac_tex(q)}' if q.denominator == 1 else f'\\log \\frac{{{q.numerator}}}{{{q.denominator}}}')
        wrong_f = '\\log(1 - x)'
        how = '$\\sum x^{n-1} = \\dfrac{1}{1 - x}$ を $0$ から $x$ まで項別積分する．'
    else:
        S, fx = ('\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}x^{n}}{n}', '\\log(1 + x)')
        q = F(c + 1, c)
        tgt, v = (f'\\sum_{{n=1}}^{{\\infty}} \\frac{{(-1)^{{n-1}}}}{{n \\cdot {c}^{{n}}}}', f'\\log \\frac{{{q.numerator}}}{{{q.denominator}}}')
        wrong_f = '-\\log(1 + x)'
        how = '$\\sum (-1)^{n-1}x^{n-1} = \\dfrac{1}{1 + x}$ を項別積分する．'
    st = f'$|x| < 1$ のとき，項別微分・項別積分を用いて ${S}$ を $x$ の式で表せ．また，それを用いて ${tgt}$ の値を求めよ．'
    ans = f'{fx},\\ {v}'
    if kind in ('inv_n', 'alt'):
        q2 = F(c + 1, c) if kind == 'inv_n' else F(c, c - 1)
        v2 = f'\\log \\frac{{{q2.numerator}}}{{{q2.denominator}}}' if q2.denominator != 1 else f'\\log {q2.numerator}'
    else:
        v2 = frac_tex({'n': 1 / (1 - x) ** 2, 'np1': x / (1 - x) ** 2, 'n2': x / (1 - x) ** 3}[kind])
    wr = [f'{wrong_f},\\ {v2}', f'{fx},\\ {v2}', f'{wrong_f},\\ {v}']
    sol = [how, f'${S} = {fx}$．$x = \\dfrac{{1}}{{{c}}}$ を代入して ${v}$．']
    return mk('項別微分・項別積分による級数の和', '標準', st, ans, wr, ['等比級数 $\\sum x^n = 1/(1-x)$ を微分・積分する．'], sol, rng, {'kind': kind, 'c': c})

U = ['1変数の微分積分(編入対策)', '級数(編入対策)']

def _s(key, name, gen, unit, level='標準', points=10, height=1 / 4):
    return ProblemType(key, name, level, gen, intro='', points=points, height=height, unit=unit)

CALC = [_s('tr_leibniz', 'ライプニッツの公式', g_leibniz, U[0]), _s('tr_lim_exp', '指数の形の不定形の極限', g_lim_exp, U[0]), _s('tr_lim_mac', 'マクローリン展開を使う極限', g_lim_mac, U[0]), _s('tr_int_trig', '三角関数の有理式の定積分(tan(x/2) の置換)', g_int_trig, U[0]), _s('tr_int_irr', '無理関数の定積分(平方完成)', g_int_irr, U[0]), _s('tr_int_recur', '定積分の漸化式', g_int_recur, U[0], height=1 / 3), _s('tr_improper_conv', '広義積分の収束・発散の判定', g_improper_conv, U[0]), _s('tr_surface', '回転体の表面積', g_surface, U[0], height=1 / 3), _s('tr_beta', 'ベータ関数を使う定積分', g_beta, U[0])]

SER = [_s('tr_series_sum', '無限級数の和(部分分数・S − rS)', g_series_sum, U[1]), _s('tr_conv_test', '正項級数の収束・発散の判定', g_conv_test, U[1]), _s('tr_radius', '整級数の収束半径', g_radius, U[1]), _s('tr_conv_domain', '整級数の収束域', g_conv_domain, U[1]), _s('tr_power_sum', '項別微分・項別積分による級数の和', g_power_sum, U[1], height=1 / 3)]
