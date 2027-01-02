# pandas は図(Plotly)と表(Streamlit)が裏で使う。読み込みの途中で図を描くと
# 「partially initialized module 'pandas'」のエラーになるので, 最初に読み終えておく。
import pandas  # noqa: F401
import streamlit as st

st.set_page_config(page_title="応用数学ラボ", page_icon="∮", layout="wide")

# スマートフォン(幅 640px 以下)だけに効く表示の調整。PC の表示は変えない。
st.html("""<style>
@media (max-width: 640px) {
  /* 表は表の中だけ横に動かす(ページ全体が横に動くのを防ぐ) */
  [data-testid="stMarkdownContainer"] table { display: block; max-width: 100%; overflow-x: auto; }
  /* 独立した行の数式は = や + の位置で折り返す。折り返せない分は, 数式の中だけ横に動かせる */
  .katex-display > .katex { white-space: normal; font-size: 1.05em; }
  .katex-display > .katex > .katex-html > .base { margin-top: .18em; margin-bottom: .18em; }
  /* 見出しの大きさと, 上の余白 */
  [data-testid="stMain"] h1 { font-size: 1.75rem; padding: .4rem 0; }
  [data-testid="stMain"] h2 { font-size: 1.45rem; }
  [data-testid="stMain"] h3 { font-size: 1.2rem; }
  [data-testid="stMainBlockContainer"] { padding-top: 3.5rem; }
  /* key が row3_ で始まる container の中の列は, 縦に積まずに横に並べる(成分のスライダー用) */
  [class*="st-key-row3_"] [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .8rem; }
  [class*="st-key-row3_"] [data-testid="stColumn"] { min-width: 0; flex: 1 1 0; }
}
</style>""")

from common import is_phone  # noqa: E402
from topics import ex_ch1, ex_ch2, ex_ch3, ex_laplace, ex_special, gamma_adv, lap_sim, pde_sim, special, wind  # noqa: E402
from topics import lap_control, ex_control, ztrans, ex_ztrans, ex_complex, lap_inverse, ex_bromwich, hyperbolic  # noqa: E402
from topics import ex_fourier, ex_gradient, fourier3, fourier_adv, fourier_apps, fourier_kernels, references, wavelet, ex_wavelet, wavelet_image, ex_wavelet_image, radon, dft, ex_dft, hilbert, ex_hilbert, multiplier, ex_multiplier, lp_spaces, ex_lp, pde_sep, ex_pde_sep, laplace_ode, ex_lode, partial_fraction, ex_pfrac, pde_intro, pde_apps, pde_adv, ex_pde_adv, newton_potential, ex_newton, finance, ex_finance, distribution, ex_distribution, l2_distribution, orth_intro, orth_poly, orth_walsh, orth_summary, orth_transplant, ex_orth, ex_rodrigues, gradient_descent, rodrigues, vec_apps  # noqa: E402
from topics import (complex2 as c2, complex_fn as cf, fourier, fourier2 as f2, laplace,  # noqa: E402
                    laplace2 as l2, other, pde, pde2 as p2, vec_functions as vf, vec_integrals as vi, vector)
from topics import links  # noqa: E402
from topics.prep import room as prep_room  # noqa: E402

