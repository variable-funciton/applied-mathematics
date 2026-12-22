"""数学IV ラプラス変換 第2章 3+. 制御への応用:演習の問題生成

フィードバック結合, 最終値定理(とその条件), 定常偏差, 周波数応答(ゲインと位相),
ラウス表による安定判別, 安定になるゲインの範囲, ステップ応答からの伝達関数
"""
from fractions import Fraction

from topics.ex_core import Choice, ExamItem, Part, Problem, ProblemType, Retry, render, tex_fr, tex_frac_root

F = Fraction


def distinct(ok, cands):
    choices = [Choice(ok, True, value=ok)]
    for t, why in cands:
        if all(c.tex != t for c in choices) and len(choices) < 4:
            choices.append(Choice(t, why=why, value=t))
    if len(choices) < 4:
        raise Retry
    return choices


def lin(c):
    """s + c の TeX"""
    c = F(c)
    if c == 0:
        return "s"
    return f"s+{tex_fr(c)}" if c > 0 else f"s-{tex_fr(-c)}"


def frac(num, den_tex):
    return rf"\dfrac{{{tex_fr(num)}}}{{{den_tex}}}"


def poly(cs, var="s"):
    """係数(高次から)の多項式の TeX"""
    n = len(cs) - 1
    out = ""
    for k, a in enumerate(cs):
        a = F(a)
        p = n - k
        if a == 0:
            continue
        body = "" if p == 0 else (var if p == 1 else f"{var}^{p}")
        m = abs(a)
        coef = tex_fr(m) if (p == 0 or m != 1) else ""
        out += ("-" if a < 0 else ("+" if out else "")) + coef + body
    return out or "0"


def quad(a, b):
    """(s+a)(s+b) の TeX(a = b なら 2乗)"""
    return rf"\left({lin(a)}\right)^2" if a == b else rf"\left({lin(a)}\right)\left({lin(b)}\right)"


# ------------------------------------------------------------
# 基本:フィードバック結合
# ------------------------------------------------------------
def fb_data(rng):
    a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
    k, c = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3])
    return a, b, k, c


def g_fb(rng):
    a, b, k, c = fb_data(rng)
    ok = frac(k * a, lin(b + k * a * c))
    cands = [(frac(k * a, lin(b - k * a * c)), r"負帰還の分母は $1+GH$(正帰還なら $1-GH$)。"),
             (frac(k * a, lin(b + k * a)), r"帰還要素 $H(s)$ を掛け忘れていないか。分母は $1+kGH$。"),
             (frac(a, lin(b + k * a * c)), r"直列の比例ゲイン $k$ を分子に掛け忘れている。"),
             (frac(k * a * c, lin(b + k * a * c)), r"分子に $H$ はつかない。$\dfrac{Y}{R}=\dfrac{kG}{1+kGH}$。"),
             (frac(k * a, lin(b)), r"それは帰還をかける前の $kG(s)$ である。")]
    Gt = frac(a, lin(b))
    gain = "に" if k == 1 else f"の前に比例ゲイン ${k}$ を直列に置き, "
    return Problem("フィードバック結合", "基本",
                   rf"伝達要素 $G(s)={Gt}$ {gain}$H(s)={c}$ で負帰還をかける. "
                   r"閉ループ伝達関数 $\dfrac{Y(s)}{R(s)}$ を求めよ.",
                   distinct(ok, cands),
                   hints=[r"負帰還の結合は $\dfrac{Y}{R}=\dfrac{(\text{前向きの伝達関数})}{1+(\text{一巡の伝達関数})}$。",
                          rf"前向きは ${'' if k == 1 else k}G(s)$, 一巡は ${'' if k == 1 else k}G(s)H(s)$。分母・分子に $s+{b}$ を掛けて整理する。"],
                   solution=[rf"$\dfrac{{Y}}{{R}}=\dfrac{{{'' if k == 1 else k}G}}{{1+{'' if k == 1 else k}GH}}"
                             rf"=\dfrac{{{tex_fr(k * a)}}}{{s+{b}+{tex_fr(k * a)}\cdot{c}}}={ok}$。"],
                   meta=dict(a=a, b=b, k=k, c=c, num=k * a, pole=-(b + k * a * c)))


