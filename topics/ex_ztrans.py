"""数学IV フーリエ解析 第3章 5+. z 変換:演習の問題生成

規約:X(z) = Σ_{n≥0} x_n z^{-n}(片側 z 変換)。数値はすべて Fraction で厳密に扱う。
"""
from fractions import Fraction as F

from topics.ex_core import Choice, ExamItem, Part, Problem, ProblemType, Retry, render, tex_fr

BASES = [F(1, 2), F(1, 3), F(-1, 2), F(2, 3), F(1, 4), F(-1, 3), F(3, 4), F(-2, 3)]
DEF = r"$\mathcal Z[x_n]=X(z)=\displaystyle\sum_{n=0}^{\infty}x_nz^{-n}$, $\mathcal Z[a^n]=\dfrac{z}{z-a}$。"


def distinct(ok, cands):
    choices = [Choice(ok, True, value=ok)]
    for t, why in cands:
        if all(c.tex != t for c in choices) and len(choices) < 4:
            choices.append(Choice(t, why=why, value=t))
    if len(choices) < 4:
        raise Retry
    return choices


def zlin(a):
    """z − a"""
    a = F(a)
    if a == 0:
        return "z"
    return f"z-{tex_fr(a)}" if a > 0 else f"z+{tex_fr(-a)}"


def pw(base, e="n"):
    """base^e(括弧つき)"""
    base = F(base)
    if base == 1:
        return ""
    b = tex_fr(base)
    if base.denominator != 1 or base < 0:
        b = rf"\left({b}\right)"
    return f"{b}^{{{e}}}"


def term(c, base, e="n", first=False):
    """係数 c × base^e を, 前の項に続く形(符号つき)で"""
    c, p = F(c), pw(base, e)
    if c == 0:
        return "" if not first else "0"
    s = "-" if c < 0 else ("" if first else "+")
    a = abs(c)
    if p == "":
        return s + tex_fr(a)
    if a == 1:
        return s + p
    return s + tex_fr(a) + (r"\cdot " if p[0].isdigit() else "") + p      # 4・2^n が 42^n に見えないように


def seq(*terms):
    """[(c, base, e), …] を和の式に"""
    out = ""
    for c, b, e in terms:
        if F(c) == 0:
            continue
        out += term(c, b, e, first=(out == ""))
    return out or "0"


def coef(c):
    """分子に掛ける係数(1 は省略, −1 は −)"""
    c = F(c)
    return "" if c == 1 else ("-" if c == -1 else tex_fr(c))


def frac(num, den):
    return rf"\frac{{{num}}}{{{den}}}"


def two_bases(rng):
    while True:
        a, b = rng.choice([F(1)] + BASES), rng.choice(BASES)
        if a != b and a - b != 0:
            return a, b


# ------------------------------------------------------------
def g_geo(rng):
    c = rng.choice([1, 2, 3, 4, -1, -2])
    a = rng.choice(BASES + [F(2), F(-1)])
    ok = frac(f"{coef(c)}z", zlin(a))
    cands = [(frac(f"{coef(c)}z", zlin(-a)), r"$\mathcal Z[a^n]=\dfrac{z}{z-a}$。分母の符号が逆。"),
             (frac(tex_fr(c), zlin(a)), r"分子に $z$ が必要($\dfrac{1}{z-a}$ は $a^{n-1}\ (n\ge1)$ の変換)。"),
             (frac(f"{coef(c)}z", zlin(1)), r"$\dfrac{z}{z-1}$ は定数列 $1$ の変換。底 $a$ を入れる。"),
             (frac(f"{coef(c * a)}z", zlin(a)), r"係数は $a$ 倍しない。")]
    return Problem("等比数列の z 変換", "基本",
                   rf"$x_n={seq((c, a, 'n'))}\ (n=0,1,2,\dots)$ の z 変換 $X(z)$ を求めよ。",
                   distinct(ok, cands), hints=[DEF],
                   solution=[rf"$\displaystyle\sum_{{n=0}}^{{\infty}}{seq((c, a, 'n'))}z^{{-n}}={coef(c)}\sum_{{n=0}}^{{\infty}}\left(\frac{{{tex_fr(a)}}}{{z}}\right)^n$ は等比級数。",
                             rf"$\left|\dfrac{{{tex_fr(a)}}}{{z}}\right|<1$ のとき, $X(z)={ok}$。"],
                   meta=dict(c=c, a=a))


