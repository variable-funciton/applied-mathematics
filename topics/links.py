"""関連アプリの一覧(4つのアプリに, まったく同じファイルを置く)

  Triangle_phase・sequence-lab        : utils/links.py
  calculus・applied-mathematics       : topics/links.py

アプリが増えたとき・URL が変わったときは, APPS を直して4つのアプリにコピーする.
"""

APPS = [
    dict(key="trig", icon="📈", name="三角関数の動くグラフ", course="1年 数学IB(後期)",
         url="https://trianglet-t-st-sim.streamlit.app/",
         text="三角比と三角関数の公式, グラフの変換, 加法定理と合成, 方程式と最大・最小, 物理と各学科への応用"),
    dict(key="seq", icon="🔢", name="数列のシミュレーション", course="1年 数学IB(後期)",
         url="https://sequence-lab.streamlit.app/",
         text="等差数列と等比数列, いろいろな和, 漸化式と数学的帰納法, ローン返済, 物理と各学科への応用"),
    dict(key="calc", icon="📐", name="微分積分ラボ", course="2年 数学IIA / 3年 数学IIIA・IIIB / 4年 数学IV",
         url="https://calculus-kosen.streamlit.app/",
         text="1変数と2変数の微分積分, 関数の展開, 微分方程式, 物理と各学科への応用"),
    dict(key="applied", icon="🧮", name="応用数学ラボ", course="4年 数学IV(応用数学)",
         url="https://applied-mathematics.streamlit.app/",
         text="ベクトル解析, ラプラス変換, フーリエ解析, 複素関数, 偏微分方程式, 編入試験対策"),
]

# 内容のつながり(題名, [(アプリの key, そこで学ぶこと)])
THREADS = [
    ("三角関数と波", [("trig", "グラフ, 加法定理, 合成"), ("calc", "三角関数の微分と積分"),
                ("applied", "フーリエ級数とフーリエ変換")]),
    ("数列と極限", [("seq", "等比数列の和, 漸化式"), ("calc", "数列の極限, べき級数とマクローリン展開"),
               ("applied", "$z$ 変換と離散フーリエ変換")]),
    ("変化を表す式", [("seq", "漸化式(1歩ずつの変化)"), ("calc", "微分方程式(連続的な変化)"),
                ("applied", "ラプラス変換と偏微分方程式")]),
    ("円と曲線", [("trig", "媒介変数表示, 球面座標"), ("calc", "曲線の長さ, 面積, 重積分"),
              ("applied", "線積分と面積分, 複素関数")]),
]


def render(current):
    """一覧を表示する. current: いま開いているアプリの key"""
    import streamlit as st

    st.markdown("数学の学習用アプリの一覧です. 前の学年の内容の復習や, 学んだことの先を見るために使ってください. リンクは新しいタブで開きます.")
    cols = st.columns(2)
    for i, a in enumerate(APPS):
        with cols[i % 2], st.container(border=True):
            st.subheader(f"{a['icon']} {a['name']}")
            st.caption(a["course"])
            st.markdown(a["text"])
            if a["key"] == current:
                st.markdown("いま開いているアプリ")
            else:
                st.link_button("アプリを開く", a["url"])
    st.caption("しばらく使われていないアプリは休止しています. 「Yes, get this app back up!」と表示されたら, そのボタンを押して1分ほど待ってください.")
    st.subheader("内容のつながり")
    name = {a["key"]: a for a in APPS}
    for title, steps in THREADS:
        st.markdown(f"**{title}**")
        st.markdown("\n".join(
            f"{i}. " + (name[k]["name"] if k == current else f"[{name[k]['name']}]({name[k]['url']})") + f": {what}"
            for i, (k, what) in enumerate(steps, 1)))
