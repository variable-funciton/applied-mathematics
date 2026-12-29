"""参考文献:分野ごとの文献リスト(教科書・入門書・発展・応用・原論文)と BibTeX

書誌情報(出版社・年・ISBN)は 2026 年 11 月に国立国会図書館サーチ・CiNii・出版社のページなどで確認した。
ISBN は確認できたものだけ載せている。「編入試験対策」の本は 2026 年 12 月に確認した。碓氷軽井沢IC 数学教育研究所のサイトと, そこで公開されている問題集は, 管理者が確認した。
④ の yano1993, aoki1982, shimada1991 は, 本の奥付で確認した。
"""
import re

import streamlit as st

# kind: book / article / web    level: 教科書 / 入門 / 発展 / 応用 / 原論文 / 資料
REFS = {
    "共通": [
        dict(key="uenohara2015", kind="book", level="入門", authors="植之原裕行, 宮本智之", title="スタンダード 工学系のフーリエ解析・ラプラス変換",
             publisher="講談社", year=2015, isbn="978-4-06-156540-1",
             note="フーリエ級数・フーリエ変換, 標本化定理・離散フーリエ変換・FFT, ラプラス変換と z 変換を工学の例で説明する。"),
        dict(key="takato2023", kind="book", level="教科書", authors="高遠節夫 ほか", title="新応用数学 改訂版",
             publisher="大日本図書", year=2023, isbn="978-4-477-03502-4",
             note="高専の応用数学の教科書。ベクトル解析・ラプラス変換・フーリエ解析・複素関数。"),
        dict(key="kreyszig2011", kind="book", level="入門", authors="E. Kreyszig", title="Advanced Engineering Mathematics, 10th ed.",
             publisher="Wiley", year=2011, note="工学系の応用数学の定番(英語)。この分野のすべてを含む。"),
        dict(key="terasawa1954", kind="book", level="発展", authors="寺沢寛一", title="自然科学者のための数学概論 増訂版",
             publisher="岩波書店", year=1954, note="応用数学の古典的な名著。特殊関数・偏微分方程式まで詳しい。"),
        dict(key="yano1996", kind="book", level="入門", authors="矢野健太郎, 石原繁", title="応用解析(基礎解析学コース)",
             publisher="裳華房", year=1996, isbn="978-4-7853-1097-4",
             note="フーリエ級数(偏微分方程式への応用まで), ラプラス変換(単位関数・デルタ関数, 積分方程式), フーリエ積分とラプラス逆変換公式。薄くて読みやすい。"),
    ],
    "① ベクトル解析": [
        dict(key="nagaosa2016", kind="book", level="発展", authors="永長直人", title="微分幾何学とトポロジー(東京大学工学教程 基礎系 数学)",
             publisher="丸善出版", year=2016, isbn="978-4-621-30067-1",
             note="曲線と曲面の微分幾何(Gauss–Bonnet の定理), 多様体と微分形式, 多様体上の Stokes の定理, de Rham コホモロジー。"),
        dict(key="toda2019", kind="book", level="入門", authors="戸田盛和", title="ベクトル解析 新装版(理工系の数学入門コース)",
             publisher="岩波書店", year=2019, isbn="978-4-00-029885-8", note="物理の例が豊富な入門書。"),
        dict(key="todawatanabe", kind="book", level="入門", authors="戸田盛和, 渡辺慎介", title="ベクトル解析演習 新装版(理工系の数学入門コース/演習)",
             publisher="岩波書店", year=2020, note="上の本の演習書。"),
        dict(key="schey2005", kind="book", level="入門", authors="H. M. Schey", title="div, grad, curl, and all that: An Informal Text on Vector Calculus, 4th ed.",
             publisher="W. W. Norton", year=2005, note="電磁気学の例で div・grad・rot の意味を説明する(英語)。"),
        dict(key="griffiths2017", kind="book", level="応用", authors="D. J. Griffiths", title="Introduction to Electrodynamics, 4th ed.",
             publisher="Cambridge University Press", year=2017, note="電磁気学の教科書。第1章がベクトル解析のまとめ(英語)。"),
        dict(key="nakayama1986", kind="book", level="応用", authors="中山正敏", title="電磁気学(基礎演習シリーズ)",
             publisher="裳華房", year=1986, isbn="978-4-7853-8105-9",
             note="静電場(ガウスの法則, 電位), 静磁場(アンペールの法則), 電磁誘導を例題と演習問題で学ぶ。ベクトル解析の電気への応用。"),
        dict(key="kobayashi1995", kind="book", level="発展", authors="小林昭七", title="曲線と曲面の微分幾何 改訂版",
             publisher="裳華房", year=1995, isbn="978-4-7853-1091-2",
             note="曲線の曲率・捩率とフルネ=セレの公式, 曲面の基本形式とガウス曲率, ガウス=ボネの定理。初版は 1977 年。"),
        dict(key="rodrigues1840", kind="article", level="原論文", authors="O. Rodrigues",
             title="Des lois géométriques qui régissent les déplacements d'un système solide dans l'espace",
             journal="J. Math. Pures Appl.", volume="5", pages="380–440", year=1840, note="ロドリゲスの回転公式の原論文(フランス語)。"),
        dict(key="goodfellow2016", kind="book", level="応用", authors="I. Goodfellow, Y. Bengio, A. Courville", title="Deep Learning",
             publisher="MIT Press", year=2016, url="https://www.deeplearningbook.org/",
             note="深層学習の教科書。勾配降下法とその改良(第4章・第8章)。Web で読める(英語)。"),
        dict(key="nakagawa2015", kind="book", level="発展", authors="中川裕志", title="機械学習(東京大学工学教程 情報工学)",
             publisher="丸善出版", year=2015, isbn="978-4-621-08991-0",
             note="線形回帰と最小2乗法, 正則化, サポートベクターマシン, オンライン学習(オンライン勾配降下法)。勾配降下法が機械学習でどう使われるかがわかる。"),
    ],
    "② ラプラス変換": [
        dict(key="routh1877", kind="book", level="原論文", authors="E. J. Routh",
             title="A Treatise on the Stability of a Given State of Motion, Particularly Steady Motion",
             publisher="Macmillan, London", year=1877, note="1877年のアダムズ賞(ケンブリッジ大学)の論文。ラウスの安定判別。"),
        dict(key="hurwitz1895", kind="article", level="原論文", authors="A. Hurwitz",
             title="Ueber die Bedingungen, unter welchen eine Gleichung nur Wurzeln mit negativen reellen Theilen besitzt",
             journal="Math. Ann.", volume="46", pages="273–284", year=1895, doi="10.1007/BF01446812",
             note="根の実部がすべて負になる条件を行列式で与えた(フルビッツの判定)。"),
        dict(key="ragazzini1952", kind="article", level="原論文", authors="J. R. Ragazzini, L. A. Zadeh", title="The analysis of sampled-data systems",
             journal="Transactions of the American Institute of Electrical Engineers, Part II: Applications and Industry", volume="71", pages="225–234", year=1952,
             doi="10.1109/TAI.1952.6371274", note="サンプル値系(一定時間ごとの信号を使う制御系)の解析を体系化した。"),
        dict(key="nyquist1932", kind="article", level="原論文", authors="H. Nyquist", title="Regeneration theory",
             journal="Bell System Tech. J.", volume="11", pages="126–147", year=1932, doi="10.1002/j.1538-7305.1932.tb02344.x",
             note="帰還増幅器の安定性をベクトル軌跡で判定した(ナイキストの判定)。"),
        dict(key="bromwich1916", kind="article", level="原論文", authors="T. J. I'A. Bromwich", title="Normal coordinates in dynamical systems",
             journal="Proc. London Math. Soc. (2)", volume="15", pages="401–448", year=1916, url="https://zenodo.org/record/2319588",
             note="ヘヴィサイドの演算子法を複素積分で表した。"),
        dict(key="wagner1916", kind="article", level="原論文", authors="K. W. Wagner", title="Über eine Formel von Heaviside zur Berechnung von Einschaltvorgängen",
             journal="Archiv für Elektrotechnik", volume="4", pages="159–193", year=1916, note="演算子法の公式を複素積分で説明した(ドイツ語)。"),
        dict(key="lutzen1979", kind="article", level="発展", authors="J. Lützen", title="Heaviside's operational calculus and the attempts to rigorise it",
             journal="Arch. Hist. Exact Sci.", volume="21", pages="161–200", year=1979, doi="10.1007/BF00330405", note="演算子法とその基礎づけ(ブロムウィッチ, カーソン, デーチら)の歴史。"),
        dict(key="talbot1979", kind="article", level="原論文", authors="A. Talbot", title="The accurate numerical inversion of Laplace transforms",
             journal="IMA J. Appl. Math.", volume="23", pages="97–120", year=1979, doi="10.1093/imamat/23.1.97", note="積分路を曲げて台形公式を使う数値逆ラプラス変換。"),
        dict(key="abate2004", kind="article", level="応用", authors="J. Abate, P. P. Valkó", title="Multi-precision Laplace transform inversion",
             journal="Int. J. Numer. Methods Eng.", volume="60", pages="979–993", year=2004, doi="10.1002/nme.995", note="固定タルボット法(fixed Talbot)など, 短いプログラムで書ける数値逆変換。"),
        dict(key="oshita1983", kind="book", level="入門", authors="大下眞二郎", title="詳解 LAPLACE変換演習",
             publisher="共立出版", year=1983, isbn="978-4-320-07091-2",
             note="ラプラス変換・逆変換の演習書。微分方程式・積分方程式, 回路の過渡現象, 自動制御(伝達関数, ブロック線図, 周波数応答, Routh・Hurwitz・Nyquist の安定判別)への応用まで。"),
        dict(key="tashiro2014", kind="book", level="入門", authors="田代嘉宏", title="ラプラス変換とフーリエ解析要論 第2版(新装版)",
             publisher="森北出版", year=2014, isbn="978-4-627-02613-1", note="ラプラス変換とフーリエ解析を1冊で。"),
        dict(key="morimoto2015", kind="book", level="入門", authors="森本義廣 監修, 村上純 著", title="基礎から応用までのラプラス変換・フーリエ解析(実用理工学入門講座)",
             publisher="日新出版", year=2015, isbn="978-4-8173-0250-2", note="工学への応用まで扱う。"),
        dict(key="yajima2019", kind="book", level="入門", authors="矢嶋信男", title="常微分方程式 新装版(理工系の数学入門コース)",
             publisher="岩波書店", year=2019, isbn="978-4-00-029886-5", note="ラプラス変換で解く常微分方程式の基礎。"),
        dict(key="schiff1999", kind="book", level="発展", authors="J. L. Schiff", title="The Laplace Transform: Theory and Applications",
             publisher="Springer (Undergraduate Texts in Mathematics)", year=1999, note="理論(逆変換の複素積分)と応用(英語)。"),
    ],
    "③ フーリエ解析": [
        dict(key="kiya1997", kind="book", level="応用", authors="貴家仁志", title="ディジタル信号処理",
             publisher="昭晃堂", year=1997, isbn="978-4-7856-1194-1",
             note="サンプリングと量子化, z 変換と伝達関数, 離散時間フーリエ変換とサンプリング定理, FFT と窓関数, ディジタルフィルタ, 画像のフィルタ処理。"),
        dict(key="niijima2000", kind="book", level="応用", authors="新島耕一", title="ウェーブレット画像解析(Wavelet とその応用シリーズ)",
             publisher="科学技術出版", year=2000, isbn="978-4-87653-030-4",
             note="離散ウェーブレット, Daubechies のウェーブレット, 多重解像度解析と Mallat 変換, 画像の分解と復元・圧縮・エッジ抽出。"),
        dict(key="sakai2007", kind="book", level="応用", authors="酒井幸市", title="改訂版 ディジタル画像処理の基礎と応用 ―基本概念から顔画像認識まで―",
             publisher="CQ出版", year=2007, isbn="978-4-7898-3095-9",
             note="標本化と量子化, フーリエ変換による線形画像処理, 直交変換(2次元フーリエ変換・離散コサイン変換), ウェーブレット変換をプログラム(Visual C#・Visual Basic)とともに説明する。初版は 2003 年。"),
        dict(key="oishi2019", kind="book", level="入門", authors="大石進一", title="フーリエ解析 新装版(理工系の数学入門コース)",
             publisher="岩波書店", year=2019, isbn="978-4-00-029888-9", note="フーリエ級数・変換の入門書。"),
        dict(key="nakamura2003", kind="book", level="入門", authors="中村周", title="フーリエ解析(応用数学基礎講座 4)",
             publisher="朝倉書店", year=2003, isbn="978-4-254-11574-1", note="数学的にきちんとした入門書。"),
        dict(key="stein2007", kind="book", level="発展", authors="E. M. スタイン, R. シャカルチ(新井仁之, 杉本充, 高木啓行, 千原浩之 訳)",
             title="フーリエ解析入門(プリンストン解析学講義 I)", publisher="日本評論社", year=2007, isbn="978-4-535-60891-7",
             note="原書 Fourier Analysis: An Introduction (Princeton University Press, 2003)。収束定理・フーリエ変換・応用。"),
        dict(key="arai2022", kind="book", level="発展", authors="新井仁之", title="フーリエ解析とウェーブレット",
             publisher="朝倉書店", year=2022, isbn="978-4-254-11761-5", note="フーリエ解析からウェーブレット解析へ。"),
        dict(key="korner1988", kind="book", level="発展", authors="T. W. Körner", title="Fourier Analysis",
             publisher="Cambridge University Press", year=1988, note="歴史や応用の話題が豊富な読み物風の本(英語)。"),
        dict(key="pinsky2002", kind="book", level="発展", authors="M. A. Pinsky", title="Introduction to Fourier Analysis and Wavelets",
             publisher="Brooks/Cole", year=2002, note="ピンスキー現象の解説を含む(英語。AMS から再刊)。"),
        dict(key="grafakos2014", kind="book", level="発展", authors="L. Grafakos", title="Classical Fourier Analysis, 3rd ed. (Graduate Texts in Mathematics 249)",
             publisher="Springer", year=2014, note="大学院レベルの調和解析の標準的な教科書(英語)。"),
        dict(key="katznelson2004", kind="book", level="発展", authors="Y. Katznelson", title="An Introduction to Harmonic Analysis, 3rd ed.",
             publisher="Cambridge University Press", year=2004, isbn="978-0-521-54359-0",
             note="総和核(summability kernel)・フェイェール核・ポアソン核を第1章で扱う調和解析の教科書(英語)。"),
        dict(key="zygmund2002", kind="book", level="発展", authors="A. Zygmund", title="Trigonometric Series, 3rd ed. (Cambridge Mathematical Library)",
             publisher="Cambridge University Press", year=2002, note="三角級数論の古典。チェザロ・アーベル総和法の詳しい理論(英語)。"),
        dict(key="hardy1949", kind="book", level="発展", authors="G. H. Hardy", title="Divergent Series",
             publisher="Clarendon Press, Oxford", year=1949, note="発散級数と総和法(チェザロ・アーベル・タウバー型定理)の古典(英語)。"),
        dict(key="fejer1900", kind="article", level="原論文", authors="L. Fejér", title="Sur les fonctions bornées et intégrables",
             journal="C. R. Acad. Sci. Paris", volume="131", pages="984–987", year=1900,
             note="フェイェールの定理(フーリエ級数のチェザロ平均の収束)を最初に発表した短報(フランス語)。"),
        dict(key="fejer1904", kind="article", level="原論文", authors="L. Fejér", title="Untersuchungen über Fouriersche Reihen",
             journal="Math. Ann.", volume="58", pages="51–69", year=1904, note="フェイェールの定理(フーリエ級数のチェザロ平均の収束)の詳しい論文(ドイツ語)。"),
        dict(key="daubechies1992", kind="book", level="発展", authors="I. Daubechies", title="Ten Lectures on Wavelets (CBMS-NSF Regional Conference Series in Applied Mathematics 61)",
             publisher="SIAM", year=1992, isbn="978-0-89871-274-2", note="ドブシーのウェーブレット(なめらかで台がコンパクトな直交ウェーブレット)の講義録(英語)。"),
        dict(key="mallat2009", kind="book", level="発展", authors="S. Mallat", title="A Wavelet Tour of Signal Processing: The Sparse Way, 3rd ed.",
             publisher="Academic Press", year=2009, note="多重解像度解析と信号処理(雑音除去・圧縮)への応用(英語)。"),
        dict(key="haar1910", kind="article", level="原論文", authors="A. Haar", title="Zur Theorie der orthogonalen Funktionensysteme",
             journal="Math. Ann.", volume="69", pages="331–371", year=1910, note="ハール関数系の原論文(ドイツ語)。"),
        dict(key="pywt2019", kind="article", level="資料", authors="G. R. Lee, R. Gommers, F. Waselewski, K. Wohlfahrt, A. O'Leary",
             title="PyWavelets: A Python package for wavelet analysis", journal="J. Open Source Softw.", volume="4",
             pages="1237", year=2019, url="https://pywavelets.readthedocs.io/", note="Python のウェーブレット変換ライブラリ PyWavelets(pywt)の論文。リンクは解説書。"),
        dict(key="gabor1946", kind="article", level="原論文", authors="D. Gabor", title="Theory of communication",
             journal="J. Inst. Electr. Eng. Part III", volume="93", pages="429–457", year=1946,
             note="窓をかけたフーリエ変換(ガボール変換・短時間フーリエ変換)と時間周波数の不確定性。"),
        dict(key="grossmann1984", kind="article", level="原論文", authors="A. Grossmann, J. Morlet",
             title="Decomposition of Hardy functions into square integrable wavelets of constant shape", journal="SIAM J. Math. Anal.",
             volume="15", pages="723–736", year=1984, url="https://doi.org/10.1137/0515056", note="連続ウェーブレット変換と逆変換の公式。"),
        dict(key="daubechies1988", kind="article", level="原論文", authors="I. Daubechies",
             title="Orthonormal bases of compactly supported wavelets", journal="Comm. Pure Appl. Math.", volume="41",
             pages="909–996", year=1988, url="https://doi.org/10.1002/cpa.3160410705", note="台がコンパクトでなめらかな直交ウェーブレット。"),
        dict(key="mallat1989", kind="article", level="原論文", authors="S. G. Mallat",
             title="A theory for multiresolution signal decomposition: the wavelet representation",
             journal="IEEE Trans. Pattern Anal. Mach. Intell.", volume="11", pages="674–693", year=1989,
             url="https://doi.org/10.1109/34.192463", note="多重解像度解析と高速ウェーブレット変換。"),
        dict(key="changkuo1993", kind="article", level="原論文", authors="T. Chang, C.-C. J. Kuo",
             title="Texture analysis and classification with tree-structured wavelet transform", journal="IEEE Trans. Image Process.",
             volume="2", pages="429–441", year=1993, note="ウェーブレット係数のエネルギーによるテクスチャ分類。"),
        dict(key="mallat2012", kind="article", level="原論文", authors="S. Mallat", title="Group invariant scattering",
             journal="Comm. Pure Appl. Math.", volume="65", pages="1331–1398", year=2012, url="https://doi.org/10.1002/cpa.21413",
             note="散乱変換の理論(平行移動に不変, 変形に安定)。"),
        dict(key="brunamallat2013", kind="article", level="原論文", authors="J. Bruna, S. Mallat", title="Invariant scattering convolution networks",
             journal="IEEE Trans. Pattern Anal. Mach. Intell.", volume="35", pages="1872–1886", year=2013,
             url="https://doi.org/10.1109/TPAMI.2012.230", note="散乱変換による画像分類。"),
        dict(key="abel2017", kind="web", level="資料", authors="The Norwegian Academy of Science and Letters",
             title="The Abel Prize 2017: Yves Meyer (citation)", publisher="International Mathematical Union", year=2017,
             url="https://www.mathunion.org/fileadmin/IMU/Prizes/Abel/2017/Abelprize_2017_Meyer_citation.pdf",
             note="ウェーブレット理論の歴史(ハール, モルレー, カルデロン, メイエ, マラー, ドブシー)と応用。"),
        dict(key="radon1917", kind="article", level="原論文", authors="J. Radon",
             title="Über die Bestimmung von Funktionen durch ihre Integralwerte längs gewisser Mannigfaltigkeiten",
             journal="Ber. Verh. Sächs. Akad. Wiss. Leipzig, Math.-Phys. Kl.", volume="69", pages="262–277", year=1917,
             note="ラドン変換と逆変換の原論文(ドイツ語)。"),
        dict(key="cormack1963", kind="article", level="原論文", authors="A. M. Cormack",
             title="Representation of a function by its line integrals, with some radiological applications",
             journal="J. Appl. Phys.", volume="34", pages="2722–2727", year=1963, note="X 線 CT の数学的な基礎(続編 II は 35 (1964), 2908–2913)。"),
        dict(key="nobel1979", kind="web", level="資料", authors="Nobel Prize Outreach", title="The Nobel Prize in Physiology or Medicine 1979",
             publisher="nobelprize.org", year=1979, url="https://www.nobelprize.org/prizes/medicine/1979/summary/",
             note="コーマックとハウンスフィールド「コンピュータ断層撮影の開発」。"),
        dict(key="natterer2001", kind="book", level="発展", authors="F. Natterer", title="The Mathematics of Computerized Tomography (Classics in Applied Mathematics)",
             publisher="SIAM", year=2001, isbn="978-0-89871-493-7", note="CT の数学の標準的な教科書。ラドン変換の性質・逆変換・数値解法(英語)。"),
        dict(key="helgason1999", kind="book", level="発展", authors="S. Helgason", title="The Radon Transform, 2nd ed. (Progress in Mathematics 5)",
             publisher="Birkhäuser", year=1999, note="積分幾何としてのラドン変換(英語)。"),
        dict(key="kakslaney2001", kind="book", level="応用", authors="A. C. Kak, M. Slaney", title="Principles of Computerized Tomographic Imaging (Classics in Applied Mathematics)",
             publisher="SIAM", year=2001, url="https://engineering.purdue.edu/~malcolm/pct",
             note="フィルタ補正逆投影法などの再構成アルゴリズム。個人利用なら Web で読める(英語, 原著 IEEE Press 1988)。"),
        dict(key="epstein2007", kind="book", level="発展", authors="C. L. Epstein", title="Introduction to the Mathematics of Medical Imaging, 2nd ed.",
             publisher="SIAM", year=2007, isbn="978-0-89871-642-9", note="医用画像の数学。フーリエ解析からラドン変換・CT・MRI まで(英語)。"),
        dict(key="grangeat1991", kind="article", level="応用", authors="P. Grangeat",
             title="Mathematical framework of cone beam 3D reconstruction via the first derivative of the Radon transform",
             journal="Lecture Notes in Math.", volume="1497", pages="66–97", year=1991, url="https://doi.org/10.1007/BFb0084509",
             note="円錐ビーム CT のデータを3次元ラドン変換の微分に結びつける。"),
        dict(key="cooleytukey1965", kind="article", level="原論文", authors="J. W. Cooley, J. W. Tukey",
             title="An algorithm for the machine calculation of complex Fourier series", journal="Math. Comp.", volume="19",
             pages="297–301", year=1965, url="https://doi.org/10.1090/S0025-5718-1965-0178586-1", note="高速フーリエ変換(FFT)の論文。"),
        dict(key="heideman1985", kind="article", level="発展", authors="M. T. Heideman, D. H. Johnson, C. S. Burrus",
             title="Gauss and the history of the fast Fourier transform", journal="Arch. Hist. Exact Sci.", volume="34",
             pages="265–277", year=1985, url="https://doi.org/10.1007/BF00348431", note="ガウスによる FFT の先駆けと FFT の歴史。"),
        dict(key="ieee_fft", kind="web", level="資料", authors="IEEE History Center",
             title="Milestones: First Demonstration of the Fast Fourier Transform (FFT), 1964", publisher="Engineering and Technology History Wiki",
             year=None, url="https://ethw.org/Milestones:First_Demonstration_of_the_Fast_Fourier_Transform_(FFT),_1964",
             note="IBM での FFT の実演と, 地下核実験の検出という開発の動機。"),
        dict(key="shannon1949", kind="article", level="原論文", authors="C. E. Shannon", title="Communication in the presence of noise",
             journal="Proc. IRE", volume="37", pages="10–21", year=1949, url="https://doi.org/10.1109/JRPROC.1949.232969",
             note="標本化定理(1940年投稿)。"),
        dict(key="someya1949", kind="book", level="原論文", authors="染谷勲", title="波形伝送(高周波科学論叢 第3輯)",
             publisher="修教社", year=1949, note="シャノンと独立に標本化定理を示した。"),
        dict(key="yoshino2015", kind="article", level="発展", authors="吉野邦生", title="標本化定理における複素解析的手法",
             journal="数理解析研究所講究録", volume="1972", pages="67–83", year=2015,
             url="https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1972-05.pdf", note="シャノン=染谷の標本化定理の解説と発展(日本語)。"),
        dict(key="unser2000", kind="article", level="発展", authors="M. Unser", title="Sampling—50 years after Shannon",
             journal="Proc. IEEE", volume="88", pages="569–587", year=2000, note="標本化定理のその後の発展(スプライン・ウェーブレット)。"),
        dict(key="riesz1928", kind="article", level="原論文", authors="M. Riesz", title="Sur les fonctions conjuguées",
             journal="Math. Z.", volume="27", pages="218–244", year=1928, url="https://doi.org/10.1007/BF01171098",
             note="共役関数(ヒルベルト変換)の Lᵖ 有界性(1 < p < ∞)。"),
        dict(key="king2009", kind="book", level="発展", authors="F. W. King", title="Hilbert Transforms, Vols. 1–2 (Encyclopedia of Mathematics and its Applications 124–125)",
             publisher="Cambridge University Press", year=2009, isbn="978-0-521-88762-5", note="ヒルベルト変換の専門書(歴史・公式集・物理や工学への応用)。ISBN は第1巻(英語)。"),
        dict(key="kolmogorov1925", kind="article", level="原論文", authors="A. Kolmogoroff", title="Sur les fonctions harmoniques conjuguées et les séries de Fourier",
             journal="Fund. Math.", volume="7", pages="24–29", year=1925, note="共役関数の弱型の評価(フランス語)。"),
        dict(key="pichorides1972", kind="article", level="原論文", authors="S. K. Pichorides",
             title="On the best values of the constants in the theorem of M. Riesz, Zygmund and Kolmogorov",
             journal="Studia Math.", volume="44", pages="165–179", year=1972, url="https://eudml.org/doc/217677", note="ヒルベルト変換・共役関数の Lᵖ ノルムの最良定数。"),
        dict(key="davis1974", kind="article", level="原論文", authors="B. Davis", title="On the weak type (1, 1) inequality for conjugate functions",
             journal="Proc. Amer. Math. Soc.", volume="44", pages="307–311", year=1974, url="https://www.ams.org/proc/1974-044-02/S0002-9939-1974-0348381-6/",
             note="コルモゴロフの弱型の評価の最良定数。"),
        dict(key="calderonzygmund1952", kind="article", level="原論文", authors="A. P. Calderón, A. Zygmund", title="On the existence of certain singular integrals",
             journal="Acta Math.", volume="88", pages="85–139", year=1952, doi="10.1007/BF02392130", note="高次元の特異積分作用素の理論。"),
        dict(key="kronig1926", kind="article", level="原論文", authors="R. de L. Kronig", title="On the theory of dispersion of X-rays",
             journal="J. Opt. Soc. Am.", volume="12", pages="", year=1926, doi="10.1364/JOSA.12.000547", note="屈折率と吸収を結ぶ関係式(クラマース・クローニッヒの関係式)。"),
        dict(key="hormander1960", kind="article", level="原論文", authors="L. Hörmander",
             title="Estimates for translation invariant operators in L^p spaces", journal="Acta Math.", volume="104",
             pages="93–140", year=1960, url="https://doi.org/10.1007/BF02547187", note="フーリエマルチプライヤーの Lᵖ 有界性の定理。"),
        dict(key="hardylittlewood1928", kind="article", level="原論文", authors="G. H. Hardy, J. E. Littlewood",
             title="Some properties of fractional integrals. I", journal="Math. Z.", volume="27", pages="565–606", year=1928,
             note="分数冪積分(リースポテンシャル)の不等式(1次元)。"),
        dict(key="adams1975", kind="article", level="発展", authors="D. R. Adams", title="A note on Riesz potentials",
             journal="Duke Math. J.", volume="42", pages="765–778", year=1975, url="https://doi.org/10.1215/S0012-7094-75-04265-9",
             note="モレー空間でのリースポテンシャルの有界性(アダムスの定理)。"),
        dict(key="stein1970", kind="book", level="発展", authors="E. M. Stein",
             title="Singular Integrals and Differentiability Properties of Functions (Princeton Mathematical Series 30)",
             publisher="Princeton University Press", year=1970, isbn="978-0-691-08079-6",
             note="特異積分・マルチプライヤー・リースポテンシャル・ソボレフ空間の古典的な教科書(英語)。"),
        dict(key="steinreal2005", kind="book", level="発展", authors="E. M. Stein, R. Shakarchi",
             title="Real Analysis: Measure Theory, Integration, and Hilbert Spaces (Princeton Lectures in Analysis III)",
             publisher="Princeton University Press", year=2005, isbn="978-0-691-11386-9",
             note="ルベーグ積分・L² 空間・ヒルベルト空間(英語)。"),
        dict(key="riesz1910", kind="article", level="原論文", authors="F. Riesz", title="Untersuchungen über Systeme integrierbarer Funktionen",
             journal="Math. Ann.", volume="69", pages="449–497", year=1910, note="Lᵖ 空間の導入。"),
        dict(key="jordanvonneumann1935", kind="article", level="原論文", authors="P. Jordan, J. von Neumann",
             title="On inner products in linear, metric spaces", journal="Ann. of Math. (2)", volume="36", pages="719–723", year=1935,
             url="https://doi.org/10.2307/1968653", note="中線定理をみたすノルムは内積から作られる。"),
        dict(key="birnbaumorlicz1931", kind="article", level="原論文", authors="Z. W. Birnbaum, W. Orlicz",
             title="Über die Verallgemeinerung des Begriffes der zueinander konjugierten Potenzen", journal="Studia Math.",
             volume="3", pages="1–67", year=1931, note="オーリッチ空間の始まり。"),
        dict(key="morrey1938", kind="article", level="原論文", authors="C. B. Morrey",
             title="On the solutions of quasi-linear elliptic partial differential equations", journal="Trans. Amer. Math. Soc.",
             volume="43", pages="126–166", year=1938, url="https://doi.org/10.1090/S0002-9947-1938-1501936-8", note="モレー空間の始まり。"),
        dict(key="bracewell2000", kind="book", level="応用", authors="R. N. Bracewell", title="The Fourier Transform and Its Applications, 3rd ed.",
             publisher="McGraw-Hill", year=2000, note="工学でのフーリエ変換の使い方(英語)。"),
        dict(key="wilbraham1848", kind="article", level="原論文", authors="H. Wilbraham", title="On a certain periodic function",
             journal="Cambridge Dublin Math. J.", volume="3", pages="198–201", year=1848, note="ギブス現象を最初に指摘した論文。"),
        dict(key="gibbs1899", kind="article", level="原論文", authors="J. W. Gibbs", title="Fourier's series",
             journal="Nature", volume="59", pages="606", year=1899, note="ギブスによる説明(Nature への手紙)。"),
        dict(key="hewitt1979", kind="article", level="発展", authors="E. Hewitt, R. E. Hewitt",
             title="The Gibbs–Wilbraham phenomenon: An episode in Fourier analysis",
             journal="Arch. Hist. Exact Sci.", volume="21", pages="129–160", year=1979, note="ギブス現象の歴史。"),
        dict(key="pst1993", kind="article", level="原論文", authors="M. A. Pinsky, N. K. Stanton, P. E. Trapa",
             title="Fourier series of radial functions in several variables", journal="J. Funct. Anal.", volume="116",
             pages="111–132", year=1993, url="https://doi.org/10.1006/jfan.1993.1106", note="ピンスキー現象(球の中心での発散)。"),
        dict(key="taylor2002", kind="article", level="発展", authors="M. E. Taylor",
             title="The Gibbs phenomenon, the Pinsky phenomenon, and variants for eigenfunction expansions",
             journal="Comm. Partial Differential Equations", volume="27", pages="565–605", year=2002, note="ギブス現象・ピンスキー現象の一般化。"),
        dict(key="kuratsubo2010", kind="article", level="原論文", authors="S. Kuratsubo", title="On pointwise convergence of Fourier series of the indicator function of D dimensional ball",
             journal="J. Fourier Anal. Appl.", volume="16", pages="52–59", year=2010, url="https://doi.org/10.1007/s00041-009-9071-3",
             note="倉坪現象(d ≥ 5 で有理点で収束しない)。"),
        dict(key="kno2010", kind="article", level="原論文", authors="S. Kuratsubo, E. Nakai, K. Ootsubo",
             title="Generalized Hardy identity and relations to Gibbs–Wilbraham and Pinsky phenomena", journal="J. Funct. Anal.",
             volume="259", pages="315–342", year=2010, note="3つの現象と格子点問題(ハーディの恒等式)。"),
        dict(key="kn2022", kind="article", level="原論文", authors="S. Kuratsubo, E. Nakai", title="Multiple Fourier series and lattice point problems",
             journal="J. Funct. Anal.", volume="282", pages="109272", year=2022, url="https://arxiv.org/abs/2011.06178",
             note="多重フーリエ級数と格子点問題。数値例の図を含む(arXiv で読める)。"),
    ],
    "④ 複素関数": [
        dict(key="omote2019", kind="book", level="入門", authors="表実", title="複素関数 新装版(理工系の数学入門コース)",
             publisher="岩波書店", year=2019, isbn="978-4-00-029887-2", note="工学系向けの入門書。"),
        dict(key="yano1993", kind="book", level="入門", authors="矢野健太郎, 石原繁", title="基礎解析学(改訂版)",
             publisher="裳華房", year=1993, isbn="978-4-7853-1079-0", note="微分方程式, ベクトル解析, 複素変数の関数, フーリエ級数・ラプラス変換を1冊で学べる。複素関数は留数の応用と等角写像まで。"),
        dict(key="aoki1982", kind="book", level="発展", authors="青木利夫, 樋口禎一, 布川護, 金丸忠義, 瀧島都夫, 吉永悦男", title="演習・複素関数論",
             publisher="培風館", year=1982, isbn="978-4-563-00167-4", note="複素数から等角写像・解析接続まで, 例題と問題に解答をつけた演習書。"),
        dict(key="shimada1991", kind="book", level="発展", authors="島田三郎", title="詳説演習 関数論",
             publisher="培風館", year=1991, isbn="978-4-563-00213-8", note="例題を中心とした演習書。留数による実積分の計算例が多い。"),
        dict(key="jimbo2024", kind="book", level="発展", authors="神保道夫", title="複素関数入門 新装版(現代数学への入門)",
             publisher="岩波書店", year=2024, isbn="978-4-00-029926-8", note="数学的にていねいな入門書。"),
        dict(key="ahlfors1979", kind="book", level="発展", authors="L. V. Ahlfors", title="Complex Analysis, 3rd ed.",
             publisher="McGraw-Hill", year=1979, note="複素解析の古典的な教科書(英語。日本語訳:笠原乾吉 訳『複素解析』現代数学社)。"),
        dict(key="needham1997", kind="book", level="発展", authors="T. Needham", title="Visual Complex Analysis",
             publisher="Oxford University Press", year=1997, note="図で考える複素解析。写像・定義域の色付けの考え方(英語)。"),
    ],
    "⑤ 偏微分方程式": [
        dict(key="sano2015", kind="book", level="発展", authors="佐野理", title="偏微分方程式(東京大学工学教程 基礎系 数学)",
             publisher="丸善出版", year=2015, isbn="978-4-621-08904-0",
             note="1階偏微分方程式と特性曲線, 2階線形偏微分方程式の分類, 変数分離と固有値問題, Green 関数, 積分変換(フーリエ・ラプラス変換)による解法。工学部向け。"),
        dict(key="matano2024", kind="book", level="入門", authors="俣野博, 神保道夫", title="熱・波動と微分方程式 新装版(現代数学への入門)",
             publisher="岩波書店", year=2024, isbn="978-4-00-029928-2", note="熱方程式・波動方程式とフーリエ解析。"),
        dict(key="strauss2008", kind="book", level="入門", authors="W. A. Strauss", title="Partial Differential Equations: An Introduction, 2nd ed.",
             publisher="Wiley", year=2008, note="偏微分方程式の入門書の定番(英語)。"),
        dict(key="evans2010", kind="book", level="発展", authors="L. C. Evans", title="Partial Differential Equations, 2nd ed. (Graduate Studies in Mathematics 19)",
             publisher="American Mathematical Society", year=2010, note="大学院レベルの標準的な教科書(英語)。"),
        dict(key="batchelor2000", kind="book", level="発展", authors="G. K. Batchelor", title="An Introduction to Fluid Dynamics (Cambridge Mathematical Library)",
             publisher="Cambridge University Press", year=2000, isbn="978-0-521-66396-0", note="流体力学の標準的な教科書。オイラー方程式・ナヴィエ・ストークス方程式(英語)。"),
        dict(key="griffiths2018", kind="book", level="入門", authors="D. J. Griffiths, D. F. Schroeter", title="Introduction to Quantum Mechanics, 3rd ed.",
             publisher="Cambridge University Press", year=2018, isbn="978-1-107-18963-8", note="シュレディンガー方程式, 箱の中の粒子, トンネル効果(英語)。"),
        dict(key="szeng2007", kind="book", level="応用", authors="S. M. Sze, K. K. Ng", title="Physics of Semiconductor Devices, 3rd ed.",
             publisher="Wiley", year=2007, isbn="978-0-471-14323-9", note="半導体デバイスの標準的な教科書。ドリフト拡散, pn 接合(英語)。"),
        dict(key="euler1757", kind="article", level="原論文", authors="L. Euler", title="Principes généraux du mouvement des fluides",
             journal="Mémoires de l'académie des sciences de Berlin", volume="11", pages="274–315", year=1757,
             url="https://scholarlycommons.pacific.edu/euler-works/226", note="オイラー方程式(1755 年執筆, E226)。"),
        dict(key="navier1827", kind="article", level="原論文", authors="C.-L. Navier", title="Mémoire sur les lois du mouvement des fluides",
             journal="Mémoires de l'Académie Royale des Sciences de l'Institut de France", volume="6", pages="389–440", year=1827,
             note="1822 年に学士院で発表(巻の日付は 1823 年)。粘性流体の方程式。"),
        dict(key="stokes1880", kind="book", level="原論文", authors="G. G. Stokes", title="On the theories of the internal friction of fluids in motion (1845), in: Mathematical and Physical Papers, Vol. 1, pp. 75–129",
             publisher="Cambridge University Press", year=1880, note="粘性流体の方程式の導出(1845 年の論文の再録)。"),
        dict(key="reynolds1883", kind="article", level="原論文", authors="O. Reynolds",
             title="An experimental investigation of the circumstances which determine whether the motion of water shall be direct or sinuous, and of the law of resistance in parallel channels",
             journal="Phil. Trans. R. Soc. Lond.", volume="174", pages="935–982", year=1883, url="https://doi.org/10.1098/rstl.1883.0029",
             note="層流と乱流の遷移(レイノルズ数)。"),
        dict(key="schrodinger1926", kind="article", level="原論文", authors="E. Schrödinger", title="Quantisierung als Eigenwertproblem",
             journal="Ann. Phys.", volume="384", pages="361–376", year=1926, url="https://doi.org/10.1002/andp.19263840404",
             note="シュレディンガー方程式(固有値問題としての量子化)。"),
        dict(key="born1926", kind="article", level="原論文", authors="M. Born", title="Zur Quantenmechanik der Stoßvorgänge",
             journal="Z. Phys.", volume="37", pages="863–867", year=1926, url="https://doi.org/10.1007/BF01397477", note="波動関数の確率解釈。"),
        dict(key="shockley1949", kind="article", level="原論文", authors="W. Shockley", title="The theory of p-n junctions in semiconductors and p-n junction transistors",
             journal="Bell Syst. Tech. J.", volume="28", pages="435–489", year=1949, note="pn 接合とダイオードの電流の理論。"),
        dict(key="vanroosbroeck1950", kind="article", level="原論文", authors="W. van Roosbroeck",
             title="Theory of the flow of electrons and holes in germanium and other semiconductors", journal="Bell Syst. Tech. J.",
             volume="29", pages="560–607", year=1950, url="https://doi.org/10.1002/j.1538-7305.1950.tb03653.x", note="ドリフト拡散方程式の基礎方程式系。"),
        dict(key="wilmott1995", kind="book", level="入門", authors="P. Wilmott, S. Howison, J. Dewynne",
             title="The Mathematics of Financial Derivatives: A Student Introduction", publisher="Cambridge University Press", year=1995,
             isbn="978-0-521-49789-3", note="ブラック・ショールズ方程式と, 熱方程式への変換(英語)。"),
        dict(key="bachelier1900", kind="article", level="原論文", authors="L. Bachelier", title="Théorie de la spéculation",
             journal="Ann. Sci. École Norm. Sup. (3)", volume="17", pages="21–86", year=1900, url="https://doi.org/10.24033/asens.476",
             note="株価をブラウン運動でモデル化した最初の論文。"),
        dict(key="ito1944", kind="article", level="原論文", authors="K. Itô", title="Stochastic integral", journal="Proc. Imp. Acad. Tokyo",
             volume="20", pages="519–524", year=1944, url="https://doi.org/10.3792/pia/1195572786", note="伊藤積分(確率積分)。"),
        dict(key="ito1951", kind="article", level="原論文", authors="K. Itô", title="On a formula concerning stochastic differentials",
             journal="Nagoya Math. J.", volume="3", pages="55–65", year=1951, note="伊藤の公式。"),
        dict(key="blackscholes1973", kind="article", level="原論文", authors="F. Black, M. Scholes", title="The pricing of options and corporate liabilities",
             journal="J. Polit. Econ.", volume="81", pages="637–654", year=1973, url="https://doi.org/10.1086/260062", note="ブラック・ショールズ方程式と価格式。"),
        dict(key="merton1973", kind="article", level="原論文", authors="R. C. Merton", title="Theory of rational option pricing",
             journal="Bell J. Econ. Manag. Sci.", volume="4", pages="141–183", year=1973, url="https://doi.org/10.2307/3003143", note="オプション価格理論の厳密化と拡張。"),
        dict(key="crr1979", kind="article", level="原論文", authors="J. C. Cox, S. A. Ross, M. Rubinstein", title="Option pricing: A simplified approach",
             journal="J. Financ. Econ.", volume="7", pages="229–263", year=1979, url="https://doi.org/10.1016/0304-405X(79)90015-1", note="二項モデル。"),
        dict(key="schwartz1945", kind="article", level="原論文", authors="L. Schwartz",
             title="Généralisation de la notion de fonction, de dérivation, de transformation de Fourier et applications mathématiques et physiques",
             journal="Annales de l'Université de Grenoble", volume="21", pages="57–74", year=1945,
             url="https://numdam.org/item/AUG_1945__21__57_0/", note="超関数(distribution)を導入した論文。"),
        dict(key="schwartz1950", kind="book", level="発展", authors="L. Schwartz", title="Théorie des distributions, Tomes I, II",
             publisher="Hermann, Paris", year=1950, note="超関数の理論の基本文献(第 I 巻 1950 年, 第 II 巻 1951 年)。"),
        dict(key="dirac1927", kind="article", level="原論文", authors="P. A. M. Dirac", title="The physical interpretation of the quantum dynamics",
             journal="Proc. R. Soc. Lond. A", volume="113", pages="621–641", year=1927, note="デルタ関数を量子力学に導入。"),
        dict(key="sobolev1936", kind="article", level="原論文", authors="S. L. Sobolev",
             title="Méthode nouvelle à résoudre le problème de Cauchy pour les équations linéaires hyperboliques normales",
             journal="Mat. Sb.", volume="1(43)", pages="39–72", year=1936, url="https://mathnet.ru/eng/sm5358", note="一般化された解(超関数の先がけ)。"),
        dict(key="crank1975", kind="book", level="応用", authors="J. Crank", title="The Mathematics of Diffusion, 2nd ed.",
             publisher="Oxford University Press", year=1975, note="拡散方程式の解法と化学・材料への応用(英語)。"),
        dict(key="fourier1822", kind="book", level="原論文", authors="J. Fourier", title="Théorie analytique de la chaleur",
             publisher="Firmin Didot", year=1822, note="熱伝導方程式とフーリエ級数の出発点(フランス語)。"),
    ],
    "⑦ 特殊関数": [
        dict(key="inui1962", kind="book", level="発展", authors="犬井鉄郎", title="特殊函数(岩波全書 252)",
             publisher="岩波書店", year=1962, note="ガンマ関数・ベッセル関数などの古典的な教科書。"),
        dict(key="aar1999", kind="book", level="発展", authors="G. E. Andrews, R. Askey, R. Roy", title="Special Functions",
             publisher="Cambridge University Press", year=1999, note="特殊関数の標準的な教科書(英語)。"),
        dict(key="nist2010", kind="book", level="資料", authors="F. W. J. Olver, D. W. Lozier, R. F. Boisvert, C. W. Clark (eds.)",
             title="NIST Handbook of Mathematical Functions", publisher="Cambridge University Press", year=2010,
             url="https://dlmf.nist.gov/", note="公式集。Web 版(DLMF)は無料で使え, 更新されている(英語)。"),
        dict(key="euler1772", kind="article", level="原論文", authors="L. Euler",
             title="Evolutio formulae integralis ∫x^{f−1}dx(lx)^{m/n} integratione a valore x=0 ad x=1 extensa(E421)",
             journal="Novi Commentarii academiae scientiarum Petropolitanae", volume="", pages="", year=1772, note="§43 に相補公式(ラテン語)。"),
        dict(key="euler1794", kind="article", level="原論文", authors="L. Euler",
             title="De valoribus integralium a termino variabilis x=0 usque ad x=∞ extensorum",
             journal="Institutiones calculi integralis", volume="4", pages="337–345", year=1794,
             url="https://arxiv.org/abs/0705.4640", note="1781 年に発表。英訳へのリンク(ラテン語の原文の英訳)。"),
        dict(key="davis1959", kind="article", level="発展", authors="P. J. Davis",
             title="Leonhard Euler's integral: a historical profile of the gamma function",
             journal="Amer. Math. Monthly", volume="66", pages="849–869", year=1959, note="ガンマ関数の歴史の解説(1963 年ショーヴネ賞)。"),
        dict(key="euler1740", kind="article", level="原論文", authors="L. Euler", title="De summis serierum reciprocarum(E41)",
             journal="Commentarii academiae scientiarum Petropolitanae", volume="7", pages="123–134", year=1740,
             url="https://arxiv.org/abs/math/0506415", note="1735 年にアカデミーで発表。バーゼル問題の解決。英訳へのリンク。"),
        dict(key="abel1826", kind="article", level="原論文", authors="N. H. Abel", title="Auflösung einer mechanischen Aufgabe",
             journal="J. Reine Angew. Math.", volume="1", pages="153–157", year=1826, doi="10.1515/crll.1826.1.153",
             note="等時曲線の問題を一般化したアーベル積分方程式の解法(ドイツ語)。"),
        dict(key="podlubny2017", kind="article", level="発展", authors="I. Podlubny, R. L. Magin, I. Trymorush",
             title="Niels Henrik Abel and the birth of fractional calculus", journal="Fract. Calc. Appl. Anal.", volume="20",
             pages="1068–1075", year=2017, doi="10.1515/fca-2017-0057", url="https://arxiv.org/abs/1802.05441",
             note="アーベルの 1823 年・1826 年の論文の解説(英訳は arXiv 版の付録)。"),
        dict(key="ross1977", kind="article", level="発展", authors="B. Ross", title="The development of fractional calculus 1695–1900",
             journal="Historia Mathematica", volume="4", pages="75–89", year=1977, doi="10.1016/0315-0860(77)90039-8",
             note="分数階の微分・積分の歴史。"),
        dict(key="samko1993", kind="book", level="発展", authors="S. G. Samko, A. A. Kilbas, O. I. Marichev",
             title="Fractional Integrals and Derivatives: Theory and Applications", publisher="Gordon and Breach", year=1993,
             isbn="978-2-88124-864-1", note="分数階積分の標準的な専門書(英語)。"),
        dict(key="szego1939", kind="book", level="発展", authors="G. Szegő", title="Orthogonal Polynomials (AMS Colloquium Publications 23)",
             publisher="American Mathematical Society", year=1939, isbn="978-0-8218-1023-1", note="直交多項式の古典的な教科書(英語)。"),
        dict(key="frobenius1873", kind="article", level="原論文", authors="G. Frobenius", title="Ueber die Integration der linearen Differentialgleichungen durch Reihen",
             journal="J. Reine Angew. Math.", volume="76", pages="214–235", year=1873, note="確定特異点のまわりの級数解(フロベニウスの方法)。"),
        dict(key="rodrigues1816", kind="article", level="原論文", authors="O. Rodrigues", title="Mémoire sur l'attraction des sphéroïdes",
             journal="Correspondance sur l'École Impériale Polytechnique", volume="3", pages="361–385", year=1816, note="ルジャンドル多項式のロドリゲスの公式。"),
        dict(key="hermite1864", kind="article", level="原論文", authors="C. Hermite", title="Sur un nouveau développement en série des fonctions",
             journal="C. R. Acad. Sci. Paris", volume="58", pages="93–100, 266–273", year=1864, note="エルミート多項式による関数の展開。"),
        dict(key="laguerre1879", kind="article", level="原論文", authors="E. Laguerre", title="Sur l'intégrale ∫_x^∞ e^{−x} dx/x",
             journal="Bull. Soc. Math. France", volume="7", pages="72–81", year=1879, url="https://www.numdam.org/item/BSMF_1879__7__72_1",
             note="ラゲール多項式と直交性(連分数による積分の近似から)。"),
        dict(key="walsh1923", kind="article", level="原論文", authors="J. L. Walsh", title="A closed set of normal orthogonal functions",
             journal="Amer. J. Math.", volume="45", pages="5–24", year=1923, note="ウォルシュ関数系を導入した論文。"),
        dict(key="masonhandscomb2002", kind="book", level="発展", authors="J. C. Mason, D. C. Handscomb", title="Chebyshev Polynomials",
             publisher="Chapman & Hall/CRC", year=2002, isbn="978-0-8493-0355-5", note="チェビシェフ多項式の教科書。べき級数の打ち切り(経済化)も扱う(英語)。"),
        dict(key="guy1960", kind="article", level="原論文", authors="D. L. Guy", title="Hankel multiplier transformations and weighted p-norms",
             journal="Trans. Amer. Math. Soc.", volume="95", pages="137–189", year=1960, doi="10.1090/S0002-9947-1960-0120506-1",
             note="ハンケル変換の移植(transplantation)の先がけ。"),
        dict(key="askeywainger1966", kind="article", level="原論文", authors="R. Askey, S. Wainger", title="A transplantation theorem for ultraspherical coefficients",
             journal="Pacific J. Math.", volume="16", pages="393–405", year=1966, url="https://msp.org/pjm/1966/16-3/pjm-v16-n3-p02-p.pdf",
             note="超球(ゲーゲンバウアー)係数とフーリエ余弦係数の重みつき ℓ^p での移植定理。"),
        dict(key="askeywainger1966b", kind="article", level="原論文", authors="R. Askey, S. Wainger", title="A transplantation theorem between ultraspherical series",
             journal="Illinois J. Math.", volume="10", pages="322–344", year=1966, doi="10.1215/ijm/1256055113", note="超球級数どうしの L^p での移植定理($0<\\lambda<1$)。"),
        dict(key="askey1967", kind="article", level="原論文", authors="R. Askey", title="A transplantation theorem for Jacobi coefficients",
             journal="Pacific J. Math.", volume="21", pages="393–404", year=1967, url="https://msp.org/pjm/1967/21-3/pjm-v21-n3-p01-p.pdf",
             note="ヤコビ係数への一般化。"),
        dict(key="muckenhoupt1986", kind="book", level="発展", authors="B. Muckenhoupt", title="Transplantation Theorems and Multiplier Theorems for Jacobi Series (Mem. Amer. Math. Soc. 64, no. 356)",
             publisher="American Mathematical Society", year=1986, isbn="0-8218-2418-X", note="ヤコビ級数の重みつき L^p での移植定理とマルチプライヤー定理。"),
        dict(key="pollard1947", kind="article", level="原論文", authors="H. Pollard", title="The mean convergence of orthogonal series. I",
             journal="Trans. Amer. Math. Soc.", volume="62", pages="387–403", year=1947, note="ルジャンドル級数が L^p(−1,1) で収束するのは 4/3 < p < 4。"),
        dict(key="newmanrudin1952", kind="article", level="原論文", authors="J. Newman, W. Rudin", title="Mean convergence of orthogonal series",
             journal="Proc. Amer. Math. Soc.", volume="3", pages="219–222", year=1952, doi="10.1090/S0002-9939-1952-0047811-2",
             note="ポラードの条件が必要でもあることを示した。"),
        dict(key="muckenhoupt1972", kind="article", level="原論文", authors="B. Muckenhoupt", title="Weighted norm inequalities for the Hardy maximal function",
             journal="Trans. Amer. Math. Soc.", volume="165", pages="207–226", year=1972, doi="10.2307/1995882", note="A_p 条件(マッケンハウプト重み)。"),
        dict(key="hmw1973", kind="article", level="原論文", authors="R. Hunt, B. Muckenhoupt, R. Wheeden", title="Weighted norm inequalities for the conjugate function and Hilbert transform",
             journal="Trans. Amer. Math. Soc.", volume="176", pages="227–251", year=1973, doi="10.1090/S0002-9947-1973-0312139-8",
             note="共役関数・ヒルベルト変換が重みつき L^p で有界 ⇔ A_p。フーリエ級数の重みつき平均収束への応用。"),
    ],
    "🎓 編入試験対策": [
        dict(key="usui_ic", kind="web", level="資料", authors="碓氷軽井沢IC 数学教育研究所", title="理系大学3年編入学試験 数学問題", publisher="同研究所のホームページ",
             url="https://www.usuikaruizawaic.com/top.html",
             note="全国の大学の編入学試験の数学の問題を, 年度・分野・大学から探せるサイト。この部屋の「志望大学別」の出題の傾向をまとめるときに参考にした。"),
        dict(key="gunma_hen", kind="web", level="資料", authors="群馬工業高等専門学校 数学科, 碓氷軽井沢IC 数学教育研究所", title="大学編入学試験問題集(数学)",
             publisher="碓氷軽井沢IC 数学教育研究所のホームページで公開", url="https://www.usuikaruizawaic.com/top.html",
             note="編入学試験の数学の問題を, 基礎数学・線形代数・微分積分などの分野に分けた年度版の問題集(2011年版〜2026年版を参考にした。表紙の作成者の名前は, 年によって違う)。"),
        dict(key="usui2025", kind="book", level="入門", authors="碓氷久 ほか", title="大学編入のための数学問題集 改訂版",
             publisher="大日本図書", year=2025, isbn="978-4-477-03535-2",
             note="高専の数学をひととおり学んだ人のための問題集。例題が多く, 解答がくわしいので, はじめの1冊に向く。"),
        dict(key="sakurai_nyumon", kind="book", level="入門", authors="桜井基晴", title="編入数学入門 講義と演習",
             publisher="金子書房", year=2021, isbn="978-4-7608-9223-5",
             note="数列・三角関数・微分積分・ベクトル・確率などの基礎を, 編入試験にむけて固め直す本。"),
        dict(key="sakurai_tettei", kind="book", level="入門", authors="桜井基晴", title="編入数学徹底研究 頻出問題と過去問題の演習",
             publisher="金子書房", year=2020, isbn="978-4-7608-9221-1",
             note="微分積分・線形代数・応用数学・確率の全体を1冊で学べる。"),
        dict(key="sakurai_bibun", kind="book", level="発展", authors="桜井基晴", title="編入の微分積分 徹底研究 基本事項の整理と問題演習",
             publisher="金子書房", year=2021, isbn="978-4-7608-9225-9", note="微分積分だけをくわしく学ぶ本。重要な公式の証明ものっている。"),
        dict(key="sakurai_senkei", kind="book", level="発展", authors="桜井基晴", title="編入の線形代数 徹底研究 基本事項の整理と問題演習",
             publisher="金子書房", year=2021, isbn="978-4-7608-9224-2", note="線形代数だけをくわしく学ぶ本。行の基本変形から始まり, 章末に過去問の研究がある。"),
        dict(key="hayashi2013", kind="book", level="発展", authors="林義実, 小谷泰介", title="大学編入試験問題 数学/徹底演習(第3版)",
             publisher="森北出版", year=2013, isbn="978-4-627-04873-7",
             note="全国の大学の編入試験問題を, 微分から確率までの11章に分けた問題集。項目ごとに要点と例題がある。"),
        dict(key="sakurai_kakomon", kind="book", level="発展", authors="桜井基晴", title="編入数学過去問特訓 入試問題による徹底演習",
             publisher="金子書房", isbn="978-4-7608-9222-8", note="過去問を使った実戦的な演習書。ほかの本で基礎を固めた後に使う。"),
        dict(key="sakurai_oyo", kind="book", level="発展", authors="桜井基晴", title="大学院・大学編入のための応用数学 基本事項の整理と問題演習および入試問題研究",
             publisher="プレアデス出版", year=2022, isbn="978-4-910612-04-1",
             note="複素解析・フーリエ解析・ラプラス変換・ベクトル解析・偏微分方程式。応用数学が範囲に入る大学を受ける人むけ。"),
    ],
    "応用(学科別)": [
        dict(key="denhartog1985", kind="book", level="応用", authors="J. P. Den Hartog", title="Mechanical Vibrations",
             publisher="Dover", year=1985, note="【機械】機械振動の古典。共振・振動の絶縁(英語)。"),
        dict(key="oppenheim1997", kind="book", level="応用", authors="A. V. Oppenheim, A. S. Willsky, S. H. Nawab",
             title="Signals and Systems, 2nd ed.", publisher="Prentice Hall", year=1997,
             note="【電気電子】信号とシステム。フーリエ変換・ラプラス変換・サンプリング(英語)。"),
        dict(key="chopra2017", kind="book", level="応用", authors="A. K. Chopra", title="Dynamics of Structures: Theory and Applications to Earthquake Engineering, 5th ed.",
             publisher="Pearson", year=2017, isbn="978-0-13-455512-6", note="【都市】構造物の振動と地震応答・応答スペクトル(英語)。"),
        dict(key="pugh2014", kind="book", level="応用", authors="D. Pugh, P. Woodworth", title="Sea-Level Science: Understanding Tides, Surges, Tsunamis and Mean Sea-Level Changes",
             publisher="Cambridge University Press", year=2014, note="【都市】潮汐の調和解析を含む海面水位の教科書(英語)。"),
        dict(key="keeler2010", kind="book", level="応用", authors="J. Keeler", title="Understanding NMR Spectroscopy, 2nd ed.",
             publisher="Wiley", year=2010, note="【化学】FT-NMR のしくみ(FID とフーリエ変換)(英語)。"),
        dict(key="griffiths2007", kind="book", level="応用", authors="P. R. Griffiths, J. A. de Haseth", title="Fourier Transform Infrared Spectrometry, 2nd ed.",
             publisher="Wiley", year=2007, note="【化学】FT-IR の原理と応用(英語)。"),
    ],
}

