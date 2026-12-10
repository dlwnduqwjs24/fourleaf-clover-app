import streamlit as st

from core import data, ui

ui.setup("맞춤형 대학")

t = data.topic()
r = data.roles()

st.markdown(
    f"""<div class="clover-hero" style="padding:34px 40px">
      <div class="eyebrow">학습 체험 · {t['title']}</div>
      <h1 style="font-size:2.1rem">🏫 AI로 나만의 맞춤형 대학 만들기</h1>
      <p>{r['combo_message']}</p>
    </div>""",
    unsafe_allow_html=True,
)
ui.steps("hub")

with st.container(border=True):
    qa, qb = st.columns([3.2, 1], vertical_alignment="center")
    qa.markdown("**⚡ 처음이라면 빠른 코스부터** · 주제 하나만 고르면, 다섯 교수진을 고르기만 하며 2~3분 만에 둘러봐요.")
    if qb.button("빠른 코스 시작", type="primary", use_container_width=True, key="hub_quick"):
        st.switch_page("views/quick.py")

st.markdown("### 과목")
st.caption("과목마다 공식 자료와 학습물을 미리 준비해 두었어요.")
s1, s2, s3 = st.columns(3)
for col, (icon, title, sub, ready) in zip(
    (s1, s2, s3),
    [("📈", t["title"].split(":")[0], t["subtitle"], True),
     ("∫", "미적분학", "극한부터 적분까지, 공대 1학년 필수 과목", False),
     ("⚛️", "일반물리학", "역학과 전자기학의 핵심 개념", False)],
):
    with col, st.container(border=True):
        st.markdown(ui.tag("✓ 지금 체험 중") if ready else ui.tag("준비 중", "gray"), unsafe_allow_html=True)
        st.markdown(f"##### {icon} {title}")
        st.markdown(f'<div class="clover-muted" style="min-height:2.9em">{sub}</div>', unsafe_allow_html=True)

with st.container(border=True):
    st.markdown("**이런 분을 위해 만들었어요**")
    st.write(
        "주식을 막 시작한 대학생. 뉴스에서 '금리 동결', '환율 급등'이 나오면 주가가 왜 그렇게 움직이는지 모르겠다. "
        "AI에게 물어봐도 설명만 길고 남는 게 없다."
    )

st.markdown("### 다섯 명의 교수진")
st.caption("어느 역할부터 써도 괜찮아요. 처음이라면 Advisor부터 시작하는 걸 추천해요.")

roles = r["roles"]
for row in (roles[:3], roles[3:]):
    cols = st.columns(3)
    for col, role in zip(cols, row):
        color = ui.ROLE_COLORS[role["key"]]
        with col, st.container(border=True):
            badges = ""
            if role["key"] == "advisor":
                badges += ui.tag("추천 시작점")
            if ui.role_done(role["key"]):
                badges += ui.tag("✓ 완료")
            if role["status"] != "ready":
                badges += ui.tag("준비 중", "gray")
            st.markdown(
                f'<div style="display:flex;gap:12px;align-items:center;margin-bottom:6px">'
                f'<div class="clover-role-icon" style="width:48px;height:48px;font-size:24px;background:{color}1A">{role["icon"]}</div>'
                f'<div><div style="font-weight:800;font-size:1.15rem">{role["name"]}</div>'
                f'<div class="clover-muted">{role["ko"]}</div></div></div>' + badges,
                unsafe_allow_html=True,
            )
            st.write(role["one_line"])
            if st.button("시작하기" if role["status"] == "ready" else "미리 보기", key=f"go_{role['key']}",
                         type="primary" if role["key"] == "advisor" else "secondary", use_container_width=True):
                st.switch_page(ui.ROLE_PAGES[role["key"]])

ui.footer()
