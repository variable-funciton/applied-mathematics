"""数学IV ベクトル解析 第3章 面積分:曲面が球面・円柱面・円錐面・トーラス面の問題

どの曲面もパラメータ表示を問題文で与え, dS = |r_u × r_v| du dv, n dS = (r_u × r_v) du dv で計算する。
答えは (有理数) × π, × √2 π, × π² の形になるように, 場と数値を選んである(手計算で 50 分の試験に収まる程度)。

積分の値(a:球・円柱の半径, h:高さ, R, r:トーラスの半径, R > r)
  球面(全体 / 上半分 z ≥ 0)  ∬1 = 4πa² / 2πa²,  ∬z = 0 / πa³,  ∬x² = ∬z² = (4/3)πa⁴ / (2/3)πa⁴,  ∬(x²+y²) = 2 倍
  円柱の側面 0 ≤ z ≤ h        ∬1 = 2πah, ∬z = πah², ∬z² = (2/3)πah³, ∬x² = πa³h
  円錐面 z = √(x²+y²) ≤ h     dS = √2 ρ dρ dφ,  ∬z^k dS = 2√2 π h^{k+2}/(k+2)
  トーラス面                   dS = r(R + r cos v) du dv,  ∬1 = 4π²Rr, ∬z² = 2π²Rr³, ∬√(x²+y²) = 2π²r(2R² + r²)
"""
import re
from fractions import Fraction

from topics.ex_core import Choice, ExamItem, Part, Problem, ProblemType, Retry, tex_fr

F = Fraction
PI, SQ2PI, PI2 = r"\pi", r"\sqrt{2}\,\pi", r"\pi^2"


def unit_tex(q, unit):
    """q × unit(q は Fraction)の TeX。例:-\\dfrac{8}{3}\\pi, \\dfrac{3\\sqrt{2}}{2}\\pi"""
    q = F(q)
    if q == 0:
        return "0"
    s = "-" if q < 0 else ""
    m = abs(q)
    if unit == SQ2PI:
        num = ("" if m.numerator == 1 else str(m.numerator)) + r"\sqrt{2}"
        return s + (num if m.denominator == 1 else rf"\dfrac{{{num}}}{{{m.denominator}}}") + r"\,\pi"
    if m.denominator == 1:
        return s + ("" if m == 1 else str(m.numerator)) + unit
    return s + rf"\dfrac{{{m.numerator}}}{{{m.denominator}}}" + unit


def distinct(ok, unit, cands):
    """正解(係数 ok)と誤答の候補 [(係数, 単位, why)] から4つの異なる選択肢"""
    t = unit_tex(ok, unit)
    choices = [Choice(t, True, value=t)]
    for q, u, why in cands:
        tt = unit_tex(q, u)
        if all(c.tex != tt for c in choices) and len(choices) < 4:
            choices.append(Choice(tt, why=why, value=tt))
    if len(choices) < 4:
        raise Retry
    return choices


def comb(terms, const=0):
    """[(係数, '式')] + 定数 → 2 + 3z - (x^2+y^2) のような TeX(式が和のときは括弧を付ける)"""
    out = ""
    for c, v in terms:
        if c == 0:
            continue
        body = f"({v})" if "+" in v and not v.startswith("\\sqrt") else v
        out += ("-" if c < 0 else ("+" if out else "")) + ("" if abs(c) == 1 else tex_fr(abs(c))) + body
    if const or not out:
        out += ("-" if const < 0 else ("+" if out else "")) + tex_fr(abs(const))
    return out


def vec(*cs):
    return r"\left(" + r",\ ".join(cs) + r"\right)"


# ============================================================
# 球面
# ============================================================
def sphere_setup(rng, amax=3):
    a = rng.choice([1, 2, 3][:amax])
    half = rng.random() < 0.6
    if half:
        st_ = rf"上半球面 $S:\ x^2+y^2+z^2={a * a},\ z\ge0$"
        th = r"0\le\theta\le\dfrac{\pi}{2}"
    else:
        st_ = rf"球面 $S:\ x^2+y^2+z^2={a * a}$"
        th = r"0\le\theta\le\pi"
    A = "" if a == 1 else str(a)
    par = rf"$\vec r(\theta,\varphi)={vec(rf'{A}\sin\theta\cos\varphi', rf'{A}\sin\theta\sin\varphi', rf'{A}\cos\theta')}$(${th},\ 0\le\varphi\le2\pi$)"
    return a, half, st_, par


def sphere_ints(a, half):
    """{'1', 'z', 'z^2', 'x^2', 'x^2+y^2'} → π の係数"""
    k = F(1, 2) if half else F(1)
    return {"1": 4 * k * a ** 2, "z": F(a ** 3) if half else F(0), "z^2": F(4, 3) * k * a ** 4, "x^2": F(4, 3) * k * a ** 4,
            "x^2+y^2": F(8, 3) * k * a ** 4}


