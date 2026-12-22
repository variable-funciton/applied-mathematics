"""管理人用:記述式の問題セットの作成

演習と同じ生成関数から、章をまたいで問題の型と題数を選び、
数学IB の試験と同じ構成(本体 + problems.tex / answers.tex)の LaTeX 一式を作る。
"""
import io
import random
import zipfile

import streamlit as st

from topics import ex_control, ex_ztrans, ex_complex, ex_bromwich
from topics import ex_ch1, ex_ch2, ex_ch3, ex_dft, ex_fourier, ex_gradient, ex_lp, ex_hilbert, ex_multiplier, ex_wavelet, ex_wavelet_image, ex_laplace, ex_finance, ex_distribution, ex_orth, ex_lode, ex_newton, ex_pde_adv, ex_pde_sep, ex_pfrac, ex_rodrigues, ex_special
from topics import admin_security as sec
from topics.ex_core import CLASS_LINE, NENDO, PREAMBLE, Retry, build, exam_item_from_problem, md_to_tex, punct, rng_for

# 試験範囲として選べる章(章を増やしたらここに足す)
CHAPTERS = [
    ("ベクトル解析 第1章 ベクトル関数", ex_ch1.REGISTRY),
    ("ベクトル解析 第2章 スカラー場とベクトル場", ex_ch2.REGISTRY),
    ("ベクトル解析 第3章 線積分・面積分", ex_ch3.REGISTRY),
    ("ベクトル解析 発展 ロドリゲスの回転公式", ex_rodrigues.REGISTRY),
    ("ベクトル解析 発展 楕円の内部での光の反射", ex_ch3.REGISTRY_ELLIPSE),
    ("ベクトル解析 発展 勾配降下法", ex_gradient.REGISTRY),
    ("ラプラス変換 第1章 定義と性質", ex_laplace.REGISTRY1),
    ("ラプラス変換 第1章 4+. 部分分数分解(ヘヴィサイドの方法)", ex_pfrac.REGISTRY),
    ("ラプラス変換 第2章 0. 線形微分方程式の解(準備)", ex_lode.REGISTRY),
    ("ラプラス変換 第2章 応用", ex_laplace.REGISTRY2),
    ("ラプラス変換 第2章 3+. 制御への応用", ex_control.REGISTRY),
    ("ラプラス変換 発展 逆変換と複素積分", ex_bromwich.REGISTRY),
    ("フーリエ解析 第1章 フーリエ級数", ex_fourier.REGISTRY),
    ("フーリエ解析 第3章 離散フーリエ変換", ex_dft.REGISTRY),
    ("フーリエ解析 第3章 5+. z 変換", ex_ztrans.REGISTRY),
    ("フーリエ解析 発展 ハール・ウェーブレット", ex_wavelet.REGISTRY),
    ("フーリエ解析 発展 画像の類似度判定", ex_wavelet_image.REGISTRY),
    ("フーリエ解析 発展 関数空間 L² と Lᵖ", ex_lp.REGISTRY),
    ("フーリエ解析 発展 ヒルベルト変換", ex_hilbert.REGISTRY),
    ("フーリエ解析 発展 フーリエマルチプライヤー", ex_multiplier.REGISTRY),
    ("複素関数 第1章 正則関数", ex_complex.REGISTRY1),
    ("複素関数 第2章 積分", ex_complex.REGISTRY2),
    ("偏微分方程式 0. 変数分離法", ex_pde_sep.REGISTRY),
    ("偏微分方程式 発展(流体・量子・半導体)", ex_pde_adv.REGISTRY),
    ("偏微分方程式 発展5. ニュートンポテンシャル", ex_newton.REGISTRY),
    ("偏微分方程式 発展6. ブラック・ショールズ方程式", ex_finance.REGISTRY),
    ("その他 シュワルツの超関数の理論", ex_distribution.REGISTRY),
    ("特殊関数 ガンマ関数・ベータ関数", ex_special.REGISTRY),
    ("特殊関数 直交関数系", ex_orth.REGISTRY),
]
GUIDED_NAMES = {**getattr(ex_ch1, "GUIDED_NAMES", {}), **ex_ch2.GUIDED_NAMES, **ex_ch3.GUIDED_NAMES,
                **ex_laplace.GUIDED_NAMES, **ex_special.GUIDED_NAMES,
                **ex_rodrigues.GUIDED_NAMES, **ex_gradient.GUIDED_NAMES, **ex_fourier.GUIDED_NAMES, **ex_wavelet.GUIDED_NAMES, **ex_dft.GUIDED_NAMES, **ex_multiplier.GUIDED_NAMES, **ex_lp.GUIDED_NAMES, **ex_wavelet_image.GUIDED_NAMES, **ex_pde_sep.GUIDED_NAMES, **ex_lode.GUIDED_NAMES, **ex_pfrac.GUIDED_NAMES, **ex_pde_adv.GUIDED_NAMES, **ex_newton.GUIDED_NAMES, **ex_finance.GUIDED_NAMES, **ex_distribution.GUIDED_NAMES, **ex_orth.GUIDED_NAMES, **ex_hilbert.GUIDED_NAMES, **ex_control.GUIDED_NAMES, **ex_ztrans.GUIDED_NAMES, **ex_complex.GUIDED_NAMES, **ex_bromwich.GUIDED_NAMES}


