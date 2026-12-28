# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .ex_core import Retry
from .fig_kit import chart, with_answer_fig
from .hen_book2 import PT
from .hen_book4 import an, ex, fs
from .hen_book5 import three
from .la_mat import nz
from .lib_book import dfr, dm
from .lx_book import mk
from .ml_book import co, often, pn
from .ny_book import BR
from .vb_book import add


def pw(c, a, e='n'):
    if a == 1:
        return str(c)
    t = f'{pn(a)}^{{{e}}}'
    return t if c == 1 else f'-{t}' if c == -1 else f'{c} \\cdot {t}'

def over(t, d):
    return t if d == 1 else f'\\dfrac{{{t}}}{{{d}}}'

def lin(a, v='x'):
    return f"{v} {('-' if a > 0 else '+')} {abs(a)}"

def cases(*rows):
    return '\\left\\{\\begin{array}{ll} ' + ' \\\\[1ex] '.join((f'{a} & ({b})' for a, b in rows)) + ' \\end{array}\\right.'

def g_powrem(rng):
    a, b = sorted(rng.sample([-3, -2, -1, 1, 2, 3, 4], 2))
    c = rng.choice([-3, -2, 2, 3, 4])
    p, q, s = (rng.randint(1, 2), rng.randint(1, 2), rng.choice([1, -1]))
    N = [[s * p * q, -s * p * p], [s * q * q, -s * p * q]]
    A = [[c + N[0][0], N[0][1]], [N[1][0], c + N[1][1]]]
    d = b - a
    P = over(add(pw(1, b), '-' + pw(1, a)), d)
    qt = add(pw(b, a), pw(-a, b))
    Q = over(qt, d)
    R1 = (f'{P}\\,x + {Q}' if d > 1 else f'({P})x + {qt}') if not qt.startswith('-') or d > 1 else f'({P})x - {qt[1:]}' if d == 1 and ' ' not in qt else f'({P})x + ({qt})'
    cn1, cn = (pw(1, c, 'n - 1'), pw(1, c))
    R2 = f'n \\cdot {cn1}x - (n - 1) \\cdot {cn}'
    mt = lambda M: '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join((str(x) for x in r)) for r in M)) + ' \\end{pmatrix}'
    E = lambda i, j: add(str(c) if i == j else '', co(N[i][j], 'n'))
    An = f'{cn1}' + '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join((E(i, j) for j in range(2))) for i in range(2))) + ' \\end{pmatrix}'
    la, lb, lc = (lin(a), lin(b), lin(c))
    st = '$n$ を $2$ 以上の整数とする．次の問いに答えよ．' + BR + f'(1) $x^{{n}}$ を $({la})({lb})$ で割った余りを求めよ．' + BR + f'(2) $x^{{n}}$ を $({lc})^{{2}}$ で割った余りを求めよ．' + BR + f'(3) $A = {mt(A)}$ とし，$E$ を単位行列とする．$(A - {pn(c)}E)^{{2}} = O$ であることを確かめ，(2) の結果を用いて $A^{{n}}$ を求めよ．'
    e1, e2 = (f"{co(a, 'p')} + q = {pw(1, a)}", f"{co(b, 'p')} + q = {pw(1, b)}")
    sol = ['(1) 2次式で割った余りは1次以下なので，商を $Q(x)$，余りを $px + q$ とおくと' + dm(f'x^{{n}} = ({la})({lb})Q(x) + px + q') + f'$x = {a}$，$x = {b}$ を代入すると，右辺のはじめの項は $0$ になるので' + dm(e1 + ',\\qquad ' + e2), '2つの式の差をとると' + dm(f"{co(d, 'p')} = {add(pw(1, b), '-' + pw(1, a))}") + dm(f'p = {P}') + dm(f'q = {add(pw(1, a), co(-a, chr(112)))} = {Q}') + 'よって，余りは' + dm(R1), '(2) 商を $S(x)$，余りを $px + q$ とおくと' + dm(f'x^{{n}} = ({lc})^{{2}}S(x) + px + q\\quad \\cdots \\text{{①}}') + f'$x = {c}$ を代入すると' + dm(f"{co(c, 'p')} + q = {cn}") + f'これだけでは $p$，$q$ が決まらないので，①の両辺を $x$ で微分する．' + dm(f"nx^{{n - 1}} = 2({lc})S(x) + ({lc})^{{2}}S'(x) + p") + f'$x = {c}$ を代入すると' + dm(f'p = n \\cdot {cn1}'), 'したがって' + dm(f'q = {add(cn, co(-c, chr(112)))} = {cn} - n \\cdot {cn} = -(n - 1) \\cdot {cn}') + 'よって，余りは' + dm(R2), '(3) 実際に計算すると' + dm(f'A - {pn(c)}E = {mt(N)},\\qquad (A - {pn(c)}E)^{{2}} = {mt([[0, 0], [0, 0]])}') + '①の $x$ を $A$ に，定数 $q$ を $qE$ におきかえた式も成り立ち，はじめの項は $O$ になるので' + dm(f'A^{{n}} = pA + qE = n \\cdot {cn1}A - (n - 1) \\cdot {cn}E'), f"$A = {(c if c > 0 else f'({c})')}E + (A - {pn(c)}E)$ と分けて整理すると" + dm(f'A^{{n}} = {cn}E + n \\cdot {cn1}(A - {pn(c)}E) = {An}')]
    bad = [An.replace(cn1, cn, 1), f'{cn1}' + mt([[1, 0], [0, 1]]), f'{cn}' + mt(N)]
    return mk('整式の割り算の余りと行列の n 乗', '標準', st, an(R1, R2, f'A^{{n}} = {An}'), three([R1, R2, f'A^{{n}} = {An}'], [(f'A^{{n}} = {x}', '$n = 1$ を代入して，$A$ にもどるか確かめよう．') for x in bad]), ['(1) 余りを $px + q$ とおいて，割る式が $0$ になる $x$ の値を代入する．', '(2) 代入だけでは式が1つ足りない．両辺を微分した式も使う．'], sol, rng, {'a': a, 'b': b, 'c': c, 'A': A})

