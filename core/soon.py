"""아직 만들지 않은 역할의 미리 보기 화면."""
import streamlit as st

from core import data, ui


def render(role_key: str) -> None:
    ui.setup(role_key, role=role_key)
    st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
    ui.why_box(role_key)
    if st.session_state.get("curriculum"):
        st.success("Advisor 커리큘럼이 있어요. 이 역할이 열리면 커리큘럼의 주차와 개념을 이어받아요.")
    if st.button("← 교수진으로 돌아가기"):
        st.switch_page("views/hub.py")
    ui.footer()