def catalog():
    """選べる問題の一覧:(表示名, 章, 型, 誘導問題にするか)"""
    out = []
    for ch, reg in CHAPTERS:
        for t in reg:
            out.append((f"{ch}|{t.name}", ch, t, False))
            if t.guided is not None:
                gname = GUIDED_NAMES.get(t.key, t.name)
                out.append((f"{ch}|【誘導 5点×2】{gname}", ch, t, True))
    return out


# ロドリゲスの回転公式:試験では導出の時間がないので、必要なら問題文にヒントとして載せる
RODRIGUES_HINT = (r" (ヒント:単位ベクトル $\vec k$ を軸に, ベクトル $\vec v$ を右ねじの向きに角 $\theta$ 回転させたベクトルは "
                  r"$\vec v\,'=\vec v\cos\theta+(\vec k\times\vec v)\sin\theta+\vec k\,(\vec k\cdot\vec v)(1-\cos\theta)$ "
                  r"である(ロドリゲスの回転公式).)")
RODRIGUES_HINT_MATRIX = (r" (ヒント:単位ベクトル $\vec k=(k_1,k_2,k_3)$ を軸とする角 $\theta$ の回転行列は "
                         r"$R=I+\sin\theta\,K+(1-\cos\theta)K^2$, "
                         r"$K=\begin{pmatrix}0&-k_3&k_2\\ k_3&0&-k_1\\ -k_2&k_1&0\end{pmatrix}$ である"
                         r"(ロドリゲスの回転公式). ベクトルは縦ベクトルとして扱う.)")


def add_hint(item, key):
    """ロドリゲスの回転公式の型にヒントを付ける"""
    if key.startswith("rg_"):
        item.intro = item.intro + (RODRIGUES_HINT_MATRIX if key == "rg_matrix" else RODRIGUES_HINT)
    return item


def make_items(selection, seed, rodrigues_hint=False):
    """selection: [(表示名, 題数)] または [(表示名, 題数, 解答欄の高さ)] → ExamItem のリスト。
    解答欄の高さ(1題が問題用紙で占める割合)は item.meta["height"] に入れる(None = 型の標準)。
    rodrigues_hint=True ならロドリゲスの回転公式をヒントとして載せる"""
    cat = {c[0]: c for c in catalog()}
    items = []
    k = 0
    for sel in selection:
        name, cnt = sel[0], sel[1]
        height = sel[2] if len(sel) > 2 else None
        _, ch, t, guided = cat[name]
        for j in range(cnt):
            rng = rng_for("exam", seed, k, t.key, guided)
            if guided:
                for _ in range(200):
                    try:
                        items.append(t.guided(rng))
                        break
                    except Retry:
                        continue
                else:
                    raise RuntimeError(f"{t.name}: 誘導問題を生成できませんでした")
            else:
                items.append(exam_item_from_problem(build(t, rng)))
            if rodrigues_hint:
                add_hint(items[-1], t.key)
            items[-1].meta["height"] = height
            k += 1
    return items


# ------------------------------------------------------------
# LaTeX
# ------------------------------------------------------------
# 1題が問題用紙で占める割合(解答欄の広さ)。数学IB の試験問題と同じ選択肢
HEIGHTS = {"型の標準": None, "1/4 ページ": 1 / 4, "1/3 ページ": 1 / 3, "1/2 ページ": 1 / 2, "2/3 ページ": 2 / 3,
           "1 ページ": 1.0}
DEFAULT_HEIGHT = 1 / 3      # 高さを指定した題と同じ問題セットで, 「型の標準」の題が占める割合