def g_induct(rng):
    kind = rng.choice(['xe', 'fr', 'log', 'div', 'ineq', 'ineq'])
    base, stp = ('[1] $n = 1$ のとき', '[2] $n = k$ のとき成り立つと仮定する．つまり')
    end = 'よって，$n = k + 1$ のときも成り立つ．[1]，[2] より，すべての自然数 $n$ について成り立つ．'
    if kind in ('xe', 'fr', 'log'):
        a = nz(rng, -4, 4)
        if a == 1 and kind == 'xe':
            raise Retry
        A = lambda e: pw(1, a, e)
        one = add('1', co(-a if kind == 'fr' else a, 'x'))
        aa = pn(a)
        if kind == 'xe':
            f = f"x{ex(a, 'x')}"
            E = ex(a, 'x')
            ds = [f"({add(co(a, 'x'), '1')}){E}", f"({add(co(a * a, 'x'), str(2 * a))}){E}", f"({add(co(a ** 3, 'x'), str(3 * a * a))}){E}"]
            G = lambda n, m: f"{A(m)}({add(co(a, 'x'), n)}){E}"
            gn = G('n', 'n - 1')
            s1 = '積の微分公式をくり返し使うと'
            s1b = f"これらは，順に ${G('1', '0')}$，${G('2', '1')}$，${G('3', '2')}$ と書ける(${aa}^{{0}} = 1$)．"
            chk = f"(右辺) $= {aa}^{{0}}({add(co(a, 'x'), '1')}){E} = {ds[0]}$ で，(1) の $y'$ と一致する．"
            step = dm(f"y^{{(k + 1)}} = \\dfrac{{d}}{{dx}}\\left\\{{{G('k', 'k - 1')}\\right\\}} = {A('k - 1')}\\left\\{{{co(a, E)} + ({add(co(a, 'x'), 'k')}) \\cdot {aa}{E}\\right\\}}") + dm(f"= {A('k')}({add(co(a, 'x'), 'k', '1')}){E}")
            v0 = f"n \\cdot {A('n - 1')}"
            bad = [f"n \\cdot {A('n')}", A('n - 1'), f"(n - 1) \\cdot {A('n - 1')}"]
        elif kind == 'fr':
            f = f'\\dfrac{{1}}{{{one}}}'
            G = lambda n, m: f"\\dfrac{{{n}!\\,{(A(n) if a != 1 else '')}}}{{({one})^{{{m}}}}}".replace('!\\,}', '!}')
            ds = [f'\\dfrac{{{c}}}{{({one})^{{{m}}}}}' for c, m in ((a, 2), (2 * a * a, 3), (6 * a ** 3, 4))]
            gn = G('n', 'n + 1')
            s1 = f'$y = ({one})^{{-1}}$ として微分をくり返すと'
            s1b = f'これらの分子は，順に $1! \\cdot {aa}$，$2! \\cdot {aa}^{{2}}$，$3! \\cdot {aa}^{{3}}$ と書ける．'
            chk = f"(右辺) $= {ds[0]}$ で，(1) の $y'$ と一致する．"
            step = dm(f"y^{{(k + 1)}} = \\dfrac{{d}}{{dx}}{G('k', 'k + 1')} = k!\\,{A('k')} \\cdot \\dfrac{{-(k + 1) \\cdot {pn(-a)}}}{{({one})^{{k + 2}}}}") + dm(f"= {G('(k + 1)', 'k + 2').replace(A('(k + 1)'), A('k + 1'))}")
            v0 = f"n!\\,{A('n')}" if a != 1 else 'n!'
            bad = [f"n \\cdot {A('n')}", f"(n - 1)!\\,{A('n')}", f"(n + 1)!\\,{A('n')}"]
        else:
            f = f'\\log({one})'
            ds = [f'\\dfrac{{{a}}}{{{one}}}', f'-\\dfrac{{{a * a}}}{{({one})^{{2}}}}', pf_(2 * a ** 3, f'({one})^{{3}}')]
            sgn = lambda e: f'(-1)^{{{e}}}'
            G = lambda n, m: f'\\dfrac{{{sgn(m)}({m})!\\,{A(n)}}}{{({one})^{{{n}}}}}' if a != 1 else f'\\dfrac{{{sgn(m)}({m})!}}{{({one})^{{{n}}}}}'
            gn = G('n', 'n - 1')
            s1 = '微分をくり返すと'
            s1b = f'これらの分子は，順に $0! \\cdot {aa}$，$-1! \\cdot {aa}^{{2}}$，$2! \\cdot {aa}^{{3}}$ と書ける($0! = 1$)．'
            chk = f"(右辺) $= {ds[0]}$ で，(1) の $y'$ と一致する．"
            step = dm(f"y^{{(k + 1)}} = \\dfrac{{d}}{{dx}}{G('k', 'k - 1')} = {sgn('k - 1')}(k - 1)!\\,{A('k')} \\cdot \\dfrac{{-k \\cdot {aa}}}{{({one})^{{k + 1}}}}".replace('\\,1 ', ' ')) + dm(f"= {G('k + 1', 'k').replace('(k)!', 'k!')}")
            v0 = f"{sgn('n - 1')}(n - 1)!\\,{A('n')}" if a != 1 else f"{sgn('n - 1')}(n - 1)!"
            bad = [f"{sgn('n')}(n - 1)!\\,{A('n')}", f"{sgn('n - 1')}n!\\,{A('n')}", f"(n - 1)!\\,{A('n')}"]
        dom = '' if kind == 'xe' else f'(${one} > 0$ とする)' if kind == 'log' else f'(${one} \\neq 0$ とする)'
        st = f'関数 $y = {f}$ について，次の問いに答えよ{dom}．' + BR + "(1) $y'$，$y''$，$y'''$ を求めよ．" + BR + '(2) 第 $n$ 次導関数 $y^{(n)}$ を推測し，それが正しいことを数学的帰納法で証明せよ．' + BR + '(3) $x = 0$ における $y^{(n)}$ の値を求めよ．'
        sol = ['(1) ' + s1 + dm(f"y' = {ds[0]},\\quad y'' = {ds[1]}") + dm(f"y''' = {ds[2]}"), '(2) ' + s1b + 'このことから，次のように推測できる．' + dm(f'y^{{(n)}} = {gn}\\quad \\cdots (*)'), '(*) を数学的帰納法で証明する．' + base + '，' + chk + 'よって，成り立つ．', stp + dm(f"y^{{(k)}} = {G('k', 'k - 1' if kind != 'fr' else 'k + 1')}") + '両辺を $x$ で微分すると' + step + 'これは，(*) で $n = k + 1$ とした式である．' + end, '(3) (*) に $x = 0$ を代入すると' + dm(f'y^{{(n)}}(0) = {v0}')]
        A_ = [f"y' = {ds[0]},\\ y'' = {ds[1]},\\ y''' = {ds[2]}", f'y^{{(n)}} = {gn}', v0]
        return mk('推測と数学的帰納法', '標準', st, an(*A_), three(A_, [(x, "$n = 1$ を代入して，$y'(0)$ と合うか確かめよう．") for x in bad + ['0', '1']]), ['(2) (1) の結果の，変わる部分と変わらない部分を見る．', '(2) $n = k$ のときの式を，もう1回微分する．'], sol, rng, {'kind': kind, 'a': a})
    if kind == 'div':
        a = rng.randint(2, 9)
        b, M = (a + 1, a * a + a + 1)
        S = lambda n: a ** (n + 1) + b ** (2 * n - 1)
        st = f'$n$ を自然数とし，$S_{{n}} = {a}^{{n + 1}} + {b}^{{2n - 1}}$ とする．次の問いに答えよ．' + BR + '(1) $S_{1}$，$S_{2}$ を求め，その最大公約数を求めよ．' + BR + f'(2) $S_{{n + 1}} = {a}S_{{n}} + c \\cdot {b}^{{2n - 1}}$ が，すべての自然数 $n$ について成り立つような定数 $c$ を求めよ．' + BR + f'(3) すべての自然数 $n$ について，$S_{{n}}$ は ${M}$ の倍数であることを，数学的帰納法で証明せよ．'
        g = math.gcd(S(1), S(2))
        sol = ['(1) $n = 1$，$n = 2$ を代入すると' + dm(f'S_{{1}} = {a}^{{2}} + {b}^{{1}} = {S(1)},\\qquad S_{{2}} = {a}^{{3}} + {b}^{{3}} = {S(2)}') + f'$S_{{2}} = {M} \\cdot {S(2) // M}$ なので，最大公約数は' + dm(str(g)), f'(2) ${a}^{{n + 2}} = {a} \\cdot {a}^{{n + 1}}$，${b}^{{2n + 1}} = {b}^{{2}} \\cdot {b}^{{2n - 1}}$ なので' + dm(f'S_{{n + 1}} = {a}^{{n + 2}} + {b}^{{2n + 1}} = {a} \\cdot {a}^{{n + 1}} + {b * b} \\cdot {b}^{{2n - 1}}') + f'${a} \\cdot {a}^{{n + 1}} = {a}\\left(S_{{n}} - {b}^{{2n - 1}}\\right)$ を代入して' + dm(f'S_{{n + 1}} = {a}S_{{n}} + ({b * b} - {a}) \\cdot {b}^{{2n - 1}} = {a}S_{{n}} + {M} \\cdot {b}^{{2n - 1}}') + 'よって' + dm(f'c = {M}'), f'(3) {base}，$S_{{1}} = {M}$ なので，${M}$ の倍数である．', f'[2] $n = k$ のとき，$S_{{k}}$ が ${M}$ の倍数であると仮定すると，整数 $m$ を用いて $S_{{k}} = {M}m$ と書ける．(2) より' + dm(f'S_{{k + 1}} = {a} \\cdot {M}m + {M} \\cdot {b}^{{2k - 1}} = {M}\\left({a}m + {b}^{{2k - 1}}\\right)') + f'${a}m + {b}^{{2k - 1}}$ は整数なので，$S_{{k + 1}}$ も ${M}$ の倍数である．' + end]
        A_ = [f'S_{{1}} = {S(1)},\\ S_{{2}} = {S(2)},\\ {g}', f'c = {M}']
        return mk('推測と数学的帰納法', '標準', st, an(*A_), three(A_, [(f'c = {x}', '指数法則を確かめよう．') for x in (b * b, M - 1, b * b - 1, M + a)]), [f'(2) ${b}^{{2n + 1}} = {b}^{{2}} \\cdot {b}^{{2n - 1}}$ と考える．'], sol, rng, {'kind': kind, 'a': a})
    r = rng.choice([F(2), F(3), F(4), F(5), F(6), F(3, 2), F(5, 2), F(4, 3), F(5, 4), F(5, 3), F(7, 2)])
    h = r - 1
    rn = lambda e: f'{dfr(r)}^{{{e}}}' if r.denominator == 1 else f'\\left({dfr(r)}\\right)^{{{e}}}'
    inv = lambda e: f'\\left({dfr(1 / r)}\\right)^{{{e}}}'
    T = r / (r - 1) ** 2
    fr = lambda k: f'\\dfrac{{{k}}}{{{rn(k)}}}' if r.denominator == 1 else f'{k}{inv(k)}'
    st = '次の問いに答えよ．' + BR + '(1) $h > 0$ とする．すべての自然数 $n$ について，次の不等式が成り立つことを，数学的帰納法で証明せよ．' + dm('(1 + h)^{n} \\geqq 1 + nh + \\dfrac{n(n - 1)}{2}h^{2}') + f"(2) (1) を用いて，$\\displaystyle \\lim_{{n \\to \\infty}} {fr('n')} = 0$ となることを示せ．" + BR + f"(3) $\\displaystyle T_{{n}} = \\sum_{{k=1}}^{{n}} {fr('k')}$ とする．$T_{{n}} - {dfr(1 / r)}T_{{n}}$ を計算して，$\\displaystyle \\lim_{{n \\to \\infty}} T_{{n}}$ を求めよ．"
    q = 2 / h ** 2
    sol = [f'(1) {base}，(左辺) $= 1 + h$，(右辺) $= 1 + h$ なので，成り立つ(等号が成り立つ)．', stp + dm('(1 + h)^{k} \\geqq 1 + kh + \\dfrac{k(k - 1)}{2}h^{2}') + '$1 + h > 0$ なので，両辺に $1 + h$ をかけても不等号の向きは変わらない．' + dm('(1 + h)^{k + 1} \\geqq (1 + h)\\left\\{1 + kh + \\dfrac{k(k - 1)}{2}h^{2}\\right\\}') + dm('= 1 + (k + 1)h + \\left\\{k + \\dfrac{k(k - 1)}{2}\\right\\}h^{2} + \\dfrac{k(k - 1)}{2}h^{3}') + '$k + \\dfrac{k(k - 1)}{2} = \\dfrac{(k + 1)k}{2}$ で，最後の項は $0$ 以上なので' + dm('(1 + h)^{k + 1} \\geqq 1 + (k + 1)h + \\dfrac{(k + 1)k}{2}h^{2}') + 'これは，$n = k + 1$ とした不等式である．' + end, f'(2) (1) で $h = {dfr(h)}$ とすると，$1 + h = {dfr(r)}$ である．右辺の $1 + nh$ は正なので，$n \\geqq 2$ のとき' + dm(f"{rn('n')} > \\dfrac{{n(n - 1)}}{{2}}" + ('' if h == 1 else f' \\cdot \\left({dfr(h)}\\right)^{{2}}' if h.denominator > 1 else f' \\cdot {h}^{{2}}')) + '逆数をとって $n$ をかけると' + dm(f"0 < {fr('n')} < " + (f"\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}(n - 1)}}" if q.denominator > 1 else f'\\dfrac{{{q}}}{{n - 1}}')) + '$n \\to \\infty$ のとき，右辺は $0$ に近づく．よって，はさみうちの原理より' + dm(f"\\lim_{{n \\to \\infty}} {fr('n')} = 0"), f'(3) ${dfr(1 / r)}T_{{n}}$ は，$T_{{n}}$ の各項の指数を1つずらしたものなので，同じ指数の項どうしを引くと' + dm(f"T_{{n}} - {dfr(1 / r)}T_{{n}} = \\sum_{{k=1}}^{{n}} {inv('k')} - n{inv('n + 1')}"), '$n \\to \\infty$ のとき，右辺のはじめの部分は等比級数の和になり' + dm(f"\\sum_{{k=1}}^{{\\infty}} {inv('k')} = \\dfrac{{{dfr(1 / r)}}}{{1 - {dfr(1 / r)}}} = {dfr(1 / (r - 1))}") + f"(2) より，$n{inv('n + 1')} = {dfr(1 / r)} \\cdot n{inv('n')} \\to 0$ である．よって" + dm(f'\\left(1 - {dfr(1 / r)}\\right)\\lim_{{n \\to \\infty}} T_{{n}} = {dfr(1 / (r - 1))}') + dm(f'\\lim_{{n \\to \\infty}} T_{{n}} = {dfr(T)}')]
    A_ = [dfr(T)]
    return mk('推測と数学的帰納法', '標準', st, an(*A_, start=3), three(A_, [(dfr(x), 'はじめの2，3項の和とくらべよう．') for x in (1 / (r - 1), 1 / (r - 1) ** 2, r / (r - 1), T + 1, T + 2)], start=3), ['(1) 両辺に $1 + h$ をかける．', '(2) 右辺の3つの項のうち，$n^{2}$ の項だけを残す．'], sol, rng, {'kind': 'ineq', 'r': float(r)})

