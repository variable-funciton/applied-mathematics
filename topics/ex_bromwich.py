"""② ラプラス変換 発展:ブロムウィッチ積分・留数による逆変換の演習

複素数 G や TeX の道具は topics/ex_complex.py と共通。選択肢には値を持たせ, 値の等しい選択肢が並ばないようにする。
"""
import math
from fractions import Fraction as F

from topics.ex_complex import G, add, cr, cx, distinct, ex, frac, lin, lp, par, peval, poly, res_poly
from topics.ex_core import ExamItem, Part, Problem, ProblemType, Retry, render, tex_fr

T = [.3, .8, 1.4]
BRI = r"$f(t)=\dfrac{1}{2\pi i}\displaystyle\int_{c-i\infty}^{c+i\infty}F(s)e^{st}\,ds"
HYP = r"ただし, $\sinh x=\dfrac{e^x-e^{-x}}{2}$, $\cosh x=\dfrac{e^x+e^{-x}}{2}$, $\tanh x=\dfrac{\sinh x}{\cosh x}$ とする。"
RES = r"$F(s)$ が有理関数で, 分母の次数が分子の次数より大きいとき, $f(t)=\displaystyle\sum_k\mathrm{Res}\left(F(s)e^{st},s_k\right)$($s_k$ は $F(s)$ のすべての極)。"


def et(a, c, t1=0):
    """(c + t1 t) e^{at}"""
    e = ex(a, "t")
    if t1 == 0:
        return cr(c, e) if e else tex_fr(c)
    if c == 0:
        return cr(t1, "t" + e)
    return par(add(cr(c), cr(t1, "t"))) + e if e else add(cr(c), cr(t1, "t"))


def quad2(a, b):
    """(s−a)^2+b^2 の形"""
    return f"{lp(a, 's', 2)}+{b * b}"


def small(*xs, d=6):
    """分母が大きくなりすぎる問題は作り直す"""
    if max(F(x).denominator for x in xs) > d:
        raise Retry


# ------------------------------------------------------------
def g_where(rng):
    """c の選び方"""
    kind = rng.choice(["real", "conj", "mixed"])
    if kind == "real":
        a, b = sorted(rng.sample([-4, -3, -2, -1, 1, 2, 3], 2))
        den, ps, m = "".join([lp(a, "s"), lp(b, "s")]), [cx(a), cx(b)], b
        reals = [a, b]
    elif kind == "conj":
        a, b = rng.choice([-3, -2, -1, 1, 2]), rng.choice([1, 2, 3, 4, 5])
        den, ps, m, reals = quad2(a, b), [cx(G(a, b)), cx(G(a, -b))], a, [a]
    else:
        a, b, r = rng.choice([-2, -1, 1, 2]), rng.choice([2, 3, 4]), rng.choice([-4, -3, 0, 3, 4])
        den, ps, m, reals = lp(r, "s") + f"({quad2(a, b)})", [cx(r), cx(G(a, b)), cx(G(a, -b))], max(a, r), [a, r]
    ok = m + rng.choice([1, 2])
    bad = [(m - 1, "縦線の右側に極が残る。"), (min(reals) - 1, "すべての極が縦線の右側にある。向きが逆。"), (m, "縦線が極を通ってしまう。"), (m - 2, "縦線の右側に極が残る。"), (m - 3, "縦線の右側に極が残る。")]
    cands = [(f"c={x}", x, w + rf"$c$ は, すべての極の実部より大きくとる($c>{m}$)。") for x, w in bad if x not in reals or x == m]
    cands.sort(key=lambda q: q[1] != m)
    return Problem("縦線の位置 c の選び方", "基本", rf"$F(s)=\dfrac{{1}}{{{den}}}$ の逆ラプラス変換を {BRI}\ (t>0)$ で求める。$c$ の値として正しいものはどれか。",
                   distinct((f"c={ok}", ok), cands), hints=["縦線は, すべての特異点より右側にとる。", "極の虚部は関係しない。実部を比べる。"],
                   solution=[rf"特異点は $s={(',' + chr(92) + ' ').join(ps)}$。実部の最大値は ${m}$。", rf"よって $c>{m}$ であればよく, この中では $c={ok}$。"], exam_answer=f"c>{m}",
                   exam_statement=rf"$F(s)=\dfrac{{1}}{{{den}}}$ の逆ラプラス変換を {BRI}\ (t>0)$ で求めるとき, 実数 $c$ はどのような範囲にとればよいか。", exam_solution=[rf"特異点は $s={(',' + chr(92) + ' ').join(ps)}$。実部の最大値は ${m}$。", rf"$c$ はすべての特異点より右側にとるので $c>{m}$。"],
                   meta=dict(m=m))


SHAPE = {"dec": r"\text{振動せずに }0\text{ に近づく}", "osc_dec": r"\text{振動しながら }0\text{ に近づく}", "osc": r"\text{一定の振幅で振動し続ける}",
         "osc_inc": r"\text{振動しながら発散する}", "const": r"\text{振動せずに }0\text{ でない一定の値に近づく}", "inc": r"\text{振動せずに発散する}"}
