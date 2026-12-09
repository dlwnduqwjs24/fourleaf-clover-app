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

/* Librarian 도미노 맵: 진짜 도미노처럼 — 점 무늬 · 기울어짐 · 쓰러지는 애니메이션 */
.dmn-stage {{ position: relative; border-radius: 22px; padding: 24px 22px 0; margin: 6px 0 16px; overflow-x: auto;
  background: radial-gradient(120% 90% at 50% 0%, #FFFFFF 0%, #F5F3FF 60%, #EDE9FE 100%);
  border: 1px solid #E9E5FB; }}
.dmn-head {{ display:flex; justify-content: space-between; align-items: baseline; margin-bottom: 18px; gap: 12px; }}
.dmn-head .t {{ font-weight: 800; font-size: 1.05rem; color: #312E81; }}
.dmn-head .p {{ font-size: .82rem; color: #6D28D9; font-weight: 700; background: #fff; border-radius: 999px;
  padding: 4px 12px; border: 1px solid #DDD6FE; white-space: nowrap; }}
.dmn-row {{ display:flex; gap: 22px; align-items: flex-end; padding: 10px 6px 0; min-width: max-content; }}
.dmn-tile {{ position: relative; width: 150px; height: 200px; border-radius: 16px; flex: 0 0 auto;
  background: linear-gradient(180deg, #FFFEFA 0%, #FBF8EF 100%); border: 2px solid #1F2937;
  box-shadow: 0 2px 0 #1F2937, 0 10px 18px rgba(49,46,129,.12); transform-origin: 100% 100%;
  display:flex; flex-direction: column; overflow: hidden; }}
.dmn-pips {{ height: 64px; display:grid; grid-template-columns: repeat(3, 11px); grid-template-rows: repeat(3, 11px);
  gap: 6px; place-content: center start; padding-left: 18px; }}
.dmn-pips i {{ width: 11px; height: 11px; border-radius: 50%; background: transparent; }}
.dmn-pips i.on {{ background: #1F2937; box-shadow: inset 0 -2px 0 rgba(0,0,0,.25); }}
.dmn-line {{ height: 2px; background: #1F2937; margin: 0 14px; opacity: .85; }}
.dmn-text {{ flex: 1; padding: 11px 12px; font-size: .84rem; word-break: keep-all; line-height: 1.42; color: #111827; font-weight: 600;
  display: -webkit-box; -webkit-line-clamp: 5; -webkit-box-orient: vertical; overflow: hidden; }}
.dmn-badge {{ position:absolute; top: 9px; right: 9px; font-size: .7rem; font-weight: 800; border-radius: 999px;
  padding: 2px 8px; background: #fff; border: 1.5px solid #1F2937; }}
/* 시작 도미노 = 뉴스 */
.dmn-tile.start {{ background: linear-gradient(180deg, #312E81 0%, #1E1B4B 100%); border-color: #1E1B4B;
  box-shadow: 0 2px 0 #0F0D2E, 0 12px 22px rgba(30,27,75,.35); }}
.dmn-tile.start .dmn-pips i.on {{ background: #FDE68A; }}
.dmn-tile.start .dmn-line {{ background: #A5B4FC; }}
.dmn-tile.start .dmn-text {{ color: #fff; }}
.dmn-tile.start .dmn-badge {{ background: #FDE68A; border-color: #FDE68A; color: #1E1B4B; }}
/* 쓰러진 도미노: 다음 칸에 기댄다 */
.dmn-tile.fallen {{ transform: rotate(8deg); }}
.dmn-tile.just {{ animation: dmnFall .75s cubic-bezier(.55,0,.35,1) both; }}
@keyframes dmnFall {{ 0% {{ transform: rotate(0) }} 62% {{ transform: rotate(11deg) }}
  80% {{ transform: rotate(6.5deg) }} 100% {{ transform: rotate(8deg) }} }}
.dmn-tile.right {{ border-color: #047857; box-shadow: 0 2px 0 #047857, 0 10px 18px rgba(4,120,87,.16); }}
.dmn-tile.right .dmn-badge {{ border-color: #047857; color: #047857; }}
.dmn-tile.wrong {{ border-color: #B91C1C; box-shadow: 0 2px 0 #B91C1C, 0 10px 18px rgba(185,28,28,.14); }}
.dmn-tile.wrong .dmn-badge {{ border-color: #B91C1C; color: #B91C1C; }}
.dmn-tile.seen {{ border-color: #6B7280; box-shadow: 0 2px 0 #6B7280, 0 10px 18px rgba(0,0,0,.08); }}
.dmn-tile.seen .dmn-badge {{ border-color: #6B7280; color: #6B7280; }}
/* 다음 도미노: 흔들흔들 */
.dmn-tile.next {{ border: 2.5px dashed #7C3AED; background: #fff; box-shadow: 0 10px 24px rgba(124,58,237,.22);
  transform-origin: 50% 100%; animation: dmnWobble 1.6s ease-in-out infinite; }}
.dmn-tile.next .dmn-pips i.on {{ background: #7C3AED; }}
.dmn-tile.next .dmn-line {{ background: #7C3AED; opacity: .5; }}
.dmn-tile.next .dmn-text {{ display:flex; align-items:center; justify-content:center; font-size: 2.4rem;
  color: #7C3AED; font-weight: 900; }}
@keyframes dmnWobble {{ 0%, 100% {{ transform: rotate(-1.6deg) }} 50% {{ transform: rotate(1.6deg) }} }}
/* 아직 서 있는 도미노 */
.dmn-tile.hidden {{ border-color: #CBD5E1; box-shadow: 0 2px 0 #CBD5E1; background: #FAFAF9; }}
.dmn-tile.hidden .dmn-pips i.on {{ background: #CBD5E1; box-shadow: none; }}
.dmn-tile.hidden .dmn-line {{ background: #CBD5E1; }}
.dmn-tile.hidden .dmn-text {{ display:flex; align-items:center; justify-content:center; font-size: 2rem;
  color: #CBD5E1; font-weight: 900; }}
.dmn-floor {{ height: 16px; margin: 0 -22px; background: linear-gradient(180deg, rgba(49,46,129,.10), rgba(49,46,129,0)); }}

.dmn-ask {{ font-size: 1.2rem; font-weight: 800; margin: 6px 0 12px; line-height: 1.45; }}
.dmn-ask .eb {{ display:block; font-size: .8rem; color: #7C3AED; font-weight: 800; letter-spacing: .02em; margin-bottom: 2px; }}
[class*="st-key-dmnopts"] .stButton > button {{ min-height: 92px; border-radius: 16px; border: 1.5px solid {T['border']};
  background: #fff; justify-content: flex-start; text-align: left; padding: 14px 18px; font-weight: 600;
  transition: transform .12s ease, box-shadow .12s ease, border-color .12s ease; }}
[class*="st-key-dmnopts"] .stButton > button > div {{ justify-content: flex-start; width: 100%; }}
[class*="st-key-dmnopts"] .stButton > button p {{ word-break: keep-all; text-align: left; font-size: .97rem; line-height: 1.45; }}
[class*="st-key-dmnopts"] .stButton > button:hover {{ border-color: #7C3AED; color: #111827;
  transform: translateY(-2px); box-shadow: 0 8px 18px rgba(124,58,237,.16); }}

.dmn-fb {{ word-break: keep-all; border-radius: 18px; padding: 16px 20px; margin: 4px 0 14px; border: 1.5px solid; }}
.dmn-fb.right {{ background: #ECFDF5; border-color: #A7F3D0; }}
.dmn-fb.wrong {{ background: #FEF2F2; border-color: #FECACA; }}
.dmn-fb.seen {{ background: #F9FAFB; border-color: #E5E7EB; }}
.dmn-fb .h {{ font-weight: 800; font-size: 1.02rem; }}
.dmn-fb .h span {{ font-weight: 600; color: {T['muted']}; font-size: .9rem; margin-left: 6px; }}
.dmn-fb .mine {{ margin-top: 6px; color: #B91C1C; font-size: .9rem; }}
.dmn-fb .mine s {{ opacity: .8; }}
.dmn-fb .ans {{ margin-top: 8px; font-size: 1.02rem; font-weight: 700; }}
.dmn-fb .why {{ margin-top: 10px; background: rgba(255,255,255,.75); border-radius: 12px; padding: 10px 14px; line-height: 1.55; }}
.dmn-fb .why b {{ color: #6D28D9; margin-right: 6px; }}
.dmn-fb .meta {{ margin-top: 8px; font-size: .83rem; color: {T['muted']}; }}

.dmn-end {{ border-radius: 22px; padding: 26px 30px; margin: 0 0 14px; color: #fff;
  background: radial-gradient(circle at 90% 10%, rgba(255,255,255,.16) 0, rgba(255,255,255,0) 45%),
              linear-gradient(135deg, #312E81 0%, #6D28D9 100%); }}
.dmn-end .eb {{ font-size: .82rem; font-weight: 800; opacity: .8; letter-spacing: .04em; }}
.dmn-end .score {{ font-size: 1.8rem; font-weight: 900; margin: 4px 0 6px; }}
.dmn-end .dots {{ font-size: 1.1rem; letter-spacing: 4px; }}
.dmn-end .path {{ margin-top: 14px; background: rgba(255,255,255,.12); border-radius: 14px; padding: 12px 16px;
  line-height: 1.6; font-size: .95rem; }}

/* 학습물 출처 표시: 원래 도구의 기능 / 네잎클로버가 더한 것 */
.made {{ display:flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 12px; }}
.made span {{ font-size: .8rem; font-weight: 600; border-radius: 10px; padding: 5px 11px; }}
.made .tool {{ background: #EEF2FF; color: #3730A3; }}
.made .ours {{ background: {T['primary_soft']}; color: {T['primary_dark']}; }}
.made .draft {{ background: {T['accent_soft']}; color: #B45309; }}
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
