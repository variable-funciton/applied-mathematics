"""編入試験対策室:模擬試験(時間をはかって1回分を解き, 自分で採点する)

- 問題は, 演習の型(gen/registry.py)から決まった形で選ぶ。過去問ではない。同じ番号なら同じ試験になる
- 型は番号の順に1つずつずらして選ぶので, 続けて解いても, しばらくは同じ型の組み合わせにならない
"""
import time

import streamlit as st

from common import is_phone

from .gen.registry import TYPES

# 大問の候補:(見出し, [型の番号])。となりどうしは, なるべく違う内容にならべる
LIM = ("極限・微分", ["tr_lim_mac", "tr_leibniz", "tr_lim_exp", "tr_taylor2"])
INT = ("積分", ["tr_int_recur", "tr_int_trig", "tr_beta", "tr_int_irr", "tr_improper_conv"])
SUM = ("級数", ["tr_power_sum", "tr_radius", "cu_err", "tr_series_sum"])
BAS = ("基礎数学・1変数の微分積分", ["bk_roots", "bk_powrem", "bk_trig", "bk_induct", "cu_space", "bk_conic", "cu_curve", "hn_seqconv", "bk_locus", "bk_cplx", "hn_rotyx", "cu_sph2", "cu_calc", "cu_absfn", "cu_arc"])
MUL = ("偏微分・重積分", ["cu_ext3", "hn_chg", "cu_dint", "tr_maxmin_disk", "tr_cyl_sph", "cu_lag", "cu_quad", "hn_cont2", "tr_volume", "hn_degen", "tr_triple", "hn_implicit2", "cu_rtheta", "cu_sqmax", "cu_ordint", "cu_trigext", "cu_improp"])
ALG = ("線形代数", ["hn_diag3", "hn_case", "cu_param", "hn_restrict", "cu_diag4", "lx_sumint", "hn_symdiag3", "cu_rot", "hn_powproj", "hn_inimage", "hn_fromeig", "tr_change_basis", "tr_diag_cond", "hn_detn", "cu_chpow", "cu_sys4", "cu_inv4", "cu_dep", "cu_qform3", "cu_detgeo", "cu_linimg"])
ODE = ("微分方程式・確率", ["cu_ivp", "cu_balls", "hn_sysnh", "bk_turn", "hn_solcurve", "hn_markov3", "tr_euler", "bk_maxprob", "tr_sys_ode", "hn_joint", "hn_ode3", "cu_mincond", "cu_shift", "cu_expect", "cu_ode", "cu_bayes", "cu_stat", "cu_ode2x", "cu_comb", "cu_curveode", "cu_walk", "cu_count"])
APP = ("応用数学", ["vk_gauss", "lk_step", "ck_semi", "fk_series", "vk_cons", "lk_conv", "cu_rvec", "ck_laurent", "fk_trans", "vk_stokes", "lk_def", "ck_harm", "vk_hole", "fk_best", "cu_contour", "cu_fcoef", "cu_vint", "cu_mobius", "cu_cpath", "cu_tri", "cu_lapsys"])

# 試験の形:名前 → (時間(分), [(見出し, 配点, [小問の候補])])
FORMS = {
    "標準(90分・大問4題)": (90, [("小問集合", 30, [LIM, INT, SUM]), (MUL[0], 25, [MUL]), (ALG[0], 25, [ALG]), (ODE[0], 20, [ODE])]),
    "基礎数学から(90分・大問4題)": (90, [(BAS[0], 25, [BAS]), ("小問集合", 20, [INT, LIM]), (ALG[0], 30, [ALG]), (ODE[0], 25, [ODE])]),
    "応用数学をふくむ(120分・大問5題)": (120, [("小問集合", 20, [LIM, INT]), (MUL[0], 20, [MUL]), (ALG[0], 20, [ALG]), (ODE[0], 20, [ODE]), (APP[0], 20, [APP])]),
}


def paper(form, no):
    """試験の中身:(時間, [(見出し, 配点, [(型, 問題番号)])])"""
    minutes, big = FORMS[form]
    out = []
    for i, (head, pt, parts) in enumerate(big):
        out.append((head, pt, [(ks[(no - 1 + 2 * i + 3 * j) % len(ks)], 5000 + no) for j, (_, ks) in enumerate(parts)]))
    return minutes, out


