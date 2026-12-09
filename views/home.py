import streamlit as st

from core import data, ui

ui.setup("체험관")

st.markdown(
    """<div class="clover-hero">
      <div class="eyebrow">AI 활용 체험 플랫폼 · 네잎클로버</div>
      <h1>AI 활용법,<br>보지 말고 써보세요</h1>
      <p>설정은 네잎클로버가 미리 해 두었어요. 고르고 답하기만 하면 좋은 AI 활용법을 직접 체험하고,<br>
      체험한 그대로 내 AI로 가져갈 수 있어요.</p>
    </div>""",
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
for col, (icon, title, body) in zip(
    (c1, c2, c3),
    [("⚡", "설정 없이 바로", "도구 가입, 프롬프트 작성 없이 웹에서 바로 써 봐요."),
     ("🧠", "왜 좋은지 알면서", "역할마다 이 방식이 좋은 이유와 얻는 것을 함께 보여줘요."),
     ("📦", "내 환경으로", "필요한 활용법만 골라, 내 AI에서 똑같이 쓰는 프롬프트와 설정을 받아 가요.")],
):
    with col, st.container(border=True):
        st.markdown(f"#### {icon} {title}")
        st.write(body)

st.markdown("### 어떤 분야를 체험할까요?")
category = st.segmented_control(
    "분야", ["학습", "일정 관리", "팀플", "공모전", "자기계발"], default="학습", key="home_category",
    label_visibility="collapsed",
)

if category != "학습":
    st.info(f"'{category}' 체험관은 준비 중이에요. 같은 '체험 → 내 환경으로 가져가기' 구조로 열릴 예정이에요.")
else:
    c1, c2, c3 = st.columns(3)
    with c1, st.container(border=True):
        st.markdown(ui.tag("추천") + ui.tag("약 20분", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🏫 AI로 나만의 맞춤형 대학 만들기")
        st.write("AI 다섯 명이 나만의 교수진이 돼요. 지도교수가 커리큘럼을 짜고, 튜터·시험관·룸메이트가 공부를 도와요.")
    with c2, st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🗒️ AI로 시험 요약 노트 만들기")
        st.write("강의 자료를 넣으면 시험용 요약 노트로 바꿔요.")
    with c3, st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### 🎤 AI와 발표 리허설하기")
        st.write("발표 대본을 읽으면 AI 청중이 질문해요.")

    st.markdown("### 어떤 과목으로 체험할까요?")
    st.caption("과목마다 공식 자료와 학습물을 미리 준비해 두었어요.")
    t = data.topic()
    s1, s2, s3 = st.columns(3)
    with s1, st.container(border=True):
        st.markdown(ui.tag("체험 가능"), unsafe_allow_html=True)
        st.markdown(f"#### 📈 {t['title']}")
        st.write(t["subtitle"])
        if st.button("이 과목으로 시작하기", type="primary", use_container_width=True):
            st.switch_page("views/hub.py")
    with s2, st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### ∫ 미적분학")
        st.write("극한부터 적분까지, 공대 1학년 필수 과목")
        st.button("준비 중", disabled=True, use_container_width=True, key="soon_calc")
    with s3, st.container(border=True):
        st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown("#### ⚛️ 일반물리학")
        st.write("역학과 전자기학의 핵심 개념")
        st.button("준비 중", disabled=True, use_container_width=True, key="soon_phys")

ui.footer()
