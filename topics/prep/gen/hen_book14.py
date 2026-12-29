# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import functools
import math

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import _char3, _sym_bank, char_tex, eig_sol, prim, shift, trm
from .hen_book12 import dec
from .hen_book13 import with_situation
from .hen_book2 import PT
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .lx_book import cv, mt
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .tr_linalg import null_basis
from .vb_book import add


L = '\\lambda'

def lim_dec(x, k=4):
    return (F(x) * 10 ** k).denominator == 1

DATA = [('5人の学生について，1週間の学習時間 $x$(時間)と，小テストの点数 $y$(点)を調べた', 1), ('ある製品を5日間作り，その日の気温 $x$(度)と，不良品の個数 $y$(個)を調べた', 1), ('5つの商品について，価格 $x$(百円)と，1日の販売数 $y$(個)を調べた', -1), ('5本の試験片について，加えた力 $x$(kN)と，のび $y$(mm)を測定した', 1), ('5台の中古の機械について，使用年数 $x$(年)と，価格 $y$(万円)を調べた', -1), ('5つの店舗について，広告の回数 $x$(回)と，売上 $y$(十万円)を調べた', 1)]

def pair(rng, sg):
    dx = [rng.randint(-4, 4) for _ in range(4)]
    dy = [sg * rng.randint(1, 2) * a + rng.randint(-3, 3) for a in dx]
    dx.append(-sum(dx))
    dy.append(-sum(dy))
    if abs(dx[4]) > 5 or max(map(abs, dy)) > 9 or len(set(dx)) < 4 or (len(set(dy)) < 3):
        raise Retry
    a, b, c = (sum((p * q for p, q in zip(u, v))) for u, v in ((dx, dx), (dy, dy), (dx, dy)))
    if not a or not b or a > 40 or (math.isqrt(a * b) ** 2 != a * b):
        raise Retry
    r, k = (F(c, math.isqrt(a * b)), F(c, a))
    if not F(1, 2) <= sg * r < 1 or not lim_dec(r, 2) or (not lim_dec(k, 1)):
        raise Retry
    mx = rng.randint(1 - min(dx), 7 - min(dx))
    my = rng.randint(max(2, 1 - min(dy)), 20 - max(dy))
    return ([mx + d for d in dx], [my + d for d in dy], dx, dy, mx, my, a, b, c, r, k)

def g_stat(rng):
    text, sg = rng.choice(DATA)
    X, Y, dx, dy, mx, my, a, b, c, r, k = pair(rng, sg)
    kind = rng.choice(['mean', 'prop', 'size'])
    al = lambda s, V: f'{s} & ' + ' & '.join(map(str, V))
    table = f"\\begin{{array}}{{c|ccccc}} {al('x', X)} \\\\ \\hline {al('y', Y)} \\end{{array}}"
    z = F(196, 100)
    if kind == 'mean':
        n = rng.choice([16, 25, 49, 64, 100, 196, 400])
        s = rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12])
        e = z * s / math.isqrt(n)
        if not lim_dec(e, 3) or not F(1, 5) < e < 6:
            raise Retry
        nm, u, m = rng.choice([('内容量', 'g', rng.randint(150, 500)), ('長さ', 'mm', rng.randint(80, 300)), ('寿命', '時間', rng.randint(600, 1500)), ('重さ', 'g', rng.randint(60, 250))])
        q3 = f'ある工場の製品の{nm}は正規分布に従い，母標準偏差は ${s}$({u})である．製品を ${n}$ 個無作為に選んで測ると，{nm}の平均は ${m}$({u})であった．母平均 $m$ の信頼度 $95\\ \\%$ の信頼区間を求めよ．'
        A3 = f'{dec(m - e)} \\leqq m \\leqq {dec(m + e)}'
        s3 = f'(3) 標本平均を $\\overline{{X}}$，標本の大きさを $n$，母標準偏差を $\\sigma$ とすると，母平均の信頼度 $95\\ \\%$ の信頼区間は' + dm('\\overline{X} - 1.96 \\cdot \\dfrac{\\sigma}{\\sqrt{n}} \\leqq m \\leqq \\overline{X} + 1.96 \\cdot \\dfrac{\\sigma}{\\sqrt{n}}') + 'ここで' + dm(f'1.96 \\cdot \\dfrac{{{s}}}{{\\sqrt{{{n}}}}} = 1.96 \\cdot \\dfrac{{{s}}}{{{math.isqrt(n)}}} = {dec(e)}') + 'なので' + dm(f'{m} - {dec(e)} \\leqq m \\leqq {m} + {dec(e)}') + 'つまり' + dm(A3)
        bad = [(f'{dec(m - f)} \\leqq m \\leqq {dec(m + f)}', w) for f, w in ((z * s, '標準偏差を $\\sqrt{n}$ でわる．'), (e / 2, '区間の片側の幅を確かめよう．'), (2 * e, '区間の片側の幅を確かめよう．'), (e * 3, '計算を確かめよう．'))]
        v = (float(s), n, m)
    elif kind == 'prop':
        n = rng.choice([100, 400, 900, 1600, 2500])
        q = F(rng.choice([1, 2, 5, 8, 9]), 10)
        sd = F(math.isqrt(int(q * (1 - q) * 100)), 10)
        e = z * sd / math.isqrt(n)
        if not lim_dec(e, 4):
            raise Retry
        who, what = rng.choice([('ある都市の世帯から', 'ある番組を見ていた世帯'), ('ある工場の製品から', '規格に合う製品'), ('ある大学の学生から', '自転車で通学している学生'), ('ある地域の住民から', 'ある計画に賛成の人')])
        un = {'世帯': '世帯', '製品': '個'}.get(what[-2:], '人')
        q3 = f'{who}，${n}${un}を無作為に選んで調べると，{what}は ${int(n * q)}${un}であった．{what}の母比率 $p$ の信頼度 $95\\ \\%$ の信頼区間を求めよ．'
        A3 = f'{dec(q - e)} \\leqq p \\leqq {dec(q + e)}'
        s3 = f'(3) 標本比率は $\\hat{{p}} = \\dfrac{{{int(n * q)}}}{{{n}}} = {dec(q)}$ である．標本の大きさ $n$ は十分に大きいので，母比率の信頼度 $95\\ \\%$ の信頼区間は' + dm('\\hat{p} - 1.96\\sqrt{\\dfrac{\\hat{p}(1 - \\hat{p})}{n}} \\leqq p \\leqq \\hat{p} + 1.96\\sqrt{\\dfrac{\\hat{p}(1 - \\hat{p})}{n}}') + 'ここで' + dm(f'1.96\\sqrt{{\\dfrac{{{dec(q)} \\cdot {dec(1 - q)}}}{{{n}}}}} = 1.96 \\cdot \\dfrac{{{dec(sd)}}}{{{math.isqrt(n)}}} = {dec(e)}') + 'なので' + dm(f'{dec(q)} - {dec(e)} \\leqq p \\leqq {dec(q)} + {dec(e)}') + 'つまり' + dm(A3)
        bad = [(f'{dec(q - f)} \\leqq p \\leqq {dec(q + f)}', w) for f, w in ((e / 2, '区間の片側の幅を確かめよう．'), (2 * e, '区間の片側の幅を確かめよう．'), (e * 3 / 4, '計算を確かめよう．'), (e / 4, '計算を確かめよう．')) if lim_dec(f)]
        if len(bad) < 3:
            bad += [(f'{dec(q - e + F(j, 100))} \\leqq p \\leqq {dec(q + e + F(j, 100))}', '標本比率を確かめよう．') for j in (1, 2, -1)]
        v = (float(q), n)
    else:
        s, w = rng.choice([(5, 2), (10, 2), (10, 4), (5, 1), (20, 4), (15, 2), (15, 4), (20, 2), (10, 5), (25, 10), (12, 3), (8, 2), (12, 4), (6, 2), (20, 5), (30, 5), (16, 4), (18, 4)])
        t = 2 * z * s / w
        if not lim_dec(t, 1) or t > 40:
            raise Retry
        n = math.ceil(t * t)
        nm, u = rng.choice([('内容量', 'g'), ('長さ', 'mm'), ('重さ', 'g'), ('寿命', '時間')])
        q3 = f'ある工場の製品の{nm}は正規分布に従い，母標準偏差は ${s}$({u})である．母平均の信頼度 $95\\ \\%$ の信頼区間の幅を ${w}$({u})以下にしたい．標本の大きさ $n$ を，いくつ以上にすればよいか．'
        A3 = f'n \\geqq {n}'
        s3 = '(3) 母標準偏差を $\\sigma$ とすると，信頼区間の幅(右端の値から左端の値をひいたもの)は' + dm('2 \\cdot 1.96 \\cdot \\dfrac{\\sigma}{\\sqrt{n}}') + 'なので，条件は' + dm(f'2 \\cdot 1.96 \\cdot \\dfrac{{{s}}}{{\\sqrt{{n}}}} \\leqq {w}') + dm(f'\\sqrt{{n}} \\geqq \\dfrac{{2 \\cdot 1.96 \\cdot {s}}}{{{w}}} = {dec(t)}') + '両辺を2乗して' + dm(f'n \\geqq {dec(t)}^{{2}} = {dec(t * t)}') + f'$n$ は自然数なので，${n}$ 以上にすればよい．'
        bad = [(f'n \\geqq {q}', w_) for q, w_ in ((math.floor(t * t), '小数点以下を切り上げる．'), (math.ceil(t), '最後に2乗するのを忘れていないか．'), (math.ceil(t * t / 4), '幅は，片側の長さの2倍である．'), (4 * n, '計算を確かめよう．')) if q != n]
        v = (s, w)
    st = text + 'ところ，次のようになった．' + dm(table) + '次の問いに答えよ．ただし，$n$ 個のデータについて，偏差の2乗の和を $n$ でわったものを標本分散，$n - 1$ でわったものを不偏分散という．また，標準正規分布に従う確率変数 $Z$ について，$P(|Z| \\leqq 1.96) = 0.95$ とする．' + BR + '(1) $x$ の標本分散と不偏分散を求めよ．' + BR + '(2) $x$ と $y$ の相関係数 $r$ と，$y$ の $x$ への回帰直線の方程式を求めよ．' + BR + '(3) (上のデータとは別の問題)' + q3
    m_ = lambda V: f"\\dfrac{{{' + '.join(map(str, V))}}}{{5}} = \\dfrac{{{sum(V)}}}{{5}} = {sum(V) // 5}"
    sq = lambda V: ' + '.join((f'{pn(d)}^{{2}}' for d in V))
    dv = f"\\begin{{array}}{{c|ccccc}} {al('x - \\overline{x}', dx)} \\\\ {al('y - \\overline{y}', dy)} \\end{{array}}"
    c0 = my - k * mx
    line = 'y = ' + add(co_dec(k, 'x'), dec(c0) if c0 >= 0 else '-' + dec(-c0))
    ab = math.isqrt(a * b)
    sol = [f'(1) $x$ の平均は' + dm(f'\\overline{{x}} = {m_(X)}') + '偏差の2乗の和を $S_{xx}$ とすると' + dm(f'S_{{xx}} = {sq(dx)} = {a}') + 'よって' + dm(f'\\text{{標本分散}}\\ \\dfrac{{{a}}}{{5}} = {dec(F(a, 5))},\\qquad \\text{{不偏分散}}\\ \\dfrac{{{a}}}{{4}} = {dec(F(a, 4))}'), f'(2) $y$ の平均は' + dm(f'\\overline{{y}} = {m_(Y)}') + 'なので，偏差は次のようになる．' + dm(dv) + '$y$ の偏差の2乗の和を $S_{yy}$，$x$ と $y$ の偏差の積の和を $S_{xy}$ とすると' + dm(f'S_{{yy}} = {sq(dy)} = {b}') + dm(f"S_{{xy}} = {' + '.join((f'{pn(p)} \\cdot {pn(q)}' for p, q in zip(dx, dy)))} = {c}") + 'よって，相関係数は' + dm(f'r = \\dfrac{{S_{{xy}}}}{{\\sqrt{{S_{{xx}}S_{{yy}}}}}} = \\dfrac{{{c}}}{{\\sqrt{{{a} \\cdot {b}}}}} = \\dfrac{{{c}}}{{{ab}}} = {dec(r)}') + '回帰直線は，傾きが $\\dfrac{S_{xy}}{S_{xx}}$ で，点 $(\\overline{x},\\ \\overline{y})$ を通るので' + dm(f'\\dfrac{{S_{{xy}}}}{{S_{{xx}}}} = \\dfrac{{{c}}}{{{a}}} = {dec(k)}') + dm(f"y - {my} = {co_dec(k, f'(x - {mx})')}\\quad \\text{{つまり}}\\quad {line}"), s3]
    ans = [f'\\text{{標本分散}}\\ {dec(F(a, 5))},\\ \\text{{不偏分散}}\\ {dec(F(a, 4))}', f'r = {dec(r)},\\ {line}', A3]
    return mk_('統計の小問集', st, ans, bad, ['(1) 平均を求め，それぞれの値から平均をひいた偏差を表にする．', '(2) 相関係数も回帰直線も，偏差の2乗の和と，偏差の積の和から求められる．', '(3) 信頼区間の公式を書いてから，数を代入する．'], sol, rng, {'kind': kind, 'X': X, 'Y': Y, 'k': float(k), 'c': float(c0), 'v': v})

