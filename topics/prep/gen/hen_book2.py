# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import math

from .ex_core import ProblemType, Retry
from .fig_kit import G, with_answer_fig
from .hen_book import diag, trm
from .la_mat import inv, mmul, unimod
from .lib_book import dfr, dm
from .lx_book import co, cv, fac, lin, mk, mt, prim, tr
from .ml_book import alt, often, pn, two
from .ny_book import BR, rq
from .tr_linalg import null_basis
from .vb_book import add


def three(a, b, c):
    return f'(1)\\ {a},\\quad (2)\\ {b},\\quad (3)\\ {c}'

def g_fromeig(rng):
    return often(g_fe_sym if rng.random() < 0.4 else g_fe_gen, 600)(rng)

def g_fe_gen(rng):
    P = unimod(rng, 3)
    P = [[int(v) for v in r] for r in P]
    ls = rng.sample([-2, -1, 0, 1, 2, 3], 3)
    Pi = [[int(v) for v in r] for r in inv(P)]
    D = [[ls[i] if i == j else 0 for j in range(3)] for i in range(3)]
    A = [[int(v) for v in r] for r in mmul(mmul(P, D), Pi)]
    mx = lambda M: max((abs(v) for r in M for v in r))
    if mx(P) > 2 or mx(Pi) > 3 or mx(A) > 9 or (A == tr(A)) or (sum((v != 0 for r in A for v in r)) < 6) or (sum((v == 0 for r in P for v in r)) > 4):
        raise Retry
    vs = tr(P)
    st = f'3次の正方行列 $A$ の固有値は ${ls[0]}$，${ls[1]}$，${ls[2]}$ で，それぞれに対応する固有ベクトルの1つは，順に次の $\\vec{{p}}_{{1}}$，$\\vec{{p}}_{{2}}$，$\\vec{{p}}_{{3}}$ である．' + dm(',\\quad '.join((f'\\vec{{p}}_{{{i + 1}}} = {cv(v)}' for i, v in enumerate(vs)))) + '(1) $P = \\left(\\vec{p}_{1}\\ \\ \\vec{p}_{2}\\ \\ \\vec{p}_{3}\\right)$ とおく．$P$ の逆行列を求めよ．' + BR + '(2) 行列 $A$ を求めよ．'
    f1, f2 = (lambda M: f'P^{{-1}} = {mt(M)}', lambda M: f'A = {mt(M)}')
    PD = [[int(v) for v in r] for r in mmul(P, D)]
    aug = lambda M, N: '\\left(\\begin{array}{ccc|ccc} ' + ' \\\\ '.join((' & '.join((str(v) for v in list(a) + list(b))) for a, b in zip(M, N))) + ' \\end{array}\\right)'
    I3 = [[int(i == j) for j in range(3)] for i in range(3)]
    sol = ['(1) 単位行列 $E$ を右に並べて，行の基本変形で左側を $E$ にする．' + dm(f'{aug(P, I3)}') + dm(f'\\longrightarrow {aug(I3, Pi)}') + 'よって' + dm(f1(Pi)) + f'(検算) $PP^{{-1}} = E$ となることを確かめておくとよい．', f"(2) $A\\vec{{p}}_{{1}} = {(co(ls[0], chr(92) + 'vec{p}_{1}') if ls[0] else chr(92) + 'vec{0}')}$，$A\\vec{{p}}_{{2}} = {(co(ls[1], chr(92) + 'vec{p}_{2}') if ls[1] else chr(92) + 'vec{0}')}$，$A\\vec{{p}}_{{3}} = {(co(ls[2], chr(92) + 'vec{p}_{3}') if ls[2] else chr(92) + 'vec{0}')}$ を1つの式にまとめると" + dm(f'AP = P{diag(ls)}') + '右から $P^{-1}$ をかけると' + dm(f'A = P{diag(ls)}P^{{-1}}') + dm(f'= {mt(P)}{diag(ls)}{mt(Pi)}') + dm(f'= {mt(PD)}{mt(Pi)}') + dm(f'= {mt(A)}'), f'(検算) $A\\vec{{p}}_{{1}}$ を計算すると，$\\vec{{p}}_{{1}}$ の ${ls[0]}$ 倍になる．また，対角成分の和 ${A[0][0] + A[1][1] + A[2][2]}$ は，固有値の和に等しい．']
    rv = [[int(v) for v in r] for r in mmul(mmul(Pi, D), P)]
    sh = ls[1:] + ls[:1]
    B = [[int(v) for v in r] for r in mmul(mmul(P, [[sh[i] if i == j else 0 for j in range(3)] for i in range(3)]), Pi)]
    return mk('固有値と固有ベクトルから行列を求める', '標準', st, two(f1(Pi), f2(A)), alt(f1(Pi), f2(A), [(f1(tr(Pi)), '$PP^{-1} = E$ になるかどうかを確かめよう．')], [(f2(rv), '$A = PDP^{-1}$ の順にかける．'), (f2(B), '固有ベクトルと固有値の順序をそろえる．')]), ['(2) $AP = PD$($D$ は固有値を並べた対角行列)である．'], sol, rng, {})

def g_fe_sym(rng):
    n = prim([rng.randint(-2, 2) for _ in range(3)])
    N = sum((v * v for v in n))
    if N not in (2, 3, 5, 6, 9) or n.count(0) > 1:
        raise Retry
    a = rng.choice([-2, -1, 1, 2, 3])
    b = a + rng.choice([-1, 1]) * N * (rng.choice([1, 2]) if N < 4 else 1)
    k = (b - a) // N
    A = [[(a if i == j else 0) + k * n[i] * n[j] for j in range(3)] for i in range(3)]
    if b == 0 and a == 0 or max((abs(v) for r in A for v in r)) > 9:
        raise Retry
    u, v = [prim(w) for w in null_basis([n, [0, 0, 0], [0, 0, 0]])]
    st = f'3次の対称行列 $A$ の固有値は ${a}$(2重解)と ${b}$ で，固有値 ${b}$ に対応する固有ベクトルの1つは' + dm(f'\\vec{{n}} = {cv(n)}') + 'である．対称行列では，異なる固有値に対応する固有ベクトルは垂直である．このことを使って，次の問いに答えよ．' + BR + f'(1) 固有値 ${a}$ に対応する固有ベクトルで，1次独立なものを2つ求めよ．' + BR + '(2) 行列 $A$ を求めよ．'
    f1, f2 = (lambda x, y: f'\\text{{例えば}}\\ {cv(x)},\\ {cv(y)}', lambda M: f'A = {mt(M)}')
    nn = [[x * y for y in n] for x in n]
    ax = lambda c, s: f'{co(c, s)}' if c else '\\vec{0}'
    sol = [f'(1) 固有値 ${a}$ に対応する固有ベクトル $\\vec{{x}} = \\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}}$ は $\\vec{{n}}$ に垂直なので' + dm(f"\\vec{{n}} \\cdot \\vec{{x}} = {lin(n, 'xyz')} = 0") + f'固有値 ${a}$ は2重解で，対称行列は対角化できるから，この式をみたす $\\vec{{0}}$ でないベクトルは，すべて固有ベクトルである．1次独立なものを2つとると' + dm(f'\\vec{{u}} = {cv(u)},\\quad \\vec{{v}} = {cv(v)}') + '(選び方はほかにもある．)', f'(2) どのようなベクトル $\\vec{{x}}$ も，$\\vec{{n}}$ に平行な成分と垂直な成分に分けられる．$|\\vec{{n}}|^{{2}} = {N}$ なので，平行な成分は' + dm(f'\\dfrac{{\\vec{{n}} \\cdot \\vec{{x}}}}{{|\\vec{{n}}|^{{2}}}}\\vec{{n}} = \\dfrac{{1}}{{{N}}}(\\vec{{n}} \\cdot \\vec{{x}})\\vec{{n}}') + f'$A$ をかけると，垂直な成分は ${a}$ 倍，平行な成分は ${b}$ 倍になる．全体を ${a}$ 倍してから，平行な成分だけ ${b} - {pn(a)} = {b - a}$ 倍を加えると考えて' + dm(f"A\\vec{{x}} = {ax(a, chr(92) + 'vec{x}')} {('+' if k > 0 else '-')} {abs(b - a)} \\cdot \\dfrac{{1}}{{{N}}}(\\vec{{n}} \\cdot \\vec{{x}})\\vec{{n}}") + '$(\\vec{n} \\cdot \\vec{x})\\vec{n} = \\vec{n}\\,{}^{t}\\vec{n}\\,\\vec{x}$ なので' + dm(f"A = {ax(a, 'E')} {('+' if k > 0 else '-')} {('' if abs(k) == 1 else abs(k))}\\vec{{n}}\\,{{}}^{{t}}\\vec{{n}}") + dm(f"= {diag([a, a, a])} {('+' if k > 0 else '-')} {('' if abs(k) == 1 else abs(k))}{mt(nn)}") + dm(f'= {mt(A)}'), f"(検算) $A\\vec{{n}} = {ax(b, chr(92) + 'vec{n}')}$，$A\\vec{{u}} = {ax(a, chr(92) + 'vec{u}')}$ となる．", '(別解) $\\vec{u}$，$\\vec{v}$，$\\vec{n}$ を並べた行列を $P$ とし，' + f'$A = P{diag([a, a, b])}P^{{-1}}$ を計算してもよい．']
    A2 = [[(b if i == j else 0) - k * n[i] * n[j] for j in range(3)] for i in range(3)]
    A3 = [[(b - a if i == j else 0) + k * n[i] * n[j] for j in range(3)] for i in range(3)]
    A4 = [[(a if i == j else 0) - k * n[i] * n[j] for j in range(3)] for i in range(3)]
    a1 = f1(u, v)
    return mk('固有値と固有ベクトルから対称行列を求める', '標準', st, two(a1, f2(A)), alt(a1, f2(A), [], [(f2(A2), '2重解のほうの固有ベクトルが $\\vec{n}$ に垂直である．'), (f2(A3), '$A\\vec{n}$ を計算して確かめよう．'), (f2(A4), '$A\\vec{n}$ を計算して，符号を確かめよう．')]), ['(1) $\\vec{n}$ との内積が $0$ になるベクトルを求める．'], sol, rng, {})