def pf_(n, d):
    return ('-' if n < 0 else '') + f'\\dfrac{{{abs(n)}}}{{{d}}}'

def g_cplx(rng):
    r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5)])
    th, c, s3 = rng.choice([(F(1, 3), F(1, 2), F(1, 2)), (F(2, 3), F(-1, 2), F(1, 2)), (F(1, 2), F(0), None)])
    t = fs(th)
    D = 1 - 2 * r * c + r * r
    C = (1 - r * c) / D
    q = (r * s3 if s3 else r) / D
    sq = '\\sqrt{3}' if s3 else ''
    S = fs(q, sq) if sq else dfr(q)
    sv = '\\dfrac{\\sqrt{3}}{2}' if s3 else '1'
    rn = f'\\left({dfr(r)}\\right)^{{n}}'
    den = '1 - 2r\\cos\\theta + r^{2}'
    st = '$0 < r < 1$ とし，$z = r(\\cos\\theta + i\\sin\\theta)$ とする($i$ は虚数単位)．$|z| < 1$ なので，$\\displaystyle \\sum_{n=0}^{\\infty} z^{n} = \\dfrac{1}{1 - z}$ が成り立つことを用いてよい．次の問いに答えよ．' + BR + '(1) $\\dfrac{1}{1 - z}$ の実部と虚部を，$r$ と $\\theta$ で表せ．' + BR + '(2) ド・モアブルの公式を用いて，$\\displaystyle \\sum_{n=0}^{\\infty} r^{n}\\cos n\\theta$ と $\\displaystyle \\sum_{n=0}^{\\infty} r^{n}\\sin n\\theta$ を，$r$ と $\\theta$ で表せ．' + BR + f'(3) $\\displaystyle \\sum_{{n=0}}^{{\\infty}} {rn}\\cos \\dfrac{{{ntex(th)}}}{{{th.denominator}}}$ と $\\displaystyle \\sum_{{n=0}}^{{\\infty}} {rn}\\sin \\dfrac{{{ntex(th)}}}{{{th.denominator}}}$ の値を求めよ．'
    re_, im_ = (f'\\dfrac{{1 - r\\cos\\theta}}{{{den}}}', f'\\dfrac{{r\\sin\\theta}}{{{den}}}')
    sol = ['(1) $1 - z = (1 - r\\cos\\theta) - ir\\sin\\theta$ なので，分母と分子に共役な複素数 $(1 - r\\cos\\theta) + ir\\sin\\theta$ をかけると' + dm('\\dfrac{1}{1 - z} = \\dfrac{(1 - r\\cos\\theta) + ir\\sin\\theta}{(1 - r\\cos\\theta)^{2} + r^{2}\\sin^{2}\\theta}') + '分母は，$\\cos^{2}\\theta + \\sin^{2}\\theta = 1$ より' + dm(f'(1 - r\\cos\\theta)^{{2}} + r^{{2}}\\sin^{{2}}\\theta = 1 - 2r\\cos\\theta + r^{{2}}\\cos^{{2}}\\theta + r^{{2}}\\sin^{{2}}\\theta = {den}') + 'よって' + dm(f'(\\text{{実部}}) = {re_},\\qquad (\\text{{虚部}}) = {im_}'), '(2) ド・モアブルの公式より $z^{n} = r^{n}(\\cos n\\theta + i\\sin n\\theta)$ なので' + dm('\\sum_{n=0}^{\\infty} z^{n} = \\sum_{n=0}^{\\infty} r^{n}\\cos n\\theta + i\\sum_{n=0}^{\\infty} r^{n}\\sin n\\theta') + 'この左辺は $\\dfrac{1}{1 - z}$ に等しい．実部と虚部をそれぞれくらべて，(1) より' + dm(f'\\sum_{{n=0}}^{{\\infty}} r^{{n}}\\cos n\\theta = {re_}') + dm(f'\\sum_{{n=0}}^{{\\infty}} r^{{n}}\\sin n\\theta = {im_}'), f'(3) (2) で $r = {dfr(r)}$，$\\theta = {t}$ とする．$\\cos {t} = {dfr(c)}$，$\\sin {t} = {sv}$ なので，分母は' + dm(f'1 - 2 \\cdot {dfr(r)} \\cdot {pnf(c)} + \\left({dfr(r)}\\right)^{{2}} = {dfr(D)}') + 'よって，求める値は' + dm(f'\\sum_{{n=0}}^{{\\infty}} {rn}\\cos \\dfrac{{{ntex(th)}}}{{{th.denominator}}} = \\left(1 - {dfr(r)} \\cdot {pnf(c)}\\right) \\div {dfr(D)} = {dfr(C)}') + dm(f'\\sum_{{n=0}}^{{\\infty}} {rn}\\sin \\dfrac{{{ntex(th)}}}{{{th.denominator}}} = {dfr(r)} \\cdot {sv} \\div {dfr(D)} = {S}')]
    A = [f'\\text{{実部}}\\ {re_},\\ \\text{{虚部}}\\ {im_}', f'{re_},\\ {im_}', f'{dfr(C)},\\ {S}']
    return mk('複素数の極形式と三角関数の級数', '標準', st, an(*A), three(A, [(f'{dfr(x)},\\ {S}', '(2) の式への代入を確かめよう．') for x in (1 / D, (1 + r * c) / D, C + 1, C + 2, C + 3)]), ['(1) 分母の共役な複素数を，分母と分子にかける．', '(2) 2つの複素数が等しいとき，実部どうし，虚部どうしが等しい．'], sol, rng, {'r': float(r), 'th': float(th) * math.pi})

def ntex(th):
    return f"{('' if th.numerator == 1 else th.numerator)}n\\pi"

def pnf(x):
    return f'\\left({dfr(x)}\\right)' if x < 0 else dfr(x)

