# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
from . import hen_book, hen_book10, hen_book11, hen_book12, hen_book13, hen_book14, hen_book15, hen_book2, hen_book3, hen_book4, hen_book5, hen_book6, hen_book7, hen_book8, hen_book9, kk_book, lx_book, model_book, tr_calc, tr_linalg, tr_multi, tr_sol

# (分野, 型のリスト)
CHAPTERS = [
    ('基礎数学(編入)', hen_book6.BASIC + hen_book9.BASIC + hen_book13.BASIC),
    ('1変数の微分積分', tr_sol.with_sol(tr_calc.CALC) + hen_book2.CALC + hen_book9.CALC + hen_book15.WX),
    ('級数', tr_sol.with_sol(tr_calc.SER) + hen_book2.SER + hen_book7.SER),
    ('偏微分・重積分', tr_sol.with_sol(tr_multi.PDI) + kk_book.PREP_PD + hen_book.PD + hen_book2.PD + hen_book3.PD + hen_book7.PD + hen_book11.PD),
    ('微分方程式', tr_sol.with_sol(tr_multi.ODE + model_book.PREP) + hen_book.ODE + hen_book7.ODE + hen_book12.ODE + hen_book13.ODE + hen_book15.DE),
    ('連立1次方程式と行列式', hen_book.LA + hen_book11.LA + hen_book12.LA + hen_book13.LA),
    ('ベクトル空間と線形写像', tr_sol.with_sol(tr_linalg.VS) + hen_book3.VS + lx_book.PREP_VS + hen_book8.VS),
    ('固有値と内積', tr_sol.with_sol(tr_linalg.EI) + kk_book.PREP_EI + lx_book.PREP_EI + hen_book.EI + hen_book2.EI + hen_book3.EI + hen_book8.EI + hen_book9.EI + hen_book10.EI + hen_book11.EI + hen_book14.EI),
    ('確率と統計', hen_book2.PS + hen_book6.PS + hen_book8.PS + hen_book12.PS + hen_book14.PS + hen_book15.PS),
    ('ベクトル解析(編入)', hen_book4.VA + hen_book9.VA + hen_book13.VA + hen_book15.VA),
    ('ラプラス変換(編入)', hen_book4.LT),
    ('フーリエ解析(編入)', hen_book5.FO + hen_book13.FO),
    ('複素関数(編入)', hen_book5.CX + hen_book10.CX + hen_book13.CX + hen_book14.CX),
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
    '東北大学': ('工学部。大問3題(線形代数,微積分,ベクトル解析)で80分。大問の中が,いくつかの小さい問題に分かれている。行列の対角化と n 乗がよく出る。2021年度から微分方程式が毎年出て,2022年度からベクトル解析が加わった。1問ずつは標準の内容だが,時間が短いので,速く正確に解く練習をする。確率・フーリエ解析・複素関数は,最近は出ていない。', ['hn_diag3', 'cu_diag4', 'hn_symdiag3', 'cu_chpow', 'tr_nilp', 'cu_inv4', 'cu_rot', 'tr_lim_mac', 'tr_lim_exp', 'tr_int_irr', 'cu_ode', 'cu_shift', 'cu_lag', 'cu_ext3', 'hn_chg', 'cu_quad', 'cu_dint', 'tr_volume', 'cu_curve', 'cu_space', 'cu_sph2', 'cu_rvec', 'cu_vint', 'vk_gauss', 'vk_stokes']),
    '北海道大学': ('工学部。大問4〜6題で120分。微分方程式・ベクトルと空間図形・行列・フーリエ級数・複素数から出る形が,長く続いている。基本の問題が中心で,途中の計算も書くように指示される。微分方程式は,1階と2階を1問ずつ解く形が多い。確率と,線積分・面積分は,最近は出ていない。物理と化学の筆記もある。', ['cu_dep', 'tr_linrel', 'cu_space', 'cu_sph2', 'hn_case', 'cu_param', 'hn_diag3', 'cu_rot', 'cu_ode', 'cu_shift', 'tr_subst', 'hn_sysnh', 'cu_fcoef', 'fk_series', 'fk_trans', 'bk_cplx', 'cu_cval', 'cu_mobius', 'cu_dint', 'cu_curveode']),
    '名古屋大学': ('工学部。大問4題(120分)で,線形代数・微分積分と微分方程式・確率が中心。固有値と対角化は毎年のように出て,行列の n 乗や,文字の入った行列もよく出る。微分積分は,極限・積分・微分方程式の短い計算が並ぶ年と,曲線の条件から微分方程式を作る年がある。確率は,一般の n の式を求める問題が多い。ベクトル解析が出る年もある。複素関数・ラプラス変換・統計は,手もとの資料では出ていない。1問ずつは標準の内容だが,文字のまま計算する問題に慣れておく。物理と化学の筆記もある。要項に数学の範囲は書かれていないので,新しい要項も確かめる。', ['cu_param', 'hn_diag3', 'hn_powproj', 'cu_chpow', 'hn_case', 'cu_inv4', 'cu_dep', 'cu_space', 'cu_calc', 'tr_int_irr', 'tr_int_recur', 'tr_improper_conv', 'cu_dint', 'cu_ode', 'cu_ivp', 'cu_shift', 'tr_subst', 'hn_solcurve', 'cu_ode2x', 'cu_curveode', 'cu_comb', 'cu_walk', 'cu_balls', 'cu_bayes', 'cu_mincond', 'cu_expect', 'hn_markov3', 'cu_vint', 'cu_tri', 'vk_gauss', 'vk_stokes', 'vk_cons']),
    '大阪大学(工学部)': ('2018年度から,線形代数(またはベクトル解析)・微分方程式・複素関数・確率統計が1題ずつの4題(120分)。4分野とも毎年出るので,範囲をしぼらずに準備する。原因の確率(条件つき確率)と,統計(相関係数・回帰直線・信頼区間・不偏分散)がよく出る。複素関数は,図と誘導のついた積分路を使って実数の積分を求める問題が多い。1問ずつは標準の内容。基礎工学部とは別の試験で,日程も出題もちがう。要項に数学の範囲は書かれていないので,新しい要項も確かめる。', ['cu_param', 'hn_diag3', 'hn_symdiag3', 'cu_qform3', 'lx_quadric', 'cu_chpow', 'tr_diag_cond', 'cu_rvec', 'cu_vint', 'vk_cons', 'cu_ode', 'cu_ivp', 'cu_shift', 'tr_subst', 'hn_sysnh', 'tr_sys_ode', 'cu_curveode', 'ck_harm', 'cu_cval', 'ck_laurent', 'cu_cpath', 'ck_semi', 'ck_sector', 'cu_contour', 'cu_bayes', 'cu_mincond', 'hn_joint', 'cu_stat']),
    '大阪大学(基礎工学部)': ('微分積分(または微分方程式)・線形代数・確率の3題が中心(120分)。文字のまま解く問題や短い証明が多く,後半の小問は工学部より難しい。微分積分は,積分と極限・重積分・偏微分・微分方程式など,毎年ちがう題材が出る。線形代数は固有値がほぼ毎年出る。確率は,条件つき確率と期待値がよく出る。証明は,教科書の定理の証明と過去問でも練習する。工学部とは別の試験で,日程も出題もちがう。受験する年度の要項で範囲を確かめる。', ['cu_dint', 'cu_quad', 'tr_int_irr', 'tr_int_recur', 'tr_improper_conv', 'tr_polar_pd', 'cu_lag', 'cu_ivp', 'hn_solcurve', 'cu_dep', 'hn_case', 'hn_detn', 'cu_param', 'hn_symdiag3', 'cu_qform3', 'hn_proj', 'tr_matexp', 'cu_chpow', 'cu_qproof', 'cu_bayes', 'cu_mincond', 'cu_balls', 'cu_expect', 'bk_maxprob', 'bk_turn']),
}
