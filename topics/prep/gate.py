"""編入試験対策室の入口:学生に伝えるパスワードを確かめる

設定は Streamlit の Secrets に置く(コードやコメントに実際の値を書かない)。

    prep_password = "(学生に伝えるパスワード)"
    prep_form_url = "(志望校アンケートの URL)"

続けて間違えたときは, しばらく入力を受け付けない。アプリ全体の失敗の回数は st.cache_resource に置き, 新しいタブを開いても数え直しにならない。
"""
import functools
import hmac
import threading
import time

import streamlit as st

SESSION_MAX_FAIL = 10       # 1つのセッションで続けて間違えてよい回数
SESSION_LOCK_MIN = 5        # その後, 入力を受け付けない時間(分)
GLOBAL_WINDOW_MIN = 60      # アプリ全体の失敗を数える時間幅(分)
GLOBAL_MAX_FAIL = 100       # その時間内のアプリ全体の失敗の上限(教室でいっせいに入力しても届かない数にする)
GLOBAL_LOCK_MIN = 10        # 上限を超えたら, 全員の入力を受け付けない時間(分)


def secret(name):
    try:
        return str(st.secrets.get(name, "") or "").strip()
    except Exception:
        return ""


@st.cache_resource
def shared():
    return {"lock": threading.Lock(), "fails": [], "until": 0.0}


def lock_left(t):
    """入力できるようになるまでの秒数"""
    return max(shared()["until"], st.session_state.get("prep_until", 0.0)) - t


def check(given, pw, t=None):
    """パスワードを確かめる。成功なら True。失敗は記録し, 上限を超えたらロックする"""
    t = time.time() if t is None else t
    ss, sh = st.session_state, shared()
    if not pw or lock_left(t) > 0:
        return False
    if hmac.compare_digest(str(given).strip().encode(), pw.encode()):
        ss["prep_ok"], ss["prep_fail"] = pw, 0
        return True
    ss["prep_fail"] = ss.get("prep_fail", 0) + 1
    if ss["prep_fail"] >= SESSION_MAX_FAIL:
        ss["prep_until"], ss["prep_fail"] = t + SESSION_LOCK_MIN * 60, 0
    with sh["lock"]:
        sh["fails"] = [f for f in sh["fails"] if t - f < GLOBAL_WINDOW_MIN * 60] + [t]
        if len(sh["fails"]) >= GLOBAL_MAX_FAIL:
            sh["until"], sh["fails"] = t + GLOBAL_LOCK_MIN * 60, []
    return False


def is_open():
    """入室していれば True。していなければパスワードの欄を出して False"""
    pw = secret("prep_password")
    if not pw:
        st.info("この部屋は準備中です。")
        return False
    if st.session_state.get("prep_ok") == pw:          # パスワードを変えたら, 入り直しになる
        return True
    st.markdown("編入試験対策室は, 大学編入をめざす学生のためのページです。授業で伝えたパスワードを入力してください。")
    if lock_left(time.time()) <= 0:
        with st.form("prep_form", clear_on_submit=True):
            given = st.text_input("パスワード", type="password", key="prep_pw")
            sent = st.form_submit_button("入室する")
        if not (sent and given):
            return False
        if check(given, pw):
            st.rerun()
            return True
    left = lock_left(time.time())
    if left > 0:
        st.error(f"パスワードを続けて間違えたため, あと {int(left // 60) + 1} 分は入力できません。")
    else:
        st.error("パスワードが違います。")
    return False


def locked(page):
    """入室した人にだけ page を見せる"""
    @functools.wraps(page)
    def run():
        if is_open():
            page()
    return run
