"""공통 화면 요소와 스타일. 프로젝터에서도 읽히도록 글씨를 크게 잡는다."""
from __future__ import annotations

import streamlit as st

from core import llm, replay

CSS = """
<style>
html, body, [class*="css"] { font-size: 18px; }
h1 { font-size: 2.1rem !important; }
.block-container { padding-top: 2rem; max-width: 1100px; }
.clover-muted { color: #6b7280; font-size: 0.92rem; }
.clover-why { color: #6b7280; font-size: 0.9rem; margin-top: -0.4rem; margin-bottom: 0.6rem; }
.clover-tag { display:inline-block; padding: 2px 10px; border-radius: 999px;
              background:#ecfdf5; color:#047857; font-size:0.8rem; margin-right:6px; }
.clover-tag.gray { background:#f3f4f6; color:#6b7280; }
.clover-tag.amber { background:#fffbeb; color:#b45309; }
.clover-card { border:1px solid #e5e7eb; border-radius:14px; padding:18px 20px; margin-bottom:12px; background:#fff; }
.clover-progress { font-size:0.9rem; color:#047857; font-weight:600; }
</style>
"""


def setup(title: str) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    _sidebar()


def _sidebar() -> None:
    with st.sidebar:
        st.markdown("### 🍀 네잎클로버")
        st.caption("AI 활용법, 보지 말고 써보세요")
        st.divider()
        if llm.is_available():
            st.caption("AI 연결: ✅ 사용 가능")
        else:
            st.caption("AI 연결: ⚠️ API 키 없음 → 준비된 대체 응답으로 동작")
        st.toggle(
            "시연 모드 (리허설 응답 재생)",
            key="demo_mode",
            disabled=not replay.has_recording(),
            help="data/demo/recording.json 에 저장된 실제 AI 응답을 재생해요. 녹화가 없으면 꺼져 있어요.",
        )
        log = st.session_state.get("llm_log")
        if log:
            st.download_button(
                "이번 AI 응답 기록 내려받기",
                data=replay.export_json(),
                file_name="recording.json",
                mime="application/json",
                help="리허설에서 잘 나온 기록을 data/demo/recording.json 으로 저장하면 시연 모드에서 재생돼요.",
            )
        cards = st.session_state.get("setting_cards", [])
        if cards:
            st.divider()
            st.caption(f"📦 쌓인 설정 카드 {len(cards)}개 → '가져가기'에서 내 AI로 옮겨요")


def tag(text: str, kind: str = "") -> str:
    return f'<span class="clover-tag {kind}">{text}</span>'


def why(text: str) -> None:
    st.markdown(f'<div class="clover-why">💡 {text}</div>', unsafe_allow_html=True)


def ai_label() -> None:
    st.caption("🤖 AI 생성 결과예요. AI는 틀릴 수 있으니 이상하면 '다시 만들기'를 눌러 주세요.")
