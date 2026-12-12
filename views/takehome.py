"""가져가기: 가져갈 활용법을 체크하면, 체크한 것만 내 AI에서 똑같이 쓰는 법을 보여 준다."""
import streamlit as st

from core import data, feedback, ui
from core import takehome as th

ui.setup("가져가기", tools="footer")
ui.steps("takehome")
ss = st.session_state
ui.dz_note("가져가기 화면 전체", "아직 기본 모양(이모지·기본 카드) · 다른 화면(체험관·맞춤형 대학)과 같은 스타일로 다듬기")
st.markdown("# 📦 내 환경으로 가져가기")
st.markdown("#### 필요한 활용법만 골라, 내 AI에서 이어 가요")
st.caption("체험한 역할은 내 답이 채워진 버전이, 아직 안 한 역할은 [ ]만 바꿔 쓰는 기본판이 나와요.")

roles = {r["key"]: r for r in data.roles()["roles"]}
cards = ss.get("setting_cards", [])
tried = {c["role"] for c in cards}

# ------------------------------------------------------------------ 고르기
cols = st.columns(len(th.ROLE_ORDER))
for col, key in zip(cols, th.ROLE_ORDER):
    r = roles[key]
    with col, st.container(border=True):
        st.markdown(f"**{r['icon']} {r['name']}**<br><span class='clover-muted'>{r['ko']}</span>",
                    unsafe_allow_html=True)
        st.markdown(ui.tag("✓ 체험함") if key in tried else ui.tag("기본판", "gray"), unsafe_allow_html=True)
        st.checkbox("가져가기", value=key in tried, key=f"th_{key}")

picked = [k for k in th.ROLE_ORDER if ss.get(f"th_{k}")]
if not picked:
    st.info("위에서 가져갈 활용법을 골라 주세요. 체험한 역할은 자동으로 체크돼요.")
    if not tried and st.button("맞춤형 대학으로 가서 체험하기", type="primary"):
        st.switch_page("views/hub.py")
    if tried:
        feedback.form("가져가기")
    ui.footer()
    st.stop()

secs = th.sections(picked, cards, roles)

# ------------------------------------------------------------------ 이어 쓰는 순서
if len(secs) > 1:
    flow = "".join(
        f'<div style="margin:4px 0"><b>{i}.</b> {s["title"].split(" · ")[0]} — {th.FLOW[s["role"]]}</div>'
        for i, s in enumerate(secs, 1))
    st.markdown(f'<div class="clover-callout">'
                f'<div class="eyebrow">이렇게 이어 쓰면 좋아요</div><div style="margin-top:8px">{flow}</div></div>',
                unsafe_allow_html=True)

c1, c2 = st.columns([3, 1.2])
c1.caption(f"💡 {th.TIP}")
c2.download_button("📥 고른 것 한 파일로 받기", th.to_markdown(secs), file_name="네잎클로버_가져가기.md",
                   mime="text/markdown", use_container_width=True)

# ------------------------------------------------------------------ 역할별
for s in secs:
    with st.container(border=True):
        st.markdown(f"### {s['title']}  "
                    + (ui.tag("내 체험이 반영된 버전") if s["personal"] else ui.tag("기본판 · [ ]만 바꿔 쓰기", "gray")),
                    unsafe_allow_html=True)
        st.markdown(f'<div class="clover-muted">📍 어디에: {s["where"]}</div>', unsafe_allow_html=True)
        for it in s["items"]:
            st.markdown(f"**{it['label']}**")
            if it.get("where"):
                st.caption(f"📍 {it['where']}")
            st.code(it["text"], language=None, wrap_lines=True)

feedback.form("가져가기")
ui.footer()
