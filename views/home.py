"""체험관 첫 화면: 플랫폼 소개 + 체험 목록(data/experiences.json)"""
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

st.markdown("### 🍀 체험관")
st.caption("체험마다 'AI 활용법을 직접 써 보기 → 내 환경으로 가져가기' 순서로 진행돼요.")

exps = data.experiences()
ready = [e for e in exps if e["status"] == "ready"]
soon = [e for e in exps if e["status"] != "ready"]

# 열려 있는 체험: 크게
roles = data.roles()["roles"]
for e in ready:
    with st.container(border=True):
        left, right = st.columns([2.4, 1], vertical_alignment="center")
        with left:
            st.markdown(ui.tag("추천") + (ui.tag(e["minutes"], "gray") if e.get("minutes") else "")
                        + "".join(ui.tag(t, "gray") for t in e.get("tags", [])), unsafe_allow_html=True)
            st.markdown(f"### {e['icon']} {e['title']}")
            st.write(e["one_line"])
            if e["key"] == "ai-university":
                chips = "".join(
                    f'<span class="clover-step" style="display:inline-flex;margin:0 6px 6px 0">{r["icon"]} {r["name"]} · {r["ko"]}</span>'
                    for r in roles)
                st.markdown(chips, unsafe_allow_html=True)
        with right:
            if e["key"] == "ai-university":
                if st.button("⚡ 빠른 코스 · 2~3분", key="exp_quick", type="primary", use_container_width=True):
                    st.switch_page("views/quick.py")
                st.caption("주제만 고르면 다섯 역할을 한 번에 맛볼 수 있어요")
                if st.button("직접 해보기 →", key=f"exp_{e['key']}", use_container_width=True):
                    st.switch_page(e["page"])
                st.caption("AI가 내 답을 읽고 그 자리에서 만들어요")
            elif st.button("체험 시작하기 →", key=f"exp_{e['key']}", type="primary", use_container_width=True):
                st.switch_page(e["page"])

# 준비 중인 체험: 칸만
for row in range(0, len(soon), 3):
    cols = st.columns(3)
    for col, e in zip(cols, soon[row:row + 3]):
        with col, st.container(border=True):
            st.markdown(ui.tag("준비 중", "gray"), unsafe_allow_html=True)
            st.markdown(f"#### {e['icon']} {e['title']}")
            st.markdown(f'<div class="clover-muted">{e["one_line"]}</div>', unsafe_allow_html=True)
            st.button("준비 중", key=f"exp_{e['key']}", disabled=True, use_container_width=True)

ui.footer()