# 分野 → 章 → [(節の名前, 描画する関数)] (教科書の目次の順)
CURRICULUM = {
    "① ベクトル解析": {
        "第1章 ベクトル関数": [
            ("1. 内積・外積", vf.tab_products),
            ("2. ベクトル関数", vf.tab_vector_function),
            ("3. 曲線", vf.tab_curve),
            ("4. 曲面(曲面積・接平面)", vf.tab_surface),
            ("演習(第1章)", ex_ch1.tab),
        ],
        "第2章 スカラー場とベクトル場": [
            ("1. スカラー場とベクトル場", vector.tab_fields),
            ("1+. 例:天気予報の風", wind.tab_wind),
            ("2. ナブラと勾配", vector.tab_gradient),
            ("3. 発散と回転", vector.tab_div_rot),
            ("演習(第2章)", ex_ch2.tab),
        ],
        "第3章 線積分・面積分": [
            ("1. スカラー場の線積分", vi.tab_scalar_line),
            ("2. ベクトル場の線積分", vi.tab_vector_line),
            ("3. グリーンの定理", vector.tab_green),
            ("4. 面積分", vi.tab_surface_integral),
            ("5. ガウスの発散定理", vi.tab_gauss),
            ("6. ストークスの定理", vi.tab_stokes),
            ("7. 勾配の意味", vi.tab_gradient_meaning),
            ("演習(第3章)", ex_ch3.tab),
        ],
        "応用 学科別の応用例": [
            ("機械への応用", vec_apps.tab_mech),
            ("電気への応用", vec_apps.tab_elec),
            ("化学への応用", vec_apps.tab_chem),
            ("都市への応用", vec_apps.tab_city),
        ],
        "発展": [
            ("ロドリゲスの回転公式", rodrigues.tab_rodrigues),
            ("演習(ロドリゲスの回転公式)", ex_rodrigues.tab),
            ("楕円の内部での光の反射", vi.tab_ellipse),
            ("演習(楕円の内部での光の反射)", vi.tab_ellipse_exercise),
            ("勾配降下法", gradient_descent.tab_gradient_descent),
            ("演習(勾配降下法)", ex_gradient.tab),
        ],
    },
    "② ラプラス変換": {
        "第1章 ラプラス変換の定義と性質": [
            ("1. ラプラス変換の定義", laplace.tab_definition),
            ("1+. 双曲線関数(準備)", hyperbolic.tab_hyperbolic),
            ("2. 相似性と移動法則", l2.tab_shift),
            ("3. 微分法則と積分法則", l2.tab_diff_int),
            ("4. 逆ラプラス変換", laplace.tab_inverse),
            ("4+. 部分分数分解(ヘヴィサイドの方法)", partial_fraction.tab_partial_fraction),
            ("演習(部分分数分解)", ex_pfrac.tab),
            ("演習(第1章)", ex_laplace.tab1),
        ],
        "第2章 ラプラス変換の応用": [
            ("0. 線形微分方程式の解(準備)", laplace_ode.tab_linear_ode),
            ("演習(線形微分方程式)", ex_lode.tab),
            ("1. 微分方程式への応用", laplace.tab_ode),
            ("1+. ばね・ダンパーの振動(アニメーション)", lap_sim.tab_spring),
            ("2. 合成積", l2.tab_convolution),
            ("3. 線形システムの伝達関数とデルタ関数", l2.tab_transfer),
            ("3+. ブロック線図と過渡応答・定常値", lap_control.tab_response),
            ("3+. 周波数応答と安定判別", lap_control.tab_freq_stability),
            ("演習(制御への応用)", ex_control.tab),
            ("4. ラプラス変換と演算子法", l2.tab_operator),
            ("演習(第2章)", ex_laplace.tab2),
        ],
        "発展 逆変換と複素積分": [
            ("発展1. ブロムウィッチ積分と留数による逆変換", lap_inverse.tab_bromwich),
            ("発展2. 分岐点・無限個の極がある場合", lap_inverse.tab_branch),
            ("演習(逆変換と複素積分)", ex_bromwich.tab),
        ],
    },
    "③ フーリエ解析": {
        "第1章 フーリエ級数": [
            ("1. 一般周期のフーリエ級数", fourier.tab_series),
            ("2. 複素フーリエ級数", f2.tab_complex_series),
            ("3. 収束定理とパーセバルの等式", f2.tab_convergence_parseval),
            ("4. フーリエ級数の合成積とその性質", fourier3.tab_series_convolution),
            ("5. 良い核と近似単位元", fourier_kernels.tab_good_kernels),
            ("6. チェザロ平均と総和法", fourier_kernels.tab_cesaro),
            ("7. ポアソン核とアーベル総和法", fourier_kernels.tab_poisson_abel),
            ("演習(第1章)", ex_fourier.tab),
        ],
        "第2章 フーリエ変換": [
            ("1. フーリエ変換と積分定理", f2.tab_integral_theorem),
            ("1+. 合成積とその性質", fourier3.tab_ft_convolution),
            ("2. フーリエ変換の性質と公式", f2.tab_properties),
            ("2+. 代表的な変換対と不確定性", fourier.tab_transform),
            ("3. スペクトル", f2.tab_spectrum),
        ],
        "第3章 離散フーリエ変換": [
            ("1. 離散フーリエ変換の定義と性質", dft.tab_definition),
            ("2. 離散フーリエ変換と複素フーリエ級数", f2.tab_dft_series),
            ("3. 高速フーリエ変換(FFT)のしくみ", dft.tab_fft),
            ("4. FFT とフィルタ", fourier.tab_dft),
            ("5. シャノンの標本化定理", dft.tab_sampling),
            ("5+. z 変換とディジタルフィルタ", ztrans.tab_ztrans),
            ("演習(第3章)", ex_dft.tab),
            ("演習(z 変換)", ex_ztrans.tab),
        ],
        "応用 学科別の応用例": [
            ("機械への応用", fourier_apps.tab_mech),
            ("電気電子への応用", fourier_apps.tab_elec),
            ("都市への応用", fourier_apps.tab_city),
            ("化学への応用", fourier_apps.tab_chem),
            ("ウェーブレットの応用(4学科)", wavelet.tab_wavelet_apps),
        ],
        "発展": [
            ("1. ギブス現象", fourier_adv.tab_gibbs),
            ("2. ピンスキー現象", fourier_adv.tab_pinsky),
            ("3. 倉坪現象(高次元のフーリエ級数と格子点)", fourier_adv.tab_kuratsubo),
            ("4. ハール・ウェーブレットと多重解像度", wavelet.tab_haar),
            ("演習(ウェーブレット)", ex_wavelet.tab),
            ("5. ウェーブレットによる画像の類似度判定", wavelet_image.tab_wavelet_image),
            ("演習(画像の類似度判定)", ex_wavelet_image.tab),
            ("6. ラドン変換(R² と R³)", radon.tab_radon),
            ("7. 関数空間 L² と Lᵖ", lp_spaces.tab_lp),
            ("演習(L² と Lᵖ)", ex_lp.tab),
            ("8. ヒルベルト変換", hilbert.tab_hilbert),
            ("演習(ヒルベルト変換)", ex_hilbert.tab),
            ("9. フーリエマルチプライヤー", multiplier.tab_multiplier),
            ("演習(フーリエマルチプライヤー)", ex_multiplier.tab),
        ],
    },
    "④ 複素関数": {
        "第1章 正則関数": [
            ("1. 複素数と極形式", c2.tab_polar),
            ("2. 絶対値と偏角", c2.tab_abs_arg),
            ("3. 複素関数(写像)", cf.tab_mapping),
            ("3+. 定義域の色付け", cf.tab_domain_coloring),
            ("4. 正則関数", c2.tab_holomorphic),
            ("5. コーシー・リーマンの関係式", c2.tab_cauchy_riemann),
            ("6. 逆関数", c2.tab_inverse_fn),
            ("演習(第1章)", ex_complex.tab1),
        ],
        "第2章 積分": [
            ("1. 複素積分", c2.tab_complex_integral),
            ("2. コーシーの積分定理", c2.tab_cauchy_theorem),
            ("3. コーシーの積分表示", c2.tab_cauchy_formula),
            ("4. 関数の展開", c2.tab_expansion),
            ("5. 留数と留数定理", cf.tab_residue),
            ("5+. 実積分への応用", cf.tab_real_integral),
            ("5++. 実積分への応用(長方形の積分路)", cf.tab_rect_integral),
            ("演習(第2章)", ex_complex.tab2),
        ],
    },
    "⑤ 偏微分方程式": {
        "偏微分方程式の導入": [
            ("導入1. 波動方程式・熱方程式の導出と歴史", pde_intro.tab_wave_heat_intro),
            ("導入2. ラプラス方程式の導入と歴史", pde_intro.tab_laplace_intro),
        ],
        "偏微分方程式の解法": [
            ("0. 変数分離法", pde_sep.tab_separation),
            ("演習(変数分離法)", ex_pde_sep.tab),
        ],
        "1次元波動方程式・1次元熱伝導方程式": [
            ("1. フーリエ級数と熱伝導方程式", pde.tab_heat),
            ("1. フーリエ級数と波動方程式", pde.tab_wave),
            ("1+. 差分法と安定性", pde.tab_ftcs),
            ("1+. 時間発展シミュレーション(熱・波動)", pde_sim.tab_sim),
            ("2. フーリエ変換と偏微分方程式", p2.tab_fourier_pde),
            ("発展. ラプラス方程式", pde.tab_laplace),
        ],
        "偏微分方程式の発展": [
            ("発展1. 流体力学とオイラー方程式", pde_adv.tab_euler),
            ("発展2. ナヴィエ・ストークス方程式", pde_adv.tab_navier_stokes),
            ("発展3. 量子力学とシュレディンガー方程式", pde_adv.tab_schrodinger),
            ("発展4. 半導体とドリフト拡散方程式", pde_adv.tab_drift_diffusion),
            ("演習(発展)", ex_pde_adv.tab),
            ("発展5. ニュートンポテンシャルとポアソン方程式", newton_potential.tab_newton_potential),
            ("演習(ニュートンポテンシャル)", ex_newton.tab),
            ("発展6. 金融とブラック・ショールズ方程式", finance.tab_black_scholes),
            ("演習(ブラック・ショールズ)", ex_finance.tab),
        ],
        "偏微分方程式の応用": [
            ("機械への応用", pde_apps.tab_mech),
            ("電気電子への応用", pde_apps.tab_elec),
            ("化学への応用", pde_apps.tab_chem),
            ("都市への応用", pde_apps.tab_city),
        ],
    },
    "⑥ その他": {
        "その他": [
            ("シュワルツの超関数の理論(デルタ関数)", distribution.tab_distribution),
            ("演習(超関数・デルタ関数)", ex_distribution.tab),
            ("関数の内積と L² 空間(超関数との対比)", l2_distribution.tab_l2_distribution),
            ("フーリエ変換とフーリエ級数の関係", other.tab_series_vs_transform),
        ],
    },
    "⑦ 特殊関数": {
        "ガンマ関数・ベータ関数": [
            ("1. ガンマ関数", special.tab_gamma),
            ("2. ベータ関数", special.tab_beta),
            ("3. ガンマ関数とベータ関数の関係", special.tab_relation),
            ("4. ガンマ関数の相補公式", special.tab_reflection),
            ("演習", ex_special.tab),
        ],
        "ガンマ関数の発展": [
            ("発展1. sin の無限積とバーゼル問題", gamma_adv.tab_sin_product),
            ("発展2. 分数階積分とアーベル積分方程式", gamma_adv.tab_abel),
        ],
        "直交関数系": [
            ("1. 微分方程式の級数解法", orth_intro.tab_series),
            ("2. 重みつき内積とグラム・シュミットの直交化", orth_intro.tab_gram_schmidt),
            ("3. ルジャンドル多項式", orth_poly.tab_legendre),
            ("4. チェビシェフ多項式", orth_poly.tab_chebyshev),
            ("5. エルミート多項式", orth_poly.tab_hermite),
            ("6. ラゲール多項式", orth_poly.tab_laguerre),
            ("7. ウォルシュ関数系", orth_walsh.tab_walsh),
            ("8. 直交関数系の使い分け(まとめ)", orth_summary.tab_orth_summary),
            ("9. 直交関数系どうしの移植", orth_transplant.tab_transplant),
            ("演習", ex_orth.tab),
        ],
    },
    "📚 参考文献": {
        "分野ごとの参考文献": references.SECTIONS,
    },
    "🎓 編入試験対策室": prep_room.MENU,
    "🔗 関連アプリ": {
        "学習用アプリの一覧": [("三角関数・数列・微分積分・応用数学", lambda: links.render("applied"))],
    },
}