def page_sizes(n):
    """1ページの問題数(10題なら 3, 4, 3 と昨年度の期末試験と同じ)"""
    if n == 10:
        return [3, 4, 3]
    sizes = []
    while n > 0:
        k = 3 if n != 4 else 4
        k = min(k, n)
        sizes.append(k)
        n -= k
    return sizes


def _height(it):
    return it.meta.get("height") if it.meta else None


def uses_heights(items):
    """解答欄の広さを1題でも指定していれば True(すべて「型の標準」なら従来どおりの割り付け)"""
    return any(_height(it) is not None for it in items)


def paginate(items):
    """ページごとの題のリスト。すべて「型の標準」なら従来どおり(10題なら 3, 4, 3)。
    指定があれば, 1題の割合を足して1ページを超えないように前から詰める"""
    if not uses_heights(items):
        out, i = [], 0
        for size in page_sizes(len(items)):
            out.append(items[i:i + size])
            i += size
        return out
    pages, fill = [[]], 0.0
    for it in items:
        h = _height(it) or DEFAULT_HEIGHT
        if pages[-1] and fill + h > 1.0 + 1e-9:
            pages.append([])
            fill = 0.0
        pages[-1].append(it)
        fill += h
    return pages


def _space(h, n_parts=1):
    """解答欄の空白。h = None なら従来の固定の空白, 指定があればページの残りを割合に応じて分ける(\\stretch)"""
    if h is None:
        return "\\vspace{4cm}\\vfill\n" if n_parts == 1 else "  \\vspace{2.5cm}\\vfill\n"
    w = f"{12 * h / n_parts:.4g}"     # 1ページ = 12(比だけが効く)
    return ("" if n_parts == 1 else "  ") + f"\\vspace{{\\stretch{{{w}}}}}\n"


def _item_tex(it, answers, h=None):
    """h: 解答欄の割合(None なら従来の固定の空白)。本番の問題との一致の検出は h=None の形で行う"""
    from topics.ex_fig import tikz
    fig = tikz(it.figure)
    afig = tikz(it.answer_figure) if answers else ""
    head = rf"\item {md_to_tex(it.intro)}"
    if len(it.parts) == 1 and not it.parts[0].statement:
        p = it.parts[0]
        body = head + rf" \hfill ({it.points}点)" + "\n" + (fig + "\n" if fig else "")
        if answers:
            body += _answer_box([("", p)]) + (afig + "\n" if afig else "")
        else:
            body += _space(h)
        return body
    body = head + rf" \hfill (各{it.parts[0].points}点)" + "\n" + (fig + "\n" if fig else "") + "  \\begin{enumerate}\n"
    for p in it.parts:
        body += rf"  \item {md_to_tex(p.statement)}" + "\n"
        if answers:
            body += _answer_box([("", p)], indent="  ")
        else:
            body += _space(h, len(it.parts))
    body += "  \\end{enumerate}\n" + (afig + "\n" if afig else "")
    return body


def _answer_box(parts, indent=""):
    out = indent + "  \\begin{itembox}[l]{解答・解説}\n"
    for _, p in parts:
        if p.answer:
            out += indent + rf"    \textbf{{答：${p.answer}$}}\\" + "\n\n"
        out += "\n\n".join(indent + "    " + md_to_tex(s) for s in p.solution) + "\n"
    out += indent + "  \\end{itembox}\n" + indent + "\\vfill\n"
    return out


def problems_file(items, answers=False):
    """解答・解説も問題と同じページ割りにする(解答が長くて入りきらない分は LaTeX が次のページに送る)"""
    out = []
    hmode = uses_heights(items)
    for page in paginate(items):
        pts = sum(it.points for it in page)
        out += [_item_tex(it, answers, (_height(it) or DEFAULT_HEIGHT) if hmode else None) for it in page]
        out.append(rf"\vfill \hfill \underline{{小計：\hspace{{1.5cm}}点/{pts}点}}\clearpage")
    kind = "解答・解説" if answers else "問題"
    return f"% {kind}(本体から \\input する)\n" + "\n".join(out) + "\n"


