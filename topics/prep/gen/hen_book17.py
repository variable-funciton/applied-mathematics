# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from fractions import Fraction as F

from .ex_core import Retry
from .hen_book import trm
from .hen_book2 import PT
from .hen_book8 import mk_
from .lib_book import dfr, dm
from .ml_book import co, often
from .ny_book import BR
from .vb_book import add


COS = {0: (1, 0), 1: (0, F(1, 2)), 2: (F(1, 2), 0), 3: (0, 0), 4: (F(-1, 2), 0), 5: (0, F(-1, 2)), 6: (-1, 0), 7: (0, F(-1, 2)), 8: (F(-1, 2), 0), 9: (0, 0), 10: (F(1, 2), 0), 11: (0, F(1, 2))}

def tv(fn, n):
    return COS[(n if fn == 'cos' else n - 3) % 12]

def r3(c):
    c = F(c)
    if not c:
        return ''
    s = '' if abs(c.numerator) == 1 else str(abs(c.numerator))
    b = f'{s}\\sqrt{{3}}'
    return ('-' if c < 0 else '') + (b if c.denominator == 1 else f'\\dfrac{{{b}}}{{{c.denominator}}}')

def ang(n):
    f = F(n, 6)
    a = '' if f.numerator == 1 else str(f.numerator)
    return f'{a}\\pi' if f.denominator == 1 else f'\\dfrac{{{a}\\pi}}{{{f.denominator}}}'

def lr(p):
    s = ',\\ '.join(p)
    return f'\\left({s}\\right)' if 'dfrac' in s else f'({s})'

def ext_sol(pts, vals, zz):
    out, ans = ([], [])
    for p, v, (a, h, hs, as_) in zip(pts, vals, zz):
        if hs < 0:
            out.append(f'${p}$ では，$H = {h} < 0$ なので，極値をとらない．')
        else:
            w = '小' if as_ > 0 else '大'
            out.append(f"${p}$ では，$H = {h} > 0$，$f_{{xx}} = {a} {('>' if as_ > 0 else '<')} 0$ なので，極{w}になる．極{w}値は ${v}$ である．")
            ans.append(f'{p}\\ \\text{{で極{w}値}}\\ {v}')
    return (out, ',\\ '.join(ans))