def guided_fb(rng):
    a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, 3, 4])
    k = rng.choice([1, 2, 3, 4, 5])
    ka = k * a
    cl = frac(ka, lin(b + ka))
    fv = F(ka, b + ka)
    return ExamItem("フィードバック制御の定常値",
                    rf"制御対象 $G(s)={frac(a, lin(b))}$ を比例ゲイン $K={k}$ で単位フィードバック制御する($H(s)=1$ の負帰還). 次の問いに答えよ.",
                    [Part(r"閉ループ伝達関数 $\dfrac{Y(s)}{R(s)}$ を求めよ.", rf"\dfrac{{Y}}{{R}}={cl}",
                          [rf"$\dfrac{{Y}}{{R}}=\dfrac{{KG}}{{1+KG}}=\dfrac{{{ka}}}{{s+{b}+{ka}}}={cl}$."]),
                     Part(r"目標値にステップ入力 $r(t)=1$($t\ge0$)を与えたときの出力の最終値 $\displaystyle\lim_{t\to\infty}y(t)$ と, 定常偏差を求めよ.",
                          rf"\lim_{{t\to\infty}}y(t)={tex_fr(fv)},\ e_\infty={tex_fr(1 - fv)}",
                          [rf"閉ループの極 $s=-{b + ka}$ は左半平面にあるので最終値定理が使える.",
                           rf"$\displaystyle\lim_{{t\to\infty}}y(t)=\lim_{{s\to0}}s\cdot{cl}\cdot\frac1s={tex_fr(fv)}$, "
                           rf"定常偏差は $1-{tex_fr(fv)}={tex_fr(1 - fv)}$."])],
                    meta=dict(a=a, b=b, k=k, fv=fv))


# ------------------------------------------------------------
# 基本:最終値定理
# ------------------------------------------------------------
def g_final(rng):
    al, be = rng.sample([1, 2, 3, 4], 2)
    N = rng.choice([2, 3, 4, 6, 8, 12])
    q, p = al * be, al + be
    ok = tex_fr(F(N, q))
    cands = [("0", r"$\lim_{s\to\infty}sY(s)$ は初期値 $y(+0)$。最終値は $s\to0$。"),
             (tex_fr(F(N, p)), r"$s\to0$ では分母の多項式は定数項だけが残る。"),
             (tex_fr(F(q, N)), "分子と分母が逆になっている。"),
             (str(N), r"$sY(s)$ の分母の $(s+\alpha)(s+\beta)$ に $s=0$ を代入し忘れている。")]
    Y = rf"\dfrac{{{N}}}{{s{quad(al, be)}}}"
    return Problem("最終値定理", "基本",
                   rf"$Y(s)={Y}$ のとき, $y(t)$ の最終値 $\displaystyle\lim_{{t\to\infty}}y(t)$ を求めよ.",
                   distinct(ok, cands),
                   hints=[r"最終値定理 $\displaystyle\lim_{t\to\infty}y(t)=\lim_{s\to0}sY(s)$(ただし $sY(s)$ の極がすべて左半平面にあるとき)。",
                          rf"$sY(s)=\dfrac{{{N}}}{{{quad(al, be)}}}$ の極は $-{al},\ -{be}$。"],
                   solution=[rf"$sY(s)=\dfrac{{{N}}}{{{quad(al, be)}}}$ の極 $-{al},\ -{be}$ は左半平面にあるので, 最終値定理が使える。",
                             rf"$\displaystyle\lim_{{t\to\infty}}y(t)=\lim_{{s\to0}}\dfrac{{{N}}}{{{quad(al, be)}}}=\dfrac{{{N}}}{{{q}}}={ok}$。"],
                   meta=dict(N=N, al=al, be=be, value=F(N, q)))


NONE = r"\text{存在しない}"


