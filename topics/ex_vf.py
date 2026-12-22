"""数学IV ベクトル解析 第1章 ベクトル関数:演習の追加の型(大日本図書『新応用数学』反復練習プリント 第1章1・2)

ベクトル関数の微分と微分係数・内積と外積の微分・単位接線ベクトルと曲線の長さ・曲面の法線ベクトルと曲面積。
ex_ch1.REGISTRY の後ろに加える(Project-TS の試験でも同じ型を使う)。
"""
from fractions import Fraction

from topics.ex_core import Choice, Problem, ProblemType, Retry, lin_tex, poly_tex, tex_fr, tex_frac_root, tex_root


def distinct(ok, cands):
    choices = [Choice(ok, True)]
    for t, why in cands:
        if all(c.tex != t for c in choices) and len(choices) < 4:
            choices.append(Choice(t, why=why))
    if len(choices) < 4:
        raise Retry
    return choices


def vec(cs):
    return r"\left(" + r",\ ".join(cs) + r"\right)"


def coef(a, body):
    """整数・分数 a × body(1 と -1 は省略)"""
    a = Fraction(a)
    if a == 0:
        return "0"
    if a == 1:
        return body
    if a == -1:
        return "-" + body
    return tex_fr(a) + body


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


# ============================================================
# 1. ベクトル関数の微分と微分係数
# ============================================================
# 三角関数の値 (分子, 分母, 根号の中):p√n / q
SIN = {"pi/6": (1, 2, 1), "pi/4": (1, 2, 2), "pi/3": (1, 2, 3), "pi/2": (1, 1, 1)}
COS = {"pi/6": (1, 2, 3), "pi/4": (1, 2, 2), "pi/3": (1, 2, 1), "pi/2": (0, 1, 1)}
T0TEX = {"pi/6": r"\dfrac{\pi}{6}", "pi/4": r"\dfrac{\pi}{4}", "pi/3": r"\dfrac{\pi}{3}", "pi/2": r"\dfrac{\pi}{2}"}


def _comp_t1(rng):
    """t = 1 での成分:(f, f', f'(1), f(1), よくある間違いの f', その値)"""
    n = rng.randint(2, 5)
    k = nz(rng, -3, 3)
    c = rng.randint(1, 3)
    ek = "e" if k == 1 else f"e^{{{k}}}"
    kt = coef(k, "t")
    return rng.choice([
        (f"t^{{{n}}}", f"{n}t^{{{n - 1}}}" if n > 2 else "2t", str(n), "1", f"{n}t^{{{n}}}", str(n)),
        (r"\sqrt{t}", r"\dfrac{1}{2\sqrt{t}}", r"\dfrac{1}{2}", "1", r"\dfrac{1}{\sqrt{t}}", "1"),
        (f"e^{{{kt}}}", coef(k, f"e^{{{kt}}}"), coef(k, ek), ek, f"e^{{{kt}}}", ek),
        (r"\log(1+t^2)", r"\dfrac{2t}{1+t^2}", "1", r"\log 2", r"\dfrac{1}{1+t^2}", r"\dfrac{1}{2}"),
        (r"\dfrac{1}{t}", r"-\dfrac{1}{t^2}", "-1", "1", r"\dfrac{1}{t^2}", "1"),
        (str(c), "0", "0", str(c), str(c), str(c)),
    ])


def _comp_t0(rng):
    k = nz(rng, -3, 3)
    a = rng.randint(1, 4)
    A = "" if a == 1 else str(a)
    kt = coef(k, "t")
    return rng.choice([
        (rf"{A}\sin t", rf"{A}\cos t", str(a), "0", rf"-{A}\cos t", str(-a)),
        (rf"{A}\cos t", rf"-{A}\sin t", "0", str(a), rf"{A}\sin t", "0"),
        (f"e^{{{kt}}}", coef(k, f"e^{{{kt}}}"), str(k), "1", f"e^{{{kt}}}", "1"),
        (rf"t^2+{a if a != 1 else ''}t", rf"2t+{a}", str(a), "0", rf"2t", "0"),
        (str(a), "0", "0", str(a), str(a), str(a)),
    ])