def g_shift(rng):
    a = rng.choice(BASES + [F(2), F(3)])
    k = rng.choice([1, 2, 3])
    zk = "z" if k == 1 else f"z^{{{k}}}"
    zk1 = "" if k == 1 else ("z" if k == 2 else f"z^{{{k - 1}}}")
    ok = frac("1", f"{zk1}({zlin(a)})") if zk1 else frac("1", zlin(a))
    cands = [(frac(f"z^{{{k + 1}}}", zlin(a)), r"遅れは $z^{-k}$ を掛ける($z^{k}$ ではない)。"),
             (frac("z", zlin(a)), r"これは遅れのない $a^n$ の変換。"),
             (frac("1", f"{zk}({zlin(a)})"), r"$\mathcal Z[a^n]=\dfrac{z}{z-a}$ の分子の $z$ を忘れている。")]
    return Problem("遅れの性質", "基本",
                   rf"$x_n=\begin{{cases}}0 & (n<{k})\\ {pw(a, f'n-{k}') or '1'} & (n\ge{k})\end{{cases}}$ の z 変換を求めよ。",
                   distinct(ok, cands), hints=[DEF, r"遅れ:$\mathcal Z[x_{n-k}]=z^{-k}X(z)$。"],
                   solution=[rf"$x_n$ は $y_n={pw(a) or '1'}$ を ${k}$ だけ遅らせたもの:$x_n=y_{{n-{k}}}$。",
                             rf"$\mathcal Z[x_n]=z^{{-{k}}}\cdot\dfrac{{z}}{{{zlin(a)}}}={ok}$。"],
                   meta=dict(a=a, k=k))


def inv_parts(a, b):
    """X(z) = z / ((z−a)(z−b)) → x_n = C a^n − C b^n, C = 1/(a−b)"""
    return 1 / (a - b)


def g_inv(rng):
    a, b = two_bases(rng)
    C = inv_parts(a, b)
    X = frac("z", f"({zlin(a)})({zlin(b)})")
    ok = seq((C, a, "n"), (-C, b, "n"))
    cands = [(seq((-C, a, "n"), (C, b, "n")), r"部分分数の係数の符号が逆。$z=a$ を代入して確かめる。"),
             (seq((1, a, "n"), (-1, b, "n")), rf"部分分数の係数 $\dfrac{{1}}{{a-b}}={tex_fr(C)}$ を掛け忘れている。"),
             (seq((C, a, "n-1"), (-C, b, "n-1")), r"$\dfrac{X(z)}{z}$ を部分分数に分けてから $z$ を掛ける($\dfrac{1}{z-a}$ は $a^{n-1}$ の変換)。")]
    return Problem("逆 z 変換(部分分数)", "標準",
                   rf"$X(z)={X}$ の逆 z 変換 $x_n\ (n\ge0)$ を求めよ。",
                   distinct(ok, cands), hints=[DEF, r"$\dfrac{X(z)}{z}$ を部分分数に分ける。"],
                   solution=[rf"$\dfrac{{X(z)}}{{z}}=\dfrac{{1}}{{({zlin(a)})({zlin(b)})}}=\dfrac{{{tex_fr(C)}}}{{{zlin(a)}}}{term(-C, 1)}\cdot\dfrac{{1}}{{{zlin(b)}}}$($z={tex_fr(a)}$, $z={tex_fr(b)}$ を代入して係数を求める)。",
                             rf"$z$ を掛けて $\mathcal Z[a^n]=\dfrac{{z}}{{z-a}}$ を使うと $x_n={ok}$。"],
                   meta=dict(a=a, b=b, C=C))


def diff_sol(a, c):
    """y_n = a y_{n−1} + c, y_{−1}=0 → y_n = A − B a^n, A = c/(1−a), B = c a/(1−a)"""
    A = F(c) / (1 - a)
    B = F(c) * a / (1 - a)
    return A, B