LEVELS = ["教科書", "入門", "発展", "応用", "原論文", "資料"]


def is_ja(s):
    return bool(re.search(r"[぀-ヿ一-鿿]", s))


def fmt(r):
    """数学IB の参考文献の書き方に近い形:和書は『』, 洋書はイタリック, 論文は「」/ 引用符"""
    if r["kind"] == "article":
        t = f"「{r['title']}」" if is_ja(r["title"]) else f"“{r['title']}”"
        vol = f" **{r['volume']}**" if r.get("volume") else ""
        s = f"{r['authors']}, {t}, *{r['journal']}*{vol} ({r['year']})" + (f", {r['pages']}." if r.get("pages") else ".")
    elif r["kind"] == "web":
        s = f"{r['authors']}, *{r['title']}*, {r['publisher']}."
    elif is_ja(r["title"]):
        s = f"{r['authors']}『{r['title']}』{r['publisher']}" + (f", {r['year']}." if r.get("year") else ".")
    else:
        s = f"{r['authors']}, *{r['title']}*, {r['publisher']}, {r['year']}."
    if r.get("isbn"):
        s += f" ISBN {r['isbn']}"
    if r.get("url"):
        s += f" [リンク]({r['url']})"
    elif r.get("doi"):
        s += f" [DOI](https://doi.org/{r['doi']})"
    return s