NOTE = 'ただし，判定式 $H = z_{xx}z_{yy} - (z_{xy})^{2}$ の値が $0$ になる点では，$H$ の符号による判定はできない．その点の近くでの $z$ の値を直接調べよ．'

def g_degen(rng):
    k_ = rng.choice(['quart', 'quart', 'peano', 'four', 'cube'])
    st0 = '次の関数について，問いに答えよ．'
    qs = '(1) 停留点($z_{x} = z_{y} = 0$ となる点)をすべて求めよ．' + BR + '(2) それぞれの停留点で極値をとるかどうかを調べ，極値をとる場合はその値を求めよ．' + BR + NOTE
    O, no = ('{(0,\\ 0)}', '{(0,\\ 0)}\\ \\text{では極値をとらない}')
    sg = rng.choice([1, 1, -1])
    if k_ == 'quart':
        k, c, s = (rng.choice([1, 1, 2, 3]), rng.randint(1, 8), rng.choice([1, -1]))
        r2 = F(c, k)
        if r2 not in (1, 2, 3, 4) or (k, c, s, sg) == (1, 2, 1, 1):
            raise Retry
        z = add(trm(sg * k, 'x^{4}'), trm(sg * k, 'y^{4}'), trm(-sg * c, 'x^{2}'), trm(2 * sg * c * s, 'xy'), trm(-sg * c, 'y^{2}'))
        zx = add(trm(4 * sg * k, 'x^{3}'), trm(-2 * sg * c, 'x'), trm(2 * sg * c * s, 'y'))
        zy = add(trm(4 * sg * k, 'y^{3}'), trm(2 * sg * c * s, 'x'), trm(-2 * sg * c, 'y'))
        r = rq(r2)
        P1, P2 = (f"{{({r},\\ {('-' if s == 1 else '')}{r})}}", f"{{(-{r},\\ {('' if s == 1 else '-')}{r})}}")
        v = -sg * F(2 * c * c, k)
        kd, od = ('極小値', '極大値') if sg > 0 else ('極大値', '極小値')
        a1 = f'{O},\\ {P1},\\ {P2}'
        a2 = f'{P1},\\ {P2}\\ \\text{{で{kd}}}\\ {dfr(v)},\\ {no}'
        zz = add(trm(12 * sg * k, 'x^{2}'), str(-2 * sg * c))
        d = 10 * sg * c
        sol = ['(1) 偏微分すると' + dm(f'z_{{x}} = {zx}') + dm(f'z_{{y}} = {zy}') + f"$z_{{x}} = 0$ と $z_{{y}} = 0$ の両辺を{('たす' if s == 1 else 'ひく')}と，1次の項が消えて" + dm(f"{co(4 * sg * k, chr(92) + f'left(x^{{3}} {(chr(43) if s == 1 else chr(45))} y^{{3}}{chr(92)}right)')} = 0") + f"となるので，$y = {('-' if s == 1 else '')}x$ である．$z_{{x}} = 0$ に代入すると" + dm(f"{add(trm(4 * sg * k, 'x^{3}'), trm(-4 * sg * c, 'x'))} = 0") + dm(f"{co(4 * sg * k, 'x')}\\left(x^{{2}} - {dfr(r2)}\\right) = 0") + f'よって $x = 0,\\ \\pm {r}$ となり，停留点は ${a1}$ の3つである．', '(2) 2階の偏導関数は' + dm(f"z_{{xx}} = {zz},\\quad z_{{yy}} = {zz.replace('x', 'y')},\\quad z_{{xy}} = {2 * sg * c * s}"), f'点 ${P1}$，${P2}$ では，$z_{{xx}} = z_{{yy}} = {d}$ なので' + dm(f'H = {pn(d)}^{{2}} - {pn(2 * sg * c * s)}^{{2}} = {d * d - 4 * c * c} > 0') + f"$z_{{xx}} {('>' if sg > 0 else '<')} 0$ だから，{kd}をとる．$y = {('-' if s == 1 else '')}x$，$x^{{2}} = {dfr(r2)}$ を代入すると，その値は" + dm(f"z = {add(trm(2 * sg * k, 'x^{4}'), trm(-4 * sg * c, 'x^{2}'))} = {dfr(2 * sg * k * r2 ** 2)} {('-' if sg > 0 else '+')} {dfr(4 * c * r2)} = {dfr(v)}"), f'点 ${O}$ では，$z_{{xx}} = z_{{yy}} = {-2 * sg * c}$ なので' + dm(f'H = {pn(-2 * sg * c)}^{{2}} - {pn(2 * sg * c * s)}^{{2}} = 0') + 'となり，$H$ では判定できない．そこで，原点を通る2つの直線の上で，$z$ の符号を調べる．', f"・直線 $y = {('' if s == 1 else '-')}x$ の上では，$z = {co(2 * sg * k, 'x^{4}')}$ なので，$x \\neq 0$ のとき $z {('>' if sg > 0 else '<')} 0$ である．", f"・$x$ 軸($y = 0$)の上では，$z = {add(trm(sg * k, 'x^{4}'), trm(-sg * c, 'x^{2}'))} = {co(sg, 'x^{2}')}\\left({add(trm(k, 'x^{2}'), str(-c))}\\right)$ なので，$x$ が $0$ に近い($x \\neq 0$)とき $z {('<' if sg > 0 else '>')} 0$ である．", '原点のどれほど近くにも，$z > 0$ となる点と $z < 0$ となる点がある．$z(0,\\ 0) = 0$ なので，原点では極値をとらない．']
        wr = [(two(a1, f'{P1},\\ {P2}\\ \\text{{で{kd}}}\\ {dfr(v)},\\ {O}\\ \\text{{で{od}}}\\ 0'), '原点を通るいろいろな直線の上で，$z$ の符号を調べよう．'), (two(a1, f'{P1},\\ {P2}\\ \\text{{で{od}}}\\ {dfr(v)},\\ {no}'), '$z_{xx}$ の符号を確かめよう．'), (two(f'{O}', no), '$x^{2}$ の値から，$x$ は3つ求まる．')]
        h = f"(1) $z_{{x}} = 0$ と $z_{{y}} = 0$ を{('たす' if s == 1 else 'ひく')}と，簡単な式になる．"
    elif k_ == 'peano':
        p, q = sorted(rng.sample([-3, -2, -1, 1, 2, 3, 4], 2))
        z = add(trm(sg, 'y^{2}'), trm(-sg * (p + q), 'x^{2}y'), trm(sg * p * q, 'x^{4}'))
        zx = add(trm(4 * sg * p * q, 'x^{3}'), trm(-2 * sg * (p + q), 'xy'))
        zy = add(trm(2 * sg, 'y'), trm(-sg * (p + q), 'x^{2}'))
        m = F(p + q, 2)
        w = -sg * F((q - p) ** 2, 4)
        a1, a2 = (O, no)
        yy = trm(m, 'x^{2}')
        g = lambda t: add('y', trm(-t, 'x^{2}'))
        sol = ['(1) 偏微分すると' + dm(f'z_{{x}} = {zx}') + dm(f'z_{{y}} = {zy}') + f'$z_{{y}} = 0$ より $y = {yy}$ である．$z_{{x}} = 0$ に代入して整理すると' + dm(f"{trm(-sg * (q - p) ** 2, 'x^{3}')} = 0") + f'となるので，$x = 0$，$y = 0$ である．停留点は ${O}$ だけである．', '(2) 2階の偏導関数は' + dm(f"z_{{xx}} = {add(trm(12 * sg * p * q, 'x^{2}'), trm(-2 * sg * (p + q), 'y'))},\\quad z_{{yy}} = {2 * sg},\\quad z_{{xy}} = {trm(-2 * sg * (p + q), 'x')}") + f'なので，${O}$ では' + dm(f'H = 0 \\cdot {pn(2 * sg)} - 0^{{2}} = 0') + 'となり，$H$ では判定できない．そこで，$z$ を因数分解して符号を調べる．' + dm(f"z = {('-' if sg < 0 else '')}\\left({g(p)}\\right)\\left({g(q)}\\right)"), f"・$y$ 軸($x = 0$)の上では，$z = {co(sg, 'y^{2}')}$ なので，$y \\neq 0$ のとき $z {('>' if sg > 0 else '<')} 0$ である．", f"・2つの放物線 $y = {trm(p, 'x^{2}')}$，$y = {trm(q, 'x^{2}')}$ の間にある放物線 $y = {(yy if m else '0')}$" + ('(つまり $x$ 軸)' if not m else '') + f" の上では，$z = {trm(w, 'x^{4}')}$ なので，$x \\neq 0$ のとき $z {('<' if sg > 0 else '>')} 0$ である．", '原点のどれほど近くにも，$z > 0$ となる点と $z < 0$ となる点がある．$z(0,\\ 0) = 0$ なので，原点では極値をとらない．']
        if p * q > 0:
            sol.append(f"(注意) 原点を通るどの直線の上でも，原点の近くでは $z {('>' if sg > 0 else '<')} 0$($z = 0$ となるのは原点だけ)になる．直線の上だけを調べると，まちがえて極値と判断してしまう．")
        wr = [(two(a1, f'{O}\\ \\text{{で極小値}}\\ 0'), '直線だけでなく，放物線の上でも $z$ の符号を調べよう．'), (two(a1, f'{O}\\ \\text{{で極大値}}\\ 0'), '$z$ を因数分解して，符号を調べよう．'), (two(f'{O},\\ \\left(1,\\ {dfr(m)}\\right)', no), '$z_{x} = 0$ にも代入して確かめよう．')]
        h = '(2) $z$ を $y$ の2次式とみて因数分解する．'
    else:
        a, c, k = (rng.choice([1, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([1, 2, 3]))
        e = 4 if k_ == 'four' else 3
        b = f"\\left({add('x', trm(-c, 'y'))}\\right)"
        z = add(trm(sg * a, 'x^{2}'), trm(-2 * sg * a * c, 'xy'), trm(sg * a * c * c, 'y^{2}'), trm(sg * k, f'y^{{{e}}}'))
        zx = add(trm(2 * sg * a, 'x'), trm(-2 * sg * a * c, 'y'))
        zy = add(trm(-2 * sg * a * c, 'x'), trm(2 * sg * a * c * c, 'y'), trm(e * sg * k, f'y^{{{e - 1}}}'))
        kd, od = ('極小値', '極大値') if sg > 0 else ('極大値', '極小値')
        a1 = O
        a2 = f'{O}\\ \\text{{で{kd}}}\\ 0' if e == 4 else no
        A, B, C = (2 * sg * a, -2 * sg * a * c, 2 * sg * a * c * c)
        sol = ['(1) 偏微分すると' + dm(f'z_{{x}} = {zx}') + dm(f'z_{{y}} = {zy}') + f"$z_{{x}} = 0$ より $x = {trm(c, 'y')}$ である．$z_{{y}} = 0$ に代入すると" + dm(f"{trm(e * sg * k, f'y^{{{e - 1}}}')} = 0") + f'となるので，$y = 0$，$x = 0$ である．停留点は ${O}$ だけである．', '(2) 2階の偏導関数は' + dm(f"z_{{xx}} = {A},\\quad z_{{yy}} = {add(str(C), trm(e * (e - 1) * sg * k, 'y^{2}' if e == 4 else 'y'))},\\quad z_{{xy}} = {B}") + f'なので，${O}$ では' + dm(f'H = {pn(A)} \\cdot {pn(C)} - {pn(B)}^{{2}} = 0') + 'となり，$H$ では判定できない．そこで，はじめの3つの項をまとめる．' + dm(f"z = {co(sg * a, b)}^{{2}} {('+' if sg > 0 else '-')} {co(k, f'y^{{{e}}}')}")]
        if e == 4:
            sol.append(f"どちらの項も $0$ {('以上' if sg > 0 else '以下')}なので，つねに $z {chr(92) + ('geqq' if sg > 0 else 'leqq')} 0$ である．$z = 0$ となるのは，${add('x', trm(-c, 'y'))} = 0$ かつ $y = 0$ のとき，つまり原点だけである．よって，原点で{kd} $0$ をとる．")
        else:
            sol.append(f"直線 $x = {trm(c, 'y')}$ の上では，$z = {trm(sg * k, 'y^{3}')}$ となる．$y$ の符号によって $z$ の符号が変わるので，原点のどれほど近くにも，$z > 0$ となる点と $z < 0$ となる点がある．$z(0,\\ 0) = 0$ なので，原点では極値をとらない．")
        wr = [(two(a1, no if e == 4 else f'{O}\\ \\text{{で{kd}}}\\ 0'), '平方の形にまとめて，$z$ の符号を調べよう．'), (two(a1, f'{O}\\ \\text{{で{od}}}\\ 0'), '平方の形にまとめて，$z$ の符号を調べよう．'), (two(f'{O},\\ ({c},\\ 1)', a2), '$z_{y} = 0$ にも代入して確かめよう．')]
        h = f'(2) $x^{{2}}$，$xy$，$y^{{2}}$ の項は，${b}^{{2}}$ の形にまとまる．'
    return mk('判定式が0になる停留点', '発展', st0 + dm(f'z = {z}') + qs, two(a1, a2), wr, [h], sol, rng, {'kind': k_})

def g_seqconv(rng):
    k = rng.choice(['sqrt', 'sqrt', 'frac', 'frac', 'newton'])
    lim = '\\lim_{n \\to \\infty} a_{n}'
    an, ak = ('a_{n}', 'a_{k}')
    if k == 'newton':
        c = rng.randint(2, 12)
        L = rq(c)
        a1 = rng.choice([x for x in range(1, 7) if c < x * x])
        up = False
        rec = f'a_{{n + 1}} = \\dfrac{{1}}{{2}}\\left(a_{{n}} + \\dfrac{{{c}}}{{a_{{n}}}}\\right)'
    else:
        l, m = (rng.randint(1, 6), rng.randint(0 if k == 'sqrt' else 1, 4))
        up = rng.random() < 0.65
        a1 = rng.randint(1, l - 1) if up and l > 1 else l + rng.randint(1, 4)
        up = a1 < l
        L = str(l)
        if k == 'sqrt':
            p, q = (l - m, l * m)
            if p < 1:
                raise Retry
            R = lambda s: f"\\sqrt{{{add(trm(p, s), trm(q, ''))}}}"
            rec = f'a_{{n + 1}} = {R(an)}'
        else:
            g = m + rng.randint(1, 4)
            al, be = (g + l - m, l * m)
            R = lambda s: f"\\dfrac{{{add(trm(al, s), trm(be, ''))}}}{{{s} + {g}}}"
            rec = f'a_{{n + 1}} = {R(an)}'
    lt, gt = ('<', '>') if up else ('>', '<')
    mono, bdd = ('増加', '上') if up else ('減少', '下')
    st = '次の式で定められる数列 $\\{a_{n}\\}$ について，問いに答えよ．' + dm(f'a_{{1}} = {a1},\\qquad {rec}\\quad (n = 1,\\ 2,\\ 3,\\ \\cdots)') + f'(1) すべての自然数 $n$ について $a_{{n}} {lt} {L}$ であることを，数学的帰納法で示せ．' + BR + f'(2) すべての自然数 $n$ について $a_{{n + 1}} {gt} a_{{n}}$ であることを示せ．' + BR + '(3) 数列 $\\{a_{n}\\}$ が収束することを示し，極限値を求めよ．' + BR + f"ただし，「単調に{mono}し，{bdd}に有界な数列は収束する」ことを使ってよい({bdd}に有界とは，どの項もある決まった数以{('下' if up else '上')}であること)．"
    pos = f'なお，$a_{{1}} > 0$ で，漸化式から $a_{{n}} > 0$ ならば $a_{{n + 1}} > 0$ なので，すべての項は正である．'
    s0 = f'(1) $n = 1$ のとき，$a_{{1}} = {a1}$ なので $a_{{1}} {lt} {L}$ が成り立つ' + (f'(${a1}^{{2}} = {a1 * a1} > {c}$)' if k == 'newton' else '') + '．'
    dl = lambda s: f'({L} - {s})' if up else f'({s} - {L})'
    if k == 'sqrt':
        s1 = f'$n = k$ のとき $a_{{k}} {lt} {L}$ が成り立つと仮定すると' + dm(f"a_{{k + 1}} = {R(ak)} {lt} \\sqrt{{{add((str(p) + chr(92) + 'cdot ' if p != 1 else '') + L, trm(q, ''))}}} = \\sqrt{{{l * l}}} = {l}")
        s2 = ['(2) どちらの項も正なので，2乗の差の符号を調べる．' + dm(f"a_{{n + 1}}^{{2}} - a_{{n}}^{{2}} = {add(trm(p, an), trm(q, ''), '-a_{n}^{2}')}") + dm(f"= {(dl(an) if up else '-' + dl(an))}{(f'(a_{{n}} + {m})' if m else 'a_{n}')}") + f"(1) より $a_{{n}} {lt} {L}$ なので，この値は{('正' if up else '負')}である．よって $a_{{n + 1}}^{{2}} {gt} a_{{n}}^{{2}}$，つまり $a_{{n + 1}} {gt} a_{{n}}$ である．"]
        eqs = dm(f"\\alpha = {R(chr(92) + 'alpha')}") + '両辺を2乗して整理すると' + dm(f"{add(chr(92) + 'alpha^{2}', trm(-p, chr(92) + 'alpha'), trm(-q, ''))} = 0") + dm(f"{fac(l, chr(92) + 'alpha')}{(fac(-m, chr(92) + 'alpha') if m else chr(92) + 'alpha')} = 0")
        other = -m
    elif k == 'frac':
        s1 = f'$n = k$ のとき $a_{{k}} {lt} {L}$ が成り立つと仮定すると' + dm((f'{L} - a_{{k + 1}}' if up else f'a_{{k + 1}} - {L}') + ' = ' + (f'{L} - {R(ak)}' if up else f'{R(ak)} - {L}')) + dm(f"= \\dfrac{{{(str(g - m) if g - m > 1 else '') + dl(ak)}}}{{a_{{k}} + {g}}} > 0") + f'なので，$a_{{k + 1}} {lt} {L}$ '
        s2 = ['(2) 差を計算すると' + dm(f"a_{{n + 1}} - a_{{n}} = {R(an)} - a_{{n}} = \\dfrac{{{add('-a_{n}^{2}', trm(al - g, an), trm(be, ''))}}}{{a_{{n}} + {g}}}") + dm(f"= {('' if up else '-')}\\dfrac{{{dl(an)}(a_{{n}} + {m})}}{{a_{{n}} + {g}}}") + f"(1) より $a_{{n}} {lt} {L}$ なので，この値は{('正' if up else '負')}である．よって $a_{{n + 1}} {gt} a_{{n}}$ である．"]
        eqs = dm(f"\\alpha = {R(chr(92) + 'alpha')}") + '分母をはらって整理すると' + dm(f"{add(chr(92) + 'alpha^{2}', trm(g - al, chr(92) + 'alpha'), trm(-be, ''))} = 0") + dm(f"{fac(l, chr(92) + 'alpha')}{fac(-m, chr(92) + 'alpha')} = 0")
        other = -m
    else:
        s1 = f'$n = k$ のとき $a_{{k}} > {L}$ が成り立つと仮定すると' + dm(f"a_{{k + 1}} - {L} = \\dfrac{{a_{{k}}^{{2}} - {('2' + chr(92) + 'cdot ' if L.isdigit() or L[0].isdigit() else '2')}{L}\\,a_{{k}} + {c}}}{{2a_{{k}}}}") + dm(f'= \\dfrac{{(a_{{k}} - {L})^{{2}}}}{{2a_{{k}}}} > 0') + f'なので，$a_{{k + 1}} > {L}$ '
        s2 = ['(2) 差を計算すると' + dm(f'a_{{n + 1}} - a_{{n}} = \\dfrac{{1}}{{2}}\\left(a_{{n}} + \\dfrac{{{c}}}{{a_{{n}}}}\\right) - a_{{n}} = \\dfrac{{{c} - a_{{n}}^{{2}}}}{{2a_{{n}}}}') + f'(1) より $a_{{n}} > {L}$ なので $a_{{n}}^{{2}} > {c}$ となり，この値は負である．よって $a_{{n + 1}} < a_{{n}}$ である．']
        eqs = dm(f'\\alpha = \\dfrac{{1}}{{2}}\\left(\\alpha + \\dfrac{{{c}}}{{\\alpha}}\\right)') + '両辺に $2\\alpha$ をかけて整理すると' + dm(f'\\alpha^{{2}} = {c}')
        other = None
    s1 += 'となり，$n = k + 1$ のときも成り立つ．よって，すべての自然数 $n$ について成り立つ．'
    why = f'(1)，(2) より，$\\{{a_{{n}}\\}}$ は単調に{mono}し，{bdd}に有界なので，収束する．極限値を $\\alpha$ とすると，$n \\to \\infty$ のとき $a_{{n}} \\to \\alpha$，$a_{{n + 1}} \\to \\alpha$ なので，漸化式より'
    if k == 'newton':
        end = f'すべての項が ${L}$ より大きいので，$\\alpha \\geqq {L}$ である．よって，$\\alpha = {L}$ である．' + dm(f'{lim} = {L}')
    else:
        lo = f'$\\{{a_{{n}}\\}}$ は増加するので $\\alpha \\geqq a_{{1}} > 0$' if up else f'すべての項が ${L}$ より大きいので $\\alpha \\geqq {L}$'
        end = f'{lo} である．よって，$\\alpha = {L}$ である．' + dm(f'{lim} = {L}')
    sol = [s0 + pos, s1] + s2 + ['(3) ' + why + eqs + end]
    ans = lambda v: f'(1),\\ (2)\\ \\text{{解説のとおり}},\\quad (3)\\ {lim} = {v}'
    wr = [(ans(str(a1)), '漸化式の両辺で $n \\to \\infty$ としてみよう．'), (ans('\\infty'), '(1)，(2) より，数列は有界である．')]
    wr.append((ans(str(other)), 'すべての項が正であることに注意しよう．') if other not in (None, a1) else (ans(str(c)), '$\\alpha^{2}$ の値と $\\alpha$ の値を区別しよう．'))
    return mk('漸化式で定めた数列の収束', '標準', st, ans(L), wr, ['(3) 極限値を $\\alpha$ とおいて，漸化式の両辺で $n \\to \\infty$ とする．'], sol, rng, {})

def r2pi(c):
    c = F(c)
    n = '' if c.numerator == 1 else str(c.numerator)
    return f'{n}\\sqrt{{2}}\\,\\pi' if c.denominator == 1 else f'\\dfrac{{{n}\\sqrt{{2}}}}{{{c.denominator}}}\\pi'

def pif(c):
    n = '' if c.numerator == 1 else str(c.numerator)
    return f'{n}\\pi' if c.denominator == 1 else f'\\dfrac{{{n}\\pi}}{{{c.denominator}}}'

def g_rotyx(rng):
    s2 = '\\sqrt{2}'
    if rng.random() < 0.2:
        a = rng.choice([F(1), F(2), F(1, 2), F(-1), F(-2), F(-1, 2)])
        A = abs(a)
        f = f"x {('+' if a > 0 else '-')} {trm(A, chr(92) + 'sin x')}"
        q0 = '曲線' + dm(f'y = {f}\\quad (0 \\leqq x \\leqq \\pi)') + f'と直線 $y = x$ で囲まれた図形を $D$ とする．'
        g, al, be = (trm(a, '\\sin x'), '0', '\\pi')
        s1 = f'(1) ${f} = x$ とすると，$\\sin x = 0$ なので，$0 \\leqq x \\leqq \\pi$ では $x = 0,\\ \\pi$ である．'
        ph, pn0 = (trm(A, '\\sin x'), '\\sin x')
        dg = trm(a, '\\cos x')
        C = a * a / 4
        V = f"\\dfrac{{{('' if C.numerator == 1 else C.numerator)}{s2}}}{{{C.denominator}}}\\pi^{{2}}" if C.denominator > 1 else f"{('' if C == 1 else C)}{s2}\\,\\pi^{{2}}"
        integ = dm(f"\\int_{{0}}^{{\\pi}} {('' if a * a == 1 else dfr(a * a))}\\sin^{{2}} x\\,dx = {('' if a * a == 1 else dfr(a * a))}\\int_{{0}}^{{\\pi}} \\dfrac{{1 - \\cos 2x}}{{2}}\\,dx = {pif(a * a / 2)}")
        V0 = pif(a * a / 2)
        w2 = [f"\\dfrac{{{trm((a * a / 2).numerator, chr(92) + 'pi^{2}')}}}{{{(a * a / 2).denominator}}}" if (a * a / 2).denominator > 1 else trm(a * a / 2, '\\pi^{2}'), trm(a * a / 4, '\\pi^{2}')]
        meta = ('sin', float(a), 0.0, math.pi)
    else:
        k = rng.choice([F(1), F(-1), F(2), F(-2), F(1, 2), F(-1, 2)])
        d = rng.choice([x for x in (1, 2, 3, 4) if 1 <= abs(k) * x <= 2])
        p = rng.randint(-2, 2)
        q = p + d
        if (k, p, q) in ((-1, -1, 1), (-1, 0, 1)):
            raise Retry
        f = add(trm(-k, 'x^{2}'), trm(k * (p + q) + 1, 'x'), trm(-k * p * q, ''))
        q0 = '曲線' + dm(f'y = {f}') + 'と直線 $y = x$ で囲まれた図形を $D$ とする．'
        A = abs(k)
        g, al, be = (add(trm(-k, 'x^{2}'), trm(k * (p + q), 'x'), trm(-k * p * q, '')), str(p), str(q))
        pn0 = (fac(p, 'x') if p else 'x') + f'({q} - x)' if q else 'x' + fac(p, 'x')
        ph = ('' if q else '-') + ('' if A == 1 else dfr(A)) + pn0
        dg = add(trm(-2 * k, 'x'), trm(k * (p + q), ''))
        s1 = f'(1) ${f} = x$ とすると' + dm(f'{g} = 0') + dm(f"{(trm(-k, (fac(p, 'x') if p else 'x') + fac(q, 'x')) if p else trm(-k, 'x' + fac(q, 'x')))} = 0") + f'なので，交点の $x$ 座標は $x = {p},\\ {q}$ である．'
        I = k * k * F(d ** 5, 30)
        integ = (f"$x {('-' if p > 0 else '+')} {abs(p)} = u$ とおくと" if p else '') + dm(f"{('' if k * k == 1 else dfr(k * k))}\\int_{{{p}}}^{{{q}}} {('x' if not p else fac(p, 'x'))}^{{2}}{(f'({q} - x)' if q else 'x')}^{{2}}\\,dx" + (f" = {('' if k * k == 1 else dfr(k * k))}\\int_{{0}}^{{{d}}} u^{{2}}({d} - u)^{{2}}\\,du" if p else '')) + dm(f"= {('' if k * k == 1 else dfr(k * k))}\\int_{{0}}^{{{d}}} \\left({('u' if p else 'x')}^{{4}} - {2 * d}{('u' if p else 'x')}^{{3}} + {trm(d * d, ('u' if p else 'x') + '^{2}')}\\right)d{('u' if p else 'x')}") + dm(f"= {('' if k * k == 1 else dfr(k * k))}\\left({dfr(F(d ** 5, 5))} - {dfr(F(d ** 5, 2))} + {dfr(F(d ** 5, 3))}\\right) = {dfr(I)}")
        V0, V = (dfr(I), r2pi(I / 2))
        w2 = [trm(I, '\\pi'), trm(I / 2, '\\pi')]
        meta = ('quad', float(k), float(p), float(q))
    st = q0 + BR + f'(1) 曲線と直線の交点の $x$ 座標を求めよ．' + BR + f'(2) 曲線上の点 $\\mathrm{{P}}(x,\\ y)$(${al} \\leqq x \\leqq {be}$)から直線 $y = x$ に下ろした垂線の足を $\\mathrm{{H}}$ とする．線分 $\\mathrm{{PH}}$ の長さを $x$ で表せ．' + BR + '(3) $D$ を直線 $y = x$ のまわりに1回転してできる立体の体積 $V$ を求めよ．'
    mi = '-' if ph[0] == '-' else ''
    h = mi + s2 + pn0 if A == 2 else f"\\dfrac{{{mi}{pn0}}}{{{('' if A == 1 else A.denominator)}{s2}}}"
    s_2 = f'(2) 点 $(x,\\ y)$ と直線 $x - y = 0$ の距離の公式より' + dm(f'\\mathrm{{PH}} = \\dfrac{{|x - y|}}{{\\sqrt{{1^{{2}} + (-1)^{{2}}}}}} = {h}') + f'(${al} \\leqq x \\leqq {be}$ では ${ph} \\geqq 0$ である．)'
    s_3 = ['(3) 直線 $y = x$ に沿って，原点から $\\mathrm{H}$ までの距離(原点より左下では負とする)を $t$ とする．$\\mathrm{H}$ は，$x + y$ の値が $\\mathrm{P}$ と等しい直線 $y = x$ 上の点なので，その座標は $\\left(\\dfrac{x + y}{2},\\ \\dfrac{x + y}{2}\\right)$ である．よって' + dm(f't = {s2} \\cdot \\dfrac{{x + y}}{{2}} = \\dfrac{{x + y}}{{{s2}}}'), '$y = x + g(x)$，' + f'$g(x) = {g}$ とおくと' + dm(f"\\dfrac{{dt}}{{dx}} = \\dfrac{{2 + g'(x)}}{{{s2}}}") + f"$g'(x) = {dg}$ なので，${al} \\leqq x \\leqq {be}$ で $2 + g'(x) \\geqq 0$ となり，$t$ は増加する．", '回転軸に垂直な切り口は，半径 $\\mathrm{PH}$ の円である．$\\mathrm{PH}^{2} = \\dfrac{1}{2}\\{g(x)\\}^{2}$ なので' + dm(f"V = \\int \\pi\\,\\mathrm{{PH}}^{{2}}\\,dt = \\pi\\int_{{{al}}}^{{{be}}} \\dfrac{{1}}{{2}}\\{{g(x)\\}}^{{2}} \\cdot \\dfrac{{2 + g'(x)}}{{{s2}}}\\,dx") + dm(f"= \\dfrac{{\\pi}}{{{s2}}}\\int_{{{al}}}^{{{be}}} \\{{g(x)\\}}^{{2}}\\,dx + \\dfrac{{\\pi}}{{2{s2}}}\\int_{{{al}}}^{{{be}}} \\{{g(x)\\}}^{{2}}g'(x)\\,dx"), '両端で $g(x) = 0$ なので，2つめの積分は $0$ になる．' + dm(f"\\int_{{{al}}}^{{{be}}} \\{{g(x)\\}}^{{2}}g'(x)\\,dx = \\left[\\dfrac{{1}}{{3}}\\{{g(x)\\}}^{{3}}\\right]_{{{al}}}^{{{be}}} = 0"), '1つめの積分を計算する．' + integ, 'よって' + dm(f'V = \\dfrac{{\\pi}}{{{s2}}} \\cdot {V0} = {V}')]
    ans = lambda H, W: three(f'x = {al},\\ {be}', f'\\mathrm{{PH}} = {H}', f'V = {W}')
    wr = [(ans(h, w2[0]), '(2) の分母の $\\sqrt{2}$ を忘れていないか確かめよう．'), (ans(h, w2[1]), "$dt = \\dfrac{2 + g'(x)}{\\sqrt{2}}dx$ のかけ忘れに注意しよう．"), (ans(ph if ph != h else 'x', w2[0]), '点と直線の距離の公式を使う．')]
    return mk('直線y=xのまわりの回転体の体積', '発展', st, ans(h, V), wr, ['(3) 切り口は半径 $\\mathrm{PH}$ の円である．直線 $y = x$ に沿った長さ $t$ で積分する．'], [s1, s_2] + s_3, rng, {'rot': meta})

def f_rotyx(m):
    k, a, p, q = m['rot']
    f = (lambda x: x + a * math.sin(x)) if k == 'sin' else lambda x: x + a * (x - p) * (q - x)
    n = 60
    cv_ = [(p + (q - p) * i / n, f(p + (q - p) * i / n)) for i in range(n + 1)]
    g = G(False, W=4.2, H=3.8, cap='網かけが $D$．点線 $\\mathrm{PH}$ が，回転したときの円の半径(座標軸は省略)')
    g.area(*cv_, color='gray')
    e = (q - p) * 0.22
    g.line((p - e, p - e), (q + e, q + e), color='gray')
    ex = [p - e * 0.3 + (q - p + 0.6 * e) * i / n for i in range(n + 1)] if k != 'sin' else [x for x, _ in cv_]
    g.line(*[(x, f(x)) for x in ex], color='blue')
    P = p + (q - p) * 0.5
    P = (P, f(P))
    H = ((P[0] + P[1]) / 2,) * 2
    g.line(P, H, dash=True, color='gray')
    ups = P[1] > P[0]
    g.dot(P, '\\mathrm{P}', 'above left' if ups else 'below right')
    g.dot(H, '\\mathrm{H}', 'below right' if ups else 'above left')
    nm = lambda v: '\\pi' if k == 'sin' and v else str(int(v))
    for v in (p, q):
        g.dot((v, v), f'({nm(v)},\\ {nm(v)})', 'below right' if ups else 'above left')
    g.text((q + e, q + e), 'y = x', 'right')
    return g

def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out

def padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]

def ppow(a, k):
    out = [F(1)]
    for _ in range(k):
        out = pmul(out, a)
    return out

def ptex(a, v):
    t = [trm(a[i], '' if i == 0 else v if i == 1 else f'{v}^{{{i}}}') for i in range(len(a) - 1, -1, -1) if a[i]]
    return add(*(t[::-1] if t and t[0][0] == '-' else t))

def pint(a, k=0):
    return sum((F(c) / (i + k + 1) for i, c in enumerate(a)), F(0))

def marg(g, w, lo, hi):
    out = [F(0)]
    for (i, j), c in g.items():
        a, b = (i, j) if w == 0 else (j, i)
        for bd, s in ((hi, 1), (lo, -1)):
            t = pmul([F(0)] * a + [F(c) * s / (b + 1)], ppow(bd, b + 1))
            out = padd(out, t)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out

O_, I_, V_, W_ = ([F(0)], [F(1)], [F(0), F(1)], [F(1), F(-1)])

DOM = {'sq': ('0 \\leqq x \\leqq 1,\\ 0 \\leqq y \\leqq 1', (O_, I_), (O_, I_)), 'tri': ('0 \\leqq y \\leqq x \\leqq 1', (O_, V_), (V_, I_)), 'tri_': ('0 \\leqq x \\leqq y \\leqq 1', (V_, I_), (O_, V_)), 'sum': ('x \\geqq 0,\\ y \\geqq 0,\\ x + y \\leqq 1', (O_, W_), (O_, W_))}

GS = [{(0, 0): 1}, {(1, 0): 1}, {(0, 1): 1}, {(1, 1): 1}, {(1, 0): 1, (0, 1): 1}, {(1, 0): 2, (0, 1): 1}, {(1, 0): 1, (0, 1): 2}, {(1, 0): 1, (0, 1): 3}, {(1, 0): 3, (0, 1): 1}, {(2, 0): 1}, {(0, 2): 1}, {(2, 1): 1}, {(1, 2): 1}, {(2, 0): 1, (0, 1): 1}, {(1, 0): 1, (0, 2): 1}, {(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 0): 1}, {(2, 0): 1, (0, 2): 1}, {(0, 0): 1, (1, 1): 2}]

def g2tex(g):
    m = lambda z, k: '' if k == 0 else z if k == 1 else f'{z}^{{{k}}}'
    return add(*[trm(c, m('x', i) + m('y', j)) for (i, j), c in sorted(g.items(), key=lambda t: (-t[0][0] - t[0][1], -t[0][0]))])

def g_joint(rng):
    dom = rng.choice(list(DOM))
    g = rng.choice(GS)
    if dom == 'sq' and g == {(0, 0): 1}:
        raise Retry
    D, (y0, y1), (x0, x1) = DOM[dom]
    k = 'c'
    gx, gy = (marg(g, 0, y0, y1), marg(g, 1, x0, x1))
    I = pint(gx)
    c = 1 / I
    fx, fy = ([c * v for v in gx], [c * v for v in gy])
    if c.denominator > 7 or c > 60 or max((F(v).denominator for v in fx + fy)) > 7:
        raise Retry
    EX = pint(fx, 1)
    gt = g2tex(g)
    gp = gt if len(g) == 1 else f'({gt})'
    kf = lambda z: z if gt == '1' else z + gp
    f = {e: c * v for e, v in g.items()}
    prod = {(i, j): a * b for i, a in enumerate(fx) for j, b in enumerate(fy) if a * b}
    ind = dom == 'sq' and prod == f
    st = '連続型の確率変数 $X$，$Y$ の同時確率密度関数が' + dm(f'f(x,\\ y) = \\begin{{cases}} {kf(k)} & \\left({D}\\right) \\\\ 0 & (\\text{{その他}}) \\end{{cases}}') + f'であるとする(${k}$ は定数)．次の問いに答えよ．' + BR + f'(1) 定数 ${k}$ の値を求めよ．' + BR + '(2) $X$，$Y$ それぞれの周辺確率密度関数' + dm('f_{X}(x) = \\int_{-\\infty}^{\\infty} f(x,\\ y)\\,dy,\\qquad f_{Y}(y) = \\int_{-\\infty}^{\\infty} f(x,\\ y)\\,dx') + 'を，$0 \\leqq x \\leqq 1$，$0 \\leqq y \\leqq 1$ の範囲で求めよ．' + BR + '(3) $X$ の期待値 $E(X)$ を求めよ．また，$X$ と $Y$ は独立かどうかを答えよ．ただし，$X$ と $Y$ が独立であるとは，つねに $f(x,\\ y) = f_{X}(x)f_{Y}(y)$ が成り立つことである．'
    B = lambda p, v: ptex(p, v) if len(p) < 2 or p[0] == 0 else f'1 - {v}'
    fn = add(*[trm(v, g2tex({e: 1}) if e != (0, 0) else '') for e, v in sorted(f.items(), key=lambda t: (-t[0][0] - t[0][1], -t[0][0]))])
    fnp = f'\\left({fn}\\right)' if len(f) > 1 else fn
    yn = lambda z: '\\text{独立である}' if z else '\\text{独立でない}'
    Q = {'sq': None, 'tri': (F(1, 4), F(3, 4)), 'tri_': (F(3, 4), F(1, 4)), 'sum': (F(3, 4), F(3, 4))}[dom]
    ev = lambda q, x: sum((a * x ** i for i, a in enumerate(q)))
    if ind:
        why = '$f_{X}(x)f_{Y}(y)$ を計算すると' + dm(f"f_{{X}}(x)f_{{Y}}(y) = {pn_(ptex(fx, 'x'))} \\cdot {pn_(ptex(fy, 'y'))} = {fn} = f(x,\\ y)") + 'となり，つねに等しい(範囲の外では，どちらも $0$ である)．よって，$X$ と $Y$ は独立である．'
    else:
        if Q is None:
            Q = next(((x, y) for x, y in ((F(0), F(0)), (F(1), F(1)), (F(1), F(0)), (F(0), F(1))) if ev(fx, x) * ev(fy, y) != sum((v * x ** i * y ** j for (i, j), v in f.items()))))
        x, y = Q
        fv = sum((v * x ** i * y ** j for (i, j), v in f.items())) if dom == 'sq' else F(0)
        if dom == 'sq':
            why = f'例えば $x = {dfr(x)}$，$y = {dfr(y)}$ とすると $f(x,\\ y) = {dfr(fv)}$ である．一方' + dm(f'f_{{X}}({dfr(x)})f_{{Y}}({dfr(y)}) = {pn(ev(fx, x))} \\cdot {pn(ev(fy, y))} = {dfr(ev(fx, x) * ev(fy, y))}') + 'となり，等しくない．よって，$X$ と $Y$ は独立でない．'
        else:
            why = f'例えば $x = {dfr(x)}$，$y = {dfr(y)}$ とすると，この点は範囲の外にあるので $f(x,\\ y) = 0$ である．一方，$f_{{X}}(x) > 0$，$f_{{Y}}(y) > 0$ なので，$f_{{X}}(x)f_{{Y}}(y) > 0$ となり，等しくない．よって，$X$ と $Y$ は独立でない．'
    gX, fX, fY = (ptex(gx, 'x'), ptex(fx, 'x'), ptex(fy, 'y'))
    many = lambda z: ' + ' in z or ' - ' in z
    tk = lambda z, t: z if t == '1' else z + f'\\left({t}\\right)' if many(t) else z + (' \\cdot ' if t[0] in '\\0123456789' else '') + t
    cg = tk(dfr(c), gX) if c != 1 else gX
    sol = ['(1) 全体の確率は $1$ なので，$f(x,\\ y)$ を範囲全体で積分した値が $1$ になる．まず $y$ で積分すると' + dm(f"\\int_{{{B(y0, 'x')}}}^{{{B(y1, 'x')}}} {kf(k)}\\,dy = {k}\\left[{prim2(g, 1)}\\right]_{{y = {B(y0, 'x')}}}^{{y = {B(y1, 'x')}}}") + dm(f'= {tk(k, gX)}') + 'これを $x$ で積分すると' + dm(f'{k}\\int_{{0}}^{{1}} {pn_(gX)}\\,dx = {trm(I, k)} = 1') + f'よって，${k} = {dfr(c)}$ である．', '(2) $f_{X}(x)$ は，(1) の途中の式から求められる．$0 \\leqq x \\leqq 1$ で' + dm(f'f_{{X}}(x) = {cg}' + (f' = {fX}' if fX != cg and (not many(fX)) else '')) + (dm(f'= {fX}') if fX != cg and many(fX) else '') + '$f_{Y}(y)$ は $x$ で積分する．$0 \\leqq y \\leqq 1$ で' + dm(f"f_{{Y}}(y) = \\int_{{{B(x0, 'y')}}}^{{{B(x1, 'y')}}} {fnp}\\,dx") + dm(f"= \\left[{prim2(f, 0)}\\right]_{{x = {B(x0, 'y')}}}^{{x = {B(x1, 'y')}}} = {fY}"), '(3) 期待値は' + dm(f'E(X) = \\int_{{0}}^{{1}} xf_{{X}}(x)\\,dx') + dm(f"= \\int_{{0}}^{{1}} {pn_(ptex([F(0)] + fx, 'x'))}\\,dx = {dfr(EX)}"), why]
    ans = lambda cc, a, b, e, z: three(f'{k} = {dfr(cc)}', f"f_{{X}}(x) = {ptex(a, 'x')},\\ f_{{Y}}(y) = {ptex(b, 'y')}", f'E(X) = {dfr(e)},\\ {yn(z)}')
    gf = ([I * v for v in gx], [I * v for v in gy])
    wr = [(ans(c, fx, fy, EX, not ind), '$f_{X}(x)f_{Y}(y)$ と $f(x,\\ y)$ を比べよう．'), (ans(I, *gf, EX, ind), '全体の確率が $1$ になるかどうかを確かめよう．'), (ans(c, fx, fy, EX / 2, ind), '$E(X)$ の積分では $x$ をかける．')]
    if c == 1:
        wr[1] = (ans(F(2), fx, fy, EX, ind), '全体の確率が $1$ になるかどうかを確かめよう．')
    return mk('連続型の同時確率密度関数', '標準', st, ans(c, fx, fy, EX, ind), wr, ['(1) 範囲全体での2重積分の値が $1$ になる．'], sol, rng, {'dom': dom})

def pn_(s):
    return f'\\left({s}\\right)' if ' + ' in s or ' - ' in s else s

def prim2(g, w):
    m = lambda z, k: '' if k == 0 else z if k == 1 else f'{z}^{{{k}}}'
    return add(*[trm(F(c, (i, j)[w] + 1), m('x', i + (w == 0)) + m('y', j + (w == 1))) for (i, j), c in sorted(g.items(), key=lambda t: (-t[0][0] - t[0][1], -t[0][0]))])

def f_joint(m):
    d = m['dom']
    if d == 'sq':
        return None
    q = {'tri': [(0, 0), (1, 0), (1, 1)], 'tri_': [(0, 0), (1, 1), (0, 1)], 'sum': [(0, 0), (1, 0), (0, 1)]}[d]
    g = G(True, W=2.9, H=2.9, cap='網かけが $f(x,\\ y) > 0$ となる範囲', ticks=False)
    g.area(*q, color='gray')
    g.line(*q, q[0], color='blue')
    g.line((-0.15, 0), (1.3, 0), color='gray').line((0, -0.15), (0, 1.3), color='gray')
    g.text((1, 0), '1', 'below').text((0, 1), '1', 'left')
    return g

def g_markov3(rng):
    ctx = rng.choice(['swap', 'coin', 'room', 'room', 'line', 'line'])
    if ctx == 'swap':
        u, v = (F(1), F(1, 4))
    elif ctx == 'coin':
        u, v = rng.choice([(F(1, 2), F(1, 8)), (F(1, 3), F(1, 12)), (F(2, 3), F(1, 6)), (F(1, 6), F(1, 24))])
    else:
        u, v = rng.choice([(a, b) for a in (F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1)) for b in (F(1, 4), F(1, 3), F(1, 6), F(1, 2)) if 1 - a - 2 * b != 0 and abs(1 - a - 2 * b) < 1 and (F(2) * b < 1 or a < 1)])
    s = rng.choice([0, 0, 0, 1])
    rho, qs = (1 - u - 2 * v, u / (u + 2 * v))
    if (u + 2 * v).numerator > 12 or qs.denominator > 9:
        raise Retry
    q0 = F(s)
    d0 = F(1 - s)
    first = u == 1 and s == 0
    if ctx in ('swap', 'coin'):
        ini = ['白玉2個', '白玉1個と赤玉1個'][s]
        oth = ['赤玉2個', '白玉1個と赤玉1個'][s]
        dice = {F(1, 2): '硬貨を1枚投げ，表が出たときだけ', F(1, 3): 'さいころを1個投げ，1か2の目が出たときだけ', F(2, 3): 'さいころを1個投げ，4以下の目が出たときだけ', F(1, 6): 'さいころを1個投げ，1の目が出たときだけ', F(1): ''}[u]
        st = f'袋Aに{ini}，袋Bに{oth}が入っている．次の操作をくり返す．' + BR + f'操作：{dice}，袋Aと袋Bからそれぞれ1個ずつ玉を取り出し，取り出した2個を交換してもとの袋にもどす．'.replace('：，', '：') + BR + '$n$ 回の操作のあとで，袋Aの白玉が2個，1個，0個である確率を，それぞれ $p_{n}$，$q_{n}$，$r_{n}$ とする．'
        nm = ['袋Aの白玉が2個', '袋Aの白玉が1個', '袋Aの白玉が0個']
        ex = f'交換するとき，袋Aの白玉が2個ならば，袋Aからは必ず白玉，袋Bからは必ず赤玉が出るので，袋Aの白玉は1個になる(0個のときも同じように，1個になる)．袋Aの白玉が1個ならば，2個になるのは「袋Aから赤玉，袋Bから白玉」のときで，その確率は $\\dfrac{{1}}{{2}} \\cdot \\dfrac{{1}}{{2}} = \\dfrac{{1}}{{4}}$ である．0個になる確率も $\\dfrac{{1}}{{4}}$ である．'
        if u != 1:
            ex += f'操作で実際に交換する確率は ${dfr(u)}$ なので，これらに ${dfr(u)}$ をかける．'
    else:
        nm = ['部屋A', '部屋B', '部屋C'] if ctx == 'room' else ['点A', '点B', '点C']
        w = '部屋A，B，Cが，この順に一列に並んでいて，となりどうしの部屋だけがつながっている．1匹のネズミが，1分ごとに次のように動く．' if ctx == 'room' else '数直線上に，点A，B，Cがこの順に並んでいる．動点Pが，1秒ごとに次のように動く．'
        end = f'{nm[0]}または{nm[2]}にいるときは，確率 ${dfr(u)}$ で{nm[1]}に移り，' + (f'確率 ${dfr(1 - u)}$ でその場にとどまる．' if u != 1 else '')
        if u == 1:
            end = f'{nm[0]}または{nm[2]}にいるときは，必ず{nm[1]}に移る．'
        mid = f'{nm[1]}にいるときは，{nm[0]}と{nm[2]}にそれぞれ確率 ${dfr(v)}$ で移' + (f'り，確率 ${dfr(1 - 2 * v)}$ でその場にとどまる．' if 2 * v != 1 else 'る．')
        un = '分' if ctx == 'room' else '秒'
        st = w + BR + '・' + end + BR + '・' + mid + BR + f'はじめは{nm[s]}にいる．$n$ {un}後に{nm[0]}，{nm[1]}，{nm[2]}にいる確率を，それぞれ $p_{{n}}$，$q_{{n}}$，$r_{{n}}$ とする．'
        ex = ''
    now, nxt = ('$n$ 回目のあとに', '$n + 1$ 回目のあとに') if ctx in ('swap', 'coin') else (f'$n$ {un}後に', f'$n + 1$ {un}後に')
    st += BR + '(1) $q_{n + 1}$ を $q_{n}$ で表せ．' + BR + '(2) $q_{n}$ を $n$ の式で表せ．' + BR + '(3) $p_{n}$ を $n$ の式で表し' + ('($n \\geqq 1$)' if first else '') + '，$\\displaystyle \\lim_{n \\to \\infty} p_{n}$ を求めよ．'

    def geo(c, r):
        if not c or not r:
            return '0'
        b = str(r) if r.denominator == 1 and r > 0 else f'\\left({dfr(r)}\\right)'
        return trm(c, f'{b}^{{n}}') if abs(c) == 1 or b[0] == '\\' else f'{dfr(c)} \\cdot {b}^{{n}}'
    rec = lambda a, b: 'q_{n + 1} = ' + add(trm(a, 'q_{n}'), trm(b, ''))
    qn = lambda c, r=rho, m=qs: 'q_{n} = ' + add(trm(m, ''), geo(c, r))
    c = q0 - qs
    e = 1 - u
    ps = (1 - qs) / 2
    pt = lambda cc, dd: 'p_{n} = ' + add(trm(ps, ''), geo(cc, rho), geo(dd, e))
    lim = lambda x: f'\\lim_{{n \\to \\infty}} p_{{n}} = {dfr(x)}'
    a1, a2, a3 = (rec(rho, u), qn(c), f'{pt(-c / 2, d0 / 2)},\\ {lim(ps)}')
    line = lambda l, *ts: dm(f'{l} = {add(*ts)}')
    sol = ['(1) ' + ex + f'{nxt}「{nm[1]}」となるのは，次の2つの場合である．', f'・{now}「{nm[0]}」または「{nm[2]}」で(確率 $p_{{n}} + r_{{n}}$)，そこから「{nm[1]}」になる(確率 ${dfr(u)}$)．', f'・{now}「{nm[1]}」で(確率 $q_{{n}}$)，そのまま変わらない(確率 ${dfr(1 - 2 * v)}$)．' if 2 * v != 1 else f'・{now}「{nm[1]}」のときは，必ずほかに移るので，確率は $0$ である．']
    if 2 * v == 1:
        sol[1:] = [sol[1].replace('・', ''), sol[2].replace('・', '')]
        sol[0] = sol[0].replace('次の2つの場合である．', '次の場合だけである．')
    sol += ['$p_{n} + q_{n} + r_{n} = 1$ より $p_{n} + r_{n} = 1 - q_{n}$ なので' + dm(f"q_{{n + 1}} = {('' if u == 1 else dfr(u))}(1 - q_{{n}})" + (f" + {trm(1 - 2 * v, 'q_{n}')}" if 2 * v != 1 else '')) + dm(a1), f"(2) $\\alpha = {add(trm(rho, chr(92) + 'alpha'), trm(u, ''))}$ を解くと $\\alpha = {dfr(qs)}$ なので，漸化式は次のように変形できる．" + dm(f"q_{{n + 1}} - {dfr(qs)} = {trm(rho, chr(92) + f'left(q_{{n}} - {dfr(qs)}{chr(92)}right)')}") + f'$q_{{0}} = {s}$ なので，数列 $\\left\\{{q_{{n}} - {dfr(qs)}\\right\\}}$ は，$n = 0$ のときの値が ${dfr(c)}$，公比が ${dfr(rho)}$ の等比数列である．よって' + dm(a2)]
    t3 = '(3) $p_{n}$ と $r_{n}$ の差を調べる．(1) と同じように考えると' + dm(f"p_{{n + 1}} = {add(trm(e, 'p_{n}'), trm(v, 'q_{n}'))}") + dm(f"r_{{n + 1}} = {add(trm(e, 'r_{n}'), trm(v, 'q_{n}'))}") + '辺々をひくと' + dm(f"p_{{n + 1}} - r_{{n + 1}} = {(trm(e, '(p_{n} - r_{n})') if e else '0')}")
    if s == 1:
        t3 += '$p_{0} - r_{0} = 0$ なので，すべての $n$ について $p_{n} = r_{n}$ である．'
        t4 = '$p_{n} + r_{n} = 1 - q_{n}$ なので' + dm('p_{n} = \\dfrac{1}{2}(1 - q_{n})') + dm(f"= {pt(-c / 2, d0 / 2).split(' = ', 1)[1]}")
    elif first:
        t3 += 'なので，$n \\geqq 1$ のとき $p_{n} = r_{n}$ である．'
        t4 = '$p_{n} + r_{n} = 1 - q_{n}$ なので，$n \\geqq 1$ のとき' + dm('p_{n} = \\dfrac{1}{2}(1 - q_{n})') + dm(f"= {pt(-c / 2, d0 / 2).split(' = ', 1)[1]}")
    else:
        t3 += '$p_{0} - r_{0} = 1$ なので' + dm(f'p_{{n}} - r_{{n}} = {geo(F(1), e)}')
        t4 = 'これと $p_{n} + r_{n} = 1 - q_{n}$ をたして $2$ でわると' + dm(f'p_{{n}} = \\dfrac{{1}}{{2}}\\left\\{{(1 - q_{{n}}) + {geo(F(1), e)}\\right\\}}') + dm(f"= {pt(-c / 2, d0 / 2).split(' = ', 1)[1]}")
    sol += [t3, t4, '公比の絶対値が $1$ より小さいので，$n \\to \\infty$ のとき等比数列の部分は $0$ に近づく．' + dm(lim(ps))]
    w = [(three(rec(1 - 2 * v, u) if 2 * v != 1 else rec(u, F(0)), a2, a3), '$p_{n} + r_{n}$ を $1 - q_{n}$ におきかえる．'), (three(a1, qn(-c), a3), '$q_{0}$ の値にあてはめて確かめよう．'), (three(a1, a2, f'{pt(-c / 2, d0 / 2)},\\ {lim(qs if qs != ps else F(1, 2))}'), '$p_{n}$ と $q_{n}$ の極限値を区別しよう．')]
    return mk('3つの状態の確率の漸化式', '標準', st, three(a1, a2, a3), w, ['(1) $p_{n} + q_{n} + r_{n} = 1$ を使って，$p_{n}$ と $r_{n}$ を消去する．', '(3) $p_{n} - r_{n}$ を考える．'], sol, rng, {'uvs': (u, v, s), 'lab': ('2', '1', '0') if ctx in ('swap', 'coin') else ('A', 'B', 'C')})

