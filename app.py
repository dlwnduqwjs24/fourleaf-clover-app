"""네잎클로버 — AI 활용 체험 플랫폼 (창의융합프로젝트 기말)
실행: streamlit run app.py
"""
import streamlit as st

from core import state

st.set_page_config(page_title="네잎클로버 · AI로 나만의 맞춤형 대학", page_icon="🍀", layout="wide")
state.init()

pages = {
    "네잎클로버": [
        st.Page("views/home.py", title="체험관", icon="🍀", default=True),
        st.Page("views/hub.py", title="맞춤형 대학 만들기", icon="🏫"),
    ],
    "다섯 명의 교수진": [
        st.Page("views/advisor.py", title="Advisor · 지도교수", icon="🧭"),
        st.Page("views/librarian.py", title="Librarian · 자료 큐레이터", icon="📚"),
        st.Page("views/tutor.py", title="Tutor · 개인 튜터", icon="💬"),
        st.Page("views/examiner.py", title="Examiner · 시험관", icon="📝"),
        st.Page("views/roommate.py", title="Roommate · 룸메이트", icon="🛋️"),
    ],
    "내 환경으로": [
        st.Page("views/takehome.py", title="가져가기", icon="📦"),
    ],
}

st.navigation(pages).run()