def g_conic(rng):
    a, b = rng.sample(range(1, 8), 2)
    if rng.random() < 0.6:
        co_, si = ('\\cos\\theta' if a == 1 else f'{a}\\cos\\theta', '\\sin\\theta' if b == 1 else f'{b}\\sin\\theta')
        X = lambda k, v: f'{v}^{{2}}' if k == 1 else f'\\dfrac{{{v}^{{2}}}}{{{k * k}}}'
        tm = lambda k, f, v: f'{v}\\{f}\\theta' if k == 1 else f'\\dfrac{{{v}\\{f}\\theta}}{{{k}}}'
        tan2 = F(b, a)
        st = f"楕円 ${X(a, 'x')} + {X(b, 'y')} = 1$ の上の点 $\\mathrm{{P}}({co_},\\ {si})$ における接線を $\\ell$ とする．ただし，$0 < \\theta < \\dfrac{{\\pi}}{{2}}$ とする．$\\ell$ と $x$ 軸，$y$ 軸の交点を，それぞれ $\\mathrm{{Q}}$，$\\mathrm{{R}}$ とし，原点を $\\mathrm{{O}}$ とする．" + BR + '(1) $\\ell$ の方程式を求めよ．' + BR + '(2) 三角形 $\\mathrm{OQR}$ の面積 $S$ を $\\theta$ で表し，$S$ の最小値を求めよ．' + BR + '(3) 線分 $\\mathrm{QR}$ の長さの最小値を求めよ．'
        ell = f"{tm(a, 'cos', 'x')} + {tm(b, 'sin', 'y')} = 1"
        S = f'\\dfrac{{{a * b}}}{{\\sin 2\\theta}}'
        a2, b2 = (a * a, b * b)
        sol = [f'(1) 楕円 $\\dfrac{{x^{{2}}}}{{a^{{2}}}} + \\dfrac{{y^{{2}}}}{{b^{{2}}}} = 1$ の上の点 $(x_{{1}},\\ y_{{1}})$ における接線は $\\dfrac{{x_{{1}}x}}{{a^{{2}}}} + \\dfrac{{y_{{1}}y}}{{b^{{2}}}} = 1$ である．$a = {a}$，$b = {b}$，$x_{{1}} = {co_}$，$y_{{1}} = {si}$ を代入して' + dm(ell), '(2) (1) の式で $y = 0$，$x = 0$ とすると' + dm(f'\\mathrm{{Q}}\\left(\\dfrac{{{a}}}{{\\cos\\theta}},\\ 0\\right),\\qquad \\mathrm{{R}}\\left(0,\\ \\dfrac{{{b}}}{{\\sin\\theta}}\\right)') + '$0 < \\theta < \\dfrac{\\pi}{2}$ では，どちらの座標も正なので' + dm(f'S = \\dfrac{{1}}{{2}} \\cdot \\dfrac{{{a}}}{{\\cos\\theta}} \\cdot \\dfrac{{{b}}}{{\\sin\\theta}} = \\dfrac{{{a * b}}}{{2\\sin\\theta\\cos\\theta}} = {S}'), '$0 < 2\\theta < \\pi$ なので $0 < \\sin 2\\theta \\leqq 1$ である．$S$ が最小になるのは $\\sin 2\\theta = 1$，つまり $\\theta = \\dfrac{\\pi}{4}$ のときで，最小値は' + dm(f'S = {a * b}'), '(3) $\\dfrac{1}{\\cos^{2}\\theta} = 1 + \\tan^{2}\\theta$，$\\dfrac{1}{\\sin^{2}\\theta} = 1 + \\dfrac{1}{\\tan^{2}\\theta}$ なので' + dm(f"\\mathrm{{QR}}^{{2}} = \\dfrac{{{a2}}}{{\\cos^{{2}}\\theta}} + \\dfrac{{{b2}}}{{\\sin^{{2}}\\theta}} = {a2 + b2} + {co(a2, chr(92) + 'tan^{2}' + chr(92) + 'theta')} + \\dfrac{{{b2}}}{{\\tan^{{2}}\\theta}}"), '$\\tan^{2}\\theta > 0$ なので，相加平均と相乗平均の関係より' + dm(f"{co(a2, chr(92) + 'tan^{2}' + chr(92) + 'theta')} + \\dfrac{{{b2}}}{{\\tan^{{2}}\\theta}} \\geqq 2\\sqrt{{{a2} \\cdot {b2}}} = {2 * a * b}") + f"等号が成り立つのは，${co(a2, chr(92) + 'tan^{2}' + chr(92) + 'theta')} = \\dfrac{{{b2}}}{{\\tan^{{2}}\\theta}}$，つまり $\\tan^{{2}}\\theta = {dfr(tan2)}$ のときで，このような $\\theta$ は $0 < \\theta < \\dfrac{{\\pi}}{{2}}$ にある．よって，$\\mathrm{{QR}}^{{2}}$ の最小値は ${a2 + b2} + {2 * a * b} = {(a + b) ** 2}$ なので，$\\mathrm{{QR}}$ の最小値は" + dm(str(a + b))]
        A = [ell, f'S = {S},\\ \\text{{最小値}}\\ {a * b}', str(a + b)]
        return mk('2次曲線の接線と面積・長さ', '標準', st, an(*A), three(A, [(str(x), '等号が成り立つときの値を確かめよう．') for x in ((a + b) ** 2, a * b + 1, 2 * a * b, a + b + 1)]), ['(2) 2倍角の公式を使う．', '(3) $\\tan\\theta$ で表して，相加平均と相乗平均の関係を使う．'], sol, rng, {'kind': 'ell', 'a': a, 'b': b})
    a2, b2 = (a * a, b * b)
    X = lambda k, v: f'{v}^{{2}}' if k == 1 else f'\\dfrac{{{v}^{{2}}}}{{{k * k}}}'
    sl = dfr(F(b, a)) if F(b, a) != 1 else ''
    bp, aq = (co(b, 'p'), co(a, 'q'))
    ell = (f'px' if a == 1 else f'\\dfrac{{px}}{{{a2}}}') + ' - ' + ('qy' if b == 1 else f'\\dfrac{{qy}}{{{b2}}}') + ' = 1'
    Qx, Qy, Rx, Ry = (over(t, d) for t, d in ((f'{bp} + {aq}', b), (f'{bp} + {aq}', a), (f'{bp} - {aq}', b), (f'{bp} - {aq}', a)))
    mRy = '-' + Ry if a > 1 else f'-({Ry})'
    st = f"双曲線 ${X(a, 'x')} - {X(b, 'y')} = 1$ の上に点 $\\mathrm{{P}}(p,\\ q)$ をとる．ただし，$p > 0$ とする．$\\mathrm{{P}}$ における接線を $\\ell$ とし，原点を $\\mathrm{{O}}$ とする．" + BR + f'(1) $\\ell$ の方程式を，$p$，$q$ を用いて表せ．' + BR + f'(2) $\\ell$ と漸近線 $y = {sl}x$，$y = -{sl}x$ の交点を，それぞれ $\\mathrm{{Q}}$，$\\mathrm{{R}}$ とする．$\\mathrm{{Q}}$，$\\mathrm{{R}}$ の座標を分母に $p$，$q$ をふくまない形で求め，$\\mathrm{{P}}$ が線分 $\\mathrm{{QR}}$ の中点であることを示せ．' + BR + '(3) 三角形 $\\mathrm{OQR}$ の面積は，$\\mathrm{P}$ のとり方によらず一定であることを示し，その値を求めよ．'
    k1 = add(co(b2, 'p^{2}'), '-' + co(a2, 'q^{2}'))
    sol = [f'(1) 双曲線 $\\dfrac{{x^{{2}}}}{{a^{{2}}}} - \\dfrac{{y^{{2}}}}{{b^{{2}}}} = 1$ の上の点 $(x_{{1}},\\ y_{{1}})$ における接線は $\\dfrac{{x_{{1}}x}}{{a^{{2}}}} - \\dfrac{{y_{{1}}y}}{{b^{{2}}}} = 1$ である．$a = {a}$，$b = {b}$ なので' + dm(ell), f'(2) $\\mathrm{{P}}$ は双曲線の上にあるので' + dm(f"{X(a, 'p')} - {X(b, 'q')} = 1") + f'両辺に ${a2 * b2}$ をかけて因数分解すると' + dm(f'{k1} = ({bp} + {aq})({bp} - {aq}) = {a2 * b2}\\quad \\cdots \\text{{①}}'), f'$y = {sl}x$ を (1) の式に代入して，両辺に ${a2 * b}$ をかけると' + dm(f'({bp} - {aq})x = {a2 * b}') + f'①より $\\dfrac{{1}}{{{bp} - {aq}}} = \\dfrac{{{bp} + {aq}}}{{{a2 * b2}}}$ なので' + dm(f'x = {Qx},\\qquad y = {sl}x = {Qy}') + f'同じように，$y = -{sl}x$ を代入すると $({bp} + {aq})x = {a2 * b}$ なので' + dm(f'x = {Rx},\\qquad y = -{sl}x = {mRy}'), f'$\\mathrm{{Q}}$，$\\mathrm{{R}}$ の $x$ 座標の和は $\\dfrac{{2 \\cdot {b}p}}{{{b}}} = 2p$，$y$ 座標の和は $\\dfrac{{2 \\cdot {a}q}}{{{a}}} = 2q$ である．よって，線分 $\\mathrm{{QR}}$ の中点は $(p,\\ q)$，つまり $\\mathrm{{P}}$ である．'.replace('\\cdot 1p', '\\cdot p').replace('\\cdot 1q', '\\cdot q'), '(3) $\\mathrm{Q}(x_{1},\\ y_{1})$，$\\mathrm{R}(x_{2},\\ y_{2})$ とすると，三角形 $\\mathrm{OQR}$ の面積は $\\dfrac{1}{2}|x_{1}y_{2} - x_{2}y_{1}|$ である．(2) の座標を代入すると' + dm(f'\\dfrac{{1}}{{2}}\\left|-\\dfrac{{({bp} + {aq})({bp} - {aq})}}{{{a * b}}} - \\dfrac{{({bp} - {aq})({bp} + {aq})}}{{{a * b}}}\\right| = \\dfrac{{|({bp} + {aq})({bp} - {aq})|}}{{{a * b}}}') + '①より' + dm(f'\\dfrac{{{a2 * b2}}}{{{a * b}}} = {a * b}') + 'となり，$\\mathrm{P}$ のとり方によらず一定である．']
    A = [ell, f'\\mathrm{{Q}}\\left({Qx},\\ {Qy}\\right),\\ \\mathrm{{R}}\\left({Rx},\\ {mRy}\\right)', str(a * b)]
    return mk('2次曲線の接線と面積・長さ', '標準', st, an(*A), three(A, [(str(x), '①の値を確かめよう．') for x in (2 * a * b, a2 * b2, a + b, a * b + 1, a * b + 2)]), [f'(2) $\\mathrm{{P}}$ が双曲線の上にあることから，$({bp} + {aq})({bp} - {aq})$ の値がわかる．'], sol, rng, {'kind': 'hyp', 'a': a, 'b': b})

