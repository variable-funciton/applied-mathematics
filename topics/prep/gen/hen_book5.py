# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book2 import PT
from .hen_book4 import an, fs, wr
from .la_mat import nz
from .lib_book import dfr, dm
from .lx_book import mk
from .ml_book import co, often, pn
from .ny_book import BR
from .vb_book import add


SM = '\\sum_{m=1}^{\\infty} '

SN = '\\sum_{n=1}^{\\infty} '

OD = '(2m - 1)'

half = '\\dfrac{\\pi}{2}'

ks = lambda k: '' if k == 1 else str(k)

def three(ans, vs, start=1):
    out = []
    for v, w in vs:
        if v != ans[-1] and v not in [x[0] for x in out]:
            out.append((v, w))
    return wr(ans, out[:3], start)

def g_series(rng):
    kind, k = (rng.choice(['abs', 'sq', 'sq0', 'saw', 'cube', 'odd', 'sin']), rng.choice([1, 2, 3, 4]))
    K = ks(k)
    P = '\\pi'
    even = kind in ('abs', 'sq', 'sq0', 'sin')
    c = 'a' if even else 'b'
    lead = f'$f(x)$ は偶関数なので $b_{{n}} = 0$ で，$a_{{n}}$ は $0$ から $\\pi$ までの積分の2倍になる．' if even else '$f(x)$ は奇関数なので $a_{0} = 0$，$a_{n} = 0$ で，$b_{n}$ は $0$ から $\\pi$ までの積分の2倍になる．'
    cof = f'\\dfrac{{{2 * k}}}{{\\pi}}'
    odd_even = lambda v: f'{c}_{{n}} = \\left\\{{\\begin{{array}}{{ll}} {v} & (n \\text{{ が奇数}}) \\\\[1ex] 0 & (n \\text{{ が偶数}}) \\end{{array}}\\right.'
    Msq = f'\\dfrac{{1}}{{\\pi}}\\int_{{-\\pi}}^{{\\pi}} \\{{f(x)\\}}^{{2}}\\,dx'
    if kind == 'abs':
        f = f'{K}|x|'
        s1 = [lead, 'まず' + dm(f'a_{{0}} = {cof}\\int_{{0}}^{{\\pi}} x\\,dx = {cof} \\cdot \\dfrac{{\\pi^{{2}}}}{{2}} = {fs(k)}') + '$n \\geqq 1$ のとき，部分積分より' + dm(f'a_{{n}} = {cof}\\int_{{0}}^{{\\pi}} x\\cos nx\\,dx = {cof}\\left(\\left[\\dfrac{{x\\sin nx}}{{n}}\\right]_{{0}}^{{\\pi}} - \\dfrac{{1}}{{n}}\\int_{{0}}^{{\\pi}} \\sin nx\\,dx\\right)') + dm(f'= {cof} \\cdot \\dfrac{{1}}{{n}}\\left[\\dfrac{{\\cos nx}}{{n}}\\right]_{{0}}^{{\\pi}} = {cof} \\cdot \\dfrac{{(-1)^{{n}} - 1}}{{n^{{2}}}}') + 'よって' + dm(odd_even(f'-\\dfrac{{{4 * k}}}{{\\pi n^{{2}}}}'))]
        ser = f'{fs(F(k, 2))} - \\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos {OD}x}}{{{OD}^{{2}}}}'
        q2, x0, S2, S3, q3 = (f'{SM}\\dfrac{{1}}{{{OD}^{{2}}}}', '0', '\\dfrac{\\pi^{2}}{8}', '\\dfrac{\\pi^{4}}{96}', f'{SM}\\dfrac{{1}}{{{OD}^{{4}}}}')
        s2 = dm(f'0 = {fs(F(k, 2))} - \\dfrac{{{4 * k}}}{{\\pi}}{q2}')
        L = [f"{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} x^{{2}}\\,dx = {fs(F(2 * k * k, 3), 'π^2')}", f"\\dfrac{{a_{{0}}^{{2}}}}{{2}} + {SN}a_{{n}}^{{2}} = {fs(F(k * k, 2), 'π^2')} + \\dfrac{{{16 * k * k}}}{{\\pi^{{2}}}}{q3}"]
        eq = f"\\dfrac{{{16 * k * k}}}{{\\pi^{{2}}}}{q3} = {fs(F(2 * k * k, 3), 'π^2')} - {fs(F(k * k, 2), 'π^2')} = {fs(F(k * k, 6), 'π^2')}"
        near = ['\\dfrac{\\pi^{4}}{90}', '\\dfrac{\\pi^{4}}{48}', '\\dfrac{\\pi^{2}}{96}']
    elif kind in ('sq', 'sq0'):
        f = f'{K}x^{{2}}'
        s1 = [lead, 'まず' + dm(f"a_{{0}} = {cof}\\int_{{0}}^{{\\pi}} x^{{2}}\\,dx = {cof} \\cdot \\dfrac{{\\pi^{{3}}}}{{3}} = {fs(F(2 * k, 3), 'π^2')}") + '$n \\geqq 1$ のとき，部分積分をくり返して' + dm(f'a_{{n}} = {cof}\\int_{{0}}^{{\\pi}} x^{{2}}\\cos nx\\,dx = {cof}\\left(\\left[\\dfrac{{x^{{2}}\\sin nx}}{{n}}\\right]_{{0}}^{{\\pi}} - \\dfrac{{2}}{{n}}\\int_{{0}}^{{\\pi}} x\\sin nx\\,dx\\right)') + dm(f'= -\\dfrac{{{4 * k}}}{{n\\pi}}\\left(\\left[-\\dfrac{{x\\cos nx}}{{n}}\\right]_{{0}}^{{\\pi}} + \\dfrac{{1}}{{n}}\\int_{{0}}^{{\\pi}} \\cos nx\\,dx\\right) = -\\dfrac{{{4 * k}}}{{n\\pi}} \\cdot \\left(-\\dfrac{{\\pi\\cos n\\pi}}{{n}}\\right) = \\dfrac{{{4 * k}(-1)^{{n}}}}{{n^{{2}}}}')]
        ser = f"{fs(F(k, 3), 'π^2')} + {4 * k}{SN}\\dfrac{{(-1)^{{n}}}}{{n^{{2}}}}\\cos nx"
        q3, S3 = (f'{SN}\\dfrac{{1}}{{n^{{4}}}}', '\\dfrac{\\pi^{4}}{90}')
        if kind == 'sq':
            q2, x0, S2 = (f'{SN}\\dfrac{{1}}{{n^{{2}}}}', P, '\\dfrac{\\pi^{2}}{6}')
            s2 = '$\\cos n\\pi = (-1)^{n}$ で，$(-1)^{n} \\cdot (-1)^{n} = 1$ なので' + dm(f"{K}\\pi^{{2}} = {fs(F(k, 3), 'π^2')} + {4 * k}{q2}")
        else:
            q2, x0, S2 = (f'{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n^{{2}}}}', '0', '\\dfrac{\\pi^{2}}{12}')
            s2 = '$(-1)^{n} = -(-1)^{n - 1}$ なので' + dm(f"0 = {fs(F(k, 3), 'π^2')} - {4 * k}{q2}")
        L = [f"{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} x^{{4}}\\,dx = {fs(F(2 * k * k, 5), 'π^4')}", f"\\dfrac{{a_{{0}}^{{2}}}}{{2}} + {SN}a_{{n}}^{{2}} = {fs(F(2 * k * k, 9), 'π^4')} + {16 * k * k}{q3}"]
        eq = f"{16 * k * k}{q3} = {fs(F(2 * k * k, 5), 'π^4')} - {fs(F(2 * k * k, 9), 'π^4')} = {fs(F(8 * k * k, 45), 'π^4')}"
        near = ['\\dfrac{\\pi^{4}}{96}', '\\dfrac{\\pi^{4}}{45}', '\\dfrac{\\pi^{2}}{90}']
    elif kind == 'saw':
        f = f'{K}x'
        s1 = [lead, '部分積分より' + dm(f'b_{{n}} = {cof}\\int_{{0}}^{{\\pi}} x\\sin nx\\,dx = {cof}\\left(\\left[-\\dfrac{{x\\cos nx}}{{n}}\\right]_{{0}}^{{\\pi}} + \\dfrac{{1}}{{n}}\\int_{{0}}^{{\\pi}} \\cos nx\\,dx\\right)') + dm(f'= {cof} \\cdot \\left(-\\dfrac{{\\pi\\cos n\\pi}}{{n}}\\right) = \\dfrac{{{2 * k}(-1)^{{n - 1}}}}{{n}}')]
        ser = f'{2 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n}}\\sin nx'
        q2, x0, S2, S3, q3 = (f'{SM}\\dfrac{{(-1)^{{m - 1}}}}{{2m - 1}}', half, '\\dfrac{\\pi}{4}', '\\dfrac{\\pi^{2}}{6}', f'{SN}\\dfrac{{1}}{{n^{{2}}}}')
        s2 = f'$n$ が偶数のとき $\\sin \\dfrac{{n\\pi}}{{2}} = 0$，$n = 2m - 1$ のとき $\\sin \\dfrac{{(2m - 1)\\pi}}{{2}} = (-1)^{{m - 1}}$，$(-1)^{{n - 1}} = 1$ なので' + dm(f'{fs(F(k, 2))} = {2 * k}{q2}')
        L = [f"{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} x^{{2}}\\,dx = {fs(F(2 * k * k, 3), 'π^2')}", f'{SN}b_{{n}}^{{2}} = {4 * k * k}{q3}']
        eq = f"{4 * k * k}{q3} = {fs(F(2 * k * k, 3), 'π^2')}"
        near = ['\\dfrac{\\pi^{2}}{8}', '\\dfrac{\\pi^{2}}{3}', '\\dfrac{\\pi^{2}}{12}']
    elif kind == 'cube':
        f = f'{K}x(\\pi^{{2}} - x^{{2}})' if k > 1 else 'x(\\pi^{2} - x^{2})'
        s1 = [lead, "$g(x) = \\pi^{2}x - x^{3}$ とおくと，$g(0) = g(\\pi) = 0$，$g'(x) = \\pi^{2} - 3x^{2}$，$g''(x) = -6x$ である．部分積分をくり返すと" + dm("\\int_{0}^{\\pi} g(x)\\sin nx\\,dx = \\left[-\\dfrac{g(x)\\cos nx}{n}\\right]_{0}^{\\pi} + \\dfrac{1}{n}\\int_{0}^{\\pi} g'(x)\\cos nx\\,dx = \\dfrac{1}{n}\\int_{0}^{\\pi} g'(x)\\cos nx\\,dx") + dm("= \\dfrac{1}{n}\\left(\\left[\\dfrac{g'(x)\\sin nx}{n}\\right]_{0}^{\\pi} - \\dfrac{1}{n}\\int_{0}^{\\pi} g''(x)\\sin nx\\,dx\\right) = \\dfrac{6}{n^{2}}\\int_{0}^{\\pi} x\\sin nx\\,dx") + dm('= \\dfrac{6}{n^{2}}\\left(\\left[-\\dfrac{x\\cos nx}{n}\\right]_{0}^{\\pi} + \\dfrac{1}{n}\\int_{0}^{\\pi} \\cos nx\\,dx\\right) = \\dfrac{6}{n^{2}} \\cdot \\dfrac{\\pi(-1)^{n - 1}}{n}'), 'よって' + dm(f'b_{{n}} = {cof} \\cdot \\dfrac{{6\\pi(-1)^{{n - 1}}}}{{n^{{3}}}} = \\dfrac{{{12 * k}(-1)^{{n - 1}}}}{{n^{{3}}}}')]
        ser = f'{12 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n^{{3}}}}\\sin nx'
        q2, x0, S2, S3, q3 = (f'{SM}\\dfrac{{(-1)^{{m - 1}}}}{{{OD}^{{3}}}}', half, '\\dfrac{\\pi^{3}}{32}', '\\dfrac{\\pi^{6}}{945}', f'{SN}\\dfrac{{1}}{{n^{{6}}}}')
        s2 = f"左辺は ${K}\\left(\\dfrac{{\\pi^{{3}}}}{{2}} - \\dfrac{{\\pi^{{3}}}}{{8}}\\right) = {fs(F(3 * k, 8), 'π^3')}$ である．$n$ が偶数のとき $\\sin \\dfrac{{n\\pi}}{{2}} = 0$，$n = 2m - 1$ のとき $\\sin \\dfrac{{(2m - 1)\\pi}}{{2}} = (-1)^{{m - 1}}$，$(-1)^{{n - 1}} = 1$ なので" + dm(f"{fs(F(3 * k, 8), 'π^3')} = {12 * k}{q2}")
        L = [f"{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} (\\pi^{{4}}x^{{2}} - 2\\pi^{{2}}x^{{4}} + x^{{6}})\\,dx = {2 * k * k}\\pi^{{6}}\\left(\\dfrac{{1}}{{3}} - \\dfrac{{2}}{{5}} + \\dfrac{{1}}{{7}}\\right) = {fs(F(16 * k * k, 105), 'π^6')}", f'{SN}b_{{n}}^{{2}} = {144 * k * k}{q3}']
        eq = f"{144 * k * k}{q3} = {fs(F(16 * k * k, 105), 'π^6')}"
        near = ['\\dfrac{\\pi^{6}}{960}', '\\dfrac{\\pi^{6}}{105}', '\\dfrac{\\pi^{4}}{90}']
    elif kind == 'odd':
        f = f'{K}x(\\pi - |x|)'
        s1 = [lead, '$0 \\leqq x \\leqq \\pi$ では $f(x) = ' + f"{(K + chr(40) if k > 1 else str())}\\pi x - x^{{2}}{(chr(41) if k > 1 else str())}$ である．$g(x) = \\pi x - x^{{2}}$ とおくと，$g(0) = g(\\pi) = 0$，$g'(x) = \\pi - 2x$，$g''(x) = -2$ なので，部分積分をくり返すと" + dm("\\int_{0}^{\\pi} g(x)\\sin nx\\,dx = \\left[-\\dfrac{g(x)\\cos nx}{n}\\right]_{0}^{\\pi} + \\dfrac{1}{n}\\int_{0}^{\\pi} g'(x)\\cos nx\\,dx = \\dfrac{1}{n}\\int_{0}^{\\pi} g'(x)\\cos nx\\,dx") + dm("= \\dfrac{1}{n}\\left(\\left[\\dfrac{g'(x)\\sin nx}{n}\\right]_{0}^{\\pi} + \\dfrac{2}{n}\\int_{0}^{\\pi} \\sin nx\\,dx\\right) = \\dfrac{2}{n^{2}}\\left[-\\dfrac{\\cos nx}{n}\\right]_{0}^{\\pi} = \\dfrac{2\\{1 - (-1)^{n}\\}}{n^{3}}"), 'よって' + dm(odd_even(f'\\dfrac{{{8 * k}}}{{\\pi n^{{3}}}}'))]
        ser = f'\\dfrac{{{8 * k}}}{{\\pi}}{SM}\\dfrac{{\\sin {OD}x}}{{{OD}^{{3}}}}'
        q2, x0, S2, S3, q3 = (f'{SM}\\dfrac{{(-1)^{{m - 1}}}}{{{OD}^{{3}}}}', half, '\\dfrac{\\pi^{3}}{32}', '\\dfrac{\\pi^{6}}{960}', f'{SM}\\dfrac{{1}}{{{OD}^{{6}}}}')
        s2 = '$\\sin \\dfrac{(2m - 1)\\pi}{2} = (-1)^{m - 1}$ なので' + dm(f"{fs(F(k, 4), 'π^2')} = \\dfrac{{{8 * k}}}{{\\pi}}{q2}")
        L = [f"{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} (\\pi^{{2}}x^{{2}} - 2\\pi x^{{3}} + x^{{4}})\\,dx = {2 * k * k}\\pi^{{4}}\\left(\\dfrac{{1}}{{3}} - \\dfrac{{1}}{{2}} + \\dfrac{{1}}{{5}}\\right) = {fs(F(k * k, 15), 'π^4')}", f'{SN}b_{{n}}^{{2}} = \\dfrac{{{64 * k * k}}}{{\\pi^{{2}}}}{q3}']
        eq = f"\\dfrac{{{64 * k * k}}}{{\\pi^{{2}}}}{q3} = {fs(F(k * k, 15), 'π^4')}"
        near = ['\\dfrac{\\pi^{6}}{945}', '\\dfrac{\\pi^{4}}{960}', '\\dfrac{\\pi^{6}}{480}']
    else:
        f = f'{K}|\\sin x|'
        s1 = [lead, 'まず' + dm(f'a_{{0}} = {cof}\\int_{{0}}^{{\\pi}} \\sin x\\,dx = {cof} \\cdot 2 = \\dfrac{{{4 * k}}}{{\\pi}}') + '$n \\geqq 2$ のとき，積を和に直す公式より' + dm(f'a_{{n}} = {cof}\\int_{{0}}^{{\\pi}} \\sin x\\cos nx\\,dx = {cof} \\cdot \\dfrac{{1}}{{2}}\\int_{{0}}^{{\\pi}} \\{{\\sin(n + 1)x - \\sin(n - 1)x\\}}\\,dx') + dm(f'= \\dfrac{{{ks(k) or 1}}}{{\\pi}}\\left[-\\dfrac{{\\cos(n + 1)x}}{{n + 1}} + \\dfrac{{\\cos(n - 1)x}}{{n - 1}}\\right]_{{0}}^{{\\pi}}'), '$n$ が奇数のとき，$\\cos(n \\pm 1)\\pi = 1$ なので $a_{n} = 0$ である．$n$ が偶数のとき，$\\cos(n \\pm 1)\\pi = -1$ なので' + dm(f'a_{{n}} = \\dfrac{{{ks(k) or 1}}}{{\\pi}}\\left(\\dfrac{{2}}{{n + 1}} - \\dfrac{{2}}{{n - 1}}\\right) = -\\dfrac{{{4 * k}}}{{\\pi(n^{{2}} - 1)}}') + f'$n = 1$ のときは，$\\displaystyle a_{{1}} = {cof}\\int_{{0}}^{{\\pi}} \\sin x\\cos x\\,dx = 0$ である．偶数を $n = 2m$ と書く．']
        dn = '(4m^{2} - 1)'
        ser = f'\\dfrac{{{2 * k}}}{{\\pi}} - \\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos 2mx}}{{4m^{{2}} - 1}}'
        q2, x0, S2, S3, q3 = (f'{SM}\\dfrac{{1}}{{4m^{{2}} - 1}}', '0', '\\dfrac{1}{2}', '\\dfrac{\\pi^{2} - 8}{16}', f'{SM}\\dfrac{{1}}{{{dn}^{{2}}}}')
        s2 = dm(f'0 = \\dfrac{{{2 * k}}}{{\\pi}} - \\dfrac{{{4 * k}}}{{\\pi}}{q2}')
        L = [f'{Msq} = \\dfrac{{{2 * k * k}}}{{\\pi}}\\int_{{0}}^{{\\pi}} \\sin^{{2}} x\\,dx = \\dfrac{{{2 * k * k}}}{{\\pi}} \\cdot \\dfrac{{\\pi}}{{2}} = {k * k}', f'\\dfrac{{a_{{0}}^{{2}}}}{{2}} + {SN}a_{{n}}^{{2}} = \\dfrac{{{8 * k * k}}}{{\\pi^{{2}}}} + \\dfrac{{{16 * k * k}}}{{\\pi^{{2}}}}{q3}']
        eq = f"\\dfrac{{{16 * k * k}}}{{\\pi^{{2}}}}{q3} = {k * k} - \\dfrac{{{8 * k * k}}}{{\\pi^{{2}}}} = \\dfrac{{{ks(k * k)}{('(' if k > 1 else '')}\\pi^{{2}} - 8{(')' if k > 1 else '')}}}{{\\pi^{{2}}}}"
        near = ['\\dfrac{\\pi^{2} - 4}{16}', '\\dfrac{\\pi^{2}}{16}', '\\dfrac{8 - \\pi^{2}}{16}']
    fixp = lambda s: s.replace('π^', '\\pi^').replace('\\pi^2', '\\pi^{2}').replace('\\pi^3', '\\pi^{3}').replace('\\pi^4', '\\pi^{4}').replace('\\pi^6', '\\pi^{6}')
    rg = '-\\pi < x < \\pi' if kind == 'saw' else '-\\pi \\leqq x \\leqq \\pi'
    st = f'周期 $2\\pi$ の関数 $f(x)$ を，${rg}$ で $f(x) = {f}$ と定める．$f(x)$ のフーリエ級数を' + dm('\\dfrac{a_{0}}{2} + \\sum_{n=1}^{\\infty} (a_{n}\\cos nx + b_{n}\\sin nx)') + 'とする．' + BR + '(1) $f(x)$ のフーリエ級数を求めよ．' + BR + f'(2) (1) の結果で $x = {x0}$ として，$\\displaystyle {q2}$ の値を求めよ．' + BR + f'(3) パーセバルの等式 $\\displaystyle {Msq} = \\dfrac{{a_{{0}}^{{2}}}}{{2}} + \\sum_{{n=1}}^{{\\infty}} (a_{{n}}^{{2}} + b_{{n}}^{{2}})$ を用いて，$\\displaystyle {q3}$ の値を求めよ．'
    fx0 = f'f\\left({x0}\\right)' if 'frac' in x0 else f'f({x0})'
    end = '$x = \\pi$ でも $f(x)$ は連続' if kind == 'sq' else f'$f(x)$ は $x = {x0}$ で連続'
    sol = ['(1) ' + s1[0], *s1[1:], ('したがって' + dm(f'f(x) \\sim {ser}')).replace('\\sim', '='), f'(2) {end}なので，フーリエ級数は ${fx0}$ に収束する．$x = {x0}$ を代入すると' + ('，' if s2.startswith(('$\\', '$(', '$n', '左')) else '') + s2 + 'よって' + dm(f'{q2} = {S2}'), '(3) 左辺を計算すると' + dm(L[0]) + '右辺は' + dm(L[1]) + 'なので' + dm(eq) + 'よって' + dm(f'{q3} = {S3}')]
    A = [fixp(ser), S2, S3]
    return mk('フーリエ級数と無限級数の和', '標準', fixp(st), an(*A), three(A, [(x, 'パーセバルの等式への代入を確かめよう．') for x in near]), ['(1) 偶関数か奇関数かを，はじめに調べる．'], [fixp(x) for x in sol], rng, {'kind': kind, 'k': k})

