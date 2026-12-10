"""의견 보내기: 언제든 앱 개선 의견을 남기는 곳 (맨 아래 링크로 들어옴)"""
import streamlit as st

from core import feedback, ui

ui.setup("의견 보내기", tools="footer")
st.markdown("# 💬 의견 보내기")
st.markdown('<div class="clover-muted">불편했던 점, 있었으면 하는 기능, 무엇이든 좋아요. 네잎클로버를 고치는 데 그대로 써요.</div>',
            unsafe_allow_html=True)
st.write("")
feedback.form("의견 보내기")
ui.footer()
