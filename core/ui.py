"""스타일 가이드 + 공통 화면 요소.

웹사이트처럼 보이게: 사이드바를 숨기고 상단 메뉴(app.py의 st.navigation(position="top"))로 화면을 전환한다.
색·글꼴·모서리 같은 값은 아래 TOKENS 한 곳에서만 바꾼다(Figma 스타일 가이드와 같은 값).
"""
from __future__ import annotations

import streamlit as st

from core import data, llm, replay

# ---------------------------------------------------------------- 스타일 토큰
TOKENS = {
    "primary": "#059669",      # 클로버 그린 (주요 버튼·강조)
    "primary_dark": "#065F46",
    "primary_soft": "#ECFDF5",
    "accent": "#F59E0B",       # 앰버 (AI가 만든 것 표시)
    "accent_soft": "#FFFBEB",
    "bg": "#F7FAF8",
    "card": "#FFFFFF",
    "border": "#E5E7EB",
    "text": "#111827",
    "muted": "#6B7280",
    "radius": "16px",
    "radius_sm": "10px",
}
ROLE_COLORS = {
    "advisor": "#2563EB", "librarian": "#7C3AED", "tutor": "#059669",
    "examiner": "#DC2626", "roommate": "#D97706", "takehome": "#0F766E",
}
ROLE_PAGES = {
    "advisor": "views/advisor.py", "librarian": "views/librarian.py", "tutor": "views/tutor.py",
    "examiner": "views/examiner.py", "roommate": "views/roommate.py", "takehome": "views/takehome.py",
}

T = TOKENS
CSS = f"""
<style>
@import url("https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css");
html, body, [class*="css"], .stMarkdown, button, input, textarea {{
  font-family: "Pretendard Variable", Pretendard, -apple-system, "Malgun Gothic", sans-serif !important;
}}
html, body {{ font-size: 17px; }}
.stApp {{ background: {T['bg']}; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
.block-container {{ padding-top: 4.2rem; padding-bottom: 3rem; max-width: 1120px; }}
h1, h2, h3, h4, h5 {{ letter-spacing: -0.02em; color: {T['text']}; }}

/* 카드: st.container(border=True) */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {T['card']}; border-radius: {T['radius']} !important; border-color: {T['border']} !important;
  box-shadow: 0 1px 2px rgba(16,24,40,.04);
}}
/* 버튼 */
.stButton > button, .stDownloadButton > button {{
  border-radius: {T['radius_sm']}; font-weight: 600; padding: .5rem 1.1rem;
}}
.stButton > button[kind="primary"] {{ background: {T['primary']}; border-color: {T['primary']}; }}
.stButton > button[kind="primary"]:hover {{ background: {T['primary_dark']}; border-color: {T['primary_dark']}; }}
/* 말풍선 */
[data-testid="stChatMessage"] {{ background: {T['card']}; border: 1px solid {T['border']}; border-radius: {T['radius']}; padding: .9rem 1rem; }}
/* 진행 막대 */
.stProgress > div > div > div > div {{ background: {T['primary']}; }}

.clover-muted {{ color: {T['muted']}; font-size: .92rem; }}
.clover-why {{ color: {T['muted']}; font-size: .9rem; margin: -.3rem 0 .6rem; }}
.clover-progress {{ font-size: .9rem; color: {T['primary']}; font-weight: 700; }}
.clover-tag {{ display:inline-block; padding: 3px 10px; border-radius: 999px; font-size: .78rem; font-weight: 600;
  background: {T['primary_soft']}; color: {T['primary_dark']}; margin: 0 6px 4px 0; }}
.clover-tag.gray {{ background: #F3F4F6; color: {T['muted']}; }}
.clover-tag.amber {{ background: {T['accent_soft']}; color: #B45309; }}

/* 히어로 */
.clover-hero {{ border-radius: 24px; padding: 44px 44px 40px; color: #fff; margin-bottom: 28px;
  background: radial-gradient(circle at 85% 20%, rgba(255,255,255,.18) 0, rgba(255,255,255,0) 40%),
              linear-gradient(135deg, #047857 0%, #059669 55%, #10B981 100%); }}
.clover-hero .eyebrow {{ font-size: .85rem; font-weight: 700; opacity: .85; letter-spacing: .04em; }}
.clover-hero h1 {{ color: #fff; font-size: 2.6rem; line-height: 1.2; margin: .4rem 0 .6rem; }}
.clover-hero p {{ font-size: 1.05rem; opacity: .92; margin: 0; }}

/* 역할 페이지 머리 */
.clover-role-head {{ display:flex; gap:18px; align-items:center; margin: 6px 0 18px; }}
.clover-role-icon {{ width:64px; height:64px; border-radius:18px; display:flex; align-items:center; justify-content:center;
  font-size: 32px; }}
.clover-role-head h1 {{ font-size: 2rem; margin: 0; padding: 0; }}
.clover-role-head .sub {{ color: {T['muted']}; margin-top: 2px; }}

/* 역할 진행 표시줄 */
.clover-steps {{ display:flex; gap:8px; flex-wrap: wrap; margin-bottom: 10px; }}
.clover-step {{ display:flex; align-items:center; gap:6px; padding: 6px 12px; border-radius: 999px; font-size: .82rem;
  border: 1px solid {T['border']}; background: {T['card']}; color: {T['muted']}; font-weight: 600; }}
.clover-step.done {{ background: {T['primary_soft']}; border-color: #A7F3D0; color: {T['primary_dark']}; }}
.clover-step.now {{ background: {T['text']}; border-color: {T['text']}; color: #fff; }}
.clover-step.soon {{ opacity: .55; }}

/* Librarian 도미노 맵 */
.clover-chain {{ display:flex; flex-wrap: wrap; align-items: stretch; gap: 6px; margin: 8px 0 14px; }}
.clover-dom {{ flex: 1 1 150px; max-width: 220px; min-height: 92px; border-radius: 14px; padding: 10px 12px;
  border: 1.5px solid {T['border']}; background: {T['card']}; font-size: .88rem; line-height: 1.4; }}
.clover-dom .no {{ font-size: .75rem; font-weight: 700; color: {T['muted']}; margin-bottom: 4px; }}
.clover-dom.start {{ border-color: #7C3AED; background: #F5F3FF; }}
.clover-dom.right {{ border-color: #34D399; background: {T['primary_soft']}; }}
.clover-dom.wrong {{ border-color: #F87171; background: #FEF2F2; }}
.clover-dom.seen {{ border-color: #D1D5DB; }}
.clover-dom.next {{ border: 2px dashed #7C3AED; color: #7C3AED; display:flex; flex-direction: column;
  align-items:center; justify-content:center; font-weight: 800; font-size: 1.4rem; }}
.clover-dom.next .no {{ color: #7C3AED; }}
.clover-dom.hidden {{ color: #D1D5DB; display:flex; flex-direction: column; align-items:center; justify-content:center;
  font-weight: 800; font-size: 1.4rem; background: #FAFAFA; }}
.clover-arrow {{ align-self: center; color: {T['muted']}; font-weight: 800; }}
.clover-soon {{ border: 1.5px dashed {T['border']}; border-radius: {T['radius']}; padding: 18px 22px; background: #FCFCFD; }}

.clover-footer {{ margin-top: 48px; padding-top: 18px; border-top: 1px solid {T['border']}; color: {T['muted']}; font-size: .85rem; }}
</style>
"""


