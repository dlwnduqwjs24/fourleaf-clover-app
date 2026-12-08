import streamlit as st

from core import data, ui

ui.setup("맞춤형 대학")

t = data.topic()
r = data.roles()

st.title("🏫 AI로 나만의 맞춤형 대학 만들기")
st.markdown(f"**과목:** {t['title']}  ·  {t['subtitle']}")

with st.container(border=True):
    st.markdown("**이런 분을 위해 만들었어요**")
    st.write(
        "주식을 막 시작한 대학생. 뉴스에서 '금리 동결', '환율 급등'이 나오면 주가가 왜 그렇게 움직이는지 모르겠다. "
        "AI에게 물어봐도 설명만 길고 남는 게 없다."
    )

st.markdown("### 다섯 명의 교수진")
st.markdown(f'<p class="clover-muted">{r["combo_message"]}</p>', unsafe_allow_html=True)
st.caption("어느 역할부터 써도 괜찮아요. 처음이라면 Advisor부터 시작하는 걸 추천해요.")

page_of = {
    "advisor": "views/advisor.py", "librarian": "views/librarian.py", "tutor": "views/tutor.py",
    "examiner": "views/examiner.py", "roommate": "views/roommate.py",
}

roles = r["roles"]
rows = [roles[:3], roles[3:]]
for row in rows:
    cols = st.columns(3)
    for col, role in zip(cols, row):
        with col, st.container(border=True):
            badges = ""
            if role["key"] == "advisor":
                badges += ui.tag("추천 시작점")
            if role["status"] != "ready":
                badges += ui.tag("준비 중", "gray")
            if badges:
                st.markdown(badges, unsafe_allow_html=True)
            st.markdown(f"##### {role['icon']} {role['name']}")
            st.caption(role["ko"])
            st.write(role["one_line"])
            with st.expander("이 방식이 좋은 이유"):
                st.write(role["why_good"])
                st.markdown(f"**얻는 것:** {role['you_get']}")
            if st.button(
                "시작하기" if role["status"] == "ready" else "미리 보기",
                key=f"go_{role['key']}",
                type="primary" if role["key"] == "advisor" else "secondary",
                use_container_width=True,
            ):
                st.switch_page(page_of[role["key"]])