def g_trigext(rng):
    kind = rng.choice(['sum', 'sum', 'angle', 'mix', 'lin'])
    dom = '0 < x < 2\\pi,\\ 0 < y < 2\\pi'
    H = 'H = f_{xx}f_{yy} - (f_{xy})^{2}'
    if kind == 'sum':
        u, w = rng.choice([('cos', 'sin'), ('sin', 'cos'), ('cos', 'sin'), ('sin', 'sin')])
        p, q, c = (rng.choice([-4, -3, -2, 2, 3, 4]), rng.choice([-4, -3, -2, 2, 3, 4]), rng.randint(-3, 3))
        T = lambda k, f, v: co(k, f'\\{f} {v}')
        f = add(T(p, u, 'x'), T(q, w, 'y'), str(c))
        d = {'cos': ('sin', -1), 'sin': ('cos', 1)}
        fx, fy = (T(p * d[u][1], d[u][0], 'x'), T(q * d[w][1], d[w][0], 'y'))
        xs, ys = ([6] if u == 'cos' else [3, 9], [6] if w == 'cos' else [3, 9])
        z0 = lambda t, v: f'\\{d[t][0]} {v} = 0\\ \\text{{より}}\\ {v} = ' + ('\\pi' if t == 'cos' else '\\dfrac{\\pi}{2},\\ \\dfrac{3\\pi}{2}')
        s1 = '偏導関数は' + dm(f'f_{{x}} = {fx},\\qquad f_{{y}} = {fy}') + f"$0 < x < 2\\pi$ で ${z0(u, 'x')}$，$0 < y < 2\\pi$ で ${z0(w, 'y')}$ である．"
        xx, yy = (T(-p, u, 'x'), T(-q, w, 'y'))
        sec = (xx, '0', yy)
        P = [(a, b) for a in xs for b in ys]
        val = lambda a, b: (p * tv(u, a)[0], q * tv(w, b)[0])
        pts = [lr((ang(a), ang(b))) for a, b in P]
        vals = [str(sum(val(a, b)) + c) for a, b in P]
        pr = lambda v: f'({v})' if v < 0 else str(v)
        zz = [(str(-m), f'{pr(-m)} \\cdot {pr(-n)} - 0^{{2}} = {m * n}', m * n, -m) for m, n in (val(*z) for z in P)]
        meta = (u, w, p, q, c)
    elif kind == 'angle':
        t, k = (rng.choice(['sin', 'cos']), rng.choice([-6, -4, -3, -2, -1, 1, 2, 3, 4, 6]))
        c = rng.choice([0, 0, 1, 2, -1])
        dom = '0 < x < \\pi,\\ 0 < y < \\pi'
        K = '' if k == 1 else '-' if k == -1 else str(k)
        f = add(f'{K}\\left\\{{\\{t} x + \\{t} y + \\{t} (x + y)\\right\\}}' if K else f'\\{t} x + \\{t} y + \\{t} (x + y)', str(c))
        D = {'sin': ('cos', 1), 'cos': ('sin', -1)}[t]
        L = {1: '', -1: '-'}.get(k * D[1], str(k * D[1]))
        cur = lambda m, z: z if not m else f'{m}\\left\\{{{z}\\right\\}}'
        gd = lambda v: cur(L, f'\\{D[0]} {v} + \\{D[0]} (x + y)')
        n = 2 if t == 'sin' else 4
        s1 = '偏導関数は' + dm(f"f_{{x}} = {gd('x')},\\qquad f_{{y}} = {gd('y')}") + f'$f_{{x}} = f_{{y}} = 0$ より $\\{D[0]} x = -\\{D[0]} (x + y) = \\{D[0]} y$ である．'
        if t == 'sin':
            s1 += '$0 < x < \\pi$，$0 < y < \\pi$ で $\\cos x = \\cos y$ となるのは $x = y$ のときだけである．$f_{x} = 0$ に代入すると' + dm('\\cos x + \\cos 2x = 2\\cos^{2} x + \\cos x - 1 = (2\\cos x - 1)(\\cos x + 1) = 0') + '$0 < x < \\pi$ では $\\cos x \\neq -1$ なので，$\\cos x = \\dfrac{1}{2}$ より $x = \\dfrac{\\pi}{3}$ である．'
        else:
            s1 += '$0 < x < \\pi$，$0 < y < \\pi$ で $\\sin x = \\sin y$ となるのは，$x = y$ または $x + y = \\pi$ のときである．$x + y = \\pi$ とすると，$\\sin (x + y) = 0$ より $\\sin x = 0$ となるが，$0 < x < \\pi$ ではありえない．$x = y$ を $f_{x} = 0$ に代入すると' + dm('\\sin x + \\sin 2x = \\sin x(1 + 2\\cos x) = 0') + '$\\sin x > 0$ なので，$\\cos x = -\\dfrac{1}{2}$ より $x = \\dfrac{2\\pi}{3}$ である．'
        M = {1: '-', -1: ''}.get(k, str(-k))
        sec = (cur(M, f'\\{t} x + \\{t} (x + y)'), f'{M}\\{t} (x + y)', cur(M, f'\\{t} y + \\{t} (x + y)'))
        if t == 'sin':
            A, B, v, h = (r3(-k), r3(F(-k, 2)), add(r3(F(3 * k, 2)), str(c)), F(9 * k * k, 4))
        else:
            A, B, v, h = (str(k), dfr(F(k, 2)), dfr(F(-3 * k, 2) + c), F(3 * k * k, 4))
        P, pts, vals = ([(n, n)], [lr((ang(n), ang(n)))], [v])
        pq = lambda s: f'\\left({s}\\right)' if s[0] == '-' or 'dfrac' in s else s
        zz = [(A, f'{pq(A)}^{{2}} - {pq(B)}^{{2}} = {dfr(h)}' if 'sqrt' in A or A[0] == '-' else f'{A}^{{2}} - {pq(B)}^{{2}} = {dfr(h)}', 1, -k if t == 'sin' else k)]
        meta = (t, k, c)
    elif kind == 'mix':
        t, a, e = (rng.choice(['sin', 'cos']), rng.randint(1, 6), rng.choice([1, -1]))
        c = rng.choice([0, 0, 1, 2, 3, -1, -2])
        dom = '0 < x < 2\\pi' if t == 'sin' else '-\\dfrac{\\pi}{4} < x < \\dfrac{5\\pi}{4}'
        o, od = {'sin': ('cos', 1), 'cos': ('sin', -1)}[t]
        f = add('y^{2}', f'{-2 * a * e}y\\{t} x', str(c))
        fx, fy = (f'{-2 * a * e * od}y\\{o} x', add('2y', f'{-2 * a * e}\\{t} x'))
        ny = co(a * e, f'\\{t} x')
        xs = [3, 6, 9] if t == 'sin' else [0, 3, 6]
        zs = 'x = \\dfrac{\\pi}{2},\\ \\pi,\\ \\dfrac{3\\pi}{2}' if t == 'sin' else 'x = 0,\\ \\dfrac{\\pi}{2},\\ \\pi'
        s1 = '偏導関数は' + dm(f'f_{{x}} = {fx},\\qquad f_{{y}} = {fy}') + f'$f_{{y}} = 0$ より $y = {ny}$ である．これを $f_{{x}} = 0$ に代入すると' + dm(f'{-2 * a * a * od}\\sin x\\cos x = 0') + f'なので，$\\sin x = 0$ または $\\cos x = 0$ である．与えられた範囲では ${zs}$ で，$y = {ny}$ に代入して $y$ の値を求める．'
        sec = (f'{2 * a * e}y\\{t} x', f'{-2 * a * e * od}\\{o} x', '2')
        P, pts, vals, zz = ([], [], [], [])
        for n in xs:
            y = int(a * e * tv(t, n)[0])
            P.append((n, y))
            pts.append(lr((ang(n) if n else '0', str(y))))
            vals.append(str(y * y - 2 * a * e * y * int(tv(t, n)[0]) + c))
            A, B = (int(2 * a * e * y * tv(t, n)[0]), int(-2 * a * e * od * tv(o, n)[0]))
            zz.append((str(A), f"{A} \\cdot 2 - {(f'({B})' if B < 0 else B)}^{{2}} = {2 * A - B * B}", 2 * A - B * B, A))
        meta = (t, a, e, c)
    else:
        t, p, m = (rng.choice(['sin', 'cos']), rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        e = rng.choice([1, -1])
        dom = '0 < x < 2\\pi'
        f = add(co(p, 'x'), f'{2 * p * e}\\{t} x', 'y^{2}', co(2 * m, 'y'))
        o, od = {'sin': ('cos', 1), 'cos': ('sin', -1)}[t]
        s = e * od
        xs = [n for n in range(1, 12) if tv(o, n) == (F(-s, 2), 0)]
        s1 = '偏導関数は' + dm(f"f_{{x}} = {add(str(p), f'{2 * p * s}' + chr(92) + o + ' x')},\\qquad f_{{y}} = {add('2y', str(2 * m))}") + f'$f_{{x}} = 0$ より $\\{o} x = {dfr(F(-s, 2))}$ なので，$0 < x < 2\\pi$ では $x = {ang(xs[0])},\\ {ang(xs[1])}$ である．$f_{{y}} = 0$ より $y = {-m}$ である．'
        sd = -e
        sec = (f'{2 * p * sd}\\{t} x', '0', '2')
        P, pts, vals, zz = ([], [], [], [])
        for n in xs:
            q = tv(t, n)[1]
            P.append((n, -m))
            pts.append(lr((ang(n), str(-m))))
            nm = F(p * n, 6)
            pi = ('-' if nm < 0 else '') + ang(abs(p) * n)
            vals.append(add(pi, r3(2 * p * e * q), str(-m * m)))
            A = 2 * p * sd * q
            At = r3(A)
            zz.append((At, f"{(f'({At})' if A < 0 else At)} \\cdot 2 - 0^{{2}} = {r3(2 * A)}", A, A))
        meta = (t, p, m, e)
    st = f'関数' + dm(f'f(x,\\ y) = {f}\\qquad {lr((dom,))}') + f'について，次の問いに答えよ．' + BR + '(1) $f_{x} = f_{y} = 0$ となる点 $(x,\\ y)$ をすべて求めよ．' + BR + '(2) $f_{xx}$，$f_{xy}$，$f_{yy}$ を求めよ．' + BR + '(3) $f(x,\\ y)$ の極値を求めよ．'
    js, ext = ext_sol(pts, vals, zz)
    sol = ['(1) ' + s1 + 'よって，求める点は' + dm(',\\ '.join(pts)), '(2) $f_{x}$，$f_{y}$ をもう1回偏微分して' + dm(f'f_{{xx}} = {sec[0]},\\qquad f_{{xy}} = {sec[1]},\\qquad f_{{yy}} = {sec[2]}'), f'(3) ${H}$ とおき，(1) の点で $H$ と $f_{{xx}}$ の符号を調べる．', *js]
    i = next((j for j, z in enumerate(zz) if z[2] > 0))
    sw = ext.replace('極大', '極＃').replace('極小', '極大').replace('極＃', '極小')
    bad = [(sw, '$f_{xx} > 0$ のときは極小，$f_{xx} < 0$ のときは極大である．'), ('\\text{極値はない}', '$H > 0$ となる点がある．'), (',\\ '.join((f'{p}\\ \\text{{で極大値}}\\ {v}' for p, v in zip(pts, vals))) if ext.count('極大') != len(pts) else f'{pts[i]}\\ \\text{{で極大値}}\\ 0', '点ごとに，$H$ と $f_{xx}$ の符号を調べよう．'), (f'{pts[i]}\\ \\text{{で極小値}}\\ {vals[i]} + 1', '代入の計算を確かめよう．')]
    return mk_('三角関数をふくむ2変数関数の極値', st, [',\\ '.join(pts), f'f_{{xx}} = {sec[0]},\\ f_{{xy}} = {sec[1]},\\ f_{{yy}} = {sec[2]}', ext], bad, ['(1) $f_{x} = 0$，$f_{y} = 0$ を連立させる．$x$，$y$ の範囲に注意する．', '(2) 一方の文字を定数とみて微分する．', f'(3) ${H}$ の符号を調べる．$H < 0$ なら極値をとらない．$H > 0$ なら，$f_{{xx}}$ の符号で極大か極小かを決める．'], sol, rng, {'kind': kind, 'v': meta, 'P': P})

def pi_(c):
    c = F(c)
    n = '' if abs(c.numerator) == 1 else str(abs(c.numerator))
    return ('-' if c < 0 else '') + (f'{n}\\pi' if c.denominator == 1 else f'\\dfrac{{{n}\\pi}}{{{c.denominator}}}')

def g_improp(rng):
    kind = rng.choice(['sep', 'polar', 'gauss', 'log'])
    LIM = '\\lim_{R \\to \\infty}'
    if kind == 'sep':
        a, b, k = (rng.randint(1, 5), rng.randint(1, 5), rng.choice([1, 1, 2, 3, 4]))
        if a == b and rng.random() < 0.5:
            raise Retry
        ex = f"-({add(co(a, 'x^{2}'), co(b, 'y^{2}'))})" if a != b or a == 1 else f'-{a}(x^{{2}} + y^{{2}})'
        g = co(k, f'xye^{{{ex}}}')
        E = lambda c, v='R': f"e^{{-{co(c, v + '^{2}')}}}"
        J = lambda c: f'{dfr(F(1, 2 * c))}\\left(1 - {E(c)}\\right)'
        v = F(k, 4 * a * b)
        st = '$R > 0$ とし，領域 $D_{R}$ を' + dm('D_{R} = \\left\\{(x,\\ y)\\ \\middle|\\ 0 \\leqq x \\leqq R,\\ 0 \\leqq y \\leqq R\\right\\}') + 'とする．次の問いに答えよ．' + BR + f"(1) 定積分 $\\displaystyle \\int_{{0}}^{{R}} xe^{{-{co(a, 'x^{2}')}}}\\,dx$ を求めよ．" + BR + f'(2) 2重積分 $\\displaystyle I(R) = \\iint_{{D_{{R}}}} {g}\\,dx\\,dy$ を求めよ．' + BR + '(3) 極限値 $\\displaystyle \\lim_{R \\to \\infty} I(R)$ を求めよ．'
        A1, A2 = (J(a), f'{dfr(v)}\\left(1 - {E(a)}\\right)' + (f'\\left(1 - {E(b)}\\right)' if a != b else ''))
        if a == b:
            A2 += '^{2}'
        sol = [f"(1) $\\left({E(a, 'x')}\\right)' = -{2 * a}x{E(a, 'x')}$ なので" + dm(f"\\int_{{0}}^{{R}} x{E(a, 'x')}\\,dx = \\left[ -{dfr(F(1, 2 * a))}{E(a, 'x')} \\right]_{{0}}^{{R}} = {A1}"), f"(2) ${g} = {co(k, '')}\\left(x{E(a, 'x')}\\right)\\left(y{E(b, 'y')}\\right)$ と，$x$ だけの式と $y$ だけの式の積に分けられ，範囲は長方形なので，それぞれの積分の積になる．" + dm(f"I(R) = {co(k, '')}\\int_{{0}}^{{R}} x{E(a, 'x')}\\,dx \\cdot \\int_{{0}}^{{R}} y{E(b, 'y')}\\,dy") + f'$y$ の積分は，(1) と同じように ${J(b)}$ なので' + dm(f"I(R) = {(f'{k} {chr(92)}cdot ' if k > 1 else '')}{J(a)} \\cdot {J(b)} = {A2}"), f'(3) $R \\to \\infty$ のとき ${E(a)} \\to 0$' + (f'，${E(b)} \\to 0$' if a != b else '') + ' なので' + dm(f'{LIM} I(R) = {dfr(v)}')]
        bad = [(dfr(x), t) for x, t in ((F(k, a * b), '$xe^{-ax^{2}}$ の積分で出てくる $\\dfrac{1}{2a}$ を確かめよう．'), (F(k, 2 * a * b), '$\\dfrac{1}{2a}$ と $\\dfrac{1}{2b}$ の両方をかける．'), (F(k, 4 * (a + b)), '2つの積分は，たすのではなくかける．'), (v * 2, '係数を確かめよう．'), (F(0), '$e^{-R^{2}} \\to 0$ となっても，$1$ は残る．')) if x != v]
        hints = ['(1) $x^{2}$ を微分すると $2x$ になることを使う．', '(2) $x$ だけの式と $y$ だけの式の積に分ける．', '(3) $R \\to \\infty$ のとき，$e^{-R^{2}} \\to 0$ である．']
        ans, meta = ([A1, A2, dfr(v)], (a, b, k))
    elif kind == 'polar':
        a, n, k = (rng.choice([1, 1, 2, 3, 4, 5]), rng.choice([2, 2, 3, F(3, 2)]), rng.randint(1, 6))
        if n == F(3, 2) and a not in (1, 4):
            raise Retry
        nt = '\\frac{3}{2}' if n == F(3, 2) else str(n)
        B = lambda v: f'({a} + {v})'
        q = F(k, 1) / (n - 1)
        c0 = q * (F(1, 1) / F(a) ** int(n - 1) if n != F(3, 2) else F(1, {1: 1, 4: 2}[a]))
        dn = f'\\sqrt{{{a} + R^{{2}}}}' if n == F(3, 2) else f'{a} + R^{{2}}' if n == 2 else f"{B('R^{2}')}^{{2}}"
        fr = lambda c, d: f"\\dfrac{{{('' if c.numerator == 1 else c.numerator)}{chr(92)}pi}}{{{(d if c.denominator == 1 else str(c.denominator) + (f'({d})' if '+' in d and d[0] not in '(' + chr(92) else d))}}}"
        A1 = f'{pi_(c0)} - {fr(q, dn)}'
        inner = f"\\dfrac{{{co(k, 'r')}}}{{{B('r^{2}')}^{{{nt}}}}}"
        W = 'D_{R} = \\left\\{(x,\\ y)\\ \\middle|\\ x^{2} + y^{2} \\leqq R^{2}\\right\\}'
        ic = F(k) / (2 * (n - 1))
        base = f'\\sqrt{{{a} + r^{{2}}}}' if n == F(3, 2) else f'{a} + r^{{2}}' if n == 2 and ic.denominator == 1 else B('r^{2}') + ('^{2}' if n == 3 else '')
        ip = f"-\\dfrac{{{ic.numerator}}}{{{('' if ic.denominator == 1 else ic.denominator)}{base}}}"
        A3 = f"\\text{{有限の値にならない}}\\ (J(R) = {co(k, chr(92) + 'pi')}\\log \\dfrac{{{a} + R^{{2}}}}{{{a}}} \\to \\infty)" if a > 1 else f"\\text{{有限の値にならない}}\\ (J(R) = {co(k, chr(92) + 'pi')}\\log (1 + R^{{2}}) \\to \\infty)"
        st = '$R > 0$ とし，領域 $D_{R}$ を' + dm(W) + 'とする．次の問いに答えよ．' + BR + f'(1) 2重積分 $\\displaystyle I(R) = \\iint_{{D_{{R}}}} \\dfrac{{{k}}}{{({a} + x^{{2}} + y^{{2}})^{{{nt}}}}}\\,dx\\,dy$ を求めよ．' + BR + '(2) 極限値 $\\displaystyle \\lim_{R \\to \\infty} I(R)$ を求めよ．' + BR + f'(3) $\\displaystyle J(R) = \\iint_{{D_{{R}}}} \\dfrac{{{k}}}{{{a} + x^{{2}} + y^{{2}}}}\\,dx\\,dy$ とする．$R \\to \\infty$ のとき，$J(R)$ は有限の値に近づくかどうかを調べよ．'
        sol = ['(1) 極座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$ を使うと，$D_{R}$ は $0 \\leqq r \\leqq R$，$0 \\leqq \\theta \\leqq 2\\pi$ で，$dx\\,dy = r\\,dr\\,d\\theta$ なので' + dm(f'I(R) = \\int_{{0}}^{{2\\pi}} d\\theta \\int_{{0}}^{{R}} {inner}\\,dr = 2\\pi\\left[ {ip} \\right]_{{0}}^{{R}} = {A1}'), '(2) $R \\to \\infty$ のとき，$R$ をふくむ項は $0$ に近づくので' + dm(f'{LIM} I(R) = {pi_(c0)}'), '(3) (1) と同じように極座標を使うと' + dm(f"J(R) = 2\\pi\\int_{{0}}^{{R}} \\dfrac{{{co(k, 'r')}}}{{{a} + r^{{2}}}}\\,dr = 2\\pi\\left[ {trm(F(k, 2), f'{chr(92)}log ({a} + r^{{2}})')} \\right]_{{0}}^{{R}} = {co(k, chr(92) + 'pi')}\\left\\{{\\log ({a} + R^{{2}}) - \\log {a}\\right\\}}" if a > 1 else f"J(R) = 2\\pi\\int_{{0}}^{{R}} \\dfrac{{{co(k, 'r')}}}{{1 + r^{{2}}}}\\,dr = 2\\pi\\left[ {trm(F(k, 2), chr(92) + 'log (1 + r^{2})')} \\right]_{{0}}^{{R}} = {co(k, chr(92) + 'pi')}\\log (1 + R^{{2}})") + '$R \\to \\infty$ のとき $\\log$ の値は限りなく大きくなるので，$J(R)$ は有限の値に近づかない．']
        bad = [(f"{co(k, chr(92) + 'pi')}\\ \\text{{に近づく}}", '$\\log (1 + R^{2})$ は，$R \\to \\infty$ で限りなく大きくなる．'), ('0\\ \\text{に近づく}', '関数の値が $0$ に近づいても，積分の値が $0$ に近づくとは限らない．'), (pi_(c0) + '\\ \\text{に近づく}', '(1) とは，分母の指数がちがう．')]
        hints = ['(1) 極座標を使う．$dx\\,dy = r\\,dr\\,d\\theta$ の $r$ を忘れない．', '(2) $R$ をふくむ項の極限を考える．', '(3) $\\log$ をふくむ式になる．']
        ans, meta = ([A1, pi_(c0), A3], (a, str(n), k))
    elif kind == 'gauss':
        a, k = (rng.randint(1, 9), rng.choice([1, 1, 2, 3, 4]))
        E = lambda s: f"e^{{-{(co(a, s) if a == 1 or '+' not in s else f'{a}({s})')}}}" if a > 1 or '+' not in s else f'e^{{-({s})}}'
        D = '\\left\\{(x,\\ y)\\ \\middle|\\ x \\geqq 0,\\ y \\geqq 0,\\ x^{2} + y^{2} \\leqq R^{2}\\right\\}'
        v = F(k, 4 * a)
        half = '\\sqrt{\\pi}' if a == 1 else '\\sqrt{\\dfrac{\\pi}{' + str(a) + '}}' if a not in (4, 9) else '\\sqrt{\\pi}'
        den = {4: 4, 9: 6}.get(a, 2)
        A3 = f'\\dfrac{{\\sqrt{{\\pi}}}}{{{den}}}' if a in (1, 4, 9) else f'\\dfrac{{1}}{{2}}{half}'
        st = '$R > 0$ とし，領域 $D_{R}$ を' + dm('D_{R} = ' + D) + 'とする．次の問いに答えよ．' + BR + f"(1) 2重積分 $\\displaystyle I(R) = \\iint_{{D_{{R}}}} {co(k, E('x^{2} + y^{2}'))}\\,dx\\,dy$ を求めよ．" + BR + '(2) 極限値 $\\displaystyle \\lim_{R \\to \\infty} I(R)$ を求めよ．' + BR + f"(3) $\\displaystyle S = \\int_{{0}}^{{\\infty}} {E('x^{2}')}\\,dx$ とおく．$x \\geqq 0$，$y \\geqq 0$ の範囲全体での2重積分について" + dm(f"\\int_{{0}}^{{\\infty}}\\left\\{{\\int_{{0}}^{{\\infty}} {co(k, E('x^{2} + y^{2}'))}\\,dx\\right\\}}dy = \\lim_{{R \\to \\infty}} I(R)") + 'が成り立つことを用いて，$S$ の値を求めよ．'
        A1 = f"{pi_(v)}\\left(1 - {E('R^{2}')}\\right)"
        sol = ['(1) 極座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$ を使うと，$D_{R}$ は $0 \\leqq r \\leqq R$，$0 \\leqq \\theta \\leqq \\dfrac{\\pi}{2}$ で，$dx\\,dy = r\\,dr\\,d\\theta$ なので' + dm(f"I(R) = \\int_{{0}}^{{\\frac{{\\pi}}{{2}}}} d\\theta \\int_{{0}}^{{R}} {co(k, 'r' + E('r^{2}'))}\\,dr = \\dfrac{{\\pi}}{{2}}\\left[ -{trm(F(k, 2 * a), E('r^{2}'))} \\right]_{{0}}^{{R}} = {A1}"), f"(2) $R \\to \\infty$ のとき ${E('R^{2}')} \\to 0$ なので" + dm(f'{LIM} I(R) = {pi_(v)}'), f"(3) ${E('x^{2} + y^{2}')} = {E('x^{2}')} \\cdot {E('y^{2}')}$ なので，左辺は" + dm(f"{co(k, '')}\\int_{{0}}^{{\\infty}} {E('x^{2}')}\\,dx \\cdot \\int_{{0}}^{{\\infty}} {E('y^{2}')}\\,dy = {co(k, 'S^{2}')}") + 'となる．(2) より' + dm(f"{co(k, 'S^{2}')} = {pi_(v)}\\quad \\text{{より}}\\quad S^{{2}} = {pi_(F(1, 4 * a))}") + f"${E('x^{2}')} > 0$ なので $S > 0$ である．よって" + dm(f'S = {A3}')]
        bad = [(pi_(F(1, 4 * a)), '$S^{2}$ の値になっていないか．'), (f'\\pm {A3}', '正の関数の積分は，正になる．'), ('\\sqrt{\\pi}' if a not in (1, 4, 9) else '\\pi', '平方根の計算を確かめよう．'), ('\\dfrac{\\pi}{2}', '(2) の値の平方根をとる．')]
        hints = ['(1) 極座標を使う．$\\theta$ の範囲は $0 \\leqq \\theta \\leqq \\dfrac{\\pi}{2}$ である．', '(2) $R \\to \\infty$ のとき，$e^{-R^{2}} \\to 0$ である．', '(3) $x$ だけの式と $y$ だけの式の積に分けると，左辺は $S^{2}$ を使って表せる．']
        ans, meta = ([A1, pi_(v), A3], (a, k))
    else:
        a, k, h = (rng.choice([1, 1, 2, 3]), rng.choice([1, 1, 2, 3, 4, 5]), rng.choice([2, 4]))
        q = h == 4
        ang_, tot = ('\\dfrac{\\pi}{2}', F(1, 2)) if q else ('2\\pi', F(2))
        Dx = 'x \\geqq 0,\\ y \\geqq 0,\\ ' if q else ''
        f = co(k, '\\log (x^{2} + y^{2})')
        kk = tot * k
        eps = '\\varepsilon'
        br = lambda v: f'{v}^{{2}}\\log {v} - \\dfrac{{1}}{{2}}{v}^{{2}}'
        up = '-' + dfr(F(1, 2)) if a == 1 else f'{a * a}\\log {a} - {dfr(F(a * a, 2))}'
        lead = pi_(kk)
        val = pi_(-kk / 2) if a == 1 else f'{lead}\\left({up}\\right)'
        A2 = f'{lead}\\left({up} - {eps}^{{2}}\\log {eps} + \\dfrac{{1}}{{2}}{eps}^{{2}}\\right)'
        st = f'$0 < {eps} < 1$ とし，領域 $D_{{{eps}}}$ を' + dm(f'D_{{{eps}}} = \\left\\{{(x,\\ y)\\ \\middle|\\ {Dx}{eps}^{{2}} \\leqq x^{{2}} + y^{{2}} \\leqq {a * a}\\right\\}}') + 'とする．次の問いに答えよ．' + BR + f'(1) 極限値 $\\displaystyle \\lim_{{{eps} \\to +0}} {eps}^{{2}}\\log {eps}$ を求めよ．' + BR + f'(2) 2重積分 $\\displaystyle I({eps}) = \\iint_{{D_{{{eps}}}}} {f}\\,dx\\,dy$ を求めよ．' + BR + f'(3) 極限値 $\\displaystyle \\lim_{{{eps} \\to +0}} I({eps})$ を求めよ．'
        sol = [f'(1) 分数の形に直すと，分母と分子の絶対値がともに限りなく大きくなるので，ロピタルの定理より' + dm(f'\\lim_{{{eps} \\to +0}} \\dfrac{{\\log {eps}}}{{{eps}^{{-2}}}} = \\lim_{{{eps} \\to +0}} \\dfrac{{{eps}^{{-1}}}}{{-2{eps}^{{-3}}}} = \\lim_{{{eps} \\to +0}} \\left(-\\dfrac{{{eps}^{{2}}}}{{2}}\\right) = 0'), f'(2) 極座標 $x = r\\cos\\theta$，$y = r\\sin\\theta$ を使うと，$D_{{{eps}}}$ は ${eps} \\leqq r \\leqq {a}$，$0 \\leqq \\theta \\leqq {ang_}$ で，$\\log (x^{{2}} + y^{{2}}) = \\log r^{{2}} = 2\\log r$，$dx\\,dy = r\\,dr\\,d\\theta$ なので' + dm(f"I({eps}) = \\int_{{0}}^{{{ang_.replace('dfrac', 'frac')}}} d\\theta \\int_{{{eps}}}^{{{a}}} {2 * k}r\\log r\\,dr") + '部分積分を使うと' + dm(f"\\int_{{{eps}}}^{{{a}}} 2r\\log r\\,dr = \\left[ r^{{2}}\\log r \\right]_{{{eps}}}^{{{a}}} - \\int_{{{eps}}}^{{{a}}} r\\,dr = \\left[ {br('r')} \\right]_{{{eps}}}^{{{a}}}") + 'よって' + dm(f'I({eps}) = {A2}'), f'(3) (1) より ${eps}^{{2}}\\log {eps} \\to 0$ で，${eps}^{{2}} \\to 0$ なので' + dm(f'\\lim_{{{eps} \\to +0}} I({eps}) = {val}' if a > 1 else f'\\lim_{{{eps} \\to +0}} I({eps}) = {lead} \\cdot \\left(-\\dfrac{{1}}{{2}}\\right) = {val}')]
        bad = [(f'{lead}\\left({a * a}\\log {a}\\right)' if a > 1 else lead, '$-\\dfrac{1}{2}r^{2}$ の項を忘れていないか．'), ('-\\infty', '$\\varepsilon^{2}\\log \\varepsilon \\to 0$ である．'), ('0', '上の端の値も代入しよう．')]
        hints = ['(1) $\\dfrac{\\log \\varepsilon}{\\varepsilon^{-2}}$ と分数の形に直して，ロピタルの定理を使う．', '(2) 極座標を使う．$\\log r^{2} = 2\\log r$ である．', '(3) (1) の結果を使う．']
        ans, meta = (['0', A2, val], (a, k, q))
    return mk_('範囲を広げた極限で求める2重積分', st, ans, bad, hints, sol, rng, {'kind': kind, 'v': meta})

def poly(p, v='s'):
    n = len(p) - 1
    return add(*[trm(c, '' if n - i == 0 else v if n - i == 1 else f'{v}^{{{n - i}}}') for i, c in enumerate(p) if c])

def pmul(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out

pval = lambda p, x: sum((c * x ** (len(p) - 1 - i) for i, c in enumerate(p)))

sm = lambda r: 's' if r == 0 else f"s {('-' if r > 0 else '+')} {abs(r)}"

ex_ = lambda r: '' if r == 0 else f"e^{{{co(r, 't')}}}"

def qf(N, D):
    return f'-\\dfrac{{{poly([-c for c in N])}}}{{{D}}}' if all((c <= 0 for c in N)) else f'\\dfrac{{{poly(N)}}}{{{D}}}'

def g_lapsys(rng):
    kind = rng.choice(['hom', 'hom', 'const', 'const', 'exp', 'osc', 'osc'])
    return often(lambda r: _lapsys(r, kind), 20000)(rng)

def _lapsys(rng, kind):
    a, b, c, d = (rng.randint(-5, 5) for _ in range(4))
    x0, y0 = (rng.randint(-3, 3), rng.randint(-3, 3))
    if not b or not c or (x0, y0) == (0, 0):
        raise Retry
    tr, dt = (a + d, a * d - b * c)
    h = tr * tr - 4 * dt
    fx = fy = 0
    k = 0
    if kind == 'osc':
        w = next((i for i in (1, 2, 3) if h == -4 * i * i), 0)
        if not w or tr % 2:
            raise Retry
    else:
        r = next((i for i in range(1, 8) if h == i * i), 0)
        if not r or dt == 0:
            raise Retry
        l1, l2 = ((tr - r) // 2, (tr + r) // 2)
        if max(abs(l1), abs(l2)) > 4:
            raise Retry
        if kind != 'hom':
            fx, fy = (rng.randint(-6, 6), rng.randint(-6, 6))
            k = 0 if kind == 'const' else rng.choice([-2, -1, 1, 2, 3])
            if (fx, fy) == (0, 0) or k in (l1, l2):
                raise Retry
    u = ex_(k)
    fo = lambda q: '' if not q else trm(q, u)
    eq = lambda n, p, q, f: f"\\dfrac{{d{n}}}{{dt}} &= {add(trm(p, 'x'), trm(q, 'y'), fo(f))}"
    Fs = lambda q: '' if not q else ('-' if q < 0 else '') + f'\\dfrac{{{abs(q)}}}{{{sm(k)}}}'
    e1 = add(f'({sm(a)})X' if a else 'sX', trm(-b, 'Y'))
    e2 = add(trm(-c, 'X'), f'({sm(d)})Y' if d else 'sY')
    R1, R2 = (add(str(x0), Fs(fx)), add(str(y0), Fs(fy)))
    if kind in ('hom', 'osc'):
        P, Q = ([F(x0)], [F(y0)])
    else:
        P, Q = ([F(x0), F(fx - k * x0)], [F(y0), F(fy - k * y0)])
    pa = lambda p, q: [x + y for x, y in zip([F(0)] * (max(len(p), len(q)) - len(p)) + p, [F(0)] * (max(len(p), len(q)) - len(q)) + q)]
    NX, NY = (pa(pmul([F(1), F(-d)], P), [b * z for z in Q]), pa([c * z for z in P], pmul([F(1), F(-a)], Q)))
    strip = lambda p: p[next((i for i, z in enumerate(p) if z), len(p) - 1):]
    NX, NY = (strip(NX), strip(NY))
    if not any(NX) or not any(NY):
        raise Retry
    if kind == 'osc':
        p = tr // 2
        D = f'({sm(p)})^{{2}} + {w * w}' if p else f's^{{2}} + {w * w}'
        co_ = []
        for N in (NX, NY):
            m, n = N if len(N) == 2 else [F(0), N[0]]
            A, B = (m, (n + m * p) / w)
            if B.denominator != 1:
                raise Retry
            co_.append((int(A), int(B)))
        C_, S_ = ('\\cos t', '\\sin t') if w == 1 else (f'\\cos {w}t', f'\\sin {w}t')

        def inv(A, B):
            t = add(trm(A, C_), trm(B, S_))
            return t if not p else ex_(p) + f'\\left({t}\\right)' if A and B else trm(A or B, ex_(p) + (C_ if A else S_))

        def pf(A, B):
            return add(*[trm(q, f'\\dfrac{{{n}}}{{{D}}}') for q, n in ((A, sm(p)), (B, str(w))) if q])
        xs, ys = (inv(*z) for z in co_)
        px, py = (pf(*z) for z in co_)
        TX, TY = (qf(N, D) for N in (NX, NY))
        dl = f'({sm(a)})^{{2}}' if a and a == d else f'({sm(a)})({sm(d)})' if a and d else f's({sm(a or d)})' if a or d else 's^{2}'
        det = poly([1, -tr, dt]) + (f' = {D}' if p else '')
        roots = (p, w)
    else:
        rs = [l1, l2] + ([k] if kind != 'hom' else [])
        D = ''.join(('s' if q == 0 else f'({sm(q)})' for q in sorted(rs, key=lambda q: (q != 0, abs(q), q))))
        res = []
        for N in (NX, NY):
            Z = []
            for q in rs:
                m = F(1)
                for o in rs:
                    if o != q:
                        m *= q - o
                Z.append(pval(N, F(q)) / m)
            res.append(Z)
        if any((z == 0 or z.denominator != 1 or abs(z) > 9 for Z in res for z in Z)):
            raise Retry
        inv = lambda Z: add(*[trm(z, ex_(q)) for z, q in zip(Z, rs)])
        pf = lambda Z: add(*[('-' if z < 0 else '') + f'\\dfrac{{{abs(z)}}}{{{sm(q)}}}' for z, q in zip(Z, rs)])
        xs, ys = map(inv, res)
        px, py = map(pf, res)
        TX, TY = (qf(N, D) for N in (NX, NY))
        dl = f'({sm(a)})^{{2}}' if a and a == d else f'({sm(a)})({sm(d)})' if a and d else f's({sm(a or d)})' if a or d else 's^{2}'
        det = poly([1, -tr, dt]) + f' = ({sm(l1)})({sm(l2)})'
        roots = tuple(rs)
    st = '$x = x(t)$，$y = y(t)$ についての連立微分方程式' + dm(f"\\left\\{{\\begin{{aligned}} {eq('x', a, b, fx)} \\\\[4pt] {eq('y', c, d, fy)} \\end{{aligned}}\\right.\\qquad x(0) = {x0},\\ y(0) = {y0}") + 'を，ラプラス変換を用いて解く．$x(t)$，$y(t)$ のラプラス変換を，それぞれ $X(s)$，$Y(s)$ とする．次の問いに答えよ．' + BR + '(1) 2つの微分方程式の両辺をラプラス変換して，$X(s)$，$Y(s)$ についての連立1次方程式をつくれ．' + BR + '(2) $X(s)$，$Y(s)$ を求めよ．' + BR + '(3) $x(t)$，$y(t)$ を求めよ．'
    sysm = lambda l1_, r1, l2_, r2: f'\\left\\{{\\begin{{aligned}} {l1_} &= {r1} \\\\[4pt] {l2_} &= {r2} \\end{{aligned}}\\right.'
    tl = f"また，$\\mathcal{{L}}[{('1' if not k else ex_(k))}] = \\dfrac{{1}}{{{sm(k)}}}$ である．" if kind in ('const', 'exp') else ''
    lap = lambda n, z: add(f's{n}', str(-z))
    rh = lambda p_, q_, f_: add(trm(p_, 'X'), trm(q_, 'Y'), Fs(f_))
    sol = ["(1) $\\mathcal{L}[x'(t)] = sX(s) - x(0)$，$\\mathcal{L}[y'(t)] = sY(s) - y(0)$ なので" + dm(sysm(lap('X', x0), rh(a, b, fx), lap('Y', y0), rh(c, d, fy))) + tl + '$X$，$Y$ の項を左辺に集めて' + dm(sysm(e1, R1, e2, R2)), '(2) クラメルの公式を使う．係数の行列式は' + dm('\\Delta = ' + ' = '.join(dict.fromkeys([f"{dl} {('-' if b * c > 0 else '+')} {abs(b * c)}", *det.split(' = ')]))) + 'なので' + dm(f'X(s) = \\dfrac{{1}}{{\\Delta}}\\begin{{vmatrix}} {R1} & {-b} \\\\ {R2} & {sm(d)} \\end{{vmatrix}} = {TX}') + dm(f'Y(s) = \\dfrac{{1}}{{\\Delta}}\\begin{{vmatrix}} {sm(a)} & {R1} \\\\ {-c} & {R2} \\end{{vmatrix}} = {TY}'), ('(3) 逆変換の公式が使える形に直すと' if kind == 'osc' else '(3) 部分分数に分解すると') + dm(f'X(s) = {px}') + dm(f'Y(s) = {py}') + 'である．逆変換して' + dm(f'x(t) = {xs},\\qquad y(t) = {ys}')]
    full = lambda p_, q_: f'x = {p_},\\ y = {q_}'
    good = full(xs, ys)
    if kind == 'osc':
        w1 = full(inv(co_[0][0], -co_[0][1]), inv(co_[1][0], -co_[1][1]))
        w2 = full(inv(co_[0][1], co_[0][0]), inv(co_[1][1], co_[1][0]))
        w3 = full(ys, xs)
    else:
        flip = lambda Z: add(*[trm(z, ex_(-q)) for z, q in zip(Z, rs)])
        sh = lambda Z: add(*[trm(z, ex_(q)) for z, q in zip(Z[1:] + Z[:1], rs)])
        w1, w2, w3 = (full(flip(res[0]), flip(res[1])), full(sh(res[0]), sh(res[1])), full(ys, xs))
    bad = [(w1, '逆変換の公式で，符号を確かめよう．'), (w2, '部分分数の係数と，分母の組み合わせを確かめよう．'), (w3, '$x$ と $y$ をとりちがえていないか．'), (full(xs, '-(' + ys + ')'), '初期条件 $y(0)$ を確かめよう．')]
    bad = [z for z in bad if z[0] != good]
    return mk_('ラプラス変換で解く連立微分方程式', st, [sysm(e1, R1, e2, R2), f'X(s) = {TX},\\ Y(s) = {TY}', good], bad, ["(1) $\\mathcal{L}[x'(t)] = sX(s) - x(0)$ を使う．", '(2) クラメルの公式か，加減法で解く．', '(3) $X(s)$ と $Y(s)$ を，' + ('$\\cos$ と $\\sin$ の変換の形に直す．' if kind == 'osc' else '部分分数に分解する．')], sol, rng, {'kind': kind, 'v': (a, b, c, d, fx, fy, k), 'x0': (x0, y0), 'roots': roots})

PD = [PT('cu_trigext', '三角関数をふくむ2変数関数の極値', often(g_trigext, 60), '偏微分・重積分'), PT('cu_improp', '範囲を広げた極限で求める2重積分(広義積分)', often(g_improp, 60), '偏微分・重積分')]

LP = [PT('cu_lapsys', 'ラプラス変換で解く連立微分方程式', g_lapsys, 'ラプラス変換')]