def survey():
    """アンケートの URL(Streamlit の Secrets に survey_url を書いたときだけ表示する)"""
    try:
        url = str(st.secrets.get("survey_url", "")).strip()
        title = str(st.secrets.get("survey_title", "") or "アプリについてのアンケート")
    except Exception:
        return None, None
    return (url, title) if url.startswith("https://") else (None, None)


@st.cache_data(show_spinner=False, max_entries=4)
def survey_qr(url):
    from qr import qr_png
    return qr_png(url, scale=8, border=3)


def survey_box(url, title):
    with st.container(border=True):
        c1, c2 = st.columns([2.2, 1])
        with c1:
            st.subheader(f"📝 {title}")
            st.markdown("アプリをよりよくするためのアンケートです。回答は任意・匿名で、成績には関係しません。")
            st.link_button("アンケートに回答する(Microsoft Forms)", url, type="primary")
            st.caption("学校の Microsoft アカウントでサインインして回答します。")
        with c2:
            try:
                png = survey_qr(url)
            except ValueError:
                st.caption("URL が長すぎて QR コードにできません。")
            else:
                st.image(png, width=170, caption="スマートフォンで読み取る")
                st.download_button("QR コードを保存", png, file_name="survey_qr.png", mime="image/png",
                                   key="survey_qr_dl")


