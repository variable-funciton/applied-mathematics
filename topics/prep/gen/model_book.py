# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .dc_diff import plus
from .ex_core import ProblemType, Retry
from .ia_poly import ftex
from .la_book import mk
from .radicals import sqrt_rad, tx


LABELS = {'sn': '\\text{安定結節点}', 'un': '\\text{不安定結節点}', 'sad': '\\text{鞍点}', 'ss': '\\text{安定渦状点}', 'us': '\\text{不安定渦状点}', 'c': '\\text{渦心点}'}

def classify(a, b, c, d):
    tr, det = (a + d, a * d - b * c)
    disc = tr * tr - 4 * det
    if det < 0:
        return 'sad'
    if disc > 0:
        return 'sn' if tr < 0 else 'un'
    if disc < 0:
        return 'c' if tr == 0 else 'ss' if tr < 0 else 'us'
    return None

def g_eq_linear(rng):
    want = rng.choice(list(LABELS))
    for _ in range(2000):
        a, b, c, d = (rng.randint(-4, 4) for _ in range(4))
        if b == 0 and c == 0:
            continue
        cl = classify(a, b, c, d)
        if cl == want and a * d - b * c != 0:
            break
    else:
        raise Retry
    tr, det = (a + d, a * d - b * c)
    disc = tr * tr - 4 * det
    h = ftex(F(tr, 2))
    pre = h + ' \\pm ' if tr else '\\pm '
    if disc >= 0:
        s = math.isqrt(disc)
        if s * s == disc:
            ev = ',\\ '.join((ftex(F(tr + e, 2)) for e in (-s, s)))
        else:
            ev = pre + tx(sqrt_rad(F(disc, 4)))
    else:
        r_ = tx(sqrt_rad(F(-disc, 4)))
        ev = pre + ('' if r_ == '1' else r_) + 'i'
    eqs = '\\left\\{\\begin{aligned} \\frac{dx}{dt} &= ' + plus([(a, 'x'), (b, 'y')]) + ' \\\\ \\frac{dy}{dt} &= ' + plus([(c, 'x'), (d, 'y')]) + ' \\end{aligned}\\right.'
    st = f'連立微分方程式 $$ {eqs} $$ の平衡点 $(0, 0)$ について，係数行列の固有値を求め，平衡点の種類(安定結節点・不安定結節点・鞍点・安定渦状点・不安定渦状点・渦心点)を答えよ．'
    ans = f'\\lambda = {ev},\\ {LABELS[want]}'
    others = [k for k in LABELS if k != want]
    rng.shuffle(others)
    wr = [f'\\lambda = {ev},\\ {LABELS[o]}' for o in others[:3]]
    sol = [f'固有方程式 $' + plus([(1, '\\lambda^{2}'), (-tr, '\\lambda'), (det, '')]) + f' = 0$ より $\\lambda = {ev}$．', '実数で同符号なら結節点，異符号なら鞍点，虚数なら渦状点(実部 $0$ なら渦心点)．実部が負なら安定．']
    return mk('平衡点の分類(線形の連立微分方程式)', '標準', st, ans, wr, ['$\\mathrm{tr}A$ と $\\det A$ と判別式で分類できる．'], sol, rng, {'A': [[a, b], [c, d]], 'cl': want})

