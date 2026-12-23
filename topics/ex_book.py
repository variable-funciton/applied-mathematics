"""応用の題材の演習(工学系の書籍を参考にした型):各章の演習に加える

  複素関数 第1章:交流回路の複素インピーダンス, 複素速度ポテンシャル(円柱まわりの流れ)
  ベクトル解析 第2章:流れの速度場(非圧縮・渦なし・速度ポテンシャル), 電位と電場
  ラプラス変換 第2章:ばねの減衰振動・RLC 回路(直流電源)の初期値問題
  偏微分方程式 0. 変数分離法:1階偏微分方程式の特性曲線法, 固有値問題(y'' + λy = 0 と境界条件)

書籍の問題・数値は写さず, 題材の目安にだけ使った。単元外の定義(複素インピーダンス, 非圧縮性, 特性曲線など)は問題文で説明する。
各選択肢の value・meta は自動テスト用。
"""
import math
from fractions import Fraction

from topics.ex_core import Choice, Problem, ProblemType, Retry, sqrt_parts, tex_frac_root, tex_fr

F = Fraction


# ------------------------------------------------------------
# 共通の部品
# ------------------------------------------------------------
def distinct(ok, cands):
    """正解と誤答(TeX, 指摘)から4つの異なる選択肢を作る"""
    choices = [Choice(ok, True, value=ok)]
    for t, why in cands:
        if all(c.tex != t for c in choices) and len(choices) < 4:
            choices.append(Choice(t, why=why, value=t))
    if len(choices) < 4:
        raise Retry
    return choices


def dfr(v):
    """分数(\\dfrac)"""
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    return ("-" if v < 0 else "") + rf"\dfrac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def ctex(c, body):
    """係数 c と本体(1 は省略)"""
    c = F(c)
    if body == "":
        return dfr(c)
    if c == 1:
        return body
    if c == -1:
        return "-" + body
    return dfr(c) + body


def plus(terms):
    """[(係数, 本体)] を + / - でつなぐ"""
    out = ""
    for c, b in terms:
        c = F(c)
        if c == 0:
            continue
        t = ctex(abs(c), b)
        out += (("-" if c < 0 else "") + t) if not out else ((" - " if c < 0 else " + ") + t)
    return out or "0"


def par(v):
    v = F(v)
    return rf"\left({dfr(v)}\right)" if v < 0 else dfr(v)


def vt(v):
    return r"\left(" + r",\ ".join(dfr(c) for c in v) + r"\right)"


def dm(s):
    return rf"$${s}$$"


def mk(title, level, st, ok, cands, hints, sol, meta):
    return Problem(title, level, st, distinct(ok, cands), hints=hints, solution=sol, meta=meta)


# ------------------------------------------------------------
# 複素関数:交流回路の複素インピーダンス
# ------------------------------------------------------------
IMP = [(3, 4), (4, 3), (6, 8), (8, 6), (5, 12), (12, 5), (8, 15), (1, 1), (1, 3)]


def root_tex(n):
    k, m = sqrt_parts(n)
    return str(k) if m == 1 else (str(k) if k != 1 else "") + rf"\sqrt{{{m}}}"