TH = {"pi/6": Fraction(1, 6), "pi/4": Fraction(1, 4), "pi/3": Fraction(1, 3), "pi/2": Fraction(1, 2)}
TAN = {"pi/6": (1, 3, 3), "pi/4": (1, 1, 1), "pi/3": (1, 1, 3)}


def pi_frac(x):
    """x π を TeX に(x は Fraction)"""
    x = Fraction(x)
    num = "" if x.numerator == 1 else str(x.numerator)
    return rf"{num}\pi" if x.denominator == 1 else rf"\dfrac{{{num}\pi}}{{{x.denominator}}}"


def _comp_trig(rng, th):
    a = rng.randint(1, 6)
    A = "" if a == 1 else str(a)
    b = rng.randint(1, 4)
    sp, sq, sn = SIN[th]
    cp, cq, cn = COS[th]
    opts = [
        (rf"{A}\cos t", rf"-{A}\sin t", tex_frac_root(-a * sp, sq, sn), tex_frac_root(a * cp, cq, cn), rf"{A}\sin t", tex_frac_root(a * sp, sq, sn)),
        (rf"{A}\sin t", rf"{A}\cos t", tex_frac_root(a * cp, cq, cn), tex_frac_root(a * sp, sq, sn), rf"-{A}\cos t", tex_frac_root(-a * cp, cq, cn)),
        (coef(b, "t"), str(b), str(b), pi_frac(b * TH[th]), "0", "0"),
    ]
    if th != "pi/2":
        sec2 = Fraction(cq * cq, cp * cp * cn)          # 1 / cos²
        csc2 = Fraction(sq * sq, sp * sp * sn)          # 1 / sin²
        tp, tq, tn = TAN[th]
        opts.append((r"\tan t", r"\dfrac{1}{\cos^2 t}", tex_fr(sec2), tex_frac_root(tp, tq, tn), r"\dfrac{1}{\sin^2 t}", tex_fr(csc2)))
    return rng.choice(opts)


def g_vderiv(rng):
    grp = rng.choice(["t1", "t0", "trig"])
    if grp == "t1":
        t0, t0v, comps = "1", 1.0, [_comp_t1(rng) for _ in range(3)]
    elif grp == "t0":
        t0, t0v, comps = "0", 0.0, [_comp_t0(rng) for _ in range(3)]
    else:
        th = rng.choice(["pi/6", "pi/4", "pi/3", "pi/2"])
        t0 = T0TEX[th]
        t0v = {"pi/6": 3.141592653589793 / 6, "pi/4": 3.141592653589793 / 4, "pi/3": 3.141592653589793 / 3, "pi/2": 3.141592653589793 / 2}[th]
        comps = [_comp_trig(rng, th) for _ in range(3)]
    if len({c[0] for c in comps}) < 3 or sum(c[2] != "0" for c in comps) < 2:
        raise Retry
    f, d, v = (vec([c[i] for c in comps]) for i in (0, 1, 2))
    fv = vec([c[3] for c in comps])
    bad_d, bad_v = vec([c[4] for c in comps]), vec([c[5] for c in comps])
    one_bad = vec([comps[0][4]] + [c[1] for c in comps[1:]])
    one_bad_v = vec([comps[0][5]] + [c[2] for c in comps[1:]])
    T0 = rf"\left({t0}\right)" if "frac" in t0 else f"({t0})"
    def ans(dd, vv):
        return rf"\vec a\,'(t)={dd},\quad \vec a\,'{T0}={vv}"
    ok = ans(d, v)
    choices = distinct(ok, [
        (ans(d, fv), r"$\vec a\,'(t_0)$ は導関数に代入した値。$\vec a(t_0)$ を答えていないか。"),
        (ans(bad_d, bad_v), r"各成分の微分の公式を確かめよう($(\sin t)'=\cos t$, $(\cos t)'=-\sin t$, $(e^{kt})'=ke^{kt}$ など)。"),
        (ans(one_bad, one_bad_v), "第1成分の微分を確かめよう。"),
        (ans(d, vec([c[2] for c in comps[::-1]])), "代入した値を正しい成分の位置に書こう。"),
    ])
    st = rf"ベクトル関数 $\vec a(t)={f}$ を微分せよ。また, $t={t0}$ における微分係数 $\vec a\,'{T0}$ を求めよ。"
    return Problem("ベクトル関数の微分と微分係数", "基本", st, choices,
                   hints=["ベクトル関数の微分は, 成分ごとに微分する。", "微分係数は, 導関数に $t$ の値を代入する。"],
                   solution=[rf"成分ごとに微分して $\vec a\,'(t)={d}$。", rf"$t={t0}$ を代入して $\vec a\,'{T0}={v}$。"],
                   meta=dict(f=[c[0] for c in comps], d=[c[1] for c in comps], v=[c[2] for c in comps], t0=t0v),
                   exam_answer=ok)