def f_markov3(m):
    (u, v, s), lab = (m['uvs'], m['lab'])
    fr = lambda x: dfr(x).replace('dfrac', 'frac')
    g = G(False, W=4.6, H=2.2, cap='状態の移り変わり．' + ('数は袋Aの白玉の個数，' if lab[0] == '2' else '') + '矢印のそばの数は確率' + ('(同じ状態にとどまる確率は省略)' if u != 1 or 2 * v != 1 else ''), raw=True)
    for i, c in enumerate(lab):
        g.circ((2.2 * i, 0), 0.4, color='blue')
        g.text((2.2 * i, 0), f'\\mathrm{{{c}}}', 'center')
    for a, b, p, y in ((0, 1, u, 0.16), (1, 0, v, -0.16), (2, 1, u, 0.16), (1, 2, v, -0.16)):
        d = 1 if b > a else -1
        x = 2.2 * a + 0.42 * d
        g.vec((x, y), (1.36 * d, 0))
        g.text((2.2 * (a + b) / 2, y), fr(p), 'above' if y > 0 else 'below')
    return g

ZC = {('two', 5): F(196, 100), ('two', 1): F(258, 100), ('right', 5): F(164, 100), ('right', 1): F(233, 100)}

NS = [(50, 50), (200, 200), (150, 300), (300, 150), (120, 600), (600, 120), (125, 500), (500, 125), (180, 225), (225, 180), (800, 800), (600, 1200), (720, 900)]