WHYS = {"dec": "振動しないで減衰するのは, 極がすべて負の実軸にあるとき。", "osc_dec": "減衰しながら振動するのは, 極の実部が負で虚部が $0$ でないとき。", "osc": "振幅が変わらないのは, 1位の極が虚軸の上にあるとき。",
        "osc_inc": "振動しながら発散するのは, 極の実部が正で虚部が $0$ でないとき。", "const": "一定の値が残るのは, 原点に1位の極があるとき。", "inc": "振動しないで発散するのは, 正の実軸に極があるとき。"}


def g_shape(rng):
    """極の位置から f(t) の形を読む"""
    k = rng.choice(list(SHAPE))
    a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, 3, 4])
    d = rng.choice([q for q in (1, 2, 3, 4) if q != a])
    if k == "dec":
        den, ps = f"(s+{a})(s+{d})", [-a, -d]
    elif k == "const":
        den, ps = f"s(s+{a})", [0, -a]
    elif k == "inc":
        den, ps = f"(s-{a})(s+{d})", [a, -d]
    else:
        s0 = {"osc_dec": -a, "osc": 0, "osc_inc": a}[k]
        den, ps = (quad2(s0, b) if s0 else f"s^2+{b * b}"), [G(s0, b), G(s0, -b)]
    near = {"dec": ["osc_dec", "const", "inc"], "osc_dec": ["dec", "osc", "osc_inc"], "osc": ["osc_dec", "const", "osc_inc"], "osc_inc": ["osc", "inc", "osc_dec"], "const": ["dec", "osc", "inc"], "inc": ["osc_inc", "const", "dec"]}[k]
    idx = list(SHAPE)
    ps_t = (',' + chr(92) + ' ').join(cx(p) for p in ps)
    why = {"dec": "極がすべて負の実数なので, 振動せずに減衰する。", "osc_dec": "実部が負なので減衰し, 虚部が $0$ でないので振動する。", "osc": "極が虚軸の上に(1位で)あるので, 振幅が変わらない。", "osc_inc": "実部が正なので発散し, 虚部が $0$ でないので振動する。",
           "const": "$s=0$ の留数が定数として残り, もう一方の項は減衰する。", "inc": rf"$s={a}$ の留数が $e^{{{cr(a, 't')}}}$ の項を作り, 発散する。"}[k]
    return Problem("極の位置と f(t) の形", "基本", rf"$F(s)=\dfrac{{1}}{{{den}}}$ の逆ラプラス変換 $f(t)$ は, $t\to\infty$ のときどうなるか。極の位置から判断せよ。",
                   distinct((SHAPE[k], idx.index(k)), [(SHAPE[q], idx.index(q), WHYS[q]) for q in near]),
                   hints=[r"極 $s=\sigma\pm i\omega$ は $e^{\sigma t}\cos\omega t$, $e^{\sigma t}\sin\omega t$ の形の項を作る。", "実部の符号が増減, 虚部が振動を決める。"],
                   solution=[rf"極は $s={ps_t}$(どれも1位)。", why], meta=dict(k=k))


def g_res(rng):
    p, q = rng.choice([0, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3, 4])
    q = abs(q) if p == 0 else q
    cs = [G(q), G(p)]
    if rng.random() < .65:
        a, b = rng.sample([-4, -3, -2, -1, 0, 1, 2], 2)
        A, B = (res_poly(cs, x, y, 1).re for x, y in ((a, b), (b, a)))
        if A == 0 or B == 0:
            raise Retry
        den = "".join(sorted([lp(a, "s"), lp(b, "s")], key=lambda s: s.startswith("(")))

        def f(c1, k1, c2, k2):
            return add(et(k1, c1), et(k2, c2)), [float(c1) * math.exp(k1 * t) + float(c2) * math.exp(k2 * t) for t in T]
        ok = f(A, a, B, b)
        cands = [(*f(A, -a, B, -b), r"極 $s=a$ に対応するのは $e^{at}$。指数の符号が逆。"), (*f(B, a, A, b), r"留数と極の対応が入れかわっている。"), (*f(A, a, -B, b), r"2つ目の留数の符号を確かめる。"),
                 (*f(-A, a, B, b), r"1つ目の留数の符号を確かめる。"), (*f(peval(cs, a).re, a, peval(cs, b).re, b), r"留数を求めるとき, 残りの因子の値で割るのを忘れている。")]
        s1 = [rf"極は $s={a}$, $s={b}$(どちらも1位)。",
              rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)={et(a, A)}$, $\mathrm{{Res}}\left(F(s)e^{{st}},{b}\right)={et(b, B)}$。", rf"留数の和をとって $f(t)={ok[0]}$。"]
    else:
        a = rng.choice([-3, -2, -1, 1, 2])
        t1 = F(p * a + q)
        if t1 == 0:
            raise Retry
        den = lp(a, "s", 2)

        def f(k, c, d):
            return et(k, F(c), F(d)), [(float(c) + float(d) * t) * math.exp(k * t) for t in T]
        ok = f(a, p, t1)
        cands = [(*f(-a, p, t1), r"極 $s=a$ に対応するのは $e^{at}$。指数の符号が逆。"), (*f(a, t1, 0), r"2位の極では, $e^{st}$ も含めて $s$ で微分するので, $t$ のつく項が現れる。"), (*f(a, p, q), rf"$t$ の係数は, 分子に $s={a}$ を代入した値。"),
                 (*f(a, p, -t1), r"$t$ のつく項の符号を確かめる。"), (*f(a, 0, t1), r"積の微分で, 分子を微分した項を忘れている。"), (*f(a, p, t1 / 2), r"$\dfrac{1}{(m-1)!}$ は $m=2$ のとき $1$。"), (*f(a, p + 1, t1), r"分子の微分を確かめる。")]
        N = poly(cs, "s")
        s1 = [rf"極は $s={a}$(2位)。$\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)=\displaystyle\lim_{{s\to {a}}}\frac{{d}}{{ds}}\left\{{{par(N) if p else cr(q, ' ').strip()}e^{{st}}\right\}}$。",
              rf"$=\displaystyle\lim_{{s\to {a}}}\left\{{{p}+{par(N)}t\right\}}e^{{st}}={ok[0]}$。" if p else rf"$=\displaystyle\lim_{{s\to {a}}}{cr(q, 't')}e^{{st}}={ok[0]}$。", rf"よって $f(t)={ok[0]}$。"]
    ft = frac(poly(cs, "s"), den)
    return Problem("留数による逆変換(実数の極)", "標準", rf"$F(s)={ft}$ の逆ラプラス変換 $f(t)\ (t>0)$ を, $F(s)e^{{st}}$ の留数の和として求めよ。", distinct(ok, cands),
                   hints=[RES], solution=s1, meta=dict(cs=cs))


