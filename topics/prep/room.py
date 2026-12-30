"""編入試験対策室の画面

- 演習:gen/registry.py の型(記述式)。問題 → ヒント → 解答・解説 → 答案の書き方
- 動かせる図:sim/*.js を1つの HTML にまとめて, 画面の中で動かす。ダウンロードもできる
- 問題・解説・図は Project-TS の tools/export_prep.py で書き出す。ここでは画面だけを作る
"""
import importlib
import json
import random
import re
from pathlib import Path

import streamlit as st

from common import is_phone, show
from topics.ex_core import md, punct, rng_for

from . import compare, mock, proof
from .gen import ans_tips, noguide
from .gen.ex_core import Retry
from .gen.ex_fig import paths_plotly
from .gen.registry import CHAPTERS, SETS, TYPES
from .gen.scene3 import height, preset
from .gen.sims import REL, SIMS
from .gen.surf_fig import SURF, before, sheet, tall

SIM_DIR = Path(__file__).with_name("sim")
TITLE = dict(SIMS)
UNITS = {name: [t.key for t in reg] for name, reg in CHAPTERS}         # 単元 → 型
TIP_HEADS = (("short", "減点されにくい答案例"), ("write", "これが抜けると減点されやすい"),
             ("cut", "最後まで間に合わないとき"), ("check", "点検するところ"))


# ------------------------------------------------------------
# 演習
# ------------------------------------------------------------
def make(key, no, tries=300):
    """型 key の no 番の問題。同じ番号なら同じ問題になる"""
    rng = rng_for("prep", no, key)
    for _ in range(tries):
        try:
            return TYPES[key].gen(rng)
        except Retry:
            continue
    raise RuntimeError(f"{key}: 問題を生成できませんでした")


def _another(k, top=9999):
    st.session_state[k] = random.randint(1, top)


def _sub(fig):
    """図の中の C_{1} や e^{2} のような文字を, 下付き・上付きにする"""
    f = lambda t: re.sub(r"\^\{?(\w+)\}?", r"<sup>\1</sup>", re.sub(r"_\{(\w+)\}", r"<sub>\1</sub>", t))  # noqa: E731
    fig.for_each_annotation(lambda a: a.update(text=f(a.text or "")))
    for t in fig.data:
        if t.type == "scatter" and t.text is not None:
            t.text = [f(x) for x in t.text]
    return fig


def _tips(key, p, bare=False):
    t = ans_tips.build(key, p.solution, p.exam_answer, p.meta)
    t = noguide.tips(t) if bare else t
    for part, head in TIP_HEADS:
        st.markdown(f"**{head}**")
        if part in ("write", "check"):
            st.markdown("\n".join(f"- {punct(x)}" for x in t[part]))
        else:
            for x in [t[part]] if isinstance(t[part], str) else t[part]:
                st.markdown(md(x))
    st.caption(punct(ans_tips.NOTE))


def figure(spec, uid):
    """問題・解答の図。いくつか並んだ図(panels)は, 列に分けて表示する"""
    if spec is None:
        return
    if spec["kind"] != "panels":
        show(_sub(paths_plotly(spec)), key=uid)
        return
    for i, (c, g) in enumerate(zip(st.columns(len(spec["panels"])), spec["panels"])):
        with c:
            show(_sub(paths_plotly(g)), key=f"{uid}_{i}")
    if spec.get("caption"):
        st.caption(spec["caption"])


def situation(key, p, uid, on=True, full=None):
    """問題の図。空間図形の問題では, その問題の数値のまま回して見られる図も出す。
    極値の問題では曲面を出す(停留点は, 図の中で「表示」を選ぶまで隠す。full は誘導のある形の問題)"""
    sc, sh = preset(key, p.meta), before(key, full or p)
    if sh:
        if st.toggle("この問題の曲面を動かす(指やマウスで回せます)", value=on, key=f"{uid}_bef"):
            embed(sim_html("surf", json.dumps(sh)), tall(key, is_phone()))
        return
    if sc and st.toggle("この問題の図を動かす(指やマウスで回せます)", value=on, key=f"{uid}_sit"):
        embed(sim_html(sc[0], json.dumps(sc[1])), height(key, is_phone()))
    else:
        figure(p.figure, f"{uid}_pfig")


