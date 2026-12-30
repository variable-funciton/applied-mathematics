# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F
import math

from .ex_core import Retry
from .fig_kit import G, with_answer_fig
from .hen_book import trm
from .hen_book2 import PT
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .ml_book import co, often, pn
from .ny_book import BR, rq
from .vb_book import add


Cb = lambda a, b: f'{{}}_{{{a}}}\\mathrm{{C}}_{{{b}}}'

PROOF = '\\text{(証明は解説のとおり)}'

xp = lambda n, v='x': '' if n == 0 else v if n == 1 else f'{v}^{{{n}}}'

nz = lambda rng, a, b: rng.choice([x for x in range(a, b + 1) if x])

def ek(k):
    k = F(k)
    return '1' if k == 0 else 'e' if k == 1 else f'\\sqrt{{e}}' if k == F(1, 2) else f'e^{{{k}}}' if k.denominator == 1 else f'e^{{\\frac{{{k.numerator}}}{{{k.denominator}}}}}'

def frac(a, b):
    f = F(a, b)
    return f'\\dfrac{{{a}}}{{{b}}}' + ('' if math.gcd(a, b) == 1 else f' = {dfr(f)}')

def g_count(rng):
    kind = rng.choice(['part', 'path', 'path', 'sum'])
    if kind == 'part':
        N = rng.randint(5, 8)
        M = rng.choice([5, 6, 7])
        q = rng.choice(['same', 'diff', 'alone'])
        w, un = rng.choice([('人の学生', '班'), ('人の選手', 'チーム'), ('人の部員', '班')])
        k2, k3 = (2 ** (N - 1) - 1, (3 ** M - 3 * 2 ** M + 3) // 6)
        full = 3 ** M - 3 * 2 ** M + 3
        ask = {'same': 'A さんと B さんが同じ' + un + 'になる', 'diff': 'A さんと B さんが異なる' + un + 'になる', 'alone': 'A さんだけが1人の' + un + 'になる'}[q]
        num = {'same': 2 ** (N - 2) - 1, 'diff': 2 ** (N - 2), 'alone': 1}[q]
        st = f'{un}には区別がなく，人数はちがっていてもよいが，どの{un}にも1人以上いるものとする．次の問いに答えよ．' + BR + f'(1) ${N}$ {w}を2つの{un}に分ける方法は，何通りあるか．' + BR + f'(2) ${M}$ {w}を3つの{un}に分ける方法は，何通りあるか．' + BR + f'(3) (1) の分け方がどれも同じ確率で起こるとき，{ask}確率を求めよ．ただし，A さんと B さんは，${N}$ 人の中にいるものとする．'
        s3 = {'same': f'A さんと B さんを1つにまとめて考えると，${N - 1}$ 個のものを2つの{un}に分けることになるので，(1) と同じように' + dm(f'\\dfrac{{2^{{{N - 1}}} - 2}}{{2}} = {num}'), 'diff': f'A さんのいる{un}と B さんのいる{un}の2つができる．残りの ${N - 2}$ 人は，それぞれどちらかの{un}に入るので' + dm(f'2^{{{N - 2}}} = {num}'), 'alone': f'A さんが1人で，残りの ${N - 1}$ 人がもう1つの{un}になる分け方なので' + dm('1')}[q]
        sol = [f'(1) 2つの{un}に P，Q と名前をつけて考える．${N}$ 人がそれぞれ P か Q に入る入り方は $2^{{{N}}}$ 通りで，全員が同じ{un}になる $2$ 通りを除く．名前の区別をなくすと，同じ分け方が $2$ 回ずつ数えられているので' + dm(f'\\dfrac{{2^{{{N}}} - 2}}{{2}} = \\dfrac{{{2 ** N - 2}}}{{2}} = {k2}'), f'(2) 3つの{un}に P，Q，R と名前をつけて考える．${M}$ 人の入り方は $3^{{{M}}}$ 通りある．このうち，使わない{un}があるものを除く．1つの{un}だけに入るのは $3$ 通り，ちょうど2つの{un}に入るのは，2つの{un}の選び方が $3$ 通りで' + dm(f'3\\left(2^{{{M}}} - 2\\right) = {3 * (2 ** M - 2)}') + f'通りである．よって，どの{un}にも1人以上いる入り方は' + dm(f'{3 ** M} - 3 - {3 * (2 ** M - 2)} = {full}') + '通りである．名前の区別をなくすと，同じ分け方が $3! = 6$ 回ずつ数えられているので' + dm(f'\\dfrac{{{full}}}{{6}} = {k3}'), '(3) ' + s3 + '通りである．分け方は全部で (1) より $' + str(k2) + '$ 通りなので，求める確率は' + dm(frac(num, k2))]
        v = F(num, k2)
        bad = [(dfr(x), t) for x, t in ((1 - v, 'どちらの場合の確率を求めるのかを確かめよう．'), (F(1, 2), f'どの{un}にも1人以上いることに注意しよう．'), (v / 2, '名前の区別をなくしたか，分母と分子でそろえよう．'), (F(num, 2 ** (N - 1)), '全員が同じ' + un + 'になる場合を除いたか確かめよう．')) if x != v]
        return mk_('組分けの数と確率', st, [f'{k2}\\ \\text{{通り}}', f'{k3}\\ \\text{{通り}}', dfr(v)], bad, [f'(1) {un}に名前をつけて数え，あとで区別をなくす．', f'(2) 使わない{un}がある場合を除く．', f'(3) {ask}分け方が，何通りあるかを数える．'], sol, rng, {'kind': kind, 'v': (N, M, q)})
    if kind == 'path':
        m, n = (rng.randint(4, 6), rng.randint(3, 5))
        a, b = (rng.randint(1, m - 2), rng.randint(1, n - 2))
        q = rng.choice(['short', 'avoid'])
        T, A1, A2 = (math.comb(m + n, n), math.comb(a + b, b), math.comb(m - a + n - b, n - b))
        C, D = (f'({a},\\ {b})', f'({a + 1},\\ {b + 1})')
        B2 = math.comb(m - a - 1 + n - b - 1, n - b - 1)
        st = f'図のように，東西と南北の道が碁盤の目のように通っている．交差点を，左下の O から右へ $x$ 本，上へ $y$ 本進んだところとして $(x,\\ y)$ で表す．O から $\\mathrm{{E}}({m},\\ {n})$ まで，右か上にだけ進んで行く道すじを考える．次の問いに答えよ．' + BR + '(1) 道すじは全部で何通りあるか．' + BR + f'(2) 交差点 $\\mathrm{{P}}{C}$ を通る道すじは何通りあるか．' + BR
        if q == 'short':
            st += f'(3) $\\mathrm{{P}}{C}$ から $\\mathrm{{Q}}{D}$ へまっすぐ進める近道(図の点線)ができた．近道を使う道すじも合わせて，どの道すじも同じ確率で選ばれるとき，近道を使う確率を求めよ．'
            S = A1 * B2
            v = F(S, T + S)
            s3 = f'(3) 近道を使う道すじは，O から P まで ${A1}$ 通り，Q から E までは，右へ ${m - a - 1}$ 回，上へ ${n - b - 1}$ 回進むので ${Cb(m - a - 1 + n - b - 1, n - b - 1)} = {B2}$ 通りより' + dm(f'{A1} \\cdot {B2} = {S}') + f'通りである．近道を使わない道すじは ${T}$ 通りなので，求める確率は' + dm(f'\\dfrac{{{S}}}{{{T} + {S}}} = {frac(S, T + S)}')
            bad = [(dfr(x), t) for x, t in ((F(S, T), '分母に，近道を使う道すじもたす．'), (F(A1 * A2, T), 'P を通るだけでは，近道を使ったことにならない．'), (1 - v, 'どちらの確率を求めるのかを確かめよう．'), (F(A1 * A2, T + S), 'P を通る道すじと，近道を使う道すじを区別しよう．')) if x != v and 0 < x < 1]
            h3 = '(3) 近道を使うと，P から Q へ1回で進む．'
        else:
            R1, R2 = (math.comb(a + 1 + b, b), math.comb(m - a - 1 + n - b, n - b))
            both = A1 * R2
            st += f'(3) P と交差点 $\\mathrm{{R}}({a + 1},\\ {b})$ の両方が工事中で通れない．通れる道すじは何通りあるか．'
            Z = T - A1 * A2 - R1 * R2 + both
            v = F(Z)
            s3 = f'(3) R を通る道すじは' + dm(f'{Cb(a + 1 + b, b)} \\cdot {Cb(m - a - 1 + n - b, n - b)} = {R1} \\cdot {R2} = {R1 * R2}') + f'通りである．P と R の両方を通る道すじは，P から R へは1通りなので' + dm(f'{A1} \\cdot 1 \\cdot {R2} = {both}') + '通りである．P または R を通る道すじの数を全体からひいて' + dm(f'{T} - ({A1 * A2} + {R1 * R2} - {both}) = {Z}')
            bad = [(f'{x}\\ \\text{{通り}}', t) for x, t in ((T - A1 * A2 - R1 * R2, '両方を通る道すじを，2回ひいていないか．'), (T - A1 * A2, 'R を通る道すじもひく．'), (T - R1 * R2, 'P を通る道すじもひく．'), (Z + 5, '計算を確かめよう．')) if x != Z and x > 0]
            h3 = '(3) P または R を通る道すじの数を，全体からひく．'
        sol = [f'(1) 右へ ${m}$ 回，上へ ${n}$ 回，合わせて ${m + n}$ 回進む．${m + n}$ 回のうち，上へ進む ${n}$ 回を選べばよいので' + dm(f'{Cb(m + n, n)} = {T}'), f'(2) O から P までは，右へ ${a}$ 回，上へ ${b}$ 回で ${Cb(a + b, b)} = {A1}$ 通り，P から E までは，右へ ${m - a}$ 回，上へ ${n - b}$ 回で ${Cb(m - a + n - b, n - b)} = {A2}$ 通りなので' + dm(f'{A1} \\cdot {A2} = {A1 * A2}'), s3]
        p = mk_('最短経路の数と確率', st, [f'{T}\\ \\text{{通り}}', f'{A1 * A2}\\ \\text{{通り}}', dfr(v) + ('\\ \\text{通り}' if q == 'avoid' else '')], bad, ['(1) 右と上の並べ方を数える．', '(2) P までと，P からに分けて，かける．', h3], sol, rng, {'kind': 'path' if q == 'short' else 'avoid', 'v': (m, n, a, b, q)})
        s = 0.62
        g = G(W=5.4, H=3.6, cap='')
        for i in range(m + 1):
            g.line((i * s, 0), (i * s, n * s))
        for j in range(n + 1):
            g.line((0, j * s), (m * s, j * s))
        g.dot((0, 0), '\\mathrm{O}', 'below left').dot((m * s, n * s), '\\mathrm{E}', 'above right').dot((a * s, b * s), '\\mathrm{P}', 'below left' if q == 'short' else 'above left')
        if q == 'short':
            g.line((a * s, b * s), ((a + 1) * s, (b + 1) * s), dash=True).dot(((a + 1) * s, (b + 1) * s), '\\mathrm{Q}', 'above right')
        else:
            g.dot(((a + 1) * s, b * s), '\\mathrm{R}', 'above right')
        p.figure = g.spec()
        return p
    N = rng.randint(5, 10)
    s = rng.randint(N + 3, min(2 * N, N + 6))
    od = rng.random() < 0.5
    e, o = (N // 2, (N + 1) // 2)
    P2 = math.comb(s - 1, 2) - 3 * math.comb(s - N - 1, 2)
    ev = math.comb(e, 3) + e * math.comb(o, 2)
    al = math.comb(N, 3)
    w = al - ev if od else ev
    v1, v2, v = (None, F(P2, N ** 3), F(w, al))
    it = rng.choice([('箱', '玉'), ('袋', 'カード'), ('箱', '札')])
    un = '個' if it[1] == '玉' else '枚'
    st = f'$1$ から ${N}$ までの番号が1つずつ書かれた ${N}$ {un}の{it[1]}が，{it[0]}に入っている．次の確率を求めよ．' + BR + f'(1) 1{un}取り出して番号を見てもとに戻すことを3回くり返すとき，番号の和が $u$ になる確率．ただし，$u$ は $3 \\leqq u \\leqq {N + 2}$ をみたす整数とし，$u$ の式で答えよ．' + BR + f'(2) (1) と同じ取り出し方で，番号の和が ${s}$ になる確率' + BR + f"(3) 同時に3{un}取り出すとき，番号の和が{('奇数' if od else '偶数')}になる確率"
    A1 = f'\\dfrac{{(u - 1)(u - 2)}}{{{2 * N ** 3}}}'
    s3 = f'奇数が3{un}の場合と，奇数が1{un}で偶数が2{un}の場合' if od else f'偶数が3{un}の場合と，偶数が1{un}で奇数が2{un}の場合'
    ca, cb = (math.comb(o, 3), o * math.comb(e, 2)) if od else (math.comb(e, 3), e * math.comb(o, 2))
    i, j = (o, e) if od else (e, o)
    sol = [f'(1) 番号を順に $a$，$b$，$c$ とすると，$a + b + c = u$ をみたす正の整数の組を数えればよい($u \\leqq {N + 2}$ なので，どれも ${N}$ 以下になる)．$u$ 個の○を一列に並べ，○と○の間 $u - 1$ か所から，区切りを入れる2か所を選ぶと考えて' + dm(f"{Cb('u - 1', 2)} = \\dfrac{{(u - 1)(u - 2)}}{{2}}") + f'通りある．取り出し方は全部で ${N}^{{3}} = {N ** 3}$ 通りなので' + dm(f'\\dfrac{{(u - 1)(u - 2)}}{{2}} \\cdot \\dfrac{{1}}{{{N ** 3}}} = {A1}'), f"(2) $a + b + c = {s}$ をみたす正の整数の組は，(1) と同じように ${Cb(s - 1, 2)} = {math.comb(s - 1, 2)}$ 組ある．このうち，${N}$ より大きい数があるものを除く．$a > {N}$ のとき，$a' = a - {N}$ とおくと $a' + b + c = {s - N}$ なので ${Cb(s - N - 1, 2)} = {math.comb(s - N - 1, 2)}$ 組ある．$b$，$c$ の場合も同じで，2つが同時に ${N}$ より大きくなることはないので" + dm(f'{math.comb(s - 1, 2)} - 3 \\cdot {math.comb(s - N - 1, 2)} = {P2}') + '通りである．よって' + dm(frac(P2, N ** 3)), f"(3) 奇数は ${o}$ {un}，偶数は ${e}$ {un}ある．和が{('奇数' if od else '偶数')}になるのは，{s3}なので" + dm(f'{Cb(i, 3)} + {Cb(i, 1)} \\cdot {Cb(j, 2)} = {ca} + {cb} = {w}') + f'通りである．取り出し方は全部で ${Cb(N, 3)} = {al}$ 通りなので' + dm(frac(w, al))]
    if i < 3 or s >= 2 * N + 2:
        raise Retry
    bad = [(dfr(x), t) for x, t in ((F(ca, al), '番号の偶数・奇数の組み合わせは，2通りある．'), (F(cb, al), '番号の偶数・奇数の組み合わせは，2通りある．'), (1 - v, '偶数と奇数のどちらを求めるのかを確かめよう．'), (F(1, 2), '場合の数を数えよう．')) if x != v]
    return mk_('番号の和の確率', st, [A1, dfr(v2), dfr(v)], bad, ['(1) 和が $u$ になる正の整数の組は，○と区切りで数えられる．', f'(2) (1) の数え方では，${N}$ より大きい番号もふくまれる．', '(3) 偶数と奇数が何' + un + 'ずつかで場合を分ける．'], sol, rng, {'kind': kind, 'v': (N, s, od)})

def g_absfn(rng):
    kind = rng.choice(['exp', 'pow', 'log', 'sym', 'sym'])
    if kind == 'sym':
        w = rng.choice(['x2', 'x4', 'cos', 'abs', 'poly', 'x2'])
        c = rng.choice([1, 1, 2, 3])
        a = rng.choice([1, 2, 3])
        k = rng.randint(1, 4)
        if w == 'cos':
            f, A, val, F_ = (co(k, '\\cos x'), '\\frac{\\pi}{2}', str(k), co(k, '\\sin x'))
            A_ = '\\dfrac{\\pi}{2}'
        else:
            A = A_ = str(a)
            f, F_, v = {'x2': (co(k, 'x^{2}'), trm(F(k, 3), 'x^{3}'), F(k * a ** 3, 3)), 'x4': (co(k, 'x^{4}'), trm(F(k, 5), 'x^{5}'), F(k * a ** 5, 5)), 'abs': (co(k, '|x|'), trm(F(k, 2), 'x^{2}'), F(k * a * a, 2)), 'poly': (add('x^{2}', str(k)), add(trm(F(1, 3), 'x^{3}'), trm(k, 'x')), F(a ** 3, 3) + k * a)}[w]
            val = dfr(v)
        cx = co(c, 'x')
        E, En = (f'e^{{{cx}}}', f'e^{{-{cx}}}')
        D = f'\\int_{{-{A}}}^{{{A}}}'
        st = f'次の問いに答えよ．' + BR + f'(1) 等式 $\\dfrac{{1}}{{1 + {E}}} + \\dfrac{{1}}{{1 + {En}}} = 1$ を示せ．' + BR + f'(2) $f(x)$ は連続な偶関数で，$a > 0$ とする．$t = -x$ とおく置換と (1) を使って，次の等式を示せ．' + dm(f'\\int_{{-a}}^{{a}} \\dfrac{{f(x)}}{{1 + {E}}}\\,dx = \\int_{{0}}^{{a}} f(x)\\,dx') + '(3) 次の定積分の値を求めよ．' + dm(f'{D} \\dfrac{{{f}}}{{1 + {E}}}\\,dx')
        i0 = f"\\int_{{0}}^{{{A}}} {('(' + f + ')' if w == 'poly' else f.replace('|x|', 'x'))}\\,dx"
        sol = [f'(1) 2つめの分数の分母と分子に ${E}$ をかけると' + dm(f'\\dfrac{{1}}{{1 + {En}}} = \\dfrac{{{E}}}{{{E} + 1}}') + 'なので' + dm(f'\\dfrac{{1}}{{1 + {E}}} + \\dfrac{{{E}}}{{1 + {E}}} = \\dfrac{{1 + {E}}}{{1 + {E}}} = 1'), f'(2) 左辺を $I$ とする．$t = -x$ とおくと，$dx = -dt$ で，$x : -a \\to a$ のとき $t : a \\to -a$ である．$f(-t) = f(t)$ なので' + dm(f"I = \\int_{{a}}^{{-a}} \\dfrac{{f(-t)}}{{1 + e^{{-{co(c, 't')}}}}} \\cdot (-1)\\,dt = \\int_{{-a}}^{{a}} \\dfrac{{f(t)}}{{1 + e^{{-{co(c, 't')}}}}}\\,dt") + 'もとの式とたすと，(1) より' + dm(f'2I = \\int_{{-a}}^{{a}} f(x)\\left(\\dfrac{{1}}{{1 + {E}}} + \\dfrac{{1}}{{1 + {En}}}\\right)dx = \\int_{{-a}}^{{a}} f(x)\\,dx') + '$f(x)$ は偶関数なので' + dm('2I = 2\\int_{0}^{a} f(x)\\,dx\\quad \\text{よって}\\quad I = \\int_{0}^{a} f(x)\\,dx'), f'(3) ${f}$ は偶関数なので，(2) で $a = {A_}$ とすると' + dm(f'{D} \\dfrac{{{f}}}{{1 + {E}}}\\,dx = {i0} = \\left[ {F_} \\right]_{{0}}^{{{A}}} = {val}')]
        v = F(k) if w == 'cos' else v
        bad = [(dfr(x), t) for x, t in ((2 * v, '$2I$ の値になっていないか．'), (v / 2, '偶関数の積分は $\\displaystyle \\int_{-a}^{a} f(x)\\,dx = 2\\int_{0}^{a} f(x)\\,dx$ である．'), (F(0), '奇関数の積分ではない．'), (v + 1, '計算を確かめよう．')) if x != v]
        return mk_('対称性を使う定積分', st, [PROOF, PROOF, val], bad, [f'(1) $\\dfrac{{1}}{{1 + {En}}}$ の分母と分子に ${E}$ をかける．', '(2) 左辺を $I$ とおき，置換した式ともとの式をたす．', '(3) 偶関数であることを確かめて，(2) を使う．'], sol, rng, {'kind': kind, 'w': w, 'v': (c, a, k, float(v))})
    if kind == 'exp':
        k, a = (rng.choice([1, 1, 2, 3]), rng.choice([1, 2, 3, 4, 6]))
        if k * a > 8:
            raise Retry
        g = lambda v: f'e^{{{co(k, v)}}}'
        lo, x0 = (0, F(a, 2))
        fx = add(f"\\left({add('2x', f'-{F(a) + F(2, k)}' if (F(a) + F(2, k)).denominator == 1 else '-' + dfr(F(a) + F(2, k)))}\\right){g('x')}", trm(F(1, k), ek(k * a)), dfr(F(1, k)))
        i1 = f"\\int_{{0}}^{{x}} \\left({g('x')} - {g('t')}\\right)dt = \\left[ t{g('x')} - {trm(F(1, k), g('t'))} \\right]_{{0}}^{{x}} = x{g('x')} - {trm(F(1, k), g('x'))} + {dfr(F(1, k))}"
        i2 = f"\\int_{{x}}^{{{a}}} \\left({g('t')} - {g('x')}\\right)dt = \\left[ {trm(F(1, k), g('t'))} - t{g('x')} \\right]_{{x}}^{{{a}}} = {add(trm(F(1, k), ek(k * a)), f'-{co(a, g(chr(120)))}', f'-{trm(F(1, k), g(chr(120)))}', 'x' + g('x'))}"
        d = f"""f'(x) = {add(f'2{g(chr(120))}', f"{co(k, '')}\\left({add('2x', '-' + dfr(F(a) + F(2, k)))}\\right){g('x')}" if k > 1 else f"\\left({add('2x', '-' + dfr(F(a) + F(2, k)))}\\right){g('x')}")} = {f"\\left({add(co(2 * k, 'x'), str(-k * a))}\\right){g('x')}"}"""
        lead = '' if k == 1 else dfr(F(1, k))
        val = f'{lead}\\left({ek(F(k * a, 2))} - 1\\right)^{{2}}'
        inside = f"{g('t')} - {g('x')}"
        c2 = f'-{trm(F(2, k), ek(F(k * a, 2)))}'
        minval = dm(f'f\\left({dfr(x0)}\\right) = {add(c2, trm(F(1, k), ek(k * a)), dfr(F(1, k)))} = {val}') if x0.denominator > 1 else dm(f'f({x0}) = {add(c2, trm(F(1, k), ek(k * a)), dfr(F(1, k)))} = {val}')
        bad = [(f'{lead}\\left({ek(k * a)} - 1\\right)^{{2}}', '$x$ の値を代入したときの指数を確かめよう．'), (f'{lead}\\left({ek(F(k * a, 2))} + 1\\right)^{{2}}', '展開した式の符号を確かめよう．'), (add(trm(F(1, k), ek(k * a)), dfr(F(1, k))), '$f(x)$ に代入した式を確かめよう．')]
        v = (k, a)
        why = f"$0 \\leqq t \\leqq x$ のとき ${g('t')} \\leqq {g('x')}$，$x \\leqq t \\leqq {a}$ のとき ${g('t')} \\geqq {g('x')}$"
    elif kind == 'pow':
        n, a = (rng.choice([2, 2, 3]), rng.choice([1, 2, 3, 4]))
        lo, x0 = (0, F(a, 2))
        T = lambda v: xp(n, v)
        fx = add(trm(F(2 * n, n + 1), xp(n + 1)), trm(-a, xp(n)), dfr(F(a ** (n + 1), n + 1)))
        i1 = f"\\int_{{0}}^{{x}} \\left({T('x')} - {T('t')}\\right)dt = \\left[ t{T('x')} - {trm(F(1, n + 1), xp(n + 1, 't'))} \\right]_{{0}}^{{x}} = {trm(F(n, n + 1), xp(n + 1))}"
        i2 = f"\\int_{{x}}^{{{a}}} \\left({T('t')} - {T('x')}\\right)dt = \\left[ {trm(F(1, n + 1), xp(n + 1, 't'))} - t{T('x')} \\right]_{{x}}^{{{a}}} = {add(dfr(F(a ** (n + 1), n + 1)), trm(-a, T('x')), trm(F(n, n + 1), xp(n + 1)))}"
        d = f"f'(x) = {add(trm(2 * n, xp(n)), trm(-a * n, xp(n - 1)))} = {co(n, xp(n - 1))}({add('2x', str(-a))})"
        m = F(2 * n, n + 1) * x0 ** (n + 1) - a * x0 ** n + F(a ** (n + 1), n + 1)
        val = dfr(m)
        inside = f"{T('t')} - {T('x')}"
        x_ = f'\\left({dfr(x0)}\\right)' if x0.denominator > 1 else f'({x0})'
        minval = dm(f'f{x_} = {add(dfr(F(2 * n, n + 1) * x0 ** (n + 1)), dfr(-a * x0 ** n), dfr(F(a ** (n + 1), n + 1)))} = {val}')
        bad = [(dfr(x), t) for x, t in ((F(a ** (n + 1), n + 1), '端の値と比べよう．'), (2 * m, '計算を確かめよう．'), (m / 2, '計算を確かめよう．'), (F(a, 2), '$x$ の値ではなく，$f(x)$ の値を答える．')) if x != m]
        v = (n, a)
        why = f"$0 \\leqq t \\leqq x$ のとき ${T('t')} \\leqq {T('x')}$，$x \\leqq t \\leqq {a}$ のとき ${T('t')} \\geqq {T('x')}$"
    else:
        a = rng.choice([3, 5, 7, 9, 2, 4])
        lo, x0 = (1, F(a + 1, 2))
        L = '\\log x'
        fx = add('2x', f'-{a + 1}\\log x', f'{a}\\log {a}', str(-(a + 1)))
        i1 = '\\int_{1}^{x} \\left(\\log x - \\log t\\right)dt = \\left[ t\\log x - (t\\log t - t) \\right]_{1}^{x} = x - 1 - \\log x'
        i2 = f'\\int_{{x}}^{{{a}}} \\left(\\log t - \\log x\\right)dt = \\left[ (t\\log t - t) - t\\log x \\right]_{{x}}^{{{a}}} = {a}\\log {a} - {a} - {a}\\log x + x'
        d = f"f'(x) = 2 - \\dfrac{{{a + 1}}}{{x}} = \\dfrac{{{add('2x', str(-(a + 1)))}}}{{x}}"
        lx = str(x0) if x0.denominator == 1 else f'\\dfrac{{{x0.numerator}}}{{{x0.denominator}}}'
        val = f'{a}\\log {a} - {a + 1}\\log {lx}'
        inside = '\\log t - \\log x'
        x_ = f'\\left({lx}\\right)' if x0.denominator > 1 else f'({x0})'
        minval = dm(f'f{x_} = {a + 1} - {a + 1}\\log {lx} + {a}\\log {a} - {a + 1} = {val}')
        bad = [(f'{a}\\log {a} - {a}\\log {lx}', '$\\log x$ の係数を確かめよう．'), (f'{a}\\log {a} - {a + 1}\\log {a}', '$x$ の値を確かめよう．'), (f'{a}\\log {a} - {a + 1}', '$\\log$ の項を代入し忘れていないか．')]
        v = (a,)
        why = f'$1 \\leqq t \\leqq x$ のとき $\\log t \\leqq \\log x$，$x \\leqq t \\leqq {a}$ のとき $\\log t \\geqq \\log x$'
    st = f'${lo} \\leqq x \\leqq {a}$ のとき，関数 $f(x)$ を' + dm(f'f(x) = \\int_{{{lo}}}^{{{a}}} \\left|{inside}\\right|dt') + 'で定める．次の問いに答えよ．' + BR + '(1) 絶対値の中の符号で積分する範囲を分けて，$f(x)$ を求めよ．' + BR + f"(2) $f'(x)$ を求め，$f(x)$ が最小になる $x$ の値を求めよ．" + BR + '(3) $f(x)$ の最小値を求めよ．'
    fp = d.split(' = ')[-1]
    sol = [f'(1) {why}なので，積分する範囲を $t = x$ で分ける．積分では $t$ が変数で，$x$ は定数とみる．' + dm(i1) + dm(i2) + 'この2つをたして' + dm(f'f(x) = {fx}'), '(2) (1) の式を微分すると' + dm(d) + f"${lo} < x < {a}$ で $f'(x) = 0$ となるのは $x = {dfr(x0)}$ で，その前後で $f'(x)$ の符号は負から正に変わる．よって，$f(x)$ は $x = {dfr(x0)}$ のとき最小になる．", '(3) (1) の式に代入して' + minval]
    return mk_('積分で定めた関数の最小値', st, [f'f(x) = {fx}', f"f'(x) = {fp},\\ x = {dfr(x0)}", val], bad, ['(1) $t < x$ のときと $t > x$ のときに分ける．', "(2) $f'(x) = 0$ となる $x$ の前後で，符号を調べる．", '(3) (1) の式に代入する．'], sol, rng, {'kind': kind, 'v': v, 'x0': float(x0), 'lo': lo, 'a': a})

def f_absfn(m):
    k, v = (m['kind'], m['v'])
    if k == 'sym':
        return None
    f = {'exp': lambda t: math.exp(v[0] * t), 'pow': lambda t: t ** v[0], 'log': lambda t: math.log(t)}[k]
    lo, a = (m['lo'], m['a'])
    x = m['x0']
    top = f(a)
    sx, sy = (3.4 / a, 2.4 / top)
    P = lambda t, y: (t * sx, y * sy)
    T = [lo + (a - lo) * i / 60 for i in range(61)]
    c = f(x)
    g = G(W=4.8, H=3.4, cap='$f(x)$ は，曲線と水平な直線にはさまれた部分(網かけ)の面積．縦と横の目もりはそろえていない')
    L = [t for t in T if t < x] + [x]
    R = [x] + [t for t in T if t > x]
    g.area(*[P(t, f(t)) for t in L], P(lo, c)).area(*[P(t, f(t)) for t in R], P(a, c))
    g.line((-0.2, 0), (3.9, 0), color='gray').line((0, -0.2), (0, 2.8), color='gray')
    g.line(*[P(t, f(t)) for t in T], color='blue').line(P(lo, c), P(a, c), color='red').line(P(x, 0), P(x, c), dash=True, color='gray').line(P(a, 0), P(a, top), dash=True, color='gray')
    if lo:
        g.line(P(lo, 0), P(lo, c), dash=True, color='gray').text(P(lo, 0), '1', 'below')
    return g.text((3.9, 0), 't', 'below').text(P(x, 0), 'x', 'below').text(P(a, 0), str(a), 'below').text((0, 0), '\\mathrm{O}', 'below left')

det3 = lambda M: M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])

