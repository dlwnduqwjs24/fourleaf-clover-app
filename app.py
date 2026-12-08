"""네잎클로버 — AI 활용 체험 플랫폼 (창의융합프로젝트 기말)
실행: streamlit run app.py
"""
import streamlit as st

from core import state

st.set_page_config(page_title="네잎클로버 · AI로 나만의 맞춤형 대학", page_icon="🍀", layout="wide",
                   initial_sidebar_state="collapsed")
state.init()
st.logo("assets/logo.svg", size="large")

pages = {
    "체험관": [
        st.Page("views/home.py", title="체험관", icon="🍀", default=True, url_path="home"),
        st.Page("views/hub.py", title="맞춤형 대학", icon="🏫", url_path="university"),
    ],
    "교수진": [
        st.Page("views/advisor.py", title="Advisor · 지도교수", icon="🧭", url_path="advisor"),
        st.Page("views/librarian.py", title="Librarian · 자료 큐레이터", icon="📚", url_path="librarian"),
        st.Page("views/tutor.py", title="Tutor · 개인 튜터", icon="💬", url_path="tutor"),
        st.Page("views/examiner.py", title="Examiner · 시험관", icon="📝", url_path="examiner"),
        st.Page("views/roommate.py", title="Roommate · 룸메이트", icon="🛋️", url_path="roommate"),
    ],
    "가져가기": [
        st.Page("views/takehome.py", title="내 환경으로 가져가기", icon="📦", url_path="takehome"),
    ],
}

st.navigation(pages, position="top").run()
