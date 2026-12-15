"""네잎클로버 — AI 활용 체험 플랫폼 (창의융합프로젝트 기말)
실행: streamlit run app.py
"""
import sys
from pathlib import Path

import streamlit as st

# ---- 배포(git pull) 뒤 옛 모듈·캐시가 남는 문제 막기 (12/15)
# Streamlit Cloud는 푸시 후 프로세스를 다시 띄우지 않을 때가 있어서, 페이지는 새 코드인데
# core·librarian 같은 모듈은 옛 코드로 남아 KeyError가 났다. 코드·데이터 파일이 바뀌면 한 번 비우고 새로 읽는다.
_ROOT = Path(__file__).resolve().parent
_PKGS = ("core", "advisor", "tutor", "examiner", "roommate", "librarian", "generic", "quick")


def _code_stamp() -> float:
    best = 0.0
    for d in [_ROOT / p for p in _PKGS] + [_ROOT / "data", _ROOT / "static" / "librarian"]:
        for f in d.rglob("*"):
            if f.suffix in (".py", ".json"):
                best = max(best, f.stat().st_mtime)
    return best


_stamp = _code_stamp()
_seen = sys.__dict__.setdefault("_clover_code_stamp", {"stamp": None})   # 프로세스 전체에서 하나
if _seen["stamp"] != _stamp:
    st.cache_data.clear()
    for _name in [m for m in list(sys.modules) if m.split(".")[0] in _PKGS]:
        del sys.modules[_name]
    _seen["stamp"] = _stamp

from core import state  # noqa: E402  (위에서 옛 모듈을 비운 뒤에 불러온다)

st.set_page_config(page_title="네잎클로버 · AI 활용 체험관", page_icon="🍀", layout="wide",
                   initial_sidebar_state="collapsed")
state.init()
st.logo("assets/logo.svg", size="large")

# 맨 위 메뉴: 사이트 전체에 필요한 것만. 체험 안의 화면(맞춤형 대학, 다섯 역할)은 메뉴에 숨기고
# 체험관 → 맞춤형 대학 → 역할 순서로 '타고 들어가야' 보이게 한다. 체험 안에서는 진행 표시줄로 이동.
pages = [
    st.Page("views/landing.py", title="홈", icon=":material/home:", default=True, url_path="home"),
    st.Page("views/home.py", title="체험관", icon=":material/grid_view:", url_path="experiences"),
    st.Page("views/takehome.py", title="가져가기", icon=":material/inventory_2:", url_path="takehome"),
    st.Page("views/about.py", title="소개", icon=":material/info:", url_path="about"),
    st.Page("views/category.py", title="분야별 체험", icon=":material/category:", url_path="category",
            visibility="hidden"),
    st.Page("views/hub.py", title="AI로 나만의 맞춤형 대학 만들기", icon=":material/school:", url_path="university",
            visibility="hidden"),
    st.Page("views/quick.py", title="빠른 코스", icon=":material/bolt:", url_path="quick", visibility="hidden"),
    st.Page("views/diag.py", title="점검", url_path="diag", visibility="hidden"),
    st.Page("views/feedback.py", title="의견 보내기", icon=":material/chat:", url_path="feedback", visibility="hidden"),
    st.Page("views/advisor.py", title="Advisor · 지도교수", icon=":material/explore:", url_path="advisor",
            visibility="hidden"),
    st.Page("views/librarian.py", title="Librarian · 자료 큐레이터", icon=":material/local_library:",
            url_path="librarian", visibility="hidden"),
    st.Page("views/tutor.py", title="Tutor · 개인 튜터", icon=":material/forum:", url_path="tutor", visibility="hidden"),
    st.Page("views/examiner.py", title="Examiner · 시험관", icon=":material/assignment_turned_in:",
            url_path="examiner", visibility="hidden"),
    st.Page("views/roommate.py", title="Roommate · 룸메이트", icon=":material/weekend:", url_path="roommate",
            visibility="hidden"),
]

st.navigation(pages, position="top").run()