def co_dec(k, s):
    k = F(k)
    return ('-' if k < 0 else '') + ('' if abs(k) == 1 else dec(abs(k))) + s

def f_stat(m):
    X, Y, k, c = (m['X'], m['Y'], m['k'], m['c'])
    x0, x1 = (max(0, min(X) - 0.7), max(X) + 0.7)
    if c + k * x0 < 0:
        x0 = -c / k
    if c + k * x1 < 0:
        x1 = -c / k
    mx, my = (sum(X) / 5, sum(Y) / 5)
    return {'kind': 'paths', 'curves': [{'pts': [(mx, 0), (mx, my), (0, my)], 'color': 'gray', 'dash': True}, {'pts': [(x0, c + k * x0), (x1, c + k * x1)], 'color': 'red'}], 'points': [(x, y, '', 'above') for x, y in zip(X, Y)], 'texts': [(mx, my, '(\\overline{x},\\ \\overline{y})', 'below right' if k > 0 else 'above right')], 'x': 'x', 'y': 'y', 'W': 5.6, 'H': 3.6, 'caption': '散布図と回帰直線．回帰直線は，点 $(\\overline{x},\\ \\overline{y})$ を通る'}

pc = lambda v: f'{dec(100 * F(v))}\\ \\%'

DEF = 'ただし，事象 $H$ が起こったときに事象 $A$ が起こる条件つき確率を $P_{H}(A)$ と表す．'