# ============================================================
# 2. 内積・外積の微分
# ============================================================
def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pmul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def pneg(p):
    return [-a for a in p]


def pder(p):
    return [i * a for i, a in enumerate(p)][1:] or [0]


def ptex(p):
    while len(p) > 1 and p[-1] == 0:
        p = p[:-1]
    return poly_tex(list(p), "t") if any(p) else "0"


def rvp(rng, deg=2):
    return [[rng.randint(-2, 3) for _ in range(rng.randint(1, deg + 1))] for _ in range(3)]


def g_dotcross(rng):
    kind = rng.choice(["aa", "ab", "cross"])
    deg = 1 if kind == "cross" else 2
    a, b = rvp(rng, deg), rvp(rng, deg)
    if not any(any(p) for p in a) or not any(any(p) for p in b) or all(len(p) == 1 for p in a + b):
        raise Retry
    A, B = vec([ptex(p) for p in a]), vec([ptex(p) for p in b])
    if kind == "aa":
        q = r"\dfrac{d}{dt}(\vec a\cdot\vec a)"
        S = [0]
        for p in a:
            S = padd(S, pmul(p, p))
        D = pder(S)
        ok = f"{q}={ptex(D)}"
        cands = [(f"{q}={ptex([x / 2 if x % 2 == 0 else Fraction(x, 2) for x in D])}", r"$\dfrac{d}{dt}(\vec a\cdot\vec a)=2\vec a\cdot\vec a\,'$。2 倍を忘れていないか。"),
                 (f"{q}={ptex(S)}", "内積を計算したあと, 微分しよう。"),
                 (f"{q}={ptex(padd(D, [1]))}", "展開と微分の計算を確かめよう。")]
    elif kind == "ab":
        q = r"\dfrac{d}{dt}(\vec a\cdot\vec b)"
        S = [0]
        for p, r in zip(a, b):
            S = padd(S, pmul(p, r))
        D = pder(S)
        ok = f"{q}={ptex(D)}"
        D2 = [0]
        for p, r in zip(a, b):
            D2 = padd(D2, pmul(pder(p), pder(r)))
        cands = [(f"{q}={ptex(D2)}", r"$(\vec a\cdot\vec b)'=\vec a\,'\cdot\vec b+\vec a\cdot\vec b\,'$。$\vec a\,'\cdot\vec b\,'$ ではない。"),
                 (f"{q}={ptex([2 * x for x in D])}", "計算を確かめよう。"),
                 (f"{q}={ptex(S)}", "内積を計算したあと, 微分しよう。"),
                 (f"{q}={ptex(padd(D, [0, 1]))}", "展開を確かめよう。")]
    else:
        q = r"\dfrac{d}{dt}(\vec a\times\vec b)"
        C = [padd(pmul(a[1], b[2]), pneg(pmul(a[2], b[1]))), padd(pmul(a[2], b[0]), pneg(pmul(a[0], b[2]))),
             padd(pmul(a[0], b[1]), pneg(pmul(a[1], b[0])))]
        D = [pder(c) for c in C]
        ok = f"{q}={vec([ptex(c) for c in D])}"
        cands = [(f"{q}={vec([ptex(pneg(c)) for c in D])}", r"外積の順序に注意($\vec a\times\vec b=-\vec b\times\vec a$)。"),
                 (f"{q}={vec([ptex(D[0]), ptex(pneg(D[1])), ptex(D[2])])}", "外積の第2成分は $a_3b_1-a_1b_3$。符号を確かめよう。"),
                 (f"{q}={vec([ptex(c) for c in C])}", "外積を計算したあと, 各成分を微分しよう。"),
                 (f"{q}={vec([ptex(c) for c in D[1:] + D[:1]])}", "外積の成分の順序を確かめよう。")]
    choices = distinct(ok, cands)
    st = rf"$\vec a(t)={A}$, $\vec b(t)={B}$ のとき, ${q}$ を求めよ。"
    return Problem("内積・外積の微分", "標準", st, choices,
                   hints=[r"$(\vec a\cdot\vec b)'=\vec a\,'\cdot\vec b+\vec a\cdot\vec b\,'$, $(\vec a\times\vec b)'=\vec a\,'\times\vec b+\vec a\times\vec b\,'$。",
                          "先に内積・外積を計算してから微分してもよい。"],
                   solution=([rf"先に内積を計算すると $\vec a\cdot\vec {'a' if kind == 'aa' else 'b'}={ptex(S)}$。"] if kind != "cross"
                             else [rf"先に外積を計算すると $\vec a\times\vec b={vec([ptex(c) for c in C])}$。"])
                            + [rf"これを $t$ で微分して ${ok}$。",
                               r"(公式 $(\vec a\cdot\vec b)'=\vec a\,'\cdot\vec b+\vec a\cdot\vec b\,'$ などを使っても同じ結果になる。)"],
                   meta=dict(kind=kind, a=a, b=b), exam_answer=ok)