def g_trig(rng):
    A, v, C = (nz(rng, -3, 3), rng.choice([F(1), F(1), F(-1), F(-1), F(3, 2), F(-3, 2), F(2), F(-2)]), rng.randint(-3, 4))
    full = rng.random() < 0.5
    B = int(-2 * A * v)
    D = C - A
    lo = 's-' if full else -1
    val = lambda t: (2 * A + D, B if t == 's+' else -B) if isinstance(t, str) else (A * t * t + B * t + D, 0)
    num = lambda t: {'s+': math.sqrt(2), 's-': -math.sqrt(2)}[t] if isinstance(t, str) else float(t)
    vtx = lambda x: add(str(x[0]) if x[0] else '', co(x[1], '\\sqrt{2}') if x[1] else '')
    tt = {'s+': '\\sqrt{2}', 's-': '-\\sqrt{2}', 1: '1', -1: '-1'}
    th = {'s+': [F(1, 4)], 's-': [F(5, 4)], 1: [F(0), F(1, 2)], -1: [F(1), F(3, 2)] if full else [F(1)]}
    cand = [lo, 's+'] + ([int(v)] if v.denominator == 1 and num(lo) <= v <= num('s+') and (v not in (lo,)) else [])
    f = lambda t: A * num(t) ** 2 + B * num(t) + D
    cand.sort(key=f)
    mi, ma = (cand[0], cand[-1])
    tht = lambda t: ',\\ '.join((fs(x) if x else '0' for x in th[t]))
    tha = lambda t: ',\\ '.join((fs(x) if x else '0' for x in th[t]))
    rg = '0 \\leqq \\theta < 2\\pi' if full else '0 \\leqq \\theta \\leqq \\pi'
    y0 = add(co(A, '\\sin 2\\theta'), co(B, '(\\sin\\theta + \\cos\\theta)'), str(C) if C else '')
    yt = add(co(A, 't^{2}'), co(B, 't'), str(D) if D else '')
    R = f'{tt[lo]} \\leqq t \\leqq \\sqrt{{2}}'
    top = A * v * v + B * v + D
    sq = add(co(A, f"\\left({('t - ' if v > 0 else 't + ')}{dfr(abs(v))}\\right)^{{2}}" if v.denominator > 1 else f"({lin(int(v), 't')})^{{2}}"), dfr(top) if top else '')
    st = f'${rg}$ のとき，関数 $y = {y0}$ について，次の問いに答えよ．' + BR + '(1) $t = \\sin\\theta + \\cos\\theta$ とおく．$t$ のとりうる値の範囲を求めよ．' + BR + '(2) $y$ を $t$ の式で表せ．' + BR + '(3) $y$ の最大値と最小値，およびそのときの $\\theta$ の値を求めよ．'
    edge = '$0 \\leqq \\theta < 2\\pi$ のとき，$\\theta + \\dfrac{\\pi}{4}$ は1周分のすべての角をとるので，$-1 \\leqq \\sin\\left(\\theta + \\dfrac{\\pi}{4}\\right) \\leqq 1$ である．' if full else '$0 \\leqq \\theta \\leqq \\pi$ のとき $\\dfrac{\\pi}{4} \\leqq \\theta + \\dfrac{\\pi}{4} \\leqq \\dfrac{5\\pi}{4}$ なので，$-\\dfrac{\\sqrt{2}}{2} \\leqq \\sin\\left(\\theta + \\dfrac{\\pi}{4}\\right) \\leqq 1$ である．'
    inr = num(lo) <= v <= num('s+')
    note = f'軸 $t = {dfr(v)}$ は，(1) の範囲の' + ('左端である．' if v == lo else '中にある．') if inr else f'軸 $t = {dfr(v)}$ は，(1) の範囲の外にある．'
    back = lambda t: f"$t = {tt[t]}$ のとき，$\\sin\\left(\\theta + \\dfrac{{\\pi}}{{4}}\\right) = {('1' if t == 's+' else '-1' if t == 's-' else chr(92) + 'dfrac{' + chr(92) + 'sqrt{2}}{2}' if t == 1 else '-' + chr(92) + 'dfrac{' + chr(92) + 'sqrt{2}}{2}')}$ より $\\theta = {tht(t)}$"
    sol = ['(1) 三角関数の合成より' + dm('t = \\sin\\theta + \\cos\\theta = \\sqrt{2}\\sin\\left(\\theta + \\dfrac{\\pi}{4}\\right)') + edge + 'よって' + dm(R), '(2) $t = \\sin\\theta + \\cos\\theta$ の両辺を2乗すると' + dm('t^{2} = \\sin^{2}\\theta + 2\\sin\\theta\\cos\\theta + \\cos^{2}\\theta = 1 + \\sin 2\\theta') + 'なので，$\\sin 2\\theta = t^{2} - 1$ である．よって' + dm(f"y = {co(A, '(t^{2} - 1)')} {('-' if B < 0 else '+')} {co(abs(B), 't')}{(f' + {C}' if C > 0 else f' - {-C}' if C else '')} = {yt}"), '(3) 平方完成すると' + dm(f'y = {sq}') + note + '範囲の両端' + ('と軸' if inr and v != lo else '') + 'での $y$ の値は' + dm(',\\quad '.join((f't = {tt[t]}\\ \\text{{のとき}}\\ y = {vtx(val(t))}' for t in sorted(cand, key=num)))), 'これらをくらべて($\\sqrt{2} \\fallingdotseq 1.41$)，最大値は $t = ' + tt[ma] + '$ のとき，最小値は $t = ' + tt[mi] + '$ のときにとる．' + back(ma) + '，' + back(mi) + ' である．よって' + dm(f'\\text{{最大値}}\\ {vtx(val(ma))}\\quad (\\theta = {tha(ma)})') + dm(f'\\text{{最小値}}\\ {vtx(val(mi))}\\quad (\\theta = {tha(mi)})')]
    last = lambda x, y: f'\\text{{最大値}}\\ {x}\\ (\\theta = {tha(ma)}),\\ \\text{{最小値}}\\ {y}\\ (\\theta = {tha(mi)})'
    M, m = (vtx(val(ma)), vtx(val(mi)))
    A_ = [R, f'y = {yt}', last(M, m)]
    return mk('t = sin θ + cos θ とおく最大・最小', '標準', st, an(*A_), three(A_, [(last(m, M), '2つの値の大きさをくらべよう．'), (last(M + ' + 1', m), '計算を確かめよう．'), (last(M, m + ' - 1'), '計算を確かめよう．')]), ['(1) 三角関数の合成を使う．', '(2) $t^{2}$ を計算すると，$\\sin 2\\theta$ が出てくる．'], sol, rng, {'A': A, 'B': B, 'C': C, 'full': full, 'val': (f(ma), f(mi)), 'th': ([float(x) * math.pi for x in th[ma]], [float(x) * math.pi for x in th[mi]])})