def g_finalcond(rng):
    kind = rng.choice(["stable", "unstable", "osc"])
    N = rng.choice([2, 3, 4, 6])
    if kind == "stable":
        al, be = rng.sample([1, 2, 3], 2)
        den, poles, q = quad(al, be), rf"-{al},\ -{be}", al * be
        val = F(N, q)
    elif kind == "unstable":
        al, be = rng.sample([1, 2, 3], 2)
        den, poles, q = quad(-al, be), rf"{al},\ -{be}", -al * be
        val = None
    else:
        w = rng.choice([1, 2, 3])
        den, poles, q = rf"\left(s^2+{w * w}\right)", rf"\pm {'' if w == 1 else w}i", w * w
        val = None
    formal = F(N, q)
    ok = tex_fr(val) if val is not None else NONE
    cands = [(tex_fr(formal), "最終値定理が使えるのは $sY(s)$ の極がすべて左半平面にあるときだけ。極の位置を確かめよう。"
              if val is None else ""),
             (NONE, r"$sY(s)$ の極がすべて左半平面にあれば $y(t)$ は収束し, 最終値定理が使える。"),
             ("0", r"$\lim_{s\to\infty}sY(s)$ は初期値。最終値は $s\to0$ の極限(条件つき)。"),
             (tex_fr(-formal), "符号を確かめよう。$s\\to0$ で分母の定数項は何か。")]
    cands = [(t, w) for t, w in cands if t != ok]
    sol = [rf"$sY(s)=\dfrac{{{N}}}{{{den}}}$ の極は ${poles}$。"]
    if val is not None:
        sol.append(rf"極はすべて左半平面にあるので最終値定理が使え, $\displaystyle\lim_{{t\to\infty}}y(t)=\dfrac{{{N}}}{{{q}}}={ok}$。")
    elif kind == "unstable":
        sol.append(rf"右半平面の極があるので $y(t)$ には $e^{{{'' if al == 1 else al}t}}$ の項が現れて発散する。最終値は存在しない"
                   rf"(形式的に $\lim_{{s\to0}}sY(s)={tex_fr(formal)}$ となるが, これは最終値ではない)。")
    else:
        sol.append(rf"虚軸上の極 ${poles}$ があるので $y(t)$ は振動し続け, 最終値は存在しない"
                   rf"(形式的に $\lim_{{s\to0}}sY(s)={tex_fr(formal)}$ となるが, これは最終値ではない)。")
    return Problem("最終値定理が使える条件", "標準",
                   rf"$Y(s)=\dfrac{{{N}}}{{s{den}}}$ のとき, $\displaystyle\lim_{{t\to\infty}}y(t)$ を求めよ. 存在しない場合は「存在しない」と答えよ.",
                   distinct(ok, cands),
                   hints=[r"最終値定理 $\displaystyle\lim_{t\to\infty}y(t)=\lim_{s\to0}sY(s)$ は, $sY(s)$ の極がすべて左半平面(実部が負)にあるときだけ使える。",
                          r"$sY(s)$ の分母 $=0$ を解いて, 極の実部の符号を調べる。"],
                   solution=sol,
                   exam_answer=(ok if val is not None else r"\text{存在しない}"),
                   meta=dict(kind=kind, N=N, value=val))


# ------------------------------------------------------------
# 基本:定常偏差
# ------------------------------------------------------------
def g_error(rng):
    A = rng.choice([1, 2, 3])
    K = rng.choice([1, 2, 3, 4, 5, 7, 9])
    T = rng.choice([1, 2, 3, 5])
    e = F(1, 1 + K * A)
    ok = tex_fr(e)
    cands = [(tex_fr(F(K * A, 1 + K * A)), "それは出力の最終値。偏差は目標値 $1$ との差。"),
             (tex_fr(F(1, K * A)), r"$\lim_{s\to0}\dfrac{1}{1+KG(s)}$ の分母の $1$ を忘れている。"),
             ("0", r"制御対象に積分要素 $\dfrac1s$ がないので, ステップ入力の定常偏差は $0$ にならない。"),
             (tex_fr(F(1, 1 + K)), r"$G(0)$ を掛け忘れている。$\lim_{s\to0}KG(s)=KG(0)$。")]
    G = frac(A, f"{'' if T == 1 else T}s+1")
    return Problem("定常偏差", "基本",
                   rf"制御対象 $G(s)={G}$ を比例ゲイン $K={K}$ で単位フィードバック制御する. 目標値をステップ入力 $r(t)=1$ としたときの定常偏差 $e_\infty$ を求めよ.",
                   distinct(ok, cands),
                   hints=[r"偏差は $E(s)=\dfrac{1}{1+KG(s)}R(s)$, $R(s)=\dfrac1s$。",
                          r"最終値定理より $e_\infty=\lim_{s\to0}sE(s)=\lim_{s\to0}\dfrac{1}{1+KG(s)}$。"],
                   solution=[rf"$e_\infty=\lim_{{s\to0}}\dfrac{{1}}{{1+{K}\cdot{G}}}=\dfrac{{1}}{{1+{K}\cdot{A}}}={ok}$"
                             rf"(閉ループの極 $s={tex_fr(F(-(1 + K * A), T))}$ は左半平面にある)。"],
                   meta=dict(A=A, K=K, T=T, value=e))


