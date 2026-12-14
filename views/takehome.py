"""가져가기: 가져갈 활용법을 체크하면, 체크한 것만 내 AI에서 똑같이 쓰는 법을 보여 준다."""
import streamlit as st

import re

from core import data, feedback, ui
from core import takehome as th

ui.setup("가져가기", tools="footer")
ui.steps("takehome")
ss = st.session_state
T = ui.TOKENS
I = ui.icon
st.markdown(f"""<style>
.th-eb {{ font-size:.8rem; font-weight:800; color:{T['primary']}; letter-spacing:.04em; margin-top:6px; }}
.th-h1 {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:2rem; font-weight:700; letter-spacing:-0.02em; margin:4px 0 6px; color:{T['text']}; }}
.th-lead {{ color:{T['muted']}; margin:0 0 18px; word-break: keep-all; }}
.th-steps {{ display:flex; gap:0; border:1px solid {T['border']}; border-radius:10px; overflow:hidden; margin-bottom:22px; }}
.th-steps div {{ flex:1; padding:12px 16px; font-size:.86rem; color:{T['muted']}; border-right:1px solid {T['border']}; word-break: keep-all; }}
.th-steps div:last-child {{ border-right:none; }}
.th-steps b {{ display:inline-flex; width:20px; height:20px; border-radius:50%; background:{T['primary_soft']}; color:{T['primary']};
  font-size:.72rem; align-items:center; justify-content:center; margin-right:6px; }}
.th-steps strong {{ color:{T['text']}; font-weight:700; }}
[class*="st-key-thc_"] {{ border:1px solid {T['border']}; border-radius:10px; padding:14px 14px 6px !important; background:#fff; }}
[class*="st-key-thc_on_"] {{ border-color:{T['primary']}66; background:{T['primary_soft']}55; }}
.thc {{ display:flex; flex-direction:column; gap:6px; }}
.thc .nm {{ font-weight:700; font-size:.98rem; color:{T['text']}; margin-top:4px; }}
.thc .ko {{ font-size:.78rem; color:{T['muted']}; margin-top:-4px; }}
.thc .st {{ font-size:.7rem; font-weight:700; border-radius:6px; padding:2px 8px; width:fit-content; }}
.thc .st.on {{ background:{T['primary']}; color:#fff; }}
.thc .st.off {{ background:{T['soft']}; color:{T['muted']}; }}
.th-flow {{ border:1px solid {T['border']}; border-radius:10px; padding:14px 18px; margin:4px 0 14px; }}
.th-flow .k {{ font-size:.78rem; font-weight:800; color:{T['primary']}; margin-bottom:6px; }}
.th-flow div.r {{ display:flex; gap:10px; padding:5px 0; font-size:.9rem; border-top:1px solid #F0F2F1; word-break: keep-all; }}
.th-flow div.r:first-of-type {{ border-top:none; }}
.th-flow div.r b {{ color:{T['primary']}; min-width:18px; }}
.th-sec-h {{ display:flex; gap:12px; align-items:center; margin-bottom:4px; }}
.th-sec-h .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.2rem; }}
.th-sec-h .tag {{ font-size:.72rem; font-weight:700; border-radius:6px; padding:2px 8px; }}
.th-where {{ font-size:.84rem; color:{T['muted']}; display:flex; gap:6px; align-items:center; margin-bottom:8px; }}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="th-eb">가져가기</div><div class="th-h1">체험한 방식을 내 AI로 이어 가요</div>'
            '<p class="th-lead">체험한 역할은 내 답이 채워진 버전이, 아직 안 한 역할은 [ ]만 바꿔 쓰는 기본판이 나와요.</p>'
            '<div class="th-steps"><div><b>1</b><strong>고르기</strong> · 이어 쓸 역할 체크</div>'
            '<div><b>2</b><strong>순서 확인</strong> · 어떤 순서로 쓰면 좋은지</div>'
            '<div><b>3</b><strong>붙여넣기</strong> · 복사해서 내 AI에</div></div>', unsafe_allow_html=True)

roles = {r["key"]: r for r in data.roles()["roles"]}
cards = ss.get("setting_cards", [])
tried = {c["role"] for c in cards}

# ------------------------------------------------------------------ 고르기
cols = st.columns(len(th.ROLE_ORDER), gap="small")
for col, key in zip(cols, th.ROLE_ORDER):
    r = roles[key]
    on = "on_" if key in tried else ""
    with col, st.container(key=f"thc_{on}{key}"):
        st.markdown(f'<div class="thc">{ui.role_badge(key, 36)}<div class="nm">{r["name"]}</div><div class="ko">{r["ko"]}</div>'
                    + ('<span class="st on">체험함</span>' if key in tried else '<span class="st off">기본판</span>') + '</div>',
                    unsafe_allow_html=True)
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


def _clean(t: str) -> str:
    """카드 제목 앞의 이모지를 뗀다"""
    return re.sub(r"^[^\w가-힣]+\s*", "", t)


# ------------------------------------------------------------------ 이어 쓰는 순서
if len(secs) > 1:
    flow = "".join(
        f'<div class="r"><b>{i}</b><span><strong>{_clean(s["title"]).split(" · ")[0]}</strong> — {th.FLOW[s["role"]]}</span></div>'
        for i, s in enumerate(secs, 1))
    st.markdown(f'<div class="th-flow"><div class="k">이렇게 이어 쓰면 좋아요</div>{flow}</div>', unsafe_allow_html=True)

c1, c2 = st.columns([3, 1.2])
c1.caption(th.TIP)
c2.download_button("고른 것 한 파일로 받기", th.to_markdown(secs), file_name="네잎클로버_가져가기.md",
                   mime="text/markdown", use_container_width=True, icon=":material/download:")

# ------------------------------------------------------------------ 역할별
for s in secs:
    with st.container(border=True):
        tag = (f'<span class="tag" style="background:{T["primary"]};color:#fff">내 체험이 반영된 버전</span>' if s["personal"]
               else f'<span class="tag" style="background:{T["soft"]};color:{T["muted"]}">기본판 · [ ]만 바꿔 쓰기</span>')
        st.markdown(f'<div class="th-sec-h">{ui.role_badge(s["role"], 34)}<span class="t">{_clean(s["title"])}</span>{tag}</div>'
                    f'<div class="th-where">{I("map-2", 15, T["muted"])}어디에 · {s["where"]}</div>', unsafe_allow_html=True)
        for it in s["items"]:
            st.markdown(f"**{it['label']}**")
            if it.get("where"):
                st.caption(f"어디에 · {it['where']}")
            st.code(it["text"], language=None, wrap_lines=True)

feedback.form("가져가기")
ui.footer()