def g_bayes(rng):
    kind = rng.choice(['fac', 'box', 'test', 'coin'])
    if kind == 'fac':
        w = rng.choice([(50, 30, 20), (40, 40, 20), (60, 30, 10), (50, 20, 30), (40, 35, 25), (30, 50, 20), (45, 35, 20), (20, 50, 30), (25, 25, 50), (60, 20, 20)])
        d = rng.sample([1, 2, 3, 4, 5, 6, 8], 3)
        W, D = ([F(x, 100) for x in w], [F(x, 100) for x in d])
        t = [x * y for x, y in zip(W, D)]
        p, i = (sum(t), rng.randrange(3))
        q = t[i] / p
        g = F(rng.choice([1, 2, 3, 4, 5, 6]), 2) / 100
        j = max(range(3), key=lambda n: d[n])
        x = (g - p + t[j]) / W[j]
        if q.denominator > 40 or q == F(w[i], 100) or (not 0 < x < D[j]) or (not lim_dec(100 * x, 1)) or (g >= p):
            raise Retry
        N = 'ABC'
        goods = rng.choice(['部品', '電球', 'ねじ', '基板'])
        st = f'ある{goods}は，工場 A，B，C で作られていて，その割合は，全体の ${pc(W[0])}$，${pc(W[1])}$，${pc(W[2])}$ である．不良品の割合は，工場 A の製品で ${pc(D[0])}$，工場 B の製品で ${pc(D[1])}$，工場 C の製品で ${pc(D[2])}$ である．全体から1個を無作為に取り出す．次の問いに答えよ．' + DEF + BR + '(1) 取り出した1個が不良品である確率を求めよ．' + BR + f'(2) 取り出した1個が不良品であったとき，それが工場 {N[i]} の製品である確率を求めよ．' + BR + f'(3) 工場 {N[j]} の不良品の割合だけを下げて，(1) の確率を ${dec(g)}$ 以下にしたい．工場 {N[j]} の不良品の割合を，何 $\\%$ 以下にすればよいか．'
        rest = [n for n in range(3) if n != j]
        sol = ['(1) 取り出した1個が工場 A，B，C の製品である事象を，それぞれ $A$，$B$，$C$ とし，不良品である事象を $H$ とする．$H$ は，$A$，$B$，$C$ のどれかとともに起こるので' + dm('P(H) = P(A)P_{A}(H) + P(B)P_{B}(H) + P(C)P_{C}(H)') + dm('= ' + ' + '.join((f'{dec(a)} \\cdot {dec(b)}' for a, b in zip(W, D))) + ' = ' + ' + '.join(map(dec, t)) + f' = {dec(p)}'), f'(2) 求めるのは $P_{{H}}({N[i]})$ である．(1) の計算の中の値を使って' + dm(f'P_{{H}}({N[i]}) = \\dfrac{{P({N[i]} \\cap H)}}{{P(H)}} = \\dfrac{{P({N[i]})P_{{{N[i]}}}(H)}}{{P(H)}} = \\dfrac{{{dec(t[i])}}}{{{dec(p)}}} = {dfr(q)}'), f'(3) 工場 {N[j]} の不良品の割合を $x$ とおくと，(1) の確率は' + dm(f'{dec(t[rest[0]])} + {dec(t[rest[1]])} + {dec(W[j])}x') + 'になる．条件は' + dm(f'{dec(t[rest[0]] + t[rest[1]])} + {dec(W[j])}x \\leqq {dec(g)}') + dm(f'{dec(W[j])}x \\leqq {dec(g - t[rest[0]] - t[rest[1]])}') + dm(f'x \\leqq {dec(x)}') + f'よって，${pc(x)}$ 以下にすればよい．']
        ans = [dec(p), dfr(q), f'{pc(x)}\\ \\text{{以下}}']
        bad = [(f'{pc(y)}\\ \\text{{以下}}', w_) for y, w_ in ((g, 'ほかの工場の不良品も考える．'), (x / 2, '計算を確かめよう．'), (g - p + t[j], f'工場 {N[j]} の製品の割合でわるのを忘れていないか．'), (x + F(1, 100), '計算を確かめよう．'), (x + F(2, 100), '計算を確かめよう．')) if y != x and lim_dec(100 * y)]
        hints = ['(1) どの工場の製品かで3つの場合に分けて，確率をたす．', '(2) 分母は (1) の確率，分子は (1) の計算の中の1つの項になる．', '(3) 下げる工場の割合を $x$ とおいて，(1) と同じ式を作る．']
        v = (list(map(float, W)), list(map(float, D)), i, j, float(g))
    elif kind == 'test':
        r, s, f = (F(rng.choice([1, 2, 4, 5, 10, 20]), 100), F(rng.choice([70, 80, 90, 95, 60]), 100), F(rng.choice([5, 10, 20, 2, 4]), 100))
        p = r * s + (1 - r) * f
        q, p2 = (r * s / p, r * s * s + (1 - r) * f * f)
        q2 = r * s * s / p2
        if q.denominator > 60 or q2.denominator > 130 or (not lim_dec(p2, 6)):
            raise Retry
        h, y, n = rng.choice([('ある病気にかかっている人', '検査で陽性と判定される', 'かかっていない人'), ('ある故障のある機械', '診断で異常と判定される', '故障のない機械'), ('ある物質をふくむ試料', '試験で陽性と判定される', 'ふくまない試料')])
        o = {'人': '人', '械': '台', '料': '個'}[h[-1]]
        st = f'{h}の割合は，全体の ${pc(r)}$ である．{h}は ${pc(s)}$ の確率で，{n}は ${pc(f)}$ の確率で，{y}．全体から1{o}を無作為に選ぶ．次の問いに答えよ．' + DEF + BR + f'(1) 選んだ1{o}が，{y}確率を求めよ．' + BR + f"(2) 選んだ1{o}が，1回目に{y[y.index('で') + 1:].replace('される', 'されたとき')}，それが{h}である確率を求めよ．" + BR + f"(3) 同じ1{o}を2回調べて，2回とも同じ判定({y[y.index('で') + 1:y.index('と')]})が出たとき，それが{h}である確率を求めよ．ただし，{h}であるかどうかがわかっているとき，1回目と2回目の判定は独立であるとする．"
        d6 = lambda z: f'{float(z):.6f}'.rstrip('0')
        sol = [f"(1) 選んだ1{o}が，{h}である事象を $A$，そうでない事象を $B$ とし，1回の判定で{y[y.index('で') + 1:y.index('と')]}と出る事象を $H$ とする．" + dm('P(H) = P(A)P_{A}(H) + P(B)P_{B}(H)') + dm(f'= {dec(r)} \\cdot {dec(s)} + {dec(1 - r)} \\cdot {dec(f)} = {dec(r * s)} + {dec((1 - r) * f)} = {dec(p)}'), '(2) 求めるのは $P_{H}(A)$ である．' + dm(f'P_{{H}}(A) = \\dfrac{{P(A)P_{{A}}(H)}}{{P(H)}} = \\dfrac{{{dec(r * s)}}}{{{dec(p)}}} = {dfr(q)}'), '(3) 2回とも同じ判定が出る事象を $K$ とする．$A$ のとき，$B$ のときのそれぞれで，2回の判定は独立なので' + dm(f'P_{{A}}(K) = {dec(s)}^{{2}},\\qquad P_{{B}}(K) = {dec(f)}^{{2}}') + 'よって' + dm(f'P(K) = {dec(r)} \\cdot {dec(s)}^{{2}} + {dec(1 - r)} \\cdot {dec(f)}^{{2}} = {d6(r * s * s)} + {d6((1 - r) * f * f)} = {d6(p2)}') + dm(f'P_{{K}}(A) = \\dfrac{{P(A)P_{{A}}(K)}}{{P(K)}} = \\dfrac{{{d6(r * s * s)}}}{{{d6(p2)}}} = {dfr(q2)}')]
        ans = [dec(p), dfr(q), dfr(q2)]
        bad = [(dfr(y_), w_) for y_, w_ in ((q * q, '条件つき確率を2乗しても，2回の場合の確率にはならない．'), (q, '2回目の判定も使う．'), (s * s, '求めるのは，判定が出たときの条件つき確率である．'), (1 - q2, 'どちらの事象の確率かを確かめよう．')) if y_ != q2]
        hints = ['(1) 2つの場合に分けて，確率をたす．', '(2) 分母は (1) の確率になる．', '(3) (1)，(2) の $P_{A}(H)$，$P_{B}(H)$ を，2回分の確率におきかえる．']
        v = (float(r), float(s), float(f))
    else:
        if kind == 'box':
            na, nb = rng.choice([(5, 5), (10, 10), (6, 6), (4, 4), (8, 8), (10, 5), (6, 3), (8, 4)])
            a, b = (rng.randint(1, na - 1), rng.randint(1, nb - 1))
            x, y = (F(a, na), F(b, nb))
            if x == y or x + y == 1:
                raise Retry
            col = rng.choice(['赤玉', '青玉', '当たりくじ'])
            ot = {'赤玉': '白玉', '青玉': '白玉', '当たりくじ': 'はずれくじ'}[col]
            un = '本' if 'くじ' in col else '個'
            head = f'外見では区別できない2つの箱 A，B がある．箱 A には{col} ${a}${un}と{ot} ${na - a}${un}，箱 B には{col} ${b}${un}と{ot} ${nb - b}${un}が入っている．2つの箱から1つを無作為に選び，選んだ箱から1{un}を取り出す．'
            q1, h, one = (f'取り出した1{un}が{col}である確率を求めよ．', f'取り出した1{un}が{col}であった', f'選んだ箱が箱 A である事象を $A$，箱 B である事象を $B$，取り出した1{un}が{col}である事象を $H$ とする．')
            q2 = f'{h}とき，選んだ箱が箱 A である確率を求めよ．'
            q3 = f'{h}とき，それをもとの箱にもどして，同じ箱からもう一度1{un}を取り出す．それも{col}である確率を求めよ．'
            z = (x * x + y * y) / (x + y)
        else:
            x, y = rng.choice([(F(2, 3), F(1, 3)), (F(3, 4), F(1, 4)), (F(3, 5), F(2, 5)), (F(1, 2), F(1, 3)), (F(1, 2), F(1, 4)), (F(3, 4), F(1, 2)), (F(4, 5), F(1, 5)), (F(4, 5), F(2, 5)), (F(3, 5), F(1, 5)), (F(2, 3), F(1, 2)), (F(1, 2), F(1, 5)), (F(4, 5), F(1, 2))])
            c = rng.choice([F(9, 10), F(95, 100), F(99, 100), F(4, 5)])
            ra, th = (x / y, c / (1 - c))
            z = next((n for n in range(1, 99) if ra ** n >= th))
            if not 3 <= z <= 7:
                raise Retry
            th = int(th)
            head = f'見た目では区別できない2枚の硬貨 A，B がある．1回投げて表が出る確率は，硬貨 A では ${dfr(x)}$，硬貨 B では ${dfr(y)}$ である．2枚から1枚を無作為に選んで投げる．'
            q1, q2, one = ('1回投げて，表が出る確率を求めよ．', '1回投げて表が出たとき，選んだ硬貨が A である確率を求めよ．', '選んだ硬貨が A である事象を $A$，B である事象を $B$，1回投げて表が出る事象を $H$ とする．')
            q3 = f'選んだ硬貨を $n$ 回続けて投げると，$n$ 回とも表が出た．このとき，選んだ硬貨が A である確率が ${dec(c)}$ 以上になるような，最小の自然数 $n$ を求めよ．'
        p, q = ((x + y) / 2, x / (x + y))
        if q.denominator > 40 or F(z).denominator > 90:
            raise Retry
        hf = '\\dfrac{1}{2}'
        st = head + '次の問いに答えよ．' + DEF + BR + '(1) ' + q1 + BR + '(2) ' + q2 + BR + '(3) ' + q3
        sol = ['(1) ' + one + '$A$ と $B$ の2つの場合に分けて' + dm('P(H) = P(A)P_{A}(H) + P(B)P_{B}(H)') + dm(f'= {hf} \\cdot {dfr(x)} + {hf} \\cdot {dfr(y)} = {dfr(p)}'), '(2) 求めるのは $P_{H}(A)$ である．' + dm(f'P_{{H}}(A) = \\dfrac{{P(A)P_{{A}}(H)}}{{P(H)}} = \\left({hf} \\cdot {dfr(x)}\\right) \\div {dfr(p)} = {dfr(q)}')]
        if kind == 'box':
            sol.append('(3) 2回とも' + col + 'である事象を $K$ とする．もとにもどすので，同じ箱からの2回の取り出しは独立である．' + dm(f'P(K) = {hf} \\cdot \\left({dfr(x)}\\right)^{{2}} + {hf} \\cdot \\left({dfr(y)}\\right)^{{2}} = {dfr((x * x + y * y) / 2)}') + '求めるのは，$H$ が起こったときに $K$ が起こる条件つき確率で，$K$ が起これば $H$ も起こっているので' + dm(f'P_{{H}}(K) = \\dfrac{{P(K)}}{{P(H)}} = {dfr((x * x + y * y) / 2)} \\div {dfr(p)} = {dfr(z)}'))
            bad = [(dfr(y_), w_) for y_, w_ in ((p, '1回目の結果によって，箱 A である確率が変わっている．'), ((x * x + y * y) / 2, '$P(H)$ でわるのを忘れていないか．'), (p * p, '同じ箱から取り出すので，2回の結果は独立ではない．'), (q, '求めるのは，2回目の結果の確率である．'), (1 - z, '計算を確かめよう．')) if y_ != z]
            ans = [dfr(p), dfr(q), dfr(z)]
            hints = ['(1) 2つの場合に分けて，確率をたす．', '(2) 分母は (1) の確率になる．', '(3) 2回とも起こる確率を，(1) と同じように求めて，(1) の確率でわる．']
        else:
            pw = lambda w: f'\\left({dfr(w)}\\right)^{{n}}'
            sol.append('(3) $n$ 回とも表が出る事象を $K$ とする．' + dm(f'P_{{A}}(K) = {pw(x)},\\qquad P_{{B}}(K) = {pw(y)}') + 'なので，(2) と同じように考えて($P(A) = P(B) = \\dfrac{1}{2}$ は約分される)' + dm(f'P_{{K}}(A) = \\dfrac{{{pw(x)}}}{{{pw(x)} + {pw(y)}}} \\geqq {dec(c)}') + f'$\\left({dfr(x)}\\right)^{{n}}$ を $a$，$\\left({dfr(y)}\\right)^{{n}}$ を $b$ とおくと，$a \\geqq {dec(c)}(a + b)$ から ${dec(1 - c)}a \\geqq {dec(c)}b$，つまり $a \\geqq {th}b$ となるので' + dm(f"\\left({dfr(x)} \\div {dfr(y)}\\right)^{{n}} \\geqq {th}\\quad \\text{{つまり}}\\quad {(pw(ra) if ra.denominator > 1 else f'{ra}^{{n}}')} \\geqq {th}") + 'ここで' + dm(f"{(pw(ra).replace('{n}', f'{{{z - 1}}}') if ra.denominator > 1 else f'{ra}^{{{z - 1}}}')} = {num_tex(ra ** (z - 1))} < {th},\\qquad {(pw(ra).replace('{n}', f'{{{z}}}') if ra.denominator > 1 else f'{ra}^{{{z}}}')} = {num_tex(ra ** z)} \\geqq {th}") + f'よって，最小の自然数は $n = {z}$ である．')
            bad = [(f'n = {y_}', w_) for y_, w_ in ((z - 1, '不等式をみたすかどうか，代入して確かめよう．'), (z + 1, 'もっと小さい $n$ でも成り立つ．'), (z + 2, '計算を確かめよう．'), (2 * z, '計算を確かめよう．')) if y_ > 0]
            ans = [dfr(p), dfr(q), f'n = {z}']
            hints = ['(1) 2つの場合に分けて，確率をたす．', '(2) 分母は (1) の確率になる．', '(3) (2) の確率を $n$ 回分におきかえ，2つの確率の比の $n$ 乗の不等式に直す．']
        v = (float(x), float(y)) + ((float(c),) if kind == 'coin' else ())
    return mk_('原因の確率', st, ans, bad, hints, sol, rng, {'kind': kind, 'v': v})