def g_roots(rng):
    kind, m = (rng.choice(['xe', 'x2e', 'log', 'frac']), rng.randint(1, 4))
    a = rng.randint(1, 3)
    e_ = lambda s: f"e^{{{co(-a, 'x')}}}" if s < 0 else f"e^{{{co(a, 'x')}}}"
    if kind == 'xe':
        eq, f = (f"{co(m, 'x')} = k{e_(1)}", f"{co(m, 'x')}{e_(-1)}")
        x0, Mt = (F(1, a), over(str(m), 'e') if a == 1 else f'\\dfrac{{{m}}}{{{a}e}}')
        q = F(m, a)
        Mt = f"\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}e}}"
        why = f"$e^{{{co(a, 'x')}}} > 0$ なので，両辺を $e^{{{co(a, 'x')}}}$ で割る．"
        df = f"f'(x) = {co(m, e_(-1))} - {co(m * a, 'x' + e_(-1))} = {co(m, f'({add(chr(49), co(-a, chr(120)))})' + e_(-1))}"
        inc = f"$x < {dfr(x0)}$ で $f'(x) > 0$，$x > {dfr(x0)}$ で $f'(x) < 0$ なので，$f(x)$ は $x = {dfr(x0)}$ で極大になる．極小はない．"
        ext = f'\\text{{極大値}}\\ {Mt}\\ \\left(x = {dfr(x0)}\\right)'
        lims = [f"\\lim_{{x \\to \\infty}} {f} = \\lim_{{x \\to \\infty}} \\dfrac{{{co(m, 'x')}}}{{{e_(1)}}} = \\lim_{{x \\to \\infty}} \\dfrac{{{m}}}{{{co(a, e_(1))}}} = 0", f'\\lim_{{x \\to -\\infty}} {f} = -\\infty']
        l2 = [('x \\to \\infty', '0'), ('x \\to -\\infty', '-\\infty')]
        rows = [('0', f'k > {Mt}'), ('1', f'k = {Mt},\\ k \\leqq 0'), ('2', f'0 < k < {Mt}')]
        gph = f'$x < 0$ で $f(x) < 0$，$f(0) = 0$，$x > 0$ で $f(x) > 0$ である．'
        fn, M, rng_ = (lambda x: m * x * math.exp(-a * x), m / a / math.e, (-0.35 / a, 5 / a))
        dom = ''
    elif kind == 'x2e':
        eq, f = (f"{co(m, 'x^{2}')} = k{e_(1)}", f"{co(m, 'x^{2}')}{e_(-1)}")
        x0, q = (F(2, a), F(4 * m, a * a))
        Mt = f"\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}e^{{2}}}}"
        why = f"$e^{{{co(a, 'x')}}} > 0$ なので，両辺を $e^{{{co(a, 'x')}}}$ で割る．"
        df = f"f'(x) = {co(2 * m, 'x' + e_(-1))} - {co(m * a, 'x^{2}' + e_(-1))} = {co(m, f'x({add(chr(50), co(-a, chr(120)))})' + e_(-1))}"
        inc = f"$f'(x) = 0$ となるのは $x = 0$，${dfr(x0)}$ である．$x < 0$ で $f'(x) < 0$，$0 < x < {dfr(x0)}$ で $f'(x) > 0$，$x > {dfr(x0)}$ で $f'(x) < 0$ なので，$x = 0$ で極小，$x = {dfr(x0)}$ で極大になる．"
        ext = f'\\text{{極大値}}\\ {Mt}\\ \\left(x = {dfr(x0)}\\right),\\ \\text{{極小値}}\\ 0\\ (x = 0)'
        lims = [f"\\lim_{{x \\to \\infty}} {f} = \\lim_{{x \\to \\infty}} \\dfrac{{{co(m, 'x^{2}')}}}{{{e_(1)}}} = \\lim_{{x \\to \\infty}} \\dfrac{{{co(2 * m, 'x')}}}{{{co(a, e_(1))}}} = \\lim_{{x \\to \\infty}} \\dfrac{{{2 * m}}}{{{co(a * a, e_(1))}}} = 0", f'\\lim_{{x \\to -\\infty}} {f} = \\infty']
        l2 = [('x \\to \\infty', '0'), ('x \\to -\\infty', '\\infty')]
        rows = [('0', 'k < 0'), ('1', f'k = 0,\\ k > {Mt}'), ('2', f'k = {Mt}'), ('3', f'0 < k < {Mt}')]
        gph = 'つねに $f(x) \\geqq 0$ で，$f(x) = 0$ となるのは $x = 0$ だけである．'
        fn, M, rng_ = (lambda x: m * x * x * math.exp(-a * x), 4 * m / a / a / math.e ** 2, (-0.75 / a, 7 / a))
        dom = ''
    elif kind == 'log':
        xa = 'x' if a == 1 else f'x^{{{a}}}'
        eq, f = (f"{co(m, chr(92) + 'log x')} = k{xa}", f"\\dfrac{{{co(m, chr(92) + 'log x')}}}{{{xa}}}")
        q = F(m, a)
        x0t = 'e' if a == 1 else f'e^{{\\frac{{1}}{{{a}}}}}'
        Mt = f"\\dfrac{{{q.numerator}}}{{{('' if q.denominator == 1 else q.denominator)}e}}"
        why = f'$x > 0$ なので，両辺を ${xa}$ で割る．'
        num_ = add(str(m), co(-m * a, '\\log x'))
        df = f"f'(x) = \\dfrac{{\\dfrac{{{m}}}{{x}} \\cdot {xa} - {co(m, chr(92) + 'log x')} \\cdot {(co(a, '' if a == 1 else 'x' if a == 2 else 'x^{2}') if a > 1 else 1)}}}{{{('x^{2}' if a == 1 else f'x^{{{2 * a}}}')}}} = \\dfrac{{{num_}}}{{x^{{{a + 1}}}}}"
        inc = f"$f'(x) = 0$ となるのは $\\log x = {dfr(F(1, a))}$，つまり $x = {x0t}$ のときである．$0 < x < {x0t}$ で $f'(x) > 0$，$x > {x0t}$ で $f'(x) < 0$ なので，$x = {x0t}$ で極大になる．極小はない．"
        ext = f'\\text{{極大値}}\\ {Mt}\\ \\left(x = {x0t}\\right)'
        lims = [f'\\lim_{{x \\to \\infty}} {f} = \\lim_{{x \\to \\infty}} \\dfrac{{{m}}}{{{co(a, xa)}}} = 0', f'\\lim_{{x \\to +0}} {f} = -\\infty']
        l2 = [('x \\to \\infty', '0'), ('x \\to +0', '-\\infty')]
        rows = [('0', f'k > {Mt}'), ('1', f'k = {Mt},\\ k \\leqq 0'), ('2', f'0 < k < {Mt}')]
        gph = '$0 < x < 1$ で $f(x) < 0$，$f(1) = 0$，$x > 1$ で $f(x) > 0$ である．'
        fn, M, rng_ = (lambda x: m * math.log(x) / x ** a, m / a / math.e, (0.75 if a == 1 else 0.85, 9 if a == 1 else 4.5))
        dom = '($x > 0$)'
    else:
        a = rng.randint(1, 5)
        m = rng.randint(1, 6)
        d = f'x^{{2}} + {a * a}'
        eq, f = (f"{co(m, 'x')} = k({d})", f"\\dfrac{{{co(m, 'x')}}}{{{d}}}")
        q = F(m, 2 * a)
        Mt = dfr(q)
        why = f'${d} > 0$ なので，両辺を ${d}$ で割る．'
        df = f"f'(x) = \\dfrac{{{m}({d}) - {co(m, 'x')} \\cdot 2x}}{{({d})^{{2}}}} = \\dfrac{{{co(m, f'({a * a} - x^{{2}})')}}}{{({d})^{{2}}}}".replace('{1(', '{(')
        inc = f"$f'(x) = 0$ となるのは $x = \\pm {a}$ である．$-{a} < x < {a}$ で $f'(x) > 0$，$x < -{a}$，$x > {a}$ で $f'(x) < 0$ なので，$x = -{a}$ で極小，$x = {a}$ で極大になる．"
        ext = f'\\text{{極大値}}\\ {Mt}\\ (x = {a}),\\ \\text{{極小値}}\\ -{Mt}\\ (x = -{a})'
        lims = [f'\\lim_{{x \\to \\infty}} {f} = 0', f'\\lim_{{x \\to -\\infty}} {f} = 0']
        l2 = [('x \\to \\infty', '0'), ('x \\to -\\infty', '0')]
        rows = [('0', f'k < -{Mt},\\ k > {Mt}'), ('1', f'k = 0,\\ k = \\pm {Mt}'), ('2', f'-{Mt} < k < 0,\\ 0 < k < {Mt}')]
        gph = '$x < 0$ で $f(x) < 0$，$f(0) = 0$，$x > 0$ で $f(x) > 0$ である．'
        fn, M, rng_ = (lambda x: m * x / (x * x + a * a), m / 2 / a, (-6 * a, 6 * a))
        dom = ''
    st = f'$k$ を実数の定数とする．方程式 ${eq}$ {dom}の異なる実数解の個数を調べたい．' + BR + f'(1) $f(x) = {f}$ とおく．$f(x)$ の増減を調べ，極値を求めよ．' + BR + '(2) ' + '，'.join((f'$\\displaystyle \\lim_{{{v}}} f(x)$' for v, _ in l2)) + ' を求めよ．' + BR + '(3) 方程式の異なる実数解の個数を，$k$ の値で場合を分けて答えよ．'
    cn = cases(*[(f'{n}\\text{{ 個}}', c) for n, c in rows])
    sol = ['(1) 微分すると' + dm(df) + inc + 'よって' + dm(ext), '(2) ' + ('分母がつねに正で，分子より次数が高いので' if kind == 'frac' else '$x \\to \\infty$ のほうは $\\dfrac{\\infty}{\\infty}$ の形なので，ロピタルの定理より') + ''.join((dm(x) for x in lims)), f'(3) {why}方程式は' + dm(f'{f} = k') + 'と同値なので，実数解の個数は，曲線 $y = f(x)$ と直線 $y = k$ の共有点の個数に等しい．' + gph, '(1)，(2) からグラフの概形をかき，直線 $y = k$ を上下に動かして共有点を数えると' + dm(cn)]
    A_ = [ext, ',\\ '.join((v for _, v in l2)), cn]
    sw = lambda i, j: cases(*[(f'{(rows[j][0] if t == i else rows[i][0] if t == j else n)}\\text{{ 個}}', c) for t, (n, c) in enumerate(rows)])
    return mk('文字定数を分離する実数解の個数', '標準', st, an(*A_), three(A_, [(sw(0, 1), 'グラフに直線をかいて数えよう．'), (sw(0, 2), 'グラフに直線をかいて数えよう．'), (sw(1, 2), '接するときの個数を確かめよう．')]), ['(3) $f(x) = k$ の形にして，グラフと直線 $y = k$ の共有点を数える．'], sol, rng, {'kind': kind, 'm': m, 'a': a, 'M': M, 'x': rng_, 'rows': rows, 'Mt': Mt})

def fun(m):
    k, c, a = (m['kind'], m['m'], m['a'])
    return {'xe': lambda x: c * x * math.exp(-a * x), 'x2e': lambda x: c * x * x * math.exp(-a * x), 'log': lambda x: c * math.log(x) / x ** a, 'frac': lambda x: c * x / (x * x + a * a)}[k]

def flat(t):
    n, _, d = t.removeprefix('\\dfrac{').partition('}{')
    d = d[:-1].replace('{', '').replace('}', '')
    return t if 'e' not in d else f'{n}/{d}' if d[0] == 'e' else f'{n}/({d})'

def f_roots(m):
    f, (l, r) = (fun(m), m['x'])
    n = 160
    P = [(l + (r - l) * i / n, f(l + (r - l) * i / n)) for i in range(n + 1)]
    P = [(x, y) for x, y in P if abs(y) <= 1.6 * m['M']]
    return chart([{'pts': P, 'color': 'blue'}, {'pts': [(P[0][0], m['M'] * 0.55), (r, m['M'] * 0.55)], 'color': 'gray', 'dash': True}], x='x', yt=[], hlines=[(m['M'], flat(m['Mt']))], cap='上の点線は極大値，下の点線は直線 $y = k$ の例')