def g_diff(rng):
    a = rng.choice(BASES)
    c = rng.choice([1, 2, 3])
    A, B = diff_sol(a, c)
    ok = seq((A, 1, "n"), (-B, a, "n"))
    cands = [(seq((A, 1, "n"), (B, a, "n")), r"部分分数の第2項の符号を確かめる($y_0=" + tex_fr(c) + r"$ になるはず)。"),
             (seq((A, 1, "n"), (-A, a, "n")), r"これは $y_0=0$ になる。初期条件 $y_{-1}=0$ から $y_0=" + tex_fr(c) + r"$。"),
             (seq((F(c) / (1 + a), 1, "n"), (-F(c) * a / (1 + a), -a, "n")), r"$\mathcal Z[y_{n-1}]=z^{-1}Y(z)$ の係数の符号に注意(特性根は $a$)。")]
    return Problem("差分方程式を z 変換で解く", "標準",
                   rf"差分方程式 $y_n={tex_fr(a)}y_{{n-1}}+{c}\ (n\ge0)$, $y_{{-1}}=0$ の解 $y_n$ を求めよ。",
                   distinct(ok, cands), hints=[DEF, r"$\mathcal Z[y_{n-1}]=z^{-1}Y(z)$($y_{-1}=0$ のとき), $\mathcal Z[1]=\dfrac{z}{z-1}$。"],
                   solution=[rf"両辺を z 変換して $\left(1-{tex_fr(a)}z^{{-1}}\right)Y(z)=\dfrac{{{coef(c)}z}}{{z-1}}$, よって $Y(z)=\dfrac{{{coef(c)}z^2}}{{(z-1)({zlin(a)})}}$。",
                             rf"$\dfrac{{Y(z)}}{{z}}=\dfrac{{{tex_fr(A)}}}{{z-1}}{term(-B, 1)}\cdot\dfrac{{1}}{{{zlin(a)}}}$ より $y_n={ok}$。",
                             rf"確かめ:$y_0={tex_fr(A - B)}={c}$。"],
                   meta=dict(a=a, c=c, A=A, B=B))


def g_final(rng):
    a = rng.choice(BASES)
    k = rng.choice([1, 2, 3, 4])
    ans = F(k) / (1 - a)
    ok = tex_fr(ans)
    cands = [(tex_fr(F(k) / (1 + a)), r"$(z-1)X(z)$ に $z=1$ を代入する:分母は $1-a$。"),
             (tex_fr(k), r"$\dfrac{1}{1-a}$ の因子を忘れている。"),
             ("0", r"$0$ は初期値 $x_0=\lim_{z\to\infty}X(z)$。"),
             (tex_fr(F(k) / (a - 1)), r"符号を確かめる。")]
    return Problem("最終値の公式", "基本",
                   rf"$X(z)=\dfrac{{{coef(k)}z}}{{(z-1)({zlin(a)})}}$ のとき, $\displaystyle\lim_{{n\to\infty}}x_n$ を求めよ。",
                   distinct(ok, cands), hints=[r"最終値:$\displaystyle\lim_{n\to\infty}x_n=\lim_{z\to1}(z-1)X(z)$($(z-1)X(z)$ の極が単位円の内部にあるとき)。"],
                   solution=[rf"$(z-1)X(z)=\dfrac{{{coef(k)}z}}{{{zlin(a)}}}$ の極は $z={tex_fr(a)}$ で, $\left|{tex_fr(a)}\right|<1$ なので公式が使える。",
                             rf"$\displaystyle\lim_{{z\to1}}\frac{{{coef(k)}z}}{{{zlin(a)}}}={ok}$。"],
                   meta=dict(a=a, k=k, ans=ans))


def quad(p, q):
    """(z−p)(z−q) を展開した z^2 + s z + t"""
    s, t = -(p + q), p * q
    out = "z^2"
    if s != 0:
        out += ("+" if s > 0 else "-") + ("" if abs(s) == 1 else tex_fr(abs(s))) + "z"
    if t != 0:
        out += ("+" if t > 0 else "-") + tex_fr(abs(t))
    return out