def trig(p, q, a, b):
    """e^{at}(p cos bt + q sin bt) の (TeX, 値)"""
    e = ex(a, "t")
    c, s = rf"\cos {cr(b, 't')}", rf"\sin {cr(b, 't')}"
    ts = [x for x in (cr(p, c), cr(q, s)) if x != "0"]
    body = add(*ts)
    if e and len(ts) > 1:
        body = e + par(body)
    elif e and ts:
        co = p if p != 0 else q
        body = cr(co, e + (c if p != 0 else s))
    return body, [math.exp(a * t) * (float(p) * math.cos(b * t) + float(q) * math.sin(b * t)) for t in T]


def conj_data(rng):
    a, b = rng.choice([-3, -2, -1, 0, 1]), rng.choice([1, 2, 3, 4])
    p, q = rng.choice([0, 1, 1, 2, 3]), rng.choice([-2, -1, 0, 1, 2, 3, 4, 5])
    if p == 0:
        q = abs(q) or 1
    B = F(p * a + q, b)                       # f = e^{at}(p cos bt + B sin bt)
    small(B, d=4)
    den = quad2(a, b) if a else f"s^2+{b * b}"
    r = G(F(p), -B) / 2                       # s = a+bi での F の留数
    return a, b, p, q, B, den, r


def eab(a, b):
    """e^{(a+bi)t}"""
    return rf"e^{{{par(cx(G(a, b)))}t}}" if a else rf"e^{{{cr(b, 'it')}}}"


def rexp(r, a, b):
    """r·e^{(a+bi)t}"""
    e = eab(a, b)
    if r.im == 0:
        return cr(r.re, e)
    if r.re == 0:
        return cr(r.im, "i" + e)
    return par(cx(r)) + e


def g_conj(rng):
    a, b, p, q, B, den, r = conj_data(rng)
    N = poly([G(q), G(p)], "s")
    ok = trig(p, B, a, b)
    cands = [(*trig(p, -B, a, b), r"$2\,\mathrm{Re}$ をとるとき, $i\cdot i=-1$ の符号を確かめる。"), (*trig(F(p, 2), B / 2, a, b), r"共役な極の留数も加えるので, $2$ 倍になる。"),
             (*trig(p, B, -a, b), r"極 $s=a\pm bi$ に対応するのは $e^{at}$。指数の符号が逆。"), (*trig(p, B * b, a, b), rf"留数の分母 $2bi$ の $b={b}$ を忘れている。"),
             (*trig(p, q, a, b), r"分子には $s=a+bi$ を代入する。"), (*trig(B, p, a, b), r"$\cos$ と $\sin$ が逆。"), (*trig(2 * p, 2 * B, a, b), r"留数の分母 $2bi$ の $2$ を確かめる。")]
    A = cx(G(a, b))
    return Problem("留数による逆変換(共役な極)", "標準", rf"$F(s)={frac(N, den)}$ の逆ラプラス変換 $f(t)\ (t>0)$ を, $F(s)e^{{st}}$ の留数の和として求めよ。",
                   distinct(ok, cands), hints=[RES, r"$F(s)$ の係数が実数なら, 共役な極での留数は互いに共役。和は $2\,\mathrm{Re}(\text{片方の留数})$。"],
                   solution=conj_sol(a, b, p, q, r, N) + [rf"$f(t)=2\,\mathrm{{Re}}\left[{rexp(r, a, b)}\right]={ok[0]}$。"], meta=dict(a=a, b=b, p=p, q=q, A=A))


def conj_sol(a, b, p, q, r, N):
    A = cx(G(a, b))
    num = cx(peval([G(q), G(p)], G(a, b)))
    d2 = lin(a, "s")
    return [rf"極は $s={A},\ {cx(G(a, -b))}$(どちらも1位)。分母を微分すると $2{par(d2) if a else 's'}$ なので, $s={A}$ のとき ${cr(2 * b, 'i')}$。",
            rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{A}\right)=\dfrac{{{num}}}{{{cr(2 * b, 'i')}}}{eab(a, b)}={rexp(r, a, b)}$。"]