def main_file(title, inner, answer, seed, total):
    t = title + (" 解答" if answer else "")
    score = ("" if answer else
             "\\begin{flushright}\n \\setlength{\\fboxsep}{0.3cm}\\fbox{\\emph{総合得点}\\hspace{2.5cm} /\\emph{"
             + f"{total}点" + "}}\n\\end{flushright}\n")
    return (PREAMBLE + "\\makeatletter\n" + rf"\title{{{t}}}" + "\n" + rf"\author{{{CLASS_LINE}}}" + "\n"
            + rf"\date{{配点:各10点\quad (問題番号 {seed})}}" + "\n"
            + "\\begin{document}\n\\maketitle\n" + score + "\\begin{enumerate}\n"
            + rf"\input{{{inner}}}" + "\n\\end{enumerate}\n\\end{document}\n")


def exam_files(items, title, seed):
    total = sum(it.points for it in items)
    return {
        "試験問題.tex": main_file(title, "problems.tex", False, seed, total),
        "試験問題-Ans.tex": main_file(title, "answers.tex", True, seed, total),
        "problems.tex": problems_file(items, False),
        "answers.tex": problems_file(items, True),
    }


def exam_zip(items, title, seed):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in exam_files(items, title, seed).items():
            z.writestr(name, text)
    return buf.getvalue()


# ------------------------------------------------------------
# 画面
# ------------------------------------------------------------
def _password():
    try:
        for name in ("admin_password", "teacher_password"):   # 旧い名前 teacher_password もそのまま使える
            if name in st.secrets:
                return st.secrets[name]
        return None
    except Exception:
        return None


def _new_seed():
    st.session_state["exam_seed"] = random.randint(10000, 99999)