def timer_html(end, minutes):
    """残り時間の表示。終わる時刻を持っているので, 画面が描きなおされても進み方は変わらない"""
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>
body{{margin:0;font-family:sans-serif;color:#1f2937}}#b{{border:1px solid #cbd5e1;border-radius:8px;padding:8px 14px;background:#fff;display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}}
#t{{font-size:28px;font-weight:700;font-variant-numeric:tabular-nums}}.w #t{{color:#b45309}}.e #t{{color:#b91c1c}}</style></head><body><div id="b"><span>残り時間</span><span id="t"></span><span id="m"></span></div>
<script>
const end={int(end * 1000)},b=document.getElementById("b"),t=document.getElementById("t"),m=document.getElementById("m");
function f(){{const s=Math.max(0,Math.ceil((end-Date.now())/1000)),p=n=>String(n).padStart(2,"0");
t.textContent=Math.floor(s/60)+":"+p(s%60);b.className=s===0?"e":s<=600?"w":"";
m.textContent=s===0?"時間です。筆記用具を置いて, 採点に進みましょう。":s<=600?"残り10分をきりました。答案を点検しましょう。":"{minutes}分の試験です。";
if(s>0)setTimeout(f,250)}}f();
</script></body></html>"""


def _start(k, minutes):
    st.session_state[k] = time.time() + minutes * 60


def page(make, solution, embed, md, another, figure):
    """make, solution, embed, another, figure は room.py の部品"""
    st.markdown("本番と同じように, 時間をはかって1回分を解くページです。問題はこのアプリで練習用に作ったもので, **大学の過去問ではありません**。\n\n"
                "1. 試験の形と番号を選ぶ。\n2. 紙と筆記用具を用意し, 「時間をはかる」を押して解く。参考書・電卓は使わない。\n3. 時間になったら「採点に進む」をオンにして, 解答と見くらべ, 自分で点をつける。")
    form = st.radio("試験の形", list(FORMS), key="pm_form")
    st.session_state.setdefault("pm_no", 1)
    c1, c2 = st.columns([1, 2], vertical_alignment="bottom")
    no = int(c1.number_input("試験の番号", 1, 999, step=1, key="pm_no", help="同じ番号なら同じ試験になります。友だちと番号をそろえて解けます。"))
    c2.button("別の番号にする", on_click=another, args=("pm_no", 999), key="pm_new")
    minutes, big = paper(form, no)
    uid = f"pm_{list(FORMS).index(form)}_{no}"
    c1, c2 = st.columns([1, 2], vertical_alignment="center")
    c1.button("時間をはかる" if f"{uid}_end" not in st.session_state else "はじめから時間をはかる", type="primary", on_click=_start, args=(f"{uid}_end", minutes), key=f"{uid}_go")
    if f"{uid}_end" in st.session_state:
        with c2:
            embed(timer_html(st.session_state[f"{uid}_end"], minutes), 130 if is_phone() else 80)
    st.divider()
    mark = st.toggle("採点に進む(解答・解説が出ます)", key=f"{uid}_mark")
    total = 0
    for i, (head, pt, qs) in enumerate(big, 1):
        st.subheader(f"第{i}問 {head}({pt}点)")
        for j, (key, n) in enumerate(qs, 1):
            p = make(key, n)
            with st.container(border=True):
                if len(qs) > 1:
                    st.markdown(f"**問{j}**({pt // len(qs)}点)")
                st.markdown(md(p.statement))
                figure(p.figure, f"{uid}_{i}_{j}_pfig")
            if mark:
                solution(key, p, f"{uid}_{i}_{j}")
        if mark:
            total += st.slider(f"第{i}問の自己採点", 0, pt, 0, key=f"{uid}_pt{i}", help="途中の式と理由が書けていれば, 答えが違っていても部分点をつけてよい。")
    if mark:
        st.subheader("結果")
        st.metric("合計(自己採点)", f"{total} / {sum(b[1] for b in big)} 点")
        st.markdown("点の低かった大問は, 左のメニューの同じ分野で, 別の数値の問題をもう一度解いておきましょう。配点と採点の基準は, 練習のための目安です。")
        names = [(h, [TYPES[k].name for k, _ in q]) for h, _, q in big]
        st.markdown("**この回の型**\n" + "\n".join(f"- {h}:" + " / ".join(x) for h, x in names))