def g_eq_model(rng):
    kind = rng.choice(['lv', 'rich', 'sir'])
    if kind == 'lv':
        a, b, c, d = (rng.choice([1, 2, 3]), rng.choice([1, 2]), rng.choice([1, 2, 3]), rng.choice([1, 2]))
        st = f"被食者 $x$ と捕食者 $y$ の個体数がロトカ・ヴォルテラ方程式 $\\dfrac{{dx}}{{dt}} = x({a} - {(b if b > 1 else '')}y),\\ \\dfrac{{dy}}{{dt}} = y(-{c} + {(d if d > 1 else '')}x)$ に従う．$x > 0,\\ y > 0$ の平衡点を求め，そこで線形化した方程式の係数行列の固有値を求めよ．"
        X, Y = (F(c, d), F(a, b))
        w = sqrt_rad(F(a * c))
        ev = f'\\pm {tx(w)}i' if tx(w) != '1' else '\\pm i'
        ans = f'\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ \\lambda = {ev}'
        wr = [f'\\left({ftex(Y)},\\ {ftex(X)}\\right),\\ \\lambda = {ev}' if X != Y else f'\\left({ftex(X)},\\ {ftex(Y + 1)}\\right),\\ \\lambda = {ev}', f'\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ \\lambda = \\pm {tx(w)}'.replace('\\pm 1', '\\pm 1'), f'\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ \\lambda = {ftex(F(a - c, 2))} \\pm {tx(w)}i' if a != c else f'\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ \\lambda = -1 \\pm {tx(w)}i']
        sol = [f'$x({a} - {b}y) = 0,\\ y(-{c} + {d}x) = 0$ より $(x, y) = \\left({ftex(X)},\\ {ftex(Y)}\\right)$．', f'ヤコビ行列は平衡点で $\\begin{{pmatrix}} 0 & -{ftex(b * X)} \\\\ {ftex(d * Y)} & 0 \\end{{pmatrix}}$．固有値は $\\lambda^{{2}} = -{a * c}$ より ${ev}$(平衡点のまわりを周期的に回る)．']
        meta = {'kind': kind, 'abcd': (a, b, c, d)}
    elif kind == 'rich':
        want_st = rng.random() < 0.5
        while True:
            a, b, c, d = (rng.randint(1, 4), rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 4))
            g, h = (rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]))
            det = a * d - b * c
            if det == 0 or (det > 0) != want_st:
                continue
            X = F(d * g + b * h, det)
            Y = F(c * g + a * h, det)
            if X > 0 and Y > 0:
                break
        st = f"2国の軍事費 $x,\\ y$ がリチャードソンのモデル $\\dfrac{{dx}}{{dt}} = -{a}x + {b}y {('+' if g > 0 else '-')} {abs(g)},\\ \\dfrac{{dy}}{{dt}} = {c}x - {d}y {('+' if h > 0 else '-')} {abs(h)}$ に従う．平衡点を求め，それが安定かどうか答えよ．".replace('-1x', '-x').replace(' 1y', ' y').replace(' 1x', ' x').replace('-1y', '-y')
        stab = '\\text{安定}' if det > 0 else '\\text{不安定}'
        ans = f'\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ {stab}'
        wr = [f"\\left({ftex(X)},\\ {ftex(Y)}\\right),\\ {('\\text{不安定}' if det > 0 else '\\text{安定}')}", f'\\left({ftex(Y)},\\ {ftex(X)}\\right),\\ {stab}' if X != Y else f'\\left({ftex(-X)},\\ {ftex(-Y)}\\right),\\ {stab}', f'\\left({ftex(-X)},\\ {ftex(-Y)}\\right),\\ {stab}' if X != Y else f'\\left({ftex(X + 1)},\\ {ftex(Y)}\\right),\\ {stab}']
        sol = [f'右辺を $0$ とおいた連立1次方程式を解いて $\\left({ftex(X)},\\ {ftex(Y)}\\right)$．', f"係数行列 $\\begin{{pmatrix}} -{a} & {b} \\\\ {c} & -{d} \\end{{pmatrix}}$ はトレース負，行列式 ${det}$．行列式が{('正なので固有値の実部はともに負で安定' if det > 0 else '負なので鞍点で不安定')}．"]
        meta = {'kind': kind, 'abcdgh': (a, b, c, d, g, h)}
    else:
        beta = rng.choice([F(1, 1000), F(1, 500), F(2, 1000), F(1, 200)])
        gamma = rng.choice([F(1, 2), F(1, 5), F(1, 10), F(1, 4)])
        rho = gamma / beta
        S0 = int(rho) + rng.choice([-50, 100, 200, -20, 300])
        if S0 <= 0:
            raise Retry
        grow = S0 > rho
        st = f'感染症の SIR モデル $\\dfrac{{dS}}{{dt}} = -{ftex(beta)}SI,\\ \\dfrac{{dI}}{{dt}} = {ftex(beta)}SI - {ftex(gamma)}I$ で，はじめの未感染者数が $S_0 = {S0}$ のとき，感染者数 $I$ ははじめに増加するか減少するか．また，その境目となる $S_0$ の値(閾値)を求めよ．'
        yn = '\\text{増加する}' if grow else '\\text{減少する}'
        ans = f'{yn},\\ \\text{{閾値}}\\ {ftex(rho)}'
        wr = [f"{('\\text{減少する}' if grow else '\\text{増加する}')},\\ \\text{{閾値}}\\ {ftex(rho)}", f'{yn},\\ \\text{{閾値}}\\ {ftex(beta / gamma)}', f"{('\\text{減少する}' if grow else '\\text{増加する}')},\\ \\text{{閾値}}\\ {ftex(beta / gamma)}"]
        sol = [f'$\\dfrac{{dI}}{{dt}} = I({ftex(beta)}S - {ftex(gamma)})$ なので，$S > \\dfrac{{\\gamma}}{{\\beta}} = {ftex(rho)}$ のとき $I$ は増加する．', f"$S_0 = {S0}$ は閾値 ${ftex(rho)}$ より{('大きい' if grow else '小さい')}ので{yn.replace(chr(92) + 'text{', '').replace('}', '')}．"]
        meta = {'kind': kind, 'beta': beta, 'gamma': gamma, 'S0': S0}
    return mk('数理モデルの平衡点(ロトカ・ヴォルテラ・軍拡・SIR)', '発展', st, ans, wr, ['平衡点は右辺 $= 0$．安定性は平衡点での線形化(ヤコビ行列)の固有値で調べる．'], sol, rng, meta)

def _s(key, name, gen, unit, height=1 / 3, level='標準', points=6):
    return ProblemType(key, name, level, gen, intro='', points=points, height=height, unit=unit)

PREP = [_s('tr_eq_linear', '平衡点の分類(線形の連立微分方程式)', g_eq_linear, '微分方程式(編入対策)', points=10), _s('tr_eq_model', '数理モデルの平衡点(ロトカ・ヴォルテラ・軍拡・SIR)', g_eq_model, '微分方程式(編入対策)', level='発展', points=10)]