def g_between(rng):
    """縦線を2つの極の間にとったときの積分の値"""
    a, b = sorted(rng.sample([-4, -3, -2, -1, 1, 2, 3, 4], 2))
    if b - a < 2:
        raise Retry
    c = rng.choice([x for x in range(a + 1, b)])
    k = rng.choice([1, 2, 3, b - a])
    A, B = F(k, a - b), F(k, b - a)
    small(A)
    pos = rng.random() < .5

    def f(*ts):
        return add(*[et(x, y) for y, x in ts]), [sum(float(y) * math.exp(x * (t if pos else -t)) for y, x in ts) for t in T]
    if pos:
        ok = f((A, a))
        cands = [(*f((A, a), (B, b)), rf"$s={b}$ は縦線の右側にあるので, 左に閉じた閉曲線には入らない。"), (*f((B, b)), r"$t>0$ では, 縦線の左側の極を使う。"), (*f((-A, a)), r"留数の符号を確かめる(左に閉じると反時計回り)。"), ("0", [0, 0, 0], r"左側に極があるので, $0$ にはならない。")]
        side, sol = "左", [rf"$t>0$ では $|e^{{st}}|$ が左側で小さくなるので, 左の半円で閉じる(反時計回り)。内部の極は $s={a}$ だけ。",
                          rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)=\dfrac{{{k}}}{{{a - b}}}{et(a, 1)}$ より, 値は ${ok[0]}$(逆ラプラス変換の $f(t)$ とは一致しない)。"]
    else:
        ok = f((-B, b))
        cands = [(*f((B, b)), r"右に閉じると時計回りになるので, 留数の符号が変わる。"), ("0", [0, 0, 0], rf"$0$ になるのは, 縦線の右側に極がないとき。ここでは $s={b}$ がある。"), (*f((A, a)), r"$t<0$ では右に閉じるので, 縦線の右側の極を使う。"), (*f((A, a), (B, b)), rf"$s={a}$ は縦線の左側にあるので, 右に閉じた閉曲線には入らない。")]
        sol = [rf"$t<0$ では $|e^{{st}}|$ が右側で小さくなるので, 右の半円で閉じる(時計回り)。内部の極は $s={b}$ だけ。",
               rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{b}\right)=\dfrac{{{k}}}{{{b - a}}}{et(b, 1)}$。時計回りなので符号が変わり, 値は ${ok[0]}$。"]
    return Problem("縦線が極の間にあるときの積分", "標準", rf"$F(s)=\dfrac{{{k}}}{{{lp(a, 's')}{lp(b, 's')}}}$ とする。$t{'>' if pos else '<'}0$ のとき, $\dfrac{{1}}{{2\pi i}}\displaystyle\int_{{{c or str()}-i\infty}}^{{{str(c) + chr(43) if c else str()}i\infty}}F(s)e^{{st}}\,ds$ の値を求めよ。",
                   distinct(ok, cands), hints=[r"$t>0$ なら左の半円, $t<0$ なら右の半円で閉じる。", "閉曲線の中に入る極だけを使う。右に閉じると向きは時計回り。"], solution=sol, meta=dict(a=a, b=b, c=c, pos=pos))


def g_delay(rng):
    """e^{-as} がつくとき"""
    a, b, k = rng.choice([1, 2, 3, 4]), rng.choice([-3, -2, -1, 1, 2, 0]), rng.choice([1, 2, 3])

    def ca(x, y, lo, hi):
        """x (t<a), y (t>a)"""
        return rf"f(t)=\begin{{cases}}{x}&(t<{a})\\ {y}&(t>{a})\end{{cases}}", [lo(a - .6), lo(a - .2), hi(a + .3), hi(a + .9)]

    def E(b_, sh):
        if b_ == 0:
            return str(k)
        u = "t" if sh == 0 else f"t{'-' if sh > 0 else '+'}{abs(sh)}"
        return cr(k, rf"e^{{{u if b_ == 1 else cr(b_, u if sh == 0 else f'({u})')}}}")
    z = lambda t: 0.0
    g = lambda b_, sh: (lambda t: k * math.exp(b_ * (t - sh)))
    ok = ca("0", E(b, a), z, g(b, a))
    if b == 0:
        cands = [(*ca(str(k), "0", g(0, 0), z), r"$t<a$ と $t>a$ が逆。$e^{-as}$ は遅れを表す。"), (*ca("0", cr(k, "t"), z, lambda t: k * t), r"$\dfrac1s$ は1位の極。留数に $t$ はつかない。"), (*ca("0", cr(k, f"(t-{a})"), z, lambda t: k * (t - a)), r"$\dfrac1s$ は1位の極。留数に $t$ はつかない。"), (*ca("0", str(-k), z, lambda t: -k), "符号を確かめる。")]
    else:
        cands = [(*ca("0", E(b, 0), z, g(b, 0)), rf"$e^{{-{cr(a, 's')}}}e^{{st}}=e^{{s(t-{a})}}$ なので, $t$ が $t-{a}$ に変わる。"), (*ca(E(b, a), "0", g(b, a), z), r"$t<a$ と $t>a$ が逆。$e^{-as}$ は遅れを表す。"),
                 (*ca("0", E(-b, a), z, g(-b, a)), rf"極は $s={b}$。指数の符号が逆。"), (*ca("0", E(b, -a), z, g(b, -a)), r"遅れなので $t-a$(引く)になる。")]
    F_ = frac(cr(k, rf"e^{{-{cr(a, 's')}}}"), lin(b, "s"))
    return Problem("遅れのある関数の逆変換", "基本", rf"$F(s)={F_}$ の逆ラプラス変換 $f(t)\ (t>0)$ を求めよ。", distinct(ok, cands),
                   hints=[rf"$F(s)e^{{st}}=\dfrac{{{cr(k, rf'e^{{s(t-{a})}}')}}}{{{lin(b, 's')}}}$。閉じる向きは $t-{a}$ の符号で決まる。"],
                   solution=[rf"$F(s)e^{{st}}=\dfrac{{{cr(k, rf'e^{{s(t-{a})}}')}}}{{{lin(b, 's')}}}$。$t<{a}$ では右の半円で閉じる。縦線の右側に極はないので $0$。",
                             rf"$t>{a}$ では左の半円で閉じ, $s={b}$ の留数をとると ${E(b, a)}$。よって ${ok[0]}$。"], meta=dict(a=a, b=b, k=k))


