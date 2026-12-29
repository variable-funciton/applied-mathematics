# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from . import hen_book, hen_book10, hen_book11, hen_book12, hen_book2, hen_book3, hen_book4, hen_book5, hen_book6, hen_book7, hen_book8, hen_book9, kk_book, lx_book, model_book, tr_calc, tr_linalg, tr_multi, tr_sol

# (分野, 型のリスト)
CHAPTERS = [
    ('基礎数学(編入)', hen_book6.BASIC + hen_book9.BASIC),
    ('1変数の微分積分', tr_sol.with_sol(tr_calc.CALC) + hen_book2.CALC + hen_book9.CALC),
    ('級数', tr_sol.with_sol(tr_calc.SER) + hen_book2.SER + hen_book7.SER),
    ('偏微分・重積分', tr_sol.with_sol(tr_multi.PDI) + kk_book.PREP_PD + hen_book.PD + hen_book2.PD + hen_book3.PD + hen_book7.PD + hen_book11.PD),
    ('微分方程式', tr_sol.with_sol(tr_multi.ODE + model_book.PREP) + hen_book.ODE + hen_book7.ODE + hen_book12.ODE),
    ('連立1次方程式と行列式', hen_book.LA + hen_book11.LA + hen_book12.LA),
    ('ベクトル空間と線形写像', tr_sol.with_sol(tr_linalg.VS) + hen_book3.VS + lx_book.PREP_VS + hen_book8.VS),
    ('固有値と内積', tr_sol.with_sol(tr_linalg.EI) + kk_book.PREP_EI + lx_book.PREP_EI + hen_book.EI + hen_book2.EI + hen_book3.EI + hen_book8.EI + hen_book9.EI + hen_book10.EI + hen_book11.EI),
    ('確率と統計', hen_book2.PS + hen_book6.PS + hen_book8.PS + hen_book12.PS),
    ('ベクトル解析(編入)', hen_book4.VA + hen_book9.VA),
    ('ラプラス変換(編入)', hen_book4.LT),
    ('フーリエ解析(編入)', hen_book5.FO),
    ('複素関数(編入)', hen_book5.CX + hen_book10.CX),
]
TYPES = {t.key: t for _, r in CHAPTERS for t in r}