def g_impedance(rng):
    Rr, X = rng.choice(IMP)
    X *= rng.choice([1, -1])
    XC = rng.choice([2, 4, 5, 10, 20])
    XL = XC + X
    if XL <= 0:
        raise Retry
    w = rng.choice([50, 100, 200])
    L, C = F(XL, w), F(1, w * XC)
    V0 = rng.choice([10, 20, 50, 100])
    n = Rr * Rr + X * X
    Zabs, I0 = root_tex(n), tex_frac_root(V0, n, n)
    Zt = plus([(Rr, ""), (X, "i")])
    st = (rf"抵抗 $R={Rr}\ \Omega$, 自己インダクタンス $L={dfr(L)}\ \mathrm{{H}}$ のコイル, 電気容量 $C={dfr(C)}\ \mathrm{{F}}$ のコンデンサーを直列につなぎ, "
          rf"角周波数 $\omega={w}\ \mathrm{{rad/s}}$, 振幅 ${V0}\ \mathrm{{V}}$ の交流電圧をかけた. "
          r"交流回路では, 抵抗を $R$, コイルを $i\omega L$, コンデンサーを $\dfrac{1}{i\omega C}=-\dfrac{i}{\omega C}$ という複素数で表すと, 直列回路全体は"
          + dm(r"Z=R+i\left(\omega L-\dfrac{1}{\omega C}\right)")
          + rf"(複素インピーダンス)となり, 電流の振幅は $I_0=\dfrac{{{V0}}}{{|Z|}}$ で求められる. $Z$, $|Z|$, $I_0$ を求めよ.")
    ok = rf"Z={Zt},\ |Z|={Zabs},\ I_0={I0}"
    nw = Rr * Rr + (XL + XC) ** 2
    cands = [(rf"Z={plus([(Rr, ''), (XL + XC, 'i')])},\ |Z|={root_tex(nw)},\ I_0={tex_frac_root(V0, nw, nw)}",
              r"コンデンサーは $-\dfrac{i}{\omega C}$ なので, $\omega L$ から $\dfrac{1}{\omega C}$ を引く(足さない)."),
             (rf"Z={Zt},\ |Z|={Rr + abs(X)},\ I_0={tex_fr(F(V0, Rr + abs(X)))}",
              r"$|a+bi|$ は $|a|+|b|$ ではなく $\sqrt{a^2+b^2}$."),
             (rf"Z={plus([(Rr, ''), (-X, 'i')])},\ |Z|={Zabs},\ I_0={I0}",
              r"虚部は $\omega L-\dfrac{1}{\omega C}$ (コイルが正, コンデンサーが負). 符号を逆にしていないか.")]
    sol = [rf"$\omega L={w}\times{dfr(L)}={XL}$, $\dfrac{{1}}{{\omega C}}=\dfrac{{1}}{{{w}\times{dfr(C)}}}={XC}$.",
           rf"$Z={Rr}+i({XL}-{XC})={Zt}$.",
           r"複素数 $a+bi$ の絶対値は $\sqrt{a^2+b^2}$ なので" + dm(rf"|Z|=\sqrt{{{Rr}^2+{par(X)}^2}}=\sqrt{{{n}}}" + ("" if Zabs == rf"\sqrt{{{n}}}" else f"={Zabs}")),
           rf"$I_0=\dfrac{{{V0}}}{{{Zabs}}}={I0}$."]
    return mk("交流回路の複素インピーダンス", "基本", st, ok, cands, [r"$\omega L$ と $\dfrac{1}{\omega C}$ を先に数値で求める."], sol,
              {"R": Rr, "XL": XL, "XC": XC, "V0": V0})