def num_tex(q):
    q = F(q)
    return dfr(q) if q.denominator == 1 else dfr(q) + f' = {int(q * 100) / 100:.2f}\\cdots' if not lim_dec(q, 2) else f'{dfr(q)} = {dec(q)}'

VN = [('x^{2}', (0, 0)), ('y^{2}', (1, 1)), ('z^{2}', (2, 2)), ('xy', (0, 1)), ('yz', (1, 2)), ('zx', (0, 2))]

def qform(A):
    return add(*[trm(A[i][j] * (1 if i == j else 2), s) for s, (i, j) in VN])

@functools.lru_cache(None)
def _pos_bank():
    return [q for q in _sym_bank() if min(q[1]) > 0]

def rs(x):
    return rq(F(1, x))

XV = '\\vec{x}'

QF = f'{{}}^{{t}}{XV}A{XV}'

def g_qform3(rng):
    kind = rng.choice(['ell', 'ell', 'max', 'axes'])
    if kind == 'ell':
        return g_ell(rng)
    dbl = rng.random() < 0.25
    A, ls, cols, gs = rng.choice([q for q in (_pos_bank() if kind == 'axes' else _sym_bank()) if kind != 'max' or q[1][0] < q[1][1] < q[1][2] or dbl])
    if kind == 'max' and dbl and (gs is None):
        raise Retry
    f, S = (qform(A), sorted(set(ls)))
    t, m, d = _char3(A)
    ev = ',\\ '.join((str(l) + ('\\ (\\text{2重解})' if ls.count(l) == 2 else '') for l in S))
    fs = ''.join((fac(l) + ('^{2}' if ls.count(l) == 2 else '') for l in S))
    head = f'$x$，$y$，$z$ の2次形式' + dm(f'f = {f}') + 'について，次の問いに答えよ．' + BR + f'(1) ${XV} = \\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}}$ とするとき，$f = {QF}$ となる対称行列 $A$ を求めよ．' + BR + '(2) $A$ の固有値をすべて求めよ．' + BR
    s1 = '(1) $x^{2}$，$y^{2}$，$z^{2}$ の係数を対角成分に，$xy$，$yz$，$zx$ の係数の半分を，対応する2つの成分に入れる．' + dm(f'A = {mt(A)}')
    s2 = '(2) 固有方程式は' + dm(f'|A - {L} E| = {char_tex(t, m, d)} = 0') + dm(f'{fs} = 0') + f'よって' + dm(f'{L} = {ev}')
    ch = '直交行列による座標の変換で，座標軸を $A$ の固有ベクトルの向きにとり直して，新しい座標を $(X,\\ Y,\\ Z)$ とすると' + dm('f = ' + add(*[trm(l, v + '^{2}') for l, v in zip(ls, 'XYZ')]))
    if kind == 'axes':
        a3 = sorted((F(1, l) for l in ls), reverse=True)
        vol = F(1, d)
        q3 = '(3) 方程式 $f = 1$ は楕円面を表す．その3つの半軸の長さと，楕円面で囲まれた立体の体積を求めよ．ただし，半軸の長さが $a$，$b$，$c$ の楕円面 $\\dfrac{x^{2}}{a^{2}} + \\dfrac{y^{2}}{b^{2}} + \\dfrac{z^{2}}{c^{2}} = 1$ で囲まれた立体の体積は $\\dfrac{4}{3}\\pi abc$ である．'
        V = vtex(vol)
        half = ',\\ '.join((rq(x) for x in a3))
        s3 = '(3) ' + ch + '向きが変わるだけで，図形の形と大きさは変わらない．$f = 1$ を標準形に直すと' + dm(' + '.join((f'\\dfrac{{{v}^{{2}}}}{{\\left({rs(l)}\\right)^{{2}}}}' if l > 1 else f'{v}^{{2}}' for l, v in zip(ls, 'XYZ'))) + ' = 1') + 'よって，半軸の長さは' + dm(half) + '体積は' + dm(f"\\dfrac{{4}}{{3}}\\pi \\cdot {' \\cdot '.join((rq(x) for x in a3))} = {V}")
        A3 = f'{half},\\ \\text{{体積}}\\ {V}'
        bad = [(f"{',\\ '.join((dfr(x) for x in a3))},\\ \\text{{体積}}\\ {co_pi(F(4, 3) * vol)}", '半軸の長さは $\\dfrac{1}{\\lambda}$ ではなく $\\dfrac{1}{\\sqrt{\\lambda}}$ である．'), (f"{',\\ '.join((rq(l) for l in sorted(ls, reverse=True)))},\\ \\text{{体積}}\\ {co_pi_rt(F(4, 3), d)}", '半軸の長さは $\\sqrt{\\lambda}$ の逆数である．'), (f'{half},\\ \\text{{体積}}\\ {co_pi_rt(F(1, 3), vol)}', '体積の公式の $\\dfrac{4}{3}$ を確かめよう．'), (f'{half},\\ \\text{{体積}}\\ {co_pi_rt(F(4), vol)}', '体積の公式の $\\dfrac{4}{3}$ を確かめよう．')]
        hints = ['(1) $xy$ の係数は，$(1,\\ 2)$ 成分と $(2,\\ 1)$ 成分に半分ずつ分ける．', '(3) $f = \\lambda_{1}X^{2} + \\lambda_{2}Y^{2} + \\lambda_{3}Z^{2} = 1$ の形に直す．']
        sol = [s1, s2, s3]
    else:
        lo, hi = (ls[0], ls[2])
        if ls.count(lo) == 2 or ls.count(hi) == 2:
            one = 'max' if ls.count(hi) == 1 else 'min'
        else:
            one = rng.choice(['max', 'min'])
        l = hi if one == 'max' else lo
        w = prim(null_basis(shift(A, l))[0])
        nn = sum((x * x for x in w))
        nm = '最大値' if one == 'max' else '最小値'
        pt = '\\pm' + (f'\\dfrac{{1}}{{{rq(nn)}}}' if nn > 1 else '') + cv(w)
        q3 = f'(3) 点 $(x,\\ y,\\ z)$ が球面 $x^{{2}} + y^{{2}} + z^{{2}} = 1$ の上を動くとき，$f$ の最大値と最小値を求めよ．また，$f$ が{nm}をとる点を求めよ．'
        es = next((s for s in eig_sol(A, ls) if s.startswith(f'${L} = {l}$ ')))
        s3 = '(3) ' + ch + '直交行列による変換では長さが変わらないので，球面の方程式は $X^{2} + Y^{2} + Z^{2} = 1$ になる．よって' + dm(f'f \\leqq {pn(hi)}(X^{{2}} + Y^{{2}} + Z^{{2}}) = {hi},\\qquad f \\geqq {pn(lo)}(X^{{2}} + Y^{{2}} + Z^{{2}}) = {lo}') + f'等号が成り立つのは，${XV}$ が，それぞれ固有値 ${hi}$，${lo}$ の固有ベクトルになるときである．したがって，最大値は ${hi}$，最小値は ${lo}$ である．' + BR + es + f'大きさを $1$ にして，{nm}をとる点は' + dm(f'{XV} = {pt}')
        A3 = f'\\text{{最大値}}\\ {hi},\\ \\text{{最小値}}\\ {lo},\\ {XV} = {pt}\\ (\\text{{{nm}}})'
        w2 = prim(null_basis(shift(A, lo if one == 'max' else hi))[0])
        p2 = '\\pm' + (f'\\dfrac{{1}}{{{rq(sum((x * x for x in w2)))}}}' if sum((x * x for x in w2)) > 1 else '') + cv(w2)
        T = lambda a, b, u: f'\\text{{最大値}}\\ {a},\\ \\text{{最小値}}\\ {b},\\ {XV} = {u}\\ (\\text{{{nm}}})'
        bad = [(T(hi, lo, p2), '最大値と最小値の固有ベクトルが逆になっていないか．'), (T(max((A[j][j] for j in range(3))) + 1, lo - 1, pt), '最大値・最小値は，固有値の最大・最小になる．'), (T(hi, lo, '\\pm' + cv(w)) if nn > 1 else T(hi + 1, lo, pt), '球面の上の点なので，大きさを $1$ にする．'), (T(hi, ls[1], p2), '最小の固有値を確かめよう．')]
        hints = ['(1) $xy$ の係数は，$(1,\\ 2)$ 成分と $(2,\\ 1)$ 成分に半分ずつ分ける．', '(3) 座標軸を固有ベクトルの向きにとり直すと，$f$ は2乗の項だけの式になる．']
        sol = [s1, s2, s3]
    return mk_('3変数の2次形式', head + q3, [f'A = {mt(A)}', f'{L} = {ev}', A3], bad, hints, sol, rng, {'kind': kind, 'A': A, 'ls': list(ls)})