def g_stable(rng):
    inside = [F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(2, 3), F(1, 4), F(-3, 4), F(3, 4)]
    outside = [F(2), F(-2), F(3, 2), F(-3, 2), F(3), F(4, 3)]
    p, q = rng.sample(inside, 2)
    ok_t = frac("z", quad(p, q))
    r, s = rng.choice(inside), rng.choice(outside)
    u = rng.choice(inside)
    v, w = rng.choice(inside), rng.choice([F(1), F(-1)])
    cands = [(frac("z", quad(r, s)), rf"極は $z={tex_fr(r)},\ {tex_fr(s)}$。$\left|{tex_fr(s)}\right|>1$ の極があるので不安定。"),
             (frac("z", quad(v, w)), rf"極 $z={tex_fr(w)}$ は単位円の上にあり, インパルス応答が減衰しない(安定ではない)。"),
             (frac(f"z^2", quad(u, s)), rf"零点(分子)ではなく極(分母)で判定する。極 $z={tex_fr(s)}$ は単位円の外。")]
    if len({c[0] for c in cands} | {ok_t}) < 4:
        raise Retry
    return Problem("伝達関数の安定性", "標準",
                   "伝達関数 $H(z)$ が次のようなディジタルフィルタのうち, 安定なものはどれか。",
                   distinct(ok_t, cands), hints=[r"分母 $=0$ の根(極)を求める。すべて $|z|<1$ なら安定。"],
                   solution=[rf"${quad(p, q)}=({zlin(p)})({zlin(q)})$ なので, 極は $z={tex_fr(p)},\ {tex_fr(q)}$。",
                             r"どちらも単位円の内部にあるので安定。"],
                   meta=dict(p=p, q=q))


GAINS = {  # (点数 N, ω の TeX) → ゲイン |H(e^{iω})| の TeX
    (2, r"\frac{\pi}{3}"): r"\frac{\sqrt{3}}{2}", (2, r"\frac{\pi}{2}"): r"\frac{\sqrt{2}}{2}",
    (2, r"\frac{2\pi}{3}"): r"\frac{1}{2}", (2, r"\pi"): "0",
    (3, r"\frac{\pi}{3}"): r"\frac{2}{3}", (3, r"\frac{\pi}{2}"): r"\frac{1}{3}",
    (3, r"\frac{2\pi}{3}"): "0", (3, r"\pi"): r"\frac{1}{3}",
}
GVAL = {(2, r"\frac{\pi}{3}"): 3 ** .5 / 2, (2, r"\frac{\pi}{2}"): 2 ** .5 / 2, (2, r"\frac{2\pi}{3}"): .5, (2, r"\pi"): 0,
        (3, r"\frac{\pi}{3}"): 2 / 3, (3, r"\frac{\pi}{2}"): 1 / 3, (3, r"\frac{2\pi}{3}"): 0, (3, r"\pi"): 1 / 3}
WOMEGA = {r"\frac{\pi}{3}": 1 / 3, r"\frac{\pi}{2}": 1 / 2, r"\frac{2\pi}{3}": 2 / 3, r"\pi": 1}