def _graph(key, p, uid):
    """解答の図。2変数関数の極値・最大最小などでは, その問題の曲面を回して見られる図も出す(p は誘導のある形の問題)"""
    if key in SURF and st.toggle("曲面を回して見る(指やマウスで回せます。切ると紙と同じ図になります)", value=True, key=f"{uid}_surf"):
        sh, cap = sheet(key, p)
        embed(sim_html("surf", json.dumps(sh)), tall(key, is_phone()))
        st.caption(cap)
    else:
        figure(p.answer_figure, f"{uid}_fig")


def _answer(key, p, uid, full=None):
    """解答・解説と図"""
    with st.container(border=True):
        for x in p.solution:
            st.markdown(md(x))
        if p.exam_answer:
            st.markdown(f"**答** ${p.exam_answer}$")
        _graph(key, full or p, uid)


def _marking(key, p, uid):
    """模擬試験の採点:解答と, 答案の書き方"""
    with st.expander("解答・解説"):
        if preset(key, p.meta):
            situation(key, p, f"{uid}_m", on=False)
        _answer(key, p, uid)
    with st.expander("答案の書き方(採点のときに見るところ)"):
        _tips(key, p)


@st.fragment
def practice(keys, pre):
    """型を選んで解く。pre はウィジェットの key の接頭辞"""
    key = st.selectbox("問題の型", keys, format_func=lambda k: f"{TYPES[k].name}({TYPES[k].level})", key=f"{pre}_type")
    no_key = f"{pre}_no_{key}"
    c1, c2 = st.columns([1, 2], vertical_alignment="bottom")
    st.session_state.setdefault(no_key, 1)
    no = int(c1.number_input("問題番号", 1, 9999, step=1, key=no_key, help="同じ番号なら同じ問題が出ます。友だちと番号をそろえて解けます。"))
    c2.button("別の数値の問題にする", on_click=_another, args=(no_key,), key=f"{pre}_new_{key}")
    full = p = make(key, no)
    bare = noguide.bare(key, p) if key in noguide.RULES and st.toggle("誘導なしで解く(最後の問いだけを出す)", key=f"{pre}_bare",
                                                                      help="東京科学大学や東京農工大学のように, 小問の誘導が少ない試験の練習です。") else None
    if bare:
        p = bare
        st.caption("どの順に進めるかを, はじめに自分で決めます。進め方がわからないときは, ヒントの「手順」を1つずつ見てください。")
    with st.container(border=True):
        st.markdown(md(p.statement))
    uid = f"{pre}_{key}_{no}"
    situation(key, p, uid, full=full)
    for i, h in enumerate(p.hints, 1):
        with st.expander(f"ヒント {i}"):
            st.markdown(md(h))
    if st.toggle("解答・解説を表示", key=f"{uid}_ans"):
        _answer(key, p, uid, full)
    if st.toggle("答案の書き方を表示(答えも出ます)", key=f"{uid}_tip"):
        with st.container(border=True):
            _tips(key, full, bool(bare))
    own = preset(key, p.meta)
    sims = [k for k, _ in SIMS if key in REL[k] and not (own and own[0] == k)]
    if sims and st.toggle("関係する動かせる図を表示:" + "・".join(TITLE[k] for k in sims), key=f"{pre}_{key}_sim"):
        for k in sims:
            sim_view(k, f"{pre}_{key}")


def _exercise(*units, see=None):
    """see:基本を復習できる, このアプリの分野"""
    keys = [k for u in units for k in UNITS[u]]

    def page():
        st.markdown(f"記述式の問題が {len(keys)} 種類あります。紙に答案を書いてから, 解答と見くらべてください。"
                    + (f"公式や基本の計算は, 左のメニューの「{see}」で復習できます。" if see else ""))
        practice(keys, "pr_" + str(list(UNITS).index(units[0])))
    return page


# ------------------------------------------------------------
# 動かせる図
# ------------------------------------------------------------
@st.cache_data(show_spinner=False, max_entries=60)
def sim_html(k, values=""):
    """外部のファイルを読みこまない, 1つだけで動く HTML。values は, はじめの値(JSON)"""
    js = (f"window.PRESET = {values};\n" if values else "") + "\n".join((SIM_DIR / f"{n}.js").read_text(encoding="utf-8") for n in ("core", k))
    css = (SIM_DIR / "style.css").read_text(encoding="utf-8")
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{TITLE[k]}</title>\n<style>\n{css}</style>\n</head>\n<body>\n<nav></nav>\n<main></main>\n"
            f"<noscript><p>この図を動かすには, ブラウザの JavaScript を有効にしてください。</p></noscript>\n<script>\n{js}\nboot();\n</script>\n</body>\n</html>\n")