def bib_authors(a):
    """「A, B, C」→「A and B and C」。括弧の中(訳者・eds.)は別に返す"""
    m = re.search(r"[((](.+?)[))]\s*$", a)
    extra = m.group(1) if m else ""
    a = a[:m.start()].strip() if m else a
    return " and ".join(x.strip() for x in a.split(",")), extra


def bibtex(refs):
    out = []
    for r in refs:
        auth, extra = bib_authors(r["authors"])
        if r["kind"] == "article":
            f = dict(author=auth, title=r["title"], journal=r["journal"], volume=r["volume"],
                     pages=r["pages"].replace("–", "--"), year=r["year"])
            typ = "article"
        elif r["kind"] == "web":
            f = dict(author=auth, title=r["title"], howpublished=r["publisher"])
            if r.get("year"):
                f["year"] = r["year"]
            typ = "misc"
        else:
            f = {("editor" if extra == "eds." else "author"): auth, "title": r["title"], "publisher": r["publisher"],
                 **({"year": r["year"]} if r.get("year") else {})}
            typ = "book"
        if r.get("isbn"):
            f["isbn"] = r["isbn"]
        if not f.get("pages", True):
            del f["pages"]
        if not f.get("volume", True):
            del f["volume"]
        if r.get("doi"):
            f["doi"] = r["doi"]
        if r.get("url"):
            f["url"] = r["url"]
        f["note"] = (extra + "。" if extra and extra != "eds." else "") + r["note"]
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in f.items())
        out.append(f"@{typ}{{{r['key']},\n{body}\n}}")
    return "\n\n".join(out) + "\n"