# ---------------------------------------------------------------- 공통 요소

def tag(text: str, kind: str = "") -> str:
    return f'<span class="clover-tag {kind}">{text}</span>'


def why(text: str) -> None:
    st.markdown(f'<div class="clover-why">💡 {text}</div>', unsafe_allow_html=True)


def ai_label() -> None:
    st.caption("🤖 AI가 만든 결과예요. AI는 틀릴 수 있으니 이상하면 '다시 만들기'를 눌러 주세요.")


def role_done(key: str) -> bool:
    ss = st.session_state
    return {
        "advisor": bool(ss.get("curriculum")),
        "tutor": bool(ss.get("tutor_results")),
        "examiner": bool(ss.get("examiner_results")),
        "roommate": bool(ss.get("roommate_done")),
        "librarian": bool(ss.get("librarian_done")),
        "takehome": False,
    }.get(key, False)


def steps(current: str | None) -> None:
    """역할 진행 표시줄: 완료 ✓ / 지금 / 아직 / 준비 중"""
    roles = data.roles()["roles"]
    html = ['<div class="clover-steps">']
    for r in roles:
        cls, mark = "", "○"
        if r["status"] != "ready":
            cls, mark = "soon", "…"
        if role_done(r["key"]):
            cls, mark = "done", "✓"
        if r["key"] == current:
            cls, mark = "now", "●"
        html.append(f'<span class="clover-step {cls}">{mark} {r["icon"]} {r["name"]}</span>')
    n_cards = len(st.session_state.get("setting_cards", []))
    cls = "now" if current == "takehome" else ("done" if n_cards else "")
    html.append(f'<span class="clover-step {cls}">📦 가져가기 {n_cards}</span>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def role_header(key: str) -> None:
    r = next(x for x in data.roles()["roles"] if x["key"] == key)
    color = ROLE_COLORS[key]
    st.markdown(
        f'<div class="clover-role-head"><div class="clover-role-icon" style="background:{color}1A">{r["icon"]}</div>'
        f'<div><h1>{r["name"]} · {r["ko"]}</h1><div class="sub">{r["one_line"]}</div></div></div>',
        unsafe_allow_html=True,
    )


def why_box(key: str) -> None:
    r = next(x for x in data.roles()["roles"] if x["key"] == key)
    with st.container(border=True):
        c1, c2 = st.columns([3, 2])
        c1.markdown("**이 방식이 좋은 이유**")
        c1.write(r["why_good"])
        c2.markdown("**얻는 것**")
        for item in r["you_get"].split(" · "):
            c2.markdown(f"- {item}")


def _settings() -> None:
    with st.popover("⚙️ 시연 설정", use_container_width=False):
        if llm.is_available():
            st.caption("AI 연결: ✅ 사용 가능")
        else:
            st.caption("AI 연결: ⚠️ API 키 없음 → 준비된 대체 응답으로 동작")
        st.toggle("시연 모드 (리허설 응답 재생)", key="demo_mode", disabled=not replay.has_recording(),
                  help="data/demo/recording.json 에 저장된 실제 AI 응답을 재생해요. 녹화가 없으면 꺼져 있어요.")
        if st.session_state.get("llm_log"):
            st.download_button("이번 AI 응답 기록 내려받기", data=replay.export_json(), file_name="recording.json",
                               mime="application/json")


def setup(title: str, role: str | None = None) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    top_l, top_r = st.columns([5, 1])
    with top_l:
        if role:
            steps(role)
    with top_r:
        _settings()
    if role:
        role_header(role)


def footer() -> None:
    st.markdown('<div class="clover-footer">🍀 팀 네잎클로버 · 창의융합프로젝트 2026 · '
                '자료 출처: 한국은행, KDI 경제교육·정보센터, 정책브리핑(공식 링크로 연결)</div>',
                unsafe_allow_html=True)