def g_gain(rng):
    N, w = rng.choice(list(GAINS))
    ok = GAINS[(N, w)]
    others = [v for (n2, w2), v in GAINS.items() if v != ok]
    if N == 2:
        H = r"\frac12\left(1+z^{-1}\right)"
        eq = r"y_n=\dfrac12\left(x_n+x_{n-1}\right)"
        sol = [rf"$H(e^{{i\omega}})=\dfrac12\left(1+e^{{-i\omega}}\right)=e^{{-i\omega/2}}\cos\dfrac\omega2$ より $|H|=\left|\cos\dfrac\omega2\right|$。",
               rf"$\omega={w}$ を代入して ${ok}$。"]
        wrong_noN = {r"\frac{\sqrt{3}}{2}": r"\sqrt{3}", r"\frac{\sqrt{2}}{2}": r"\sqrt{2}", r"\frac{1}{2}": "1", "0": "2"}[ok]
    else:
        H = r"\frac13\left(1+z^{-1}+z^{-2}\right)"
        eq = r"y_n=\dfrac13\left(x_n+x_{n-1}+x_{n-2}\right)"
        sol = [rf"$H(e^{{i\omega}})=\dfrac13e^{{-i\omega}}\left(e^{{i\omega}}+1+e^{{-i\omega}}\right)=\dfrac13e^{{-i\omega}}(1+2\cos\omega)$ より $|H|=\dfrac{{|1+2\cos\omega|}}{{3}}$。",
               rf"$\omega={w}$ を代入して ${ok}$。"]
        wrong_noN = {r"\frac{2}{3}": "2", r"\frac{1}{3}": "1", "0": "3"}[ok]
    cands = [(wrong_noN, rf"平均の $\dfrac1{N}$ を掛け忘れている。"),
             ("1", r"ゲイン $1$ は $\omega=0$(直流)のとき。")]
    for v in others:
        cands.append((v, r"$e^{-i\omega}$ を $\cos\omega-i\sin\omega$ に直して大きさを計算し直す。"))
    return Problem("移動平均フィルタのゲイン", "標準",
                   rf"移動平均フィルタ ${eq}$(伝達関数 $H(z)={H}$)の, 角周波数 $\omega={w}$ でのゲイン $\left|H(e^{{i\omega}})\right|$ を求めよ。",
                   distinct(ok, cands), hints=[r"$z=e^{i\omega}$ を代入する。", r"$e^{i\theta}+e^{-i\theta}=2\cos\theta$。"],
                   solution=sol, meta=dict(N=N, w=w, val=GVAL[(N, w)], wfrac=WOMEGA[w]))


def g_tf(rng):
    a = rng.choice(BASES)
    b = rng.choice([1, 2, 3])
    c = rng.choice([v for v in (1, 2, -1, 3) if v != b])      # b = c だと b + cz と bz + c が同じ式になる
    cs = ('+' if c > 0 else '-') + ('' if abs(c) == 1 else str(abs(c)))
    num = f"{coef(b)}z{'+' if c > 0 else '-'}{abs(c)}"
    ok = frac(num, zlin(a))
    cands = [(frac(num, zlin(-a)), r"$y_n-ay_{n-1}$ を z 変換すると $(1-az^{-1})Y$:極は $z=a$。"),
             (frac(f"{b}{cs}z", zlin(a)), r"$x_{n-1}$ は $z^{-1}X$:分母・分子に $z$ を掛けると, 係数 $" + str(b) + r"$ の方に $z$ がつく。"),
             (frac(num, f"1{'-' if a > 0 else '+'}{tex_fr(abs(a))}z"), r"分母・分子に $z$ を掛けるとき, 分母は $z-a$ になる。")]
    return Problem("差分方程式から伝達関数", "基本",
                   rf"差分方程式 $y_n={tex_fr(a)}y_{{n-1}}+{coef(b)}x_n{cs}x_{{n-1}}$ の伝達関数 $H(z)=\dfrac{{Y(z)}}{{X(z)}}$ を求めよ(初期値は $0$)。",
                   distinct(ok, cands), hints=[r"遅れ:$\mathcal Z[x_{n-1}]=z^{-1}X(z)$。"],
                   solution=[rf"z 変換して $Y={tex_fr(a)}z^{{-1}}Y+{coef(b)}X{cs}z^{{-1}}X$。",
                             rf"$H(z)=\dfrac{{{b}{cs}z^{{-1}}}}{{1{term(-a, 1)}z^{{-1}}}}={ok}$(分母・分子に $z$ を掛けた)。"],
                   meta=dict(a=a, b=b, c=c))