def all_refs():
    return [r for rs in REFS.values() for r in rs]


def section(field):
    def tab():
        st.caption("書誌情報は 2026 年 11 月〜12 月に国立国会図書館サーチ・CiNii・出版社のページなどで確認しました。"
                   "ISBN は確認できたものだけ載せています。版が新しくなっている場合があります。")
        rs = REFS[field]
        for lv in LEVELS:
            items = [r for r in rs if r["level"] == lv]
            if not items:
                continue
            st.markdown(f"**{lv}**")
            st.markdown("\n".join(f"- {fmt(r)}  \n  {r['note']}" for r in items))
        st.download_button(f"この分野の BibTeX(.bib)をダウンロード", bibtex(rs), file_name="refs_" + field.split()[-1] + ".bib",
                           mime="text/plain", key=f"bib_{field}")
    return tab


def tab_all_bib():
    st.markdown("すべての分野の文献を1つの BibTeX ファイルにまとめたもの。LaTeX で `\\bibliography{refs}` として使えます"
                "(和文の文献は pBibTeX/upBibTeX を使ってください)。")
    rs = all_refs()
    st.write(f"{len(rs)} 件")
    st.download_button("すべての BibTeX(refs.bib)をダウンロード", bibtex(rs), file_name="refs.bib", mime="text/plain", key="bib_all")
    with st.expander("BibTeX を表示"):
        st.code(bibtex(rs), language="bibtex")


SECTIONS = [(f, section(f)) for f in REFS] + [("BibTeX(まとめ)", tab_all_bib)]
