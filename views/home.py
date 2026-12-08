import streamlit as st

from core import data, ui

ui.setup("체험관")

st.title("🍀 네잎클로버 체험관")
st.markdown("#### AI 활용법, 보지 말고 써보세요")
st.markdown(
    '<p class="clover-muted">설정은 네잎클로버가 미리 해 두었어요. 고르고 답하기만 하면, '
    '좋은 AI 활용법을 직접 체험하고 내 환경으로 가져갈 수 있어요.</p>',
    unsafe_allow_html=True,
)

category = st.segmented_control(
    "분야", ["학습", "일정 관리", "팀플", "공모전", "자기계발"], default="학습", key="home_category"
)

if category != "학습":
    st.info(f"'{category}' 체험관은 준비 중이에요. 같은 '체험 → 내 환경으로 가져가기' 구조로 열릴 예정이에요.")
    st.stop()

st.markdown("### 학습 체험")
c1, c2, c3 = st.columns(3)
with c1:
    with st.container(border=True):
        st.markdown(ui.tag("추천") + ui.tag("약 20분", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🏫 AI로 나만의 맞춤형 대학 만들기")
        st.write("AI 다섯 명이 나만의 교수진이 돼요. 지도교수가 커리큘럼을 짜고, 튜터·시험관·룸메이트가 공부를 도와요.")
with c2:
    with st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🗒️ AI로 시험 요약 노트 만들기")
        st.write("강의 자료를 넣으면 시험용 요약 노트로 바꿔요.")
with c3:
    with st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🎤 AI와 발표 리허설하기")
        st.write("발표 대본을 읽으면 AI 청중이 질문해요.")

st.markdown("### 어떤 과목으로 체험할까요?")
st.caption("과목마다 공식 자료와 학습물을 미리 준비해 두었어요.")
t = data.topic()
s1, s2, s3 = st.columns(3)
with s1:
    with st.container(border=True):
        st.markdown(ui.tag("체험 가능"), unsafe_allow_html=True)
        st.markdown(f"#### 📈 {t['title']}")
        st.write(t["subtitle"])
        if st.button("이 과목으로 시작하기", type="primary", use_container_width=True):
            st.switch_page("views/hub.py")
with s2:
    with st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### ∫ 미적분학")
        st.write("극한부터 적분까지, 공대 1학년 필수 과목")
        st.button("준비 중", disabled=True, use_container_width=True, key="soon_calc")
with s3:
    with st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### ⚛️ 일반물리학")
        st.write("역학과 전자기학의 핵심 개념")
        st.button("준비 중", disabled=True, use_container_width=True, key="soon_phys")
