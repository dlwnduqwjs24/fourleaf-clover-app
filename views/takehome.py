"""가져가기: 체험에서 쓴 설정(프롬프트·규칙)을 모아 내 AI로 옮긴다."""
import streamlit as st

from core import ui

ui.setup("가져가기")
ui.steps("takehome")
st.markdown("# 📦 내 환경으로 가져가기")
st.markdown("#### 체험한 그대로, 내 AI에서 이어가요")

cards = st.session_state.get("setting_cards", [])
if not cards:
    st.info("아직 쌓인 설정 카드가 없어요. 역할을 체험하면 그 역할에 쓰인 프롬프트와 규칙이 여기에 모여요.")
    if st.button("교수진으로 가기", type="primary"):
        st.switch_page("views/hub.py")
    st.stop()

st.caption("코드 상자 오른쪽 위의 복사 버튼을 눌러, 평소 쓰는 AI(ChatGPT·Gemini·Claude 등)에 붙여 넣으면 돼요.")
for card in cards:
    with st.container(border=True):
        st.markdown(f"##### {card['title']}  <span class='clover-muted'>· {card['created']} 저장</span>",
                    unsafe_allow_html=True)
        for item in card["items"]:
            st.markdown(f"**{item['label']}**")
            st.code(item["text"], language=None)

ui.footer()