def g_sph_scalar(rng):
    a, half, st_, par = sphere_setup(rng, amax=2)      # a⁴ が出るので半径は 2 まで
    al = rng.choice([0, 1, 2, -1, 3])
    be = rng.choice([0, 1, 2, -2]) if half else 0
    g = rng.choice(["z^2", "x^2", "x^2+y^2"])
    ga = rng.choice([1, 2, 3, -1])
    terms = [(be, "z"), (ga, g)]
    I, Io = sphere_ints(a, half), sphere_ints(a, not half)
    val = al * I["1"] + be * I["z"] + ga * I[g]
    other = al * Io["1"] + be * Io["z"] + ga * Io[g]
    if val == 0:
        raise Retry
    cands = [(val / (a * a), PI, r"$dS=\lvert\vec r_\theta\times\vec r_\varphi\rvert\,d\theta d\varphi=a^2\sin\theta\,d\theta d\varphi$:$a^2$ を忘れていないか。"),
             (val / a, PI, r"$\lvert\vec r_\theta\times\vec r_\varphi\rvert=a^2\sin\theta$($a$ は2乗)。"),
             (other, PI, r"$\theta$ の範囲を確かめよう(上半球面は $0\le\theta\le\frac{\pi}{2}$, 球面全体は $0\le\theta\le\pi$)。"),
             (2 * val, PI, r"$\varphi$ の積分の範囲は $0\le\varphi\le2\pi$。$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$ も確かめよう。"),
             (-val, PI, "符号を確かめよう。")]
    ftex = comb(terms, al)
    gpar = {"z^2": r"\cos^2\theta", "x^2": r"\sin^2\theta\cos^2\varphi", "x^2+y^2": r"\sin^2\theta"}[g]
    fpar = comb([(be * a, r"\cos\theta"), (ga * a * a, gpar)], al)
    TH = r"\frac{\pi}{2}" if half else r"\pi"
    return Problem("スカラー場の面積分(球面)", "基本",
                   rf"{st_} は {par} と表せる。面積分 $\displaystyle\iint_S\left({ftex}\right)dS$ を求めよ。",
                   distinct(val, PI, cands),
                   hints=[r"$\lvert\vec r_\theta\times\vec r_\varphi\rvert=a^2\sin\theta$(半径 $a$)。",
                          (r"$\int_0^{\pi/2}\sin\theta\cos^2\theta\,d\theta=\dfrac13$, $\int_0^{\pi/2}\sin^3\theta\,d\theta=\dfrac23$, $\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$。" if half else
                           r"$\int_0^{\pi}\sin\theta\cos^2\theta\,d\theta=\dfrac23$, $\int_0^{\pi}\sin^3\theta\,d\theta=\dfrac43$, $\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$。")],
                   solution=[rf"$\vec r_\theta\times\vec r_\varphi={a * a if a > 1 else ''}\sin\theta\,\left(\sin\theta\cos\varphi,\ \sin\theta\sin\varphi,\ \cos\theta\right)$ より "
                             rf"$dS={a * a if a > 1 else ''}\sin\theta\,d\theta d\varphi$",
                             rf"$S$ 上で ${ftex}={fpar}$",
                             rf"$$\iint_S\left({ftex}\right)dS=\int_0^{{2\pi}}\!\!\int_0^{{{TH}}}\left({fpar}\right){a * a if a > 1 else ''}\sin\theta\,d\theta d\varphi={unit_tex(val, PI)}$$"],
                   meta=dict(st=st_, par=par, surf="sphere", a=a, half=half, al=al, be=be, g=g, ga=ga, val=val, unit="pi"),
                   figure={"kind": "hemisphere3d" if half else "sphere3d", "R": a})


def sphere_flux_parts(rng):
    a, half, st_, par = sphere_setup(rng)
    p, q, r = (rng.choice([0, 1, 2, -1, 3]) for _ in range(3))
    c = rng.choice([0, 1, 2, -1]) if half else rng.choice([0, 0, 1])
    if p + q + r == 0 and (c == 0 or not half):
        raise Retry
    vol = F(2, 3) * a ** 3 if half else F(4, 3) * a ** 3
    val = (p + q + r) * vol + (c * a * a if half else 0)
    Ftex = r"\vec F=" + vec(comb([(p, "x")]), comb([(q, "y")]), comb([(r, "z")], c))
    N = vec(*(rf"{a * a if a > 1 else ''}{s}" for s in (r"\sin^2\theta\cos\varphi", r"\sin^2\theta\sin\varphi", r"\sin\theta\cos\theta")))
    return a, half, st_, par, p, q, r, c, vol, val, Ftex, N


def sph_dot(a, p, q, r, c):
    """F·(r_θ × r_φ) を θ, φ の式で"""
    a3, a2 = a ** 3, a * a
    inner = comb([(p, r"\sin^2\theta\cos^2\varphi"), (q, r"\sin^2\theta\sin^2\varphi"), (r, r"\cos^2\theta")])
    out = (f"{a3 if a3 > 1 else ''}\\sin\\theta\\left({inner}\\right)" if (p, q, r) != (0, 0, 0) else "")
    if c:
        t = comb([(c * a2, r"\sin\theta\cos\theta")])
        out = out + ("" if not out or t.startswith("-") else "+") + t
    return out or "0"


def g_sph_flux(rng):
    a, half, st_, par, p, q, r, c, vol, val, Ftex, N = sphere_flux_parts(rng)
    cands = [(-val, PI, "外向きの法線ベクトルを使う($\\vec r_\\theta\\times\\vec r_\\varphi$ は外向き)。"),
             (val * a, PI, r"$\vec n=\dfrac{\vec r}{a}$ は単位ベクトル。$\vec r$ のまま使うと $a$ 倍になる。"),
             (val / (a * a), PI, r"$\vec n\,dS=(\vec r_\theta\times\vec r_\varphi)\,d\theta d\varphi$:$a^2\sin\theta$ の因子を忘れていないか。"),
             ((p + q + r) * vol, PI, "ガウスの発散定理は閉曲面のときだけ使える。上半球面だけなので, 底の円板の分を考えないといけない。" if half else ""),
             (2 * val, PI, r"$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$ を確かめよう。")]
    return Problem("ベクトル場の面積分(球面)", "標準",
                   rf"{st_} は {par} と表せる。${Ftex}$ のとき, $\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ。ただし $\vec n$ は外向きの単位法線ベクトルとする。",
                   distinct(val, PI, [x for x in cands if x[2]]),
                   hints=[rf"$\vec r_\theta\times\vec r_\varphi={N}$(外向き)。", r"$S$ 上では $\vec n=\dfrac{1}{a}(x,y,z)$, $dS=a^2\sin\theta\,d\theta d\varphi$ としてもよい。"],
                   solution=[rf"$\vec n\,dS=(\vec r_\theta\times\vec r_\varphi)\,d\theta d\varphi$, $\vec r_\theta\times\vec r_\varphi={N}$",
                             rf"$\vec F\cdot(\vec r_\theta\times\vec r_\varphi)={sph_dot(a, p, q, r, c)}$",
                             rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{2\pi}}\!\!\int_0^{{{r'\frac{\pi}{2}' if half else r'\pi'}}}\vec F\cdot(\vec r_\theta\times\vec r_\varphi)\,d\theta d\varphi={unit_tex(val, PI)}$$"],
                   meta=dict(st=st_, par=par, surf="sphere", a=a, half=half, F=(p, q, r, c), val=val, unit="pi"),
                   figure={"kind": "hemisphere3d" if half else "sphere3d", "R": a})