def nd(x):
    return f'{float(x):.6f}'.rstrip('0').rstrip('.')

@functools.lru_cache(None)
def _prop_bank():
    out = []
    for n1, n2 in NS:
        w = F(1, n1) + F(1, n2)
        r = F(math.isqrt(w.numerator), math.isqrt(w.denominator))
        assert r * r == w
        for p, s in ((F(1, 2), F(1, 2)), (F(1, 5), F(2, 5)), (F(4, 5), F(2, 5)), (F(1, 10), F(3, 10)), (F(9, 10), F(3, 10))):
            K = p * (n1 + n2)
            if K.denominator > 1:
                continue
            K, sg = (int(K), s * r)
            for k1 in range(1, K):
                k2 = K - k1
                if not 5 <= k2 <= n2 - 5 or not 5 <= k1 <= n1 - 5:
                    continue
                a, b = (F(k1, n1), F(k2, n2))
                z = (a - b) / sg
                if not F(1, 2) <= abs(z) <= F(16, 5) or (z * 100).denominator > 1 or (a * 1000).denominator > 1 or ((b * 1000).denominator > 1):
                    continue
                out.append((n1, n2, k1, k2, p, r, sg, a, b, z))
    return out

CX = [('ある製品を2つの工場A，Bでつくっている', '工場Aの製品', '工場Bの製品', '不良品', '個', '不良率', (F(1, 10), F(1, 5))), ('2つの町A，Bで，新しい図書館の建設について調査した', 'A町の住民', 'B町の住民', '賛成', '人', '賛成率', (F(1, 2), F(4, 5))), ('2種類の種子A，Bの発芽について調べた', '種子A', '種子B', '発芽したもの', '粒', '発芽率', (F(4, 5), F(9, 10))), ('2つの学校A，Bで，自転車通学について調査した', 'A校の学生', 'B校の学生', '自転車通学をしている人', '人', '自転車通学の割合', (F(1, 5), F(1, 2)))]