# ============================================================
# 3. 単位接線ベクトルと曲線の長さ(らせん)
# ============================================================
HELIX = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10)]


def g_utangent(rng):
    p, q, r = rng.choice(HELIX)
    order = rng.choice(["cs", "sc"])
    t1, t2 = sorted(rng.sample(range(0, 4), 2))
    P, Q, Rr = Fraction(p, r), Fraction(q, r), r
    if order == "cs":
        curve = vec([rf"{p}\cos t", rf"{p}\sin t", f"{q}t"])
        tv = vec([coef(-P, r"\sin t"), coef(P, r"\cos t"), tex_fr(Q)])
        raw = vec([rf"-{p}\sin t", rf"{p}\cos t", str(q)])
        bad = vec([coef(P, r"\sin t"), coef(P, r"\cos t"), tex_fr(Q)])
    else:
        curve = vec([rf"{p}\sin t", rf"{p}\cos t", f"{q}t"])
        tv = vec([coef(P, r"\cos t"), coef(-P, r"\sin t"), tex_fr(Q)])
        raw = vec([rf"{p}\cos t", rf"-{p}\sin t", str(q)])
        bad = vec([coef(P, r"\cos t"), coef(P, r"\sin t"), tex_fr(Q)])
    s = r * (t2 - t1)

    def ans(t, L):
        return rf"\vec t={t},\quad s={L}"
    ok = ans(tv, s)
    choices = distinct(ok, [
        (ans(raw, s), r"単位接線ベクトルは $\vec r\,'$ を大きさ $|\vec r\,'|$ で割る。"),
        (ans(bad, s), "$\\cos t$, $\\sin t$ の微分の符号を確かめよう。"),
        (ans(tv, r * r * (t2 - t1)), r"$|\vec r\,'|=\sqrt{x'^2+y'^2+z'^2}$ は平方根をとる。"),
        (ans(tv, r * t2), "下端の値も引こう。") if t1 else (ans(tv, (p + q) * t2), r"$|\vec r\,'|$ は成分の和ではない。"),
    ])
    st = rf"曲線 $\vec r(t)={curve}$ について, 単位接線ベクトル $\vec t$ と, $t={t1}$ から $t={t2}$ までの曲線の長さ $s$ を求めよ。"
    return Problem("単位接線ベクトルと曲線の長さ", "標準", st, choices,
                   hints=[r"$\vec t=\dfrac{\vec r\,'}{|\vec r\,'|}$, $s=\displaystyle\int_a^b|\vec r\,'(t)|\,dt$。"],
                   solution=[rf"$\vec r\,'(t)={raw}$, $|\vec r\,'(t)|=\sqrt{{{p * p}+{q * q}}}={r}$。",
                             rf"$\vec t=\dfrac{{\vec r\,'}}{{|\vec r\,'|}}={tv}$, $s=\displaystyle\int_{{{t1}}}^{{{t2}}}{r}\,dt={s}$。"],
                   meta=dict(p=p, q=q, order=order, t1=t1, t2=t2), exam_answer=ok)