def embed(html, height):
    """HTML を画面の中で動かす。新しい Streamlit では st.iframe, 古いものでは components.html を使う"""
    if hasattr(st, "iframe"):
        try:
            st.iframe(html, height=height)
            return
        except Exception:               # 引数の決まりが違うとき
            pass
    import streamlit.components.v1 as components
    components.html(html, height=height, scrolling=True)


def sim_view(k, pre):
    html = sim_html(k)
    embed(html, 1500 if is_phone() else 1060)          # 図の中でもう一度スクロールしなくてすむ高さ
    st.download_button("この図をダウンロード(HTML)", html, file_name=TITLE[k].replace(" ", "") + ".html", mime="text/html", key=f"{pre}_dl_{k}")
    st.caption("ダウンロードしたファイルは, インターネットなしで動きます。パソコンではダブルクリックするとブラウザで開きます。"
               "iPhone・iPad では,「ファイル」アプリのプレビューでは動かないことがあるので, この画面で使ってください。")


def _sims(*names):
    def page():
        k = names[0] if len(names) == 1 else st.selectbox("題材", names, format_func=TITLE.get, key=f"psim_{names[0]}")
        sim_view(k, f"psim_{names[0]}")
    return page


# ------------------------------------------------------------
# はじめに
# ------------------------------------------------------------
def tab_guide():
    st.markdown(f"""
大学編入の筆記試験にむけて, 記述式の問題を練習する部屋です。問題は {len(TYPES)} 種類あり, 番号を変えると数値の違う問題になります。
どれも練習用に作った問題で, 大学の過去問ではありません。

1. 左のメニューで分野を選び, 問題の型を選ぶ。
2. 紙に答案を書く。わからないときは, ヒントを1つずつ開く。
3. 解答・解説と見くらべ, 「答案の書き方」で抜けているところを確かめる。
4. 別の数値の問題で, もう一度解く。
5. 慣れたら「誘導なしで解く」をオンにして, 小問の誘導がない形でも解いてみる(できる型だけ)。
6. ひととおり練習したら, 「9. 大学編入模擬試験問題」で, 時間をはかって1回分を解く。

受験する大学が決まっている人は, 上の「志望大学別」から始められます。決まっていない人は, 「志望大学別」のいちばん上にある12の型から始めてください。大学ごとの違いは「大学の比べ方」にまとめてあります。出題の範囲は年度によって変わるので, 必ずその年度の募集要項で確かめてください。
""")
    for head, items in ans_tips.COMMON:
        st.subheader(head)
        st.markdown("\n".join(f"- {punct(x)}" for x in items))
    st.caption(punct(ans_tips.NOTE))


def tab_univ():
    u = st.selectbox("大学", list(SETS), key="puniv")
    trend, keys = SETS[u]
    if u == compare.FIRST:
        st.markdown(punct(trend))
        st.caption("「大学の比べ方」で, どの大学にどの分野が出るかを見られます。志望校が決まったら, 上で大学を選んでください。")
        practice(keys, "pu_first")
        return
    st.markdown(f"**出題の傾向** {punct(trend)}")
    st.caption("おもに2018年度以降の編入試験の出題をもとにまとめたものです。受験する年度の範囲は, 募集要項で確かめてください。使った資料は「参考文献」にあります。")
    st.markdown(f"この部屋の問題のうち, 傾向に合うものは {len(keys)} 種類です。これ以外の分野も出るので, 授業の内容の復習もしておきましょう。")
    practice(keys, f"pu_{compare.UNIVS.index(u)}")


BOOKS = [
    ("過去の問題をさがす", ["usui_ic", "gunma_hen"]),
    ("基礎から始める本", ["usui2025", "sakurai_nyumon", "sakurai_tettei"]),
    ("分野をしぼって, くわしく学ぶ本", ["sakurai_bibun", "sakurai_senkei", "sakurai_oyo"]),
    ("たくさん解く本", ["hayashi2013", "sakurai_kakomon"]),
]


