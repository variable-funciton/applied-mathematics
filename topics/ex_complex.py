"""数学IV 複素関数 第1章・第2章:演習の問題生成

複素数は実部・虚部とも Fraction の G で厳密に扱う。角は π/12 を単位とする整数 k で表す。
選択肢には値(value:複素数の列)を持たせ, 値の等しい選択肢が2つ並ばないようにする(distinct)。
"""
import cmath
import math
from fractions import Fraction as F

from topics.ex_core import Choice, ExamItem, Part, Problem, ProblemType, Retry, render, sqrt_parts, tex_fr, tex_frac_root, tex_root


# ============================================================
# 共通の道具
# ============================================================
class G:
    """有理数を成分とする複素数 re + im·i"""

    def __init__(self, re=0, im=0):
        self.re, self.im = F(re), F(im)

    @staticmethod
    def of(x):
        return x if isinstance(x, G) else G(x)

    def __add__(self, o):
        o = G.of(o)
        return G(self.re + o.re, self.im + o.im)

    __radd__ = __add__

    def __neg__(self):
        return G(-self.re, -self.im)

    def __sub__(self, o):
        return self + (-G.of(o))

    def __rsub__(self, o):
        return G.of(o) - self

    def __mul__(self, o):
        o = G.of(o)
        return G(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = G.of(o)
        n = o.re ** 2 + o.im ** 2
        return self * G(o.re / n, -o.im / n)

    def __rtruediv__(self, o):
        return G.of(o) / self

    def __pow__(self, n):
        out = G(1)
        for _ in range(n):
            out = out * self
        return out

    def __eq__(self, o):
        o = G.of(o)
        return self.re == o.re and self.im == o.im

    def __hash__(self):
        return hash((self.re, self.im))

    def __complex__(self):
        return complex(float(self.re), float(self.im))

    @property
    def conj(self):
        return G(self.re, -self.im)

    @property
    def abs2(self):
        return self.re ** 2 + self.im ** 2


I = G(0, 1)
PIC = math.pi


def vals(v):
    """選択肢の値を複素数の列にそろえる"""
    if not isinstance(v, (list, tuple)):
        v = [v]
    return [complex(x) for x in v]


def same(a, b):
    return len(a) == len(b) and all(abs(x - y) < 1e-9 * (1 + abs(y)) for x, y in zip(a, b))


def distinct(ok, cands):
    """ok = (TeX, 値), cands = [(TeX, 値, 指摘), …]。値の等しい候補は使わない"""
    choices = [Choice(ok[0], True, value=vals(ok[1]))]
    for t, v, why in cands:
        v = vals(v)
        if len(choices) < 4 and all(c.tex != t and not same(c.value, v) for c in choices):
            choices.append(Choice(t, why=why, value=v))
    if len(choices) < 4:
        raise Retry
    return choices


def add(*terms):
    """符号つきの項を和の形につなぐ(空と 0 は飛ばす)"""
    out = ""
    for t in terms:
        if t in ("", "0"):
            continue
        out += t if (t.startswith("-") or not out) else "+" + t
    return out or "0"


def par(s):
    return rf"\left({s}\right)"


def cr(c, body=""):
    """有理数 c × body(係数 1 は省く)"""
    c = F(c)
    if c == 0:
        return "0"
    if body and abs(c) == 1:
        return ("-" if c < 0 else "") + body
    return tex_fr(c) + body


def cx(g):
    g = G.of(g)
    return add(cr(g.re), cr(g.im, "i"))


def cg(g, body):
    """複素数 g × body"""
    g = G.of(g)
    if g.im == 0:
        return cr(g.re, body)
    if g.re == 0:
        return cr(g.im, "i" + body)
    return par(cx(g)) + body


def pw(v, n):
    return "" if n == 0 else (v if n == 1 else f"{v}^{{{n}}}")


def poly(cs, v="z"):
    """cs[n] v^n の和(次数の高い順)"""
    return add(*[cg(c, pw(v, n)) if n else cx(c) for n, c in reversed(list(enumerate(cs)))])


def peval(cs, z):
    out = G(0)
    for c in reversed(cs):
        out = out * z + c
    return out


def lin(a, v="z"):
    """v − a"""
    return add(v, cx(-G.of(a)))


def lp(a, v="z", n=1):
    """(v − a)^n(a = 0 なら括弧なし)"""
    s = lin(a, v)
    return pw(s if s == v else f"({s})", n)


def pr(t):
    """積のうしろに書く因子(符号や和があれば括弧をつける)"""
    body = t.split("^")[0]
    if t.startswith("-") or "+" in body or "-" in body:
        return par(t)
    return " " + t if t[:1].isalpha() else t


def frac(num, den):
    return rf"\frac{{{num}}}{{{den}}}"


def pir(c, tail=""):
    """有理数 c × π × tail(分数は \\frac{3\\pi}{4} の形)"""
    c = F(c)
    if c == 0:
        return "0"
    n, d = abs(c.numerator), c.denominator
    s = ("" if n == 1 else str(n)) + r"\pi"
    sp = " " if tail[:1].isalpha() else ""
    if d == 1:
        return ("-" if c < 0 else "") + s + sp + tail
    return ("-" if c < 0 else "") + frac(s, d) + tail


def pii(g, mid=""):
    """複素数 g × π × mid(mid は e^{2} など)"""
    g = G.of(g)
    if g.im == 0:
        return pir(g.re, mid)
    if g.re == 0:
        return pir(g.im, mid + "i")
    return par(cx(g)) + r"\pi" + ((" " if mid[:1].isalpha() else "") + mid)


def ex(a, v=""):
    """e^{a v}"""
    a = F(a)
    if a == 0:
        return ""
    if not v:
        return "e" if a == 1 else f"e^{{{tex_fr(a)}}}"
    return f"e^{{{cr(a, v)}}}"


# ---- 角(単位 π/12)と √ を含む複素数 ----
_COS = {0: (1, 1, 1), 2: (1, 3, 2), 3: (1, 2, 2), 4: (1, 1, 2), 6: (0, 1, 1), 8: (-1, 1, 2), 9: (-1, 2, 2), 10: (-1, 3, 2), 12: (-1, 1, 1)}


def cos12(k):
    k = k % 24
    k = min(k, 24 - k)
    if k not in _COS:
        raise Retry
    return _COS[k]


def sin12(k):
    return cos12(k - 6)


def ctex(a, b):
    """a = (有理数 c, n) は c√n。a + b i の TeX と値"""
    def one(x, body=""):
        c, n = F(x[0]), x[1]
        if c == 0:
            return "0"
        t = tex_frac_root(c.numerator, c.denominator, n)
        return t[:-1] + body if (body and t in ("1", "-1")) else t + body
    return add(one(a), one(b, "i")), complex(float(a[0]) * math.sqrt(a[1]), float(b[0]) * math.sqrt(b[1]))


def rect(R, k):
    """R = (p, n):半径 p√n, 角 kπ/12 の複素数の (TeX, 値)"""
    p, n = F(R[0]), R[1]
    c, s = cos12(k), sin12(k)
    return ctex((p * F(c[0], c[2]), n * c[1]), (p * F(s[0], s[2]), n * s[1]))


def rtex(R):
    p = F(R[0])
    return tex_frac_root(p.numerator, p.denominator, R[1])


def rval(R):
    return float(R[0]) * math.sqrt(R[1])


def arg0(k):
    """−π < θ ≤ π に直す"""
    k = k % 24
    return k - 24 if k > 12 else k


def ang(k, tail=""):
    return pir(F(k, 12), tail)


def polar(R, k):
    a = ang(k)
    a = par(a) if a.startswith("-") else (" " + a if a[0] != "\\" else a)
    r = rtex(R)
    t = rf"\cos{a}+i\sin{a}"
    return t if r == "1" else r + par(t)


def polar_val(R, k):
    return [rval(R), k * PIC / 12]


def z12(R, k):
    return rval(R) * cmath.exp(1j * PIC * k / 12)


QUAD = [2, 3, 4, 8, 9, 10, -2, -3, -4, -8, -9, -10]


def base_z(rng, ms=(1,)):
    """√3+i, 1+i, 1+√3 i の仲間 (R, k)"""
    k = rng.choice(QUAD)
    m = rng.choice(ms)
    return ((m, 2) if k % 3 == 0 else (2 * m, 1)), k


POLAR = r"極形式:$z=r(\cos\theta+i\sin\theta)$, $r=|z|=\sqrt{x^2+y^2}$。"
CR = r"コーシー・リーマンの関係式:$u_x=v_y$, $u_y=-v_x$。"
ORI = "(向きは反時計回り)"


# ============================================================
# 第1章 正則関数
# ============================================================
def g_polar(rng):
    R, k = base_z(rng, (1, 2, 3))
    zt, _ = rect(R, k)
    R2 = (F(R[0]) ** 2 * R[1], 1)
    cands = [(polar(R, arg0(k + 12)), polar_val(R, arg0(k + 12)), r"$\tan\theta=\dfrac{y}{x}$ だけでは偏角は決まらない。点がどの象限にあるかを確かめる。"),
             (polar(R, -k), polar_val(R, -k), r"偏角の符号が逆。虚部の符号を確かめる。"),
             (polar(R2, k), polar_val(R2, k), r"$|z|=\sqrt{x^2+y^2}$。平方根を忘れている。"),
             (polar(R, arg0(6 - k)), polar_val(R, arg0(6 - k)), r"$\cos\theta=\dfrac{x}{r}$, $\sin\theta=\dfrac{y}{r}$。実部と虚部を取り違えている。")]
    rng.shuffle(cands)
    ct, st_ = rect((1, 1), k)[0], ang(k)
    return Problem("極形式", "基本", rf"$z={zt}$ を極形式で表せ。ただし, 偏角 $\theta$ は $-\pi<\theta\le\pi$ とする。",
                   distinct((polar(R, k), polar_val(R, k)), cands), hints=[POLAR, "複素平面に点をかいて, 象限を確かめる。"],
                   solution=[rf"絶対値は $r={rtex(R)}$。",
                             rf"$\dfrac{{z}}{{r}}={ct}=\cos\theta+i\sin\theta$ となる角は $\theta={st_}$。",
                             rf"よって $z={polar(R, k)}$。"], meta=dict(R=R, k=k))


def rpow(R, n):
    """(p√s)^n = p'√s'"""
    p, s = F(R[0]) ** n, R[1]
    return (p * F(s) ** (n // 2), s if n % 2 else 1)


def g_power(rng):
    R, k = base_z(rng)
    n = rng.choice([3, 4, 5, 6, 8, 10] if R[1] == 2 else [3, 4, 5, 6, 7])
    Rn = rpow(R, n)
    zt, _ = rect(R, k)
    ok = rect(Rn, n * k)
    cands = [(*rect(Rn, -n * k), r"偏角の符号が逆。"),
             (*rect(R, n * k), r"絶対値も $n$ 乗する($|z^n|=|z|^n$)。"),
             (*rect((R[0] * n, R[1]), n * k), r"絶対値は $n$ 倍ではなく $n$ 乗。"),
             (*rect(Rn, k), r"偏角を $n$ 倍するのを忘れている。"),
             (*rect(Rn, n * k + 12), r"$n\theta$ から $2\pi$ の整数倍を引くときに, 半周ずれている。")]
    return Problem("ド・モアブルの公式", "標準", rf"$\left({zt}\right)^{{{n}}}$ を $a+bi$ の形で表せ。",
                   distinct(ok, cands), hints=[r"ド・モアブルの公式:$\{r(\cos\theta+i\sin\theta)\}^n=r^n(\cos n\theta+i\sin n\theta)$。", "まず極形式に直す。"],
                   solution=[rf"${zt}={polar(R, k)}$。",
                             rf"絶対値は ${rtex(R) if R[1] == 1 else par(rtex(R))}^{{{n}}}={rtex(Rn)}$, 偏角は ${n}\times{par(ang(k)) if k < 0 else ang(k)}={ang(n * k)}$。",
                             rf"よって $\left({zt}\right)^{{{n}}}={polar(Rn, arg0(n * k))}={ok[0]}$。"],
                   meta=dict(R=R, k=k, n=n))


def rootset(r, ks):
    """根の組の TeX と値(順序によらない)"""
    ks = [arg0(k) for k in ks]
    if len(ks) == 2 and (ks[0] - ks[1]) % 24 == 12:
        k = [q for q in ks if -6 < q <= 6][0]
        t = rect(r, k)[0]
        t = r"z=\pm " + t if ("+" not in t and "-" not in t) else rf"z=\pm\left({t}\right)"
    else:
        t = "z=" + r",\ ".join(rect(r, k)[0] for k in ks)
    v = sorted((z12(r, k) for k in ks), key=lambda z: (round(z.real, 6), round(z.imag, 6)))
    return t, v


ROOTS = ([(2, (2, 1), k) for k in (2, 4, -2, -4, 6)] + [(2, (1, 2), k) for k in (3, -3)] + [(2, (2, 2), 3), (2, (2, 2), -3)]
         + [(3, (r, 1), k) for r in (1, 2, 3) for k in (0, 2, 4, 6)]
         + [(4, (1, 1), 0), (4, (1, 1), 3), (4, (2, 1), 0), (4, (1, 2), 3), (4, (2, 2), 3), (4, (3, 1), 0)])


def root_data(n, r, k):
    Rn = rpow(r, n)
    return Rn, arg0(n * k), [k + j * 24 // n for j in range(n)]


STEP = {2: r"j\pi", 3: r"\frac{2j\pi}{3}", 4: r"\frac{j\pi}{2}"}


def root_sol(n, r, k):
    Rn, K, ks = root_data(n, r, k)
    w = rect(Rn, K)[0]
    pol = polar(Rn, K)
    k0 = F(K, n)
    a0 = pir(k0 / 12)
    step = pir(F(2, n), "") if n > 2 else r"\pi"
    th = add(a0, STEP[n])
    return [rf"${w}={pol}$。",
            rf"$z=r(\cos\theta+i\sin\theta)$ とおくと, $r^{{{n}}}={rtex(Rn)}$ より $r={rtex(r)}$, "
            rf"${n}\theta={add(ang(K), r'2j\pi')}$ より $\theta={th}\ (j={','.join(str(j) for j in range(n))})$。",
            rf"${n}$ 個の解は, 半径 ${rtex(r)}$ の円周上に ${step}$ ごとに並ぶ:${rootset(r, ks)[0]}$。"]


def g_root(rng):
    n, r, k = rng.choice(ROOTS)
    Rn, K, ks = root_data(n, r, k)
    w = rect(Rn, K)[0]

    def cand(rr, kk, why):
        try:
            return [(*rootset(rr, kk), why)]
        except Retry:
            return []
    cands = (cand(Rn, ks, rf"絶対値の ${n}$ 乗根をとるのを忘れている。")
             + cand(r, [-q for q in ks], r"右辺の偏角の符号を確かめる(これは右辺を共役な複素数に変えた方程式の解)。")
             + cand(r, [q + 12 // n for q in ks], r"これは右辺の符号を変えた方程式の解。")
             + cand(r, [k + j * 12 // n for j in range(n)], rf"偏角に加えるのは ${STEP[n]}\ (j=0,1,\ldots)$。解は円周上に等間隔に並ぶ。")
             + cand(r, ks[:1], rf"解は ${n}$ 個ある。")
             + cand((r[0] * n, r[1]), ks, rf"絶対値は ${n}$ 乗して右辺の絶対値になる数。"))
    return Problem("n 乗根", "標準", rf"方程式 $z^{{{n}}}={w}$ の解をすべて求めよ。",
                   distinct(rootset(r, ks), cands), hints=[POLAR, r"両辺の絶対値と偏角を比べる。偏角は $2\pi$ の整数倍だけずれてよい。"],
                   solution=root_sol(n, r, k), meta=dict(n=n, r=r, k=k))


def times_e(E, k, R=(1, 1)):
    """E(e のべき)× 半径 R, 角 k"""
    t, _ = rect(R, k)
    if not E:
        return t
    if k % 6 == 0:
        return {0: E, 6: E + "i", 12: "-" + E, 18: "-" + E + "i"}[k % 24]
    return E + par(t)


def g_exp(rng):
    k = rng.choice(QUAD + [6, -6, 12])
    if rng.random() < .5:
        m = rng.choice([1, 2, 3, 4])
        at, av, E, R = ("" if m == 1 else rf"\log {m}"), m, "", (m, 1)
    else:
        a = rng.choice([1, 2, -1, -2, 3])
        at, av, E, R = str(a), math.exp(a), ex(a), (1, 1)
    z = add(at, ang(k, "i"))

    def c(E_, R_, kk, amp):
        return times_e(E_, kk, R_), amp * cmath.exp(1j * PIC * kk / 12)
    cands = [(*c(E, R, -k, av), r"$e^{iy}=\cos y+i\sin y$。虚部の符号が逆。"),
             (*c(E, R, 6 - k, av), r"$\cos$ と $\sin$ が逆。$e^{iy}=\cos y+i\sin y$。"),
             (*c("", (1, 1), k, 1), r"$|e^z|=e^x$ を掛け忘れている。"),
             (*c(E, R, k + 12, av), r"$\cos y$, $\sin y$ の符号を, 角の象限で確かめる。")]
    ok = c(E, R, k, av)
    ex_t = E or str(R[0])
    head = rf"$e^{{x+iy}}=e^x(\cos y+i\sin y)$ に, $x={at or '0'}$, $y={ang(k)}$ を代入する。"
    return Problem("指数関数の値", "基本", rf"$e^{{{z}}}$ の値を求めよ。", distinct(ok, cands),
                   hints=[r"$e^{x+iy}=e^x(\cos y+i\sin y)$。"],
                   solution=[head, rf"$e^x={ex_t}$, $\cos y+i\sin y={rect((1, 1), k)[0]}$ より, 値は ${ok[0]}$。"],
                   meta=dict(k=k, amp=av))


def logr(R, f=1):
    """f·log R(R = p√n, p は整数)"""
    p, n = int(R[0]), R[1]
    if n == 1:
        return "0" if p == 1 else cr(f, rf"\log {p}")
    return cr(F(f, 2), rf"\log {p * p * n}")


def g_log(rng):
    if rng.random() < .3:
        k, R = rng.choice([6, -6, 12]), (rng.choice([1, 2, 3, 5]), 1)
    else:
        R, k = base_z(rng)
    zt, _ = rect(R, k)
    lr = math.log(rval(R))
    th = PIC * k / 12
    k2 = arg0(k + 12)
    ok = add(logr(R), ang(k, "i")), complex(lr, th)
    cands = []
    if k2 != 0:
        cands.append((add(logr(R), ang(k2, "i")), complex(lr, k2 * PIC / 12), r"偏角が半周ずれている。点のある象限を確かめる。"))
    cands += [(add(logr(R), ang(-k, "i")), complex(lr, -th),
               r"主値の偏角は $-\pi<\mathrm{Arg}\,z\le\pi$ にとる。" if k == 12 else r"偏角の符号が逆。"),
              (add(rtex(R), ang(k, "i")), complex(rval(R), th), r"実部は $|z|$ ではなく $\log|z|$。"),
              (add(logr(R, 2), ang(k, "i")), complex(2 * lr, th), r"$|z|=\sqrt{x^2+y^2}$ の平方根を忘れている。"),
              (add(logr(R), ang(k)), complex(lr + th, 0), r"偏角には $i$ を掛ける:$\mathrm{Log}\,z=\log|z|+i\,\mathrm{Arg}\,z$。")]
    return Problem("対数関数の主値", "基本", rf"$\mathrm{{Log}}\left({zt}\right)$ の値を求めよ。ただし, $\mathrm{{Log}}$ は主値($-\pi<\mathrm{{Arg}}\,z\le\pi$)を表す。",
                   distinct(ok, cands), hints=[r"$\mathrm{Log}\,z=\log|z|+i\,\mathrm{Arg}\,z$。", POLAR],
                   solution=[rf"$\left|{zt}\right|={rtex(R)}$, $\mathrm{{Arg}}\left({zt}\right)={ang(k)}$。",
                             (rf"$\mathrm{{Log}}\left({zt}\right)=\log\sqrt{{2}}{'' if k < 0 else '+'}{ang(k, 'i')}={ok[0]}$。" if R == (1, 2)
                              else rf"$\mathrm{{Log}}\left({zt}\right)=\log|z|+i\,\mathrm{{Arg}}\,z={ok[0]}${'($' + chr(92) + 'log 1=0$)' if R == (1, 1) else ''}。")],
                   meta=dict(R=R, k=k))


def g_expeq(rng):
    R, k = base_z(rng) if rng.random() < .6 else ((rng.choice([1, 2, 3, 5]), 1), rng.choice([0, 6, -6, 12]))
    if R == (1, 1) and k == 0:
        raise Retry
    w = rect(R, k)[0]

    def s(lr, kk, per, lv):
        q = F(kk, 12) % 1 if per == 1 else F(kk, 12)
        n_ = "n" if per == 1 else "2n"
        a = rf"{n_}\pi i" if q == 0 else par(add(n_, tex_fr(q))) + r"\pi i"
        return "z=" + add(lr, a), [lv, float(q % per), per]
    lr, lv = logr(R), math.log(rval(R))
    cands = [(*s(lr, k, 1, lv), r"$e^z$ の周期は $2\pi i$。$n\pi i$ とすると, 右辺の符号が変わる $z$ も入ってしまう。"),
             (*s(lr, -k, 2, lv), r"偏角の符号が逆。"),
             (*s(rtex(R), k, 2, rval(R)), r"$e^x=|w|$ より $x=\log|w|$。"),
             (*s(lr, arg0(k + 12), 2, lv), r"偏角が半周ずれている。右辺のある象限を確かめる。"),
             (*s(logr(R, 2), k, 2, 2 * lv), r"絶対値を求めるときに平方根を忘れている。")]
    ok = s(lr, k, 2, lv)
    return Problem("指数関数の方程式", "標準", rf"方程式 $e^z={w}$ の解をすべて求めよ。ただし, $n$ は整数とする。",
                   distinct(ok, cands), hints=[r"$z=x+iy$ とおくと $e^z=e^x(\cos y+i\sin y)$。絶対値と偏角を比べる。"],
                   solution=[rf"$z=x+iy$ とおくと, $|e^z|=e^x$, $\arg e^z=y$。",
                             rf"右辺の絶対値は ${rtex(R)}$ なので $x={lr}$。偏角は $y={add(ang(k), r'2n\pi')}$。",
                             rf"よって ${ok[0]}$。"], meta=dict(R=R, k=k))


def g_trig(rng):
    fn = rng.choice(["sin", "cos"])
    k = rng.choice([0, 6, 12, 4, 2, 8])
    m = rng.choice([2, 3])
    sg = rng.choice([1, -1])
    ch, sh = (F(m) + F(1, m)) / 2, sg * (F(m) - F(1, m)) / 2
    c, s = cos12(k), sin12(k)
    C, S = (F(c[0], c[2]), c[1]), (F(s[0], s[2]), s[1])

    def mul(x, q):
        return x[0] * q, x[1]
    if fn == "sin":
        ok = ctex(mul(S, ch), mul(C, sh))
        cands = [(*ctex(mul(S, ch), mul(C, -sh)), r"$\sin(x+iy)=\sin x\cosh y+i\cos x\sinh y$。虚部の符号が逆。"),
                 (*ctex(mul(C, ch), mul(S, -sh)), r"これは $\cos z$ の値。"),
                 (*ctex(mul(S, sh), mul(C, ch)), r"$\cosh$ と $\sinh$ が逆。$\cos(iy)=\cosh y$, $\sin(iy)=i\sinh y$。"),
                 (*ctex(mul(S, ch), mul(C, 2 * sh)), r"$\sinh y=\dfrac{e^y-e^{-y}}{2}$ の $\dfrac12$ を忘れている。"),
                 (*ctex(mul(S, 2 * ch), mul(C, sh)), r"$\cosh y=\dfrac{e^y+e^{-y}}{2}$ の $\dfrac12$ を忘れている。")]
        form = r"\sin x\cosh y+i\cos x\sinh y"
    else:
        ok = ctex(mul(C, ch), mul(S, -sh))
        cands = [(*ctex(mul(C, ch), mul(S, sh)), r"$\cos(x+iy)=\cos x\cosh y-i\sin x\sinh y$。虚部の符号が逆。"),
                 (*ctex(mul(S, ch), mul(C, sh)), r"これは $\sin z$ の値。"),
                 (*ctex(mul(C, sh), mul(S, -ch)), r"$\cosh$ と $\sinh$ が逆。$\cos(iy)=\cosh y$, $\sin(iy)=i\sinh y$。"),
                 (*ctex(mul(C, ch), mul(S, -2 * sh)), r"$\sinh y=\dfrac{e^y-e^{-y}}{2}$ の $\dfrac12$ を忘れている。"),
                 (*ctex(mul(C, 2 * ch), mul(S, -sh)), r"$\cosh y=\dfrac{e^y+e^{-y}}{2}$ の $\dfrac12$ を忘れている。")]
        form = r"\cos x\cosh y-i\sin x\sinh y"
    cands = [q for q in cands if abs(q[1]) > 1e-12]
    y = ("-" if sg < 0 else "") + rf"\log {m}"
    z = add("" if k == 0 else ang(k), ("-" if sg < 0 else "") + rf"i\log {m}")
    return Problem("三角関数の値", "標準", rf"$\{fn}\left({z}\right)$ の値を求めよ。", distinct(ok, cands),
                   hints=[r"加法定理と $\cos(iy)=\cosh y$, $\sin(iy)=i\sinh y$ を使う。", rf"$\{fn}(x+iy)={form}$。"],
                   solution=[rf"$x={ang(k)}$, $y={y}$ とする。$\cosh y=\dfrac12\left({m}+\dfrac1{m}\right)={tex_fr(ch)}$, "
                             rf"$\sinh y={'-' if sg < 0 else ''}\dfrac12\left({m}-\dfrac1{m}\right)={tex_fr(sh)}$。",
                             rf"$\{fn}(x+iy)={form}$ に代入すると, 値は ${ok[0]}$。"], meta=dict(fn=fn, k=k, m=m, sg=sg))


def uv(u, v):
    return par(u) + "+" + par(v) + "i"


PTS = [(.7, 1.3), (-1.1, .4), (.3, -.9)]


def g_holo(rng):
    """正則な関数を選ぶ。どの誤答も, コーシー・リーマンの関係式が恒等的には成り立たない"""
    kind = rng.choice(["quad", "cube", "exp"])
    a = rng.choice([1, 2, 3])
    b = rng.choice([-3, -2, -1, 1, 2, 3])
    if kind == "quad":
        def mk(u2, vxy, vy):
            return (uv(add(cr(a, "x^2"), cr(u2, "y^2"), cr(b, "x")), add(cr(vxy, "xy"), cr(vy, "y"))),
                    [complex(a * x * x + u2 * y * y + b * x, vxy * x * y + vy * y) for x, y in PTS])
        ok = mk(-a, 2 * a, b)
        cands = [(*mk(-a, -2 * a, -b), r"これは $\overline{f(z)}$ の形。$u_x=v_y$ が成り立たない。"),
                 (*mk(a, 2 * a, b), r"$u_y=-v_x$ が成り立たない。"),
                 (*mk(-a, a, b), r"$u_x=v_y$ が成り立たない($xy$ の係数を確かめる)。")]
        sol = [rf"$u={add(cr(a, 'x^2'), cr(-a, 'y^2'), cr(b, 'x'))}$, $v={add(cr(2 * a, 'xy'), cr(b, 'y'))}$ とすると, "
               rf"$u_x={add(cr(2 * a, 'x'), str(b))}=v_y$, $u_y={cr(-2 * a, 'y')}=-v_x$。",
               rf"コーシー・リーマンの関係式が成り立ち, 偏導関数は連続なので正則($f(z)={poly([0, b, a])}$)。"]
    elif kind == "cube":
        def mk(u2, v1, v3):
            return (uv(add(cr(a, "x^3"), cr(u2, "xy^2")), add(cr(v1, "x^2y"), cr(v3, "y^3"))),
                    [complex(a * x ** 3 + u2 * x * y * y, v1 * x * x * y + v3 * y ** 3) for x, y in PTS])
        ok = mk(-3 * a, 3 * a, -a)
        cands = [(*mk(-3 * a, -3 * a, a), r"これは $\overline{f(z)}$ の形。$u_x=v_y$ が成り立たない。"),
                 (*mk(-3 * a, 3 * a, a), r"$u_x=v_y$ が成り立たない($y^3$ の符号を確かめる)。"),
                 (*mk(3 * a, 3 * a, a), r"$u_y=-v_x$ が成り立たない。")]
        sol = [rf"$u={add(cr(a, 'x^3'), cr(-3 * a, 'xy^2'))}$, $v={add(cr(3 * a, 'x^2y'), cr(-a, 'y^3'))}$ とすると, "
               rf"$u_x={add(cr(3 * a, 'x^2'), cr(-3 * a, 'y^2'))}=v_y$, $u_y={cr(-6 * a, 'xy')}=-v_x$。",
               rf"コーシー・リーマンの関係式が成り立ち, 偏導関数は連続なので正則($f(z)={cr(a, 'z^3')}$)。"]
    else:
        X, Y = cr(a, "x"), cr(a, "y")

        def mk(sx, f1, sg, f2):
            fs = {"cos": math.cos, "sin": math.sin}
            return (rf"e^{{{cr(sx * a, 'x')}}}\left(\{f1} {Y}{'+' if sg > 0 else '-'}i\{f2} {Y}\right)",
                    [math.exp(sx * a * x) * complex(fs[f1](a * y), sg * fs[f2](a * y)) for x, y in PTS])
        ok = mk(1, "cos", 1, "sin")
        cands = [(*mk(1, "cos", -1, "sin"), r"これは $\overline{f(z)}$ の形。$u_x=v_y$ が成り立たない。"),
                 (*mk(-1, "cos", 1, "sin"), r"$u_x=v_y$ が成り立たない($e$ の指数の符号を確かめる)。"),
                 (*mk(1, "sin", 1, "cos"), r"$u_x=v_y$ が成り立たない($\cos$ と $\sin$ が逆)。")]
        d = cr(a, rf"e^{{{X}}}")
        sol = [rf"$u=e^{{{X}}}\cos {Y}$, $v=e^{{{X}}}\sin {Y}$ とすると, $u_x={d}\cos {Y}=v_y$, $u_y=-{d}\sin {Y}=-v_x$。",
               rf"コーシー・リーマンの関係式が成り立ち, 偏導関数は連続なので正則($f(z)=e^{{{cr(a, 'z')}}}$)。"]
    return Problem("正則かどうかの判定", "基本", r"$z=x+iy$ とする。次の関数のうち, 複素平面全体で正則なものはどれか。",
                   distinct(ok, cands), hints=[CR, r"実部 $u(x,y)$ と虚部 $v(x,y)$ を読み取って, 偏微分する。"], solution=sol,
                   exam_statement=rf"$z=x+iy$ とする。関数 $f(z)={ok[0]}$ が複素平面全体で正則であることを, コーシー・リーマンの関係式を用いて示せ。",
                   exam_answer="", meta=dict(kind=kind, a=a, b=b))


def small_g(rng):
    return G(*rng.choice([(1, 1), (1, -1), (0, 1), (0, -1), (0, 2), (1, 2), (2, 1), (2, -1), (-1, 1), (-1, 2)]))


def g_deriv(rng):
    c = small_g(rng)
    if rng.random() < .5:
        n = rng.choice([2, 3])
        a, b, q = rng.choice([1, 2, -1]), rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([0, 1, 2, -1])
        cs = [G(q), G(b)] + [G(0)] * (n - 2) + [G(a)]
        f = poly(cs)
        dcs = [G(b)] + [G(0)] * (n - 2) + [G(a * n)]
        v = peval(dcs, c)
        cands = [(cx(peval(cs, c)), peval(cs, c), r"これは $f(z)$ の値。微分してから代入する。"),
                 (cx(peval([G(b)] + [G(0)] * (n - 2) + [G(a)], c)), peval([G(b)] + [G(0)] * (n - 2) + [G(a)], c), r"$(z^n)^{\prime}=nz^{n-1}$ の係数 $n$ を忘れている。"),
                 (cx(v.conj), v.conj, r"$i^2=-1$ の計算と, 虚部の符号を確かめる。"),
                 (cx(v - b), v - b, r"1次の項の微分を忘れている。")]
        sol = [rf"$f^{{\prime}}(z)={poly(dcs)}$(実関数と同じ公式で微分できる)。", rf"$f^{{\prime}}\left({cx(c)}\right)={cx(v)}$。"]
    else:
        p, q = rng.sample([-3, -2, -1, 0, 1, 2, 3], 2)
        if c + q == 0:
            raise Retry
        f = frac(lin(-p), lin(-q))
        v = G(q - p) / ((c + q) * (c + q))
        if max(v.re.denominator, v.im.denominator) > 4:
            raise Retry
        cands = [(cx(-v), -v, r"商の微分の分子は $g^{\prime}h-gh^{\prime}$。順番が逆。"),
                 (cx(G(q - p) / (c + q)), G(q - p) / (c + q), r"商の微分の分母は $h^2$。2乗を忘れている。"),
                 (cx(v.conj), v.conj, r"分母の実数化のときの, 虚部の符号を確かめる。"),
                 (cx((c + p) / (c + q)), (c + p) / (c + q), r"これは $f(z)$ の値。微分してから代入する。")]
        den = f"({lin(-q)})^2" if q else "z^2"
        sol = [rf"商の微分公式より $f^{{\prime}}(z)=\dfrac{{{f'({lin(-q)})' if q else 'z'}-{f'({lin(-p)})' if p else 'z'}}}{{{den}}}={'-' if q < p else ''}{frac(str(abs(q - p)), den)}$。",
               rf"$z={cx(c)}$ のとき, 分母は $\left({cx(c + q)}\right)^2={cx((c + q) * (c + q))}$ なので, $f^{{\prime}}\left({cx(c)}\right)={cx(v)}$。"]
    return Problem("微分係数", "基本", rf"$f(z)={f}$ のとき, 微分係数 $f^{{\prime}}\left({cx(c)}\right)$ を求めよ。",
                   distinct((cx(v), v), cands), hints=["正則関数の微分は, 実関数と同じ公式(和, 積, 商, 合成関数)で計算できる。"], solution=sol, meta=dict(c=c, v=v))


def harm_data(rng):
    """f(z) = α z^n + β z(f(0)=0)と, その実部・虚部"""
    n = rng.choice([2, 2, 3])
    p, q = rng.choice([(1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (2, 0), (2, 1), (0, 2), (-1, 0)] if n == 2 else [(1, 0), (0, 1), (0, -1), (-1, 0)])
    r, s = rng.choice([(1, 0), (2, 0), (-3, 0), (3, 0), (0, 1), (0, 2), (0, -1), (1, 2), (2, -1), (-1, 1), (-2, 0), (0, -3)])
    al, be = G(p, q), G(r, s)
    if n == 2:
        u = add(cr(p, "x^2"), cr(-p, "y^2"), cr(-2 * q, "xy"), cr(r, "x"), cr(-s, "y"))
        v = add(cr(q, "x^2"), cr(-q, "y^2"), cr(2 * p, "xy"), cr(s, "x"), cr(r, "y"))
        ux = add(cr(2 * p, "x"), cr(-2 * q, "y"), cr(r))
        uy = add(cr(-2 * q, "x"), cr(-2 * p, "y"), cr(-s))
        vy_int = add(cr(2 * p, "xy"), cr(-q, "y^2"), cr(r, "y"))
        rest = add(cr(q, "x^2"), cr(s, "x"))
        uxx = cr(2 * p)
        uyy = cr(-2 * p)
    else:
        u = add(cr(p, "x^3"), cr(-3 * q, "x^2y"), cr(-3 * p, "xy^2"), cr(q, "y^3"), cr(r, "x"), cr(-s, "y"))
        v = add(cr(q, "x^3"), cr(3 * p, "x^2y"), cr(-3 * q, "xy^2"), cr(-p, "y^3"), cr(s, "x"), cr(r, "y"))
        ux = add(cr(3 * p, "x^2"), cr(-6 * q, "xy"), cr(-3 * p, "y^2"), cr(r))
        uy = add(cr(-3 * q, "x^2"), cr(-6 * p, "xy"), cr(3 * q, "y^2"), cr(-s))
        vy_int = add(cr(3 * p, "x^2y"), cr(-3 * q, "xy^2"), cr(-p, "y^3"), cr(r, "y"))
        rest = add(cr(q, "x^3"), cr(s, "x"))
        uxx = add(cr(6 * p, "x"), cr(-6 * q, "y"))
        uyy = add(cr(-6 * p, "x"), cr(6 * q, "y"))
    return dict(n=n, al=al, be=be, u=u, v=v, ux=ux, uy=uy, vy_int=vy_int, rest=rest, uxx=uxx, uyy=uyy)


def zpoly(n, al, be):
    cs = [G(0), be] + [G(0)] * (n - 2) + [al]
    return poly(cs)


def zvals(n, al, be):
    return [complex(al) * z ** n + complex(be) * z for z in (.7 + .4j, -.3 + 1.1j, 1.2 - .5j)]


def harm_sol(d):
    return [rf"$u_{{xx}}={d['uxx']}$, $u_{{yy}}={d['uyy']}$ より $u_{{xx}}+u_{{yy}}=0$ なので, $u$ は調和関数。",
            rf"$v_y=u_x={d['ux']}$ を $y$ で積分して $v={d['vy_int']}+\varphi(x)$。" if d["vy_int"] != "0" else rf"$v_y=u_x=0$ より $v=\varphi(x)$。",
            rf"$v_x=-u_y={neg(d['uy'])}$ と比べると $\varphi(x)={d['rest']}+C$($C$ は定数)。" if d["rest"] != "0"
            else rf"$v_x=-u_y={neg(d['uy'])}$ と比べると $\varphi(x)=C$($C$ は定数)。"]


def neg(s):
    """和の式の符号を変える(1段の和だけ)"""
    if s == "0":
        return "0"
    out = s if s.startswith("-") else "+" + s
    out = out.translate(str.maketrans("+-", "-+"))
    return out[1:] if out.startswith("+") else out


def g_harm(rng):
    d = harm_data(rng)
    n, al, be = d["n"], d["al"], d["be"]

    def c(a, b):
        return zpoly(n, a, b), zvals(n, a, b)
    cands = []
    if al.im or be.im:
        cands.append((*c(al.conj, be.conj), r"$i$ のつく係数の符号が逆。$v_x=-u_y$ の符号を確かめる。"))
        if al.re or be.re:
            cands.append((*c(G(al.re), G(be.re)), r"$xy$ や $y$ の項から, $i$ のつく係数が出てくる。"))
    cands += [(*c(al.conj, be), r"$z^n$ の係数の虚部の符号を確かめる。"), (*c(al, be.conj), r"$z$ の係数の虚部の符号を確かめる。"),
              (*c(al, -be), r"1次の項の符号を確かめる。"), (*c(al * I, be * I), r"これは虚部が与えられた関数になる関数($i$ 倍)。"),
              (*c(al * 2, be), r"$x$ だけの項($y=0$ とおいた式)と係数を比べる。"), (*c(-al, be), r"$x$ だけの項と符号を比べる。")]
    fz = zpoly(n, al, be)
    return Problem("調和関数から正則関数を求める", "標準", rf"$z=x+iy$ とする。調和関数 $u(x,y)={d['u']}$ を実部とする正則関数 $f(z)$ で, $f(0)=0$ を満たすものを求めよ。",
                   distinct((fz, zvals(n, al, be)), cands), hints=[CR, r"$v_y=u_x$ を $y$ で積分し, $v_x=-u_y$ と比べて残りを決める。"],
                   solution=harm_sol(d) + [rf"$f(0)=0$ より $C=0$, $v={d['v']}$。$f=u+iv$ で $y=0$, $x=z$ とおくと $f(z)={fz}$。"], meta=d)


def g_map2(rng):
    kind = rng.choice(["x", "y", "hyp", "xy", "circle"])
    if kind in ("x", "y"):
        a = rng.choice([1, 2, 3])
        A, B = a * a, 4 * a * a
        X = {"xu": (rf"u={A}-\frac{{v^2}}{{{B}}}", [1, A, B]), "yu": (rf"u=\frac{{v^2}}{{{B}}}-{A}", [2, A, B]),
             "xv": (rf"v={A}-\frac{{u^2}}{{{B}}}", [3, A, B]), "li": (rf"u={A}", [4, A, 0])}
        ok = X["xu"] if kind == "x" else X["yu"]
        other = X["yu"] if kind == "x" else X["xu"]
        cands = [(*other, rf"これは直線 ${'y' if kind == 'x' else 'x'}={a}$ の像。"), (*X["xv"], r"$u=x^2-y^2$, $v=2xy$。$u$ と $v$ が逆。"),
                 (*X["li"], r"直線の像は放物線になる。$x$, $y$ の片方を消去する。")]
        st = rf"直線 ${kind}={a}$"
        sol = ([rf"$x={a}$ のとき $u={A}-y^2$, $v={2 * a}y$。", rf"$y=\dfrac{{v}}{{{2 * a}}}$ を代入して ${ok[0]}$(放物線)。"] if kind == "x"
               else [rf"$y={a}$ のとき $u=x^2-{A}$, $v={2 * a}x$。", rf"$x=\dfrac{{v}}{{{2 * a}}}$ を代入して ${ok[0]}$(放物線)。"])
    elif kind == "hyp":
        a = rng.choice([1, 2, 3, 4, -1, -2, -3])
        ok = (rf"u={a}", [4, a])
        cands = [(rf"v={a}", [5, a], r"$x^2-y^2$ は $w=z^2$ の実部 $u$。"), (rf"u={a * a}" if a * a != a else r"u=2", [4, a * a if a * a != a else 2], r"$u=x^2-y^2$ がそのまま一定の値になる。"),
                 (rf"v={2 * a}", [5, 2 * a], r"$v=2xy$ は一定にならない。"), (rf"u={-a}", [4, -a], r"$u=x^2-y^2$ の符号を確かめる。")]
        st = rf"双曲線 $x^2-y^2={a}$"
        sol = [r"$w=z^2=(x^2-y^2)+2xyi$ なので $u=x^2-y^2$, $v=2xy$。", rf"よって ${ok[0]}$($v$ 軸に平行な直線)。"]
    elif kind == "xy":
        a = rng.choice([1, 2, 3, -1, -2, -3])
        ok = (rf"v={2 * a}", [5, 2 * a])
        cands = [(rf"v={a}", [5, a], r"$v=2xy$。係数 $2$ を忘れている。"), (rf"u={2 * a}", [4, 2 * a], r"$xy$ は虚部 $v=2xy$ に現れる。"),
                 (rf"u={a}", [4, a], r"$xy$ は虚部 $v=2xy$ に現れる。")]
        st = rf"双曲線 $xy={a}$"
        sol = [r"$w=z^2=(x^2-y^2)+2xyi$ なので $u=x^2-y^2$, $v=2xy$。", rf"よって ${ok[0]}$($u$ 軸に平行な直線)。"]
    else:
        a = rng.choice([2, 3, 4, 5])
        ok = (rf"|w|={a * a}", [6, a * a])
        cands = [(rf"|w|={a}", [6, a], r"$|w|=|z|^2$。"), (rf"|w|={2 * a}", [6, 2 * a], r"絶対値は $2$ 倍ではなく $2$ 乗になる。"),
                 (rf"|w-{a}|={a}", [7, a], r"原点を中心とする円の像は, 原点を中心とする円。"), (rf"u={a * a}", [4, a * a], r"$|w|=\sqrt{u^2+v^2}$ が一定。")]
        st = rf"円 $|z|={a}$"
        sol = [r"$|w|=|z^2|=|z|^2$。", rf"よって ${ok[0]}$。$z$ が1周すると $w$ は同じ円を2周する。"]
    return Problem("写像 w = z² による像", "基本", rf"関数 $w=z^2$ によって, $z$ 平面の{st} は $w$ 平面のどのような図形に写るか。ただし, $z=x+iy$, $w=u+iv$ とする。",
                   distinct(ok, cands), hints=[r"$w=(x+iy)^2$ の実部 $u$ と虚部 $v$ を $x$, $y$ で表す。"], solution=sol, meta=dict(kind=kind, a=a))


def circ(c, r, v="w"):
    """円 |v − c| = r"""
    return rf"\left|{lin(c, v)}\right|={tex_fr(r)}", [1, complex(c), float(r)]


def line(part, a):
    return rf"\mathrm{{{part}}}\,w={tex_fr(a)}", [2 if part == "Re" else 3, float(a)]


def g_invmap(rng):
    kind = rng.choice(["line", "thru", "circle"])
    im = rng.random() < .5
    e = I if im else G(1)
    P = "Im" if im else "Re"
    a = rng.choice([1, 2, 3, -1, -2, F(1, 2)])
    if kind == "line":
        c = (e * a).conj / (2 * a * a)
        r = abs(F(1, 2) / a)
        ok = circ(c, r)
        cands = [(*circ(-c, r), r"$\dfrac1z=\dfrac{\overline z}{|z|^2}$。中心の符号を確かめる。"), (*line(P, F(1) / a), r"原点を通らない直線の像は, 原点を通る円。"),
                 (*circ(2 * c, 2 * r), r"平方完成のときの $\dfrac12$ を確かめる。"), (*circ(0, abs(F(1) / a)), r"円は原点を中心とするのではなく, 原点を通る。")]
        st = rf"直線 $\mathrm{{{P}}}\,z={tex_fr(a)}$"
        k = F(1) / a
        eq = "v" if im else "u"
        xy = rf"y=-\dfrac{{v}}{{u^2+v^2}}" if im else rf"x=\dfrac{{u}}{{u^2+v^2}}"
        sol = [rf"$z=\dfrac1w$ より ${xy}$。これが ${tex_fr(a)}$ に等しいので $u^2+v^2{'+' if (im and k > 0) or (not im and k < 0) else '-'}{cr(abs(k), eq)}=0$。",
               rf"平方完成すると ${ok[0]}$(原点を通る円。原点は $z=\infty$ に対応する)。"]
    elif kind == "thru":
        v = F(1, 2) / a * (-1 if im else 1)
        ok = line(P, v)
        cands = [(*line(P, -v), r"$\dfrac1z=\dfrac{\overline z}{|z|^2}$。符号を確かめる。"), (*circ((e * a).conj / (2 * a * a), abs(v)), r"原点を通る円の像は直線($z=0$ が $w=\infty$ に写る)。"),
                 (*line("Re" if im else "Im", v), r"実部と虚部を取り違えている。"), (*line(P, 2 * v), r"円の方程式を展開したときの係数 $2$ を確かめる。")]
        st = rf"円 $\left|{lin(e * a)}\right|={tex_fr(abs(a))}$"
        sol = [rf"$|z|^2-2\,\mathrm{{Re}}\left(\overline{{a}}z\right)=0$($a={cx(e * a)}$)に $z=\dfrac1w$ を代入して $|w|^2$ を掛けると, $1-2\,\mathrm{{Re}}\left(\overline{{a}}\,\overline{{w}}\right)=0$。",
               rf"$w=u+iv$ とおくと ${'1+' if (im and a > 0) or (not im and a < 0) else '1-'}{cr(2 * abs(a), 'v' if im else 'u')}=0$, よって ${ok[0]}$。"]
    else:
        a = rng.choice([2, 3, -2, -3, 1, -1])
        r = rng.choice([q for q in (1, 2, 3) if q != abs(a)])
        D = F(a * a - r * r)
        c, R = (e * a).conj / D, abs(F(r) / D)
        ok = circ(c, R)
        cands = [(*circ(-c, R), r"$\dfrac1z=\dfrac{\overline z}{|z|^2}$。中心の符号を確かめる。"), (*circ(G(1) / (e * a), F(1, r)), r"中心と半径を, それぞれ逆数にしただけでは正しくない。"),
                 (*circ(c, F(1, r)), r"半径は $\dfrac{r}{\left||a|^2-r^2\right|}$。"), (*circ(c, abs(F(1) / D)), r"半径の分子の $r$ を忘れている。"),
                 (*circ((e * a).conj, r), r"共役をとっただけ。$|z|^2$ で割る必要がある。")]
        st = rf"円 $\left|{lin(e * a)}\right|={r}$"
        A = cx(e * a)
        sol = [rf"$a={A}$ とすると, 円の方程式は $|z|^2-2\,\mathrm{{Re}}\left(\overline{{a}}z\right)+{tex_fr(D) if D > 0 else par(tex_fr(D))}=0$。$z=\dfrac1w$ を代入して $|w|^2$ を掛け, $w$ の式にする。",
               rf"平方完成すると, 中心 $\dfrac{{\overline{{a}}}}{{|a|^2-{r * r}}}={cx(c)}$, 半径 $\dfrac{{{r}}}{{\left||a|^2-{r * r}\right|}}={tex_fr(R)}$ の円:${ok[0]}$。"]
    return Problem("写像 w = 1/z による像", "標準", rf"関数 $w=\dfrac{{1}}{{z}}$ によって, $z$ 平面の{st} は $w$ 平面のどのような図形に写るか。",
                   distinct(ok, cands), hints=[r"$z=\dfrac1w$ を代入して, $w$ の方程式に直す。", r"円や直線は, 円または直線に写る。原点を通る図形は, 直線に写る。"], solution=sol,
                   meta=dict(kind=kind, im=im, a=a))


# ---------- 第1章 誘導問題 ----------
def guided_root(rng):
    n, r, k = rng.choice([q for q in ROOTS if q[2] != 0 or q[0] == 2])
    Rn, K, ks = root_data(n, r, k)
    w = rect(Rn, K)[0]
    s = root_sol(n, r, k)
    return ExamItem("極形式と n 乗根", rf"複素数 $w={w}$ について, 次の問いに答えよ.",
                    [Part(r"$w$ を極形式で表せ. ただし, 偏角 $\theta$ は $-\pi<\theta\le\pi$ とする.", polar(Rn, K),
                          [rf"$|w|={rtex(Rn)}$, $\dfrac{{w}}{{|w|}}={rect((1, 1), K)[0]}$ より, 偏角は ${ang(K)}$。よって $w={polar(Rn, K)}$。"]),
                     Part(rf"方程式 $z^{{{n}}}=w$ の解をすべて求めよ.", rootset(r, ks)[0], s[1:])], meta=dict(n=n, r=r, k=k))


def guided_holo(rng):
    p, q = rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, 3, -1, -2, -3])
    r = rng.choice([1, 2, 3, 4, -1, -2, -3])
    u = add(cr(p, "x^2"), cr(-2 * q, "xy"), "ay^2", cr(r, "x"))
    v = add(cr(q, "x^2"), "bxy", "cy^2", cr(r, "y"))
    d = poly([G(r), G(2 * p, 2 * q)])
    return ExamItem("コーシー・リーマンの関係式と導関数", rf"$z=x+iy$ とし, $u={u}$, $v={v}$ とおく. 関数 $f(z)=u+iv$ が複素平面全体で正則であるとき, 次の問いに答えよ.",
                    [Part("実数の定数 $a$, $b$, $c$ の値を求めよ.", rf"a={-p},\ b={2 * p},\ c={-q}",
                          [rf"$u_x=v_y$ より ${add(cr(2 * p, 'x'), cr(-2 * q, 'y'), str(r))}={add('bx', '2cy', str(r))}$, "
                           rf"$u_y=-v_x$ より ${add(cr(-2 * q, 'x'), '2ay')}={add(cr(-2 * q, 'x'), '-by')}$。",
                           rf"係数を比べて $b={2 * p}$, $c={-q}$, $a=-\dfrac b2={-p}$。"]),
                     Part(r"導関数 $f^{\prime}(z)$ を $z$ の式で表せ.", rf"f^{{\prime}}(z)={d}",
                          [rf"$f^{{\prime}}(z)=u_x+iv_x={par(add(cr(2 * p, 'x'), cr(-2 * q, 'y'), str(r)))}+{par(add(cr(2 * q, 'x'), cr(2 * p, 'y')))}i$。",
                           rf"$x+iy=z$ でまとめると $f^{{\prime}}(z)={d}$。"])], meta=dict(p=p, q=q, r=r))


def guided_harm(rng):
    d = harm_data(rng)
    fz = zpoly(d["n"], d["al"], d["be"])
    s = harm_sol(d)
    return ExamItem("調和関数と正則関数", rf"$z=x+iy$ とし, $u(x,y)={d['u']}$ とおく. 次の問いに答えよ.",
                    [Part(r"$u$ が調和関数であることを確かめ, $u+iv$ が正則になる関数 $v(x,y)$ のうち, $v(0,0)=0$ を満たすものを求めよ.", rf"v={d['v']}",
                          s + [rf"$v(0,0)=0$ より $C=0$。よって $v={d['v']}$。"]),
                     Part(r"正則関数 $f(z)=u+iv$ を $z$ の式で表せ.", rf"f(z)={fz}",
                          [rf"$f(z)=u(x,y)+iv(x,y)$ で $y=0$, $x=z$ とおくと $f(z)={fz}$。"])], meta=d)


# ============================================================
# 第2章 積分
# ============================================================
def pmul(a, b):
    out = [G(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = out[i + j] + x * y
    return out


def pint(cs):
    """∫_0^1"""
    return sum((c / F(n + 1) for n, c in enumerate(cs)), G(0))


def pder(cs):
    return [c * n for n, c in enumerate(cs)][1:]


def g_line(rng):
    p, q = rng.choice([1, 2, 3]), rng.choice([-2, -1, 1, 2, 3])
    kind = rng.choice(["seg", "par1", "par2"])
    z = {"seg": [G(0), G(p, q)], "par1": [G(0), G(p), G(0, q)], "par2": [G(0), G(0, q), G(p)]}[kind]
    zb = [c.conj for c in z]
    re = [G(c.re) for c in z]
    im = [G(c.im) for c in z]
    fn = rng.choice(["bar", "re", "im"])
    f = {"bar": zb, "re": re, "im": im}[fn]
    ft = {"bar": r"\overline{z}", "re": r"\left(\mathrm{Re}\,z\right)", "im": r"\left(\mathrm{Im}\,z\right)"}[fn]
    dz = pder(z)
    v = pint(pmul(f, dz))
    v2, v3 = pint(pmul(z, dz)), pint(f)
    path = poly(z, "t") if kind == "seg" else add(*sorted([cg(c, pw("t", n)) for n, c in enumerate(z) if n], key=lambda x: "i" in x))
    cands = [(cx(v2), v2, rf"これは $\displaystyle\int_Cz\,dz$ の値。被積分関数は ${ft.replace(chr(92) + 'left(', '').replace(chr(92) + 'right)', '')}$。"),
             (cx(v3), v3, r"$dz=z^{\prime}(t)\,dt$ の $z^{\prime}(t)$ を掛け忘れている。"),
             (cx(v.conj), v.conj, r"虚部の符号を確かめる。"), (cx(-v), -v, r"向きが逆($-C$ に沿う積分の値)。"), (cx(v * 2), v * 2, r"$t$ で積分したときの係数を確かめる。")]
    if v == 0:
        raise Retry
    integrand = poly(pmul(f, dz), "t")
    return Problem("曲線に沿う複素積分", "基本", rf"曲線 $C:z={path}\ (0\le t\le1)$ に沿う積分 $\displaystyle\int_C{ft}\,dz$ の値を求めよ。",
                   distinct((cx(v), v), cands), hints=[r"$\displaystyle\int_Cf(z)\,dz=\int_0^1f(z(t))\,z^{\prime}(t)\,dt$。"],
                   solution=[rf"$z^{{\prime}}(t)={poly(dz, 't')}$, 曲線上で被積分関数は ${poly(f, 't')}$。",
                             rf"$\displaystyle\int_0^1{par(integrand)}dt={cx(v)}$。"], meta=dict(z=z, f=fn, v=v))


def g_prim(rng):
    n = rng.choice([1, 1, 2])
    a = rng.choice([2, 4, -2, 6]) if n == 1 else rng.choice([3, 6, -3])
    b = rng.choice([0, 1, 2, 3, -1, -2])
    st_, en = G(*rng.choice([(0, 0), (0, 0), (1, 0), (0, 1), (-1, 0)])), small_g(rng)
    if st_ == en:
        raise Retry
    cs = [G(b)] + [G(0)] * (n - 1) + [G(a)]
    Fc = [G(0), G(b)] + [G(0)] * (n - 1) + [G(F(a, n + 1))]
    v = peval(Fc, en) - peval(Fc, st_)
    if v == 0:
        raise Retry
    bad = [G(0), G(b)] + [G(0)] * (n - 1) + [G(a)]
    w = peval(bad, en) - peval(bad, st_)
    f1 = peval(cs, en) - peval(cs, st_)
    cands = [(cx(w), w, r"$z^n$ の原始関数は $\dfrac{z^{n+1}}{n+1}$。$\dfrac{1}{n+1}$ を忘れている。"), (cx(f1), f1, r"$f$ ではなく, 原始関数 $F$ の値の差を求める。"),
             (cx(-v), -v, r"$F(\text{終点})-F(\text{始点})$。順番が逆。"), (cx(v.conj), v.conj, r"$i^2=-1$ の計算と, 虚部の符号を確かめる。")]
    f = poly(cs)
    return Problem("原始関数を使う複素積分", "基本", rf"$C$ を点 ${cx(st_)}$ から点 ${cx(en)}$ への曲線とする。$\displaystyle\int_C{par(f) if b else f}\,dz$ の値を求めよ。",
                   distinct((cx(v), v), cands), hints=[r"複素平面全体で正則な関数の積分は, 両端の点だけで決まる:$\displaystyle\int_Cf(z)\,dz=F(\text{終点})-F(\text{始点})$。"],
                   solution=[rf"$f(z)={f}$ は複素平面全体で正則で, 原始関数は $F(z)={poly(Fc)}$。",
                             rf"$F\left({cx(en)}\right)-F\left({cx(st_)}\right)={cx(v)}$。"], meta=dict(cs=cs, a=st_, b=en, v=v))


def g_cauchy(rng):
    r = rng.choice([2, 3])
    c = rng.choice([G(1), G(-1), G(0, 1), G(0, -1)])
    b = rng.choice([r + 1, -r - 1, r + 2, -r - 2])
    m = rng.choice([1, 2, 3])
    W = lambda s: rf"\int_C{s}\,dz"
    zeros = [(W(frac("1", lin(b))), rf"$\dfrac{{1}}{{{lin(b)}}}$ の特異点 $z={b}$ は $C$ の外部にあるので, $C$ とその内部で正則。コーシーの積分定理より $0$。"),
             (W(frac("e^z", lin(b))), rf"特異点 $z={b}$ は $C$ の外部にあるので, $C$ とその内部で正則。コーシーの積分定理より $0$。"),
             (W(frac("z", rf"z^2+{(r + 1) ** 2}")), rf"特異点 $z=\pm{r + 1}i$ は $C$ の外部にあるので, $C$ とその内部で正則。コーシーの積分定理より $0$。"),
             (W(rf"{pw('z', m)}e^{{z}}"), rf"${pw('z', m)}e^z$ は複素平面全体で正則。コーシーの積分定理より $0$。"),
             (W(frac("1", lp(c, n=2))), rf"特異点 $z={cx(c)}$ は $C$ の内部にあるが, $n\ne1$ のとき $\displaystyle\int_C\dfrac{{dz}}{{(z-a)^n}}=0$(原始関数 $-\dfrac{{1}}{{{lin(c)}}}$ がある)。")]
    non = [(W(frac("1", lin(c))), rf"特異点 $z={cx(c)}$ が $C$ の内部にある。値は $2\pi i$。"), (W(r"\overline{z}"), rf"$\overline z$ は正則でない。値は ${pir(2 * r * r, 'i')}$。"),
           (W(r"\left(\mathrm{Re}\,z\right)"), rf"$\mathrm{{Re}}\,z$ は正則でない。値は ${pir(r * r, 'i')}$。"), (W(frac("e^z", "z^2")), r"$z=0$ は2位の極で, 留数は $1$。値は $2\pi i$。"),
           (W(frac(r"\cos z", "z")), r"特異点 $z=0$ が $C$ の内部にある。値は $2\pi i$。")]
    z0, w3 = rng.choice(zeros), rng.sample(non, 3)
    ch = [Choice(z0[0], True, value=[0j])] + [Choice(t, why=w, value=[1 + 0j]) for t, w in w3]
    vals_ = [rf"・$\displaystyle{t}$:{w}" for t, w in w3]
    return Problem("コーシーの積分定理", "基本", rf"$C$ を円 $|z|={r}$ {ORI} とする。次の積分のうち, 値が $0$ になるものはどれか。", ch,
                   hints=["被積分関数が, $C$ とその内部で正則かどうかを調べる。", r"$\displaystyle\int_C\dfrac{dz}{(z-a)^n}$($a$ は $C$ の内部)は, $n=1$ のとき $2\pi i$, $n\ne1$ の整数のとき $0$。"],
                   solution=[z0[1]] + vals_, exam_statement=rf"$C$ を円 $|z|={r}$ {ORI} とする。積分 $\displaystyle{z0[0]}$ の値を求めよ。", exam_answer="0", exam_solution=[z0[1]], meta=dict(r=r))


def g_formula(rng):
    r = rng.choice([2, 3])
    kind = rng.choice(["poly", "lin", "exp"])
    if kind == "poly":
        a = rng.choice([G(1), G(-1), G(0, 1), G(0, -1), G(1, 1)])
        cs = [G(rng.choice([-2, -1, 1, 2, 3])), G(rng.choice([-3, -1, 0, 1, 2])), G(1)]
        ft, den, m = poly(cs), lin(a), 1
    elif kind == "lin":
        m, k = rng.choice([(2, 1), (2, -1), (3, 1), (3, 2), (3, -2), (2, 3)])
        a = G(F(k, m))
        cs = [G(rng.choice([1, 2, -1])), G(rng.choice([1, 2, 3])), G(rng.choice([0, 1]))]
        ft, den = poly(cs), poly([G(-k), G(m)])
    else:
        a, m, c = rng.choice([1, -1]), 1, rng.choice([1, 2, 3, -1, -2])
        ft, den = ex(c, "z"), lin(a)

        def V(co, a_):
            return pii(co, ex(c * a_)), complex(co) * PIC * math.exp(c * a_)
        ok = V(2 * I, a)
        cands = [(ex(c * a), math.exp(c * a), r"$2\pi i$ を掛け忘れている。"), (*V(2 * I, -a), rf"代入するのは $z={a}$。"),
                 (*V(I * 2 * c, a), r"$f^{\prime}$ ではなく $f$ の値を使う(分母は1次)。"), (*V(G(2), a), r"$2\pi i$ の $i$ を忘れている。"), ("0", 0, rf"特異点 $z={a}$ は $C$ の内部にあるので $0$ にはならない。")]
        val = ex(c * a)
    if kind != "exp":
        fa = peval(cs, a)
        v = 2 * I * fa / m
        if fa == 0:
            raise Retry

        def V(x):
            return pii(x), complex(x) * PIC
        ok = V(v)
        nega = 2 * I * peval(cs, -a) / m
        cands = [(cx(fa / m), fa / m, r"$2\pi i$ を掛け忘れている。"), (*V(v * m), rf"${den}={m}\left({lin(a)}\right)$ なので, $\dfrac{{1}}{{{m}}}$ が必要。"), (*V(nega), rf"代入するのは $z={cx(a)}$。"),
                 (*V(-v), "符号を確かめる。"), ("0", 0, rf"特異点 $z={cx(a)}$ は $C$ の内部にあるので $0$ にはならない。")]
        val = cx(fa)
    f_name = "" if m == 1 else rf"(${den}={m}\left({lin(a)}\right)$ と直す)"
    return Problem("コーシーの積分表示", "基本", rf"$C$ を円 $|z|={r}$ {ORI} とする。$\displaystyle\int_C{frac(ft, den)}\,dz$ の値を求めよ。",
                   distinct(ok, cands), hints=[r"$\displaystyle\int_C\dfrac{f(z)}{z-a}\,dz=2\pi i\,f(a)$($a$ は $C$ の内部)。"],
                   solution=[rf"$f(z)={ft}$ は $C$ とその内部で正則で, $z={cx(a)}$ は $C$ の内部にある{f_name}。",
                             rf"$f\left({cx(a)}\right)={val}$ より, 積分の値は ${'2' + chr(92) + 'pi i' if m == 1 else frac(r'2' + chr(92) + 'pi i', str(m))}\cdot{pr(val)}={ok[0]}$。"],
                   meta=dict(kind=kind, r=r))


def g_dformula(rng):
    n = rng.choice([1, 2, 3])
    r = 2
    kind = rng.choice(["exp", "pow", "cos", "sin"])
    fac = math.factorial(n)
    if kind == "exp":
        a, c = rng.choice([0, 1, -1]), rng.choice([1, 2, 3, -1, -2])
        ft, E, ev = ex(c, "z"), ex(c * a), math.exp(c * a)
        dn, dn1 = F(c) ** n, F(c) ** (n + 1)
        der = rf"f^{{({n})}}(z)={cr(F(c) ** n, ft)}" if n > 1 else rf"f^{{\prime}}(z)={cr(c, ft)}"
    elif kind == "pow":
        a, m = rng.choice([1, -1]), rng.choice([q for q in (3, 4, 5, 6) if q >= n + 1])
        ft, E, ev = f"z^{{{m}}}", "", 1
        dn = F(math.perm(m, n)) * a ** (m - n)
        dn1 = F(math.perm(m, n + 1)) * a ** (m - n - 1)
        der = rf"f^{{({n})}}(z)={cr(math.perm(m, n), pw('z', m - n))}" if n > 1 else rf"f^{{\prime}}(z)={m}{pw('z', m - 1)}"
    else:
        a, c = 0, rng.choice([1, 2, 3])
        ft, E, ev = rf"\{kind} {cr(c, 'z')}", "", 1
        cyc = {"cos": [1, 0, -1, 0], "sin": [0, 1, 0, -1]}[kind]
        dn, dn1 = F(cyc[n % 4] * c ** n), F(cyc[(n + 1) % 4] * c ** (n + 1))
        if dn == 0:
            raise Retry
        g = {("cos", 2): rf"-{cr(c * c, rf'{chr(92)}cos {cr(c, chr(122))}')}", ("sin", 1): rf"{cr(c, rf'{chr(92)}cos {cr(c, chr(122))}')}", ("sin", 3): rf"-{cr(c ** 3, rf'{chr(92)}cos {cr(c, chr(122))}')}"}[(kind, n)]
        der = rf"f^{{({n})}}(z)={g}" if n > 1 else rf"f^{{\prime}}(z)={g}"

    def V(co):
        return pii(I * co, E), 1j * PIC * float(co) * ev
    ok = V(2 * dn / fac)
    cands = [(*V(2 * dn), rf"$\dfrac{{1}}{{n!}}$ を忘れている($n={n}$)。"), (*V(2 * dn1 / math.factorial(n + 1)), rf"分母が $(z-a)^{{{n + 1}}}$ のとき, 使うのは第 ${n}$ 次導関数。"),
             (cr(dn / fac, E) if E else tex_fr(dn / fac), float(dn / fac) * ev, r"$2\pi i$ を掛け忘れている。"), (*V(-2 * dn / fac), r"微分したときの符号を確かめる。"),
             ("0", 0, rf"$z={a}$ は $C$ の内部にあるので, 一般には $0$ にならない。"), (*V(dn / fac), r"$2\pi i$ の $2$ を忘れている。")]
    fa = rf"f^{{({n})}}({a})" if n > 1 else rf"f^{{\prime}}({a})"
    return Problem("コーシーの積分表示(導関数)", "標準", rf"$C$ を円 $|z|={r}$ {ORI} とする。$\displaystyle\int_C{frac(ft, lp(a, n=n + 1))}\,dz$ の値を求めよ。",
                   distinct(ok, cands), hints=[r"$\displaystyle\int_C\dfrac{f(z)}{(z-a)^{n+1}}\,dz=\dfrac{2\pi i}{n!}f^{(n)}(a)$($a$ は $C$ の内部)。"],
                   solution=[rf"$f(z)={ft}$, $a={a}$, $n={n}$。${der}$ より ${fa}={cr(dn, E) if E else tex_fr(dn)}$。",
                             rf"積分の値は $\dfrac{{2\pi i}}{{{n}!}}{fa}={ok[0]}$。"], meta=dict(kind=kind, n=n, a=a))


def wterm(c, n, a=0):
    """c (z−a)^n(n は負でもよい)"""
    c = F(c)
    if c == 0:
        return "0"
    if n >= 0:
        return cr(c, lp(a, n=n)) if n else tex_fr(c)
    num, den = abs(c.numerator), c.denominator
    return ("-" if c < 0 else "") + frac(str(num), ("" if den == 1 else str(den)) + (lp(a, n=-n) if den != 1 or n != -1 else lin(a)))


def ser(cs, n0, a=0):
    """Σ c_j (z−a)^{n0+j} + ⋯"""
    t = add(*[wterm(c, n0 + j, a) for j, c in enumerate(cs)])
    return t + r"+\cdots", [n0] + [float(c) for c in cs]


def g_taylor(rng):
    kind = rng.choice(["geo", "geo", "exp", "sq"])
    N = range(4)
    if kind == "geo":
        b, s, c = rng.choice([1, 2, 3]), rng.choice([1, -1, 2, -2]), rng.choice([1, 1, 2, 3])
        if math.gcd(b, abs(s)) != 1:
            raise Retry
        ft = frac(str(c), add(str(b), cr(s, "z")))
        q = F(-s, b)
        cs = [F(c, b) * q ** j for j in N]
        cands = [(*ser([F(c, b) * (-q) ** j for j in N], 0), r"公比の符号が逆。$\dfrac{1}{1-w}=1+w+w^2+\cdots$ の形に直す。"),
                 (*ser([c * q ** j for j in N], 0), rf"分母を $1-w$ の形にするとき, ${b}$ をくくり出した分の $\dfrac{{1}}{{{b}}}$ が必要。"),
                 (*ser([F(c, b) * q ** j / math.factorial(j) for j in N], 0), r"等比級数の係数に階乗はつかない。"),
                 (*ser([F(c, b) * q ** j * (j + 1) for j in N], 0), r"これは $\dfrac{1}{(1-w)^2}$ の形の展開。")]
        sol = [rf"${ft}={'' if c == b else cr(F(c, b)) + chr(92) + 'cdot'}\dfrac{{1}}{{1-{par(cr(q, 'z')) if q < 0 or q.denominator != 1 else cr(q, 'z')}}}$ と直し, $\dfrac{{1}}{{1-w}}=1+w+w^2+w^3+\cdots$($|w|<1$)を使う。"]
    elif kind == "exp":
        k = rng.choice([2, 3, -1, -2])
        ft = ex(k, "z")
        cs = [F(k) ** j / math.factorial(j) for j in N]
        cands = [(*ser([F(k) ** j for j in N], 0), r"$z^n$ の係数の $\dfrac{1}{n!}$ を忘れている。"), (*ser([F(k) / math.factorial(j) if j else F(1) for j in N], 0), rf"$w={cr(k, 'z')}$ を代入すると, 係数の ${k}$ も $n$ 乗になる。"),
                 (*ser([F(-k) ** j / math.factorial(j) for j in N], 0), r"指数の符号を確かめる。"), (*ser([F(k) ** j / (j or 1) for j in N], 0), r"分母は $n$ ではなく $n!$。")]
        sol = [rf"$e^w=1+w+\dfrac{{w^2}}{{2!}}+\dfrac{{w^3}}{{3!}}+\cdots$ に $w={cr(k, 'z')}$ を代入する。"]
    else:
        k = rng.choice([1, 2, 3, -1, -2, -3])
        ft = frac("1", f"({add('1', cr(k, 'z'))})^2")
        cs = [F(-k) ** j * (j + 1) for j in N]
        cands = [(*ser([F(k) ** j * (j + 1) for j in N], 0), r"符号を確かめる。$\dfrac{1}{(1-w)^2}=1+2w+3w^2+\cdots$。"), (*ser([F(-k) ** j for j in N], 0), r"これは2乗していない $\dfrac{1}{1-w}$ の展開。"),
                 (*ser([F(-k) ** (2 * j) for j in N], 0), r"項別に2乗しても, 関数の2乗の展開にはならない。"), (*ser([F(-k) ** j * (j + 1) / math.factorial(j) for j in N], 0), r"係数に階乗はつかない。")]
        sol = [rf"$\dfrac{{1}}{{1-w}}=1+w+w^2+\cdots$ を $w$ で微分すると $\dfrac{{1}}{{(1-w)^2}}=1+2w+3w^2+4w^3+\cdots$。$w={cr(-k, 'z')}$ を代入する。"]
    ok = ser(cs, 0)
    return Problem("テイラー展開(マクローリン展開)", "基本", rf"$f(z)={ft}$ の $z=0$ のまわりのテイラー展開を, $z^3$ の項まで求めよ。", distinct(ok, cands),
                   hints=[r"$\dfrac{1}{1-w}=\displaystyle\sum_{n=0}^{\infty}w^n\ (|w|<1)$, $e^w=\displaystyle\sum_{n=0}^{\infty}\dfrac{w^n}{n!}$。"],
                   solution=sol + [rf"$f(z)={ok[0]}$。"], meta=dict(kind=kind, cs=cs))


def g_radius(rng):
    a = rng.choice([1, 2, 3, -1, -2, 4])
    if rng.random() < .7:
        c, d = rng.choice([0, 0, 1, -1]), rng.choice([1, 2, 3])
        if a == c:
            raise Retry
        den = poly([G(c * c + d * d), G(-2 * c), G(1)])
        s1, s2 = G(c, d), G(c, -d)
        N = (a - c) ** 2 + d * d
        ok = (tex_root(N), math.sqrt(N))
        M = c * c + d * d
        cands = [(str(d), d, r"実軸からの距離ではなく, 展開の中心から特異点までの距離。"), (str(N), N, r"距離の平方根を忘れている。"), (str(abs(a - c)), abs(a - c), r"特異点は実軸の上にはない。虚部も考える。"),
                 (tex_root(M), math.sqrt(M), rf"展開の中心は $z=0$ ではなく $z={a}$。"), (str(abs(a - c) + d), abs(a - c) + d, r"距離は三平方の定理で求める。"), (r"\infty", 1e9, r"特異点があるので, 収束半径は有限。")]
        dist = rf"$\left|{cx(s1)}-{a if a > 0 else par(str(a))}\right|=\left|{cx(s2)}-{a if a > 0 else par(str(a))}\right|={ok[0]}$"
    else:
        p, q = rng.sample([-4, -3, -2, 0, 1, 2, 3, 5], 2)
        if a in (p, q) or abs(a - p) == abs(a - q):
            raise Retry
        den = poly([G(p * q), G(-p - q), G(1)])
        s1, s2 = G(p), G(q)
        d1, d2 = abs(a - p), abs(a - q)
        ok = (str(min(d1, d2)), min(d1, d2))
        cands = [(str(max(d1, d2)), max(d1, d2), r"最も近い特異点までの距離が収束半径。"), (str(d1 + d2), d1 + d2, r"距離の和ではない。最も近い特異点までの距離。"),
                 (str(min(abs(p), abs(q))), min(abs(p), abs(q)), rf"展開の中心は $z=0$ ではなく $z={a}$。"), (str(max(abs(p), abs(q))), max(abs(p), abs(q)), rf"展開の中心は $z={a}$。最も近い特異点までの距離。"), (r"\infty", 1e9, r"特異点があるので, 収束半径は有限。")]
        cands = [x for x in cands if x[1] != 0]
        dist = rf"$|{p}-{a if a > 0 else par(str(a))}|={d1}$, $|{q}-{a if a > 0 else par(str(a))}|={d2}$ なので, 小さい方は ${ok[0]}$"
    return Problem("テイラー展開の収束半径", "標準", rf"$f(z)={frac('1', den)}$ を $z={a}$ のまわりでテイラー展開したときの収束半径を求めよ。", distinct(ok, cands),
                   hints=["収束半径は, 展開の中心から最も近い特異点までの距離。"], solution=[rf"特異点は ${den}=0$ の解 $z={cx(s1)},\ {cx(s2)}$。", rf"展開の中心 $z={a}$ からの距離は {dist}。これが収束半径。"],
                   meta=dict(a=a))


def g_laurent(rng):
    kind = rng.choice(["frac", "exp", "inv"])
    if kind == "frac":
        a, b = rng.sample([-2, -1, 0, 1, 2, 3], 2)
        c, d = rng.choice([1, 1, 2, 3]), b - a
        ft = frac(str(c), lp(a) + lp(b)) if a == 0 or b != 0 else frac(str(c), lp(b) + lp(a))
        cs = [-F(c) / F(d) ** (j + 1) for j in range(3)]
        ok = ser(cs, -1, a)
        cands = [(*ser([F(c) / F(-d) ** (j + 1) for j in range(3)], -1, a), r"公比の符号を確かめる。$\dfrac{1}{w-d}=-\dfrac1d\cdot\dfrac{1}{1-\frac wd}$。"),
                 (*ser([-x for x in cs], -1, a), r"$\dfrac{1}{w-d}=-\dfrac{1}{d}\cdot\dfrac{1}{1-\frac wd}$ の負号を忘れている。"), (*ser(cs, 0, a), rf"$\dfrac{{1}}{{{lin(a)}}}$ を掛け忘れている(極があるので負のべきの項が現れる)。"),
                 (*ser([-F(c)] + [-F(c) / F(d) ** j for j in (1, 2)], -1, a), r"くくり出した $\dfrac1d$ を掛け忘れている。")]
        st = rf"$z={a}$ のまわり($0<|{lin(a)}|<{abs(d)}$)"
        w = "" if a == 0 else rf"$w={lin(a)}$ とおくと, "
        W = "z" if a == 0 else "w"
        dw = add(W, str(-d))
        sol = [rf"{w}$f(z)=\dfrac{{{c}}}{{{W}({dw})}}={cr(F(-c, d), frac('1', W))}\cdot\dfrac{{1}}{{1-{par(cr(F(1, d), W)) if d < 0 or abs(d) != 1 else W}}}$。",
               rf"等比級数に展開して $f(z)={ok[0]}$。"]
        terms = 3
    else:
        k, m = rng.choice([1, 2, 3, -1, -2]), rng.choice([2, 3] if kind == "exp" else [1, 2])
        cs = [F(k) ** j / math.factorial(j) for j in range(4)]
        terms = 4
        nf = [F(k) ** j for j in range(4)]
        sg = [F(-k) ** j / math.factorial(j) for j in range(4)]
        st = r"$z=0$ のまわり($0<|z|<\infty$)"
        if kind == "exp":
            ft = frac(ex(k, "z"), f"z^{{{m}}}")
            ok = ser(cs, -m)
            cands = [(*ser(nf, -m), r"$\dfrac{1}{n!}$ を忘れている。"), (*ser(sg, -m), r"指数の符号を確かめる。"), (*ser(cs, -m + 1), rf"$\dfrac{{1}}{{z^{{{m}}}}}$ を掛けると, どの項の次数も ${m}$ 下がる。"), (*ser(cs, 0), rf"$\dfrac{{1}}{{z^{{{m}}}}}$ を掛け忘れている。")]
            sol = [rf"${ex(k, 'z')}={ser(cs, 0)[0]}$。", rf"$z^{{{m}}}$ で割って $f(z)={ok[0]}$。"]
        else:
            def ds(c_, top):
                return add(*[wterm(x, top - j) for j, x in enumerate(c_)]) + r"+\cdots", [100 + top] + [float(x) for x in c_]
            arg = frac(str(k), "z") if k > 0 else "-" + frac(str(-k), "z")
            ft = rf"{pw('z', m)}e^{{{arg}}}"
            ok = ds(cs, m)
            cands = [(*ds(nf, m), r"$\dfrac{1}{n!}$ を忘れている。"), (*ds(sg, m), r"指数の符号を確かめる。"), (*ds(cs, 0), rf"${pw('z', m)}$ を掛け忘れている。"), (*ser(cs, m), r"$e^w$ に代入するのは $w=" + arg + r"$。負のべきが現れる。")]
            sol = [rf"$e^w=1+w+\dfrac{{w^2}}{{2!}}+\dfrac{{w^3}}{{3!}}+\cdots$ に $w={arg}$ を代入する。", rf"${pw('z', m)}$ を掛けて $f(z)={ok[0]}$($z=0$ は真性特異点)。"]
    return Problem("ローラン展開", "標準", rf"$f(z)={ft}$ の{st}のローラン展開を, はじめの ${terms}$ 項まで求めよ。", distinct(ok, cands),
                   hints=[r"$\dfrac{1}{1-w}=1+w+w^2+\cdots\ (|w|<1)$, $e^w=1+w+\dfrac{w^2}{2!}+\cdots$ を使う。"], solution=sol, meta=dict(kind=kind))


def res_poly(cs, a, b, order):
    """(cs(z)) / ((z−a)^order (z−b)) の z = a での留数"""
    a, b = G.of(a), G.of(b)
    g = peval(cs, a)
    if order == 1:
        return g / (a - b)
    return (peval(pder(cs), a) * (a - b) - g) / ((a - b) * (a - b))


def g_res(rng):
    p, q = rng.choice([0, 1, 2, 3]), rng.choice([-2, -1, 1, 2, 3])
    kind = rng.choice(["int", "imag", "double"])
    q = abs(q) if p == 0 else q
    cs = [G(q), G(p)]
    if kind == "imag":
        d = rng.choice([1, 2, 3])
        a, b, order = G(0, rng.choice([d, -d])), None, 1
        b = -a
        den = rf"z^2+{d * d}"
    else:
        x, y = rng.sample([-3, -2, -1, 0, 1, 2, 3], 2)
        a, b, order = G(x), G(y), 2 if kind == "double" else 1
        fs = [lp(a, n=order), lp(b)]
        den = "".join(sorted(fs, key=lambda s: s.startswith("(")))
    if peval(cs, a) == 0 or peval(cs, b) == 0:
        raise Retry
    v = res_poly(cs, a, b, order)
    if v == 0:
        raise Retry
    ft = frac(poly(cs), den)
    if order == 1:
        cands = [(cx(-v), -v, r"$a-b$ と $b-a$ の符号を確かめる。"), (cx(peval(cs, a)), peval(cs, a), r"残りの因子の値で割るのを忘れている。"),
                 (cx(peval(cs, b) / (b - a)), peval(cs, b) / (b - a), rf"これは $z={cx(b)}$ における留数。"), (cx(peval(cs, a) / (a + b)) if a + b != 0 else "0", peval(cs, a) / (a + b) if a + b != 0 else 0, r"残りの因子に $z=a$ を代入した値を確かめる。"),
                 (cx(2 * v), 2 * v, r"残りの因子の値を確かめる。")]
        sol = [rf"$z={cx(a)}$ は1位の極。$\mathrm{{Res}}\left(f,{cx(a)}\right)=\displaystyle\lim_{{z\to {cx(a)}}}{par(lin(a))}f(z)=\lim_{{z\to {cx(a)}}}{frac(poly(cs), lin(b))}$。",
               rf"値は $\dfrac{{{cx(peval(cs, a))}}}{{{cx(a - b)}}}={cx(v)}$。" if a - b != 1 else rf"値は ${cx(v)}$。"]
    else:
        g = peval(cs, a) / (a - b)
        cands = [(cx(g), g, r"2位の極では, $(z-a)^2f(z)$ を微分してから $z\to a$ とする。"), (cx(-v), -v, r"商の微分の符号を確かめる。"),
                 (cx(peval(cs, b) / ((b - a) * (b - a))), peval(cs, b) / ((b - a) * (b - a)), rf"これは $z={cx(b)}$ における留数。"),
                 (cx(v / 2), v / 2, r"$\dfrac{1}{(m-1)!}$ は $m=2$ のとき $1$。"), ("0", 0, r"2位の極でも留数は一般に $0$ ではない。")]
        h = lin(b)
        num = p * (-b.re) - q
        d2 = lp(b, n=2)
        sol = [rf"$z={cx(a)}$ は2位の極。$\mathrm{{Res}}\left(f,{cx(a)}\right)=\displaystyle\lim_{{z\to {cx(a)}}}\frac{{d}}{{dz}}\left\{{{lp(a, n=2)}f(z)\right\}}=\lim_{{z\to {cx(a)}}}\frac{{d}}{{dz}}\left({frac(poly(cs), h)}\right)$。",
               rf"$=\displaystyle\lim_{{z\to {cx(a)}}}{'-' if num < 0 else ''}{frac(tex_fr(abs(num)), d2)}={cx(v)}$。"]
    return Problem("極における留数", "基本", rf"$f(z)={ft}$ の $z={cx(a)}$ における留数を求めよ。", distinct((cx(v), v), cands),
                   hints=[r"1位の極:$\displaystyle\mathrm{Res}(f,a)=\lim_{z\to a}(z-a)f(z)$。", r"$m$ 位の極:$\displaystyle\mathrm{Res}(f,a)=\frac{1}{(m-1)!}\lim_{z\to a}\frac{d^{m-1}}{dz^{m-1}}\left\{(z-a)^mf(z)\right\}$。"],
                   solution=sol, meta=dict(kind=kind, a=a, v=v))


def g_pole(rng):
    k = rng.choice([1, 2, 3])
    kind = rng.choice(["exp", "cos", "sin"])
    fa = math.factorial
    if kind == "exp":
        k *= rng.choice([1, -1])
        m, z0 = rng.choice([2, 3, 4]), 1
        num, co = f"{ex(k, 'z')}-1", (lambda j: F(k) ** j / fa(j) if j >= 1 else F(0))
        lead = rf"{ex(k, 'z')}-1={ser([co(j) for j in (1, 2, 3)], 1)[0]}"
    elif kind == "cos":
        m, z0 = rng.choice([3, 4, 5]), 2
        num, co = rf"1-\cos {cr(k, 'z')}", (lambda j: (-1) ** (j // 2 + 1) * F(k) ** j / fa(j) if j >= 2 and j % 2 == 0 else F(0))
        lead = rf"1-\cos {cr(k, 'z')}={add(wterm(co(2), 2), wterm(co(4), 4))}+\cdots"
    else:
        m, z0 = rng.choice([2, 3, 4]), 1
        num, co = rf"\sin {cr(k, 'z')}", (lambda j: (-1) ** (j // 2) * F(k) ** j / fa(j) if j % 2 else F(0))
        lead = rf"\sin {cr(k, 'z')}={add(wterm(co(1), 1), wterm(co(3), 3))}+\cdots"
    order, r = m - z0, co(m - 1)

    def c(o, x):
        return rf"\text{{位数 }}{o},\ \text{{留数 }}{tex_fr(x)}", [o, float(x)]
    first = co(z0)
    cands = [(*c(m, r), rf"分母は $z^{{{m}}}$ だが, 分子も $z=0$ で $0$ になる(${z0}$ 位の零点)ので, その分だけ位数が下がる。"), (*c(order, first), r"最初の項の係数ではなく, $\dfrac1z$ の係数が留数。"),
             (*c(order, r * fa(m - 1)), r"展開の係数の $\dfrac{1}{n!}$ を忘れている。"), (*c(m, first), r"分子の零点の分だけ位数が下がる。留数は $\dfrac1z$ の係数。"), (*c(order, -r), r"展開の符号を確かめる。"), (*c(m, 0), r"分子も $z=0$ で $0$ になることに注意。ローラン展開して確かめる。"),
             (*c(order, 0 if r else 1), r"ローラン展開の $\dfrac1z$ の係数を確かめる。")]
    n0 = z0 - m
    L = add(*[wterm(co(j), j - m) for j in range(z0, m + 2)])
    return Problem("ローラン展開と極の位数・留数", "標準", rf"$z=0$ は $f(z)={frac(num, f'z^{{{m}}}')}$ の極である。その位数と留数を求めよ。", distinct(c(order, r), cands),
                   hints=["分子を $z=0$ のまわりで展開してから, 分母で割る。", r"最も次数の低い項 $\dfrac{1}{z^m}$ の $m$ が位数, $\dfrac1z$ の係数が留数。"],
                   solution=[rf"${lead}$ なので, $f(z)={L}+\cdots$。", rf"最も次数の低い項は ${wterm(first, n0)}$ なので位数は ${order}$, $\dfrac1z$ の係数より留数は ${tex_fr(r)}$。"], meta=dict(kind=kind, m=m, k=k))


def residues(cs, poles):
    out = []
    for i, a in enumerate(poles):
        d = G(1)
        for j, b in enumerate(poles):
            if j != i:
                d = d * (a - b)
        out.append(peval(cs, a) / d)
    return out


def g_resint(rng):
    p, q = rng.choice([0, 1, 2, 3]), rng.choice([-2, -1, 1, 2, 3])
    q = abs(q) if p == 0 else q
    cs = [G(q), G(p)]
    if rng.random() < .5:
        xs = rng.sample([-4, -3, -1, 0, 1, 3, 4], 3)
        poles = [G(x) for x in sorted(xs, key=lambda x: (x != 0, abs(x), -x))]
        den = "".join(lp(a) for a in poles)
        r = 2
    else:
        a = rng.choice([3, -3, 1, -1, 4])
        c = rng.choice([1, 3]) if abs(a) == 1 else 1
        poles = [G(a), G(0, c), G(0, -c)]
        den = lp(a) + rf"(z^2+{c * c})"
        r = 2
    inside = [abs(complex(a)) < r for a in poles]
    if any(peval(cs, a) == 0 for a in poles) or not any(inside) or all(inside):
        raise Retry
    rs = residues(cs, poles)
    tot = sum((x for x, i in zip(rs, inside) if i), G(0))
    if tot == 0 or max(tot.re.denominator, tot.im.denominator) > 10 or max(max(x.re.denominator, x.im.denominator) for x in rs) > 20:
        raise Retry

    def V(x):
        return pii(2 * I * x), 2j * PIC * complex(x)
    ins = [(a, x) for a, x, i in zip(poles, rs, inside) if i]
    outs = [(a, x) for a, x, i in zip(poles, rs, inside) if not i]
    cands = [(cx(tot), tot, r"$2\pi i$ を掛け忘れている。"), ("0", 0, r"$C$ の外部にある特異点の留数まで加えている。")]
    if len(ins) > 1:
        cands += [(*V(ins[0][1]), rf"$C$ の内部には, 特異点が ${len(ins)}$ 個ある。すべての留数を加える。"), (*V(ins[1][1]), rf"$C$ の内部には, 特異点が ${len(ins)}$ 個ある。すべての留数を加える。")]
    cands += [(*V(outs[0][1]), rf"$z={cx(outs[0][0])}$ は $C$ の外部にある。"), (*V(tot / 2), r"$2\pi i$ の $2$ を忘れている。")]
    ok = V(tot)
    t1 = ", ".join(rf"$\mathrm{{Res}}\left(f,{cx(a)}\right)={cx(x)}$" for a, x in ins)
    return Problem("留数定理による積分", "標準", rf"$C$ を円 $|z|={r}$ {ORI} とする。$\displaystyle\int_C{frac(poly(cs), den)}\,dz$ の値を求めよ。", distinct(ok, cands),
                   hints=[r"留数定理:$\displaystyle\int_Cf(z)\,dz=2\pi i\sum_k\mathrm{Res}(f,a_k)$($a_k$ は $C$ の内部の特異点)。", "どの特異点が $C$ の内部にあるかを調べる。"],
                   solution=[rf"$C$ の内部にある特異点は $z={(',' + chr(92) + ' ').join(cx(a) for a, _ in ins)}$(1位の極)。", f"{t1}。", rf"留数の和は ${cx(tot)}$ なので, 積分の値は $2\pi i\cdot{pr(cx(tot))}={ok[0]}$。"], meta=dict(poles=poles, cs=cs, r=r))


def pirt(c, n):
    """c√n π(分母は有理化した形)"""
    c = F(c)
    k, m = sqrt_parts(n)
    c *= k
    if m == 1:
        return pir(c)
    num = ("" if abs(c.numerator) == 1 else str(abs(c.numerator))) + rf"\sqrt{{{m}}}\pi"
    return ("-" if c < 0 else "") + (num if c.denominator == 1 else frac(num, c.denominator))


def trig_data(rng):
    a, b = rng.choice([(5, 3), (5, 4), (13, 5), (13, 12), (2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3), (10, 6), (5, 1)])
    b *= rng.choice([1, -1])
    fn = rng.choice(["cos", "sin"])
    A = rng.choice([1, 1, 2, 3])
    N = a * a - b * b
    return a, b, fn, A, N, (pirt(F(2 * A, N), N), 2 * A * PIC / math.sqrt(N))


def trig_tex(a, b, fn):
    return rf"{a}{'+' if b > 0 else '-'}{cr(abs(b), rf'{chr(92)}{fn}{chr(92)}theta')}"


def trig_contour(a, b, fn, A):
    """∫_{|z|=1} の被積分関数"""
    if fn == "cos":
        q = poly([G(b), G(2 * a), G(b)])
        g = math.gcd(math.gcd(2 * A, abs(b)), 2 * a)
        q = poly([G(F(b, g)), G(F(2 * a, g)), G(F(b, g))])
        return frac(str(2 * A // g), rf"i\left({q}\right)")
    g = math.gcd(math.gcd(2 * A, abs(b)), 2 * a)
    return frac(str(2 * A // g), poly([G(F(-b, g)), G(0, F(2 * a, g)), G(F(b, g))]))


def trig_root(a, b, fn, N):
    """|z|<1 にある極"""
    k, m = sqrt_parts(N)
    if m == 1:
        x = F(-a + k, b)
        return cr(x) if fn == "cos" else cr(x, "i")
    y = F(k, b)
    t = add(tex_fr(F(-a, b)), tex_frac_root(y.numerator, y.denominator, m))
    return t if fn == "cos" else par(t) + "i"


def g_rtrig(rng):
    a, b, fn, A, N, ok = trig_data(rng)
    cands = [(pirt(F(A, N), N), A * PIC / math.sqrt(N), r"留数定理の $2\pi i$ の $2$ を忘れている。"), (pir(F(2 * A, N)), 2 * A * PIC / N, r"$\sqrt{a^2-b^2}$ の平方根を忘れている。"),
             (pirt(F(2 * A, a * a + b * b), a * a + b * b), 2 * A * PIC / math.hypot(a, b), r"2次方程式の判別式の符号を確かめる($a^2-b^2$)。"), ("0", 0, r"$|z|=1$ の外部にある極の留数まで加えている。")]
    return Problem("実積分への応用(三角関数の有理式)", "標準", rf"$\displaystyle\int_0^{{2\pi}}{frac(str(A), trig_tex(a, b, fn))}\,d\theta$ の値を求めよ。", distinct(ok, cands),
                   hints=[r"$z=e^{i\theta}$ とおくと, $d\theta=\dfrac{dz}{iz}$, $\cos\theta=\dfrac12\left(z+\dfrac1z\right)$, $\sin\theta=\dfrac{1}{2i}\left(z-\dfrac1z\right)$。", r"単位円の内部にある極の留数だけを使う。"],
                   solution=trig_sol(a, b, fn, A, N, ok[0]), meta=dict(a=a, b=b, fn=fn, A=A))


def trig_sol(a, b, fn, A, N, ans):
    rv = (cr(F(A, sqrt_parts(N)[0])) if sqrt_parts(N)[1] == 1 else tex_frac_root(A, N, N))
    rt = "-" + (rv if rv != "1" else "") + "i"
    return [rf"$z=e^{{i\theta}}$ とおくと, 積分は $\displaystyle\int_{{|z|=1}}{trig_contour(a, b, fn, A)}\,dz$ になる。",
            rf"分母を $0$ とする2つの解の積の絶対値は $1$ なので, 単位円の内部にある極は1つで, $z={trig_root(a, b, fn, N)}$。",
            rf"そこでの留数は ${rt}$。よって積分の値は $2\pi i\cdot\left({rt}\right)={ans}$。"]


def rat_data(rng):
    kind = rng.choice(["two", "two2", "sq", "sq2"])
    A = rng.choice([1, 1, 2, 4])
    if kind in ("two", "two2"):
        a, b = sorted(rng.sample([1, 2, 3, 4], 2))
        den = rf"(x^2+{a * a})(x^2+{b * b})"
        v = F(A, a * b * (a + b)) if kind == "two" else F(A, a + b)
    else:
        a = b = rng.choice([1, 2, 3])
        den = rf"(x^2+{a * a})^2"
        v = F(A, 2 * a ** 3) if kind == "sq" else F(A, 2 * a)
    num = str(A) if kind in ("two", "sq") else cr(A, "x^2")
    return kind, A, a, b, num, den, v


def rat_res(kind, A, a, b):
    """上半平面の極での留数 [(極, 留数)]"""
    if kind == "two":
        return [(G(0, a), G(A) / (G(0, 2 * a) * (b * b - a * a))), (G(0, b), G(A) / (G(0, 2 * b) * (a * a - b * b)))]
    if kind == "two2":
        return [(G(0, a), G(-A * a * a) / (G(0, 2 * a) * (b * b - a * a))), (G(0, b), G(-A * b * b) / (G(0, 2 * b) * (a * a - b * b)))]
    return [(G(0, a), G(0, -F(A, 4 * a ** 3 if kind == "sq" else 4 * a)))]


def g_rrat(rng):
    kind, A, a, b, num, den, v = rat_data(rng)
    ok = (pir(v), float(v) * PIC)
    rs = rat_res(kind, A, a, b)
    cands = [(pir(v / 2), float(v) * PIC / 2, r"積分区間は $-\infty$ から $\infty$。留数定理の $2\pi i$ の $2$ を忘れていないか確かめる。"), (pir(2 * v), float(v) * PIC * 2, r"極の位数と留数の値を確かめる。")]
    if len(rs) > 1:
        x = (2 * I * rs[0][1]).re
        cands.insert(0, (pir(x), float(x) * PIC, rf"上半平面には極が2つある。$z={cx(rs[1][0])}$ の留数も加える。"))
    else:
        o = F(A, 2 * a) if kind == "sq" else F(A, 2 * a ** 3)
        cands.insert(0, (pir(o), float(o) * PIC, r"2位の極での留数を計算し直す(微分したあとの代入を確かめる)。"))
        cands.append((pir(F(A, a)), float(F(A, a)) * PIC, r"これは $\dfrac{1}{x^2+a^2}$ の形の積分の値。2位の極の留数を使う。"))
        cands.append((pir(4 * v), float(v) * PIC * 4, r"極の位数と留数の値を確かめる。"))
    cands.append(("0", 0, r"下半平面の極の留数まで加えている。"))
    t = ", ".join(rf"$\mathrm{{Res}}\left(f,{cx(p)}\right)={cx(x)}$" for p, x in rs)
    fz = frac(num.replace("x", "z"), den.replace("x", "z"))
    return Problem("実積分への応用(有理関数)", "標準", rf"$\displaystyle\int_{{-\infty}}^{{\infty}}{frac(num, den)}\,dx$ の値を求めよ。", distinct(ok, cands),
                   hints=[r"上半平面の大きな半円と実軸を合わせた閉曲線で積分する。", r"$\displaystyle\int_{-\infty}^{\infty}f(x)\,dx=2\pi i\times$(上半平面にある極の留数の和)。"],
                   solution=[rf"$f(z)={fz}$ の上半平面にある極は $z={(',' + chr(92) + ' ').join(cx(p) for p, _ in rs)}$({'1' if len(rs) > 1 else '2'}位の極)。", f"{t}。",
                             rf"分母の次数が分子の次数より $2$ 以上大きいので, 半円の部分の積分は $0$ に近づく。値は $2\pi i\cdot\left({cx(sum((x for _, x in rs), G(0)))}\right)={ok[0]}$。"], meta=dict(kind=kind, A=A, a=a, b=b))


def g_rfour(rng):
    a, m = rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
    kind = rng.choice(["cos", "xsin"])
    E, Ev = ex(-m * a), math.exp(-m * a)

    def V(c, e, ev):
        return pir(c, e), float(c) * PIC * ev
    if kind == "cos":
        num, c = rf"\cos {cr(m, 'x')}", F(1, a)
        res = rf"\dfrac{{{E}}}{{{2 * a}i}}"
        gz = "1"
    else:
        num, c = rf"x\sin {cr(m, 'x')}", F(1)
        res = rf"\dfrac{{{a}i{E}}}{{{2 * a}i}}=\dfrac{{{E}}}{{2}}" if a > 1 else rf"\dfrac{{i{E}}}{{2i}}=\dfrac{{{E}}}{{2}}"
        gz = "z"
    ok = V(c, E, Ev)
    cands = [(*V(c, ex(m * a), math.exp(m * a)), r"極 $z=ai$ を代入すると $e^{imz}=e^{-ma}$。指数の符号が逆。"), (*V(c / 2, E, Ev), r"留数定理の $2\pi i$ の $2$ を忘れている。"),
             (*V(c, "", 1), r"$e^{imz}$ に極を代入した値 $e^{-ma}$ を忘れている。"),
             (*V(F(1) if kind == "cos" else F(1, a), E, Ev), r"留数の分母 $2ai$ を確かめる。"), (*V(c * 2, E, Ev), r"留数の分母は $2ai$。")]
    return Problem("実積分への応用(フーリエ型)", "標準", rf"$\displaystyle\int_{{-\infty}}^{{\infty}}{frac(num, rf'x^2+{a * a}')}\,dx$ の値を求めよ。", distinct(ok, cands),
                   hints=[rf"$f(z)=\dfrac{{{('' if gz == '1' else gz)}e^{{{cr(m, 'iz') if m == 1 else str(m) + 'iz'}}}}}{{z^2+{a * a}}}$ を上半平面で考え, {'実部' if kind == 'cos' else '虚部'}をとる。", r"$\displaystyle\int_{-\infty}^{\infty}f(x)\,dx=2\pi i\times$(上半平面にある極の留数の和)。"],
                   solution=four_sol(a, m, kind, res, ok[0]), meta=dict(a=a, m=m, kind=kind))


def four_f(a, m, kind):
    return rf"\dfrac{{{'z' if kind == 'xsin' else ''}e^{{{'' if m == 1 else m}iz}}}}{{z^2+{a * a}}}"


def four_sol(a, m, kind, res, ans):
    E = ex(-m * a)
    tot = pir(F(1, a), E) if kind == "cos" else pir(1, E + "i")
    return [rf"$f(z)={four_f(a, m, kind)}$ の上半平面にある極は $z={cx(G(0, a))}$(1位)で, 留数は ${res}$。",
            rf"半円の部分の積分は $0$ に近づくので $\displaystyle\int_{{-\infty}}^{{\infty}}f(x)\,dx={tot}$。",
            rf"{'実部' if kind == 'cos' else '虚部'}をとって, 求める値は ${ans}$。"]


def g_invlap(rng):
    p, q = rng.choice([0, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3, 4])
    q = abs(q) if p == 0 else q
    cs = [G(q), G(p)]
    T = [.3, .8, 1.4]

    def E(a, c, t1=0):
        """(c + t1 t) e^{at}"""
        e = ex(a, "t")
        if t1 == 0:
            return cr(c, e) if e else tex_fr(c)
        if c == 0:
            return cr(t1, "t" + e)
        return par(add(cr(c), cr(t1, "t"))) + e if e else add(cr(c), cr(t1, "t"))
    if rng.random() < .65:
        a, b = rng.sample([-4, -3, -2, -1, 0, 1, 2], 2)
        A, B = (res_poly(cs, x, y, 1).re for x, y in ((a, b), (b, a)))
        if A == 0 or B == 0:
            raise Retry
        den = "".join(sorted([lp(a, "s"), lp(b, "s")], key=lambda s: s.startswith("(")))

        def f(c1, k1, c2, k2):
            return add(E(k1, c1), E(k2, c2)), [float(c1) * math.exp(k1 * t) + float(c2) * math.exp(k2 * t) for t in T]
        ok = f(A, a, B, b)
        cands = [(*f(A, -a, B, -b), r"極 $s=a$ に対応するのは $e^{at}$。指数の符号が逆。"), (*f(B, a, A, b), r"留数と極の対応が入れかわっている。"), (*f(A, a, -B, b), r"2つ目の留数の符号を確かめる。"),
                 (*f(-A, a, B, b), r"1つ目の留数の符号を確かめる。"), (*f(peval(cs, a).re, a, peval(cs, b).re, b), r"留数を求めるとき, 残りの因子の値で割るのを忘れている。")]
        s1 = [rf"極は $s={a}$, $s={b}$(どちらも1位)。",
              rf"$\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)={E(a, A)}$, $\mathrm{{Res}}\left(F(s)e^{{st}},{b}\right)={E(b, B)}$。", rf"留数の和をとって $f(t)={ok[0]}$。"]
    else:
        a = rng.choice([-3, -2, -1, 1, 2])
        t1 = F(p * a + q)
        if t1 == 0:
            raise Retry
        den = lp(a, "s", 2)

        def f(k, c, d):
            return E(k, F(c), F(d)), [(float(c) + float(d) * t) * math.exp(k * t) for t in T]
        ok = f(a, p, t1)
        cands = [(*f(-a, p, t1), r"極 $s=a$ に対応するのは $e^{at}$。指数の符号が逆。"), (*f(a, t1, 0), r"2位の極では, $e^{st}$ も含めて $s$ で微分するので, $t$ のつく項が現れる。"), (*f(a, p, q), rf"$t$ の係数は, 分子に $s={a}$ を代入した値。"),
                 (*f(a, p, -t1), r"$t$ のつく項の符号を確かめる。"), (*f(a, 0, t1), r"積の微分で, 分子を微分した項を忘れている。"), (*f(a, p, t1 / 2), r"$\dfrac{1}{(m-1)!}$ は $m=2$ のとき $1$。"), (*f(a, p + 1, t1), r"分子の微分を確かめる。")]
        N = poly(cs, "s")
        s1 = [rf"極は $s={a}$(2位)。$\mathrm{{Res}}\left(F(s)e^{{st}},{a}\right)=\displaystyle\lim_{{s\to {a}}}\frac{{d}}{{ds}}\left\{{{par(N) if p else cr(q, ' ').strip()}e^{{st}}\right\}}$。",
              rf"$=\displaystyle\lim_{{s\to {a}}}\left\{{{p}+{par(N)}t\right\}}e^{{st}}={ok[0]}$。" if p else rf"$=\displaystyle\lim_{{s\to {a}}}{cr(q, 't')}e^{{st}}={ok[0]}$。", rf"よって $f(t)={ok[0]}$。"]
    ft = frac(poly(cs, "s"), den)
    return Problem("留数による逆ラプラス変換", "標準", rf"$F(s)={ft}$ の逆ラプラス変換 $f(t)\ (t>0)$ を, $F(s)e^{{st}}$ の留数の和として求めよ。", distinct(ok, cands),
                   hints=[r"$F(s)$ が有理関数で, 分母の次数が分子の次数より大きいとき, $f(t)=\displaystyle\sum_k\mathrm{Res}\left(F(s)e^{st},s_k\right)$($s_k$ は $F(s)$ のすべての極)。"], solution=s1, meta=dict(cs=cs))


# ---------- 第2章 誘導問題 ----------
def guided_line(rng):
    a, b = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3, 4])
    n = F(a * a + b * b, 2)
    v2 = G(n, a * b)
    al = G(a, b)
    return ExamItem("積分路によって値が変わる複素積分", rf"始点を $0$, 終点を ${cx(al)}$ とする次の曲線に沿って, $\displaystyle\int_C\overline{{z}}\,dz$ の値を求めよ.",
                    [Part(rf"$C$ が, $0$ と ${cx(al)}$ を結ぶ線分のとき.", tex_fr(n),
                          [rf"$z={cg(al, 't')}\ (0\le t\le1)$ とおくと, $\overline z={cg(al.conj, 't')}$, $dz={par(cx(al))}dt$。",
                           rf"$\displaystyle\int_0^1{a * a + b * b}t\,dt={tex_fr(n)}$。"]),
                     Part(rf"$C$ が, $0$ から ${a}$ への線分と, ${a}$ から ${cx(al)}$ への線分をつないだ折れ線のとき.", cx(v2),
                          [rf"$0$ から ${a}$:$z=t\ (0\le t\le {a})$ より $\displaystyle\int_0^{{{a}}}t\,dt={tex_fr(F(a * a, 2))}$。",
                           rf"${a}$ から ${cx(al)}$:$z={a}+it\ (0\le t\le {b})$ より $\displaystyle\int_0^{{{b}}}({a}-it)i\,dt={cx(G(F(b * b, 2), a * b))}$。",
                           rf"和は ${cx(v2)}$。$\overline z$ は正則でないので, 積分路によって値が変わる。"])], meta=dict(a=a, b=b))


def guided_laurent(rng):
    k, m = rng.choice([1, 2, 3, -1, -2, -3]), rng.choice([2, 3, 4])
    cs = [F(k) ** j / math.factorial(j) for j in range(4)]
    t, _ = ser(cs, -m)
    r = cs[m - 1]
    ft = frac(ex(k, "z"), f"z^{{{m}}}")
    return ExamItem("ローラン展開と複素積分", rf"$f(z)={ft}$ について, 次の問いに答えよ.",
                    [Part("$z=0$ のまわりのローラン展開を, はじめの $4$ 項まで求めよ.", rf"f(z)={t}",
                          [rf"${ex(k, 'z')}={ser(cs, 0)[0]}$ を $z^{{{m}}}$ で割って $f(z)={t}$。"]),
                     Part(rf"$C$ を円 $|z|=1$ {ORI} とするとき, $\displaystyle\int_Cf(z)\,dz$ の値を求めよ.", pii(2 * I * r),
                          [rf"$z=0$ における留数は $\dfrac1z$ の係数 ${tex_fr(r)}$。", rf"留数定理より, 値は $2\pi i\cdot{tex_fr(r) if r > 0 else par(tex_fr(r))}={pii(2 * I * r)}$。"])], meta=dict(k=k, m=m))


def guided_resint(rng):
    p, q = rng.choice([1, 2, 3]), rng.choice([-2, -1, 1, 2, 3])
    cs = [G(q), G(p)]
    a, b = rng.sample([-4, -3, -1, 0, 1, 3, 4], 2)
    if abs(a) > abs(b):
        a, b = b, a
    r = 2
    if abs(a) > r or peval(cs, G(a)) == 0 or peval(cs, G(b)) == 0:
        raise Retry
    A, B = residues(cs, [G(a), G(b)])
    both = abs(b) < r
    tot = A + B if both else A
    if tot == 0:
        raise Retry
    ans = pii(2 * I * tot)
    return ExamItem("留数と複素積分", rf"$f(z)={frac(poly(cs), lp(a) + lp(b))}$ について, 次の問いに答えよ.",
                    [Part(rf"$z={a}$ と $z={b}$ における留数を, それぞれ求めよ.", rf"\mathrm{{Res}}(f,{a})={cx(A)},\ \mathrm{{Res}}(f,{b})={cx(B)}",
                          [rf"どちらも1位の極。$\mathrm{{Res}}(f,{a})=\displaystyle\lim_{{z\to {a}}}{frac(poly(cs), lin(b))}={cx(A)}$, $\mathrm{{Res}}(f,{b})=\displaystyle\lim_{{z\to {b}}}{frac(poly(cs), lin(a))}={cx(B)}$。"]),
                     Part(rf"$C$ を円 $|z|={r}$ {ORI} とするとき, $\displaystyle\int_Cf(z)\,dz$ の値を求めよ.", ans,
                          [(rf"2つの極はどちらも $C$ の内部にあるので, 値は $2\pi i\left({add(cx(A), cx(B))}\right)={ans}$。" if both
                            else rf"$C$ の内部にある極は $z={a}$ だけなので, 値は $2\pi i\cdot{pr(cx(A))}={ans}$。")])], meta=dict(a=a, b=b, cs=cs))


def guided_rtrig(rng):
    a, b, fn, A, N, ok = trig_data(rng)
    s = trig_sol(a, b, fn, A, N, ok[0])
    sub = (r"$\cos\theta=\dfrac12\left(z+\dfrac1z\right)$" if fn == "cos" else r"$\sin\theta=\dfrac{1}{2i}\left(z-\dfrac1z\right)$")
    return ExamItem("三角関数の積分と留数", rf"$I=\displaystyle\int_0^{{2\pi}}{frac(str(A), trig_tex(a, b, fn))}\,d\theta$ について, 次の問いに答えよ.",
                    [Part(r"$z=e^{i\theta}$ とおいて, $I$ を単位円 $|z|=1$ (向きは反時計回り) に沿う複素積分で表せ.", rf"I=\int_{{|z|=1}}{trig_contour(a, b, fn, A)}\,dz",
                          [rf"$d\theta=\dfrac{{dz}}{{iz}}$, {sub} を代入して整理すると $I=\displaystyle\int_{{|z|=1}}{trig_contour(a, b, fn, A)}\,dz$。"]),
                     Part("留数定理を用いて, $I$ の値を求めよ.", ok[0], s[1:])], meta=dict(a=a, b=b, fn=fn, A=A))


def guided_rrat(rng):
    a, A = rng.choice([1, 2, 3]), rng.choice([1, 1, 2, 4])
    kind = rng.choice(["sq", "sq2"])
    num = str(A) if kind == "sq" else cr(A, "z^2")
    p, r = rat_res(kind, A, a, a)[0]
    v = pii(2 * I * r)
    f = frac(num, f"(z^2+{a * a})^2")
    ai = cx(p)
    N = num
    dtex = rf"\frac{{{N}}}{{{par(add('z', ai))}^2}}"
    return ExamItem("留数と実積分", rf"$f(z)={f}$ について, 次の問いに答えよ.",
                    [Part(rf"$z={ai}$ における留数を求めよ.", cx(r),
                          [rf"$z={ai}$ は2位の極なので, $\displaystyle\lim_{{z\to {ai}}}\frac{{d}}{{dz}}\left({dtex}\right)$ を求める。",
                           (rf"微分すると $-\dfrac{{{2 * A}}}{{{par(add('z', ai))}^3}}$。" if kind == "sq" else rf"微分すると $\dfrac{{{cr(2 * A * G(0, a).im, 'iz')}}}{{{par(add('z', ai))}^3}}$。") + rf"$z={ai}$ を代入して, 留数は ${cx(r)}$。"]),
                     Part(rf"$\displaystyle\int_{{-\infty}}^{{\infty}}{frac(num.replace('z', 'x'), f'(x^2+{a * a})^2')}\,dx$ の値を求めよ.", v,
                          [rf"上半平面の半円と実軸を合わせた閉曲線で積分する。上半平面にある極は $z={ai}$ だけで, 半径を大きくすると半円の部分の積分は $0$ に近づく。",
                           rf"値は $2\pi i\cdot\left({cx(r)}\right)={v}$。"])], meta=dict(a=a, A=A, kind=kind))


def guided_rfour(rng):
    a, m = rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
    kind = rng.choice(["cos", "xsin"])
    E = ex(-m * a)
    ai = cx(G(0, a))
    if kind == "cos":
        ans1, ans2 = "-" + frac(E, str(2 * a)) + "i", pir(F(1, a), E)
        s1 = rf"\dfrac{{{E}}}{{{2 * a}i}}={ans1}"
        num = rf"\cos {cr(m, 'x')}"
    else:
        ans1, ans2 = frac(E, "2"), pir(1, E)
        s1 = rf"\dfrac{{{cr(a, 'i')}{E}}}{{{2 * a}i}}={ans1}"
        num = rf"x\sin {cr(m, 'x')}"
    part = "実部" if kind == "cos" else "虚部"
    tot = pir(F(1, a), E) if kind == "cos" else pir(1, E + "i")
    return ExamItem("留数とフーリエ型の実積分", rf"$f(z)={four_f(a, m, kind)}$ について, 次の問いに答えよ.",
                    [Part(rf"$z={ai}$ における留数を求めよ.", ans1, [rf"$z={ai}$ は1位の極。$\displaystyle\lim_{{z\to {ai}}}\left({lin(G(0, a))}\right)f(z)={s1}$。"]),
                     Part(rf"$\displaystyle\int_{{-\infty}}^{{\infty}}{frac(num, f'x^2+{a * a}')}\,dx$ の値を求めよ. ただし, 半径 $R$ の上半円に沿う $f(z)$ の積分が, $R\to\infty$ のとき $0$ に近づくことは用いてよい.", ans2,
                          [rf"上半平面にある極は $z={ai}$ だけなので, $\displaystyle\int_{{-\infty}}^{{\infty}}f(x)\,dx=2\pi i\cdot\left({ans1}\right)={tot}$。", rf"$e^{{i\theta}}=\cos\theta+i\sin\theta$ なので, {part}をとって ${ans2}$。"])], meta=dict(a=a, m=m, kind=kind))


REGISTRY1 = [
    ProblemType("cx_polar", "極形式", "基本", g_polar),
    ProblemType("cx_exp", "指数関数の値", "基本", g_exp),
    ProblemType("cx_log", "対数関数の主値", "基本", g_log),
    ProblemType("cx_map2", "写像 w = z² による像", "基本", g_map2),
    ProblemType("cx_holo", "正則かどうかの判定", "基本", g_holo, guided=guided_holo),
    ProblemType("cx_deriv", "微分係数", "基本", g_deriv),
    ProblemType("cx_power", "ド・モアブルの公式", "標準", g_power),
    ProblemType("cx_root", "n 乗根", "標準", g_root, guided=guided_root),
    ProblemType("cx_expeq", "指数関数の方程式", "標準", g_expeq),
    ProblemType("cx_trig", "三角関数の値", "標準", g_trig),
    ProblemType("cx_invmap", "写像 w = 1/z による像", "標準", g_invmap),
    ProblemType("cx_harm", "調和関数から正則関数を求める", "標準", g_harm, guided=guided_harm),
]
REGISTRY2 = [
    ProblemType("cx_line", "曲線に沿う複素積分", "基本", g_line, guided=guided_line),
    ProblemType("cx_prim", "原始関数を使う複素積分", "基本", g_prim),
    ProblemType("cx_cauchy", "コーシーの積分定理", "基本", g_cauchy),
    ProblemType("cx_formula", "コーシーの積分表示", "基本", g_formula),
    ProblemType("cx_taylor", "テイラー展開", "基本", g_taylor),
    ProblemType("cx_res", "極における留数", "基本", g_res),
    ProblemType("cx_dformula", "コーシーの積分表示(導関数)", "標準", g_dformula),
    ProblemType("cx_radius", "テイラー展開の収束半径", "標準", g_radius),
    ProblemType("cx_laurent", "ローラン展開", "標準", g_laurent, guided=guided_laurent),
    ProblemType("cx_pole", "極の位数と留数", "標準", g_pole),
    ProblemType("cx_resint", "留数定理による積分", "標準", g_resint, guided=guided_resint),
    ProblemType("cx_rtrig", "実積分(三角関数の有理式)", "標準", g_rtrig, guided=guided_rtrig),
    ProblemType("cx_rrat", "実積分(有理関数)", "標準", g_rrat, guided=guided_rrat),
    ProblemType("cx_rfour", "実積分(フーリエ型)", "標準", g_rfour, guided=guided_rfour),
    ProblemType("cx_invlap", "留数による逆ラプラス変換", "標準", g_invlap),
]
GUIDED_NAMES = {
    "cx_holo": "コーシー・リーマンの関係式 → 導関数", "cx_root": "極形式 → n 乗根", "cx_harm": "調和関数の相手 v → 正則関数 f(z)",
    "cx_line": "線分に沿う積分 → 折れ線に沿う積分", "cx_laurent": "ローラン展開 → 留数と複素積分", "cx_resint": "2つの極の留数 → 複素積分",
    "cx_rtrig": "単位円の複素積分に直す → 三角関数の積分", "cx_rrat": "2位の極の留数 → 有理関数の実積分", "cx_rfour": "留数 → フーリエ型の実積分",
}


def tab1():
    render("complex1", REGISTRY1, "複素関数 第1章 正則関数")


def tab2():
    render("complex2", REGISTRY2, "複素関数 第2章 積分")