def fac(l):
    return L if l == 0 else f"({L} {('-' if l > 0 else '+')} {abs(l)})"

def co_pi(q):
    q = F(q)
    n = '' if q.numerator == 1 else str(q.numerator)
    return f'{n}\\pi' if q.denominator == 1 else f'\\dfrac{{{n}\\pi}}{{{q.denominator}}}'

def co_pi_rt(c, q):
    q = F(q)
    m = q.numerator * q.denominator
    k = max((i for i in range(1, math.isqrt(m) + 1) if m % (i * i) == 0))
    e, r = (F(c) * F(k, q.denominator), m // (k * k))
    n = '' if e.numerator == 1 else str(e.numerator)
    n += f'\\sqrt{{{r}}}\\,\\pi' if r > 1 else '\\pi'
    return n if e.denominator == 1 else f'\\dfrac{{{n}}}{{{e.denominator}}}'

def vtex(vol):
    return co_pi_rt(F(4, 3), vol)

def g_ell(rng):
    fam, k, m = (rng.choice(['all', 'all', 'path', 'block']), rng.randint(1, 6), rng.choice([1, 1, 1, 2, 3]))
    c = rng.randint(1, 6) if fam == 'block' else k
    if math.gcd(k, m) > 1:
        raise Retry
    prs = [(0, 1), (1, 2), (0, 2)]
    if fam == 'path':
        o = rng.randrange(3)
        prs = [tuple(sorted((o, j))) for j in range(3) if j != o]
    elif fam == 'block':
        prs = [rng.choice(prs)]
    sg = {q: rng.choice([1, -1]) for q in prs}
    D = [k] * 3
    if fam == 'block':
        D[next((j for j in range(3) if j not in prs[0]))] = c
    A1 = [[0] * 3 for _ in range(3)]
    for (i, j), s in sg.items():
        A1[i][j] = A1[j][i] = s * m
    ma = co(m, 'a')
    T = [[str(D[i]) if i == j else co(A1[i][j], 'a') if A1[i][j] else '0' for j in range(3)] for i in range(3)]
    f = add(*[trm(D[i], v + '^{2}') for i, v in enumerate('xyz')], *[trm(2 * A1[i][j], 'a' + s) for s, (i, j) in VN[3:] if A1[i][j]])
    st = '$a$ を実数の定数とする．$x$，$y$，$z$ の2次形式' + dm(f'f = {f}') + 'について，次の問いに答えよ．' + BR + f'(1) ${XV} = \\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}}$ とするとき，$f = {QF}$ となる対称行列 $A$ を求めよ．' + BR + '(2) $A$ の固有値をすべて求めよ．' + BR + '(3) 方程式 $f = 1$ が楕円面(球面もふくむ)を表すような $a$ の値の範囲を求めよ．'
    s1 = '(1) $x^{2}$，$y^{2}$，$z^{2}$ の係数を対角成分に，$xy$，$yz$，$zx$ の係数の半分を，対応する2つの成分に入れる．' + dm(f'A = {mt(T)}')
    t = f'({k} - {L})'
    m2 = m * m
    if fam == 'all':
        s = math.prod(sg.values())
        u, w = (f"{k} {('-' if s > 0 else '+')} {ma}", f"{k} {('+' if s > 0 else '-')} {co(2 * m, 'a')}")
        s2 = '(2) $t = ' + f'{k} - {L}$ とおいて，行列式を展開すると' + dm(f"|A - {L} E| = t^{{3}} - {co(3 * m2, 'a^{2}')}t {('+' if s > 0 else '-')} {co(2 * m ** 3, 'a^{3}')}") + f"$t = {('' if s > 0 else '-')}{ma}$ を代入すると $0$ になるので，因数分解できて" + dm(f"(t {('-' if s > 0 else '+')} {ma})^{{2}}(t {('+' if s > 0 else '-')} {co(2 * m, 'a')}) = 0") + f"$t = {('' if s > 0 else '-')}{ma}$(2重解)，$t = {('-' if s > 0 else '')}{co(2 * m, 'a')}$ なので，${L} = {k} - t$ より" + dm(f'{L} = {u}\\ (\\text{{2重解}}),\\ {w}')
        A2 = f'{L} = {u}\\ (\\text{{2重解}}),\\ {w}'
        lo, hi = (F(-k, 2 * m), F(k, m)) if s > 0 else (F(-k, m), F(k, 2 * m))
        cond = f'{u} > 0,\\qquad {w} > 0'
        a, b = (dfr(lo), dfr(hi))
        ex = dm(f"a {('<' if s > 0 else '>')} {(b if s > 0 else a)},\\qquad a {('>' if s > 0 else '<')} {(a if s > 0 else b)}")
        B = [(dfr(-hi), dfr(-lo)), (a, dfr(-lo)), (dfr(-hi), b)]
    elif fam == 'path':
        r = co(m, '\\sqrt{2}\\,a') if m > 1 else '\\sqrt{2}\\,a'
        A2 = f'{L} = {k},\\ {k} \\pm {r}'
        s2 = '(2) $t = ' + f'{k} - {L}$ とおいて，行列式を展開すると' + dm(f"|A - {L} E| = t^{{3}} - {co(2 * m2, 'a^{2}')}t = t(t^{{2}} - {co(2 * m2, 'a^{2}')}) = 0") + f'よって，$t = 0,\\ \\pm {r}$ で，${L} = {k} - t$ より' + dm(A2)
        hi = F(k, m)
        b = rq(hi * hi / 2)
        a = '-' + b
        cond = f'{k} + {r} > 0,\\qquad {k} - {r} > 0'
        ex = dm(f'a > {a},\\qquad a < {b}')
        lo, hi = (-math.sqrt(hi * hi / 2), math.sqrt(hi * hi / 2))
        B = [(dfr(F(-k, m)), dfr(F(k, m))), (dfr(F(-k, 2 * m)), dfr(F(k, 2 * m))), ('0', b)]
    else:
        A2 = f'{L} = {c},\\ {k} \\pm {ma}'
        i, j = prs[0]
        s2 = '(2) ' + f"{'xyz'[3 - i - j]}".join(['$', '$ の行(と列)は対角成分だけが $0$ でないので，その行で展開すると']) + dm(f"|A - {L} E| = ({c} - {L})\\left\\{{({k} - {L})^{{2}} - {co(m2, 'a^{2}')}\\right\\}} = 0") + f'よって，${L} = {c}$ または ${k} - {L} = \\pm {ma}$ なので' + dm(A2)
        lo, hi = (F(-k, m), F(k, m))
        a, b = (dfr(lo), dfr(hi))
        cond = f'{k} + {ma} > 0,\\qquad {k} - {ma} > 0'
        ex = dm(f'a > {a},\\qquad a < {b}')
        B = [(dfr(2 * lo), dfr(2 * hi)), (dfr(lo / 2), dfr(hi / 2)), ('0', b)]
    A3 = f'{a} < a < {b}'
    s3 = '(3) 直交行列による座標の変換で，$f$ は，固有値 $\\lambda_{1}$，$\\lambda_{2}$，$\\lambda_{3}$ を使って' + dm('f = \\lambda_{1}X^{2} + \\lambda_{2}Y^{2} + \\lambda_{3}Z^{2}') + 'と表せる．$f = 1$ が楕円面になるのは，3つの固有値がすべて正のときである．' + (f'${k} > 0$ なので，条件は' if fam == 'path' else f'${c} > 0$ なので，条件は' if fam == 'block' else '条件は') + dm(cond) + 'それぞれを解くと' + ex + 'よって' + dm(A3)
    bad = [(f'{x} < a < {y}', '固有値がすべて正になる条件を確かめよう．') for x, y in B] + [(f'a < {a},\\ {b} < a', '不等号の向きを確かめよう．')]
    return mk_('3変数の2次形式', st, [f'A = {mt(T)}', A2, A3], bad, ['(1) $xy$ の係数は，$(1,\\ 2)$ 成分と $(2,\\ 1)$ 成分に半分ずつ分ける．', f'(2) 対角成分の ${k} - {L}$ を1つの文字におきかえると計算しやすい．', '(3) 楕円面になるのは，固有値がすべて正のときである．'], [s1, s2, s3], rng, {'kind': 'ell', 'fam': fam, 'A0': [[D[i] if i == j else 0 for j in range(3)] for i in range(3)], 'A1': A1, 'lo': float(lo), 'hi': float(hi)})

def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out

def padd(a, b, k=1):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + k * (b[i] if i < len(b) else 0) for i in range(n)]