def g_twoprop(rng):
    c0, na, nb, ev, un, rt, ps = rng.choice(CX)
    side, lev = (rng.choice(['two', 'two', 'right']), rng.choice([5, 5, 1]))
    c = ZC[side, lev]
    want = rng.random() < 0.55
    B = [q for q in _prop_bank() if q[4] in ps and abs(abs(q[9]) - c) >= F(5, 100) and (side == 'two' or q[9] > 0) and ((abs(q[9]) > c) == want)]
    n1, n2, k1, k2, p, r, sg, a, b, z = rng.choice(B)
    rej = abs(z) > c
    H = 'p_{1} \\neq p_{2}' if side == 'two' else 'p_{1} > p_{2}'
    q_ = f'{rt}に差があるといえるか' if side == 'two' else f'Aの{rt}はBの{rt}より高いといえるか'
    st = f'{c0}．{na}から無作為に選んだ ${n1}$ {un}のうち{ev}は ${k1}$ {un}，{nb}から無作為に選んだ ${n2}$ {un}のうち{ev}は ${k2}$ {un}であった．{q_}を，有意水準 ${lev}\\ \\%$ で検定したい．A，Bの母比率({rt})を $p_{{1}}$，$p_{{2}}$，標本比率を $\\hat{{p}}_{{1}}$，$\\hat{{p}}_{{2}}$ とし，標本の大きさを $n_{{1}}$，$n_{{2}}$ とする．' + '帰無仮説 $H_{0}:\\ p_{1} = p_{2}$ が正しいとき，2つの標本を合わせて求めた比率を $\\hat{p}$ とすると' + dm('Z = \\dfrac{\\hat{p}_{1} - \\hat{p}_{2}}{\\sqrt{\\hat{p}(1 - \\hat{p})\\left(\\dfrac{1}{n_{1}} + \\dfrac{1}{n_{2}}\\right)}}') + 'は，近似的に標準正規分布 $N(0,\\ 1)$ に従う．' + BR + '(1) 対立仮説 $H_{1}$ を書け．また，$\\hat{p}$ の値を求めよ．' + BR + '(2) $Z$ の値を求めよ．' + BR + '(3) 検定の結論を述べよ．' + BR + '必要ならば，$P(Z \\geqq 1.64) = 0.05$，$P(Z \\geqq 1.96) = 0.025$，$P(Z \\geqq 2.33) = 0.01$，$P(Z \\geqq 2.58) = 0.005$ を使ってよい．'
    yes = f'{rt}に差があるといえる' if side == 'two' else f'Aの{rt}のほうが高いといえる'
    nop = f'{rt}に差があるとはいえない' if side == 'two' else f'Aの{rt}のほうが高いとはいえない'
    con = lambda x: f"\\allowbreak \\text{{帰無仮説は棄却され{('る' if x else 'ない')}}}\\ \\allowbreak \\text{{({(yes if x else nop)})}}"
    f1 = lambda h, v: f'H_{{1}}:\\ {h},\\ {{\\hat{{p}} = {nd(v)}}}'
    f2 = lambda v: f'{{Z = {nd(v)}}}'
    reg = f'|Z| \\geqq {nd(c)}' if side == 'two' else f'Z \\geqq {nd(c)}'
    sol = [f"(1) {('「差があるか」を調べるので，両側検定である' if side == 'two' else '「Aのほうが高いか」を調べるので，片側検定(右側)である')}．対立仮説は $H_{{1}}:\\ {H}$ である．2つの標本を合わせると" + dm(f'\\hat{{p}} = \\dfrac{{{k1} + {k2}}}{{{n1} + {n2}}} = \\dfrac{{{k1 + k2}}}{{{n1 + n2}}} = {nd(p)}'), '(2) それぞれの標本比率は' + dm(f'\\hat{{p}}_{{1}} = \\dfrac{{{k1}}}{{{n1}}} = {nd(a)},\\qquad \\hat{{p}}_{{2}} = \\dfrac{{{k2}}}{{{n2}}} = {nd(b)}') + '分母の根号の中は' + dm(f'{nd(p)} \\times {nd(1 - p)} \\times \\left(\\dfrac{{1}}{{{n1}}} + \\dfrac{{1}}{{{n2}}}\\right) = {nd(p * (1 - p))} \\times {dfr(r * r)} = {(nd(sg * sg) if (sg * sg * 10 ** 6).denominator == 1 else dfr(sg * sg))}') + 'なので' + dm(f'Z = \\dfrac{{{nd(a)} - {nd(b)}}}{{{nd(sg)}}} = \\dfrac{{{nd(a - b)}}}{{{nd(sg)}}} = {nd(z)}'), f"(3) 有意水準 ${lev}\\ \\%$ の{('両側検定なので，片側の確率は $' + nd(F(lev, 200)) + '$ である．' if side == 'two' else '片側検定である．')}棄却域は ${reg}$ となる．" + (f'$|Z| = {nd(abs(z))}$' if side == 'two' else f'$Z = {nd(z)}$') + f" ${('>' if rej else '<')} {nd(c)}$ なので，$Z$ の値は棄却域に入{('る' if rej else 'らない')}．", f"よって，帰無仮説は棄却され{('る' if rej else 'ない')}．つまり，{(yes if rej else nop)}．" + ('' if rej else '(「等しい」ことが示されたわけではない．)')]
    a1, a2 = (f1(H, p), f2(z))
    H2 = 'p_{1} > p_{2}' if side == 'two' else 'p_{1} \\neq p_{2}'
    wr = [(three(a1, a2, con(not rej)), f'棄却域は ${reg}$ である．'), (three(a1, f2(-z), con(not rej)), '$\\hat{p}_{1} - \\hat{p}_{2}$ の符号を確かめよう．'), (three(f1(H2, p), a2, con(rej)), '「差があるか」なら両側，「高いか」なら片側である．')]
    return mk('2つの母比率の差の検定', '標準', st, three(a1, a2, con(rej)), wr, ['(1) $\\hat{p}$ は，2つの標本を合わせた全体での割合である．'], sol, rng, {'z': float(z), 'c': float(c), 'side': side})