vm = lambda R: '\\begin{vmatrix} ' + ' \\\\ '.join((' & '.join(map(str, r)) for r in R)) + ' \\end{vmatrix}'

def g_detgeo(rng):
    kind = rng.choice(['line', 'line', 'van', 'circ'])
    if kind == 'line':
        a, c = rng.sample(range(-3, 5), 2)
        b, d = (rng.randint(-3, 5) for _ in range(2))
        k = rng.choice([1, 1, 2, -1])
        A, B, C = (b - d, c - a, a * d - b * c)
        if A == 0 or C == 0 or (math.gcd(math.gcd(A, B), C) > 1 and rng.random() < 0.5):
            raise Retry
        D = A * A - 4 * k * B * C
        r = math.isqrt(D) if D > 0 else 0
        if r * r != D or D <= 0:
            raise Retry
        ts = sorted({F(-A + s * r, 2 * k * B) for s in (1, -1)})
        if any((t.denominator > 3 for t in ts)) or any((t == a and k * a * a == b or (t == c and k * c * c == d) for t in ts)):
            raise Retry
        t0 = rng.choice([t for t in range(-2, 5) if t not in ts and t not in (a, c)])
        q0 = k * t0 * t0
        S = F(abs(A * t0 + B * q0 + C), 2)
        ln = lambda x, y: add(trm(A, x), trm(B, y), str(C))
        eq = add(trm(k * B, 't^{2}'), trm(A, 't'), str(C))
        st = f'座標平面上の3点 $\\mathrm{{P}}({a},\\ {b})$，$\\mathrm{{Q}}({c},\\ {d})$，$\\mathrm{{R}}(x,\\ y)$ に対して，行列式' + dm(f"D(x,\\ y) = {vm([['x', 'y', 1], [a, b, 1], [c, d, 1]])}") + 'を考える．次の問いに答えよ．' + BR + '(1) $D(x,\\ y)$ を計算し，P，Q，R が一直線上にあるとき $D(x,\\ y) = 0$ となることを確かめよ．' + BR + f"(2) 放物線 $y = {co(k, 'x^{2}')}$ の上の点 $\\mathrm{{R}}(t,\\ {co(k, 't^{2}')})$ が，直線 PQ の上にあるとき，$t$ の値をすべて求めよ．" + BR + f'(3) $\\mathrm{{R}}({t0},\\ {q0})$ のとき，三角形 PQR の面積を求めよ．ただし，面積が $\\dfrac{{1}}{{2}}\\left|D(x,\\ y)\\right|$ であることを使ってよい．'
        sl = F(d - b, c - a)
        sol = ['(1) 第1行で展開すると' + dm(f"D(x,\\ y) = x{vm([[b, 1], [d, 1]])} - y{vm([[a, 1], [c, 1]])} + {vm([[a, b], [c, d]])} = {ln('x', 'y')}") + f'P，Q を通る直線の傾きは ${dfr(sl)}$ なので，その方程式は' + dm(f"y - {pn(b)} = {co(sl, '')}(x - {pn(a)})" if sl not in (1, -1) else f"y - {pn(b)} = {('-' if sl < 0 else '')}(x - {pn(a)})") + f"両辺に ${B}$ をかけて整理すると ${ln('x', 'y')} = 0$，つまり $D(x,\\ y) = 0$ である．よって，R が直線 PQ の上にあるとき $D(x,\\ y) = 0$ となる．", f"(2) (1) の式に $x = t$，$y = {co(k, 't^{2}')}$ を代入して，$0$ とおくと" + dm(f'{eq} = 0') + 'これを解いて' + dm('t = ' + ',\\ '.join(map(dfr, ts))), f'(3) (1) の式に $x = {t0}$，$y = {q0}$ を代入すると' + dm(f'D({t0},\\ {q0}) = {add(str(A * t0), str(B * q0), str(C))} = {A * t0 + B * q0 + C}') + 'なので，面積は' + dm(f'\\dfrac{{1}}{{2}}\\left|{A * t0 + B * q0 + C}\\right| = {dfr(S)}')]
        bad = [(dfr(x), t) for x, t in ((2 * S, '$\\dfrac{1}{2}$ をかけるのを忘れていないか．'), (S + 1, '代入した式を確かめよう．'), (S / 2, '計算を確かめよう．'), (F(abs(A * t0 - B * q0 + C), 2), '展開したときの $y$ の項の符号を確かめよう．')) if x != S and x > 0]
        return mk_('行列式と一直線上にある条件', st, [f"D(x,\\ y) = {ln('x', 'y')}", 't = ' + ',\\ '.join(map(dfr, ts)), dfr(S)], bad, ['(1) 第1行で展開する．', '(2) (1) の式に代入して $0$ とおく．', '(3) (1) の式に代入する．'], sol, rng, {'kind': kind, 'v': (a, b, c, d, k, t0)})
    if kind == 'van':
        xs = sorted(rng.sample(range(-3, 4), 3))
        p, q, r = (nz(rng, -3, 3), rng.randint(-4, 4), rng.randint(-4, 5))
        ys = [p * x * x + q * x + r for x in xs]
        if max(map(abs, ys)) > 20 or xs == [-1, 0, 1]:
            raise Retry
        a, b, c = xs
        V = (b - a) * (c - a) * (c - b)
        st = '次の問いに答えよ．' + BR + '(1) 次の行列式を因数分解した形で表せ．' + dm(vm([['1', 'a', 'a^{2}'], ['1', 'b', 'b^{2}'], ['1', 'c', 'c^{2}']])) + f'(2) $a = {a}$，$b = {b}$，$c = {c}$ のときの (1) の行列式の値を求めよ．また，座標平面上の，$x$ 座標がどれもちがう3点を通る曲線 $y = p + qx + rx^{{2}}$ が，いつもただ1つに決まる理由を，(1) を用いて説明せよ．' + BR + f'(3) 3点 $({a},\\ {ys[0]})$，$({b},\\ {ys[1]})$，$({c},\\ {ys[2]})$ を通る曲線 $y = p + qx + rx^{{2}}$ の方程式を求めよ．'
        E = lambda x, y: add('p', trm(x, 'q'), trm(x * x, 'r')) + f' = {y}'
        poly = lambda p, q, r: 'y = ' + add(trm(p, 'x^{2}'), trm(q, 'x'), str(r))
        d1, d2 = (F(ys[1] - ys[0], b - a), F(ys[2] - ys[1], c - b))
        sol = ['(1) 第2行と第3行から第1行をひくと' + dm(vm([['1', 'a', 'a^{2}'], ['0', 'b - a', 'b^{2} - a^{2}'], ['0', 'c - a', 'c^{2} - a^{2}']])) + '第1列で展開し，各行から $b - a$，$c - a$ をくくり出すと' + dm(f"(b - a)(c - a){vm([['1', 'b + a'], ['1', 'c + a']])} = (b - a)(c - a)(c - b)"), '(2) (1) の式に代入して' + dm(f'\\{{{b} - {pn(a)}\\}}\\{{{c} - {pn(a)}\\}}\\{{{c} - {pn(b)}\\}} = {b - a} \\cdot {c - a} \\cdot {c - b} = {V}') + '3点の $x$ 座標を $a$，$b$，$c$ とすると，$p$，$q$，$r$ の連立1次方程式の係数の行列式は (1) の行列式である．$a$，$b$，$c$ がどれもちがうので，その値は $0$ ではない．よって，解 $p$，$q$，$r$ はただ1組に決まる．', '(3) 3点の座標を代入して' + dm('\\left\\{\\begin{array}{l} ' + ' \\\\ '.join((E(x, y) for x, y in zip(xs, ys))) + ' \\end{array}\\right.') + 'となりあう式をひいて，$x$ 座標の差でわると' + dm(f"{add('q', trm(a + b, 'r'))} = {dfr(d1)},\\qquad {add('q', trm(b + c, 'r'))} = {dfr(d2)}") + f'この2つから $r = {p}$，$q = {q}$ となり，はじめの式に代入して $p = {r}$ である．よって' + dm(poly(p, q, r))]
        bad = [(poly(-p, q, r), '通る点を代入して確かめよう．'), (poly(p, -q, r), '通る点を代入して確かめよう．') if q else (poly(p, 1, r), '通る点を代入して確かめよう．'), (poly(p, q, r + 1), '通る点を代入して確かめよう．')]
        return mk_('行列式と3点を通る放物線', st, ['(b - a)(c - a)(c - b)', f'{V},\\ \\text{{理由は解説のとおり}}', poly(p, q, r)], bad, ['(1) 第2行と第3行から，第1行をひく．', '(2) 連立1次方程式がただ1組の解をもつのは，係数の行列式が $0$ でないとき．', '(3) 3つの式から，となりあう式をひく．'], sol, rng, {'kind': kind, 'v': (xs, ys)})
    x0, y0 = (rng.randint(-2, 3), rng.randint(-2, 3))
    R2 = rng.choice([5, 10, 25, 13])
    pts = [(x, y) for x in range(-6, 7) for y in range(-6, 7) if x * x + y * y == R2]
    q = rng.sample(pts, 3)
    P = [(x + x0, y + y0) for x, y in q]
    mx = max((abs(z) for t in P for z in t))
    S = [x * x + y * y for x, y in P]
    D1 = det3([[x, y, 1] for x, y in P])
    if mx > 5 or D1 == 0 or (0, 0) == (x0, y0) or (0 in S and rng.random() < 0.3) or (max(S) > 30):
        raise Retry
    D2, D3, D4 = (det3([[s, y, 1] for s, (x, y) in zip(S, P)]), det3([[s, x, 1] for s, (x, y) in zip(S, P)]), det3([[s, x, y] for s, (x, y) in zip(S, P)]))
    if max(map(abs, (D2, D3, D4))) > 400:
        raise Retry
    c0 = x0 * x0 + y0 * y0 - R2
    eq = add('x^{2}', 'y^{2}', trm(-2 * x0, 'x'), trm(-2 * y0, 'y'), str(c0)) + ' = 0'
    st = '座標平面上の3点 $' + '$，$'.join((f'({x},\\ {y})' for x, y in P)) + '$ に対して，次の方程式を考える．' + dm(vm([['x^{2} + y^{2}', 'x', 'y', '1']] + [[s, x, y, 1] for s, (x, y) in zip(S, P)]) + ' = 0\\qquad \\cdots ①') + '①の左辺の行列式の第1行と第 $j$ 列を取り除いてできる3次の行列式を $\\Delta_{j}$ とする．次の問いに答えよ．' + BR + '(1) ①の左辺を第1行で展開した式を，$\\Delta_{1}$，$\\Delta_{2}$，$\\Delta_{3}$，$\\Delta_{4}$ を用いて表し，①の表す図形が，与えられた3点を通る理由を述べよ．' + BR + '(2) $\\Delta_{1}$，$\\Delta_{2}$，$\\Delta_{3}$，$\\Delta_{4}$ の値を求めよ．' + BR + '(3) ①の表す図形の中心と半径を求めよ．'
    ex_ = '\\Delta_{1}\\left(x^{2} + y^{2}\\right) - \\Delta_{2}x + \\Delta_{3}y - \\Delta_{4}'
    Ds = [D1, D2, D3, D4]
    M = [[[x, y, 1] for x, y in P], [[s, y, 1] for s, (x, y) in zip(S, P)], [[s, x, 1] for s, (x, y) in zip(S, P)], [[s, x, y] for s, (x, y) in zip(S, P)]]
    cen = lambda x, y, r: f'\\text{{中心}}\\ ({x},\\ {y}),\\ \\text{{半径}}\\ {r}'
    sq = lambda v, a: v + '^{2}' if a == 0 else f'({add(v, str(-a))})^{{2}}'
    sol = ['(1) 第1行で展開すると' + dm(ex_ + ' = 0') + '①の左辺の $(x,\\ y)$ に，与えられた3点のどれかの座標を代入すると，第1行がその点の行と等しくなる．2つの行が等しい行列式の値は $0$ なので，①が成り立つ．よって，①の表す図形は3点を通る．', '(2) それぞれ計算すると' + dm(',\\quad '.join((f'\\Delta_{{{i + 1}}} = {vm(M[i])} = {Ds[i]}' for i in (0, 1)))) + dm(',\\quad '.join((f'\\Delta_{{{i + 1}}} = {vm(M[i])} = {Ds[i]}' for i in (2, 3)))), '(3) (1) の式に代入すると' + dm(add(co(D1, '\\left(x^{2} + y^{2}\\right)'), trm(-D2, 'x'), trm(D3, 'y'), str(-D4)) + ' = 0') + (f'両辺を ${D1}$ でわって' + dm(eq) if D1 != 1 else '') + '平方完成すると' + dm(f"{sq('x', x0)} + {sq('y', y0)} = {R2}") + f'よって，中心が $({x0},\\ {y0})$，半径が ${rq(R2)}$ の円である．']
    bad = [(cen(-x0, -y0, rq(R2)), '平方完成の符号を確かめよう．'), (cen(x0, y0, str(R2)), '半径は，右辺の正の平方根である．'), (cen(2 * x0, 2 * y0, rq(R2)), '平方完成では，$x$ の係数の半分を使う．')]
    return mk_('行列式と3点を通る円', st, [ex_ + ' = 0', ',\\ '.join((f'\\Delta_{{{i + 1}}} = {v}' for i, v in enumerate(Ds))), cen(x0, y0, rq(R2))], bad, ['(1) 展開したときの符号は，$+$，$-$，$+$，$-$ と交互になる．', '(2) 3次の行列式を4つ計算する．', '(3) (1) の式に代入して，平方完成する．'], sol, rng, {'kind': kind, 'v': (P, x0, y0, R2)})