# ------------------------------------------------------------
# 標準:ゲインと位相
# ------------------------------------------------------------
def g_gain(rng):
    K = rng.choice([2, 4, 6, 8])
    T = rng.choice([1, 2, 3, 4])
    r = rng.choice(["1", "sqrt3", "inv_sqrt3"])
    if r == "1":
        w = tex_fr(F(1, T))
        gain, ph, other, bad = tex_frac_root(K, 2, 2), -45, -90, tex_fr(F(K, 2))
    elif r == "sqrt3":
        w = tex_frac_root(1, T, 3)
        gain, ph, other, bad = tex_fr(F(K, 2)), -60, -30, tex_fr(F(K, 4))
    else:
        w = tex_frac_root(1, 3 * T, 3)
        gain, ph, other, bad = tex_frac_root(K, 2, 3), -30, -60, tex_fr(F(3 * K, 4))

    def ch(g, p):
        return rf"|G|={g},\ \angle G={p}^\circ"
    ok = ch(gain, ph)
    cands = [(ch(gain, -ph), "位相は遅れる(負になる)。$\\angle G=-\\tan^{-1}\\omega T$。"),
             (ch(gain, other), r"$\omega T$ の値を確かめよう。$\tan 30^\circ=\dfrac{1}{\sqrt3}$, $\tan 60^\circ=\sqrt3$。"
              if r != "1" else r"$-90^\circ$ は $\omega\to\infty$ の極限。$\omega T=1$ では $-45^\circ$。"),
             (ch(bad, ph), r"ゲインは $\dfrac{K}{\sqrt{1+\omega^2T^2}}$(平方根を忘れない)。")]
    G = frac(K, f"{'' if T == 1 else T}s+1")
    wT = {"1": "1", "sqrt3": r"\sqrt3", "inv_sqrt3": r"\dfrac{1}{\sqrt3}"}[r]
    return Problem("ゲインと位相", "標準",
                   rf"$G(s)={G}$ の, 角周波数 $\omega={w}$ でのゲイン $|G(i\omega)|$ と位相 $\angle G(i\omega)$ を求めよ.",
                   distinct(ok, [(t, y) for t, y in cands]),
                   hints=[r"$G(s)=\dfrac{K}{Ts+1}$ なら $|G(i\omega)|=\dfrac{K}{\sqrt{1+\omega^2T^2}}$, $\angle G(i\omega)=-\tan^{-1}\omega T$。",
                          rf"$\omega T={w}\cdot{T}={wT}$。"],
                   solution=[rf"$\omega T={wT}$ なので, $|G|=\dfrac{{{K}}}{{\sqrt{{1+\left({wT}\right)^2}}}}={gain}$, "
                             rf"$\angle G=-\tan^{{-1}}{wT}={ph}^\circ$。"],
                   meta=dict(K=K, T=T, r=r, ph=ph))


# ------------------------------------------------------------
# 基本:ラウス表による安定判別
# ------------------------------------------------------------
def routh3(a, b, c):
    """s³ + a s² + b s + c のラウス数列"""
    a, b, c = F(a), F(b), F(c)
    return [F(1), a, (a * b - c) / a, c]