def forget_exercise_state(page):
    """別のページに移ったら, 演習の「類題の番号・開いたヒント・作った PDF」を消す。
    Streamlit はウィジェットの値を自動で消すが, これらは残るので, 戻ったときに
    「セット番号は 1 なのに類題 3 が出る」のような食い違いが起きるのを防ぐ。"""
    if st.session_state.get("nav_page") != page:
        st.session_state["nav_page"] = page
        for k in [k for k in st.session_state if isinstance(k, str) and k.startswith("ex_")]:
            del st.session_state[k]


SURVEY_URL, SURVEY_TITLE = survey()

with st.sidebar:
    st.title("応用数学ラボ")
    field = st.radio("分野", ["ホーム"] + list(CURRICULUM), key="nav_field")
    if field != "ホーム":
        chapters = list(CURRICULUM[field])
        chapter = st.radio("章", chapters, key=f"nav_ch_{field}") if len(chapters) > 1 else chapters[0]
    st.divider()
    st.caption("スライダーを動かして、式とグラフの変化を観察しよう。各節の最後に練習問題があります。"
               "「+」のついた節は教科書の節を補う発展的な内容です。")
    if is_phone():
        st.caption("画面に入りきらない数式や表は, 指で横に動かすと続きが見えます。図の拡大は, 図の右上のボタンで行います。")
    if SURVEY_URL:
        st.link_button("📝 アンケートに回答する", SURVEY_URL)