# 大学ごとの (出題の傾向, ここにある型)
SETS = {
    '長岡技術科学大学': ('重積分・微分方程式・線形代数・確率から出る。小問の誘導にそって解く問題が多い。', ['tr_sys_ode', 'hn_sysnh', 'hn_diag3', 'tr_nilp', 'hn_markov3', 'bk_maxprob', 'bk_turn', 'cu_dint', 'cu_ext3', 'cu_balls']),
    '豊橋技術科学大学': ('微分積分の基本・行列・確率から広く出る。確率(玉・カード)が毎年のように出る。', ['hn_markov3', 'bk_maxprob', 'bk_turn', 'cu_ext3', 'cu_quad', 'cu_rot', 'cu_balls', 'cu_curve']),
    '茨城大学': ('偏微分・重積分と,部分空間・線形写像が中心。工学部(一般選抜)の範囲には,微分方程式(ラプラス変換を含む)と複素解析も入る。', ['tr_maxmin_disk', 'hn_cont2', 'hn_chg', 'tr_eigspace', 'hn_symdiag3', 'tr_kernel', 'tr_image', 'lx_sumint', 'lk_conv', 'ck_semi', 'cu_ext3']),
    '筑波大学': ('範囲が広い。偏微分・重積分・固有値・線形空間に,確率分布と検定・推定も出る。応用理工学類・工学システム学類の範囲には,微分方程式と複素関数も入る。', ['tr_lim_mac', 'tr_taylor2', 'hn_cont2', 'tr_cyl_sph', 'hn_case', 'hn_symdiag3', 'tr_conic', 'tr_subspace', 'tr_repmat_poly', 'ck_semi', 'hn_joint', 'hn_twoprop', 'cu_lag', 'cu_err', 'cu_rec3', 'cu_contour', 'cu_chpow']),
    '新潟大学': ('極限・微分・積分の計算と,連立1次方程式・固有値が中心。令和9年度の範囲は微分積分と線形代数。', ['hn_case', 'hn_symdiag3', 'cu_dint', 'cu_diag4', 'cu_rot']),
    '東京農工大学': ('ほぼ毎年,2変数関数の極値・重積分・2階の微分方程式(初期条件つき)・3次の行列の4分野から出る。', ['hn_sysnh', 'hn_diag3', 'tr_diag_cond', 'hn_degen', 'cu_ext3', 'cu_quad', 'cu_dint', 'cu_ivp', 'cu_param', 'cu_rtheta']),
    '電気通信大学': ('毎年ほぼ同じ構成で,固有値と対角化・線形写像の核と像・2変数関数の微分・重積分が1題ずつ出る。微分方程式は1年おき。令和9年度の要項では関数論(留数など)が範囲から外れたので入れていない。受験する年度の要項で範囲を確かめる。', ['hn_diag3', 'hn_case', 'hn_powproj', 'tr_kernel', 'tr_image', 'hn_inimage', 'tr_repmat', 'hn_restrict', 'tr_taylor2', 'hn_implicit2', 'tr_cyl_sph', 'cu_quad', 'cu_ivp', 'cu_rtheta']),
    '東京大学': ('工学部。2020年度から,微分方程式・確率・複素関数・線形代数が1題ずつの4題(120分)。重積分や偏微分だけの大問は,2016年度以降出ていない。はじめの小問は基本の計算で,後半に,文字のまま解く問題・一般の n で示す問題・図示する問題が入る。0 から 2π までの三角関数の積分と,1/z や z² による像は,複素関数の章の演習でも練習する。要項に数学の範囲は書かれていないので,新しい要項も確かめる。', ['hn_ode3', 'cu_ivp', 'tr_euler', 'tr_sys_ode', 'hn_solcurve', 'hn_markov3', 'bk_turn', 'bk_maxprob', 'hn_joint', 'ck_harm', 'ck_semi', 'cu_cval', 'cu_contour', 'hn_diag3', 'cu_param', 'cu_rec3', 'cu_chpow', 'tr_matexp', 'hn_detn', 'lx_quadric']),
    '東京科学大学': ('理工学系(旧 東京工業大学)。2017年度から,偏微分1題・重積分1題・線形代数2題の4題(120分)。確率・複素関数・微分方程式は,2016年度以降出ていない。誘導の小問が少ないので,自分で方針を立てる練習をする。2022年度から,線形代数で,一般の n で示す問題や,正しいかどうかを判定して証明か反例を書く問題が増えた。証明は,教科書の定理の証明と過去問でも練習する。受験する年度の要項で範囲を確かめる。', ['cu_ext3', 'hn_degen', 'hn_implicit2', 'cu_lag', 'cu_sqmax', 'hn_cont2', 'tr_lim2', 'cu_rtheta', 'cu_quad', 'hn_chg', 'cu_dint', 'tr_volume', 'tr_cyl_sph', 'hn_case', 'cu_sys4', 'hn_detn', 'hn_diag3', 'cu_diag4', 'hn_symdiag3', 'tr_diag_cond', 'cu_param', 'cu_chpow', 'tr_nilp', 'tr_eig_n', 'cu_qproof']),
    '京都大学': ('工学部(2年次への編入)。微分積分・線形代数・微分方程式・確率の4分野が中心(120分)。微分方程式は1階が中心で,小問でいろいろな種類を解く。全微分方程式(完全微分形・積分因子)がよく出るが,授業ではくわしく扱わないので,説明つきの問題で練習する。4次の行列と,条件つき確率もよく出る。複素関数と2変数関数の極値は,手もとの資料では最近の年度に出ていない。標準の計算を速く正確に解く練習をする。', ['cu_shift', 'cu_ifac', 'tr_subst', 'hn_solcurve', 'tr_int_trig', 'tr_int_irr', 'tr_int_recur', 'tr_improper_conv', 'cu_curve', 'cu_dint', 'cu_inv4', 'hn_case', 'hn_diag3', 'cu_diag4', 'cu_param', 'tr_nilp', 'cu_chpow', 'tr_repmat', 'cu_mincond', 'cu_expect', 'hn_markov3', 'bk_turn', 'bk_maxprob']),
}