def g_routh(rng):
    a, b, c = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3, 4, 5]), rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12])
    if a * b == c:
        raise Retry
    col = routh3(a, b, c)
    n = sum(1 for x, y in zip(col, col[1:]) if x * y < 0)
    labels = {0: r"\text{安定}", 1: r"\text{不安定(実部が正の根が }1\text{ 個)}",
              2: r"\text{不安定(実部が正の根が }2\text{ 個)}", 3: r"\text{不安定(実部が正の根が }3\text{ 個)}"}
    ok = labels[n]
    why = {0: r"係数がすべて正でも安定とは限らない。ラウス数列の第3項 $\dfrac{a_1a_2-a_3}{a_1}$ の符号を調べよう。",
           1: "符号の変化は「正→負」「負→正」で2回数える。",
           2: r"ラウス数列 $1,\ a_1,\ \dfrac{a_1a_2-a_3}{a_1},\ a_3$ の符号を確かめよう。",
           3: r"$a_3>0$ なので, 最後の項は正。符号の変化は多くても2回。"}
    cands = [(labels[m], why[m]) for m in (0, 2, 1, 3) if m != n]
    P = poly([1, a, b, c])
    return Problem("ラウス表による安定判別", "基本",
                   rf"特性方程式 ${P}=0$ の系は安定か. 不安定なら, 実部が正の根の個数を答えよ.",
                   distinct(ok, cands),
                   hints=[r"ラウス表の左端の列(ラウス数列)の符号が変わる回数が, 実部が正の根の個数。",
                          r"3次 $s^3+a_1s^2+a_2s+a_3$ のラウス数列は $1,\ a_1,\ \dfrac{a_1a_2-a_3}{a_1},\ a_3$。"],
                   solution=[rf"ラウス数列は $1,\ {a},\ \dfrac{{{a}\cdot{b}-{c}}}{{{a}}}={tex_fr(col[2])},\ {c}$。",
                             (r"符号の変化はないので安定。" if n == 0 else rf"符号が ${n}$ 回変わるので, 実部が正の根が ${n}$ 個あり, 不安定。")],
                   exam_answer=ok,
                   meta=dict(a=a, b=b, c=c, n=n))


# ------------------------------------------------------------
# 標準:安定になるゲインの範囲
# ------------------------------------------------------------
def hz_data(rng):
    p, q = rng.sample([1, 2, 3, 4], 2)
    return min(p, q), max(p, q)


def g_hurwitz(rng):
    p, q = hz_data(rng)
    M = (p + q) * p * q
    ok = rf"0<K<{M}"
    cands = [(r"K>0", r"係数がすべて正という条件は必要条件にすぎない。$a_1a_2>a_3$ も必要。"),
             (rf"0<K<{p * q}", r"条件は $a_1a_2>a_3$。$a_1=" + str(p + q) + r"$ を掛け忘れていないか。"),
             (rf"K>{M}", "不等号の向きを確かめよう。$K$ が大きすぎると不安定になる。"),
             (rf"0<K<{p + q}", r"条件 $a_1a_2>a_3$ の $a_2=" + str(p * q) + r"$ を掛け忘れていないか。")]
    G = rf"\dfrac{{K}}{{s{quad(p, q)}}}"
    P = rf"s^3+{p + q}s^2+{p * q}s+K"
    return Problem("安定になるゲインの範囲", "標準",
                   rf"開ループ伝達関数 $G(s)={G}$($K>0$)に単位フィードバックをかけた閉ループ系が安定になる $K$ の範囲を求めよ.",
                   distinct(ok, cands),
                   hints=[r"閉ループの特性方程式は $1+G(s)=0$, つまり分母を払って $s(s+p)(s+q)+K=0$。",
                          r"3次 $s^3+a_1s^2+a_2s+a_3$ が安定 $\iff a_1>0,\ a_3>0,\ a_1a_2>a_3$。"],
                   solution=[rf"特性方程式は $s{quad(p, q)}+K={P}=0$。",
                             rf"$a_1={p + q},\ a_2={p * q},\ a_3=K$ で, $K>0$ と ${p + q}\cdot{p * q}>K$ より ${ok}$。"],
                   meta=dict(p=p, q=q, M=M))