pmat = lambda R: '\\begin{pmatrix} ' + ' \\\\ '.join((' & '.join(r) for r in R)) + ' \\end{pmatrix}'

def quad(A, B, C):
    return add(trm(A, 'x^{2}'), trm(B, 'xy'), trm(C, 'y^{2}'))

def g_linimg(rng):
    kind = rng.choice(['circ', 'axes', 'axes', 'line'])
    if kind in ('circ', 'axes'):
        if kind == 'circ':
            p, q, r, s = (rng.randint(-2, 3) for _ in range(4))
            if p * r + q * s == 0 or (p, q, r, s).count(0) > 1 or (p * q + r * s == 0 and rng.random() < 0.5):
                raise Retry
            rad = rng.choice([1, 1, 2])
        else:
            p, q = rng.choice([(2, 1), (3, 1), (3, 2), (4, 1), (1, 2), (1, 3), (2, -1), (3, -1), (3, -2), (2, 3), (4, -1), (1, -2)])
            r, s, rad = (q, p, 1)
        d = p * s - q * r
        if d == 0 or abs(d) > 15:
            raise Retry
        M = pmat([[str(p), str(q)], [str(r), str(s)]])
        sg, ad = (1 if d > 0 else -1, abs(d))
        inv = (f'\\dfrac{{1}}{{{ad}}}' if ad > 1 else '') + pmat([[str(sg * s), str(-sg * q)], [str(-sg * r), str(sg * p)]])
        A, B, C, D = (s * s + r * r, -2 * (s * q + r * p), q * q + p * p, d * d * rad * rad)
        g = math.gcd(math.gcd(A, B), math.gcd(C, D)) if kind == 'circ' else 1
        A, B, C, D = (z // g for z in (A, B, C, D))
        E = quad(A, B, C) + f' = {D}'
        cir = f'x^{{2}} + y^{{2}} = {rad * rad}'
        ar = lambda v: co(v, '\\pi')
        area = abs(d) * rad * rad
        l1, l2 = (add(trm(sg * s, 'x'), trm(-sg * q, 'y')), add(trm(-sg * r, 'x'), trm(sg * p, 'y')))
        st0 = '行列' + dm('A = ' + M) + f"で表される1次変換 $f$ によって，円 $K:\\ {cir}$ がうつる図形を $K'$ とする．次の問いに答えよ．" + BR
        q1 = '(1) $A$ の行列式の値と，逆行列 $A^{-1}$ を求めよ．' + BR + "(2) $K'$ の方程式を求めよ．" + BR
        s1 = f'(1) $|A| = {pn(p)} \\cdot {pn(s)} - {pn(q)} \\cdot {pn(r)} = {d}$ なので' + dm('A^{-1} = ' + inv)
        den = lambda l: f'\\dfrac{{{l}}}{{{ad}}}' if ad > 1 else l
        s2 = "(2) $K$ の上の点 $(u,\\ v)$ が $K'$ の上の点 $(x,\\ y)$ にうつるとすると，(1) より" + dm(f'u = {den(l1)},\\qquad v = {den(l2)}') + f'$u^{{2}} + v^{{2}} = {rad * rad}$ に代入して' + (f'，両辺に ${ad}^{{2}}$ をかけると' if ad > 1 else '') + dm(f'({l1})^{{2}} + ({l2})^{{2}} = {d * d * rad * rad}') + '展開して整理すると' + dm(E)
        A1 = f'|A| = {d},\\ A^{{-1}} = {inv}'
        if kind == 'circ':
            st = st0 + q1 + "(3) $K'$ で囲まれた部分の面積を求めよ．ただし，1次変換で図形の面積は $|A|$ の絶対値の倍になることを使ってよい．"
            sol = [s1, s2, f'(3) $K$ で囲まれた部分の面積は ${ar(rad * rad)}$ で，$f$ によって面積は $|{d}| = {abs(d)}$ 倍になるので' + dm((f'{abs(d)} \\cdot {ar(rad * rad)} = ' if rad > 1 or abs(d) > 1 else '') + ar(area))]
            bad = [(ar(area + 1), '行列式の値を確かめよう．'), (ar(d * d * rad * rad) if d * d != abs(d) else ar(area + 2), '面積の倍率は，行列式の絶対値である(2乗ではない)．'), (ar(F(area, 2)), '計算を確かめよう．'), (ar(area + 3), '計算を確かめよう．')]
            return mk_('1次変換による円の像と面積', st, [A1, E, ar(area)], bad, ['(1) 2次の逆行列の公式を使う．', '(2) うつる前の点 $(u,\\ v)$ を $x$，$y$ で表して，$K$ の方程式に代入する．', '(3) 面積は，行列式の絶対値の倍になる．'], sol, rng, {'kind': kind, 'M': (p, q, r, s), 'rad': rad})
        u, v = sorted((abs(p + q), abs(p - q)), reverse=True)
        E1, E2 = (p + q, p - q)
        st = st0 + q1 + "(3) $A$ の固有値と，それぞれの固有ベクトルを求めよ．また，それを用いて，楕円 $K'$ の長軸と短軸の長さを求めよ．"
        big = '\\begin{pmatrix} 1 \\\\ 1 \\end{pmatrix}' if abs(E1) > abs(E2) else '\\begin{pmatrix} 1 \\\\ -1 \\end{pmatrix}'
        ans = lambda a, b: f'\\text{{長軸}}\\ {a},\\ \\text{{短軸}}\\ {b}'
        sol = [s1, s2, '(3) 固有方程式は' + dm(f'({p} - \\lambda)^{{2}} - {q * q} = 0') + f'なので，固有値は $\\lambda = {E1},\\ {E2}$ である．固有ベクトルは' + dm(f'\\lambda = {E1}:\\ \\begin{{pmatrix}} 1 \\\\ 1 \\end{{pmatrix}},\\qquad \\lambda = {E2}:\\ \\begin{{pmatrix}} 1 \\\\ -1 \\end{{pmatrix}}') + f"(それぞれ $0$ でない定数倍でもよい)である．この2つの向きは垂直で，$f$ によって，円 $K$ は $\\begin{{pmatrix}} 1 \\\\ 1 \\end{{pmatrix}}$ の向きに ${abs(E1)}$ 倍，$\\begin{{pmatrix}} 1 \\\\ -1 \\end{{pmatrix}}$ の向きに ${abs(E2)}$ 倍される(負の固有値のときは，向きも反対になる)．$K$ の半径は $1$ なので，$K'$ は，中心から軸の端までの長さが ${u}$ と ${v}$ の楕円である．よって" + dm(ans(2 * u, 2 * v)) + f'長軸は ${big}$ の向きである．']
        bad = [(ans(u, v), '中心から軸の端までの長さではなく，軸全体の長さを答える．'), (ans(u * u, v * v) if u * u != 2 * u or v * v != 2 * v else ans(4 * u, 4 * v), '固有値の2乗ではない．'), (ans(2 * u + 2, 2 * v), '固有値を確かめよう．'), (ans(2 * u, 2 * v + 1), '固有値を確かめよう．')]
        al = [f'\\lambda = {E1},\\ {E2},\\ ']
        return mk_('1次変換による円の像と楕円の軸', st, [A1, E, al[0] + ans(2 * u, 2 * v)], [(al[0] + b, w) for b, w in bad], ['(1) 2次の逆行列の公式を使う．', '(2) うつる前の点 $(u,\\ v)$ を $x$，$y$ で表して，$K$ の方程式に代入する．', '(3) 固有ベクトルの向きには，固有値の倍だけのびる．'], sol, rng, {'kind': kind, 'M': (p, q, r, s), 'rad': 1})
    P, Q = rng.choice([((1, 1), (1, -1)), ((1, 1), (1, 2)), ((2, 1), (1, 1)), ((1, 0), (1, 1)), ((1, 2), (0, 1)), ((3, 1), (2, 1))])
    m = [rng.randint(-2, 3) for _ in range(4)]
    a, b, c, d = m
    D = a * d - b * c
    im = lambda t: (a * t[0] + b * t[1], c * t[0] + d * t[1])
    if D in (0, 1, -1) or abs(D) > 9 or m.count(0) > 1:
        raise Retry
    k, h = (nz(rng, -2, 3), rng.randint(1, 4))
    P1, Q1 = (im(P), im(Q))
    z0, zd = (im((0, h)), im((1, k)))
    if zd[0] == 0 or 0 in (zd[1],):
        raise Retry
    al, be, ga = (zd[1], -zd[0], -(zd[1] * z0[0] - zd[0] * z0[1]))
    if al < 0:
        al, be, ga = (-al, -be, -ga)
    g = math.gcd(math.gcd(al, be), ga)
    al, be, ga = (al // g, be // g, ga // g)
    L = add(trm(al, 'x'), trm(be, 'y'), str(ga)) + ' = 0'
    T = F(abs(P[0] * Q[1] - P[1] * Q[0]), 2)
    M = pmat([[str(a), str(b)], [str(c), str(d)]])
    W = pmat([[str(P[0]), str(Q[0])], [str(P[1]), str(Q[1])]])
    W1 = pmat([[str(P1[0]), str(Q1[0])], [str(P1[1]), str(Q1[1])]])
    e = P[0] * Q[1] - P[1] * Q[0]
    Wi = ('' if e == 1 else '-' if e == -1 else f'\\dfrac{{1}}{{{e}}}' if e > 0 else f'-\\dfrac{{1}}{{{-e}}}') + pmat([[str(Q[1]), str(-Q[0])], [str(-P[1]), str(P[0])]])
    pt = lambda t: f'({t[0]},\\ {t[1]})'
    st = f"行列 $A$ で表される1次変換 $f$ によって，点 $\\mathrm{{P}}{pt(P)}$ は点 $\\mathrm{{P}}'{pt(P1)}$ に，点 $\\mathrm{{Q}}{pt(Q)}$ は点 $\\mathrm{{Q}}'{pt(Q1)}$ にうつる．次の問いに答えよ．" + BR + '(1) 行列 $A$ を求めよ．' + BR + f"(2) 直線 $y = {add(co(k, 'x'), str(h))}$ が $f$ によってうつる直線の方程式を求めよ．" + BR + f"(3) 原点を O とする．三角形 OPQ の面積と，それが $f$ によってうつる三角形 $\\mathrm{{OP'Q'}}$ の面積の比 $\\dfrac{{\\triangle \\mathrm{{OP'Q'}}}}{{\\triangle \\mathrm{{OPQ}}}}$ を求めよ．また，円 $x^{{2}} + y^{{2}} = 1$ がうつる図形で囲まれた部分の面積を求めよ．"
    T1 = F(abs(P1[0] * Q1[1] - P1[1] * Q1[0]), 2)
    lx, ly = (add(co(a, 't') if a else '', trm(b, f"({add(co(k, 't'), str(h))})") if b else ''), add(co(c, 't') if c else '', trm(d, f"({add(co(k, 't'), str(h))})") if d else ''))
    sx, sy = (add(trm(zd[0], 't'), str(z0[0])), add(trm(zd[1], 't'), str(z0[1])))
    sol = ['(1) 2つの条件をまとめて書くと' + dm(f'A{W} = {W1}') + '右から逆行列をかけて' + dm(f"A = {W1} \\cdot {(Wi if not Wi.startswith('-') else chr(92) + 'left(' + Wi + chr(92) + 'right)')} = {M}"), f"(2) 直線の上の点は $(t,\\ {add(co(k, 't'), str(h))})$ と表せる．うつった点を $(x,\\ y)$ とすると" + dm(f"x = {lx}{('' if lx == sx else f' = {sx}')},\\qquad y = {ly}{('' if ly == sy else f' = {sy}')}") + '$t$ を消去すると' + dm(L), '(3) 三角形の面積は' + dm(f'\\triangle \\mathrm{{OPQ}} = \\dfrac{{1}}{{2}}\\left|{pn(P[0])} \\cdot {pn(Q[1])} - {pn(P[1])} \\cdot {pn(Q[0])}\\right| = {dfr(T)}') + dm(f"\\triangle \\mathrm{{OP'Q'}} = \\dfrac{{1}}{{2}}\\left|{pn(P1[0])} \\cdot {pn(Q1[1])} - {pn(P1[1])} \\cdot {pn(Q1[0])}\\right| = {dfr(T1)}") + f'なので，比は ${abs(D)}$ である．これは，$|A| = {D}$ の絶対値に等しい．円で囲まれた部分の面積も同じように ${abs(D)}$ 倍になるので' + dm(f"{abs(D)} \\cdot \\pi = {co(abs(D), chr(92) + 'pi')}")]
    an = lambda r, s: f"\\text{{比}}\\ {r},\\ \\text{{面積}}\\ {co(s, chr(92) + 'pi')}"
    bad = [(an(abs(D), D * D), '面積の倍率は，行列式の絶対値である(2乗ではない)．'), (an(abs(D) + 1, abs(D) + 1), '三角形の面積を確かめよう．'), (an(dfr(F(1, abs(D))), F(1, abs(D))), '比の分母と分子を確かめよう．')]
    return mk_('1次変換と直線の像・面積の比', st, ['A = ' + M, L, an(abs(D), abs(D))], bad, ['(1) 2つの条件を，1つの行列の式にまとめる．', '(2) 直線の上の点を $t$ で表して，うつった点を求める．', '(3) 面積の比は，行列式の絶対値になる．'], sol, rng, {'kind': kind, 'M': tuple(m), 'P': P, 'Q': Q, 'l': (k, h)})

def f_linimg(m):
    if m['kind'] == 'line':
        return None
    p, q, r, s = m['M']
    R = m['rad']
    T = [2 * math.pi * i / 90 for i in range(91)]
    C = [(R * math.cos(t), R * math.sin(t)) for t in T]
    E = [(p * x + q * y, r * x + s * y) for x, y in C]
    w, h = (max((abs(x) for x, y in E + C)), max((abs(y) for x, y in E + C)))
    k = 1.6 / max(w, h)
    z = lambda P: (P[0] * k, P[1] * k)
    g = G(W=4.4, H=3.8, cap="円 $K$(点線)と，その像 $K'$")
    g.line(z((-w * 1.15, 0)), z((w * 1.2, 0)), color='gray').line(z((0, -h * 1.15)), z((0, h * 1.2)), color='gray')
    g.line(*map(z, C), color='blue', dash=True).line(*map(z, E), color='red')
    if m['kind'] == 'axes':
        for a, e in (((1, 1), p + q), ((1, -1), p - q)):
            u = (a[0] * e / math.sqrt(2), a[1] * e / math.sqrt(2))
            g.line(z(u), z((-u[0], -u[1])), color='gray', dash=True)
    return g.text(z((w * 1.2, 0)), 'x', 'below').text(z((0, h * 1.2)), 'y', 'left')

RF = "\\left|x'y'' - y'x''\\right|"

def g_arc(rng):
    kind = rng.choice(['inv', 'spi', 'cat', 'loop'])
    a = rng.randint(1, 5)
    A = '' if a == 1 else str(a)
    form = '媒介変数 $t$ で表された曲線の，点 $(x,\\ y)$ における曲率半径 $R$ は' + dm(f"R = \\dfrac{{\\left\\{{(x')^{{2}} + (y')^{{2}}\\right\\}}^{{\\frac{{3}}{{2}}}}}}{{{RF}}}") + "で求められる($'$ は $t$ についての微分を表す)．"
    if kind == 'inv':
        U = rng.choice([('\\pi', '\\pi^{2}', math.pi, F(1)), ('\\frac{\\pi}{2}', '\\pi^{2}', math.pi / 2, F(1, 4)), ('2\\pi', '\\pi^{2}', 2 * math.pi, F(4)), ('1', '', 1, F(1)), ('2', '', 2, F(4)), ('3', '', 3, F(9)), ('\\frac{\\pi}{3}', '\\pi^{2}', math.pi / 3, F(1, 9)), ('4', '', 4, F(16))])
        x, y = (f'x = {A}(\\cos t + t\\sin t),\\qquad y = {A}(\\sin t - t\\cos t)', None)
        if a == 1:
            x = 'x = \\cos t + t\\sin t,\\qquad y = \\sin t - t\\cos t'
        L = trm(F(a, 2) * U[3], U[1])
        q3 = f'(3) 曲線 $C$ の上の，どの点での法線(接線に垂直な直線)も，原点からの距離が ${a}$ であることを示せ．'
        bad = None
        AT = co(a, 't')
        st = '曲線' + dm(f'C:\\ {x}\\qquad (t > 0)') + 'について，次の問いに答えよ．' + BR + f"(1) $x'$，$y'$ を求めよ．また，$C$ の $0 < t \\leqq {U[0].replace('frac', 'dfrac')}$ の部分の長さを求めよ．" + BR + '(2) ' + form + '$C$ の曲率半径 $R$ を $t$ の式で表せ．' + BR + q3
        sol = ['(1) 積の微分より' + dm(f"x' = {(A + '(' if A else '')}-\\sin t + \\sin t + t\\cos t{(')' if A else '')} = {co(a, 't')}\\cos t") + dm(f"y' = {(A + '(' if A else '')}\\cos t - \\cos t + t\\sin t{(')' if A else '')} = {co(a, 't')}\\sin t") + f"$t > 0$ なので，$\\sqrt{{(x')^{{2}} + (y')^{{2}}}} = {AT}$ である．よって，長さは" + dm(f"\\int_{{0}}^{{{U[0]}}} {AT}\\,dt = \\left[ {trm(F(a, 2), 't^{2}')} \\right]_{{0}}^{{{U[0]}}} = {L}"), '(2) さらに微分して' + dm(f"x'' = {(A + '(' if A else '')}\\cos t - t\\sin t{(')' if A else '')},\\qquad y'' = {(A + '(' if A else '')}\\sin t + t\\cos t{(')' if A else '')}") + 'なので' + dm(f"x'y'' - y'x'' = {co(a * a, 't')}\\left\\{{\\cos t(\\sin t + t\\cos t) - \\sin t(\\cos t - t\\sin t)\\right\\}} = {co(a * a, 't^{2}')}") + 'よって' + dm(f"R = \\dfrac{{{('(' + AT + ')' if a > 1 else 't')}^{{3}}}}{{{co(a * a, 't^{2}')}}} = {AT}"), f'(3) 接線の向きは $(\\cos t,\\ \\sin t)$ なので，点 $(x_{{0}},\\ y_{{0}})$ における法線の方程式は' + dm('\\cos t \\cdot (x - x_{0}) + \\sin t \\cdot (y - y_{0}) = 0') + 'である．ここで' + dm(f"x_{{0}}\\cos t + y_{{0}}\\sin t = {(A + chr(92) + 'left(' if A else '')}\\cos^{{2}} t + t\\sin t\\cos t + \\sin^{{2}} t - t\\sin t\\cos t{(chr(92) + 'right)' if A else '')} = {a}") + 'なので，法線の方程式は' + dm(f'x\\cos t + y\\sin t = {a}') + 'となる．原点とこの直線の距離は' + dm(f'\\dfrac{{|0 + 0 - {a}|}}{{\\sqrt{{\\cos^{{2}} t + \\sin^{{2}} t}}}} = {a}') + 'で，$t$ によらない．']
        A_ = [f"x' = {AT}\\cos t,\\ y' = {AT}\\sin t,\\ \\text{{長さ}}\\ {L}", f'R = {AT}', PROOF]
        meta = (a, U[2])
    elif kind == 'spi':
        k = rng.choice([1, 2, 3])
        um, up = rng.choice([(1, ''), (2, ''), (3, ''), (1, '\\pi'), (2, '\\pi')])
        U = trm(um, up)
        e = f"e^{{{co(k, 't')}}}"
        w = rq(1 + k * k)
        u_ = trm(k * um, up)
        eU = 'e' if u_ == '1' else f'e^{{{u_}}}'
        LC = trm(F(a, k), w)
        L = f'{LC}\\left({eU} - 1\\right)'
        st = '曲線' + dm(f'C:\\ x = {A}{e}\\cos t,\\qquad y = {A}{e}\\sin t') + 'について，次の問いに答えよ．' + BR + f"(1) $x'$，$y'$ を求めよ．また，$C$ の $0 \\leqq t \\leqq {U}$ の部分の長さを求めよ．" + BR + '(2) ' + form + '$C$ の曲率半径 $R$ を $t$ の式で表せ．' + BR + "(3) 位置ベクトル $\\vec r = (x,\\ y)$ と接線ベクトル $\\vec r\\,' = (x',\\ y')$ のなす角を $\\theta$ とするとき，$\\cos\\theta$ の値を求めよ．"
        kc, ks = (co(k, '\\cos t'), co(k, '\\sin t'))
        Ae = A + e
        c2 = k * k - 1
        x2 = f"{Ae}\\left({add(trm(c2, chr(92) + 'cos t'), f'-{2 * k}' + chr(92) + 'sin t')}\\right)" if c2 else f'-{2 * a}{e}\\sin t'
        y2 = f"{Ae}\\left({add(trm(c2, chr(92) + 'sin t'), f'{2 * k}' + chr(92) + 'cos t')}\\right)" if c2 else f'{2 * a}{e}\\cos t'
        E2 = f'e^{{{2 * k}t}}'
        cs = lambda n, d: f'\\dfrac{{{n}}}{{{d}}}'
        sol = ['(1) 積の微分より' + dm(f"x' = {Ae}({kc} - \\sin t),\\qquad y' = {Ae}({ks} + \\cos t)") + 'である．2乗してたすと，$\\sin t\\cos t$ の項は消えて' + dm(f"(x')^{{2}} + (y')^{{2}} = {(co(a * a, '') if a > 1 else '')}{E2}\\left({('' if k == 1 else k * k)}{('1' if k == 1 else '')} + 1\\right) = {(1 + k * k) * a * a}{E2}") + 'よって，長さは' + dm(f'\\int_{{0}}^{{{U}}} {A}{w}{e}\\,dt = {LC}\\left[ {e} \\right]_{{0}}^{{{U}}} = {L}'), '(2) さらに微分すると' + dm(f"x'' = {x2},\\qquad y'' = {y2}") + 'なので' + dm(f"x'y'' - y'x'' = {(1 + k * k) * a * a}{E2}") + 'よって' + dm(f'R = \\dfrac{{\\left({A}{w}{e}\\right)^{{3}}}}{{{(1 + k * k) * a * a}{E2}}} = {A}{w}{e}'), '(3) 内積は' + dm(f"\\vec r \\cdot \\vec r\\,' = xx' + yy' = {('' if a == 1 else a * a)}{E2}\\left\\{{\\cos t({kc} - \\sin t) + \\sin t({ks} + \\cos t)\\right\\}} = {co(k * a * a, E2)}") + f"で，$|\\vec r| = {Ae}$，$|\\vec r\\,'| = {A}{w}{e}$ なので" + dm(f'\\cos\\theta = \\dfrac{{{co(k * a * a, E2)}}}{{{Ae} \\cdot {A}{w}{e}}} = {cs(k, w)}') + 'となり，$t$ によらない．']
        A_ = [f"x' = {Ae}({kc} - \\sin t),\\ y' = {Ae}({ks} + \\cos t),\\ \\text{{長さ}}\\ {L}", f'R = {A}{w}{e}', f'\\cos\\theta = {cs(k, w)}']
        bad = [(f'\\cos\\theta = {cs(1, w)}' if k > 1 else '\\cos\\theta = \\dfrac{1}{2}', '内積を確かめよう．'), (f'\\cos\\theta = -{cs(k, w)}', '符号を確かめよう．'), ('\\cos\\theta = 0', '垂直ではない．内積を計算しよう．'), ('\\cos\\theta = ' + cs(k + 1, w) if k + 1 < math.sqrt(1 + k * k) else '\\cos\\theta = 1', '大きさを確かめよう．')]
        meta = (a, k, um * (math.pi if up else 1))
    elif kind == 'cat':
        u = rng.randint(1, 3) * a
        b = 'x' if a == 1 else f'\\frac{{x}}{{{a}}}'
        y = f"y = {trm(F(a, 2), f'{chr(92)}left(e^{{{b}}} + e^{{-{b}}}{chr(92)}right)')}"
        z = u // a
        L = trm(F(a, 2), f'\\left({ek(z)} - {ek(-z)}\\right)')
        Y1 = f'\\dfrac{{1}}{{2}}\\left(e^{{{b}}} - e^{{-{b}}}\\right)'
        S = f'\\dfrac{{1}}{{2}}\\left(e^{{{b}}} + e^{{-{b}}}\\right)'
        yy = 'y' if a == 1 else f'\\dfrac{{y}}{{{a}}}'
        y2a = 'y' if a == 1 else f'\\dfrac{{1}}{{{a}}} \\cdot {yy}'
        R = 'y^{2}' if a == 1 else f'\\dfrac{{y^{{2}}}}{{{a}}}'
        st = '曲線' + dm(f'C:\\ {y}') + 'について，次の問いに答えよ．' + BR + f"(1) $1 + (y')^{{2}} = {('y^{2}' if a == 1 else f'{chr(92)}left({yy}{chr(92)}right)^{{2}}')}$ となることを示せ．また，$C$ の $0 \\leqq x \\leqq {u}$ の部分の長さを求めよ．" + BR + '(2) 曲線 $y = f(x)$ の，点 $(x,\\ y)$ における曲率半径 $R$ は' + dm("R = \\dfrac{\\left\\{1 + (y')^{2}\\right\\}^{\\frac{3}{2}}}{\\left|y''\\right|}") + 'で求められる．$C$ の曲率半径 $R$ を $y$ の式で表せ．' + BR + '(3) $C$ の曲率半径 $R$ の最小値と，そのときの $C$ の上の点の座標を求めよ．'
        sol = ['(1) 微分すると' + dm(f"y' = {Y1}") + f'なので，$e^{{{b}}} \\cdot e^{{-{b}}} = 1$ に注意して' + dm(f"1 + (y')^{{2}} = 1 + \\dfrac{{1}}{{4}}\\left(e^{{{(co(2, 'x') if a == 1 else f'{chr(92)}frac{{2x}}{{{a}}}')}}} - 2 + e^{{-{(co(2, 'x') if a == 1 else f'{chr(92)}frac{{2x}}{{{a}}}')}}}\\right) = \\left\\{{{S}\\right\\}}^{{2}} = {('y^{2}' if a == 1 else f'{chr(92)}left({yy}{chr(92)}right)^{{2}}')}") + 'よって，長さは' + dm(f"\\int_{{0}}^{{{u}}} {S}\\,dx = \\left[ {trm(F(a, 2), f'{chr(92)}left(e^{{{b}}} - e^{{-{b}}}{chr(92)}right)')} \\right]_{{0}}^{{{u}}} = {L}"), '(2) もう一度微分すると' + dm(f"y'' = {trm(F(1, 2 * a), f'{chr(92)}left(e^{{{b}}} + e^{{-{b}}}{chr(92)}right)')} = {('y' if a == 1 else f'{chr(92)}dfrac{{y}}{{{a * a}}}')}") + '$y > 0$ なので，(1) より' + dm(f"R = {('y^{3}' if a == 1 else f'{chr(92)}left({yy}{chr(92)}right)^{{3}}')} \\div {('y' if a == 1 else f'{chr(92)}dfrac{{y}}{{{a * a}}}')} = {R}"), f'(3) $y > 0$ なので，$R$ は $y$ が最小のとき最小になる．相加平均と相乗平均の関係より' + dm(f'{S} \\geqq \\sqrt{{e^{{{b}}} \\cdot e^{{-{b}}}}} = 1') + f'なので，$y \\geqq {a}$ で，等号は $x = 0$ のとき成り立つ．よって，点 $(0,\\ {a})$ で最小になり' + dm(f"R = {('1^{2}' if a == 1 else f'{chr(92)}dfrac{{{a}^{{2}}}}{{{a}}}')} = {a}")]
        A_ = [f'\\text{{(証明は解説のとおり)}},\\ \\text{{長さ}}\\ {L}', f'R = {R}', f'\\text{{最小値}}\\ {a},\\ \\text{{点}}\\ (0,\\ {a})']
        o = lambda r, y: f'\\text{{最小値}}\\ {r},\\ \\text{{点}}\\ (0,\\ {y})'
        bad = [(o(a + 1, a), '$y$ の最小値を代入しよう．'), (o(dfr(F(1, a)) if a > 1 else 2, a), '曲率ではなく，曲率半径を答える．'), (o(a, a + 1), '$x = 0$ のときの $y$ の値を確かめよう．')]
        meta = (a, u)
    else:
        u = rng.choice([1, 2, 3])
        x = trm(a, 't^{2}')
        y = f'{A}\\left(t - \\dfrac{{1}}{{3}}t^{{3}}\\right)' if a > 1 else 't - \\dfrac{1}{3}t^{3}'
        L = dfr(F(a) * (u + F(u ** 3, 3)))
        R = f"{('' if a == 2 else dfr(F(a, 2)))}(1 + t^{{2}})^{{2}}"
        t0 = rng.choice([1, 2])
        c1 = '(1 + t^{2})'
        st = '曲線' + dm(f'C:\\ x = {x},\\qquad y = {y}') + 'について，次の問いに答えよ．' + BR + f"(1) $x'$，$y'$ を求めよ．また，$C$ の $0 \\leqq t \\leqq {u}$ の部分の長さを求めよ．" + BR + '(2) ' + form + '$C$ の曲率半径 $R$ を $t$ の式で表せ．' + BR + f'(3) $R$ の最小値を求めよ．また，$t = {t0}$ のときの $R$ の値は，最小値の何倍か．'
        A2 = co(a * a, '') if a > 1 else ''
        xx, yy_ = (f"{co(2 * a, 't')}", f'{A}(1 - t^{{2}})' if a > 1 else '1 - t^{2}')
        sol = ['(1) 微分すると' + dm(f"x' = {xx},\\qquad y' = {yy_}") + 'なので' + dm(f"(x')^{{2}} + (y')^{{2}} = {A2}\\left\\{{4t^{{2}} + (1 - t^{{2}})^{{2}}\\right\\}} = {A2}(1 + t^{{2}})^{{2}}" if a > 1 else "(x')^{2} + (y')^{2} = 4t^{2} + (1 - t^{2})^{2} = (1 + t^{2})^{2}") + 'よって，長さは' + dm(f'\\int_{{0}}^{{{u}}} {A}{c1}\\,dt = {A}\\left[ t + \\dfrac{{1}}{{3}}t^{{3}} \\right]_{{0}}^{{{u}}} = {L}'), '(2) さらに微分すると' + dm(f"x'' = {2 * a},\\qquad y'' = {co(-2 * a, 't')}") + 'なので' + dm(f"x'y'' - y'x'' = {co(-4 * a * a, 't^{2}')} - {co(2 * a * a, '')}(1 - t^{{2}}) = -{2 * a * a}{c1}") + 'よって' + dm(f"R = \\dfrac{{{('' if a == 1 else a ** 3)}{c1}^{{3}}}}{{{2 * a * a}{c1}}} = {R}"), f'(3) $t^{{2}} \\geqq 0$ なので，$R$ は $t = 0$ のとき最小で，最小値は' + dm(dfr(F(a, 2))) + f'である．$t = {t0}$ のとき' + dm(f"R = {(dfr(F(a, 2)) + ' ' + chr(92) + 'cdot ' if a != 2 else '')}(1 + {t0 * t0})^{{2}} = {dfr(F(a, 2) * (1 + t0 * t0) ** 2)}") + f'なので，最小値の ${(1 + t0 * t0) ** 2}$ 倍である．']
        A_ = [f"x' = {xx},\\ y' = {yy_},\\ \\text{{長さ}}\\ {L}", f'R = {R}', f'\\text{{最小値}}\\ {dfr(F(a, 2))},\\ {(1 + t0 * t0) ** 2}\\ \\text{{倍}}']
        o = lambda r, m: f'\\text{{最小値}}\\ {dfr(r)},\\ {m}\\ \\text{{倍}}'
        bad = [(o(F(a), (1 + t0 * t0) ** 2), '$t = 0$ を代入した値を確かめよう．'), (o(F(a, 2), 1 + t0 * t0), '2乗を忘れていないか．'), (o(F(a, 2), (1 + t0 * t0) ** 3), '約分を確かめよう．')]
        meta = (a, u, t0)
    if bad is None:
        return mk_arc_inv(st, A_, sol, rng, a, meta)
    h = {'spi': '(3) 内積を，2つのベクトルの大きさでわる．', 'cat': '(3) $y$ が最小になる点を考える．', 'loop': '(3) $t^{2} \\geqq 0$ を使う．'}[kind]
    return mk_('曲線の長さと曲率半径', st, A_, bad, ['(1) 微分してから，2乗の和を整理する．', '(2) もう一度微分して，公式に代入する．', h], sol, rng, {'kind': kind, 'v': meta})

def mk_arc_inv(st, A_, sol, rng, a, meta):
    f = lambda r: f'R = {r},\\ {PROOF}'
    bad = [(f(co(a, 't^{2}')), '約分を確かめよう．'), (f(co(a * a, 't')) if a > 1 else f('2t'), '約分を確かめよう．'), (f(f"\\dfrac{{1}}{{{co(a, 't')}}}"), '曲率ではなく，曲率半径を答える．'), (f(str(a + 1)), '$t$ によって変わる．')]
    p = mk_('曲線の長さと曲率半径', st, [A_[0], A_[1], A_[2]], bad, ['(1) 微分してから，2乗の和を整理する．', '(2) もう一度微分して，公式に代入する．', '(3) 法線の方程式を作り，点と直線の距離の公式を使う．'], sol, rng, {'kind': 'inv', 'v': meta})
    for c in p.choices:
        if c.correct:
            c.tex = f(co(a, 't'))
    return p

def f_arc(m):
    k, v = (m['kind'], m['v'])
    if k == 'inv':
        T = [6.2 * i / 90 for i in range(91)]
        P = [(math.cos(t) + t * math.sin(t), math.sin(t) - t * math.cos(t)) for t in T]
        s = 0.42
        t0 = 2.1
        a, b = (math.cos(t0) + t0 * math.sin(t0), math.sin(t0) - t0 * math.cos(t0))
        g = G(W=5.0, H=3.8, cap='曲線 $C$ と，点 P での法線(点線)．円は，原点が中心で，法線に接する')
        g.line((-2.4, 0), (3.0, 0), color='gray').line((0, -2.7), (0, 1.6), color='gray')
        g.line(*[(x * s, y * s) for x, y in P], color='red').circ((0, 0), s, color='blue')
        F0 = (math.cos(t0), math.sin(t0))
        d = (F0[0] - a, F0[1] - b)
        return g.line((a * s, b * s), ((a + 1.35 * d[0]) * s, (b + 1.35 * d[1]) * s), dash=True, color='gray').dot((a * s, b * s), '\\mathrm{P}', 'above right').text((3.0, 0), 'x', 'below').text((0, 1.6), 'y', 'left').text((-0.05, -0.05), '\\mathrm{O}', 'below left')
    if k == 'spi':
        w = v[1]
        T = [-3.4 / w + (3.4 / w + 1.9 / w ** 0.5) * i / 90 for i in range(91)]
        P = [(math.exp(w * t) * math.cos(t), math.exp(w * t) * math.sin(t)) for t in T]
    elif k == 'cat':
        P = [(-1.6 + 3.2 * i / 60, math.cosh(-1.6 + 3.2 * i / 60)) for i in range(61)]
    else:
        P = [(t * t, t - t ** 3 / 3) for t in (-2.1 + 4.2 * i / 80 for i in range(81))]
    X, Y = ([p[0] for p in P] + [0], [p[1] for p in P] + [0])
    s = min(3.6 / (max(X) - min(X)), 2.6 / (max(Y) - min(Y)))
    g = G(W=5.0, H=3.6, cap='曲線 $C$')
    x0, x1, y0, y1 = (min(X) * s - 0.3, max(X) * s + 0.4, min(Y) * s - 0.3, max(Y) * s + 0.4)
    return g.line((x0, 0), (x1, 0), color='gray').line((0, y0), (0, y1), color='gray').line(*[(x * s, y * s) for x, y in P], color='red').text((x1, 0), 'x', 'below').text((0, y1), 'y', 'left').text((0, 0), '\\mathrm{O}', 'below left')

def g_ordint(rng):
    kind = rng.choice(['pow', 'exp', 'atan', 'sin'])
    note = 'ただし，$x$ と $y$ の積分の順序を変えてもよいことは，証明しないで使ってよい．'
    lg = lambda r: f'\\log {r}' if F(r).denominator == 1 else f'\\log {dfr(r)}'
    if kind == 'pow':
        q, p = sorted(rng.sample(range(0, 8), 2))
        r = F(p + 1, q + 1)
        num = add(xp(p) or '1', '-' + (xp(q) or '1'))
        st = f'次の問いに答えよ．{note}' + BR + f'(1) $0 < x < 1$ のとき，$x$ を定数とみて，$\\displaystyle \\int_{{{q}}}^{{{p}}} x^{{y}}\\,dy$ を求めよ．' + BR + '(2) $y \\geqq 0$ のとき，$y$ を定数とみて，$\\displaystyle \\int_{0}^{1} x^{y}\\,dx$ を求めよ．' + BR + '(3) (1)，(2) を用いて，次の定積分の値を求めよ．' + dm(f'I = \\int_{{0}}^{{1}} \\dfrac{{{num}}}{{\\log x}}\\,dx')
        A = [f'\\dfrac{{{num}}}{{\\log x}}', '\\dfrac{1}{y + 1}', lg(r)]
        sol = ['(1) $x^{y} = e^{y\\log x}$ を $y$ で積分すると $\\dfrac{x^{y}}{\\log x}$ になるので' + dm(f'\\int_{{{q}}}^{{{p}}} x^{{y}}\\,dy = \\left[ \\dfrac{{x^{{y}}}}{{\\log x}} \\right]_{{y = {q}}}^{{y = {p}}} = {A[0]}'), '(2) $y$ は定数なので' + dm('\\int_{0}^{1} x^{y}\\,dx = \\left[ \\dfrac{x^{y + 1}}{y + 1} \\right]_{x = 0}^{x = 1} = \\dfrac{1}{y + 1}'), '(3) (1) より，$I$ は2重積分で表せる．積分の順序を変えて，(2) を使うと' + dm(f'I = \\int_{{0}}^{{1}} \\left(\\int_{{{q}}}^{{{p}}} x^{{y}}\\,dy\\right)dx = \\int_{{{q}}}^{{{p}}} \\left(\\int_{{0}}^{{1}} x^{{y}}\\,dx\\right)dy') + dm(f"= \\int_{{{q}}}^{{{p}}} \\dfrac{{1}}{{y + 1}}\\,dy = \\left[ \\log(y + 1) \\right]_{{{q}}}^{{{p}}} = {('' if q == 0 else f'{chr(92)}log {p + 1} - {chr(92)}log {q + 1} = ')}{lg(r)}")]
        bad = [(lg(1 / r) if r.numerator > 1 and r != 1 else '0', '積分の範囲の向きを確かめよう．'), (lg(F(p + 2, q + 1)), '(2) の式を確かめよう．'), (dfr(r), '$\\dfrac{1}{y + 1}$ の積分は $\\log(y + 1)$ である．'), (lg(r + 1), '計算を確かめよう．')]
        v = (p, q)
        val = math.log(r)
    elif kind in ('exp', 'atan'):
        a, b = sorted(rng.sample(range(1, 7), 2))
        r = F(b, a)
        ax, bx = (co(a, 'x'), co(b, 'x'))
        if kind == 'exp':
            num, f = (f'e^{{-{ax}}} - e^{{-{bx}}}', 'e^{-xy}')
            i2 = '\\dfrac{1}{y}'
            A3 = lg(r)
            s1 = dm(f'\\int_{{{a}}}^{{{b}}} e^{{-xy}}\\,dy = \\left[ -\\dfrac{{1}}{{x}}e^{{-xy}} \\right]_{{y = {a}}}^{{y = {b}}} = \\dfrac{{{num}}}{{x}}')
            s2 = dm('\\int_{0}^{\\infty} e^{-xy}\\,dx = \\lim_{M \\to \\infty} \\left[ -\\dfrac{1}{y}e^{-xy} \\right]_{x = 0}^{x = M} = \\lim_{M \\to \\infty} \\dfrac{1}{y}\\left(1 - e^{-My}\\right) = \\dfrac{1}{y}')
            s3 = dm(f"= \\int_{{{a}}}^{{{b}}} \\dfrac{{1}}{{y}}\\,dy = \\left[ \\log y \\right]_{{{a}}}^{{{b}}} = {('' if a == 1 else f'{chr(92)}log {b} - {chr(92)}log {a} = ')}{A3}")
            bad = [(lg(1 / r), '積分の範囲の向きを確かめよう．'), (str(b - a), '$\\dfrac{1}{y}$ を積分しよう．'), (lg(F(b + 1, a)), '計算を確かめよう．'), ('\\infty', '2つの項の差の積分は収束する．')]
            val = math.log(r)
        else:
            num, f = (f'\\tan^{{-1}} {bx} - \\tan^{{-1}} {ax}', '\\dfrac{1}{1 + x^{2}y^{2}}')
            i2 = '\\dfrac{\\pi}{2y}'
            A3 = f'\\dfrac{{\\pi}}{{2}}{lg(r)}'
            s1 = '$t = xy$ とおくと，$dt = x\\,dy$ なので' + dm(f'\\int_{{{a}}}^{{{b}}} \\dfrac{{1}}{{1 + x^{{2}}y^{{2}}}}\\,dy = \\left[ \\dfrac{{1}}{{x}}\\tan^{{-1}} xy \\right]_{{y = {a}}}^{{y = {b}}} = \\dfrac{{{num}}}{{x}}')
            s2 = '同じように' + dm('\\int_{0}^{\\infty} \\dfrac{1}{1 + x^{2}y^{2}}\\,dx = \\lim_{M \\to \\infty} \\left[ \\dfrac{1}{y}\\tan^{-1} xy \\right]_{x = 0}^{x = M} = \\dfrac{1}{y} \\cdot \\dfrac{\\pi}{2} = \\dfrac{\\pi}{2y}')
            s3 = dm(f'= \\int_{{{a}}}^{{{b}}} \\dfrac{{\\pi}}{{2y}}\\,dy = \\dfrac{{\\pi}}{{2}}\\left[ \\log y \\right]_{{{a}}}^{{{b}}} = {A3}')
            bad = [(lg(r), '$\\tan^{-1} x$ の極限値 $\\dfrac{\\pi}{2}$ を忘れていないか．'), (f'\\pi {lg(r)}', '(2) の式を確かめよう．'), (f'\\dfrac{{\\pi}}{{2}}{lg(1 / r)}', '積分の範囲の向きを確かめよう．'), ('\\dfrac{\\pi}{2}', '$\\dfrac{1}{y}$ を積分しよう．')]
            val = math.pi / 2 * math.log(r)
        st = f'次の問いに答えよ．{note}' + BR + f'(1) $x > 0$ のとき，$x$ を定数とみて，$\\displaystyle \\int_{{{a}}}^{{{b}}} {f}\\,dy$ を求めよ．' + BR + f'(2) $y > 0$ のとき，$y$ を定数とみて，$\\displaystyle \\int_{{0}}^{{\\infty}} {f}\\,dx$ を求めよ．' + BR + '(3) (1)，(2) を用いて，次の広義積分の値を求めよ．' + dm(f'I = \\int_{{0}}^{{\\infty}} \\dfrac{{{num}}}{{x}}\\,dx')
        A = [f'\\dfrac{{{num}}}{{x}}', i2, A3]
        sol = ['(1) ' + ('$x$ は定数なので' if kind == 'exp' else '') + s1, '(2) ' + ('$y$ は正の定数なので' if kind == 'exp' else '') + s2, '(3) (1) より，$I$ は2重積分で表せる．積分の順序を変えて，(2) を使うと' + dm(f'I = \\int_{{0}}^{{\\infty}} \\left(\\int_{{{a}}}^{{{b}}} {f}\\,dy\\right)dx = \\int_{{{a}}}^{{{b}}} \\left(\\int_{{0}}^{{\\infty}} {f}\\,dx\\right)dy') + s3]
        v = (a, b)
    else:
        c, a = (rng.choice([1, 1, 2, 3]), rng.randint(1, 5))
        r = F(c * c + a * a, c * c)
        E = 'e^{-x}' if c == 1 else f'e^{{-{c}x}}'
        ax = co(a, 'x')
        i2 = f'\\dfrac{{y}}{{y^{{2}} + {c * c}}}'
        A3 = f'\\dfrac{{1}}{{2}}{lg(r)}'
        hint = f'\\int_{{0}}^{{\\infty}} {E}\\sin xy\\,dx'
        num = f'{E}(1 - \\cos {ax})'
        st = f'次の問いに答えよ．{note}' + BR + f'(1) $x > 0$ のとき，$x$ を定数とみて，$\\displaystyle \\int_{{0}}^{{{a}}} {E}\\sin xy\\,dy$ を求めよ．' + BR + f'(2) $y > 0$ のとき，$y$ を定数とみて，$\\displaystyle {hint}$ を求めよ．' + BR + '(3) (1)，(2) を用いて，次の広義積分の値を求めよ．' + dm(f'I = \\int_{{0}}^{{\\infty}} \\dfrac{{{num}}}{{x}}\\,dx')
        A = [f'\\dfrac{{{num}}}{{x}}', i2, A3]
        p1 = f'J = \\left[ -\\dfrac{{1}}{{y}}{E}\\cos xy \\right]_{{0}}^{{\\infty}} - \\dfrac{{{c}}}{{y}}\\int_{{0}}^{{\\infty}} {E}\\cos xy\\,dx'
        p2 = f'= \\dfrac{{1}}{{y}} - \\dfrac{{{c}}}{{y}}\\left(\\left[ \\dfrac{{1}}{{y}}{E}\\sin xy \\right]_{{0}}^{{\\infty}} + \\dfrac{{{c}}}{{y}}J\\right) = \\dfrac{{1}}{{y}} - \\dfrac{{{c * c}}}{{y^{{2}}}}J'
        sol = [f'(1) $x$ は定数なので，${E}$ も定数である．' + dm(f'\\int_{{0}}^{{{a}}} {E}\\sin xy\\,dy = {E}\\left[ -\\dfrac{{1}}{{x}}\\cos xy \\right]_{{y = 0}}^{{y = {a}}} = \\dfrac{{{num}}}{{x}}'), '(2) 求める積分を $J$ とおき，部分積分を2回使う．' + dm(p1) + dm(p2) + f'両辺に $y^{{2}}$ をかけて整理すると $(y^{{2}} + {c * c})J = y$ なので' + dm('J = ' + i2), '(3) (1) より，$I$ は2重積分で表せる．積分の順序を変えて，(2) を使うと' + dm(f'I = \\int_{{0}}^{{\\infty}} \\left(\\int_{{0}}^{{{a}}} {E}\\sin xy\\,dy\\right)dx = \\int_{{0}}^{{{a}}} \\left({hint}\\right)dy') + dm(f"= \\int_{{0}}^{{{a}}} {i2}\\,dy = \\left[ \\dfrac{{1}}{{2}}\\log(y^{{2}} + {c * c}) \\right]_{{0}}^{{{a}}} = {('' if c == 1 else f'{chr(92)}dfrac{{1}}{{2}}({chr(92)}log {c * c + a * a} - {chr(92)}log {c * c}) = ')}{A3}")]
        bad = [(lg(r), '$\\dfrac{1}{2}$ を忘れていないか．'), (f'\\dfrac{{1}}{{2}}{lg(r + 1)}', '代入した値を確かめよう．'), (f'-\\dfrac{{1}}{{2}}{lg(r)}', '符号を確かめよう．'), (f'\\tan^{{-1}} {a}', '(2) の式の分子を確かめよう．')]
        v = (c, a)
        val = 0.5 * math.log(r)
    if len({b[0] for b in bad} - {A[2]}) < 3:
        raise Retry
    return mk_('積分の順序を変えて求める定積分', st, A, [b for b in bad if b[0] != A[2]], ['(1) $x$ を定数とみて，$y$ で積分する．', '(2) $y$ を定数とみて，$x$ で積分する．', '(3) (1) の式を使って，$I$ を2重積分で表す．'], sol, rng, {'kind': kind, 'v': v, 'val': float(val)})

PS = [PT('cu_count', '場合の数と確率(組分け・最短経路・番号の和)', often(g_count, 200), '確率と統計')]

CALC = with_answer_fig([PT('cu_absfn', '積分で定めた関数(絶対値と最小値・対称性)', often(g_absfn, 60), '1変数の微分積分'), PT('cu_arc', '曲線の長さと曲率半径', often(g_arc, 60), '1変数の微分積分')], {'cu_absfn': f_absfn, 'cu_arc': f_arc})

PD = [PT('cu_ordint', '積分の順序を変えて求める定積分', often(g_ordint, 60), '偏微分・重積分')]

LA = [PT('cu_detgeo', '行列式と図形(直線・放物線・円)', often(g_detgeo, 800), '連立1次方程式と行列式')]

VS = with_answer_fig([PT('cu_linimg', '1次変換による図形の像と面積', often(g_linimg, 400), 'ベクトル空間と線形写像')], {'cu_linimg': f_linimg})
