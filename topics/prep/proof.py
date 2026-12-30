"""編入試験対策室:証明の答案例(短い証明を1題ずつ。内容は gen/proofs.py)"""
import streamlit as st

from topics.ex_core import md, punct

from .gen.proofs import HOW, PROOFS, sheet

BY = {p.key: p for p in PROOFS}


def _part(xs, dot):
    if dot:
        st.markdown("\n".join(f"- {punct(x)}" for x in xs))
    else:
        for x in xs:
            st.markdown(md(x))


def page():
    st.markdown(f"「示せ」という問題の, 答案の書き方の例です。短い証明を {len(PROOFS)} 題のせています。"
                "東京科学大学・大阪大学(基礎工学部)・九州大学(芸術工学部)などでは, 計算のほかに短い証明も出ます。"
                "どれも教科書にある定理や標準の内容で, 大学の過去問ではありません。")
    with st.expander("証明を書くときに気をつけること"):
        for head, xs in HOW:
            st.markdown(f"**{head}**")
            _part(xs, True)
    unit = st.radio("分野", list(dict.fromkeys(p.unit for p in PROOFS)), horizontal=True, key="pf_unit")
    k = st.selectbox("証明", [p.key for p in PROOFS if p.unit == unit], format_func=lambda k: BY[k].name, key=f"pf_{unit}")
    part = {h: (xs, dot) for h, xs, dot in sheet(BY[k])}
    with st.container(border=True):
        _part(*part["問題"])
    st.caption("まず自分で書いてみましょう。手が止まったら「方針」だけを見て, もう一度考えてください。")
    if st.toggle("方針を表示", key=f"pf_{k}_plan"):
        _part(*part["方針"])
    if st.toggle("答案例を表示", key=f"pf_{k}_ans"):
        with st.container(border=True):
            _part(*part["答案例"])
        st.markdown("**これが抜けると減点されやすい**")
        _part(*part["これが抜けると減点されやすい"])
    st.markdown("**似た問題**")
    with st.container(border=True):
        _part(*part["似た問題"])
    if st.toggle("似た問題の考え方を表示", key=f"pf_{k}_more"):
        _part(*part["似た問題の考え方"])