def g_locus(rng):
    r, p = rng.choice([(1, 2), (1, 3), (2, 3), (2, 4), (2, 5), (3, 4), (3, 5), (4, 5), (3, 6), (4, 6), (5, 6), (4, 8), (5, 13), (6, 10), (6, 8), (6, 9)])
    p *= rng.choice([1, -1])
    onx = rng.random() < 0.55
    r2, p2, d = (r * r, p * p, p * p - r * r)
    h, e = (F(p, 2), F(r2, p))
    ht = lambda v: f"\\left({v} {('-' if h > 0 else '+')} {dfr(abs(h))}\\right)^{{2}}" if h.denominator > 1 else f'({lin(int(h), v)})^{{2}}'
    u = 'x' if onx else 'y'
    loc = f"{ht('x')} + y^{{2}} = {dfr(h * h)}" if onx else f"x^{{2}} + {ht('y')} = {dfr(h * h)}"
    ln = f'y = m({lin(p)})' if onx else f"y = mx {('+' if p > 0 else '-')} {abs(p)}"
    B = F(r2, d) if onx else F(d, r2)
    s = next((s for s in range(60, 0, -1) if d % (s * s) == 0))
    root = d // s // s
    bd = F(r, s * root) if onx else F(s, r)
    bt = fs(bd, '' if root == 1 else f'\\sqrt{{{root}}}') if root > 1 else dfr(bd)
    rm = f'-{bt} < m < {bt}' if onx else f'm < -{bt},\\ m > {bt}'
    m1 = '1 + m^{2}'
    X, Y = (f"\\dfrac{{{co(p, 'm^{2}')}}}{{{m1}}}", f"{('-' if p > 0 else '')}\\dfrac{{{co(abs(p), 'm')}}}{{{m1}}}") if onx else (f"{('-' if p > 0 else '')}\\dfrac{{{co(abs(p), 'm')}}}{{{m1}}}", f"{('-' if p < 0 else '')}\\dfrac{{{abs(p)}}}{{{m1}}}")
    rgx = (f'0 \\leqq x < {dfr(e)}' if p > 0 else f'{dfr(e)} < x \\leqq 0') if onx else f'0 < y < {dfr(e)}' if p > 0 else f'{dfr(e)} < y < 0'
    pt = f'({p},\\ 0)' if onx else f'(0,\\ {p})'
    st = f'円 $C:\\ x^{{2}} + y^{{2}} = {r2}$ と点 $\\mathrm{{P}}{pt}$ がある．$\\mathrm{{P}}$ を通る傾き $m$ の直線 $\\ell$ が，$C$ と異なる2点 $\\mathrm{{A}}$，$\\mathrm{{B}}$ で交わるとする．' + BR + '(1) $m$ の値の範囲を求めよ．' + BR + '(2) 線分 $\\mathrm{AB}$ の中点 $\\mathrm{M}$ の座標を，$m$ で表せ．' + BR + '(3) $m$ が (1) の範囲を動くとき，点 $\\mathrm{M}$ の軌跡を求めよ．'
    ln0 = f"mx - y {('-' if p > 0 else '+')} {co(abs(p), 'm')} = 0" if onx else f"mx - y {('+' if p > 0 else '-')} {abs(p)} = 0"
    dist = f"\\dfrac{{|{(co(abs(p), 'm') if onx else abs(p))}|}}{{\\sqrt{{m^{{2}} + 1}}}}" if onx else f'\\dfrac{{{abs(p)}}}{{\\sqrt{{m^{{2}} + 1}}}}'
    if onx:
        q1 = dm(f"{co(p2, 'm^{2}')} < {r2}(m^{{2}} + 1)") + dm(f"{co(d, 'm^{2}')} < {r2}")
        q2 = dm(f'm({lin(p)}) = -\\dfrac{{1}}{{m}}x') + f"両辺に $m$ をかけて整理すると $(m^{{2}} + 1)x = {co(p, 'm^{2}')}$ なので"
        sp = '($m = 0$ のとき，$\\ell$ は $x$ 軸で，$\\mathrm{M}$ は原点である．この場合も，下の式に合う．)'
        perp = '$m \\neq 0$ のとき，直線 $\\mathrm{OM}$ の方程式は $y = -\\dfrac{1}{m}x$ である．' + sp
        elim = f'$x \\neq 0$ のとき，直線 $\\mathrm{{PM}}$ の傾きから $m = \\dfrac{{y}}{{{lin(p)}}}$，(2) の2つの式から $\\dfrac{{y}}{{x}} = -\\dfrac{{1}}{{m}}$ である．$m$ を消去すると' + dm(f'\\dfrac{{y}}{{{lin(p)}}} \\cdot \\dfrac{{y}}{{x}} = -1') + dm(f'y^{{2}} = -x({lin(p)})')
        lim = f"次に，$x$ の範囲を調べる．$x = {co(p, f'{chr(92)}left(1 - {chr(92)}dfrac{{1}}{{{m1}}}{chr(92)}right)')}$ で，(1) より $0 \\leqq m^{{2}} < {dfr(B)}$ なので" + dm(rgx) + f'$x = 0$ となるのは，$\\mathrm{{M}}$ が原点のときだけで，このときも上の円の式に合う．'
    else:
        q1 = dm(f'{p2} < {r2}(m^{{2}} + 1)') + dm(f"{co(r2, 'm^{2}')} > {d}")
        q2 = dm(f"mx {('+' if p > 0 else '-')} {abs(p)} = -\\dfrac{{1}}{{m}}x") + f"両辺に $m$ をかけて整理すると $(m^{{2}} + 1)x = {co(-p, 'm')}$ なので"
        perp = '(1) より $m \\neq 0$ なので，直線 $\\mathrm{OM}$ の方程式は $y = -\\dfrac{1}{m}x$ である．'
        elim = f"(2) の2つの式から $\\dfrac{{x}}{{y}} = -m$，直線 $\\mathrm{{PM}}$ の傾きから $m = \\dfrac{{{lin(p, 'y')}}}{{x}}$ である．$m$ を消去すると" + dm(f"\\dfrac{{x}}{{y}} = -\\dfrac{{{lin(p, 'y')}}}{{x}}") + dm(f"x^{{2}} = -y({lin(p, 'y')})")
        lim = f'次に，$y$ の範囲を調べる．$y = {Y}$ で，(1) より $m^{{2}} > {dfr(B)}$ なので' + dm(rgx)
    sol = [f'(1) $\\ell$ の方程式は ${ln}$，つまり ${ln0}$ である．$\\ell$ と $C$ が異なる2点で交わるのは，原点 $\\mathrm{{O}}$ と $\\ell$ の距離が半径 ${r}$ より小さいときなので' + dm(f'{dist} < {r}') + '両辺は $0$ 以上なので，2乗して整理すると' + q1 + 'よって' + dm(rm), '(2) 円の中心 $\\mathrm{O}$ と弦の中点 $\\mathrm{M}$ を結ぶ直線は，弦 $\\mathrm{AB}$ に垂直である．' + perp + 'これと $\\ell$ の式から $y$ を消去すると' + q2 + dm(f'\\mathrm{{M}}\\left({X},\\ {Y}\\right)'), '(3) $\\mathrm{M}(x,\\ y)$ とする．' + elim + '平方完成すると' + dm(loc), lim, f'よって，$\\mathrm{{M}}$ の軌跡は' + dm(f'\\text{{円}}\\ {loc}\\ \\text{{の}}\\ {rgx}\\ \\text{{の部分}}') + 'である．(参考) この円は，線分 $\\mathrm{OP}$ を直径とする円で，軌跡はそのうち円 $C$ の内側にある部分である．' + ('' if onx else '$\\ell$ が $y$ 軸に平行な直線になる場合は，傾き $m$ の直線にふくまれないので，原点は除かれる．')]
    L = lambda a_, b_: f'\\text{{円}}\\ {a_}\\ \\text{{の}}\\ {b_}\\ \\text{{の部分}}'
    A_ = [rm, f'\\left({X},\\ {Y}\\right)', L(loc, rgx)]
    loc2 = loc.replace(dfr(h * h), dfr(abs(h)))
    return mk('弦の中点の軌跡', '標準', st, an(*A_), three(A_, [(f'\\text{{円}}\\ {loc}', f'${u}$ の範囲も答える．'), (L(loc, rgx.replace(dfr(e), str(p))), f'${u}$ の範囲を確かめよう．'), (L(loc2 + ' + 1', rgx), '半径を確かめよう．')]), ['(1) 点と直線の距離の公式を使う．', '(2) 中心と弦の中点を結ぶ直線は，弦に垂直である．', '(3) $m$ を消去した後，動く範囲も調べる．'], sol, rng, {'onx': onx, 'r': r, 'p': p})