def guided_hurwitz(rng):
    p, q = hz_data(rng)
    M = (p + q) * p * q
    P = rf"s^3+{p + q}s^2+{p * q}s+K"
    return ExamItem("閉ループ系の安定判別",
                    rf"開ループ伝達関数 $G(s)=\dfrac{{K}}{{s{quad(p, q)}}}$($K>0$)に単位フィードバック($H(s)=1$ の負帰還)をかける. 次の問いに答えよ.",
                    [Part(r"閉ループ伝達関数 $\dfrac{Y(s)}{R(s)}$ を求めよ.", rf"\dfrac{{Y}}{{R}}=\dfrac{{K}}{{{P}}}",
                          [r"$\dfrac{Y}{R}=\dfrac{G}{1+G}$ の分母・分子に $s" + quad(p, q) + r"$ を掛ける.",
                           rf"$\dfrac{{Y}}{{R}}=\dfrac{{K}}{{s{quad(p, q)}+K}}=\dfrac{{K}}{{{P}}}$."]),
                     Part(r"閉ループ系が安定になる $K$ の範囲を, ラウス・フルビッツの判定法を用いて求めよ.", rf"0<K<{M}",
                          [rf"ラウス数列は $1,\ {p + q},\ \dfrac{{{p + q}\cdot{p * q}-K}}{{{p + q}}},\ K$.",
                           rf"すべて正になる条件は $K>0$ かつ ${M}-K>0$. よって $0<K<{M}$."])],
                    meta=dict(p=p, q=q, M=M))


# ------------------------------------------------------------
# 標準:ステップ応答から伝達関数
# ------------------------------------------------------------
def g_inverse(rng):
    A = rng.choice([1, 2, 3, 4])
    a = rng.choice([1, 2, 3, 5])
    if A == 1 and a == 1:
        raise Retry
    ok = frac(A * a, lin(a))
    cands = [(frac(A, lin(a)), rf"$G(0)$ がステップ応答の最終値 ${A}$ になるか確かめよう。"),
             (rf"\dfrac{{{A * a}}}{{s\left({lin(a)}\right)}}", r"それは出力 $Y(s)$。伝達関数は $G(s)=\dfrac{Y(s)}{R(s)}=sY(s)$。"),
             (frac(A * a, lin(-a)), r"$e^{-at}$ のラプラス変換は $\dfrac{1}{s+a}$(符号に注意)。"),
             (frac(A, lin(F(1, a))) if a != 1 else frac(A * a, lin(2 * a)), r"$e^{-at}$ の $a$ が極 $-a$ になる。時定数 $\dfrac1a$ と取り違えていないか。")]
    ya = "" if A == 1 else str(A)
    return Problem("ステップ応答から伝達関数", "標準",
                   rf"ある系にステップ入力 $r(t)=1$($t\ge0$)を加えたところ, 出力が $y(t)={ya}\left(1-e^{{-{'' if a == 1 else a}t}}\right)$ となった. この系の伝達関数 $G(s)$ を求めよ(初期値はすべて $0$).",
                   distinct(ok, cands),
                   hints=[r"$R(s)=\dfrac1s$ なので $G(s)=\dfrac{Y(s)}{R(s)}=sY(s)$。",
                          rf"$Y(s)={ya}\left(\dfrac1s-\dfrac{{1}}{{{lin(a)}}}\right)$ を通分する。"],
                   solution=[rf"$Y(s)={ya}\left(\dfrac1s-\dfrac{{1}}{{{lin(a)}}}\right)=\dfrac{{{A * a}}}{{s\left({lin(a)}\right)}}$。",
                             rf"$G(s)=sY(s)={ok}$(確かめ:$G(0)={A}$ はステップ応答の最終値と一致)。"],
                   meta=dict(A=A, a=a))


REGISTRY = [
    ProblemType("ct_fb", "フィードバック結合", "基本", g_fb, guided=guided_fb),
    ProblemType("ct_final", "最終値定理", "基本", g_final),
    ProblemType("ct_error", "定常偏差", "基本", g_error),
    ProblemType("ct_routh", "ラウス表による安定判別", "基本", g_routh),
    ProblemType("ct_finalcond", "最終値定理が使える条件", "標準", g_finalcond),
    ProblemType("ct_gain", "ゲインと位相", "標準", g_gain),
    ProblemType("ct_hurwitz", "安定になるゲインの範囲", "標準", g_hurwitz, guided=guided_hurwitz),
    ProblemType("ct_inverse", "ステップ応答から伝達関数", "標準", g_inverse),
]
GUIDED_NAMES = {"ct_fb": "閉ループ伝達関数 → ステップ応答の最終値と定常偏差",
                "ct_hurwitz": "閉ループ伝達関数 → 安定になるゲインの範囲"}


def tab():
    render("control", REGISTRY, "ラプラス変換 第2章 3+. 制御への応用")