# ------------------------------------------------------------
# 複素関数:複素速度ポテンシャル(円柱まわりの流れ)
# ------------------------------------------------------------
def cdiv(a, b):
    d = b[0] * b[0] + b[1] * b[1]
    return ((a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d)


def cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def cz(z):
    return plus([(z[0], ""), (z[1], "i")])


def g_cflow(rng):
    U, a = rng.choice([1, 2, 3]), rng.choice([1, 2])
    z0 = rng.choice([(F(0), F(2 * a)), (F(2 * a), F(0)), (F(a), F(a)), (F(0), F(3 * a)), (F(-a), F(a)), (F(3 * a), F(0))])
    z2 = cmul(z0, z0)
    q = cdiv((F(a * a), F(0)), z2)
    dw = (U * (1 - q[0]), -U * q[1])
    u, v = dw[0], -dw[1]
    a2 = a * a
    Ut = "" if U == 1 else str(U)
    wexpr = rf"{Ut}\left(z+\dfrac{{{a2}}}{{z}}\right)"
    dwexpr = rf"{Ut}\left(1-\dfrac{{{a2}}}{{z^2}}\right)"
    st = (r"平面上の流体の流れは, 複素数 $z=x+iy$ の正則関数 $w(z)$ (複素速度ポテンシャル)で表せることがある. このとき $w$ の導関数を"
          + dm(r"\dfrac{dw}{dz}=u-iv")
          + rf"と表すと, 点 $z$ での流れの速度は $(u,\ v)$ となる(虚部の符号が逆になることに注意). "
          rf"$w={wexpr}$ は, 速さ ${U}$ の一様な流れの中に半径 ${a}$ の円柱を置いたときの流れを表す. "
          rf"(1) 点 $z={cz(z0)}$ での速度 $(u,\ v)$ を求めよ. (2) 速度が $0$ になる点(よどみ点)を求めよ.")
    ok = rf"(u,\ v)={vt([u, v])},\ z=\pm {a}"
    ai = f"{a}i" if a != 1 else "i"
    cands = [(rf"(u,\ v)={vt([u, -v])},\ z=\pm {a}", r"$\dfrac{dw}{dz}=u-iv$ なので, 虚部の符号を変えたものが $v$."),
             (rf"(u,\ v)={vt([U * (1 + q[0]), v])},\ z=\pm {a}", r"$\left(\dfrac{a^2}{z}\right)'=-\dfrac{a^2}{z^2}$. 微分で符号が変わる."),
             (rf"(u,\ v)={vt([u, v])},\ z=\pm {ai}", r"$1-\dfrac{a^2}{z^2}=0$ より $z^2=a^2$. $z^2=-a^2$ ではない."),
             (rf"(u,\ v)={vt([U * (1 + q[0]), U * q[1]])},\ z=\pm {ai}", r"微分の符号と, よどみ点の方程式 $z^2=a^2$ を確かめよう.")]
    sol = [rf"$z+{a2}z^{{-1}}$ を微分すると $1-{a2}z^{{-2}}$ なので" + dm(rf"\dfrac{{dw}}{{dz}}={dwexpr}"),
           rf"(1) $z={cz(z0)}$ のとき $z^2={cz(z2)}$, $\dfrac{{{a2}}}{{z^2}}={cz(q)}$"
           + (r" (分母が虚数のときは分母と分子に共役な複素数をかけて実数にする)" if z2[1] != 0 else "") + ".",
           rf"よって $\dfrac{{dw}}{{dz}}={Ut}\left(1-\left({cz(q)}\right)\right)={cz(dw)}$.",
           rf"これが $u-iv$ なので, 実部から $u={tex_fr(u)}$, 虚部から $-v={tex_fr(dw[1])}$ すなわち $v={tex_fr(v)}$.",
           rf"(2) $1-\dfrac{{{a2}}}{{z^2}}=0$ より $z^2={a2}$, $z=\pm {a}$ (円柱の前後の2点で, 流れがぶつかって止まる)."]
    return mk("複素速度ポテンシャル(円柱まわりの流れ)", "標準", st, ok, cands, [r"$\dfrac{dw}{dz}=u-iv$ の虚部は $-v$."], sol,
              {"U": U, "a": a, "z0": z0, "uv": (u, v)})


# ------------------------------------------------------------
# ベクトル解析:流れの速度場・電位と電場
# ------------------------------------------------------------
def g_flow(rng):
    al, be, ga = rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(-3, 3)
    de = rng.choice([0, 0, rng.randint(-3, 3)])
    if be == 0 or al == 0:
        raise Retry
    v = [plus([(al, "x"), (be, "y")]), plus([(be, "x"), (ga, "y")]), plus([(de, "z")])]
    div = al + ga + de
    phi = plus([(F(al, 2), "x^2"), (be, "xy"), (F(ga, 2), "y^2"), (F(de, 2), "z^2")])
    st = (r"流体の各点の速度を表すベクトル場 $\vec v$ について, $\nabla\cdot\vec v=0$ のとき流れは非圧縮性(流体の体積が変わらない), "
          r"$\nabla\times\vec v=\vec 0$ のとき渦なしという. 渦なしの流れには $\vec v=\nabla\varphi$ となるスカラー場 $\varphi$ (速度ポテンシャル)がある. "
          + dm(rf"\vec v=\left({v[0]},\ {v[1]},\ {v[2]}\right)")
          + r"について, $\nabla\times\vec v=\vec 0$ (渦なし)であることを確かめ, $\nabla\cdot\vec v$ と, $\varphi(0,0,0)=0$ となる速度ポテンシャル $\varphi$ を求めよ. また, 非圧縮性かどうか答えよ.")
    inc = r"\text{非圧縮性}" if div == 0 else r"\text{非圧縮性でない}"
    ok = rf"\nabla\cdot\vec v={div},\ \varphi={phi}"
    phi2 = plus([(al, "x^2"), (be, "xy"), (ga, "y^2"), (de, "z^2")])
    phi3 = plus([(F(al, 2), "x^2"), (2 * be, "xy"), (F(ga, 2), "y^2"), (F(de, 2), "z^2")])
    d2 = div + (1 if div == 0 else -div)
    cands = [(rf"\nabla\cdot\vec v={div},\ \varphi={phi2}",
              r"$x$ で積分すると $\displaystyle\int ax\,dx=\frac{a}{2}x^2$. $\frac12$ を忘れていないか."),
             (rf"\nabla\cdot\vec v={div},\ \varphi={phi3}",
              r"$xy$ の項は $x$ で積分したときと $y$ で積分したときの両方に出るが, 同じ項なので1回だけ数える."),
             (rf"\nabla\cdot\vec v={d2},\ \varphi={phi}",
              r"$\nabla\cdot\vec v=\dfrac{\partial v_1}{\partial x}+\dfrac{\partial v_2}{\partial y}+\dfrac{\partial v_3}{\partial z}$ (各成分を自分の変数で微分).")]
    gyz = plus([(F(ga, 2), "y^2"), (F(de, 2), "z^2")])
    sol = [rf"$\nabla\cdot\vec v=\dfrac{{\partial v_1}}{{\partial x}}+\dfrac{{\partial v_2}}{{\partial y}}+\dfrac{{\partial v_3}}{{\partial z}}={al}+{par(ga)}+{par(de)}={div}$.",
           rf"$\nabla\times\vec v=\left(0-0,\ 0-0,\ {be}-{par(be)}\right)=\vec 0$ (渦なし).",
           rf"$\dfrac{{\partial\varphi}}{{\partial x}}={v[0]}$ を $x$ で積分すると $\varphi={plus([(F(al, 2), 'x^2'), (be, 'xy')])}+g(y,z)$.",
           rf"$\dfrac{{\partial\varphi}}{{\partial y}}={ctex(be, 'x')}+\dfrac{{\partial g}}{{\partial y}}$ が ${v[1]}$ に等しいので $\dfrac{{\partial g}}{{\partial y}}={plus([(ga, 'y')])}$, "
           rf"同様に $\dfrac{{\partial g}}{{\partial z}}={plus([(de, 'z')])}$. よって $g={gyz}$ ($\varphi(0,0,0)=0$ より定数は $0$).",
           rf"したがって $\varphi={phi}$. $\nabla\cdot\vec v{'=0' if div == 0 else r'\ne 0'}$ なので{'非圧縮性' if div == 0 else '非圧縮性でない'}."]
    p = mk("流れの速度場(非圧縮・渦なし・速度ポテンシャル)", "標準", st, ok, cands,
           [r"$\varphi$ は $x$ で積分してから, $y$, $z$ の条件で残りを決める."], sol, {"abgd": (al, be, ga, de)})
    p.exam_answer = rf"\nabla\times\vec v=\vec 0,\ \nabla\cdot\vec v={div},\ \varphi={phi},\ {inc}"
    return p


NORM_PTS = [(1, 2, 2, 3), (2, 1, 2, 3), (2, 2, 1, 3), (0, 3, 4, 5), (3, 0, 4, 5), (4, 3, 0, 5), (2, 3, 6, 7), (6, 2, 3, 7), (1, 4, 8, 9)]


def g_efield(rng):
    kind = rng.choice(["point", "poly"])
    if kind == "point":
        x0, y0, z0, r = rng.choice(NORM_PTS)
        s = [rng.choice([1, -1]) for _ in range(3)]
        P = [x0 * s[0], y0 * s[1], z0 * s[2]]
        k = rng.choice([1, 2, 3, 6])
        V = rf"V=\dfrac{{{k}}}{{\sqrt{{x^2+y^2+z^2}}}}"
        E = [F(k * c, r ** 3) for c in P]
        Ew = [F(k * c, r ** 2) for c in P]
        why_w = r"$(x^2+y^2+z^2)^{-\frac12}$ の微分は $-\frac12(x^2+y^2+z^2)^{-\frac32}\cdot 2x$. 分母は $r^3$ になる."
        sol = [rf"$V={k}(x^2+y^2+z^2)^{{-\frac12}}$ なので, 合成関数の微分より"
               + dm(rf"\dfrac{{\partial V}}{{\partial x}}={k}\cdot\left(-\dfrac12\right)(x^2+y^2+z^2)^{{-\frac32}}\cdot 2x=-\dfrac{{{k}x}}{{(x^2+y^2+z^2)^{{\frac32}}}}")
               + r"$y$, $z$ も同様.",
               rf"点 $\mathrm P$ では $x^2+y^2+z^2={r * r}$, $({r * r})^{{\frac32}}={r ** 3}$ なので $\nabla V=-\dfrac{{{k}}}{{{r ** 3}}}{vt(P)}$.",
               rf"$\vec E=-\nabla V={vt(E)}$."]
        ctx_ = r" (原点に置いた点電荷のつくる電位の形)"
    else:
        a, b, c = rng.choice([1, 2, -1, 3]), rng.choice([1, -1, 2]), rng.choice([1, 2, -2])
        P = [rng.randint(-2, 2) for _ in range(3)]
        V = "V=" + plus([(a, "x^2"), (b, "yz"), (c, "xz")])
        x, y, z = P
        grad = [2 * a * x + c * z, b * z, b * y + c * x]
        E = [F(-g) for g in grad]
        if all(e == 0 for e in E):
            raise Retry
        Ew = [F(-g) for g in [a * x + c * z, b * z, b * y + c * x]]
        why_w = r"$x^2$ を $x$ で偏微分すると $2x$. 係数 $2$ を忘れていないか."
        sol = [rf"$\dfrac{{\partial V}}{{\partial x}}={plus([(2 * a, 'x'), (c, 'z')])}$, $\dfrac{{\partial V}}{{\partial y}}={plus([(b, 'z')])}$, "
               rf"$\dfrac{{\partial V}}{{\partial z}}={plus([(b, 'y'), (c, 'x')])}$.",
               rf"点 $\mathrm P$ を代入すると $\nabla V={vt(grad)}$.",
               rf"$\vec E=-\nabla V={vt(E)}$."]
        ctx_ = ""
    st = (r"電場 $\vec E$ は電位 $V$ を使って" + dm(r"\vec E=-\nabla V=\left(-\dfrac{\partial V}{\partial x},\ -\dfrac{\partial V}{\partial y},\ -\dfrac{\partial V}{\partial z}\right)")
          + rf"と表される. 電位が" + dm(V) + rf"{ctx_.strip()}のとき, 点 $\mathrm P{vt(P)}$ での電場 $\vec E$ を求めよ.")
    ok = rf"\vec E={vt(E)}"
    cands = [(rf"\vec E={vt([-e for e in E])}", r"$\vec E=-\nabla V$. 最後にマイナスをつけるのを忘れていないか."),
             (rf"\vec E={vt(Ew)}", why_w),
             (rf"\vec E={vt([2 * e for e in E])}", "偏微分の係数を確かめよう.")]
    return mk("電位と電場(勾配)", "基本", st, ok, cands, [r"偏微分してから点の座標を代入し, 最後に符号を変える."], sol,
              {"kind": kind, "P": P, "E": E, "V": V})


# ------------------------------------------------------------
# ラプラス変換:ばねの減衰振動・RLC 回路(直流電源)
# ------------------------------------------------------------
def ex_t(c):
    c = F(c)
    return "e^{-t}" if c == 1 else rf"e^{{-{dfr(c)}t}}"


def g_lap_mech(rng):
    kind = rng.choice(["damped", "rlc"])
    if kind == "damped":
        gm, be, x0 = rng.choice([1, 2]), rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
        w2 = gm * gm + be * be
        c2 = F(gm * x0, be)
        bt = "t" if be == 1 else f"{be}t"
        e = ex_t(gm)
        x0t = "" if x0 == 1 else str(x0)
        st = (r"ばねにつけた質量 $1$ のおもりが, ばねの力(変位に比例)と速さに比例する抵抗力を受けて運動するとき, 変位 $x(t)$ は"
              + dm(rf"x''+{2 * gm}x'+{w2}x=0,\qquad x(0)={x0},\quad x'(0)=0")
              + r"を満たす. $\mathcal L[x(t)]=X(s)$ とおき, ラプラス変換を用いて $x(t)$ を求めよ.")
        ok = rf"x={e}\left({x0t}\cos {bt}+{dfr(c2) if c2 != 1 else ''}\sin {bt}\right)"
        cands = [(rf"x={e}\left({x0t}\cos {bt}-{dfr(c2) if c2 != 1 else ''}\sin {bt}\right)",
                  r"$X(s)$ の分子 $s+" + str(2 * gm) + r"$ を $(s+" + str(gm) + r")+" + str(gm) + r"$ と分ける. 残りの項の符号はプラス."),
                 (rf"x={x0t}{e}\cos {bt}", r"分子 $s+" + str(2 * gm) + r"$ は $s+" + str(gm) + r"$ だけではない. $\sin$ の項が残る."),
                 (rf"x=e^{{{'' if gm == 1 else gm}t}}\left({x0t}\cos {bt}+{dfr(c2) if c2 != 1 else ''}\sin {bt}\right)",
                  r"第1移動法則 $\mathcal L[e^{at}f(t)]=F(s-a)$. $(s+" + str(gm) + r")$ なら $e^{-" + ("" if gm == 1 else str(gm)) + r"t}$.")]
        sol = [r"$\mathcal L[x'']=s^2X-sx(0)-x'(0)$, $\mathcal L[x']=sX-x(0)$ より" + dm(rf"s^2X-{x0}s+{2 * gm}(sX-{x0})+{w2}X=0"),
               r"$X$ について解き, 分母を平方完成すると" + dm(rf"X=\dfrac{{{x0t}(s+{2 * gm})}}{{s^2+{2 * gm}s+{w2}}}=\dfrac{{{x0t}(s+{gm})+{x0 * gm}}}{{(s+{gm})^2+{be * be}}}"),
               r"$\mathcal L[e^{-at}\cos bt]=\dfrac{s+a}{(s+a)^2+b^2}$, $\mathcal L[e^{-at}\sin bt]=\dfrac{b}{(s+a)^2+b^2}$ を使うと"
               + dm(rf"X={x0t}\cdot\dfrac{{s+{gm}}}{{(s+{gm})^2+{be * be}}}+{dfr(c2)}\cdot\dfrac{{{be}}}{{(s+{gm})^2+{be * be}}}"),
               r"よって" + dm(ok) + r"(振幅がしだいに小さくなる減衰振動)."]
        meta = {"kind": kind, "g": gm, "b": be, "x0": x0}
    else:
        al, be = rng.sample([1, 2, 3, 4], 2)
        al, be = min(al, be), max(al, be)
        E = al * be * rng.choice([1, 2])
        A, B, C = F(E, al * be), F(E, al * (al - be)), F(E, be * (be - al))
        st = (r"抵抗・コイル・コンデンサーを直列につないだ回路に, 時刻 $t=0$ で一定の電圧をかけたとき, コンデンサーの電荷 $q(t)$ が"
              + dm(rf"q''+{al + be}q'+{al * be}q={E},\qquad q(0)=0,\quad q'(0)=0")
              + r"を満たすとする. $\mathcal L[q(t)]=Q(s)$ とおき, ラプラス変換を用いて $q(t)$ を求めよ.")
        ok = "q=" + plus([(A, ""), (B, ex_t(al)), (C, ex_t(be))])
        cands = [("q=" + plus([(A, ""), (-B, ex_t(al)), (-C, ex_t(be))]),
                  r"部分分数の係数の符号を確かめよう. $t=0$ で $q(0)=0$ になるはず."),
                 ("q=" + plus([(E, ""), (B, ex_t(al)), (C, ex_t(be))]), r"定数 $\dfrac{E}{s}$ の部分は $\dfrac{1}{s(s+a)(s+b)}$ の分解の係数をかけたもの. $E$ そのものではない."),
                 ("q=" + plus([(A, ""), (B, ex_t(be)), (C, ex_t(al))]), r"$\dfrac{1}{s+a}$ の逆変換は $e^{-at}$. 指数と係数の組を取り違えていないか.")]
        sol = [r"$q(0)=q'(0)=0$ なので $\mathcal L[q'']=s^2Q$, $\mathcal L[q']=sQ$. 右辺は $\mathcal L[" + str(E) + r"]=\dfrac{" + str(E) + r"}{s}$ より"
               + dm(rf"(s^2+{al + be}s+{al * be})Q=\dfrac{{{E}}}{{s}} $$ すなわち $$ Q=\dfrac{{{E}}}{{s(s+{al})(s+{be})}}"),
               r"部分分数に分解する(ヘヴィサイドの方法:分母の因数を隠して, その因数が $0$ になる $s$ を代入する)."
               + dm("Q=" + plus([(A, r"\dfrac{1}{s}"), (B, rf"\dfrac{{1}}{{s+{al}}}"), (C, rf"\dfrac{{1}}{{s+{be}}}")]).replace(r"}\dfrac{1}", r"}\cdot\dfrac{1}")),
               r"逆変換して" + dm(ok) + rf"($t\to\infty$ で $q\to{dfr(A)}$: コンデンサーが満たされた状態).",
               ]
        meta = {"kind": kind, "a": al, "b": be, "E": E}
    return mk("ばね・回路の初期値問題(ラプラス変換)", "標準", st, ok, cands,
              [r"$\mathcal L[x'']=s^2X-sx(0)-x'(0)$. 分母を平方完成するか, 部分分数に分ける."], sol, meta)


# ------------------------------------------------------------
# 偏微分方程式:特性曲線法・固有値問題
# ------------------------------------------------------------
FUN = [("x^2", lambda s: rf"\left({s}\right)^2"), (r"\sin x", lambda s: rf"\sin({s})"),
       ("e^{-x^2}", lambda s: rf"e^{{-\left({s}\right)^2}}"), (r"\dfrac{1}{1+x^2}", lambda s: rf"\dfrac{{1}}{{1+\left({s}\right)^2}}")]


def g_charac(rng):
    c = rng.choice([1, 2, 3, -1, -2])
    k = rng.choice([0, 0, 1, 2])
    fi = rng.randrange(len(FUN))
    fname, fsub = FUN[fi]
    arg, argw = plus([(1, "x"), (-c, "t")]), plus([(1, "x"), (c, "t")])
    lhs = rf"\dfrac{{\partial u}}{{\partial t}}{'+' if c > 0 else '-'}{'' if abs(c) == 1 else abs(c)}\dfrac{{\partial u}}{{\partial x}}"
    rhs = "0" if k == 0 else rf"-{'' if k == 1 else k}u"
    damp = "" if k == 0 else rf"e^{{-{'' if k == 1 else k}t}}"
    line = plus([(1, r"\xi"), (c, "t")])
    rhsU = rhs.replace("u", "U")
    st = (r"次の偏微分方程式を, 初期条件 $u(x,0)=" + fname + r"$ のもとで解く." + dm(rf"{lhs}={rhs}")
          + rf"$x$ 軸上の点 $\xi$ を出発して速度 ${c}$ で動く点 $x={line}$ の上で $U(t)=u({line},\ t)$ とおくと, 合成関数の微分により"
          + dm(rf"\dfrac{{dU}}{{dt}}=\dfrac{{\partial u}}{{\partial t}}+{par(c)}\dfrac{{\partial u}}{{\partial x}}={rhsU},\qquad U(0)=u(\xi,0)")
          + rf"となる(直線 $x={line}$ を特性曲線といい, この解き方を特性曲線法という). これを用いて $u(x,t)$ を求めよ.")
    ok = rf"u={damp}{fsub(arg)}"
    cands = [(rf"u={damp}{fsub(argw)}", rf"$x={line}$ を $\xi$ について解くと $\xi={arg}$. 符号に注意."),
             (rf"u={fsub(arg)}" if k else rf"u=e^{{-t}}{fsub(arg)}",
              r"特性曲線の上の常微分方程式 $\dfrac{dU}{dt}=" + rhsU + r"$ を解いた結果を確かめよう."),
             (rf"u={damp}{fname}" if damp else rf"u={fsub(plus([(1, 'x'), (-2 * c, 't')]))}",
              r"初期値 $u(\xi,0)$ の $\xi$ を, 点 $(x,t)$ を通る特性曲線の出発点 $\xi=" + arg + r"$ でおきかえる.")]
    fxi = fsub(r"\xi").replace(r"\left(\xi\right)", r"\xi")
    sol = [rf"特性曲線 $x={line}$ の上では" + dm(rf"\dfrac{{dU}}{{dt}}={rhsU}"),
           (r"よって $U$ は一定で" + dm(rf"U(t)=U(0)=u(\xi,0)={fxi}") if k == 0 else
            r"これは変数分離形で" + dm(rf"U(t)=U(0)e^{{-{'' if k == 1 else k}t}}={damp}{fxi}")),
           rf"点 $(x,t)$ を通る特性曲線の出発点は, $x={line}$ を $\xi$ について解いて $\xi={arg}$.",
           r"よって" + dm(rf"u(x,t)={damp}{fsub(arg)}") + rf"(確かめ: $t=0$ とすると $u(x,0)={fname}$ になる)."]
    return mk("1階偏微分方程式の特性曲線法", "標準", st, ok, cands,
              [r"特性曲線の上では $u$ は $t$ だけの関数として常微分方程式に従う. 最後に $\xi$ を $x$, $t$ で表す."], sol,
              {"c": c, "k": k, "fi": fi})


def g_sturm(rng):
    bc = rng.choice(["DD", "NN", "DN", "ND"])
    Lc = rng.choice([1, 2, 3, "pi"])
    Lt = r"\pi" if Lc == "pi" else str(Lc)
    cond = {"DD": rf"y(0)=0,\quad y({Lt})=0", "NN": rf"y'(0)=0,\quad y'({Lt})=0",
            "DN": rf"y(0)=0,\quad y'({Lt})=0", "ND": rf"y'(0)=0,\quad y({Lt})=0"}[bc]
    odd = bc in ("DN", "ND")

    def kn(o):
        if Lc == "pi":
            return r"\dfrac{2n-1}{2}" if o else "n"
        num, den = (r"(2n-1)\pi", 2 * Lc) if o else (r"n\pi", Lc)
        return rf"\dfrac{{{num}}}{{{den}}}" if den != 1 else num

    def kx(o):
        if Lc == "pi":
            return r"\dfrac{(2n-1)x}{2}" if o else "nx"
        num, den = (r"(2n-1)\pi x", 2 * Lc) if o else (r"n\pi x", Lc)
        return rf"\dfrac{{{num}}}{{{den}}}" if den != 1 else num

    def lam(o):
        k_ = kn(o)
        return r"\lambda_n=n^2" if k_ == "n" else rf"\lambda_n=\left({k_}\right)^2"
    fn = r"\sin" if bc in ("DD", "DN") else r"\cos"
    fn2 = r"\cos" if fn == r"\sin" else r"\sin"
    nr = r"n=1,2,3,\ldots"
    ok = rf"{lam(odd)},\ y_n={fn}{{\,}}{kx(odd)}"
    cands = [(rf"{lam(odd)},\ y_n={fn2}{{\,}}{kx(odd)}",
              r"1つ目の境界条件で $A$ と $B$ のどちらが $0$ になるかを確かめよう."),
             (rf"{lam(not odd)},\ y_n={fn}{{\,}}{kx(not odd)}",
              r"2つ目の条件で $0$ になるのが $\sin$ なら $k\ell=n\pi$, $\cos$ なら $k\ell=\dfrac{(2n-1)\pi}{2}$."),
             (rf"{lam(odd).replace('^2', '').replace(r'\left(', '').replace(r'\right)', '')},\ y_n={fn}{{\,}}{kx(odd)}",
              r"固有値は $\lambda=k^2$. $k$ そのものではない.")]
    st = (r"$\lambda>0$ とし, $\lambda=k^2\ (k>0)$ とおく. 微分方程式" + dm(r"y''+k^2y=0")
          + r"の一般解は $y=A\cos kx+B\sin kx$ ($A$, $B$ は任意定数)である. この解が境界条件" + dm(cond)
          + r"を満たすとき, $y=0$ 以外の解をもつのは $k$ がどのような値のときか. そのときの $\lambda=k^2$ の値 $\lambda_n$ (固有値)と, "
          r"解 $y_n$ (固有関数. 任意定数は $1$ とする)を $n$ ($n=1,2,3,\ldots$) を使って答えよ.")
    trig = r"\sin" if bc in ("DD", "NN") else r"\cos"
    kL = "k" if Lc == 1 else (r"k\pi" if Lc == "pi" else f"{Lc}k")
    first = {"D": r"$y(0)=A=0$", "N": r"$y'(0)=Bk=0$ で $k>0$ より $B=0$"}[bc[0]]
    rem = r"y=B\sin kx" if bc[0] == "D" else r"y=A\cos kx"
    second = {"DD": rf"y({Lt})=B\sin {kL}=0", "DN": rf"y'({Lt})=Bk\cos {kL}=0",
              "ND": rf"y({Lt})=A\cos {kL}=0", "NN": rf"y'({Lt})=-Ak\sin {kL}=0"}[bc]
    zeros = (r"$\sin\theta=0$ となるのは $\theta=n\pi$" if trig == r"\sin" else r"$\cos\theta=0$ となるのは $\theta=\dfrac{(2n-1)\pi}{2}$") + r" ($n$ は自然数, $\theta>0$)"
    sol = [r"一般解を微分すると" + dm(r"y'=-Ak\sin kx+Bk\cos kx"),
           rf"{first}. よって ${rem}$.",
           r"2つ目の境界条件から" + dm(second) + rf"$y=0$ 以外の解をもつには(${'B' if bc[0] == 'D' else 'A'}\ne 0$ なので) ${trig} {kL}=0$ でなければならない.",
           rf"{zeros} なので $k={kn(odd)}$.",
           r"よって" + dm(rf"{lam(odd)},\qquad y_n={fn}{{\,}}{kx(odd)}\qquad ({nr})")]
    return mk("固有値問題(y'' + λy = 0 と境界条件)", "標準", st, ok, cands,
              [r"1つ目の境界条件で $A$ か $B$ が $0$ になる. 残りの条件で $\sin$ か $\cos$ が $0$ になる $k$ を求める."], sol,
              {"bc": bc, "L": Lc})


# ------------------------------------------------------------
# 各章の演習に加える型(キーは bk_ で始める)
# ------------------------------------------------------------
CX1 = [ProblemType("bk_imp", "交流回路の複素インピーダンス", "基本", g_impedance),
       ProblemType("bk_cflow", "複素速度ポテンシャル(円柱まわりの流れ)", "標準", g_cflow)]
VEC2 = [ProblemType("bk_efield", "電位と電場(勾配)", "基本", g_efield),
        ProblemType("bk_flow", "流れの速度場(非圧縮・渦なし・速度ポテンシャル)", "標準", g_flow)]
LAP2 = [ProblemType("bk_lapmech", "ばね・回路の初期値問題(ラプラス変換)", "標準", g_lap_mech)]
PDE0 = [ProblemType("bk_charac", "1階偏微分方程式の特性曲線法", "標準", g_charac),
        ProblemType("bk_sturm", "固有値問題(y'' + λy = 0 と境界条件)", "標準", g_sturm)]