def g_inf(rng):
    """極が無限個:原点に最も近い虚軸上の極の組"""
    k, kind, c = rng.choice([1, 2, 3, 4]), rng.choice(["tanh", "sech"]), rng.choice([1, 1, 2, 3])
    # tanh(as/2)/s, a = π/k:極 ±ki, 和 (4/π) sin kt  /  1/(s cosh as), a = π/(2k):極 ±ki, 和 −(4/π) cos kt
    s_, c_ = rf"\sin {cr(k, 't')}", rf"\cos {cr(k, 't')}"
    half = rf"\frac{{\pi s}}{{{2 * k}}}"

    def V(co, fn):
        num = 4 * F(co)
        sg, num = ("-" if num < 0 else ""), abs(num)
        n, d = num.numerator, num.denominator
        return sg + rf"\frac{{{n}}}{{{'' if d == 1 else d}\pi}}" + (s_ if fn == "s" else c_), [float(4 * F(co)) / math.pi * (math.sin if fn == "s" else math.cos)(k * t) for t in T]
    if kind == "tanh":
        Ft = frac(str(c), "s") + rf"\tanh{half}"
        ok = V(c, "s")
        cands = [(*V(F(c, 2), "s"), r"共役な極の留数も加えるので, $2$ 倍になる。"), (*V(c, "c"), r"留数に $\dfrac1i$ がつくので, 実部をとると $\sin$ になる。"), (*V(F(c, k), "s"), rf"分母の微分に出てくる $\dfrac{{\pi}}{{{2 * k}}}$ と $s={cr(k, 'i')}$ の積を確かめる。"), (*V(-c, "s"), r"$\dfrac1i=-i$ の符号を確かめる。"), (*V(2 * c, "s"), r"係数の計算を確かめる。")]
        sol = [rf"$\cosh{half}=0$ となる極のうち, $s=\pm {cr(k, 'i')}$ を考える。$\cosh$ の微分は $\sinh$ なので, 分母 $s\cosh{half}$ の微分は, 極で $s\cdot\dfrac{{\pi}}{{{2 * k}}}\sinh{half}$ になる。",
               rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{cr(k, 'i')}\right)=\dfrac{{{c}}}{{{cr(k, 'i')}\cdot\frac{{\pi}}{{{2 * k}}}}}e^{{{cr(k, 'it')}}}=\dfrac{{{2 * c}}}{{\pi i}}e^{{{cr(k, 'it')}}}$。",
               rf"$s=-{cr(k, 'i')}$ の留数はその共役なので, 和は $2\,\mathrm{{Re}}\left[\dfrac{{{2 * c}}}{{\pi i}}e^{{{cr(k, 'it')}}}\right]={ok[0]}$。"]
    else:
        Ft = frac(str(c), rf"s\cosh{half}")
        ok = V(-c, "c")
        cands = [(*V(c, "c"), rf"$\sinh\dfrac{{\pi i}}{{2}}=i\sin\dfrac{{\pi}}{{2}}=i$ なので, $i\cdot i=-1$ の符号がつく。"), (*V(-F(c, 2), "c"), r"共役な極の留数も加えるので, $2$ 倍になる。"), (*V(-c, "s"), r"留数の係数は実数になるので, 実部をとると $\cos$ になる。"), (*V(-F(c, k), "c"), rf"分母の微分に出てくる $\dfrac{{\pi}}{{{2 * k}}}$ と $s={cr(k, 'i')}$ の積を確かめる。"), (*V(-2 * c, "c"), r"係数の計算を確かめる。")]
        sol = [rf"$\cosh{half}=0$ となる極のうち, $s=\pm {cr(k, 'i')}$ を考える。分母 $s\cosh{half}$ の微分は, 極で $s\cdot\dfrac{{\pi}}{{{2 * k}}}\sinh{half}$ になる。",
               rf"$s={cr(k, 'i')}$ では $\sinh\dfrac{{\pi i}}{{2}}=i$ なので, $\mathrm{{Res}}\left(F(s)e^{{st}},{cr(k, 'i')}\right)=\dfrac{{{c}}}{{{cr(k, 'i')}\cdot\frac{{\pi}}{{{2 * k}}}\cdot i}}e^{{{cr(k, 'it')}}}=-\dfrac{{{2 * c}}}{{\pi}}e^{{{cr(k, 'it')}}}$。",
               rf"$s=-{cr(k, 'i')}$ の留数はその共役なので, 和は ${ok[0]}$。"]
    return Problem("極が無限個ある関数の留数", "標準", rf"$F(s)={Ft}$ の極のうち, $s=\pm {cr(k, 'i')}$ における $F(s)e^{{st}}$ の留数の和を求めよ。{HYP}",
                   distinct(ok, cands), hints=[r"$F=\dfrac{N}{D}$ の1位の極 $a$ での留数は $\dfrac{N(a)}{D^{\prime}(a)}e^{at}$。", r"$\cosh(i\theta)=\cos\theta$, $\sinh(i\theta)=i\sin\theta$。"], solution=sol, meta=dict(k=k, kind=kind, c=c))