def f_twoprop(m):
    from .v_fig import REJ_, npdf
    from .v_fig import two as two_
    return two_(npdf, m['c'], f"{m['c']:.2f}", REJ_, x='z', st=m['z'], side=m['side'])

PT = lambda k, nm, g, u, h=0.5, lv='標準': ProblemType(k, nm, lv, g, intro='', points=10, height=h, unit=u + '(編入対策)')

FIG = {'hn_rotyx': f_rotyx, 'hn_joint': f_joint, 'hn_markov3': f_markov3, 'hn_twoprop': f_twoprop}

CALC = with_answer_fig([PT('hn_rotyx', '直線 y = x のまわりの回転体の体積', often(g_rotyx), '1変数の微分積分', 0.48, '発展')], FIG)

SER = [PT('hn_seqconv', '漸化式で定めた数列の収束(単調で有界)', often(g_seqconv), '級数', 0.5)]

PD = [PT('hn_degen', '判定式が 0 になる停留点の極値の判定', often(g_degen, 60), '偏微分・重積分', 0.48, '発展')]

EI = [PT('hn_fromeig', '固有値と固有ベクトルから行列を求める', g_fromeig, '固有値と内積', 0.48)]

PS = with_answer_fig([PT('hn_joint', '連続型の同時確率密度関数(周辺分布・期待値・独立)', often(g_joint, 60), '確率と統計'), PT('hn_markov3', '3つの状態の確率の漸化式', often(g_markov3, 60), '確率と統計'), PT('hn_twoprop', '2つの母比率の差の検定', g_twoprop, '確率と統計')], FIG)