if field == "ホーム":
    st.title("応用数学ラボ")
    st.caption("ベクトル解析・ラプラス変換・フーリエ解析・複素関数・偏微分方程式を、動かして学ぶ")
    st.info("左のメニューで分野と章を選び、上に並ぶ節を選んでください。"
            "スマートフォンでは左上の「>」でメニューが開きます。")
    if SURVEY_URL:
        survey_box(SURVEY_URL, SURVEY_TITLE)
    cols = st.columns(3)
    for i, (fname, chs) in enumerate(CURRICULUM.items()):
        with cols[i % 3]:
            st.subheader(fname)
            for ch, secs in chs.items():
                st.markdown(f"**{ch}**")
                st.markdown("\n".join(f"- {s}" for s, _ in secs))
    st.subheader("分野のつながり")
    st.markdown(
        """
- **フーリエ級数・変換 → 偏微分方程式**:熱・波動方程式は、初期条件をフーリエ級数(有限区間)やフーリエ変換(無限区間)で分解して解く。
- **ラプラス変換 ↔ 複素関数**:逆変換の部分分数は留数の計算そのもの。極の位置が解の振る舞いを決める。
- **ベクトル解析 ↔ 複素関数**:コーシーの積分定理は、グリーンの定理とコーシー・リーマンの関係式から導ける。
- **デルタ関数**:ラプラス変換(インパルス応答)、フーリエ変換(白色スペクトル)、熱方程式(熱核)に共通して現れる。
"""
    )
else:
    sections = CURRICULUM[field][chapter]
    st.title(field)
    st.caption(chapter)
    labels = [s for s, _ in sections]
    sec = st.radio("節", labels, horizontal=True, key=f"nav_sec_{field}_{chapter}", label_visibility="collapsed")
    forget_exercise_state((field, chapter, sec))
    st.header(sec)
    dict(sections)[sec]()