def g_sqrt(rng):
    """√s を含む基本の変換"""
    k = rng.choice([1, 2, 3])
    kind = rng.choice(["shift", "s32", "erfc"])
    if kind == "shift":
        b = rng.choice([1, 2, 3, 4, -1, -2, -3])
        Ft = frac(str(k), rf"\sqrt{{s{'+' if b > 0 else '-'}{abs(b)}}}")

        def V(co, a, form):
            e = ex(a, "t") or "1"
            num = cr(co, e) if e != "1" else tex_fr(co)
            v = {"h": lambda t: 1 / math.sqrt(math.pi * t), "p": lambda t: 1 / math.sqrt(t), "r": lambda t: math.sqrt(t / math.pi)}[form]
            den = {"h": r"\sqrt{\pi t}", "p": r"\sqrt{t}"}
            return (frac(num, den[form]) if form in den else cr(co, r"\sqrt{\frac{t}{\pi}}" + (ex(a, "t")))), [float(co) * math.exp(a * t) * v(t) for t in T]
        ok = V(k, -b, "h")
        cands = [(*V(k, b, "h"), r"$F(s+b)$ には $e^{-bt}$ が対応する。指数の符号が逆。"), (*V(k, 0, "h"), r"$s$ が $s+b$ に変わった分の $e^{-bt}$ を忘れている。"), (*V(k, -b, "p"), r"$\Gamma\left(\frac12\right)=\sqrt\pi$ から $\dfrac{1}{\sqrt\pi}$ が残る。"), (*V(k, -b, "r"), r"$\dfrac{1}{\sqrt s}$ の逆変換は $\dfrac{1}{\sqrt{\pi t}}$。")]
        hint = r"第1移動法則:$\mathcal L^{-1}[F(s+b)]=e^{-bt}f(t)$。"
        sol = [rf"$\mathcal L^{{-1}}\left[\dfrac{{1}}{{\sqrt s}}\right]=\dfrac{{1}}{{\sqrt{{\pi t}}}}$ に第1移動法則を使う。", rf"$s$ が ${lin(-b, 's')}$ に変わると ${ex(-b, 't')}$ がかかるので, $f(t)={ok[0]}$。"]
    elif kind == "s32":
        Ft = frac(str(k), r"s\sqrt{s}")

        def V(co, form):
            v = {"r": lambda t: math.sqrt(t / math.pi), "h": lambda t: 1 / math.sqrt(math.pi * t), "q": lambda t: math.sqrt(t), "3": lambda t: t * math.sqrt(t / math.pi)}[form]
            tx = {"r": cr(co, r"\sqrt{\frac{t}{\pi}}"), "h": frac(tex_fr(co), r"\sqrt{\pi t}"), "q": cr(co, r"\sqrt{t}"), "3": cr(co, r"t\sqrt{\frac{t}{\pi}}")}[form]
            return tx, [float(co) * v(t) for t in T]
        ok = V(2 * k, "r")
        cands = [(*V(F(k, 2), "r"), r"$\displaystyle\int_0^t\dfrac{du}{\sqrt u}=2\sqrt t$。係数が $\dfrac12$ ではなく $2$ になる。"), (*V(k, "r"), r"$\displaystyle\int_0^t\dfrac{du}{\sqrt u}=2\sqrt t$ の $2$ を忘れている。"), (*V(k, "h"), r"$\dfrac1s$ を掛けることは, $0$ から $t$ までの積分に当たる。"), (*V(2 * k, "q"), r"$\dfrac{1}{\sqrt\pi}$ を忘れている。")]
        hint = r"$\dfrac{F(s)}{s}$ には $\displaystyle\int_0^tf(u)\,du$ が対応する。"
        sol = [r"$\mathcal L^{-1}\left[\dfrac{1}{\sqrt s}\right]=\dfrac{1}{\sqrt{\pi t}}$ を $0$ から $t$ まで積分する。", rf"$f(t)={'' if k == 1 else k}\displaystyle\int_0^t\frac{{du}}{{\sqrt{{\pi u}}}}={ok[0]}$。"]
    else:
        a = rng.choice([1, 2, 3, 4, 6])
        Ft = frac(cr(k, rf"e^{{-{'' if a == 1 else a}\sqrt{{s}}}}"), "s")

        def V(co, q, fn="erfc"):
            q = F(q)
            arg = frac(str(q.numerator), ("" if q.denominator == 1 else str(q.denominator)) + r"\sqrt{t}")
            return cr(co, ('' if co == 1 else r'\,') + rf"\mathrm{{{fn}}}\left({arg}\right)"), [co * getattr(math, fn)(float(q) / math.sqrt(t)) for t in T]
        ok = V(k, F(a, 2))
        cands = [(*V(k, F(a, 2), "erf"), r"$t\to0$ で $0$ に近づくのは $\mathrm{erfc}$(遠い点にはまだ熱が届いていない)。"), (*V(k, a), r"$\mathrm{erfc}\left(\dfrac{a}{2\sqrt t}\right)$ の $2$ を忘れている。"), (*V(k, 2 * a), r"$2$ は分母に入る。"), (*V(k, F(a, 4)), r"分母は $2\sqrt t$。")]
        hint = r"$\mathcal L^{-1}\left[\dfrac{e^{-a\sqrt s}}{s}\right]=\mathrm{erfc}\left(\dfrac{a}{2\sqrt t}\right)\ (a>0)$。"
        sol = [rf"$\mathcal L^{{-1}}\left[\dfrac{{e^{{-a\sqrt s}}}}{{s}}\right]=\mathrm{{erfc}}\left(\dfrac{{a}}{{2\sqrt t}}\right)$ で $a={a}$ とすると, $f(t)={ok[0]}$。"]
    return Problem("√s を含む関数の逆変換", "標準", rf"$F(s)={Ft}$ の逆ラプラス変換 $f(t)\ (t>0)$ を求めよ。", distinct(ok, cands),
                   hints=[r"$\mathcal L^{-1}\left[\dfrac{1}{\sqrt s}\right]=\dfrac{1}{\sqrt{\pi t}}$。", hint], solution=sol, meta=dict(kind=kind, k=k))