def g_force(rng):
    kind, k, w2 = (rng.choice(['sq', 'saw', 'tri']), rng.choice([1, 2, 3, 5]), rng.choice([2, 3, 5, 6, 7, 8, 10, 11, 12, 24, 26]))
    K = ks(k)
    if kind == 'sq':
        cn = lambda n: F(1, n) if n % 2 else F(0)
        ft = f'$-\\pi < t < 0$ で $f(t) = -{k}$，$0 < t < \\pi$ で $f(t) = {k}$'
        s1 = '$f(t)$ は奇関数なので $a_{0} = 0$，$a_{n} = 0$ で' + dm(f'b_{{n}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{\\pi}} {K}\\sin nt\\,dt = \\dfrac{{{2 * k}}}{{\\pi}}\\left[-\\dfrac{{\\cos nt}}{{n}}\\right]_{{0}}^{{\\pi}} = \\dfrac{{{2 * k}\\{{1 - (-1)^{{n}}\\}}}}{{n\\pi}}') + f'$n$ が偶数のとき $b_{{n}} = 0$，奇数のとき $b_{{n}} = \\dfrac{{{4 * k}}}{{n\\pi}}$ なので'
        ser = f'\\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\sin {OD}t}}{{2m - 1}}'
        yy = f'\\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\sin {OD}t}}{{{OD}\\{{{w2} - {OD}^{{2}}\\}}}}'
        amp, tg, con, C0 = ('\\dfrac{1}{n|' + str(w2) + ' - n^{2}|}', 'sin', None, f'\\dfrac{{{4 * k}}}{{\\pi}}')
        nn = '奇数の $n$'
        bad = [f'\\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\sin {OD}t}}{{{OD}\\{{{w2} + {OD}^{{2}}\\}}}}', f'\\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\sin {OD}t}}{{{w2} - {OD}^{{2}}}}']
    elif kind == 'saw':
        cn = lambda n: F(1, n)
        ft = f'$-\\pi < t < \\pi$ で $f(t) = {K}t$'
        s1 = '$f(t)$ は奇関数なので $a_{0} = 0$，$a_{n} = 0$ で' + dm(f'b_{{n}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{\\pi}} {K}t\\sin nt\\,dt = \\dfrac{{{2 * k}}}{{\\pi}}\\left(\\left[-\\dfrac{{t\\cos nt}}{{n}}\\right]_{{0}}^{{\\pi}} + \\dfrac{{1}}{{n}}\\int_{{0}}^{{\\pi}} \\cos nt\\,dt\\right) = \\dfrac{{{2 * k}(-1)^{{n - 1}}}}{{n}}') + 'よって'
        ser = f'{2 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n}}\\sin nt'
        yy = f'{2 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n({w2} - n^{{2}})}}\\sin nt'
        amp, tg, con, C0 = ('\\dfrac{1}{n|' + str(w2) + ' - n^{2}|}', 'sin', None, str(2 * k))
        nn = '$n = 1,\\ 2,\\ 3,\\ \\cdots$'
        bad = [f'{2 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{n({w2} + n^{{2}})}}\\sin nt', f'{2 * k}{SN}\\dfrac{{(-1)^{{n - 1}}}}{{{w2} - n^{{2}}}}\\sin nt']
    else:
        cn = lambda n: F(1, n * n) if n % 2 else F(0)
        ft = f'$-\\pi \\leqq t \\leqq \\pi$ で $f(t) = {K}|t|$'
        s1 = '$f(t)$ は偶関数なので $b_{n} = 0$ で' + dm(f'a_{{0}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{\\pi}} {K}t\\,dt = {fs(k)}') + dm(f'a_{{n}} = \\dfrac{{2}}{{\\pi}}\\int_{{0}}^{{\\pi}} {K}t\\cos nt\\,dt = \\dfrac{{{2 * k}}}{{\\pi}}\\left(\\left[\\dfrac{{t\\sin nt}}{{n}}\\right]_{{0}}^{{\\pi}} - \\dfrac{{1}}{{n}}\\int_{{0}}^{{\\pi}} \\sin nt\\,dt\\right) = \\dfrac{{{2 * k}\\{{(-1)^{{n}} - 1\\}}}}{{\\pi n^{{2}}}}') + f'$n$ が偶数のとき $a_{{n}} = 0$，奇数のとき $a_{{n}} = -\\dfrac{{{4 * k}}}{{\\pi n^{{2}}}}$ なので'
        ser = f'{fs(F(k, 2))} - \\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos {OD}t}}{{{OD}^{{2}}}}'
        con = fs(F(k, 2 * w2))
        yy = f'{con} - \\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos {OD}t}}{{{OD}^{{2}}\\{{{w2} - {OD}^{{2}}\\}}}}'
        amp, tg, C0 = ('\\dfrac{1}{n^{2}|' + str(w2) + ' - n^{2}|}', 'cos', f'\\dfrac{{{4 * k}}}{{\\pi}}')
        nn = '奇数の $n$'
        bad = [f'{con} - \\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos {OD}t}}{{{OD}^{{2}}\\{{{w2} + {OD}^{{2}}\\}}}}', f'-\\dfrac{{{4 * k}}}{{\\pi}}{SM}\\dfrac{{\\cos {OD}t}}{{{OD}^{{2}}\\{{{w2} - {OD}^{{2}}\\}}}}']
    am = sorted(((cn(n) / abs(w2 - n * n), n) for n in range(1, 30)), reverse=True)
    if am[0][0] < am[1][0] * F(13, 10):
        raise Retry
    nmax = am[0][1]
    lst = [n for n in range(1, 40) if cn(n)][:max(3, (nmax + 1) // (1 if kind == 'saw' else 2) + 1)]
    vals = '，'.join((f'$n = {n}$ のとき ${dfr(cn(n) / abs(w2 - n * n))}$' for n in lst))
    eqn = f"y'' + {w2}y"
    st = f'周期 $2\\pi$ の関数 $f(t)$ を，{ft} と定める．微分方程式' + dm(f'{eqn} = f(t)\\quad \\cdots (*)') + f'の，周期 $2\\pi$ の解を，フーリエ級数を用いて求める．無限級数は，項別に微分してよいものとする．' + BR + '(1) $f(t)$ のフーリエ級数を求めよ．' + BR + f'(2) $n$ を正の整数とする．微分方程式 ${eqn} = \\{tg} nt$ の，周期 $2\\pi$ の解を求めよ．' + BR + f'(3) (*) の周期 $2\\pi$ の解をフーリエ級数で表せ．また，$\\{tg} nt$ の係数の絶対値が最も大きくなる $n$ を求めよ．'
    sol = ['(1) ' + s1 + dm(f'f(t) = {ser}'), f"(2) 右辺が $\\{tg} nt$ で，左辺に $y'$ がないので，$y = A\\{tg} nt$ とおく．$y'' = -n^{{2}}A\\{tg} nt$ なので，代入すると" + dm(f'({w2} - n^{{2}})A\\{tg} nt = \\{tg} nt') + f'${w2}$ は整数の2乗ではないので，${w2} - n^{{2}} \\neq 0$ である．よって' + dm(f'y = \\dfrac{{1}}{{{w2} - n^{{2}}}}\\{tg} nt') + f'${eqn} = 0$ の解 $C_{{1}}\\cos\\sqrt{{{w2}}}\\,t + C_{{2}}\\sin\\sqrt{{{w2}}}\\,t$ は，$C_{{1}} = C_{{2}} = 0$ のとき以外は周期 $2\\pi$ にならないので，周期 $2\\pi$ の解はこれだけである．', f'(3) (*) は線形なので，$f(t)$ の各項に対する解を加えればよい．(2) より，$\\{tg} nt$ の項は $\\dfrac{{1}}{{{w2} - n^{{2}}}}$ 倍になる．' + (f'定数項 ${fs(F(k, 2))}$ に対する解は，定数 ${con}$ である．' if con else '') + 'よって' + dm(f'y = {yy}'), f'$\\{tg} nt$ の係数の絶対値は，{nn} に対して，$\\displaystyle {amp}$ に比例する．' + vals + f' で，これより大きい $n$ では，分母が大きくなるので，さらに小さい．よって，最も大きいのは' + dm(f'n = {nmax}') + f'のときである．(参考) $n^{{2}}$ が ${w2}$ に近い項ほど，大きくなりやすい．これが共振の考え方である．']
    A = [ser, f'y = \\dfrac{{1}}{{{w2} - n^{{2}}}}\\{tg} nt', f'y = {yy},\\ n = {nmax}']
    return mk('周期的な外力とフーリエ級数', '標準', st, an(*A), three(A, [(f'y = {x},\\ n = {nmax}', "$y''$ の符号と，(2) の係数を確かめよう．") for x in bad] + [(f'y = {yy},\\ n = {nmax + 2}', '$n^{2}$ が近いだけでなく，$f(t)$ の係数の大きさも考える．')]), ['(3) 右辺の項ごとに解を求めて，加える．'], sol, rng, {'kind': kind, 'k': k, 'w2': w2, 'n': nmax})

def g_trans(rng):
    kind = rng.choice(['pulse', 'pulse', 'exp', 'exp', 'tri'])
    a = rng.randint(1, 5)
    au, I0 = (co(a, 'u'), '\\int_{0}^{\\infty} ')
    if kind == 'pulse':
        b = rng.choice([x for x in range(0, 8) if x <= a + 2])
        fd = f'$f(x) = \\left\\{{\\begin{{array}}{{ll}} 1 & (|x| \\leqq {a}) \\\\ 0 & (|x| > {a}) \\end{{array}}\\right.$'
        FF = f'\\dfrac{{2\\sin {au}}}{{u}}'
        s1 = f'$u \\neq 0$ のとき' + dm(f"F(u) = \\int_{{-{a}}}^{{{a}}} e^{{-iux}}\\,dx = \\left[-\\dfrac{{e^{{-iux}}}}{{iu}}\\right]_{{-{a}}}^{{{a}}} = \\dfrac{{e^{{{co(a, 'iu')}}} - e^{{{co(-a, 'iu')}}}}}{{iu}} = {FF}") + f'最後の変形では，オイラーの公式から得られる $e^{{i\\theta}} - e^{{-i\\theta}} = 2i\\sin\\theta$ を使った．($u = 0$ のときは $F(0) = {2 * a}$ で，$u \\to 0$ の極限と一致する．)'
        cb = f'\\sin {au}' + (f"\\cos {co(b, 'u')}" if b else '')
        q2 = f'{I0}\\dfrac{{{cb}}}{{u}}\\,du'
        val = F(1) if b < a else F(1, 2) if b == a else F(0)
        r2 = fs(val / 2)
        s2 = [f'(2) 反転公式で $x = {b}$ とする．' + (f'$|{b}| < {a}$ で，$f(x)$ は $x = {b}$ で連続なので，左辺は $f({b}) = 1$ である．' if b < a else f'$x = {b}$ は $f(x)$ の不連続点なので，左辺は，左右からの極限の平均 $\\dfrac{{1 + 0}}{{2}} = \\dfrac{{1}}{{2}}$ になる．' if b == a else f'${b} > {a}$ で，$f(x)$ は $x = {b}$ で連続なので，左辺は $f({b}) = 0$ である．') + dm(f'{dfr(val)} = \\dfrac{{1}}{{2\\pi}}\\int_{{-\\infty}}^{{\\infty}} {FF}' + (f"e^{{{co(b, 'iu')}}}" if b else '') + '\\,du'), (f"$e^{{{co(b, 'iu')}}} = \\cos {co(b, 'u')} + i\\sin {co(b, 'u')}$ で，$\\dfrac{{\\sin {au}}}{{u}}$ は偶関数なので，$\\sin {co(b, 'u')}$ をかけた部分は奇関数になり，積分は $0$ である．" if b else '') + '残りは偶関数の積分なので' + dm(f'{dfr(val)} = \\dfrac{{1}}{{2\\pi}} \\cdot 2 \\cdot 2{q2} = \\dfrac{{2}}{{\\pi}}{q2}') + 'よって' + dm(f'{q2} = {r2}')]
        q3 = f'{I0}\\dfrac{{\\sin^{{2}} {au}}}{{u^{{2}}}}\\,du'
        r3 = fs(F(a, 2))
        s3 = dm(f'\\int_{{-\\infty}}^{{\\infty}} |f(x)|^{{2}}\\,dx = \\int_{{-{a}}}^{{{a}}} dx = {2 * a}') + dm(f'\\int_{{-\\infty}}^{{\\infty}} |F(u)|^{{2}}\\,du = \\int_{{-\\infty}}^{{\\infty}} \\dfrac{{4\\sin^{{2}} {au}}}{{u^{{2}}}}\\,du = 8{q3}') + 'パーセバルの等式より' + dm(f'8{q3} = 2\\pi \\cdot {2 * a}')
        near = [fs(F(a)), fs(F(a, 4)), fs(F(1, 2 * a)), fs(F(3 * a, 2))]
        meta = {'kind': kind, 'a': a, 'b': b, 'v': (float(val) * math.pi / 2, a * math.pi / 2)}
    elif kind == 'exp':
        b = rng.randint(1, 4)
        fd = f"$f(x) = e^{{-{co(a, '|x|')}}}$"
        FF = f'\\dfrac{{{2 * a}}}{{u^{{2}} + {a * a}}}'
        A_, B_ = (f'({a} - iu)', f'({a} + iu)')
        s1 = f'積分を $x < 0$ と $x \\geqq 0$ に分けると' + dm(f"F(u) = \\int_{{-\\infty}}^{{0}} e^{{{co(a, 'x')}}}e^{{-iux}}\\,dx + \\int_{{0}}^{{\\infty}} e^{{{co(-a, 'x')}}}e^{{-iux}}\\,dx = \\int_{{-\\infty}}^{{0}} e^{{{A_}x}}\\,dx + \\int_{{0}}^{{\\infty}} e^{{-{B_}x}}\\,dx") + dm(f'= \\left[\\dfrac{{e^{{{A_}x}}}}{{{A_[1:-1]}}}\\right]_{{-\\infty}}^{{0}} + \\left[-\\dfrac{{e^{{-{B_}x}}}}{{{B_[1:-1]}}}\\right]_{{0}}^{{\\infty}} = \\dfrac{{1}}{{{A_[1:-1]}}} + \\dfrac{{1}}{{{B_[1:-1]}}} = {FF}')
        q2 = f"{I0}\\dfrac{{\\cos {co(b, 'u')}}}{{u^{{2}} + {a * a}}}\\,du"
        r2 = f'{fs(F(1, 2 * a))}e^{{-{a * b}}}' if a * b > 1 else f'{fs(F(1, 2 * a))}e^{{-1}}'
        s2 = [f'(2) $f(x)$ はすべての点で連続なので，反転公式で $x = {b}$ とすると' + dm(f"e^{{-{a * b}}} = \\dfrac{{1}}{{2\\pi}}\\int_{{-\\infty}}^{{\\infty}} {FF}e^{{{co(b, 'iu')}}}\\,du"), f"$e^{{{co(b, 'iu')}}} = \\cos {co(b, 'u')} + i\\sin {co(b, 'u')}$ で，$\\sin {co(b, 'u')}$ をかけた部分は奇関数なので，積分は $0$ である．残りは偶関数の積分なので" + dm(f'e^{{-{a * b}}} = \\dfrac{{1}}{{2\\pi}} \\cdot 2 \\cdot {2 * a}{q2} = \\dfrac{{{2 * a}}}{{\\pi}}{q2}') + 'よって' + dm(f'{q2} = {r2}')]
        q3 = f'{I0}\\dfrac{{1}}{{(u^{{2}} + {a * a})^{{2}}}}\\,du'
        r3 = fs(F(1, 4 * a ** 3))
        s3 = dm(f'\\int_{{-\\infty}}^{{\\infty}} |f(x)|^{{2}}\\,dx = 2\\int_{{0}}^{{\\infty}} e^{{-{2 * a}x}}\\,dx = 2\\left[-\\dfrac{{e^{{-{2 * a}x}}}}{{{2 * a}}}\\right]_{{0}}^{{\\infty}} = {dfr(F(1, a))}') + dm(f'\\int_{{-\\infty}}^{{\\infty}} |F(u)|^{{2}}\\,du = \\int_{{-\\infty}}^{{\\infty}} \\dfrac{{{4 * a * a}}}{{(u^{{2}} + {a * a})^{{2}}}}\\,du = {8 * a * a}{q3}') + 'パーセバルの等式より' + dm(f'{8 * a * a}{q3} = 2\\pi \\cdot {dfr(F(1, a))} = {fs(F(2, a))}')
        near = [fs(F(1, 2 * a ** 3)), fs(F(1, 8 * a ** 3)), fs(F(1, 3 * a ** 3))]
        meta = {'kind': kind, 'a': a, 'b': b, 'v': (math.pi / 2 / a * math.exp(-a * b), math.pi / 4 / a ** 3)}
    else:
        b = rng.randint(0, a - 1)
        fd = f'$f(x) = \\left\\{{\\begin{{array}}{{ll}} {a} - |x| & (|x| \\leqq {a}) \\\\ 0 & (|x| > {a}) \\end{{array}}\\right.$'
        FF = f'\\dfrac{{2(1 - \\cos {au})}}{{u^{{2}}}}'
        s1 = '$f(x)$ は偶関数なので，$e^{-iux} = \\cos ux - i\\sin ux$ の $\\sin ux$ をかけた部分の積分は $0$ である．$u \\neq 0$ のとき' + dm(f'F(u) = 2\\int_{{0}}^{{{a}}} ({a} - x)\\cos ux\\,dx = 2\\left(\\left[\\dfrac{{({a} - x)\\sin ux}}{{u}}\\right]_{{0}}^{{{a}}} + \\dfrac{{1}}{{u}}\\int_{{0}}^{{{a}}} \\sin ux\\,dx\\right)') + dm(f'= \\dfrac{{2}}{{u}}\\left[-\\dfrac{{\\cos ux}}{{u}}\\right]_{{0}}^{{{a}}} = {FF}')
        cb = f'(1 - \\cos {au})' + (f"\\cos {co(b, 'u')}" if b else '')
        q2 = f'{I0}\\dfrac{{{(cb if b else cb[1:-1])}}}{{u^{{2}}}}\\,du'
        r2 = fs(F(a - b, 2))
        s2 = [f'(2) $f(x)$ はすべての点で連続なので，反転公式で $x = {b}$ とすると，$f({b}) = {a - b}$ より' + dm(f'{a - b} = \\dfrac{{1}}{{2\\pi}}\\int_{{-\\infty}}^{{\\infty}} {FF}' + (f"e^{{{co(b, 'iu')}}}" if b else '') + '\\,du'), (f"$e^{{{co(b, 'iu')}}} = \\cos {co(b, 'u')} + i\\sin {co(b, 'u')}$ で，$\\sin {co(b, 'u')}$ をかけた部分は奇関数なので，積分は $0$ である．残りは" if b else '右辺は') + '偶関数の積分なので' + dm(f'{a - b} = \\dfrac{{1}}{{2\\pi}} \\cdot 2 \\cdot 2{q2} = \\dfrac{{2}}{{\\pi}}{q2}') + 'よって' + dm(f'{q2} = {r2}')]
        q3 = f'{I0}\\dfrac{{(1 - \\cos {au})^{{2}}}}{{u^{{4}}}}\\,du'
        r3 = fs(F(a ** 3, 6))
        s3 = dm(f'\\int_{{-\\infty}}^{{\\infty}} |f(x)|^{{2}}\\,dx = 2\\int_{{0}}^{{{a}}} ({a} - x)^{{2}}\\,dx = 2\\left[-\\dfrac{{({a} - x)^{{3}}}}{{3}}\\right]_{{0}}^{{{a}}} = {dfr(F(2 * a ** 3, 3))}') + dm(f'\\int_{{-\\infty}}^{{\\infty}} |F(u)|^{{2}}\\,du = \\int_{{-\\infty}}^{{\\infty}} \\dfrac{{4(1 - \\cos {au})^{{2}}}}{{u^{{4}}}}\\,du = 8{q3}') + 'パーセバルの等式より' + dm(f'8{q3} = 2\\pi \\cdot {dfr(F(2 * a ** 3, 3))} = {fs(F(4 * a ** 3, 3))}')
        near = [fs(F(a ** 3, 3)), fs(F(a ** 3, 12)), fs(F(a ** 3, 2))]
        meta = {'kind': kind, 'a': a, 'b': b, 'v': (math.pi * (a - b) / 2, math.pi * a ** 3 / 6)}
    st = '関数 $f(x)$ のフーリエ変換を $\\displaystyle F(u) = \\int_{-\\infty}^{\\infty} f(x)e^{-iux}\\,dx$ とする．このとき，反転公式' + dm('f(x) = \\dfrac{1}{2\\pi}\\int_{-\\infty}^{\\infty} F(u)e^{iux}\\,du') + 'が成り立つ．ただし，$f(x)$ が不連続な点では，左辺を左右からの極限の平均におきかえる．また，広義積分は $\\displaystyle \\lim_{R \\to \\infty}\\int_{-R}^{R}$ の意味とする．さらに，パーセバルの等式' + dm('\\int_{-\\infty}^{\\infty} |F(u)|^{2}\\,du = 2\\pi\\int_{-\\infty}^{\\infty} |f(x)|^{2}\\,dx') + f'も成り立つ．{fd} について，次の問いに答えよ．' + BR + ('(1) $F(u)$ を求めよ．' if kind == 'exp' else '(1) $u \\neq 0$ のとき，$F(u)$ を求めよ．') + BR + f'(2) 反転公式を用いて，$\\displaystyle {q2}$ の値を求めよ．' + BR + f'(3) パーセバルの等式を用いて，$\\displaystyle {q3}$ の値を求めよ．'
    sol = ['(1) ' + s1, *s2, '(3) それぞれの積分を計算すると' + s3 + 'よって' + dm(f'{q3} = {r3}')]
    A = [f'F(u) = {FF}', r2, r3]
    return mk('フーリエ変換と広義積分の値', '標準', st, an(*A), three(A, [(x, '積分範囲を半分にしたときの2倍と，係数 $2\\pi$ を確かめよう．') for x in near]), ['(2) $e^{iux}$ を $\\cos$ と $\\sin$ に分け，偶関数と奇関数の性質を使う．'], sol, rng, meta)

def g_best(rng):
    kind, k = (rng.choice(['saw', 'step', 'sq', 'abs']), rng.randint(1, 5))
    K, kk = (ks(k), k * k)
    P2 = '\\pi^{%d}'
    E = lambda s: f'\\int_{{-\\pi}}^{{\\pi}} {s}\\,dx'
    if kind == 'saw':
        f, ap, t = (f'{K}x', 'p\\sin x + q\\sin 2x', ('\\sin x', '\\sin 2x'))
        I = [fs(2 * k), fs(-k)]
        s = [dm(f"{E(f'{K}x\\sin x')} = {2 * k}\\left[-x\\cos x + \\sin x\\right]_{{0}}^{{\\pi}} = {I[0]}") + dm(f"{E(f'{K}x\\sin 2x')} = {2 * k}\\left[-\\dfrac{{x\\cos 2x}}{{2}} + \\dfrac{{\\sin 2x}}{{4}}\\right]_{{0}}^{{\\pi}} = {I[1]}") + dm(f"{E(f'({K}x)^{{2}}' if k > 1 else 'x^{2}')} = {fs(F(2 * kk, 3), P2 % 3)}")]
        co_, V = ([str(2 * k), str(-k)], (F(2 * kk, 3), 3))
        mn = f'{fs(V[0], P2 % 3)} - {fs(5 * kk)}'
        sqs = f'\\pi(p - {2 * k})^{{2}} + \\pi(q + {k})^{{2}} + {mn}'
        why = f'-\\pi\\left({2 * k}^{{2}} + {k}^{{2}}\\right) = -{fs(5 * kk)}'
        ex = f'{fs(V[0], P2 % 3)} - 2p \\cdot {I[0]} - 2q \\cdot ({I[1]}) + \\pi p^{{2}} + \\pi q^{{2}}'
        near = [f'{fs(V[0], P2 % 3)} + {fs(5 * kk)}', f'{fs(V[0], P2 % 3)} - {fs(3 * kk)}', fs(V[0], P2 % 3)]
        num = 2 * kk * math.pi ** 3 / 3 - 5 * kk * math.pi
    elif kind == 'step':
        f = f'\\left\\{{\\begin{{array}}{{ll}} {k} & (0 < x \\leqq \\pi) \\\\ 0 & (x = 0) \\\\ -{k} & (-\\pi \\leqq x < 0) \\end{{array}}\\right.'
        ap, t = ('p\\sin x + q\\sin 3x', ('\\sin x', '\\sin 3x'))
        I = [str(4 * k), dfr(F(4 * k, 3))]
        s = ['$f(x)$ は奇関数なので，$f(x)\\sin x$，$f(x)\\sin 3x$ は偶関数である．' + dm(f"{E('f(x)\\sin x')} = {2 * k}\\int_{{0}}^{{\\pi}} \\sin x\\,dx = {2 * k}\\left[-\\cos x\\right]_{{0}}^{{\\pi}} = {I[0]}") + dm(f"{E('f(x)\\sin 3x')} = {2 * k}\\int_{{0}}^{{\\pi}} \\sin 3x\\,dx = {2 * k}\\left[-\\dfrac{{\\cos 3x}}{{3}}\\right]_{{0}}^{{\\pi}} = {I[1]}") + dm(f"{E('\\{f(x)\\}^{2}')} = {fs(2 * kk)}")]
        co_ = [f'\\dfrac{{{4 * k}}}{{\\pi}}', f'\\dfrac{{{4 * k}}}{{3\\pi}}']
        q = F(160 * kk, 9)
        mn = f"{fs(2 * kk)} - \\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}\\pi}}"
        sqs = f'\\pi\\left(p - {co_[0]}\\right)^{{2}} + \\pi\\left(q - {co_[1]}\\right)^{{2}} + {mn}'
        why = f"-\\pi\\left\\{{\\left({co_[0]}\\right)^{{2}} + \\left({co_[1]}\\right)^{{2}}\\right\\}} = -\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}\\pi}}"
        ex = f'{fs(2 * kk)} - 2p \\cdot {I[0]} - 2q \\cdot {I[1]} + \\pi p^{{2}} + \\pi q^{{2}}'
        near = [f'{fs(2 * kk)} - \\dfrac{{{16 * kk}}}{{\\pi}}', f"{fs(2 * kk)} + \\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}\\pi}}", fs(2 * kk)]
        num = 2 * kk * math.pi - 160 * kk / 9 / math.pi
    elif kind == 'sq':
        f, ap, t = (f'{K}x^{{2}}', 'p + q\\cos x + r\\cos 2x', ('\\cos x', '\\cos 2x'))
        I = [fs(F(2 * k, 3), P2 % 3), fs(-4 * k), fs(k)]
        s = [dm(f"{E(f'{K}x^{{2}}')} = {I[0]}") + dm(f"{E(f'{K}x^{{2}}\\cos x')} = {2 * k}\\left[x^{{2}}\\sin x + 2x\\cos x - 2\\sin x\\right]_{{0}}^{{\\pi}} = {I[1]}") + dm(f"{E(f'{K}x^{{2}}\\cos 2x')} = {2 * k}\\left[\\dfrac{{x^{{2}}\\sin 2x}}{{2}} + \\dfrac{{x\\cos 2x}}{{2}} - \\dfrac{{\\sin 2x}}{{4}}\\right]_{{0}}^{{\\pi}} = {I[2]}") + dm(f"{E(f'({K}x^{{2}})^{{2}}' if k > 1 else 'x^{4}')} = {fs(F(2 * kk, 5), P2 % 5)}")]
        co_ = [fs(F(k, 3), P2 % 2), str(-4 * k), str(k)]
        mn = f'{fs(F(8 * kk, 45), P2 % 5)} - {fs(17 * kk)}'
        sqs = f'2\\pi\\left(p - {co_[0]}\\right)^{{2}} + \\pi(q + {4 * k})^{{2}} + \\pi(r - {k})^{{2}} + {mn}'
        why = f'{fs(F(2 * kk, 5), P2 % 5)} - 2\\pi\\left({co_[0]}\\right)^{{2}} - \\pi\\left({4 * k}^{{2}} + {k}^{{2}}\\right) = {mn}'
        ex = f'{fs(F(2 * kk, 5), P2 % 5)} - 2p \\cdot {I[0]} - 2q \\cdot ({I[1]}) - 2r \\cdot {I[2]} + 2\\pi p^{{2}} + \\pi q^{{2}} + \\pi r^{{2}}'
        near = [f'{fs(F(2 * kk, 5), P2 % 5)} - {fs(17 * kk)}', f'{fs(F(8 * kk, 45), P2 % 5)} + {fs(17 * kk)}', f'{fs(F(8 * kk, 45), P2 % 5)} - {fs(16 * kk)}']
        num = 8 * kk * math.pi ** 5 / 45 - 17 * kk * math.pi
    else:
        f, ap, t = (f'{K}|x|', 'p + q\\cos x + r\\cos 3x', ('\\cos x', '\\cos 3x'))
        I = [fs(k, P2 % 2), str(-4 * k), dfr(F(-4 * k, 9))]
        s = ['$f(x)$ は偶関数なので，$0$ から $\\pi$ までの積分の2倍を計算すればよい．' + dm(f"{E(f'{K}|x|')} = {I[0]}") + dm(f"{E(f'{K}|x|\\cos x')} = {2 * k}\\left[x\\sin x + \\cos x\\right]_{{0}}^{{\\pi}} = {I[1]}") + dm(f"{E(f'{K}|x|\\cos 3x')} = {2 * k}\\left[\\dfrac{{x\\sin 3x}}{{3}} + \\dfrac{{\\cos 3x}}{{9}}\\right]_{{0}}^{{\\pi}} = {I[2]}") + dm(f"{E(f'({K}|x|)^{{2}}' if k > 1 else 'x^{2}')} = {fs(F(2 * kk, 3), P2 % 3)}")]
        q3 = F(4 * k, 9)
        w3 = f"\\dfrac{{{q3.numerator}}}{{{('' if q3.denominator == 1 else q3.denominator)}\\pi}}"
        co_ = [fs(F(k, 2)), f'-\\dfrac{{{4 * k}}}{{\\pi}}', '-' + w3]
        q = F(1312 * kk, 81)
        tail = f"\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}\\pi}}"
        mn = f'{fs(F(kk, 6), P2 % 3)} - {tail}'
        sqs = f'2\\pi\\left(p - {co_[0]}\\right)^{{2}} + \\pi\\left(q + \\dfrac{{{4 * k}}}{{\\pi}}\\right)^{{2}} + \\pi\\left(r + {w3}\\right)^{{2}} + {mn}'
        why = f'{fs(F(2 * kk, 3), P2 % 3)} - 2\\pi\\left({co_[0]}\\right)^{{2}} - \\pi\\left\\{{\\left(\\dfrac{{{4 * k}}}{{\\pi}}\\right)^{{2}} + \\left({w3}\\right)^{{2}}\\right\\}} = {mn}'
        ex = f'{fs(F(2 * kk, 3), P2 % 3)} - 2p \\cdot {I[0]} - 2q \\cdot ({I[1]}) - 2r \\cdot \\left({I[2]}\\right) + 2\\pi p^{{2}} + \\pi q^{{2}} + \\pi r^{{2}}'
        near = [f'{fs(F(2 * kk, 3), P2 % 3)} - {tail}', f'{fs(F(kk, 6), P2 % 3)} + {tail}', f'{fs(F(kk, 6), P2 % 3)} - \\dfrac{{{16 * kk}}}{{\\pi}}']
        num = kk * math.pi ** 3 / 6 - 1312 * kk / 81 / math.pi
    vs = 'pqr'[:len(co_)]
    vsj = '，'.join((f'${v}$' for v in vs))
    tri = 'sin' if kind in ('saw', 'step') else 'cos'
    Jd = f'J = \\int_{{-\\pi}}^{{\\pi}} \\left\\{{f(x) - ({ap})\\right\\}}^{{2}}\\,dx'
    st = f'$-\\pi \\leqq x \\leqq \\pi$ で $f(x) = {f}$ とする．$f(x)$ を ${ap}$ で近似するとき，誤差の大きさを' + dm(Jd) + f'で測る．$J$ を最小にする定数 {vsj} を求めたい．' + BR + f'(1) $m$，$n$ を異なる正の整数とするとき，$\\displaystyle \\int_{{-\\pi}}^{{\\pi}} \\{tri} mx\\,\\{tri} nx\\,dx$ と $\\displaystyle \\int_{{-\\pi}}^{{\\pi}} \\{tri}^{{2}} nx\\,dx$ の値を求めよ．' + BR + f'(2) $J$ を最小にする {vsj} の値を求めよ．' + BR + '(3) $J$ の最小値を求めよ．'
    sg = '-' if tri == 'sin' else '+'
    prod = f'\\dfrac{{1}}{{2}}\\{{\\cos(m - n)x {sg} \\cos(m + n)x\\}}'
    cst = '' if tri == 'sin' else 'また，$\\displaystyle \\int_{-\\pi}^{\\pi} \\cos nx\\,dx = 0$，$\\displaystyle \\int_{-\\pi}^{\\pi} dx = 2\\pi$ である．'
    sol = [f'(1) 積を和に直す公式より，$m \\neq n$ のとき' + dm(f'\\int_{{-\\pi}}^{{\\pi}} \\{tri} mx\\,\\{tri} nx\\,dx = \\int_{{-\\pi}}^{{\\pi}} {prod}\\,dx') + dm(f'= \\dfrac{{1}}{{2}}\\left[\\dfrac{{\\sin(m - n)x}}{{m - n}} {sg} \\dfrac{{\\sin(m + n)x}}{{m + n}}\\right]_{{-\\pi}}^{{\\pi}} = 0') + dm(f'\\int_{{-\\pi}}^{{\\pi}} \\{tri}^{{2}} nx\\,dx = \\int_{{-\\pi}}^{{\\pi}} \\dfrac{{1 {sg} \\cos 2nx}}{{2}}\\,dx = \\pi') + cst, '(2) $J$ を展開するために必要な積分を計算する．' + s[0], '(1) より，異なる関数どうしの積の積分は $0$ なので，$J$ を展開すると' + dm(f'J = {ex}') + f'{vsj} のそれぞれについて平方完成すると' + dm(f'J = {sqs}'), '2乗の部分は $0$ 以上なので，$J$ が最小になるのは' + dm(',\\quad '.join((f'{v} = {c}' for v, c in zip(vs, co_)))) + 'のときである．(これは，$f(x)$ のフーリエ係数と同じ値である．)', '(3) (2) の式で，2乗の部分が $0$ になるときの値なので，最小値は' + dm(mn) + ('である．定数の部分は，次のように計算した．' + dm(why) if why else '')]
    A = ['0,\\ \\pi', ',\\ '.join((f'{v} = {c}' for v, c in zip(vs, co_))), mn]
    return mk('三角関数による最良の近似', '標準', st, an(*A), three(A, [(x, '平方完成の計算を確かめよう．') for x in near]), [f'(2) $J$ を {vsj} の2次式に直して，平方完成する．'], sol, rng, {'kind': kind, 'k': k, 'min': num})

def cz(re, im):
    if im == 0:
        return dfr(re)
    i = 'i' if im == 1 else '-i' if im == -1 else dfr(im) + 'i'
    return i if re == 0 else add(dfr(re), i)

def czm(re, im, s):
    if im == 0:
        return co(re, s) if re else ''
    t = cz(re, im)
    return (f'({t})' if re else t) + s

def g_harm(rng):
    c0 = nz(rng, -3, 4)
    if rng.random() < 0.6:
        p, q, r, s = (nz(rng, -2, 3), nz(rng, -2, 3), rng.randint(-3, 4), rng.randint(-3, 4))
        if (r, s) == (0, 0):
            raise Retry
        a, b = (-3 * q, -3 * p)
        lin = [co(r, 'x') if r else '', co(s, 'y') if s else '']
        u = add(co(p, 'x^{3}'), 'ax^{2}y', 'bxy^{2}', co(q, 'y^{3}'), *lin)
        U = add(co(p, 'x^{3}'), co(a, 'x^{2}y'), co(b, 'xy^{2}'), co(q, 'y^{3}'), *lin)
        cond = ''
        uxx, uyy = (add(co(6 * p, 'x'), '2ay'), add('2bx', co(6 * q, 'y')))
        eq = dm(f"\\dfrac{{\\partial^{{2}} u}}{{\\partial x^{{2}}}} + \\dfrac{{\\partial^{{2}} u}}{{\\partial y^{{2}}}} = ({uxx}) + ({uyy}) = {add(f'({add(str(6 * p), chr(50) + chr(98))})x', f'({add(chr(50) + chr(97), str(6 * q))})y')}") + 'これがすべての点で $0$ になるのは' + dm(f"{add(str(6 * p), '2b')} = 0,\\qquad {add('2a', str(6 * q))} = 0") + 'のときなので' + dm(f'a = {a},\\quad b = {b}')
        ux = add(co(3 * p, 'x^{2}'), co(2 * a, 'xy'), co(b, 'y^{2}'), str(r) if r else '')
        uy = add(co(a, 'x^{2}'), co(2 * b, 'xy'), co(3 * q, 'y^{2}'), str(s) if s else '')
        iv = add(co(3 * p, 'x^{2}y'), co(a, 'xy^{2}'), co(F(b, 3), 'y^{3}'), co(r, 'y') if r else '')
        vx = add(co(6 * p, 'xy'), co(a, 'y^{2}'))
        gx, gp = (add(co(-a, 'x^{2}'), str(-s) if s else ''), add(co(F(-a, 3), 'x^{3}'), co(-s, 'x') if s else ''))
        muy = add(co(-a, 'x^{2}'), co(-2 * b, 'xy'), co(-3 * q, 'y^{2}'), str(-s) if s else '')
        v = add(iv, gp, str(c0))
        f = add(czm(p, q, 'z^{3}'), czm(r, -s, 'z'), cz(0, c0))
        fx = add(co(p, 'x^{3}'), co(r, 'x') if r else '') + f" + i\\left({add(co(q, 'x^{3}'), co(-s, 'x') if s else '', str(c0))}\\right)"
        z0, w = ('1 + i', (-6 * q + r, 6 * p - s))
        fd = f"f'(z) = {add(czm(3 * p, 3 * q, 'z^{2}'), cz(r, -s))}"
        s3 = f'$z = 1 + i$ のとき，$z^{{2}} = (1 + i)^{{2}} = 2i$ なので' + dm(f"f'(1 + i) = {add('(' + cz(3 * p, 3 * q) + ')' + ' ' + chr(92) + 'cdot 2i', cz(r, -s))} = {cz(*w)}")
        ab = f'a = {a},\\ b = {b}'
        meta = {'kind': 'cub', 'p': (p, q, r, s, c0), 'w': w}
        wrong = [cz(w[0], -w[1]) if w[1] else cz(w[0] + 1, 1), cz(w[0] + 2 * s + 1, w[1]), cz(w[0], w[1] + 2)]
    else:
        k, m, p, q = (nz(rng, -3, 4), rng.randint(1, 4), nz(rng, -3, 3), rng.randint(-3, 4))
        e, my = (f"e^{{{co(m, 'x')}}}", co(m, 'y'))
        lin = co(q, 'x') if q else ''
        u = add(co(k, e) + '\\cos ay', co(p, 'x^{2}'), 'by^{2}', lin)
        U = add(co(k, e) + f'\\cos {my}', co(p, 'x^{2}'), co(-p, 'y^{2}'), lin)
        cond = 'ただし，$a > 0$ とする．'
        uxx, uyy = (add(co(k * m * m, e) + '\\cos ay', str(2 * p)), add(co(-k, 'a^{2}') + e + '\\cos ay', '2b'))
        eq = dm(f"\\dfrac{{\\partial^{{2}} u}}{{\\partial x^{{2}}}} + \\dfrac{{\\partial^{{2}} u}}{{\\partial y^{{2}}}} = \\left({uxx}\\right) + \\left({uyy}\\right) = {co(k, f'({m * m} - a^{{2}})')}{e}\\cos ay{add('@', str(2 * p))[1:]} + 2b") + 'これがすべての点で $0$ になるのは' + dm(f"{m * m} - a^{{2}} = 0,\\qquad {add(str(2 * p), '2b')} = 0") + 'のときである．$a > 0$ なので' + dm(f'a = {m},\\quad b = {-p}')
        ux = add(co(k * m, e) + f'\\cos {my}', co(2 * p, 'x'), str(q) if q else '')
        uy = add(co(-k * m, e) + f'\\sin {my}', co(-2 * p, 'y'))
        iv = add(co(k, e) + f'\\sin {my}', co(2 * p, 'xy'), co(q, 'y') if q else '')
        vx = add(co(k * m, e) + f'\\sin {my}', co(2 * p, 'y'))
        muy, gx, gp = (vx, '0', '')
        v = add(iv, str(c0))
        ez = f"e^{{{co(m, 'z')}}}"
        f = add(co(k, ez), co(p, 'z^{2}'), co(q, 'z') if q else '', cz(0, c0))
        fx = add(co(k, e), co(p, 'x^{2}'), lin, cz(0, c0))
        z0 = fs(F(1, m), '\\pi i')
        w = (-k * m + q, F(2 * p, m))
        W = add(str(w[0]) if w[0] else '', fs(w[1], '\\pi i'))
        fd = f"f'(z) = {add(co(k * m, ez), co(2 * p, 'z'), str(q) if q else '')}"
        s3 = f'$z = {z0}$ のとき，${ez} = e^{{\\pi i}} = -1$ なので' + dm(f"f'\\left({z0}\\right) = {add(f'{k * m} \\cdot (-1)', f'{2 * p} \\cdot {z0}', str(q) if q else '')} = {W}")
        ab = f'a = {m},\\ b = {-p}'
        meta = {'kind': 'exp', 'p': (k, m, p, q, c0), 'w': (w[0], float(w[1]) * math.pi)}
        wrong = [add(str(k * m + q) if k * m + q else '', fs(w[1], '\\pi i')), add(str(w[0]) if w[0] else '', fs(-w[1], '\\pi i')), add(str(w[0] + 1) if w[0] + 1 else '', fs(w[1], '\\pi i'))]
    W = W if meta['kind'] == 'exp' else cz(*w)
    fpz = f"f'\\left({z0}\\right)" if 'dfrac' in z0 else f"f'({z0})"
    st = f'$a$，$b$ を実数の定数とし，$z = x + yi$ とする．関数' + dm(f'u(x,\\ y) = {u}') + f'が調和関数である，つまり $\\dfrac{{\\partial^{{2}} u}}{{\\partial x^{{2}}}} + \\dfrac{{\\partial^{{2}} u}}{{\\partial y^{{2}}}} = 0$ をみたすとする．{cond}' + BR + '(1) $a$，$b$ の値を求めよ．' + BR + f'(2) $f(z) = u(x,\\ y) + iv(x,\\ y)$ が正則関数になるような実数値関数 $v(x,\\ y)$ のうち，$v(0,\\ 0) = {c0}$ をみたすものを求めよ．' + BR + f'(3) (2) の $f(z)$ を $z$ の式で表し，${fpz}$ の値を求めよ．'
    pdv = lambda a_, b_: f'\\dfrac{{\\partial {a_}}}{{\\partial {b_}}}'
    sol = ['(1) 2回ずつ偏微分して加えると' + eq, f'(2) (1) より' + dm(f'u = {U}') + 'である．$f(z)$ が正則なので，コーシー・リーマンの関係式が成り立つ．' + dm(f"{pdv('v', 'y')} = {pdv('u', 'x')} = {ux}\\quad \\cdots \\text{{①}}") + dm(f"{pdv('v', 'x')} = -{pdv('u', 'y')} = {muy}\\quad \\cdots \\text{{②}}"), '①を $y$ で積分する．$x$ は定数とみるので，積分定数は $x$ の関数 $g(x)$ になる．' + dm(f"v = {add(iv, 'g(x)')}") + 'これを $x$ で偏微分して，②とくらべると' + dm(f"{vx} + g'(x) = {muy}") + 'よって' + dm(f"g'(x) = {gx}") + dm(f"g(x) = {add(gp, 'C')}") + f'$v(0,\\ 0) = {c0}$ より $C = {c0}$ なので' + dm(f'v = {v}'), '(3) $f(z)$ は正則関数なので，$y = 0$ とおいて $x$ だけの式を求め，$x$ を $z$ におきかえればよい．' + dm(f'f(x) = u(x,\\ 0) + iv(x,\\ 0) = {fx}') + 'なので' + dm(f'f(z) = {f}'), 'これを微分すると' + dm(fd) + s3]
    A = [ab, f'v = {v}', f'f(z) = {f},\\ {fpz} = {W}']
    return mk('調和関数になる条件と正則関数', '標準', st, an(*A), three(A, [(f'f(z) = {f},\\ {fpz} = {x}', "$f'(z)$ への代入を確かめよう．") for x in wrong + ['0', '1']]), ['(2) コーシー・リーマンの関係式を使う．', '(3) $y = 0$ とおくと，$f(x)$ の形がわかる．'], sol, rng, meta)

def pwt(A, a, e):
    if a == 1:
        return str(A)
    t = f'{pn(a)}^{{{e}}}'
    return t if A == 1 else f'-{t}' if A == -1 else f'{A} \\cdot {t}'

def lnz(a):
    return 'z' if a == 0 else f"z {('-' if a > 0 else '+')} {abs(a)}"

def pfr(A, den):
    return ('-' if A < 0 else '') + f'\\dfrac{{{abs(A)}}}{{{den}}}'

def g_laurent(rng):
    a, b = (nz(rng, -3, 3), nz(rng, -5, 5))
    A, B = (nz(rng, -3, 3), nz(rng, -3, 3))
    if abs(a) >= abs(b):
        raise Retry
    n1, n0 = (A + B, -(A * b + B * a))
    if n0 == 0 and n1 == 0 or abs(n0) > 12 or math.gcd(n1, n0) != 1:
        raise Retry
    num = add(co(n1, 'z') if n1 else '', str(n0) if n0 else '')
    fz = f'\\dfrac{{{num}}}{{({lnz(a)})({lnz(b)})}}'
    S = '\\sum_{n=0}^{\\infty} '
    ra, rb = (abs(a), abs(b))
    R1, R2 = (F(ra + rb, 2), rb + rng.randint(1, 2))
    zz = lambda c, base: f"{('-' if c < 0 else '+')} {base}"
    T = lambda t, neg=False: t
    inn = f'\\dfrac{{z^{{n}}}}{{{pn(b)}^{{n + 1}}}}'
    s_a = lambda: f"{S}\\dfrac{{{pwt(A, a, 'n')}}}{{z^{{n + 1}}}}"
    s_b_in = co(-B, S + inn) if abs(B) != 1 else ('-' if B > 0 else '') + S + inn
    ring_ = add(s_a(), s_b_in)
    two_ = add(pwt(A, a, 'n'), pwt(B, b, 'n'))
    out = f'{S}\\dfrac{{{two_}}}{{z^{{n + 1}}}}'
    I1, I2 = (fs(2 * A, '\\pi i'), fs(2 * (A + B), '\\pi i'))
    st = f'$f(z) = {fz}$ について，次の問いに答えよ．' + BR + '(1) $f(z)$ を部分分数に分解せよ．' + BR + f'(2) 次のそれぞれの範囲で，$f(z)$ を $z = 0$ を中心とするローラン級数に展開せよ．' + BR + f'\u3000(ア) ${ra} < |z| < {rb}$\u3000\u3000(イ) $|z| > {rb}$' + BR + f"(3) (2) の結果を用いて，$\\displaystyle \\int_{{|z| = {dfr(R1).replace('dfrac', 'frac')}}} f(z)\\,dz$ と $\\displaystyle \\int_{{|z| = {R2}}} f(z)\\,dz$ を求めよ．ただし，円は反時計回りに1周する．"
    frac1 = lambda a_: f"\\dfrac{{1}}{{1 {('-' if a_ > 0 else '+')} \\dfrac{{{abs(a_)}}}{{z}}}}"
    pf = add(pfr(A, lnz(a)), pfr(B, lnz(b)))
    geo = lambda a_, C: dm(f"{pfr(C, lnz(a_))} = {pfr(C, 'z')} \\cdot {frac1(a_)} = {pfr(C, 'z')}{S}\\left({('-' if a_ < 0 else '')}\\dfrac{{{abs(a_)}}}{{z}}\\right)^{{n}} = {S}\\dfrac{{{pwt(C, a_, 'n')}}}{{z^{{n + 1}}}}")
    sol = [f'(1) $\\dfrac{{A}}{{{lnz(a)}}} + \\dfrac{{B}}{{{lnz(b)}}}$ とおいて，両辺に $({lnz(a)})({lnz(b)})$ をかけると' + dm(f'{num} = A({lnz(b)}) + B({lnz(a)})') + f"$z = {a}$ を代入すると ${n1 * a + n0} = {co(a - b, 'A')}$，$z = {b}$ を代入すると ${n1 * b + n0} = {co(b - a, 'B')}$ なので，$A = {A}$，$B = {B}$ である．よって" + dm(f'f(z) = {pf}'), '(2) $|w| < 1$ のとき $\\displaystyle \\dfrac{1}{1 - w} = \\sum_{n=0}^{\\infty} w^{n}$ であることを使う．$|z|$ の範囲に合わせて，絶対値が $1$ より小さい $w$ をつくる．', f'(ア) ${ra} < |z|$ より $\\left|\\dfrac{{{a}}}{{z}}\\right| < 1$ なので' + geo(a, A) + f'$|z| < {rb}$ より $\\left|\\dfrac{{z}}{{{b}}}\\right| < 1$ なので' + dm(f"{pfr(B, lnz(b))} = {pfr(-B if b > 0 else B, abs(b))} \\cdot \\dfrac{{1}}{{1 {('-' if b > 0 else '+')} \\dfrac{{z}}{{{abs(b)}}}}} = {pfr(-B if b > 0 else B, abs(b))}{S}\\left({('-' if b < 0 else '')}\\dfrac{{z}}{{{abs(b)}}}\\right)^{{n}} = {s_b_in}") + 'よって' + dm(f'f(z) = {ring_}'), f'(イ) $|z| > {rb}$ のとき，${ra} < |z|$ も成り立つので，$\\dfrac{{1}}{{{lnz(a)}}}$ の項は (ア) と同じ式になる．$\\left|\\dfrac{{{b}}}{{z}}\\right| < 1$ なので' + geo(b, B) + 'よって' + dm(f'f(z) = {out}'), f'(3) ローラン級数を項別に積分すると，$\\dfrac{{1}}{{z}}$ の項だけが残り，$\\displaystyle \\int_{{|z| = r}} \\dfrac{{1}}{{z}}\\,dz = 2\\pi i$ である．つまり，積分の値は，$\\dfrac{{1}}{{z}}$ の係数の $2\\pi i$ 倍になる．', f'円 $|z| = {dfr(R1)}$ は (ア) の範囲にある．$\\dfrac{{1}}{{z}}$ の係数は，$n = 0$ の項から ${A}$ なので' + dm(f"\\int_{{|z| = {dfr(R1).replace('dfrac', 'frac')}}} f(z)\\,dz = 2\\pi i \\cdot {pn(A)} = {I1}") + f'円 $|z| = {R2}$ は (イ) の範囲にある．$\\dfrac{{1}}{{z}}$ の係数は ${A} + {pn(B)} = {A + B}$ なので' + dm(f'\\int_{{|z| = {R2}}} f(z)\\,dz = 2\\pi i \\cdot {pn(A + B)} = {I2}')]
    An = [pf, f'\\text{{(ア)}}\\ {ring_},\\ \\ \\text{{(イ)}}\\ {out}', f'{I1},\\ {I2}']
    return mk('領域ごとのローラン展開と複素積分', '標準', st, an(*An), three(An, [(f'{I2},\\ {I1}', '円が，どちらの範囲にあるかを確かめよう．'), (f'{I1},\\ {I1}', '(イ) の範囲では，$\\dfrac{1}{z}$ の係数が変わる．'), (f"{fs(-2 * A, chr(92) + 'pi i')},\\ {I2}", '符号を確かめよう．'), (f"{fs(2 * A + 1, chr(92) + 'pi i')},\\ {I2}", '計算を確かめよう．')]), ['(2) (ア) では $\\dfrac{a}{z}$ の形と $\\dfrac{z}{b}$ の形を使い分ける．'], sol, rng, {'a': a, 'b': b, 'A': A, 'B': B, 'R': (float(R1), R2)})

def rdi(q):
    q = F(q)
    return ('-' if q < 0 else '') + f"\\dfrac{{{abs(q.numerator)}}}{{{('' if q.denominator == 1 else q.denominator)}i}}"

def g_semi(rng):
    kind = rng.choice(['two', 'twox', 'dbl', 'cos', 'cos'])
    a = rng.randint(1, 4)
    b = rng.randint(1, 5)
    ai = co(a, 'i')
    den = lambda v, c: f'({v}^{{2}} + {c * c})'
    CR = '\\int_{C_{R}} f(z)\\,dz'
    if kind in ('two', 'twox'):
        if a >= b:
            raise Retry
        bi, x2 = (co(b, 'i'), kind == 'twox')
        nz_ = 'z^{2}' if x2 else '1'
        f = f"\\dfrac{{{nz_}}}{{{den('z', a)}{den('z', b)}}}"
        g = f.replace('z', 'x')
        D = b * b - a * a
        r1, r2 = (F(-a, 2 * D), F(b, 2 * D)) if x2 else (F(1, 2 * a * D), F(-1, 2 * b * D))
        pol_ = f'上半平面にある極は $z = {ai}$，${bi}$ で，どちらも1位の極である．'
        lim = lambda c, d, r: dm(f"\\mathrm{{Res}}[f,\\ {co(c, 'i')}] = \\lim_{{z \\to {co(c, 'i')}}} (z - {co(c, 'i')})f(z) = \\lim_{{z \\to {co(c, 'i')}}} \\dfrac{{{nz_}}}{{(z + {co(c, 'i')}){den('z', d)}}} = \\dfrac{{{(-c * c if x2 else 1)}}}{{{2 * c}i \\cdot {pn(d * d - c * c)}}} = {rdi(r)}")
        s1 = pol_ + lim(a, b, r1) + lim(b, a, r2)
        a1 = f'\\mathrm{{Res}}[f,\\ {ai}] = {rdi(r1)},\\ \\mathrm{{Res}}[f,\\ {bi}] = {rdi(r2)}'
        tot = r1 + r2
        s2 = f'三角不等式より $|z^{{2}} + {a * a}| \\geqq R^{{2}} - {a * a}$，$|z^{{2}} + {b * b}| \\geqq R^{{2}} - {b * b}$' + ('，$|z^{2}| = R^{2}$' if x2 else '') + ' である．'
        bd, mid = (f"\\dfrac{{{('R^{2}' if x2 else '1')}}}{{(R^{{2}} - {a * a})(R^{{2}} - {b * b})}}", b)
        val, num = (fs(2 * tot), 2 * float(tot) * math.pi)
        sm = f'{rdi(r1)} + \\left({rdi(r2)}\\right)' if r2 < 0 else f'{rdi(r1)} + {rdi(r2)}'
        near = [fs(tot), fs(4 * tot), fs(2 * abs(r1))]
    elif kind == 'dbl':
        bi = None
        f = f"\\dfrac{{1}}{{{den('z', a)}^{{2}}}}"
        g = f.replace('z', 'x')
        tot = F(1, 4 * a ** 3)
        s1 = f'上半平面にある極は $z = {ai}$ で，$f(z) = \\dfrac{{1}}{{(z - {ai})^{{2}}(z + {ai})^{{2}}}}$ なので，2位の極である．' + dm(f'\\mathrm{{Res}}[f,\\ {ai}] = \\lim_{{z \\to {ai}}} \\dfrac{{d}}{{dz}}\\left\\{{(z - {ai})^{{2}}f(z)\\right\\}} = \\lim_{{z \\to {ai}}} \\dfrac{{d}}{{dz}}\\dfrac{{1}}{{(z + {ai})^{{2}}}}') + dm(f'= \\lim_{{z \\to {ai}}} \\dfrac{{-2}}{{(z + {ai})^{{3}}}} = \\dfrac{{-2}}{{({2 * a}i)^{{3}}}} = \\dfrac{{-2}}{{-{8 * a ** 3}i}} = {rdi(tot)}')
        a1 = f'\\mathrm{{Res}}[f,\\ {ai}] = {rdi(tot)}'
        s2 = f'三角不等式より $|z^{{2}} + {a * a}| \\geqq R^{{2}} - {a * a}$ である．'
        bd, mid, sm = (f'\\dfrac{{1}}{{(R^{{2}} - {a * a})^{{2}}}}', a, rdi(tot))
        val, num = (fs(2 * tot), 2 * float(tot) * math.pi)
        near = [fs(tot), fs(4 * tot), fs(F(1, a))]
    else:
        m = b
        f = f"\\dfrac{{e^{{{co(m, 'iz')}}}}}{{z^{{2}} + {a * a}}}"
        g = f"\\dfrac{{\\cos {co(m, 'x')}}}{{x^{{2}} + {a * a}}}"
        ee = f'e^{{-{m * a}}}'
        r_ = f'\\dfrac{{{ee}}}{{{2 * a}i}}'
        s1 = f'上半平面にある極は $z = {ai}$ で，1位の極である．' + dm(f"\\mathrm{{Res}}[f,\\ {ai}] = \\lim_{{z \\to {ai}}} (z - {ai})f(z) = \\lim_{{z \\to {ai}}} \\dfrac{{e^{{{co(m, 'iz')}}}}}{{z + {ai}}} = {r_}") + f"ここで，${co(m, 'i')} \\cdot {ai} = -{m * a}$ を使った．"
        a1 = f'\\mathrm{{Res}}[f,\\ {ai}] = {r_}'
        s2 = f"$z = x + yi$ とすると，$C_{{R}}$ の上では $y \\geqq 0$ なので，$|e^{{{co(m, 'iz')}}}| = e^{{-{co(m, 'y')}}} \\leqq 1$ である．また，三角不等式より $|z^{{2}} + {a * a}| \\geqq R^{{2}} - {a * a}$ である．"
        bd, mid, sm = (f'\\dfrac{{1}}{{R^{{2}} - {a * a}}}', a, r_)
        val, num = (fs(F(1, a)) + ee if a > 1 else f'\\pi {ee}', math.pi / a * math.exp(-m * a))
        near = [fs(F(1, 2 * a)) + ee, fs(F(1, a)), (fs(F(1, a)) if a > 1 else '\\pi ') + f'e^{{{m * a}}}']
    I = f'\\int_{{-\\infty}}^{{\\infty}} {g}\\,dx'
    st = f'$f(z) = {f}$ とする．$R > {mid}$ とし，原点を中心とする半径 $R$ の円の上半分を，$R$ から $-R$ まで反時計回りに進む曲線を $C_{{R}}$ とする．' + BR + '(1) 上半平面($z$ の虚部が正の部分)にある $f(z)$ の極と，そこでの留数を求めよ．' + BR + f'(2) $R \\to \\infty$ のとき，$\\displaystyle {CR} \\to 0$ となることを示せ．' + BR + f'(3) $\\displaystyle {I}$ の値を求めよ．'
    bR = bd.replace('\\dfrac{1}', '\\dfrac{\\pi R}').replace('\\dfrac{R^{2}}', '\\dfrac{\\pi R^{3}}')
    fx = f.replace('z', 'x')
    last = dm(f"{CR.replace('C_{R}', 'C_{R}')} + \\int_{{-R}}^{{R}} {fx}\\,dx = 2\\pi i\\left({sm}\\right)" if kind in ('two', 'twox') else f'{CR} + \\int_{{-R}}^{{R}} {fx}\\,dx = 2\\pi i \\cdot {sm}')
    sol = ['(1) ' + s1, '(2) $C_{R}$ の上では $|z| = R$ である．' + s2 + 'よって，$C_{R}$ の上で' + dm(f'|f(z)| \\leqq {bd}') + '$C_{R}$ の長さは $\\pi R$ なので' + dm(f'\\left|{CR}\\right| \\leqq {bd} \\cdot \\pi R = {bR}') + '$R \\to \\infty$ のとき，右辺は $0$ に近づく(分母の次数のほうが大きい)．よって' + dm(f'\\lim_{{R \\to \\infty}} {CR} = 0'), f'(3) 実軸上の線分($-R$ から $R$ まで)と $C_{{R}}$ をつないだ閉曲線を考える．$R > {mid}$ なので，(1) の極はすべてこの閉曲線の内側にある．留数定理より' + last, '$R \\to \\infty$ とすると，(2) より $C_{R}$ に沿う積分は $0$ に近づくので' + dm(f'\\int_{{-\\infty}}^{{\\infty}} {fx}\\,dx = {val}') + ('' if kind != 'cos' else f"$e^{{{co(m, 'ix')}}} = \\cos {co(m, 'x')} + i\\sin {co(m, 'x')}$ なので，両辺の実部をくらべて" + dm(f'{I} = {val}'))]
    A = [a1, val]
    J = lambda v: f'(1)\\ {a1},\\quad (3)\\ {v}'
    out = []
    for v in near + [fs(F(7, 3))]:
        if v != val and v not in out:
            out.append(v)
    return mk('半円の積分路と実積分', '標準', st, J(val), [(J(v), '$2\\pi i$ をかけたかを確かめよう．') for v in out[:3]], ['(2) $\\left|\\int_{C} f(z)\\,dz\\right| \\leqq$ ($|f(z)|$ の最大値) $\\times$ ($C$ の長さ) を使う．'], sol, rng, {'kind': kind, 'a': a, 'b': b, 'num': num, 'poles': [a] + ([b] if kind in ('two', 'twox') else [])})

def f_semi(m):
    g = G(W=5, H=3)
    g.line((-1.35, 0), (1.35, 0)).line((0, -0.2), (0, 1.3)).circ((0, 0), 1, 0, 180, color='blue').line((-1, 0), (1, 0), color='blue')
    g.vec((0.75, 0.661), (-0.1, 0.113)).vec((-0.3, 0), (0.25, 0))
    k = 0.62 / max(m['poles'])
    for p in m['poles']:
        g.dot((0, p * k), f"{co(p, 'i')}", 'right')
    return g.text((1, 0), 'R', 'below').text((-1, 0), '-R', 'below').text((0.8, 0.75), 'C_{R}', 'above right').text((0, 0), 'O', 'below left')

SIN = {(3, 1): (3, F(1, 2)), (3, 2): (3, F(1, 2)), (4, 1): (2, F(1, 2)), (4, 3): (2, F(1, 2)), (6, 1): (1, F(1, 2)), (6, 5): (1, F(1, 2))}

def g_sector(rng):
    n, m = rng.choice(list(SIN))
    a = rng.choice([1, 1, 2, 3])
    an_ = a ** n
    if an_ > 800 or a ** (n - m) > 100:
        raise Retry
    r, h = SIN[n, m]
    q = F(2, n * r * a ** (n - m))
    sq = '' if r == 1 else f'\\sqrt{{{r}}}'
    pf = lambda x: fs(x, sq + '\\pi')
    val, sn = (pf(q), f'\\dfrac{{{sq or 1}}}{{2}}')
    top = '1' if m == 1 else 'z' if m == 2 else f'z^{{{m - 1}}}'
    f = f'\\dfrac{{{top}}}{{z^{{{n}}} + {an_}}}'
    fx = f.replace('z', 'x')
    ang = lambda c: fs(F(c, n), '\\pi i').replace('dfrac', 'frac')
    th = fs(F(2, n))
    z0 = ('' if a == 1 else str(a)) + f'e^{{{ang(1)}}}'
    I = f'\\int_{{0}}^{{\\infty}} {fx}\\,dx'
    res = '-' + dfr(F(1, n * a ** (n - m))) + f'e^{{{ang(m)}}}' if n * a ** (n - m) > 1 else f'-e^{{{ang(m)}}}'
    st = f'$f(z) = {f}$ とし，$\\displaystyle I = {I}$ とする．$R > {a}$ とし，次の3つをつないだ閉曲線を $C$ とする．' + BR + '\u3000$C_{1}$:原点から $R$ までの線分' + BR + f'\u3000$C_{{2}}$:原点を中心とする半径 $R$ の円の，偏角が $0$ から ${th}$ までの弧' + BR + f'\u3000$C_{{3}}$:$Re^{{{ang(2)}}}$ から原点までの線分' + BR + f'(1) $C$ の内側にある $f(z)$ の極は $z = {z0}$ だけであることを示し，そこでの留数を求めよ．' + BR + f'(2) $R \\to \\infty$ のとき，$\\displaystyle \\int_{{C_{{3}}}} f(z)\\,dz \\to -e^{{{ang(2 * m)}}}I$ となることを示せ．' + BR + '(3) $I$ の値を求めよ．'
    lh = f'\\dfrac{{{top}}}{{{n}z^{{{n - 1}}}}}'
    dz = f'e^{{{ang(2)}}}'
    top_r = '' if m == 1 else f'r' if m == 2 else f'r^{{{m - 1}}}'
    e_t = '' if m == 1 else f'e^{{{ang(2 * (m - 1))}}}'
    s2 = f'$C_{{3}}$ の逆向きを $z = re^{{{ang(2)}}}$ $(0 \\leqq r \\leqq R)$ と表す．$dz = {dz}\\,dr$ で，$z^{{{n}}} = r^{{{n}}}e^{{2\\pi i}} = r^{{{n}}}$ なので' + dm(f'\\int_{{C_{{3}}}} f(z)\\,dz = -\\int_{{0}}^{{R}} \\dfrac{{{top_r + e_t or 1}}}{{r^{{{n}}} + {an_}}} \\cdot {dz}\\,dr') + dm(f'= -e^{{{ang(2 * m)}}}\\int_{{0}}^{{R}} \\dfrac{{{top_r or 1}}}{{r^{{{n}}} + {an_}}}\\,dr')
    bd = f"\\dfrac{{{('1' if m == 1 else 'R' if m == 2 else f'R^{{{m - 1}}}')}}}{{R^{{{n}}} - {an_}}}"
    Rm = 'R' if m == 1 else f'R^{{{m}}}'
    sol = [f"(1) $z^{{{n}}} = -{an_} = {(an_ if an_ > 1 else '')}e^{{\\pi i}}$ の解は" + dm(f"z = {('' if a == 1 else a)}e^{{\\frac{{(2k + 1)\\pi i}}{{{n}}}}}\\quad ({('k = 0,' + chr(92) + ' 1,' + chr(92) + ' 2' if n == 3 else 'k = 0,' + chr(92) + ' 1,' + chr(92) + ' ' + chr(92) + 'cdots,' + chr(92) + f' {n - 1}')})") + f'で，偏角は ${fs(F(1, n))}$，${fs(F(3, n))}$，$\\cdots$ である．このうち，偏角が $0$ と ${th}$ の間にあるのは $k = 0$ のときだけで，$|z| = {a} < R$ である．よって，$C$ の内側にある極は $z = {z0}$ だけで，1位の極である．', f'$z_{{0}} = {z0}$ とおく．分母を微分すると ${n}z^{{{n - 1}}}$ なので' + dm(f'\\mathrm{{Res}}[f,\\ z_{{0}}] = ' + lh.replace('z', 'z_{0}') + f" = \\dfrac{{{('z_{0}' if m == 1 else f'z_{{0}}^{{{m}}}')}}}{{{n}z_{{0}}^{{{n}}}}}") + f'$z_{{0}}^{{{n}}} = -{an_}$ なので' + dm(f"\\mathrm{{Res}}[f,\\ z_{{0}}] = \\dfrac{{{(str(a ** m) if a > 1 else '') + f'e^{{{ang(m)}}}'}}}{{{n} \\cdot (-{an_})}} = {res}"), '(2) ' + s2 + '$R \\to \\infty$ とすると，右辺の積分は $I$ に近づく．よって' + dm(f'\\int_{{C_{{3}}}} f(z)\\,dz \\to -e^{{{ang(2 * m)}}}I'), f'(3) $C_{{2}}$ の上では $|z| = R$，$|z^{{{n}}} + {an_}| \\geqq R^{{{n}}} - {an_}$ で，$C_{{2}}$ の長さは ${th}R$ なので' + dm(f'\\left|\\int_{{C_{{2}}}} f(z)\\,dz\\right| \\leqq {bd} \\cdot {th}R = {th} \\cdot \\dfrac{{{Rm}}}{{R^{{{n}}} - {an_}}}') + '$R \\to \\infty$ のとき，右辺は $0$ に近づく．また，$C_{1}$ に沿う積分は $I$ に近づく．', '留数定理 $\\displaystyle \\int_{C} f(z)\\,dz = 2\\pi i\\,\\mathrm{Res}[f,\\ z_{0}]$ で $R \\to \\infty$ とすると' + dm(f'I - e^{{{ang(2 * m)}}}I = 2\\pi i \\cdot \\left({res}\\right)') + f'両辺を $e^{{{ang(m)}}}$ で割ると' + dm(f"\\left(e^{{-{ang(m)}}} - e^{{{ang(m)}}}\\right)I = -{fs(F(2, n * a ** (n - m)), chr(92) + 'pi i')}") + f'$e^{{i\\theta}} - e^{{-i\\theta}} = 2i\\sin\\theta$ なので' + dm(f"-2i\\sin {fs(F(m, n))} \\cdot I = -{fs(F(2, n * a ** (n - m)), chr(92) + 'pi i')}") + f'$\\sin {fs(F(m, n))} = {sn}$ なので' + dm(f'I = {val}')]
    J = lambda v: f'(1)\\ {res},\\quad (3)\\ I = {v}'
    return mk('扇形の積分路と実積分', '標準', st, J(val), [(J(pf(q * t)), '計算を確かめよう．') for t in (2, F(1, 2), F(3, 2))], [f'(2) $C_{{3}}$ の上では $z = re^{{{ang(2)}}}$ と表せる．', '(3) 円弧に沿う積分が $0$ に近づくことも示す．'], sol, rng, {'n': n, 'm': m, 'a': a, 'num': float(q) * math.sqrt(r) * math.pi})

def f_sector(m):
    t = 2 * math.pi / m['n']
    d = math.degrees(t)
    g = G(W=5, H=3.4)
    e = (math.cos(t), math.sin(t))
    g.line((min(-0.2, e[0] - 0.15), 0), (1.3, 0)).line((0, -0.2), (0, 1.25)).line((0, 0), (1, 0), color='blue').circ((0, 0), 1, 0, d, color='blue').line((0, 0), e, color='blue')
    g.vec((0.35, 0), (0.25, 0)).vec((0.65 * e[0], 0.65 * e[1]), (-0.25 * e[0], -0.25 * e[1]))
    h = 0.6 * t
    g.vec((math.cos(h), math.sin(h)), (-0.15 * math.sin(h), 0.15 * math.cos(h)))
    g.dot((0.6 * math.cos(t / 2), 0.6 * math.sin(t / 2)), 'z_{0}', 'right')
    return g.text((0.5, 0), 'C_{1}', 'below').text((math.cos(0.35 * t), math.sin(0.35 * t)), 'C_{2}', 'right').text((0.5 * e[0], 0.5 * e[1]), 'C_{3}', 'left').text((1, 0), 'R', 'below').text((0, 0), 'O', 'below left')

_f, _c = ('フーリエ解析', '複素関数')

FO = [PT('fk_series', 'フーリエ級数と無限級数の和', g_series, _f), PT('fk_force', '周期的な外力とフーリエ級数', often(g_force, 60), _f), PT('fk_trans', 'フーリエ変換と広義積分の値', g_trans, _f), PT('fk_best', '三角関数による最良の近似', g_best, _f)]

CX = with_answer_fig([PT('ck_harm', '調和関数になる条件と正則関数', often(g_harm, 60), _c), PT('ck_laurent', '領域ごとのローラン展開と複素積分', often(g_laurent, 200), _c), PT('ck_semi', '半円の積分路と実積分', often(g_semi, 60), _c), PT('ck_sector', '扇形の積分路と実積分', often(g_sector, 60), _c)], {'ck_semi': f_semi, 'ck_sector': f_sector})