def tab():
    pw = _password()
    if pw is None:
        st.warning("管理人用パスワードが設定されていないため、このページは使えません。")
        st.markdown(
            "**設定のしかた**\n"
            "- Streamlit Community Cloud:アプリの Settings → Secrets に `admin_password = \"(パスワード)\"` と書く。\n"
            "- 手元で動かす場合:`.streamlit/secrets.toml` に同じ1行を書く(このファイルは GitHub に上げない)。"
        )
        return
    if not sec.gate(pw):
        return
    sec.status_panel()

    st.info("試験範囲に合わせて、章をまたいで問題の型と題数を選ぶ。1題10点(誘導問題は5点×2で1題)。"
            "数値は問題番号から決まるので、同じ番号なら同じ試験が再現できる。")
    title = st.text_input("試験のタイトル", f"{NENDO} 数学IV 後期中間試験", key="exam_title")

    cat = catalog()
    names = [c[0] for c in cat]
    st.markdown("**出題する問題の型**(上から選んだ順に並ぶ)")
    chosen = []
    for ch, reg in CHAPTERS:
        opts = [n for n in names if n.startswith(ch + "|")]
        with st.expander(ch, expanded=ch.startswith("ベクトル解析")):
            sel = st.multiselect("型を選ぶ", opts, format_func=lambda s: s.split("|", 1)[1], key=f"exam_sel_{ch}")
            cols = st.columns(3)
            hs = list(HEIGHTS)
            for i, n in enumerate(sel):
                with cols[i % 3].container(border=True):
                    cnt = st.number_input(n.split("|", 1)[1], 1, 5, 1, key=f"exam_cnt_{n}")
                    lab = st.selectbox("1題の解答欄", hs, key=f"exam_h_{n}",
                                       help="1題が問題用紙で占める割合。すべて「型の標準」なら従来どおり1ページに3〜4題。")
                chosen.append((n, int(cnt), HEIGHTS[lab]))
    total_q = sum(c[1] for c in chosen)
    if total_q == 0:
        st.caption("型を選ぶと、ここに試験の構成が表示される。")
        return
    msg = f"合計 {total_q} 題({total_q * 10} 点)"
    (st.success if total_q == 10 else st.warning)(msg + ("" if total_q == 10 else "。100点にするには10題にする。"))

    if "exam_seed" not in st.session_state:
        _new_seed()
    c1, c2 = st.columns(2)
    seed = int(c1.number_input("問題番号", 1, 99999, step=1, key="exam_seed"))
    c2.button("別の数値で作り直す", on_click=_new_seed, key="exam_new")
    shuffle = c2.checkbox("出題順をシャッフルする", key="exam_shuffle")
    rhint = c2.checkbox("ロドリゲスの回転公式をヒントとして問題文に載せる", value=True, key="exam_rhint",
                        help="ロドリゲスの回転公式の型を選んだときだけ効く。導出の時間がない試験向け。")

    if sec.secret("exam_salt"):
        use_salt = not c2.checkbox("秘密の値を混ぜない(以前に作った問題セットを再現する)", key="exam_nosalt",
                                   help="exam_salt を設定する前に作った問題セットを, 同じ問題番号で作り直すときだけ使う。")
    else:
        use_salt = False
        st.warning("Secrets に exam_salt(問題番号に混ぜる秘密の値)が設定されていない。コードを見られると, 問題番号と範囲から同じ問題セットを再現できてしまう。")
    gseed = sec.effective_seed(seed, use_salt)
    items = make_items(chosen, gseed, rodrigues_hint=rhint)
    if shuffle:
        random.Random(gseed).shuffle(items)

    texs = [_item_tex(it, False) for it in items]
    titles = [it.title for it in items]
    for name, idx, n in sec.watch_check(texs, titles):
        st.error(f"登録済みの本番の問題セット「{name}」と同じ問題が {len(idx)} 題あります(" + ", ".join(f"{i + 1}." for i in idx) + ")。"
                 "管理人の通知先に緊急のメールを送った。")

    pages = paginate(items)
    pos = {id(it): i for i, it in enumerate(items, 1)}
    lines = []
    for k, page in enumerate(pages, 1):
        lab = " ".join(f"{pos[id(it)]}." for it in page)
        if uses_heights(items):
            fill = sum((_height(it) or DEFAULT_HEIGHT) for it in page)
            lab += f"(約 {fill:.2f} ページ分)"
        lines.append(f"{k}ページ目:{lab}")
    st.caption("問題用紙のページ割り(" + ("解答欄の指定に従う" if uses_heights(items) else "従来どおり") + f", 全 {len(pages)} ページ)  \n"
               + "  \n".join(lines))

    st.subheader("プレビュー")
    for i, it in enumerate(items, 1):
        with st.container(border=True):
            st.markdown(punct(f"**{i}.** {it.intro}　({it.points}点)"))
            if it.figure is not None:
                from topics.ex_fig import plotly_fig
                st.plotly_chart(plotly_fig(it.figure, height=320), width="stretch", key=f"exam_fig_{seed}_{i}")
            if len(it.parts) > 1 or it.parts[0].statement:
                for j, p in enumerate(it.parts, 1):
                    st.markdown(punct(f"({j}) {p.statement}　({p.points}点)"))
            if st.checkbox("解答を表示", key=f"exam_show_{seed}_{i}"):
                for j, p in enumerate(it.parts, 1):
                    if len(it.parts) > 1:
                        st.markdown(f"({j})")
                    if p.answer:
                        st.markdown(f"答:${p.answer}$")
                    for s in p.solution:
                        st.markdown(punct(s))
                if it.answer_figure is not None:
                    from topics.ex_fig import plotly_fig
                    st.plotly_chart(plotly_fig(it.answer_figure, height=320), width="stretch", key=f"exam_afig_{seed}_{i}")
    st.download_button("LaTeX 一式をダウンロード(.zip)", exam_zip(items, title, seed),
                       file_name=f"試験問題_{seed}.zip", mime="application/zip", key="exam_dl",
                       on_click=sec.watch_check, args=(texs, titles, "ダウンロード"))
    st.caption("zip の中身:試験問題.tex / 試験問題-Ans.tex(本体)、problems.tex / answers.tex(\\input される問題・解答)。"
               "uplatex + dvipdfmx でコンパイルする。")

    with st.expander("この問題セットを本番として登録する(同じ問題が作られたら緊急の通知を送る)"):
        st.markdown("本番に使う問題セットを登録しておくと, その後に誰かが同じ問題を(1題でも)作ったりダウンロードしたりしたとき, "
                    "通知先に【緊急】のメールが届く。登録したこのセッションでは通知しない。")
        if not use_salt:
            st.warning("秘密の値を混ぜずに作った問題セットは, 公開されているコードから手元で再現されても検出できない。本番は秘密の値を混ぜて作る。")
        wname = st.text_input("登録名", title, key="exam_watch_name")
        if st.button("登録用の行を作る", key="exam_watch_reg"):
            st.session_state["exam_watch_line"] = sec.register_snippet(wname, texs)
        if st.session_state.get("exam_watch_line"):
            st.markdown("Secrets(Settings → Secrets)の `[exam_watch]` の下にこの1行を加えて保存する"
                        "(`[exam_watch]` がまだなければ, 1行目も加える)。保存してから反映まで1分ほどかかることがある。")
            st.code("[exam_watch]\n" + st.session_state["exam_watch_line"], language="toml")
            st.caption("試験が終わったら, その行を Secrets から消してよい。問題を手で直した場合も, 直していない題は検出される。")
