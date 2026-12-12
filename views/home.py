"""체험관 첫 화면: 관심 분야부터 고른다 → views/category.py(분야별 체험 목록)."""
import streamlit as st

from core import blocks, ui

ui.setup("체험관", tools="footer")
blocks.css()

st.markdown('<div class="pg-h1">요즘 어떤 일에 AI가 필요하세요?</div>'
            '<p class="pg-lead">분야를 고르면, 그 일에 맞는 AI 활용 체험을 보여 드려요. '
            '아래 연한 글씨는 분야마다 준비하고 있는 체험이에요.</p>', unsafe_allow_html=True)
blocks.category_cards("ex", per_row=3, big=True)

ui.footer()