# ------------------------------------------------------------
# 誘導問題(5点 × 2)
# ------------------------------------------------------------
def guided_diff(rng):
    while True:
        try:
            p = g_diff(rng)
            break
        except Retry:
            continue
    a, c, A, B = (p.meta[k] for k in ("a", "c", "A", "B"))
    Y = frac(f"{coef(c)}z^2", f"(z-1)({zlin(a)})")
    ans = seq((A, 1, "n"), (-B, a, "n"))
    return ExamItem("差分方程式と z 変換",
                    rf"差分方程式 $y_n={tex_fr(a)}y_{{n-1}}+{c}\ (n\ge0)$, $y_{{-1}}=0$ について, 次の問いに答えよ. ただし $\mathcal Z[y_n]=Y(z)$ とする.",
                    [Part(r"両辺を z 変換して, $Y(z)$ を求めよ.", f"Y(z)={Y}",
                          [rf"$\mathcal Z[y_{{n-1}}]=z^{{-1}}Y(z)$, $\mathcal Z[{c}]=\dfrac{{{coef(c)}z}}{{z-1}}$ より $\left(1-{tex_fr(a)}z^{{-1}}\right)Y(z)=\dfrac{{{coef(c)}z}}{{z-1}}$。",
                           rf"分母・分子に $z$ を掛けて $Y(z)={Y}$。"]),
                     Part(r"$Y(z)$ の逆 z 変換を求めて, $y_n$ を求めよ.", f"y_n={ans}",
                          [rf"$\dfrac{{Y(z)}}{{z}}=\dfrac{{{tex_fr(A)}}}{{z-1}}{term(-B, 1)}\cdot\dfrac{{1}}{{{zlin(a)}}}$。",
                           rf"$z$ を掛けて表を使うと $y_n={ans}$。"])],
                    meta=dict(a=a, c=c, A=A, B=B))


def guided_inv(rng):
    while True:
        a, b = rng.sample(BASES, 2)
        if a != b:
            break
    k = rng.choice([1, 2, 3])
    X = frac(f"{coef(k)}z", f"({zlin(a)})({zlin(b)})")
    C = F(k) / (a - b)
    ans = seq((C, a, "n"), (-C, b, "n"))
    return ExamItem("逆 z 変換とシステムの安定性",
                    rf"$X(z)={X}$ について, 次の問いに答えよ.",
                    [Part(r"$X(z)$ の逆 z 変換 $x_n\ (n\ge0)$ を求めよ.", f"x_n={ans}",
                          [rf"$\dfrac{{X(z)}}{{z}}=\dfrac{{{k}}}{{({zlin(a)})({zlin(b)})}}=\dfrac{{{tex_fr(C)}}}{{{zlin(a)}}}{term(-C, 1)}\cdot\dfrac{{1}}{{{zlin(b)}}}$。",
                           rf"$z$ を掛けて $\mathcal Z[a^n]=\dfrac{{z}}{{z-a}}$ を使うと $x_n={ans}$。"]),
                     Part(r"$\displaystyle\lim_{n\to\infty}x_n$ を求めよ. また, その理由を極の位置から説明せよ.", "0",
                          [rf"極 $z={tex_fr(a)},\ {tex_fr(b)}$ はどちらも単位円の内部($|z|<1$)にあるので, "
                           rf"${pw(a)}\to0$, ${pw(b)}\to0$。よって $\displaystyle\lim_{{n\to\infty}}x_n=0$"
                           r"(最終値の公式 $\displaystyle\lim_{z\to1}(z-1)X(z)=0$ とも一致する)。"])],
                    meta=dict(a=a, b=b, k=k, C=C))


REGISTRY = [
    ProblemType("zt_geo", "等比数列の z 変換", "基本", g_geo),
    ProblemType("zt_shift", "遅れの性質", "基本", g_shift),
    ProblemType("zt_tf", "差分方程式から伝達関数", "基本", g_tf),
    ProblemType("zt_final", "最終値の公式", "基本", g_final),
    ProblemType("zt_inv", "逆 z 変換(部分分数)", "標準", g_inv, guided=guided_inv),
    ProblemType("zt_diff", "差分方程式を z 変換で解く", "標準", g_diff, guided=guided_diff),
    ProblemType("zt_stable", "伝達関数の安定性", "標準", g_stable),
    ProblemType("zt_gain", "移動平均フィルタのゲイン", "標準", g_gain),
]

GUIDED_NAMES = {"zt_inv": "逆 z 変換 → 極の位置と極限",
                "zt_diff": "差分方程式の z 変換 → 逆変換で解く"}


def tab():
    render("ztrans", REGISTRY, "フーリエ解析 第3章 5+. z 変換")