def pii(q):
    return co_pi(q) + (' i' if F(q).denominator == 1 else 'i')

def ptex(p):
    if len(p) == 2 and p[1] < 0 < p[0]:
        return add(trm(p[0], ''), trm(p[1], 't'))
    return add(*[trm(c, '' if i == 0 else 't' if i == 1 else f't^{{{i}}}') for i, c in reversed(list(enumerate(p)))])

def cx(re, im):
    im = F(im)
    return add(trm(re, ''), trm(im, 'i'))

def ctex(P, Q, par=False):
    P, Q = ([c for c in p] for p in (P, Q))
    p, q = (ptex(P), ptex(Q))
    if q == '0':
        s, many = (p, p.count(' ') > 0)
    else:
        nz = [c for c in Q if c]
        if len(nz) == 1:
            s = add(p, ('-' if q.startswith('-') else '') + (q.lstrip('-') if q.lstrip('-') != '1' else '') + 'i')
        else:
            s = add(p, f'({q})i') if p != '0' else f'({q})i'
        many = p != '0'
    return f'({s})' if par and (many or s.startswith('-')) else s

FN = {'conj': ('\\overline{z}', 'x', '-y'), 'abs2': ('|z|^{2}', 'x^{2} + y^{2}', '0'), 're': ('\\mathrm{Re}\\,z', 'x', '0'), 'im': ('\\mathrm{Im}\\,z', 'y', '0'), 'mix': ('\\overline{z} + z^{2}', 'x^{2} - y^{2} + x', '2xy - y')}

def fval(fn, X, Y):
    n = lambda p: [-c for c in p]
    if fn == 'conj':
        return (X, n(Y))
    if fn == 're':
        return (X, [F(0)])
    if fn == 'im':
        return (Y, [F(0)])
    s = padd(pmul(X, X), pmul(Y, Y))
    if fn == 'abs2':
        return (s, [F(0)])
    return (padd(padd(pmul(X, X), pmul(Y, Y), -1), X), padd([2 * c for c in pmul(X, Y)], Y, -1))