# ============================================================
# 4. 曲面の法線ベクトルと曲面積
# ============================================================
def g_surfarea(rng):
    kind = rng.choice(["cyl", "cylv2", "plane", "plane"])
    if kind == "cyl":
        a, c, h = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 4)
        A, AC = ("" if a == 1 else str(a)), ("" if a * c == 1 else str(a * c))
        r = vec([rf"{A}\cos u", rf"{A}\sin u", coef(c, "v")])
        D = rf"0\le u\le 2\pi,\ 0\le v\le {h}"
        cross = vec([rf"{AC}\cos u", rf"{AC}\sin u", "0"])
        S = rf"{2 * a * c * h}\pi"
        wc = vec([rf"-{AC}\cos u", rf"-{AC}\sin u", "0"])
        wS = [rf"{a * c * h if a * c * h != 1 else ''}\pi", str(2 * a * c * h), rf"{2 * a * a * c * c * h}\pi" if a * c > 1 else rf"{4 * h}\pi"]
        wW = [r"$u$ の範囲は $0\le u\le 2\pi$。$\int_0^{2\pi}du=2\pi$ を確かめよう。",
              r"$\int_0^{2\pi}du=2\pi$ の $\pi$ を忘れていないか。",
              r"大きさは $\sqrt{(ac\cos u)^2+(ac\sin u)^2}=ac$(2乗のままにしない)。" if a * c > 1
              else r"$\left|\dfrac{\partial\vec r}{\partial u}\times\dfrac{\partial\vec r}{\partial v}\right|$ の計算を確かめよう。"]
        norm = str(a * c)
        Sint = rf"\int_0^{{{h}}}\!\!\int_0^{{2\pi}}{norm}\,du\,dv"
        meta = dict(kind=kind, a=a, c=c, h=h)
    elif kind == "cylv2":
        v1, v2 = sorted(rng.sample(range(0, 4), 2))
        r = vec([r"\cos u", r"\sin u", "v^2"])
        D = rf"0\le u\le 2\pi,\ {v1}\le v\le {v2}"
        cross = vec([r"2v\cos u", r"2v\sin u", "0"])
        S = rf"{2 * (v2 * v2 - v1 * v1)}\pi"
        wc = vec([r"-2v\cos u", r"-2v\sin u", "0"])
        wS = [rf"{v2 * v2 - v1 * v1 if v2 * v2 - v1 * v1 != 1 else ''}\pi", rf"{2 * (v2 - v1)}\pi", rf"{4 * (v2 * v2 - v1 * v1)}\pi"]
        wW = [r"$u$ の範囲は $0\le u\le 2\pi$。$\int_0^{2\pi}du=2\pi$ を確かめよう。",
              r"大きさ $2v$ は $v$ を含むので, $v$ で積分する($\int 2v\,dv=v^2$)。",
              r"$\int 2v\,dv=v^2$($2v^2$ ではない)。"]
        norm, Sint = "2v", rf"\int_{{{v1}}}^{{{v2}}}\!\!\int_0^{{2\pi}}2v\,du\,dv"
        meta = dict(kind=kind, v1=v1, v2=v2)
    else:
        p, q = nz(rng, -3, 3), nz(rng, -3, 3)
        r0 = rng.randint(-3, 3)
        A, B = rng.randint(1, 3), rng.randint(1, 3)
        r = vec(["u", "v", lin_tex([(p, "u"), (q, "v")], r0)])
        D = rf"0\le u\le {A},\ 0\le v\le {B}"
        cross = vec([str(-p), str(-q), "1"])
        n2 = p * p + q * q + 1
        k, m = (A * B, n2)
        S = tex_frac_root(A * B, 1, n2)
        wc = vec([str(p), str(q), "1"])
        wS = [str(A * B * n2), tex_root(n2), tex_frac_root(A * B, 1, p * p + q * q) if p * p + q * q > 0 else "1"]
        wW = [r"大きさは $\sqrt{c_1^2+c_2^2+c_3^2}$。ルートを忘れていないか。",
              rf"大きさ ${tex_root(n2)}$ は一定なので, $D$ の面積 ${A * B}$ をかける。",
              r"$(-p,\ -q,\ 1)$ の大きさは $\sqrt{p^2+q^2+1}$。第3成分の $1$ を忘れていないか。"]
        norm, Sint = tex_root(n2), rf"{tex_root(n2)}\times(D\ \text{{の面積}}\ {A * B})"
        meta = dict(kind=kind, p=p, q=q, r0=r0, A=A, B=B)
    X = r"\dfrac{\partial\vec r}{\partial u}\times\dfrac{\partial\vec r}{\partial v}"

    def ans(cr, s):
        return rf"{X}={cr},\quad S={s}"
    ok = ans(cross, S)
    choices = distinct(ok, [(ans(wc, S), r"$\dfrac{\partial\vec r}{\partial u}\times\dfrac{\partial\vec r}{\partial v}$ の順序と各成分の符号を確かめよう。")] +
                       [(ans(cross, w), why) for w, why in zip(wS, wW)])
    st = rf"ベクトル関数 $\vec r(u,v)={r}\ \ (D:\ {D})$ で表される曲面について, ${X}$ と曲面の面積 $S$ を求めよ。"
    return Problem("曲面の法線ベクトルと曲面積", "標準", st, choices,
                   hints=[r"$\dfrac{\partial\vec r}{\partial u}$, $\dfrac{\partial\vec r}{\partial v}$ を求めて外積を計算する。",
                          r"$S=\displaystyle\iint_D\left|\dfrac{\partial\vec r}{\partial u}\times\dfrac{\partial\vec r}{\partial v}\right|du\,dv$。"],
                   solution=[rf"${X}={cross}$。",
                             rf"大きさは $\left|{X}\right|={norm}$ なので, $S={Sint}={S}$。"], meta=meta, exam_answer=ok)


REGISTRY = [
    ProblemType("vderiv", "ベクトル関数の微分と微分係数", "基本", g_vderiv),
    ProblemType("dotcross", "内積・外積の微分", "標準", g_dotcross),
    ProblemType("utangent", "単位接線ベクトルと曲線の長さ", "標準", g_utangent),
    ProblemType("surfarea", "曲面の法線ベクトルと曲面積", "標準", g_surfarea),
]