def heat_data(rng):
    m = rng.choice([1, 2, 3, 4, 5])                 # κ = m²
    u0 = rng.choice([10, 20, 50, 80, 100])
    return m, u0


def heat_eq(m):
    return r"\frac{\partial u}{\partial t}=" + ("" if m == 1 else str(m * m)) + r"\frac{\partial^2u}{\partial x^2}"


def uerfc(u0, num, den, fn="erfc"):
    """u0·erfc(num x/(den √t))"""
    q = F(num, den)
    arg = frac(cr(q.numerator, "x"), ("" if q.denominator == 1 else str(q.denominator)) + r"\sqrt{t}")
    return rf"{u0}\,\mathrm{{{fn}}}\left({arg}\right)", [u0 * getattr(math, fn)(float(q) * x / math.sqrt(t)) for x, t in ((.5, .3), (1., 1.), (2., .7))]


def g_heat(rng):
    m, u0 = heat_data(rng)
    ok = uerfc(u0, 1, 2 * m)
    cands = [(*uerfc(u0, 1, 2 * m, "erf"), r"$x=0$ で $u=u_0$, $x\to\infty$ で $0$ になるのは $\mathrm{erfc}$。"), (*uerfc(u0, 1, 2 * m * m), rf"$2\sqrt{{\kappa t}}$ の $\kappa={m * m}$ も根号の中に入る。"), (*uerfc(u0, 1, m), r"$2\sqrt{\kappa t}$ の $2$ を忘れている。"),
             (*uerfc(u0, m, 2), r"$\kappa$ は分母の根号の中に入る(熱が伝わりやすいほど, 遠くまで届く)。"), (*uerfc(u0, 1, 4 * m), r"分母は $2\sqrt{\kappa t}$。")]
    return Problem("半無限の棒の熱伝導", "標準", rf"$x>0$ で ${heat_eq(m)}$, $u(x,0)=0$, $u(0,t)={u0}$, $\displaystyle\lim_{{x\to\infty}}u(x,t)=0$ をみたす $u(x,t)$ を求めよ。", distinct(ok, cands),
                   hints=[r"$t$ についてラプラス変換すると $U(x,s)=\dfrac{u_0}{s}e^{-x\sqrt{s/\kappa}}$。", r"$\mathcal L^{-1}\left[\dfrac{e^{-a\sqrt s}}{s}\right]=\mathrm{erfc}\left(\dfrac{a}{2\sqrt t}\right)$。"],
                   solution=heat_sol(m, u0, ok[0]), meta=dict(m=m, u0=u0))


def heat_U(m, u0):
    return rf"\frac{{{u0}}}{{s}}e^{{-{'x' if m == 1 else rf'{chr(92)}frac{{x}}{{{m}}}'}\sqrt{{s}}}}"


def heat_sol(m, u0, ans):
    k = "" if m == 1 else str(m * m)
    return [rf"$t$ についてラプラス変換し, $U(x,s)=\mathcal L[u]$ とおくと $sU={k}\dfrac{{d^2U}}{{dx^2}}$, $U(0,s)=\dfrac{{{u0}}}{{s}}$。",
            rf"$x\to\infty$ で $0$ に近づく解は $U(x,s)={heat_U(m, u0)}$。",
            rf"$a={'x' if m == 1 else rf'{chr(92)}dfrac{{x}}{{{m}}}'}$ として $\mathcal L^{{-1}}\left[\dfrac{{e^{{-a\sqrt s}}}}{{s}}\right]=\mathrm{{erfc}}\left(\dfrac{{a}}{{2\sqrt t}}\right)$ を使うと $u(x,t)={ans}$。"]