def tab_refs():
    st.markdown("編入試験の勉強に使える本とサイトです。全部をそろえる必要はありません。**1冊を選んで, くり返し解く**ほうが力がつきます。")
    R = importlib.import_module("topics.references")
    book = {r["key"]: r for r in R.all_refs()}
    for head, keys in BOOKS:
        st.subheader(head)
        st.markdown("\n".join(f"- {R.fmt(book[k])}  \n  {book[k]['note']}" for k in keys if k in book))
    st.subheader("大学の公式の情報")
    st.markdown("- **募集要項**:出題の範囲・日程・配点は年度によって変わります。必ず, 受験する年度のものを大学の公式サイトで確かめてください。\n"
                "- **過去の問題**:大学がホームページで公開したり, 窓口や郵送で配ったりしていることがあります。志望する大学の入試のページで調べてください。")
    st.caption("この部屋の問題は, 練習用に新しく作ったものです。上の本やサイトの問題文・解答は, この部屋にはのせていません。外部のサイトの内容や URL は変わることがあります。"
               "文献の一覧(BibTeX つき)は「📚 参考文献」のページにもあります。")


# ------------------------------------------------------------
# 模擬試験・志望校アンケート
# ------------------------------------------------------------
def tab_mock():
    mock.page(make, _marking, embed, md, _another, figure)


@st.cache_data(show_spinner=False, max_entries=4)
def form_qr(url):
    from qr import qr_png
    return qr_png(url, scale=8, border=3)


def tab_form():
    try:
        url = str(st.secrets.get("prep_form_url", "") or "").strip()
    except Exception:
        url = ""
    st.markdown("志望する大学や, 知りたいことを教えてください。集まった情報をもとに, この部屋の問題を少しずつ増やしていきます。")
    if not url.startswith("https://"):
        st.info("アンケートは準備中です。")
        return
    c1, c2 = st.columns([2.2, 1])
    with c1:
        st.link_button("志望校アンケートに回答する(Microsoft Forms)", url, type="primary")
        st.markdown("URL")
        st.code(url, language=None)
    with c2:
        try:
            png = form_qr(url)
        except ValueError:
            st.caption("URL が長すぎて QR コードにできません。")
        else:
            st.image(png, width=200, caption="スマートフォンで読み取る")
            st.download_button("QR コードを保存", png, file_name="prep_form_qr.png", mime="image/png", key="prep_qr_dl")


MENU = {
    "はじめに": [("使い方と答案の書き方", tab_guide), ("志望大学別", tab_univ), ("大学の比べ方", compare.page), ("証明の答案例", proof.page), ("参考文献", tab_refs)],
    "1. 基礎数学・その他": [
        ("演習", _exercise("基礎数学(編入)")),
        ("動かせる図", _sims("trig", "solid", "balls")),
    ],
    "2. 微分積分": [
        ("1変数の微分積分", _exercise("1変数の微分積分")),
        ("級数", _exercise("級数")),
        ("偏微分・重積分", _exercise("偏微分・重積分")),
        ("微分方程式", _exercise("微分方程式")),
        ("動かせる図", _sims("integral", "rotyx", "recur", "taylor", "limit2", "extreme", "surf", "order", "jacob", "spring", "transient", "phase", "model", "solid", "cutsolid")),
    ],
    "3. 線形代数": [
        ("連立1次方程式と行列式", _exercise("連立1次方程式と行列式")),
        ("ベクトル空間と線形写像", _exercise("ベクトル空間と線形写像")),
        ("固有値と内積", _exercise("固有値と内積")),
        ("動かせる図", _sims("eigen", "conic", "quadric", "qform", "gram", "proj", "lsq")),
    ],
    "4. 確率・統計": [
        ("演習", _exercise("確率と統計")),
        ("動かせる図", _sims("markov", "binomial", "density")),
    ],
    "5. ベクトル解析": [
        ("演習", _exercise("ベクトル解析(編入)", see="① ベクトル解析")),
        ("動かせる図", _sims("vint", "solid")),
    ],
    "6. ラプラス変換": [
        ("演習", _exercise("ラプラス変換(編入)", see="② ラプラス変換")),
        ("動かせる図", _sims("transient", "spring")),
    ],
    "7. フーリエ解析": [
        ("演習", _exercise("フーリエ解析(編入)", see="③ フーリエ解析")),
        ("動かせる図", _sims("fourier")),
    ],
    "8. 複素関数": [("演習", _exercise("複素関数(編入)", see="④ 複素関数"))],
    "9. 大学編入模擬試験問題": [("模擬試験", tab_mock)],
    "10. 志望校アンケート": [("QR コードと URL", tab_form)],
}