def g_maxprob(rng):
    N, n, mx = (rng.randint(4, 10), rng.choice([2, 3]), rng.random() < 0.55)
    die = N == 6 and rng.random() < 0.5
    Nn = N ** n
    th = '目' if die else '番号'
    act = f'1個のさいころを ${n}$ 回投げる．出た目' if die else f'$1$ から ${N}$ までの番号を1つずつ書いた ${N}$ 枚のカードがある．1枚引いて番号を調べ，もとに戻すことを ${n}$ 回くり返す．出た番号'
    V, w = ('X', '最大値') if mx else ('Y', '最小値')
    c = f'{N + 1} - k'
    if mx:
        ev1, P1 = (f'X \\leqq k', f'\\dfrac{{k^{{{n}}}}}{{{Nn}}}')
        pol = '2k - 1' if n == 2 else '3k^{2} - 3k + 1'
        s1 = f'$X \\leqq k$ となるのは，${n}$ 回とも $k$ 以下の{th}が出るときである．1回の試行で $k$ 以下の{th}が出る確率は $\\dfrac{{k}}{{{N}}}$ で，各回の試行は独立なので' + dm(f'P(X \\leqq k) = \\left(\\dfrac{{k}}{{{N}}}\\right)^{{{n}}} = {P1}')
        s2 = '$X = k$ となるのは，$X \\leqq k$ であって，$X \\leqq k - 1$ でないときなので($k = 1$ のときも $P(X \\leqq 0) = 0$ として成り立つ)' + dm(f'P(X = k) = P(X \\leqq k) - P(X \\leqq k - 1) = \\dfrac{{k^{{{n}}} - (k - 1)^{{{n}}}}}{{{Nn}}} = \\dfrac{{{pol}}}{{{Nn}}}')
        Et = [k * (k ** n - (k - 1) ** n) for k in range(1, N + 1)]
        body = 'k(2k - 1)' if n == 2 else 'k(3k^{2} - 3k + 1)'
    else:
        ev1, P1 = (f'Y \\geqq k', f'\\dfrac{{({c})^{{{n}}}}}{{{Nn}}}')
        pol = f'{2 * N + 1} - 2k' if n == 2 else f'3k^{{2}} - {6 * N + 3}k + {3 * N * N + 3 * N + 1}'
        s1 = f'$Y \\geqq k$ となるのは，${n}$ 回とも $k$ 以上の{th}が出るときである．$k$ 以上の{th}は ${N} - k + 1 = {c}$ 個あるので，1回の試行でその{th}が出る確率は $\\dfrac{{{c}}}{{{N}}}$ である．各回の試行は独立なので' + dm(f'P(Y \\geqq k) = \\left(\\dfrac{{{c}}}{{{N}}}\\right)^{{{n}}} = {P1}')
        s2 = f'$Y = k$ となるのは，$Y \\geqq k$ であって，$Y \\geqq k + 1$ でないときなので($k = {N}$ のときも $P(Y \\geqq {N + 1}) = 0$ として成り立つ)' + dm(f'P(Y = k) = P(Y \\geqq k) - P(Y \\geqq k + 1) = \\dfrac{{({c})^{{{n}}} - ({N} - k)^{{{n}}}}}{{{Nn}}} = \\dfrac{{{pol}}}{{{Nn}}}')
        Et = [k * ((N + 1 - k) ** n - (N - k) ** n) for k in range(1, N + 1)]
        body = f'k({pol})'
    E = F(sum(Et), Nn)
    s = [sum((k ** i for k in range(1, N + 1))) for i in range(4)]
    if n == 2:
        ex2 = (f'2\\sum_{{k=1}}^{{{N}}} k^{{2}} - \\sum_{{k=1}}^{{{N}}} k', f'2 \\cdot {s[2]} - {s[1]}') if mx else (f'{2 * N + 1}\\sum_{{k=1}}^{{{N}}} k - 2\\sum_{{k=1}}^{{{N}}} k^{{2}}', f'{2 * N + 1} \\cdot {s[1]} - 2 \\cdot {s[2]}')
        sums = f'$\\displaystyle \\sum_{{k=1}}^{{{N}}} k = {s[1]}$，$\\displaystyle \\sum_{{k=1}}^{{{N}}} k^{{2}} = {s[2]}$ なので'
    else:
        b_, c_ = (3, 1) if mx else (6 * N + 3, 3 * N * N + 3 * N + 1)
        S = lambda i: f'\\sum_{{k=1}}^{{{N}}} k' + (f'^{{{i}}}' if i > 1 else '')
        ex2 = (f'3{S(3)} - {b_}{S(2)} + {co(c_, S(1))}', f'3 \\cdot {s[3]} - {b_} \\cdot {s[2]} + ' + (f'{c_} \\cdot ' if c_ > 1 else '') + f'{s[1]}')
        sums = f'$\\displaystyle {S(1)} = {s[1]}$，$\\displaystyle {S(2)} = {s[2]}$，$\\displaystyle {S(3)} = {s[3]}$ なので'
    P2 = f'\\dfrac{{{pol}}}{{{Nn}}}'
    st = f'{act}の{w}を ${V}$ とする．$k$ を $1$ から ${N}$ までの整数とするとき，次の問いに答えよ．' + BR + f'(1) 確率 $P({ev1})$ を求めよ．' + BR + f'(2) 確率 $P({V} = k)$ を求めよ．' + BR + f'(3) ${V}$ の期待値 $E({V})$ を求めよ．'
    sol = ['(1) ' + s1, '(2) ' + s2, '(3) 期待値の定義より' + dm(f'E({V}) = \\sum_{{k=1}}^{{{N}}} k\\,P({V} = k) = \\dfrac{{1}}{{{Nn}}}\\sum_{{k=1}}^{{{N}}} {body}') + dm(f'= \\dfrac{{1}}{{{Nn}}}\\left({ex2[0]}\\right)'), sums + dm(f'E({V}) = \\dfrac{{{ex2[1]}}}{{{Nn}}} = \\dfrac{{{sum(Et)}}}{{{Nn}}}' + ('' if E.denominator == Nn else f' = {dfr(E)}'))]
    A_ = [P1, P2, dfr(E)]
    return mk(f'最大値・最小値の確率分布', '標準', st, an(*A_), three(A_, [(dfr(x), '$1$ 回だけのときの期待値とくらべよう．') for x in (F(N + 1, 2), N + 1 - E, E + 1, E + F(1, 2))]), [f"(1) 「{w}が $k$ 以{('下' if mx else '上')}」は，「すべての{th}が $k$ 以{('下' if mx else '上')}」と同じである．", '(2) (1) の確率の差を考える．'], sol, rng, {'N': N, 'n': n, 'max': mx})

def g_turn(rng):
    if rng.random() < 0.5:
        a, b = (rng.randint(1, 4), rng.randint(1, 4))
        p, q = (F(a, 6), F(b, 6))
        fc = lambda k: {1: '1の目', 2: '2以下の目', 3: '3以下の目', 4: '4以下の目'}[k]
        act = f'A，B の2人が，A，B，A，B，$\\cdots$ の順に，交互に1個のさいころを投げる．A は{fc(a)}が出たとき，B は{fc(b)}が出たときに勝ちとし，どちらかが勝ったところで終わる．'
    else:
        (a, c), (b, d) = [(x, y) for x, y in (rng.choice([(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4)]) for _ in range(2))]
        p, q = (F(a, a + c), F(b, b + d))
        act = f'A の袋には赤玉 ${a}$ 個と白玉 ${c}$ 個，B の袋には赤玉 ${b}$ 個と白玉 ${d}$ 個が入っている．A，B の2人が，A，B，A，B，$\\cdots$ の順に，交互に自分の袋から玉を1個取り出し，色を調べてもとに戻す．先に赤玉を取り出したほうを勝ちとし，そこで終わる．'
    s = (1 - p) * (1 - q)
    if s.denominator > 40:
        raise Retry
    W, E = (p / (1 - s), (2 - p) / (1 - s))
    e = 'n - 1'
    pw_ = lambda x: f'\\left({dfr(x)}\\right)^{{{e}}}'
    P1, P2 = (f'{dfr(p)}{pw_(s)}', f'{dfr((1 - p) * q)}{pw_(s)}')
    st = act + f'$n$ を自然数とする．次の問いに答えよ．' + BR + '(1) A が自分の $n$ 回目の番で勝つ確率を求めよ．' + BR + '(2) A が勝つ確率を求めよ．' + BR + '(3) 終わるまでに，2人があわせて行う回数の期待値を求めよ．ただし，$|x| < 1$ のとき $\\displaystyle \\sum_{n=1}^{\\infty} nx^{n - 1} = \\dfrac{1}{(1 - x)^{2}}$ であることを用いてよい．'
    v = 1 - s
    sol = [f'(1) 1回の番で，A が勝つ確率は ${dfr(p)}$，勝たない確率は ${dfr(1 - p)}$，B が勝つ確率は ${dfr(q)}$，勝たない確率は ${dfr(1 - q)}$ である．A が $n$ 回目の番で勝つのは，その前に A も B も $n - 1$ 回ずつ勝たず，その次に A が勝つときなので' + dm(f'\\left({dfr(1 - p)} \\cdot {dfr(1 - q)}\\right)^{{{e}}} \\cdot {dfr(p)} = {P1}'), f'(2) (1) の確率を $n = 1,\\ 2,\\ 3,\\ \\cdots$ について加えればよい．初項 ${dfr(p)}$，公比 ${dfr(s)}$ の等比級数で，公比の絶対値は $1$ より小さいので収束する．' + dm(f'\\sum_{{n=1}}^{{\\infty}} {P1} = \\dfrac{{{dfr(p)}}}{{1 - {dfr(s)}}} = {dfr(W)}'), f'(3) A が $n$ 回目の番で勝つとき，2人があわせて行う回数は $2n - 1$ である．B が $n$ 回目の番で勝つとき，回数は $2n$ で，その確率は' + dm(f'\\left({dfr(1 - p)} \\cdot {dfr(1 - q)}\\right)^{{{e}}} \\cdot {dfr(1 - p)} \\cdot {dfr(q)} = {P2}') + 'よって，期待値は' + dm(f'\\sum_{{n=1}}^{{\\infty}} (2n - 1) \\cdot {P1} + \\sum_{{n=1}}^{{\\infty}} 2n \\cdot {P2}'), f'$\\displaystyle \\sum_{{n=1}}^{{\\infty}} n{pw_(s)} = \\dfrac{{1}}{{\\left(1 - {dfr(s)}\\right)^{{2}}}} = {dfr(1 / v ** 2)}$，$\\displaystyle \\sum_{{n=1}}^{{\\infty}} {pw_(s)} = \\dfrac{{1}}{{1 - {dfr(s)}}} = {dfr(1 / v)}$ なので' + dm(f'{dfr(p)}\\left(2 \\cdot {dfr(1 / v ** 2)} - {dfr(1 / v)}\\right) + {dfr((1 - p) * q)} \\cdot 2 \\cdot {dfr(1 / v ** 2)} = {dfr(p * (2 / v ** 2 - 1 / v))} + {dfr(2 * (1 - p) * q / v ** 2)} = {dfr(E)}')]
    A_ = [P1, dfr(W), dfr(E)]
    return mk('交互に行う試行の確率と期待値', '標準', st, an(*A_), three(A_, [(dfr(x), 'A が勝つときと B が勝つときで，回数を分けよう．') for x in (1 / v, 2 / v, E + 1, E + F(1, 2))]), ['(1) その前に，2人とも $n - 1$ 回ずつ勝たない．', '(3) A が勝つときの回数は奇数，B が勝つときの回数は偶数である．'], sol, rng, {'p': p, 'q': q})

_b, _s = ('基礎数学', '確率と統計')

BASIC = with_answer_fig([PT('bk_powrem', '整式の割り算の余りと行列の n 乗', g_powrem, _b), PT('bk_induct', '推測と数学的帰納法', often(g_induct, 40), _b), PT('bk_cplx', '複素数の極形式と三角関数の級数', g_cplx, _b), PT('bk_conic', '2次曲線の接線と面積・長さ', g_conic, _b), PT('bk_trig', 't = sin θ + cos θ とおく最大・最小', g_trig, _b), PT('bk_roots', '文字定数を分離する実数解の個数', g_roots, _b), PT('bk_locus', '弦の中点の軌跡', g_locus, _b)], {'bk_roots': f_roots})

PS = [PT('bk_maxprob', '最大値・最小値の確率分布', g_maxprob, _s), PT('bk_turn', '交互に行う試行の確率と期待値', often(g_turn, 40), _s)]