# ------------------------------------------------------------
# 誘導問題(5点 × 2)
# ------------------------------------------------------------
def guided_res(rng):
    p, q = rng.choice([0, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3, 4])
    q = abs(q) if p == 0 else q
    cs = [G(q), G(p)]
    a, b = rng.choice([0, -1, -2]), rng.choice([-4, -3, -2, -1, 1])
    if a == b:
        raise Retry
    A, B = (res_poly(cs, x, y, 1).re for x, y in ((a, b), (b, a)))
    if A == 0 or B == 0:
        raise Retry
    small(A, B)
    den = "".join(sorted([lp(a, "s"), lp(b, "s")], key=lambda s: s.startswith("(")))
    ft = frac(poly(cs, "s"), den)
    f = add(et(a, A), et(b, B))
    sep = r",\ "
    return ExamItem("留数による逆ラプラス変換", rf"$F(s)={ft}$ について, 次の問いに答えよ. ただし, $t>0$ とする.",
                    [Part(rf"$s={a}$ と $s={b}$ における $F(s)e^{{st}}$ の留数を, それぞれ求めよ.", rf"\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)={et(a, A)}{sep}\mathrm{{Res}}\left(F(s)e^{{st}},{b}\right)={et(b, B)}",
                          [rf"どちらも1位の極。$\displaystyle\lim_{{s\to {a}}}{frac(poly(cs, 's'), lin(b, 's'))}e^{{st}}={et(a, A)}$, $\displaystyle\lim_{{s\to {b}}}{frac(poly(cs, 's'), lin(a, 's'))}e^{{st}}={et(b, B)}$。"]),
                     Part(rf"縦線 $\mathrm{{Re}}\,s=c$ に沿う積分 $\dfrac{{1}}{{2\pi i}}\displaystyle\int_{{c-i\infty}}^{{c+i\infty}}F(s)e^{{st}}\,ds$ が逆ラプラス変換 $f(t)$ を与えるような $c$ の範囲と, $f(t)$ を求めよ.", rf"c>{max(a, b)},\ f(t)={f}",
                          [rf"$c$ はすべての極より右側にとるので $c>{max(a, b)}$。", rf"$t>0$ では左の半円で閉じると, 半円の積分は $0$ に近づき, $f(t)$ は留数の和になる。$f(t)={f}$。"])], meta=dict(a=a, b=b, cs=cs))


def guided_conj(rng):
    a, b, p, q, B, den, r = conj_data(rng)
    N = poly([G(q), G(p)], "s")
    A = cx(G(a, b))
    f = trig(p, B, a, b)[0]
    return ExamItem("共役な極をもつ関数の逆ラプラス変換", rf"$F(s)={frac(N, den)}$ について, 次の問いに答えよ. ただし, $t>0$ とする.",
                    [Part(rf"$s={A}$ における $F(s)e^{{st}}$ の留数を求めよ.", rexp(r, a, b), conj_sol(a, b, p, q, r, N)),
                     Part(r"逆ラプラス変換 $f(t)$ を, 実数の関数の形で求めよ.", rf"f(t)={f}",
                          [rf"もう一方の極 $s={cx(G(a, -b))}$ の留数は, これと共役な複素数である。", rf"$f(t)=2\,\mathrm{{Re}}\left[{rexp(r, a, b)}\right]={f}$。"])], meta=dict(a=a, b=b, p=p, q=q))


def guided_heat(rng):
    m, u0 = heat_data(rng)
    ans = uerfc(u0, 1, 2 * m)[0]
    s = heat_sol(m, u0, ans)
    return ExamItem("半無限の棒の熱伝導", rf"$x>0$, $t>0$ で ${heat_eq(m)}$, $u(x,0)=0$, $u(0,t)={u0}$, $\displaystyle\lim_{{x\to\infty}}u(x,t)=0$ をみたす $u(x,t)$ について, 次の問いに答えよ.",
                    [Part(r"$u(x,t)$ の $t$ についてのラプラス変換 $U(x,s)$ を求めよ.", rf"U(x,s)={heat_U(m, u0)}", s[:2]),
                     Part(r"$u(x,t)$ を求めよ. ただし, $a>0$ のとき $\mathcal L^{-1}\left[\dfrac{e^{-a\sqrt s}}{s}\right]=\mathrm{erfc}\left(\dfrac{a}{2\sqrt t}\right)$ であることを用いてよい.", f"u(x,t)={ans}", s[2:])], meta=dict(m=m, u0=u0))


REGISTRY = [
    ProblemType("br_where", "縦線の位置 c の選び方", "基本", g_where),
    ProblemType("br_shape", "極の位置と f(t) の形", "基本", g_shape),
    ProblemType("br_delay", "遅れのある関数の逆変換", "基本", g_delay),
    ProblemType("br_res", "留数による逆変換(実数の極)", "標準", g_res, guided=guided_res),
    ProblemType("br_conj", "留数による逆変換(共役な極)", "標準", g_conj, guided=guided_conj),
    ProblemType("br_between", "縦線が極の間にあるときの積分", "標準", g_between),
    ProblemType("br_sqrt", "√s を含む関数の逆変換", "標準", g_sqrt),
    ProblemType("br_heat", "半無限の棒の熱伝導", "標準", g_heat, guided=guided_heat),
    ProblemType("br_inf", "極が無限個ある関数の留数", "標準", g_inf),
]
GUIDED_NAMES = {"br_res": "留数 → c の範囲と逆変換", "br_conj": "複素数の極での留数 → 実数の形の逆変換", "br_heat": "ラプラス変換 U(x,s) → 誤差関数の解"}


def tab():
    render("bromwich", REGISTRY, "ラプラス変換 発展 逆変換と複素積分")