def guided_sph_flux(rng):
    while True:
        try:
            a, half, st_, par, p, q, r, c, vol, val, Ftex, N = sphere_flux_parts(rng)
            break
        except Retry:
            continue
    return ExamItem("ベクトル場の面積分(球面)",
                    rf"{st_} は {par} と表せる. ${Ftex}$ とし, $\vec n$ を外向きの単位法線ベクトルとする. 次の問いに答えよ.",
                    [Part(r"$\vec r_\theta\times\vec r_\varphi$ を求めよ.", N, [rf"$\vec r_\theta\times\vec r_\varphi={N}$(外向き)"]),
                     Part(r"$\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ.", unit_tex(val, PI),
                          [r"$\vec n\,dS=(\vec r_\theta\times\vec r_\varphi)\,d\theta d\varphi$ を使う。",
                           rf"$\vec F\cdot(\vec r_\theta\times\vec r_\varphi)={sph_dot(a, p, q, r, c)}$",
                           rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{2\pi}}\!\!\int_0^{{{r'\frac{\pi}{2}' if half else r'\pi'}}}\vec F\cdot(\vec r_\theta\times\vec r_\varphi)\,d\theta d\varphi={unit_tex(val, PI)}$$"])],
                    meta=dict(st=st_, par=par, surf="sphere", a=a, half=half, F=(p, q, r, c), val=val, unit="pi"),
                    figure={"kind": "hemisphere3d" if half else "sphere3d", "R": a})


# ============================================================
# 円柱面(側面)
# ============================================================
def cyl_setup(rng):
    a, h = rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
    A = "" if a == 1 else str(a)
    st_ = rf"円柱面 $S:\ x^2+y^2={a * a},\ 0\le z\le{h}$(側面のみ)"
    par = rf"$\vec r(\varphi,z)={vec(rf'{A}\cos\varphi', rf'{A}\sin\varphi', 'z')}$($0\le\varphi\le2\pi,\ 0\le z\le{h}$)"
    return a, h, st_, par


def cyl_ints(a, h):
    return {"1": F(2 * a * h), "z": F(a * h * h), "z^2": F(2, 3) * a * h ** 3, "x^2": F(a ** 3 * h), "y^2": F(a ** 3 * h)}


def g_cyl_scalar(rng):
    a, h, st_, par = cyl_setup(rng)
    al, be = rng.choice([0, 1, 2, -1, 3]), rng.choice([0, 1, 2, -1])
    g = rng.choice(["x^2", "y^2", "z^2"])
    ga = rng.choice([1, 2, -1, 3])
    I = cyl_ints(a, h)
    val = al * I["1"] + be * I["z"] + ga * I[g]
    if val == 0:
        raise Retry
    half_err = al * I["1"] + be * 2 * I["z"] + ga * (I[g] * (F(3, 2) if g == "z^2" else 1))
    cos_err = al * I["1"] + be * I["z"] + ga * (2 * I[g] if g != "z^2" else I[g])
    cands = [(val / a, PI, r"$\lvert\vec r_\varphi\times\vec r_z\rvert=a$:$dS=a\,d\varphi dz$。$a$ を忘れていないか。"),
             (half_err, PI, r"$\int_0^h z\,dz=\dfrac{h^2}{2}$, $\int_0^h z^2\,dz=\dfrac{h^3}{3}$ を確かめよう。"),
             (cos_err, PI, r"$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$($2\pi$ ではない)。"),
             (val * a, PI, r"$dS=a\,d\varphi dz$($a^2$ ではない)。"),
             (-val, PI, "符号を確かめよう。")]
    ftex = comb([(be, "z"), (ga, g)], al)
    fpar = comb([(be, "z"), (ga * (1 if g == "z^2" else a * a), {"x^2": r"\cos^2\varphi", "y^2": r"\sin^2\varphi", "z^2": "z^2"}[g])], al)
    return Problem("スカラー場の面積分(円柱面)", "基本",
                   rf"{st_} は {par} と表せる。面積分 $\displaystyle\iint_S\left({ftex}\right)dS$ を求めよ。",
                   distinct(val, PI, cands),
                   hints=[r"$\lvert\vec r_\varphi\times\vec r_z\rvert=a$ より $dS=a\,d\varphi dz$。", r"$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\int_0^{2\pi}\sin^2\varphi\,d\varphi=\pi$。"],
                   solution=[(rf"$\lvert\vec r_\varphi\times\vec r_z\rvert={a}$ より $dS={a}\,d\varphi dz$" if a > 1 else r"$\lvert\vec r_\varphi\times\vec r_z\rvert=1$ より $dS=d\varphi dz$"),
                             rf"$S$ 上で ${ftex}={fpar}$",
                             rf"$$\iint_S\left({ftex}\right)dS=\int_0^{{{h}}}\!\!\int_0^{{2\pi}}\left({fpar}\right){a if a > 1 else ''}\,d\varphi dz={unit_tex(val, PI)}$$"],
                   meta=dict(st=st_, par=par, surf="cyl", a=a, h=h, al=al, be=be, g=g, ga=ga, val=val, unit="pi"), figure={"kind": "cylinder3d", "a": a, "h": h})


def cyl_flux_parts(rng):
    a, h, st_, par = cyl_setup(rng)
    p, q = rng.choice([0, 1, 2, -1, 3]), rng.choice([0, 1, 2, -1])
    s = rng.choice([0, 0, 1, -1, 2])
    r, c = rng.choice([0, 1, 2, -3]), rng.choice([0, 1, -2])
    val = F(a * a * h * (p + q)) + F(s * a * a * h * h)
    if val == 0 or r == 0:
        raise Retry
    Ftex = r"\vec F=" + vec(comb([(p, "x"), (s, "xz")]), comb([(q, "y"), (s, "yz")]), comb([(r, "z")], c))
    A = "" if a == 1 else str(a)
    N = vec(rf"{A}\cos\varphi", rf"{A}\sin\varphi", "0")
    gauss = val + F(r * a * a * h)       # 閉じた円柱の内部で発散を積分した値
    return a, h, st_, par, p, q, s, r, c, val, Ftex, N, gauss


def cyl_dot(a, p, q, s):
    a2 = a * a
    return comb([(p * a2, r"\cos^2\varphi"), (q * a2, r"\sin^2\varphi"), (s * a2, "z")])


def g_cyl_flux(rng):
    a, h, st_, par, p, q, s, r, c, val, Ftex, N, gauss = cyl_flux_parts(rng)
    cands = [(gauss, PI, "ガウスの発散定理は閉曲面のときだけ使える。側面だけなので, 上下の円板の分を考えないといけない(側面では $\\vec n$ の $z$ 成分は $0$)。"),
             (-val, PI, r"外向きの法線ベクトル $\vec r_\varphi\times\vec r_z=(a\cos\varphi,\ a\sin\varphi,\ 0)$ を使う。"),
             (val * a, PI, r"$\vec n\,dS=(\vec r_\varphi\times\vec r_z)\,d\varphi dz$。単位ベクトル $\vec n$ に $dS=a\,d\varphi dz$ をかけると同じになる。$a$ を余分にかけていないか。"),
             (val / a, PI, r"$\vec r_\varphi\times\vec r_z=(a\cos\varphi,\ a\sin\varphi,\ 0)$ の $a$ を忘れていないか。"),
             (2 * val, PI, r"$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$ を確かめよう。")]
    return Problem("ベクトル場の面積分(円柱面)", "標準",
                   rf"{st_} は {par} と表せる。${Ftex}$ のとき, $\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ。ただし $\vec n$ は外向きの単位法線ベクトルとする。",
                   distinct(val, PI, cands),
                   hints=[rf"$\vec r_\varphi\times\vec r_z={N}$(外向き)。", r"側面では $\vec n$ の $z$ 成分は $0$ なので, $\vec F$ の $z$ 成分は効かない。"],
                   solution=[rf"$\vec n\,dS=(\vec r_\varphi\times\vec r_z)\,d\varphi dz={N}\,d\varphi dz$",
                             rf"$\vec F\cdot(\vec r_\varphi\times\vec r_z)={cyl_dot(a, p, q, s)}$($\vec F$ の $z$ 成分は効かない)",
                             rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{{h}}}\!\!\int_0^{{2\pi}}\left({cyl_dot(a, p, q, s)}\right)d\varphi dz={unit_tex(val, PI)}$$"],
                   meta=dict(st=st_, par=par, surf="cyl", a=a, h=h, F=(p, q, s, r, c), val=val, unit="pi"), figure={"kind": "cylinder3d", "a": a, "h": h})


def guided_cyl_flux(rng):
    while True:
        try:
            a, h, st_, par, p, q, s, r, c, val, Ftex, N, gauss = cyl_flux_parts(rng)
            break
        except Retry:
            continue
    return ExamItem("ベクトル場の面積分(円柱面)",
                    rf"{st_} は {par} と表せる. ${Ftex}$ とし, $\vec n$ を外向きの単位法線ベクトルとする. 次の問いに答えよ.",
                    [Part(r"$\vec r_\varphi\times\vec r_z$ を求めよ.", N, [rf"$\vec r_\varphi\times\vec r_z={N}$(外向き)"]),
                     Part(r"$\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ.", unit_tex(val, PI),
                          [r"$\vec n\,dS=(\vec r_\varphi\times\vec r_z)\,d\varphi dz$ を使う。",
                           rf"$\vec F\cdot(\vec r_\varphi\times\vec r_z)={cyl_dot(a, p, q, s)}$($\vec F$ の $z$ 成分は効かない)",
                           rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{{h}}}\!\!\int_0^{{2\pi}}\left({cyl_dot(a, p, q, s)}\right)d\varphi dz={unit_tex(val, PI)}$$"])],
                    meta=dict(st=st_, par=par, surf="cyl", a=a, h=h, F=(p, q, s, r, c), val=val, unit="pi"), figure={"kind": "cylinder3d", "a": a, "h": h})


# ============================================================
# 円錐面
# ============================================================
def cone_setup(rng):
    h = rng.choice([1, 2, 3])
    st_ = rf"円錐面 $S:\ z=\sqrt{{x^2+y^2}},\ 0\le z\le{h}$"
    par = rf"$\vec r(\rho,\varphi)={vec(r'\rho\cos\varphi', r'\rho\sin\varphi', r'\rho')}$($0\le\rho\le{h},\ 0\le\varphi\le2\pi$)"
    return h, st_, par


def g_cone_scalar(rng):
    h, st_, par = cone_setup(rng)
    al, be, ga = rng.choice([0, 1, 2, -1, 3]), rng.choice([0, 1, 3, -2]), rng.choice([0, 1, 2, -1])
    g = rng.choice(["z^2", "x^2+y^2"])          # 円錐面の上では同じ
    # ∬ ρ^k dS = 2√2 π h^{k+2}/(k+2):√2 π の係数
    co = [F(2 * h ** (k + 2), k + 2) for k in range(3)]
    val = al * co[0] + be * co[1] + ga * co[2]
    if val == 0:
        raise Retry
    nojac = [F(2 * h ** (k + 1), k + 1) for k in range(3)]     # ρ を忘れた
    noj = al * nojac[0] + be * nojac[1] + ga * nojac[2]
    cands = [(val, PI, r"$\lvert\vec r_\rho\times\vec r_\varphi\rvert=\sqrt2\,\rho$:$\sqrt2$ を忘れていないか。"),
             (noj, SQ2PI, r"$dS=\sqrt2\,\rho\,d\rho d\varphi$:$\rho$ を忘れていないか。"),
             (val / 2, SQ2PI, r"$\varphi$ の範囲は $0\le\varphi\le2\pi$。"),
             (2 * val, PI, r"$\lvert\vec r_\rho\times\vec r_\varphi\rvert=\sqrt{\rho^2+\rho^2}=\sqrt2\,\rho$($2\rho$ ではない)。"),
             (-val, SQ2PI, "符号を確かめよう。")]
    ftex = comb([(be, "z"), (ga, g)], al)
    return Problem("スカラー場の面積分(円錐面)", "基本",
                   rf"{st_} は {par} と表せる。面積分 $\displaystyle\iint_S\left({ftex}\right)dS$ を求めよ。",
                   distinct(val, SQ2PI, cands),
                   hints=[r"$\vec r_\rho\times\vec r_\varphi=(-\rho\cos\varphi,\ -\rho\sin\varphi,\ \rho)$ より $dS=\sqrt2\,\rho\,d\rho d\varphi$。",
                          r"$S$ 上では $z=\rho$, $x^2+y^2=\rho^2$。"],
                   solution=[r"$dS=\sqrt2\,\rho\,d\rho d\varphi$, $S$ 上で $z=\rho$, $x^2+y^2=\rho^2$",
                             rf"$$\iint_S\left({ftex}\right)dS=\int_0^{{2\pi}}\!\!\int_0^{{{h}}}\left({comb([(be, r'\rho'), (ga, r'\rho^2')], al)}\right)\sqrt2\,\rho\,d\rho d\varphi={unit_tex(val, SQ2PI)}$$"],
                   meta=dict(st=st_, par=par, surf="cone", h=h, al=al, be=be, g=g, ga=ga, val=val, unit="sqrt2pi"), figure={"kind": "cone3d", "h": h})


def cone_flux_parts(rng):
    h, st_, par = cone_setup(rng)
    p, q, r = (rng.choice([0, 1, 2, -1, 3]) for _ in range(3))
    c = rng.choice([0, 1, 2, -1])
    val = F((2 * r - p - q) * h ** 3, 3) + F(c * h * h)
    if val == 0:
        raise Retry
    Ftex = r"\vec F=" + vec(comb([(p, "x")]), comb([(q, "y")]), comb([(r, "z")], c))
    N = vec(r"-\rho\cos\varphi", r"-\rho\sin\varphi", r"\rho")
    return h, st_, par, p, q, r, c, val, Ftex, N


def cone_dot(p, q, r, c):
    return comb([(-p, r"\rho^2\cos^2\varphi"), (-q, r"\rho^2\sin^2\varphi"), (r, r"\rho^2"), (c, r"\rho")])


def g_cone_flux(rng):
    h, st_, par, p, q, r, c, val, Ftex, N = cone_flux_parts(rng)
    sign_err = F((2 * r + p + q) * h ** 3, 3) + F(c * h * h)
    cos_err = F((2 * r - 2 * p - 2 * q) * h ** 3, 3) + F(c * h * h)
    cands = [(-val, PI, r"上向き($z$ 成分が正)の法線ベクトル $\vec r_\rho\times\vec r_\varphi=(-\rho\cos\varphi,\ -\rho\sin\varphi,\ \rho)$ を使う。"),
             (sign_err, PI, r"$\vec r_\rho\times\vec r_\varphi$ の $x,\ y$ 成分は負。符号を確かめよう。"),
             (cos_err, PI, r"$\int_0^{2\pi}\cos^2\varphi\,d\varphi=\pi$($2\pi$ ではない)。"),
             (val * 3, PI, r"$\int_0^h\rho^2\,d\rho=\dfrac{h^3}{3}$ を確かめよう。")]
    return Problem("ベクトル場の面積分(円錐面)", "標準",
                   rf"{st_} は {par} と表せる。${Ftex}$ のとき, $\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ。ただし $\vec n$ は $z$ 成分が正の単位法線ベクトルとする。",
                   distinct(val, PI, cands),
                   hints=[rf"$\vec r_\rho\times\vec r_\varphi={N}$($z$ 成分が正)。", r"$\vec n\,dS=(\vec r_\rho\times\vec r_\varphi)\,d\rho d\varphi$。$S$ 上で $x=\rho\cos\varphi,\ y=\rho\sin\varphi,\ z=\rho$。"],
                   solution=[rf"$\vec n\,dS={N}\,d\rho d\varphi$",
                             rf"$\vec F\cdot(\vec r_\rho\times\vec r_\varphi)={cone_dot(p, q, r, c)}$",
                             rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{2\pi}}\!\!\int_0^{{{h}}}\left({cone_dot(p, q, r, c)}\right)d\rho d\varphi={unit_tex(val, PI)}$$"],
                   meta=dict(st=st_, par=par, surf="cone", h=h, F=(p, q, r, c), val=val, unit="pi"), figure={"kind": "cone3d", "h": h})


def guided_cone_flux(rng):
    while True:
        try:
            h, st_, par, p, q, r, c, val, Ftex, N = cone_flux_parts(rng)
            break
        except Retry:
            continue
    return ExamItem("ベクトル場の面積分(円錐面)",
                    rf"{st_} は {par} と表せる. ${Ftex}$ とし, $\vec n$ を $z$ 成分が正の単位法線ベクトルとする. 次の問いに答えよ.",
                    [Part(r"$\vec r_\rho\times\vec r_\varphi$ を求めよ.", N, [rf"$\vec r_\rho\times\vec r_\varphi={N}$"]),
                     Part(r"$\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ.", unit_tex(val, PI),
                          [r"$\vec n\,dS=(\vec r_\rho\times\vec r_\varphi)\,d\rho d\varphi$ を使う。",
                           rf"$\vec F\cdot(\vec r_\rho\times\vec r_\varphi)={cone_dot(p, q, r, c)}$",
                           rf"$$\iint_S\vec F\cdot\vec n\,dS=\int_0^{{2\pi}}\!\!\int_0^{{{h}}}\left({cone_dot(p, q, r, c)}\right)d\rho d\varphi={unit_tex(val, PI)}$$"])],
                    meta=dict(st=st_, par=par, surf="cone", h=h, F=(p, q, r, c), val=val, unit="pi"), figure={"kind": "cone3d", "h": h})


# ============================================================
# トーラス面
# ============================================================
TORI = [(2, 1), (3, 1), (3, 2), (4, 1)]


def torus_setup(rng):
    R, r = rng.choice(TORI)
    st_ = rf"トーラス面 $S:\ \left(\sqrt{{x^2+y^2}}-{R}\right)^2+z^2={r * r}$"
    rr = "" if r == 1 else str(r)
    A = rf"({R}+{rr}\cos v)"
    par = rf"$\vec r(u,v)={vec(rf'{A}\cos u', rf'{A}\sin u', rf'{rr}\sin v')}$($0\le u\le2\pi,\ 0\le v\le2\pi$)"
    return R, r, st_, par


def torus_ints(R, r):
    """π² の係数:1, z², √(x²+y²)"""
    return {"1": F(4 * R * r), "z^2": F(2 * R * r ** 3), "rho": F(2 * r * (2 * R * R + r * r))}


def g_torus_scalar(rng):
    R, r, st_, par = torus_setup(rng)
    al, be, ga = rng.choice([0, 1, 2, -1]), rng.choice([0, 1, 2, -1, 3]), rng.choice([0, 1, -1, 2])
    I = torus_ints(R, r)
    val = al * I["1"] + be * I["z^2"] + ga * I["rho"]
    if val == 0 or (al, be, ga) == (0, 0, 0):
        raise Retry
    J1 = {"1": F(4 * r), "z^2": F(2 * r ** 3), "rho": F(4 * R * r)}      # dS = r du dv とした
    swap = torus_ints(r, R)
    cands = [(al * J1["1"] + be * J1["z^2"] + ga * J1["rho"], PI2, r"$\lvert\vec r_u\times\vec r_v\rvert=r(R+r\cos v)$:$R+r\cos v$ を忘れていないか。"),
             (al * swap["1"] + be * swap["z^2"] + ga * swap["rho"], PI2, "$R$(中心の円の半径)と $r$(管の半径)を取り違えていないか。"),
             (val / 2, PI2, r"$u,\ v$ の範囲はどちらも $0$ から $2\pi$。"),
             (2 * val, PI2, r"$\int_0^{2\pi}\sin^2v\,dv=\pi$ を確かめよう。"),
             (-val, PI2, "符号を確かめよう。")]
    ftex = comb([(be, "z^2"), (ga, r"\sqrt{x^2+y^2}")], al)
    rr = "" if r == 1 else str(r)
    fpar = comb([(be * r * r, r"\sin^2v"), (ga, rf"{R}+{rr}\cos v")], al)
    return Problem("スカラー場の面積分(トーラス面)", "標準",
                   rf"{st_} は {par} と表せる。面積分 $\displaystyle\iint_S\left({ftex}\right)dS$ を求めよ。",
                   distinct(val, PI2, cands),
                   hints=[r"$\vec r_u\times\vec r_v=r(R+r\cos v)(\cos u\cos v,\ \sin u\cos v,\ \sin v)$ より $dS=r(R+r\cos v)\,du\,dv$。",
                          r"$S$ 上で $\sqrt{x^2+y^2}=R+r\cos v$, $z=r\sin v$。$\int_0^{2\pi}\cos v\,dv=0$, $\int_0^{2\pi}\cos^2v\,dv=\pi$。"],
                   solution=[rf"$\lvert\vec r_u\times\vec r_v\rvert={'' if r == 1 else r}({R}+{'' if r == 1 else r}\cos v)$ より $dS={'' if r == 1 else r}({R}+{'' if r == 1 else r}\cos v)\,du\,dv$",
                             rf"$S$ 上で ${ftex}={fpar}$",
                             rf"$$\iint_S\left({ftex}\right)dS=\int_0^{{2\pi}}\!\!\int_0^{{2\pi}}\left({fpar}\right){'' if r == 1 else r}({R}+{'' if r == 1 else r}\cos v)\,du\,dv={unit_tex(val, PI2)}$$"],
                   meta=dict(st=st_, par=par, surf="torus", R=R, r=r, al=al, be=be, ga=ga, val=val, unit="pi2"), figure={"kind": "torus3d", "R": R, "r": r})


def torus_flux_parts(rng):
    R, r, st_, par = torus_setup(rng)
    p, q, s = (rng.choice([0, 1, 2, -1, 3]) for _ in range(3))
    d1, d3 = rng.choice([0, 0, 1, 2]), rng.choice([0, 1, -1])
    if p + q + s == 0:
        raise Retry
    val = F(2 * R * r * r * (p + q + s))
    Ftex = r"\vec F=" + vec(comb([(p, "x")], d1), comb([(q, "y")]), comb([(s, "z")], d3))
    rr = "" if r == 1 else str(r)
    N = rf"{rr}({R}+{rr}\cos v)" + vec(r"\cos u\cos v", r"\sin u\cos v", r"\sin v")
    return R, r, st_, par, p, q, s, d1, d3, val, Ftex, N


def g_torus_flux(rng):
    R, r, st_, par, p, q, s, d1, d3, val, Ftex, N = torus_flux_parts(rng)
    cands = [(-val, PI2, "外向きの法線ベクトルを使う。"),
             (F(r * r * (p + q + 2 * s)), PI2, r"$\vec r_u\times\vec r_v=r(R+r\cos v)(\cdots)$:$R+r\cos v$ を忘れていないか。"),
             (F(2 * R * r * (p + q + s)), PI2, r"$\vec r_u\times\vec r_v$ の大きさは $r(R+r\cos v)$。$r$ を1つ落としていないか。"),
             (F(2 * r * R * R * (p + q + s)), PI2, "$R$ と $r$ を取り違えていないか。"),
             (val / 2, PI2, r"$u,\ v$ の範囲はどちらも $0$ から $2\pi$。")]
    return Problem("ベクトル場の面積分(トーラス面)", "標準",
                   rf"{st_} は {par} と表せる。${Ftex}$ のとき, $\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ。ただし $\vec n$ は外向きの単位法線ベクトルとする。",
                   distinct(val, PI2, cands),
                   hints=[rf"$\vec r_u\times\vec r_v={N}$(外向き)。",
                          r"トーラス面は閉曲面なので, ガウスの発散定理で $\iiint\nabla\cdot\vec F\,dV$ としてもよい(トーラスの体積は $2\pi^2Rr^2$)。"],
                   solution=[rf"$\vec n\,dS=(\vec r_u\times\vec r_v)\,du\,dv$, $\vec r_u\times\vec r_v={N}$",
                             rf"$$\iint_S\vec F\cdot\vec n\,dS={unit_tex(val, PI2)}$$",
                             rf"(確かめ:$\nabla\cdot\vec F={p + q + s}$, 体積 $2\pi^2\cdot{R}\cdot{r * r}$ より同じ値。)"],
                   meta=dict(st=st_, par=par, surf="torus", R=R, r=r, F=(p, q, s, d1, d3), val=val, unit="pi2"), figure={"kind": "torus3d", "R": R, "r": r})


def guided_torus_flux(rng):
    while True:
        try:
            R, r, st_, par, p, q, s, d1, d3, val, Ftex, N = torus_flux_parts(rng)
            break
        except Retry:
            continue
    return ExamItem("ベクトル場の面積分(トーラス面)",
                    rf"{st_} は {par} と表せる. ${Ftex}$ とし, $\vec n$ を外向きの単位法線ベクトルとする. 次の問いに答えよ.",
                    [Part(r"$\vec r_u\times\vec r_v$ を求めよ.", N, [rf"$\vec r_u\times\vec r_v={N}$(外向き)"]),
                     Part(r"$\displaystyle\iint_S\vec F\cdot\vec n\,dS$ を求めよ.", unit_tex(val, PI2),
                          [r"$\vec n\,dS=(\vec r_u\times\vec r_v)\,du\,dv$ を使う(トーラス面は閉曲面なので, ガウスの発散定理を使ってもよい)。",
                           rf"$\nabla\cdot\vec F={p + q + s}$, トーラスの体積は $2\pi^2Rr^2=2\pi^2\cdot{R}\cdot{r * r}$ なので",
                           rf"$$\iint_S\vec F\cdot\vec n\,dS={unit_tex(val, PI2)}$$"])],
                    meta=dict(st=st_, par=par, surf="torus", R=R, r=r, F=(p, q, s, d1, d3), val=val, unit="pi2"), figure={"kind": "torus3d", "R": R, "r": r})


# ============================================================
# パラメータ表示を学生が作る形(問題文にパラメータ表示を書かない)
# ============================================================
PAR_VARS = {"sphere": (r"\theta", r"\varphi"), "cyl": (r"\varphi", "z"), "cone": (r"\rho", r"\varphi"), "torus": ("u", "v")}
SURF_HINT = {"sphere": r"球面は球座標の角 $\theta$($z$ 軸からの角)と $\varphi$ を使って表す。",
             "cyl": r"円柱面は角 $\varphi$ と高さ $z$ を使って表す。",
             "cone": r"円錐面は $xy$ 平面での極座標 $\rho,\ \varphi$ を使って表す($z=\rho$)。",
             "torus": r"トーラス面は, $z$ 軸のまわりの角 $u$ と, 管の断面の円の角 $v$ を使って表す。"}


def par_tex(par):
    r"""「$\vec r(...)=...$($範囲$)」→ 数式だけの TeX"""
    m = re.fullmatch(r"\$(.+?)\$[(（]\$(.+?)\$[)）]", par.strip())
    return m.group(1) + r",\quad " + m.group(2)


def ds_tex(m):
    """面積要素 dS の TeX"""
    s = m["surf"]
    if s == "sphere":
        return rf"dS={m['a'] ** 2 if m['a'] > 1 else ''}\sin\theta\,d\theta d\varphi"
    if s == "cyl":
        return rf"dS={m['a'] if m['a'] > 1 else ''}\,d\varphi dz"
    if s == "cone":
        return r"dS=\sqrt2\,\rho\,d\rho d\varphi"
    rr = "" if m["r"] == 1 else str(m["r"])
    return rf"dS={rr}({m['R']}+{rr}\cos v)\,du\,dv"


def cross_name(m):
    u, v = PAR_VARS[m["surf"]]
    return rf"\vec r_{{{u}}}\times\vec r_{{{v}}}"


def own_param(gen):
    """パラメータ表示つきの問題 → パラメータ表示を自分で作る問題"""
    def g(rng):
        p = gen(rng)
        m = p.meta
        old = f"{m['st']} は {m['par']} と表せる。"
        if old not in p.statement:
            raise RuntimeError("問題文の形が想定と違う")
        p.statement = p.statement.replace(old, f"{m['st']} とする。", 1)
        p.title = p.title.replace(")", "・パラメータ表示を作る)")
        p.level = "標準"
        p.hints = [SURF_HINT[m["surf"]], rf"例えば {m['par']} と表せる。"] + p.hints
        p.solution = [rf"$S$ のパラメータ表示の例:{m['par']}(別の表示でもよい)"] + p.solution
        m["own"] = True
        return p
    return g


def own_scalar_guided(gen):
    """スカラー場:(1) パラメータ表示と dS → (2) 面積分"""
    def g(rng):
        while True:
            try:
                p = gen(rng)
                break
            except Retry:
                continue
        m = p.meta
        ftex = re.search(r"\\iint_S\\left\((.+)\\right\)dS", p.statement).group(1)
        ok = [c.tex for c in p.choices if c.correct][0]
        return ExamItem(p.title.replace(")", "・パラメータ表示を作る)"), f"{m['st']} とする. 次の問いに答えよ.",
                        [Part(r"$S$ のパラメータ表示を, パラメータの範囲も含めて1つ求めよ. また, それを用いて面積要素 $dS$ を求めよ.",
                              par_tex(m["par"]) + r",\quad " + ds_tex(m),
                              [rf"パラメータ表示の例:{m['par']}", rf"$\lvert {cross_name(m)}\rvert$ を計算して ${ds_tex(m)}$", "(パラメータ表示は1つとは限らない。別の表示でも, 範囲と面積要素・法線の向きが正しければよい)"]),
                         Part(rf"面積分 $\displaystyle\iint_S\left({ftex}\right)dS$ を求めよ.", ok, p.solution[1:])],
                        meta=dict(m, own=True), figure=p.figure)
    return g


def own_flux_guided(guided):
    """ベクトル場:(1) パラメータ表示と r_u × r_v → (2) 流束"""
    def g(rng):
        it = guided(rng)
        m = it.meta
        old = f"{m['st']} は {m['par']} と表せる."
        if old not in it.intro:
            raise RuntimeError("問題文の形が想定と違う")
        it.intro = it.intro.replace(old, f"{m['st']} とする.", 1)
        it.title = it.title.replace(")", "・パラメータ表示を作る)")
        p1 = it.parts[0]
        it.parts[0] = Part(rf"$S$ のパラメータ表示を, パラメータの範囲も含めて1つ求めよ. また, それを用いて ${cross_name(m)}$ を求めよ"
                           + ("($z$ 成分が正の向き)." if m["surf"] == "cone" else "(外向き)."),
                           par_tex(m["par"]) + r",\quad " + cross_name(m) + "=" + p1.answer,
                           [rf"パラメータ表示の例:{m['par']}"] + list(p1.solution) + ["(パラメータ表示は1つとは限らない。別の表示でも, 範囲と面積要素・法線の向きが正しければよい)"], points=p1.points)
        it.meta = dict(m, own=True)
        return it
    return g


REGISTRY = [
    ProblemType("ssurf_sph", "スカラー場の面積分(球面・パラメータ表示つき)", "基本", g_sph_scalar),
    ProblemType("ssurf_cyl", "スカラー場の面積分(円柱面・パラメータ表示つき)", "基本", g_cyl_scalar),
    ProblemType("ssurf_cone", "スカラー場の面積分(円錐面・パラメータ表示つき)", "基本", g_cone_scalar),
    ProblemType("ssurf_torus", "スカラー場の面積分(トーラス面・パラメータ表示つき)", "標準", g_torus_scalar),
    ProblemType("flux_sph", "ベクトル場の面積分(球面・パラメータ表示つき)", "標準", g_sph_flux, guided=guided_sph_flux),
    ProblemType("flux_cyl", "ベクトル場の面積分(円柱面・パラメータ表示つき)", "標準", g_cyl_flux, guided=guided_cyl_flux),
    ProblemType("flux_cone", "ベクトル場の面積分(円錐面・パラメータ表示つき)", "標準", g_cone_flux, guided=guided_cone_flux),
    ProblemType("flux_torus", "ベクトル場の面積分(トーラス面・パラメータ表示つき)", "標準", g_torus_flux, guided=guided_torus_flux),
    # パラメータ表示を学生が作る形(同じ場・同じ答え。問題文にパラメータ表示を書かない)
    ProblemType("ssurf_sph_own", "スカラー場の面積分(球面・パラメータ表示を作る)", "標準", own_param(g_sph_scalar), guided=own_scalar_guided(g_sph_scalar)),
    ProblemType("ssurf_cyl_own", "スカラー場の面積分(円柱面・パラメータ表示を作る)", "標準", own_param(g_cyl_scalar), guided=own_scalar_guided(g_cyl_scalar)),
    ProblemType("ssurf_cone_own", "スカラー場の面積分(円錐面・パラメータ表示を作る)", "標準", own_param(g_cone_scalar), guided=own_scalar_guided(g_cone_scalar)),
    ProblemType("ssurf_torus_own", "スカラー場の面積分(トーラス面・パラメータ表示を作る)", "標準", own_param(g_torus_scalar), guided=own_scalar_guided(g_torus_scalar)),
    ProblemType("flux_sph_own", "ベクトル場の面積分(球面・パラメータ表示を作る)", "標準", own_param(g_sph_flux), guided=own_flux_guided(guided_sph_flux)),
    ProblemType("flux_cyl_own", "ベクトル場の面積分(円柱面・パラメータ表示を作る)", "標準", own_param(g_cyl_flux), guided=own_flux_guided(guided_cyl_flux)),
    ProblemType("flux_cone_own", "ベクトル場の面積分(円錐面・パラメータ表示を作る)", "標準", own_param(g_cone_flux), guided=own_flux_guided(guided_cone_flux)),
    ProblemType("flux_torus_own", "ベクトル場の面積分(トーラス面・パラメータ表示を作る)", "標準", own_param(g_torus_flux), guided=own_flux_guided(guided_torus_flux)),
]
GUIDED_NAMES = {"flux_sph": "法線ベクトル r_θ × r_φ → 流束(球面・パラメータ表示つき)", "flux_cyl": "法線ベクトル r_φ × r_z → 流束(円柱面・パラメータ表示つき)",
                "flux_cone": "法線ベクトル r_ρ × r_φ → 流束(円錐面・パラメータ表示つき)", "flux_torus": "法線ベクトル r_u × r_v → 流束(トーラス面・パラメータ表示つき)",
                "ssurf_sph_own": "パラメータ表示と dS → 面積分(球面)", "ssurf_cyl_own": "パラメータ表示と dS → 面積分(円柱面)",
                "ssurf_cone_own": "パラメータ表示と dS → 面積分(円錐面)", "ssurf_torus_own": "パラメータ表示と dS → 面積分(トーラス面)",
                "flux_sph_own": "パラメータ表示と法線ベクトル → 流束(球面)", "flux_cyl_own": "パラメータ表示と法線ベクトル → 流束(円柱面)",
                "flux_cone_own": "パラメータ表示と法線ベクトル → 流束(円錐面)", "flux_torus_own": "パラメータ表示と法線ベクトル → 流束(トーラス面)"}