def piece(fn, X, Y, t1):
    der = lambda p: [i * c for i, c in enumerate(p)][1:] or [F(0)]
    P, Q = fval(fn, X, Y)
    A, B = (der(X), der(Y))
    R, S = (padd(pmul(P, A), pmul(Q, B), -1), padd(pmul(P, B), pmul(Q, A)))
    I = lambda p: sum((c * F(t1) ** (i + 1) / (i + 1) for i, c in enumerate(p)))
    v = (I(R), I(S))
    dz = ctex(A, B, True)
    lim = f'\\int_{{0}}^{{{t1}}}'
    f1 = ctex(P, Q, True)
    a = f'{lim} {f1}' + ('' if dz == '1' else f' \\cdot {dz}') + '\\,dt'
    b = f' = {lim} {ctex(R, S, True)}\\,dt' if dz != '1' and ctex(R, S) != '0' else ''
    return (a + b + f' = {cx(*v)}', v)

def g_cpath(rng):
    arc = rng.random() < 0.3
    p, q = rng.choice([(1, 0), (2, 0), (3, 0), (1, 1), (1, 2), (1, -1), (2, 1), (1, 3), (3, 2), (3, -2), (1, -2), (3, 4)])
    gt = add(co(p, 'z^{2}'), trm(q, 'z'))
    Gt = add(trm(F(p, 3), 'z^{3}'), trm(F(q, 2), 'z^{2}'))
    G_ = lambda a, b: (F(p, 3) * (a ** 3 - 3 * a * b * b) + F(q, 2) * (a * a - b * b), F(p, 3) * (3 * a * a * b - b ** 3) + q * a * b)
    if arc:
        fn, R, half = (rng.choice(['conj', 'abs2', 'conj', 'mix']), rng.randint(1, 3), rng.random() < 0.4)
        end = f"{('-' if half else '')}{(R if R > 1 or half else '')}{('' if half else 'i')}"
        z0, z1 = ((R, 0), (-R, 0) if half else (0, R))
        up = '\\pi' if half else '\\frac{\\pi}{2}'
        q0 = f"$C_{{1}}$ は，点 ${R}$ から点 ${end}$ に向かう線分とし，$C_{{2}}$ は，原点を中心とする半径 ${R}$ の円の上を，点 ${R}$ から点 ${end}$ まで，反時計回りに進む{('半円' if half else '弧')}とする．"
        X, Y, t1 = ([F(R), F(-1)], [F(0)], 2 * R) if half else ([F(R), F(-R)], [F(0), F(R)], 1)
        fc = 'conj' if fn == 'mix' else fn
        s, v1 = piece(fc, X, Y, t1)
        T1 = f'$C_{{1}}$ は $z = {ctex(X, Y)}\\ (0 \\leqq t \\leqq {t1})$ と表せて，$\\dfrac{{dz}}{{dt}} = {ctex([i * c for i, c in enumerate(X)][1:], [i * c for i, c in enumerate(Y)][1:] or [F(0)])}$ なので' + dm(f'\\int_{{C_{{1}}}} f(z)\\,dz = {s}')
        r1 = '' if R == 1 else str(R)
        e = lambda m: f"e^{{{('' if m == 1 else '-' if m == -1 else m)}i\\theta}}"
        head = f"$C_{{2}}$ は $z = {r1}{e(1)}\\ \\left(0 \\leqq \\theta \\leqq {up.replace(chr(92) + 'frac', chr(92) + 'dfrac')}\\right)$ と表せて，$\\dfrac{{dz}}{{d\\theta}} = {r1}i{e(1)}$ である．"
        kp = F(R * R) * (1 if half else F(1, 2))
        lim = f'\\int_{{0}}^{{{up}}}'
        R2, R3 = (R * R, R ** 3)
        if fc == 'conj':
            v2, val = ((0.0, float(kp) * math.pi), pii(kp))
            T2 = head + f'$C_{{2}}$ の上では $\\overline{{z}} = {r1}{e(-1)}$ なので' + dm(f"\\int_{{C_{{2}}}} f(z)\\,dz = {lim} {r1}{e(-1)} \\cdot {r1}i{e(1)}\\,d\\theta = {lim} {('' if R2 == 1 else R2)}i\\,d\\theta = {val}")
        else:
            w = (-2 * R3, 0) if half else (-R3, R3)
            v2, val = (tuple(map(float, w)), cx(*w))
            T2 = head + f'$C_{{2}}$ の上では $|z|^{{2}} = {R2}$ なので' + dm(f"\\int_{{C_{{2}}}} f(z)\\,dz = {lim} {(f'{R2} ' + chr(92) + 'cdot ' if R2 > 1 else '')}{r1}i{e(1)}\\,d\\theta = {('' if R3 == 1 else R3)}\\left[ {e(1)} \\right]_{{0}}^{{{up}}} = {('' if R3 == 1 else R3)}{('(-1 - 1)' if half else '(i - 1)')} = {val}")
        path = ('arc', R, half)
    else:
        fn = rng.choice(['conj', 'conj', 'abs2', 're', 'im', 'mix'])
        a, b = rng.choice([(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (2, 3), (3, 2), (1, -1), (2, -1), (1, -2), (3, 3), (2, 4), (3, -1)])
        para = rng.random() < 0.4 and F(b, a * a).denominator == 1 and (fn != 'abs2')
        z0, z1 = ((0, 0), (a, b))
        end = cx(a, b)
        X, Y = ([F(0), F(a)], [F(0), F(b)])
        fc = 'conj' if fn == 'mix' else fn
        s, v1 = piece(fc, X, Y, 1)
        T1 = f'$C_{{1}}$ は $z = ({end})t\\ (0 \\leqq t \\leqq 1)$ と表せて，$x = {ptex(X)}$，$y = {ptex(Y)}$，$\\dfrac{{dz}}{{dt}} = {end}$ なので' + dm(f'\\int_{{C_{{1}}}} f(z)\\,dz = {s}')
        if para:
            c = F(b, a * a)
            q0 = f"$C_{{1}}$ は，原点 $0$ から点 ${end}$ に向かう線分とし，$C_{{2}}$ は，放物線 $y = {co(c, 'x^{2}')}$ に沿って，原点 $0$ から点 ${end}$ に向かう曲線とする．"
            X2, Y2 = ([F(0), F(1)], [F(0), F(0), c])
            s, v2 = piece(fc, X2, Y2, a)
            T2 = f'$C_{{2}}$ は $z = {ctex(X2, Y2)}\\ (0 \\leqq t \\leqq {a})$ と表せて，$\\dfrac{{dz}}{{dt}} = {ctex([F(1)], [F(0), 2 * c])}$ なので' + dm(f'\\int_{{C_{{2}}}} f(z)\\,dz = {s}')
        else:
            q0 = f'$C_{{1}}$ は，原点 $0$ から点 ${end}$ に向かう線分とし，$C_{{2}}$ は，原点 $0$ から点 ${a}$ を通って点 ${end}$ に向かう折れ線とする．'
            s, u = piece(fc, [F(0), F(1)], [F(0)], a)
            sb = 1 if b > 0 else -1
            Yv = [F(0), F(sb)]
            s_, w = piece(fc, [F(a)], Yv, abs(b))
            v2 = (u[0] + w[0], u[1] + w[1])
            T2 = f'$C_{{2}}$ を2つの線分に分ける．点 $0$ から点 ${a}$ までは $z = t\\ (0 \\leqq t \\leqq {a})$ で，$\\dfrac{{dz}}{{dt}} = 1$ なので' + dm(s) + f"点 ${a}$ から点 ${end}$ までは $z = {ctex([F(a)], Yv)}\\ (0 \\leqq t \\leqq {abs(b)})$ で，$\\dfrac{{dz}}{{dt}} = {('i' if b > 0 else '-i')}$ なので" + dm(s_) + 'この2つをたして' + dm(f'\\int_{{C_{{2}}}} f(z)\\,dz = {cx(*v2)}')
        if v1 == v2:
            raise Retry
        val = cx(*v2)
        path = ('para' if para else 'L', a, b)
    ftx, u_, v_ = FN[fn]
    if fn == 'mix':
        cu = lambda a, b: (F(a ** 3 - 3 * a * b * b, 3), F(3 * a * a * b - b ** 3, 3))
        w = tuple((y - x for x, y in zip(cu(*z0), cu(*z1))))
        T1, T2 = (t_.replace('f(z)', '\\overline{z}') for t_ in (T1, T2))
        T1 = '$f(z)$ を $\\overline{z}$ と $z^{2}$ に分ける．$z^{2}$ は正則なので，$C_{1}$ でも $C_{2}$ でも，原始関数を使って' + dm(f'\\int z^{{2}}\\,dz = \\left[ \\dfrac{{1}}{{3}}z^{{3}} \\right]_{{{cx(*z0)}}}^{{{end}}} = {cx(*w)}') + '次に，$\\overline{z}$ の積分を求める．' + T1
        s2 = val
        v1, v2 = ((v[0] + w[0], v[1] + w[1]) for v in (v1, v2))
        val = add(cx(*w), s2) if arc else cx(*v2)
        T2 += 'それぞれに $z^{2}$ の積分をたして' + dm(f'\\int_{{C_{{1}}}} f(z)\\,dz = {cx(*v1)},\\qquad \\int_{{C_{{2}}}} f(z)\\,dz = {val}')
    ga, gb = (G_(*map(F, z0)), G_(*map(F, z1)))
    g3 = (gb[0] - ga[0], gb[1] - ga[1])
    st = f'$z = x + yi$ とする．複素関数' + dm(f'f(z) = {ftx}') + 'と，次の2つの曲線を考える．' + q0 + '次の問いに答えよ．' + BR + '(1) $f(z)$ の実部 $u$ と虚部 $v$ を $x$，$y$ で表し，コーシー・リーマンの関係式を調べて，$f(z)$ が複素平面全体で正則かどうかを答えよ．' + BR + '(2) $\\displaystyle \\int_{C_{1}} f(z)\\,dz$ と $\\displaystyle \\int_{C_{2}} f(z)\\,dz$ の値を，それぞれ求めよ．' + BR + f'(3) $g(z) = {gt}$ とする．$\\displaystyle \\int_{{C_{{1}}}} g(z)\\,dz$ と $\\displaystyle \\int_{{C_{{2}}}} g(z)\\,dz$ の値を，それぞれ求めよ．'
    d = lambda f_, w: f'\\dfrac{{\\partial {f_}}}{{\\partial {w}}}'
    CR = {'conj': f"{d('u', 'x')} = 1,\\qquad {d('v', 'y')} = -1", 're': f"{d('u', 'x')} = 1,\\qquad {d('v', 'y')} = 0", 'im': f"{d('u', 'y')} = 1,\\qquad {d('v', 'x')} = 0", 'mix': f"{d('u', 'x')} = 2x + 1,\\qquad {d('v', 'y')} = 2x - 1", 'abs2': f"{d('u', 'x')} = 2x,\\quad {d('v', 'y')} = 0,\\quad {d('u', 'y')} = 2y,\\quad {d('v', 'x')} = 0"}[fn]
    why = (f"関係式 ${d('u', 'x')} = {d('v', 'y')}$，${d('u', 'y')} = -{d('v', 'x')}$ が成り立つのは，$x = y = 0$ のときだけなので" if fn == 'abs2' else (f"関係式 ${d('u', 'y')} = -{d('v', 'x')}$" if fn == 'im' else f"関係式 ${d('u', 'x')} = {d('v', 'y')}$") + ' は，どの点でも成り立たないので') + '，$f(z)$ は正則ではない．'
    sol = [f'(1) $z = x + yi$ を代入すると' + dm(f'u = {u_},\\qquad v = {v_}') + '偏微分すると' + dm(CR) + why, '(2) ' + T1 + T2 + '$f(z)$ は正則ではないので，始点と終点が同じでも，積分の値は曲線によって変わる．', f'(3) $g(z)$ は整式なので，複素平面全体で正則である．したがって，積分の値は，始点と終点だけで決まり，$C_{{1}}$ でも $C_{{2}}$ でも同じになる．原始関数を使って' + dm(f'\\int_{{C_{{1}}}} g(z)\\,dz = \\int_{{C_{{2}}}} g(z)\\,dz = \\left[ {Gt} \\right]_{{{cx(*z0)}}}^{{{end}}} = {cx(*g3)}')]
    ans = ['\\text{正則でない}', f'C_{{1}}:\\ {cx(*v1)},\\ C_{{2}}:\\ {val}', f'\\text{{どちらも}}\\ {cx(*g3)}']
    cand = [(-g3[0], g3[1]), (g3[0], -g3[1]), (g3[1], g3[0]), (3 * g3[0], 3 * g3[1]), (g3[0] + 1, g3[1]), (g3[0], g3[1] + 1)]
    bad = [(f'\\text{{どちらも}}\\ {cx(*c)}', '原始関数に，終点の値と始点の値を代入した計算を確かめよう．') for c in dict.fromkeys(cand) if c != g3]
    if g3 == (0, 0):
        raise Retry
    return mk_('曲線に沿う複素積分', st, ans, bad, ['(1) $u$，$v$ を偏微分して，2つの関係式をくらべる．', '(2) 曲線を1つの文字で表して，$\\displaystyle \\int f(z)\\dfrac{dz}{dt}\\,dt$ を計算する．', '(3) $g(z)$ は正則なので，原始関数が使える．'], sol, rng, {'kind': 'arc' if arc else fn, 'fn': fn, 'path': path, 'v1': tuple(map(float, v1)), 'v2': tuple(map(float, v2)), 'g': (p, q)})

def f_cpath(m):
    k, a, b = m['path']
    if k == 'arc':
        R = a
        P1, P2 = ([(R, 0), (-R, 0) if b else (0, R)], [(R * math.cos(math.pi * i / (40 if b else 80)), R * math.sin(math.pi * i / (40 if b else 80))) for i in range(41)])
    else:
        P1 = [(0, 0), (a, b)]
        P2 = [(0, 0), (a, 0), (a, b)] if k == 'L' else [(a * i / 40, b * i * i / 1600) for i in range(41)]
    xs, ys = ([p[0] for p in P1 + P2] + [0], [p[1] for p in P1 + P2] + [0])
    d = max(max(xs) - min(xs), max(ys) - min(ys))
    g = G(W=5.4, H=3.6, cap='積分路 $C_{1}$ と $C_{2}$．矢印は進む向き')
    x1, y1 = (max(xs) + 0.28 * d, max(ys) + 0.28 * d)
    g.line((min(xs) - 0.15 * d, 0), (x1, 0), color='gray').line((0, min(ys) - 0.15 * d), (0, y1), color='gray')
    g.text((x1, 0), 'x', 'below').text((0, y1), 'y', 'left')
    if (0, 0) not in P1:
        g.text((0, 0), '\\mathrm{O}', 'below left')
    s = 0.11 * d

    def path(P, col):
        g.line(*P, color=col)
        for t in (0.25, 0.75) if len(P) == 3 else (0.72,) if k == 'arc' and b and (len(P) == 2) else (0.55,):
            i = min(int(t * (len(P) - 1)), len(P) - 2)
            u = t * (len(P) - 1) - i
            p, w = ((P[i][0] + u * (P[i + 1][0] - P[i][0]), P[i][1] + u * (P[i + 1][1] - P[i][1])), math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]))
            g.line(*[(p[0] - s * math.cos(w + e), p[1] - s * math.sin(w + e)) for e in (0.45,)], p, *[(p[0] - s * math.cos(w - 0.45), p[1] - s * math.sin(w - 0.45))], color=col)
    path(P1, 'red')
    path(P2, 'blue')
    if k == 'arc':
        g.text((-a * 0.5 if b else a * 0.42, 0 if b else a * 0.42), 'C_{1}', 'below' if b else 'below left').text((a * 0.72, a * 0.72), 'C_{2}', 'above right')
        g.dot((a, 0), str(a), 'below').dot(P1[1], f'-{a}' if b else co(a, 'i'), 'below' if b else 'left')
    else:
        up = b > 0
        g.text((a * 0.45, b * 0.45), 'C_{1}', 'above left' if up else 'below left')
        g.text((a, b * 0.5) if k == 'L' else (a * 0.72, b * 0.52), 'C_{2}', 'right' if k == 'L' else 'below right')
        g.dot((0, 0), '0', 'below left' if up else 'above left').dot((a, b), cx(a, b), 'above right' if up else 'below right')
        if k == 'L':
            g.dot((a, 0), str(a), 'below right' if up else 'above right')
    return g

PS = with_answer_fig([PT('cu_stat', '統計の小問集(分散・相関係数・回帰直線・区間推定)', often(g_stat, 20000), '確率と統計'), PT('cu_bayes', '原因の確率(条件つき確率の利用)', often(g_bayes, 400), '確率と統計')], {'cu_stat': f_stat})

EI = [PT('cu_qform3', '3変数の2次形式と楕円面・最大最小', often(g_qform3, 60), '固有値と内積')]

CX = with_situation([PT('cu_cpath', '曲線に沿う複素積分と正則かどうか', often(g_cpath, 60), '複素関数(編入)')], {'cu_cpath': f_cpath})
