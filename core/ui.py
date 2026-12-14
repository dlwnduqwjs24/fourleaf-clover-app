"""스타일 가이드 + 공통 화면 요소.

웹사이트처럼 보이게: 사이드바를 숨기고 상단 메뉴(app.py의 st.navigation(position="top"))로 화면을 전환한다.
색·글꼴·모서리 같은 값은 아래 TOKENS 한 곳에서만 바꾼다(Figma 스타일 가이드와 같은 값).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import streamlit as st

from core import data, llm, replay, state

# ---------------------------------------------------------------- 스타일 토큰
TOKENS = {
    # 디자인 팀 시안(Figma '디자인 첫 화면 초안')에 맞춘 색
    "primary": "#133E2D",      # 진초록 (주요 버튼·강조)
    "primary_dark": "#0B2A1E",
    "primary_soft": "#EEF4F0",
    "mint": "#D6E4DB",
    "lime": "#DCEFC6",         # 연한 연두 (아주 작은 표시에만 · 12/14 형광 라임에서 낮춤)
    "accent": "#F59E0B",       # 앰버 (AI가 만든 것 표시)
    "accent_soft": "#FFFBEB",
    "bg": "#FFFFFF",           # 흰 바탕 (12/14 크림 → 흰색: 실제 서비스처럼)
    "soft": "#F5F7F6",         # 옅은 회색 면
    "card": "#FFFFFF",
    "border": "#E4E7E5",
    "text": "#111814",
    "muted": "#5E6A64",
    "radius": "12px",
    "radius_sm": "8px",
}
ROLE_COLORS = {
    "advisor": "#2F6BD8", "librarian": "#7C3AED", "tutor": "#16946A",
    "examiner": "#D9483B", "roommate": "#D98A0B", "takehome": "#0F766E",
}
ROLE_PAGES = {
    "advisor": "views/advisor.py", "librarian": "views/librarian.py", "tutor": "views/tutor.py",
    "examiner": "views/examiner.py", "roommate": "views/roommate.py", "takehome": "views/takehome.py",
}

# 이모지 대신 쓰는 선 아이콘 (Tabler Icons, MIT) — assets/icons.json
ROLE_ICON = {"advisor": "compass", "librarian": "books", "tutor": "message-circle", "examiner": "clipboard-check",
             "roommate": "sofa", "takehome": "package", "quick": "bolt", "hub": "school"}
# Streamlit 버튼·링크·메뉴용(구글 Material 아이콘)
MATERIAL = {"advisor": ":material/explore:", "librarian": ":material/local_library:", "tutor": ":material/forum:",
            "examiner": ":material/assignment_turned_in:", "roommate": ":material/weekend:",
            "takehome": ":material/inventory_2:", "hub": ":material/school:", "quick": ":material/bolt:",
            "home": ":material/home:", "experiences": ":material/grid_view:", "about": ":material/info:",
            "feedback": ":material/chat:", "settings": ":material/settings:"}


@lru_cache(maxsize=1)
def _icons() -> dict:
    return json.loads((Path(__file__).resolve().parent.parent / "assets" / "icons.json").read_text(encoding="utf-8"))["icons"]


def icon(name: str, size: int = 20, color: str = "currentColor", stroke: float = 1.8) -> str:
    """HTML 안에 넣는 선 아이콘(SVG)"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" '
            f'style="vertical-align:-0.18em;flex:0 0 auto">{_icons()[name]}</svg>')


def role_badge(key: str, size: int = 40) -> str:
    """역할 색 바탕 + 선 아이콘 배지"""
    c = ROLE_COLORS.get(key, TOKENS["primary"])
    return (f'<span class="clover-badge" style="width:{size}px;height:{size}px;background:{c}14;color:{c}">'
            f'{icon(ROLE_ICON.get(key, "clover"), int(size * .52), c)}</span>')


T = TOKENS
CSS = f"""
<style>
@import url("https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css");
/* 제목 글꼴: 원티드 산스(OFL) — static/fonts. 바꾸려면 아래 두 줄의 파일만 바꾸면 된다 */
@font-face {{ font-family: "Clover Display"; src: url("app/static/fonts/WantedSans-ExtraBold.woff2") format("woff2"); font-weight: 750 900; font-display: swap; }}
@font-face {{ font-family: "Clover Display"; src: url("app/static/fonts/WantedSans-Bold.woff2") format("woff2"); font-weight: 400 749; font-display: swap; }}
html, body, [class*="css"], .stMarkdown, button, input, textarea {{
  font-family: "Pretendard Variable", Pretendard, -apple-system, "Malgun Gothic", sans-serif !important;
}}
h1, h2, h3, .clover-display {{ font-family: "Clover Display", "Pretendard Variable", Pretendard, sans-serif !important; }}
.hand {{ color: {T['primary']}; }}
html, body {{ font-size: 16px; }}
.stApp {{ background: {T['bg']}; }}
/* 맨 위 메뉴: 글자 탭 + 지금 화면은 굵은 글씨와 밑줄 (실제 서비스처럼) */
[data-testid="stHeader"] {{ background: rgba(255,255,255,.96); backdrop-filter: blur(6px); border-bottom: 1px solid {T['border']}; }}
[data-testid="stTopNavLink"] {{ border-radius: 6px; padding: 6px 12px !important; transition: background .12s; }}
[data-testid="stTopNavLink"]:hover {{ background: {T['soft']}; }}
[data-testid="stTopNavLink"] p {{ font-weight: 500; color: {T['muted']}; }}
[data-testid="stTopNavLink"] [data-testid="stIconMaterial"] {{ color: {T['muted']}; }}
[data-testid="stTopNavLink"][aria-current="page"] {{ background: transparent; box-shadow: inset 0 -2px 0 {T['primary']}; border-radius: 0; }}
[data-testid="stTopNavLink"][aria-current="page"] p, [data-testid="stTopNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{ color: {T['text']} !important; font-weight: 700; }}
/* 버튼: 주요 = 진초록 / 보조 = 흰 바탕 + 회색 테두리, 모서리 8px */
.stButton > button, .stDownloadButton > button, [data-testid="stPageLink"] a {{ border-radius: 8px !important; }}
.stButton > button[kind="secondary"], .stDownloadButton > button {{ background: #fff; border: 1px solid #D5DAD7; color: {T['text']}; }}
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {{ border-color: {T['primary']}; color: {T['primary']}; background: #fff; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
.block-container {{ padding-top: 4.2rem; padding-bottom: 3rem; max-width: 1080px; }}
h1, h2, h3, h4, h5 {{ letter-spacing: -0.025em; color: {T['text']}; }}

/* 카드: st.container(border=True) */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {T['card']}; border-radius: {T['radius']} !important; border-color: {T['border']} !important;
}}
/* 버튼 */
.stButton > button, .stDownloadButton > button {{
  border-radius: {T['radius_sm']}; font-weight: 600; padding: .5rem 1.05rem; box-shadow: none;
}}
.stButton > button[kind="primary"] {{ background: {T['primary']}; border-color: {T['primary']}; }}
.stButton > button[kind="primary"]:hover {{ background: {T['primary_dark']}; border-color: {T['primary_dark']}; }}
.stButton > button[kind="primary"]:disabled, .stButton > button[kind="primary"]:disabled:hover {{
  background: {T['soft']}; border-color: {T['border']}; color: {T['muted']}; }}
.stButton > button[kind="primary"]:disabled p {{ color: {T['muted']}; }}
.stButton > button[kind="secondary"]:disabled {{ border-color: {T['border']}; color: {T['muted']}; }}
/* 말풍선 */
[data-testid="stChatMessage"] {{ background: {T['card']}; border: 1px solid {T['border']}; border-radius: 4px 12px 12px 12px; padding: .8rem 1rem; }}
[data-testid="stChatMessage"][aria-label="Chat message from user"] {{
  background: {T['primary_soft']}; border-color: {T['mint']}; border-radius: 12px 4px 12px 12px; margin-left: 12%; }}
[data-testid="stChatMessageAvatarCustom"], [data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] {{
  border-radius: 8px !important; }}
/* 입력칸·선택칸: 얇은 테두리 */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {{ border-radius: 8px !important; }}
/* 토글·라디오 강조색 */
[data-testid="stCheckbox"] [aria-checked="true"], [role="switch"][aria-checked="true"] {{ background-color: {T['primary']}; }}
/* 진행 막대 */
.stProgress > div > div > div > div {{ background: {T['primary']}; }}

.clover-muted {{ color: {T['muted']}; font-size: .92rem; }}
.clover-why {{ color: {T['muted']}; font-size: .9rem; margin: -.3rem 0 .6rem; }}
.clover-progress {{ font-size: .9rem; color: {T['primary']}; font-weight: 700; }}
.clover-tag {{ display:inline-block; padding: 3px 10px; border-radius: 6px; font-size: .78rem; font-weight: 600;
  background: {T['primary_soft']}; color: {T['primary_dark']}; margin: 0 6px 4px 0; }}
.clover-tag.gray {{ background: #F3F4F6; color: {T['muted']}; }}
.clover-tag.amber {{ background: {T['accent_soft']}; color: #B45309; }}
.clover-tag.red {{ background: #FDEDEA; color: #B4412F; }}

/* 히어로: 상자 없이 큰 글씨 (템플릿 같은 초록 상자 대신) */
.clover-hero {{ padding: 8px 0 26px; margin-bottom: 18px; border-bottom: 1px solid {T['border']}; }}
.clover-hero .eyebrow {{ display:flex; align-items:center; gap:6px; font-size: .85rem; font-weight: 700; color: {T['primary']}; }}
.clover-hero h1 {{ color: {T['text']}; font-size: 2.5rem; font-weight: 800; line-height: 1.22; letter-spacing: -0.03em;
  margin: .5rem 0 .7rem; padding: 0; word-break: keep-all; }}
.clover-hero p {{ font-size: 1.05rem; color: #4B5563; margin: 0; line-height: 1.65; word-break: keep-all; }}
/* 강조 상자 대신 쓰는 옅은 면 + 왼쪽 선 */
.clover-callout {{ background: {T['soft']}; border-left: 3px solid {T['primary']}; border-radius: 0 {T['radius_sm']} {T['radius_sm']} 0;
  padding: 16px 20px; margin: 10px 0 14px; word-break: keep-all; }}
.clover-callout .eyebrow {{ font-size: .8rem; font-weight: 700; color: {T['primary']}; }}
.clover-badge {{ display:inline-flex; align-items:center; justify-content:center; border-radius: 8px; flex: 0 0 auto; }}

/* 역할 페이지 머리 */
.clover-role-head {{ display:flex; gap:18px; align-items:center; margin: 6px 0 18px; }}
.st-key-role_introbar {{ margin: 6px 0 18px; }}
.st-key-role_introbar .clover-role-head {{ margin: 0; }}
.st-key-role_introbar button, .st-key-role_introcta button {{ padding: 10px 22px; min-height: 46px; font-size: 1rem; font-weight: 700; }}
.st-key-role_introcta {{ margin: 18px 0 6px; }}
.st-key-role_runbar {{ border-bottom: 1px solid {T['border']}; padding-bottom: 10px; margin: 2px 0 14px; }}
.clover-runhead {{ display:flex; align-items:center; gap:10px; }}
.clover-runhead b {{ display:block; font-size:1.05rem; color:{T['text']}; }}
.clover-runhead span {{ font-size:.78rem; color:{T['muted']}; }}
/* 체험 화면 틀: 실제 기기처럼 (12/14) */
.scn-line {{ display:flex; align-items:center; gap:10px; background:{T['soft']}; border-radius:8px; padding:9px 14px;
  font-size:.9rem; color:#33403A; margin: 0 0 12px; word-break: keep-all; }}
.scn-line b {{ font-weight:800; color:{T['text']}; margin-right:8px; }}
[class*="st-key-scene_"] {{ position: relative; background:#fff; gap: .7rem; }}
[class*="st-key-scene_monitor"] {{ border: 12px solid #1D2125; border-radius: 16px; padding: 0 26px 26px !important;
  min-height: 520px; box-shadow: 0 24px 48px -30px rgba(16,24,40,.55); }}
[class*="st-key-scene_tablet"] {{ border: 16px solid #23272B; border-radius: 28px; padding: 0 26px 26px !important;
  min-height: 520px; box-shadow: 0 24px 48px -30px rgba(16,24,40,.55); }}
[class*="st-key-scene_messenger"] {{ border: 1px solid #CFD8DF; border-radius: 14px; padding: 0 22px 22px !important;
  background: #E3EBF1; min-height: 480px; box-shadow: 0 18px 40px -28px rgba(16,24,40,.45); max-width: 920px; margin: 0 auto; }}
.scn-bar {{ display:flex; align-items:center; gap:6px; height:40px; margin: 0 -26px 4px; padding: 0 14px; background:#F2F4F3;
  border-bottom:1px solid #E2E6E4; font-size:.78rem; color:#68736D; font-weight:600; }}
.scn-bar i {{ width:10px; height:10px; border-radius:50%; background:#D3D8D5; display:inline-block; }}
.scn-bar i:nth-child(1) {{ background:#F0857A; }} .scn-bar i:nth-child(2) {{ background:#F3C562; }} .scn-bar i:nth-child(3) {{ background:#6BCB8A; }}
.scn-bar span {{ margin: 0 auto; background:#fff; border:1px solid #E2E6E4; border-radius:6px; padding:3px 40px; }}
[class*="st-key-scene_tablet"] .scn-bar {{ background:#fff; justify-content:space-between; }}
[class*="st-key-scene_tablet"] .scn-bar i {{ display:none; }}
[class*="st-key-scene_tablet"] .scn-bar span {{ border:none; padding:0; margin:0 auto; font-weight:800; color:{T['text']}; }}
[class*="st-key-scene_messenger"] .scn-bar {{ margin: 0 -22px 6px; height:52px; background:#fff; border-radius: 14px 14px 0 0; }}
[class*="st-key-scene_messenger"] .scn-bar i {{ display:none; }}
[class*="st-key-scene_messenger"] .scn-bar span {{ margin:0; border:none; padding:0 0 0 42px; font-size:.95rem; font-weight:800;
  color:{T['text']}; position:relative; }}
[class*="st-key-scene_messenger"] .scn-bar span::before {{ content:""; position:absolute; left:4px; top:50%; width:30px; height:30px;
  margin-top:-15px; border-radius:11px; background:{ROLE_COLORS['roommate']}; }}
[class*="st-key-scene_"] .st-key-exchat {{ border:none; padding:0 !important; border-radius:0; }}
.scn-stand {{ display:flex; flex-direction:column; align-items:center; margin-top:-16px; }}
.scn-stand i {{ width:90px; height:38px; background:linear-gradient(#2A2F34,#3A4046); clip-path: polygon(22% 0, 78% 0, 90% 100%, 10% 100%); }}
.scn-stand b {{ width:260px; height:12px; border-radius:8px 8px 4px 4px; background:#3A4046; }}
.scn-desk {{ position:relative; width:100%; height:28px; background:#E8DED2; border-top:4px solid #DCCFBF; border-radius:4px; }}
.scn-desk .it {{ position:absolute; bottom:100%; margin-bottom:4px; }}
.clover-role-head .clover-badge {{ border-radius: 12px; }}
.clover-role-head h1 {{ font-size: 2rem; margin: 0; padding: 0; }}
.clover-role-head .sub {{ color: {T['muted']}; margin-top: 2px; }}

/* 칩 모양 표시(누를 수 없음): 홈의 역할 칩, 빠른 코스 단계 표시 */
.clover-steps {{ display:flex; gap:8px; flex-wrap: wrap; margin-bottom: 10px; }}
.clover-step {{ display:flex; align-items:center; gap:6px; padding: 5px 12px; border-radius: 6px; font-size: .82rem;
  border: 1px solid {T['border']}; background: {T['card']}; color: {T['muted']}; font-weight: 600; }}
.clover-step.done {{ background: {T['primary_soft']}; border-color: {T['mint']}; color: {T['primary_dark']}; }}
.clover-step.now {{ background: {T['primary']}; border-color: {T['primary']}; color: #fff; }}

/* 역할 진행 표시줄 = 체험 안의 이동 메뉴 (누르면 그 화면으로) */
.st-key-clover_steps {{ margin-bottom: 6px; }}
[class*="st-key-stp_"] a[data-testid="stPageLink-NavLink"] {{ padding: 4px 10px; border-radius: 6px; margin: 0;
  border: 1px solid {T['border']}; background: {T['card']}; transition: background .12s, border-color .12s; }}
[class*="st-key-stp_"] a[data-testid="stPageLink-NavLink"] p {{ font-size: .8rem; white-space: nowrap; font-weight: 600; color: {T['muted']}; }}
[class*="st-key-stp_"] a[data-testid="stPageLink-NavLink"]:hover {{ border-color: {T['primary']}; background: {T['card']}; }}
[class*="st-key-stp_done_"] a[data-testid="stPageLink-NavLink"] {{ background: {T['primary_soft']}; border-color: {T['mint']}; }}
[class*="st-key-stp_done_"] a[data-testid="stPageLink-NavLink"] p {{ color: {T['primary_dark']}; }}
[class*="st-key-stp_now_"] a[data-testid="stPageLink-NavLink"] {{ background: {T['primary']}; border-color: {T['primary']}; }}
[class*="st-key-stp_now_"] a[data-testid="stPageLink-NavLink"] p {{ color: #fff; }}
[class*="st-key-stp_"] a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] {{ color: {T['muted']}; font-size: 1.05rem; }}
[class*="st-key-stp_done_"] a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] {{ color: {T['primary']}; }}
[class*="st-key-stp_now_"] a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"],
.st-key-stp_hub_now a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] {{ color: #fff; }}
.st-key-stp_hub_home {{ margin-right: 6px; }}
.st-key-stp_hub_now a[data-testid="stPageLink-NavLink"] {{ background: {T['primary']}; border: 1px solid {T['primary']}; }}
.st-key-stp_hub_now a[data-testid="stPageLink-NavLink"] p {{ color: #fff; }}

/* Librarian 도미노 맵: 진짜 도미노처럼 — 점 무늬 · 기울어짐 · 쓰러지는 애니메이션 */
.dmn-stage {{ position: relative; border-radius: 12px; padding: 22px 22px 0; margin: 6px 0 16px; overflow-x: auto;
  background: #F8F7FC; border: 1px solid #E6E3F3; }}
.dmn-head {{ display:flex; justify-content: space-between; align-items: baseline; margin-bottom: 18px; gap: 12px; }}
.dmn-head .t {{ font-weight: 800; font-size: 1.02rem; color: #1F2723; }}
.dmn-head .p {{ font-size: .82rem; color: #6D28D9; font-weight: 700; background: #fff; border-radius: 6px;
  padding: 4px 12px; border: 1px solid #DDD6FE; white-space: nowrap; }}
.dmn-row {{ display:flex; gap: 22px; align-items: flex-end; padding: 10px 6px 0; min-width: max-content; }}
.dmn-tile {{ position: relative; width: 150px; height: 196px; border-radius: 10px; flex: 0 0 auto;
  background: #fff; border: 1px solid #D3D8DF;
  box-shadow: 0 1px 2px rgba(16,24,40,.06), 0 8px 16px -10px rgba(16,24,40,.25); transform-origin: 100% 100%;
  display:flex; flex-direction: column; overflow: hidden; }}
.dmn-pips {{ height: 52px; display:grid; grid-template-columns: repeat(3, 8px); grid-template-rows: repeat(3, 8px);
  gap: 5px; place-content: center start; padding-left: 16px; }}
.dmn-pips i {{ width: 8px; height: 8px; border-radius: 50%; background: transparent; }}
.dmn-pips i.on {{ background: #9AA3AE; }}
.dmn-line {{ height: 1px; background: #E2E6EA; margin: 0 12px; }}
.dmn-text {{ flex: 1; padding: 11px 12px; font-size: .84rem; word-break: keep-all; line-height: 1.42; color: #111827; font-weight: 600;
  display: -webkit-box; -webkit-line-clamp: 5; -webkit-box-orient: vertical; overflow: hidden; }}
.dmn-badge {{ position:absolute; top: 9px; right: 9px; font-size: .68rem; font-weight: 700; border-radius: 6px;
  padding: 2px 8px; background: #F3F4F6; border: 1px solid #E5E7EB; color: #4B5563; }}
/* 시작 도미노 = 뉴스 */
.dmn-tile.start {{ background: #2E2A6B; border-color: #2E2A6B;
  box-shadow: 0 1px 2px rgba(16,24,40,.1), 0 10px 18px -10px rgba(30,27,75,.5); }}
.dmn-tile.start .dmn-pips i.on {{ background: #C7C3F0; }}
.dmn-tile.start .dmn-line {{ background: rgba(255,255,255,.18); }}
.dmn-tile.start .dmn-text {{ color: #fff; }}
.dmn-tile.start .dmn-badge {{ background: #FDE68A; border-color: #FDE68A; color: #1E1B4B; }}
/* 쓰러진 도미노: 다음 칸에 기댄다 */
.dmn-tile.fallen {{ transform: rotate(8deg); }}
.dmn-tile.just {{ animation: dmnFall .75s cubic-bezier(.55,0,.35,1) both; }}
@keyframes dmnFall {{ 0% {{ transform: rotate(0) }} 62% {{ transform: rotate(11deg) }}
  80% {{ transform: rotate(6.5deg) }} 100% {{ transform: rotate(8deg) }} }}
.dmn-tile.right {{ border-color: #86C9AE; box-shadow: 0 1px 2px rgba(16,24,40,.06), 0 8px 16px -10px rgba(4,120,87,.35); }}
.dmn-tile.right .dmn-badge {{ border-color: #047857; color: #047857; }}
.dmn-tile.wrong {{ border-color: #E9A3A3; box-shadow: 0 1px 2px rgba(16,24,40,.06), 0 8px 16px -10px rgba(185,28,28,.3); }}
.dmn-tile.wrong .dmn-badge {{ border-color: #B91C1C; color: #B91C1C; }}
.dmn-tile.seen {{ border-color: #C5CAD1; }}
.dmn-tile.seen .dmn-badge {{ border-color: #6B7280; color: #6B7280; }}
/* 다음 도미노: 흔들흔들 */
.dmn-tile.next {{ border: 1.5px dashed #7C3AED; background: #fff; box-shadow: 0 8px 18px -10px rgba(124,58,237,.45);
  transform-origin: 50% 100%; animation: dmnWobble 1.6s ease-in-out infinite; }}
.dmn-tile.next .dmn-pips i.on {{ background: #7C3AED; }}
.dmn-tile.next .dmn-line {{ background: #7C3AED; opacity: .5; }}
.dmn-tile.next .dmn-text {{ display:flex; align-items:center; justify-content:center; font-size: 2.4rem;
  color: #7C3AED; font-weight: 900; }}
@keyframes dmnWobble {{ 0%, 100% {{ transform: rotate(-1.6deg) }} 50% {{ transform: rotate(1.6deg) }} }}
/* 아직 서 있는 도미노 */
.dmn-tile.hidden {{ border-color: #E2E6EA; box-shadow: none; background: #FBFBFC; }}
.dmn-tile.hidden .dmn-pips i.on {{ background: #CBD5E1; box-shadow: none; }}
.dmn-tile.hidden .dmn-line {{ background: #CBD5E1; }}
.dmn-tile.hidden .dmn-text {{ display:flex; align-items:center; justify-content:center; font-size: 2rem;
  color: #CBD5E1; font-weight: 900; }}
.dmn-floor {{ height: 14px; margin: 0 -22px; border-top: 1px solid #E6E3F3; }}

.dmn-ask {{ font-size: 1.2rem; font-weight: 800; margin: 6px 0 12px; line-height: 1.45; }}
.dmn-ask .eb {{ display:block; font-size: .8rem; color: #7C3AED; font-weight: 800; letter-spacing: .02em; margin-bottom: 2px; }}
[class*="st-key-dmnopts"] .stButton > button {{ min-height: 92px; border-radius: 10px !important; border: 1.5px solid {T['border']};
  background: #fff; justify-content: flex-start; text-align: left; padding: 14px 18px; font-weight: 600;
  transition: transform .12s ease, box-shadow .12s ease, border-color .12s ease; }}
[class*="st-key-dmnopts"] .stButton > button > div {{ justify-content: flex-start; width: 100%; }}
[class*="st-key-dmnopts"] .stButton > button p {{ word-break: keep-all; text-align: left; font-size: .97rem; line-height: 1.45; }}
[class*="st-key-dmnopts"] .stButton > button:hover {{ border-color: #7C3AED; color: #111827;
  transform:none; box-shadow: 0 8px 18px rgba(124,58,237,.16); }}

.dmn-fb {{ word-break: keep-all; border-radius: 12px; padding: 16px 20px; margin: 4px 0 14px; border: 1.5px solid; }}
.dmn-fb.right {{ background: #ECFDF5; border-color: #A7F3D0; }}
.dmn-fb.wrong {{ background: #FEF2F2; border-color: #FECACA; }}
.dmn-fb.seen {{ background: #F9FAFB; border-color: #E5E7EB; }}
.dmn-fb .h {{ font-weight: 800; font-size: 1.02rem; }}
.dmn-fb .h span {{ font-weight: 600; color: {T['muted']}; font-size: .9rem; margin-left: 6px; }}
.dmn-fb .mine {{ margin-top: 6px; color: #B91C1C; font-size: .9rem; }}
.dmn-fb .mine s {{ opacity: .8; }}
.dmn-fb .ans {{ margin-top: 8px; font-size: 1.02rem; font-weight: 700; }}
.dmn-fb .why {{ margin-top: 10px; background: rgba(255,255,255,.75); border-radius: 8px; padding: 10px 14px; line-height: 1.55; }}
.dmn-fb .why b {{ color: #6D28D9; margin-right: 6px; }}
.dmn-fb .meta {{ margin-top: 8px; font-size: .83rem; color: {T['muted']}; }}

.dmn-end {{ border-radius: 12px; padding: 26px 30px; margin: 0 0 14px; color: #fff; background: #2E2A6B; }}
.dmn-end .eb {{ font-size: .82rem; font-weight: 800; opacity: .8; letter-spacing: .04em; }}
.dmn-end .score {{ font-size: 1.8rem; font-weight: 900; margin: 4px 0 6px; }}
.dmn-end .dots {{ font-size: 1.1rem; letter-spacing: 4px; }}
.dmn-end .path {{ margin-top: 14px; background: rgba(255,255,255,.12); border-radius: 10px; padding: 12px 16px;
  line-height: 1.6; font-size: .95rem; }}

.clover-faint {{ font-size: .76rem; color: #9CA3AF; margin: -4px 0 12px; line-height: 1.5; }}
/* 학습물 출처 표시: 원래 도구의 기능 / 네잎클로버가 더한 것 */
.made {{ display:flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 12px; }}
.made span {{ font-size: .8rem; font-weight: 600; border-radius: 10px; padding: 5px 11px; }}
.made .tool {{ background: #EEF2FF; color: #3730A3; }}
.made .ours {{ background: {T['primary_soft']}; color: {T['primary_dark']}; }}
.made .draft {{ background: {T['accent_soft']}; color: #B45309; }}
.clover-soon {{ border: 1.5px dashed {T['border']}; border-radius: {T['radius']}; padding: 18px 22px; background: #FCFCFD; }}

.clover-footer {{ margin-top: 48px; padding-top: 18px; border-top: 1px solid {T['border']}; color: {T['muted']}; font-size: .85rem; }}
/* <디자인> 표시: 디자인팀이 만들 그림·캐릭터·아이콘 자리 (설정에서 켜고 끔) */
.dz-box {{ position: relative; outline: 2px dashed #E5007E; outline-offset: 5px; border-radius: 10px; }}
.dz-box:not(.dz-inline) {{ margin-top: 18px; }}
.dz-box.dz-inline {{ display: inline-block; outline-offset: 3px; margin-bottom: 6px; }}
.dz-box.dz-inline .dz-tag {{ max-width: none; left: 50%; transform: translateX(-50%); top: -19px; }}
.dz-tag {{ position: absolute; top: -17px; left: 6px; z-index: 6; background: #E5007E; color: #fff !important;
  font: 700 11.5px/1.55 Pretendard, sans-serif; padding: 1px 8px; border-radius: 6px; white-space: nowrap;
  max-width: calc(100% - 12px); overflow: hidden; text-overflow: ellipsis; cursor: help; letter-spacing: 0; }}
.dz-note {{ display: inline-flex; flex-wrap: wrap; gap: 4px 8px; align-items: baseline; border: 1.5px dashed #E5007E;
  background: #FFF0F7; color: #B0005F; font: 700 12.5px/1.5 Pretendard, sans-serif; padding: 5px 11px; border-radius: 9px;
  margin: 4px 0 8px; word-break: keep-all; }}
.dz-note small {{ font-weight: 500; color: #B0005F; opacity: .85; font-size: 12px; }}
</style>
"""


# ---------------------------------------------------------------- 공통 요소

def tag(text: str, kind: str = "") -> str:
    return f'<span class="clover-tag {kind}">{text}</span>'


# ---------------------------------------------------------------- <디자인> 표시
DESIGN_DEFAULT = False  # 기본은 꺼짐. 켜려면 설정(톱니바퀴) 또는 주소 끝 ?design=1


def design_on() -> bool:
    ss = st.session_state
    if "design_marks" not in ss:
        raw = None
        try:
            raw = st.secrets.get("DESIGN_MARKS")
        except Exception:
            pass
        ss.design_marks = DESIGN_DEFAULT if raw is None else str(raw).lower() not in ("0", "off", "false", "no")
    return bool(ss.design_marks)


def _esc(t: str) -> str:
    return (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def dz(html: str, label: str, note: str = "", inline: bool = False) -> str:
    """HTML 덩어리를 분홍 점선으로 두르고 '<디자인> 라벨' 꼬리표를 단다. note는 마우스를 올리면 보인다."""
    if not design_on():
        return html
    tip = _esc(f"{label} — {note}" if note else label)
    return (f'<div class="dz-box{" dz-inline" if inline else ""}"><span class="dz-tag" title="{tip}">'
            f'&lt;디자인&gt; {_esc(label)}</span>{html}</div>')


def dz_note(label: str, note: str = "") -> None:
    """Streamlit 요소 앞에 붙이는 '<디자인>' 안내 한 줄."""
    if design_on():
        st.markdown(f'<div class="dz-note">&lt;디자인&gt; {_esc(label)}'
                    + (f'<small>{_esc(note)}</small>' if note else "") + '</div>', unsafe_allow_html=True)


def why(text: str) -> None:
    st.markdown(f'<div class="clover-why">{icon("bulb", 15)} {text}</div>', unsafe_allow_html=True)


def ai_label() -> None:
    st.caption("🤖 AI가 만든 결과예요. AI는 틀릴 수 있으니 이상하면 '다시 만들기'를 눌러 주세요.")


def role_done(key: str) -> bool:
    ss = st.session_state
    return {
        "advisor": bool(ss.get("curriculum") or ss.get("curriculum_generic")),
        "tutor": bool(ss.get("tutor_results") or ss.get("gtut_done")),
        "examiner": bool(ss.get("examiner_results") or ss.get("gex_done")),
        "roommate": bool(ss.get("roommate_done") or ss.get("grm_done")),
        "librarian": bool(ss.get("librarian_done")),
        "takehome": False,
    }.get(key, False)


def steps(current: str | None) -> None:
    """체험 안의 이동 메뉴 겸 진행 표시줄: 맞춤형 대학 · 역할 5개(완료 ✓) · 가져가기.
    맨 위 메뉴에는 역할이 없으므로, 체험 안에서는 이 줄을 눌러 오간다."""
    roles = data.roles()["roles"]
    n_cards = len(st.session_state.get("setting_cards", []))
    with st.container(horizontal=True, key="clover_steps", gap="small", vertical_alignment="center", width="content"):
        hub_state = "now" if current == "hub" else "home"
        with st.container(key=f"stp_hub_{hub_state}", width="content"):
            st.page_link("views/hub.py", label="맞춤형 대학", icon=MATERIAL["hub"])
        for r in roles:
            state = "now" if r["key"] == current else ("done" if role_done(r["key"]) else "todo")
            with st.container(key=f"stp_{state}_{r['key']}", width="content"):
                st.page_link(ROLE_PAGES[r["key"]], label=r["name"] + (" ✓" if state == "done" else ""),
                             icon=MATERIAL[r["key"]])
        state = "now" if current == "takehome" else ("done" if n_cards else "todo")
        with st.container(key=f"stp_{state}_takehome", width="content"):
            st.page_link("views/takehome.py", label=f"가져가기 {n_cards}", icon=MATERIAL["takehome"])


ROLES5 = ("advisor", "librarian", "tutor", "examiner", "roommate")
START_LABEL = {"advisor": "면담 시작", "librarian": "학습자료 열기", "tutor": "튜터와 시작", "examiner": "시험 보기",
               "roommate": "룸메이트에게 묻기"}


def _in_progress(key: str) -> bool:
    ss = st.session_state
    return {
        "advisor": ss.get("adv_step") not in (None, "intro") or ss.get("gadv_step") not in (None, "intro"),
        "tutor": bool(ss.get("tut_sess") or ss.get("tutor_prefill") or ss.get("gtut_started")),
        "examiner": ss.get("ex_step") not in (None, "pick") or ss.get("gex_step") not in (None, "intro"),
        "roommate": bool(ss.get("rm_result") or ss.get("roommate_prefill") or ss.get("grm_res")),
        "librarian": False,
    }.get(key, False)


def role_view(key: str) -> str:
    """12/14 페이지 나누기: 'intro'(이 활용법 소개) · 'run'(체험 화면).
    처음 들어오면 소개, 이미 하던 중이거나 다른 역할에서 개념을 들고 넘어오면 바로 체험."""
    ss = st.session_state
    if ss.get(f"{key}_prefill"):   # 다른 역할에서 개념을 들고 넘어옴 → 바로 체험
        ss[f"view_{key}"] = "run"
        return "run"
    v = ss.get(f"view_{key}")
    if v in ("intro", "run"):
        return v
    if role_done(key) or _in_progress(key):
        ss[f"view_{key}"] = "run"
        return "run"
    return "intro"


def _go_view(key: str, v: str) -> None:
    st.session_state[f"view_{key}"] = v


def role_header(key: str) -> None:
    from core import art
    r = next(x for x in data.roles()["roles"] if x["key"] == key)
    if key in ROLES5 and role_view(key) == "run":
        # 체험 화면: 머리는 작게, 소개로 돌아가는 버튼만
        with st.container(horizontal=True, key="role_runbar", vertical_alignment="center", horizontal_alignment="distribute"):
            st.markdown(f'<div class="clover-runhead">{role_badge(key, 34)}<div><b>{r["name"]} · {r["ko"]}</b>'
                        f'<span>체험 중</span></div></div>', unsafe_allow_html=True)
            st.button("이 활용법 소개", key=f"view_back_{key}", icon=":material/arrow_back:",
                      on_click=_go_view, args=(key, "intro"))
        return
    face = (art.character(key, 64, mark=False) if art.has_character(key)
            else role_badge(key, 60))
    head = (f'<div class="clover-role-head">{face}'
            f'<div><h1>{r["name"]} · {r["ko"]}</h1><div class="sub">{r["one_line"]}</div></div></div>')
    if key not in ROLES5:
        st.markdown(head, unsafe_allow_html=True)
        return
    with st.container(horizontal=True, key="role_introbar", vertical_alignment="center", horizontal_alignment="distribute"):
        st.markdown(head, unsafe_allow_html=True)
        st.button(START_LABEL[key], key=f"view_go_{key}", type="primary", icon=":material/play_arrow:",
                  on_click=_go_view, args=(key, "run"))


def role_intro_page(key: str) -> None:
    """소개 페이지 본문: 비교 그림 · 체험 흐름 · (Librarian) 생활 장면 · 아래 실행 버튼. 다 그리고 멈춘다."""
    from core import intro
    intro.render(key)
    if key == "librarian":
        from librarian import showcase
        showcase.render()
    with st.container(horizontal=True, key="role_introcta", horizontal_alignment="center"):
        st.button(f"{START_LABEL[key]} — 바로 체험해 보기", key=f"view_go2_{key}", type="primary",
                  icon=":material/play_arrow:", on_click=_go_view, args=(key, "run"))


# ---------------------------------------------------------------- 체험 화면: 실제 상황이 떠오르게 (12/14)
SCENES = {
    # key: (기기, 상황 한 줄, 창 제목)
    "advisor": ("monitor", "학기 초, 이번 학기 공부 계획을 세우려고 지도교수와 면담하는 중", "내 AI · 지도교수 면담"),
    "tutor": ("monitor", "밤 11시, 과제하다 막힌 개념을 AI 튜터에게 물어보는 중", "내 AI · 튜터 규칙 적용됨"),
    "examiner": ("tablet", "시험 사흘 전, 내가 아는지 모르는지 모의고사로 확인하는 중", "내 AI · 시험관 모드"),
    "roommate": ("messenger", "기숙사 밤, 룸메이트에게 ‘이거 내 식으로 설명해 줘’ 하는 중", "룸메이트"),
}


def scene_open(key: str):
    """체험을 실제 기기 화면 안에 넣는 틀. `with ui.scene_open('tutor'):` 로 쓰고 끝나면 scene_close."""
    dev, line, title = SCENES[key]
    st.markdown(f'<div class="scn-line">{icon("bulb", 15, ROLE_COLORS[key])}<span><b>상황</b>{line}</span></div>',
                unsafe_allow_html=True)
    box = st.container(key=f"scene_{dev}_{key}")
    box.markdown(f'<div class="scn-bar"><i></i><i></i><i></i><span>{title}</span></div>', unsafe_allow_html=True)
    return box


def scene_close(key: str) -> None:
    dev = SCENES[key][0]
    if dev == "monitor":   # 모니터 받침 + 책상(머그컵·노트·펜)
        note = ('<svg class="it" style="left:8%" width="190" height="22" viewBox="0 0 190 22">'
                '<rect x="0.5" y="6.5" width="120" height="14" rx="2" fill="#fff" stroke="#D9D2C8"/>'
                '<line x1="10" y1="11" x2="90" y2="11" stroke="#C9D7EE" stroke-width="1.5"/><line x1="10" y1="16" x2="70" y2="16" stroke="#C9D7EE" stroke-width="1.5"/>'
                '<rect x="128" y="14" width="54" height="4" rx="2" fill="#2F6BD8" transform="rotate(-8 155 16)"/></svg>')
        mug = ('<svg class="it" style="right:9%" width="44" height="26" viewBox="0 0 44 26">'
               '<rect x="1" y="4" width="30" height="22" rx="4" fill="#fff" stroke="#D9D2C8"/>'
               '<path d="M31 9 q10 0 10 6 q0 6 -10 6" fill="none" stroke="#D9D2C8" stroke-width="2.5"/>'
               '<rect x="5" y="8" width="22" height="4" rx="2" fill="#7A5440"/></svg>')
        desk = f'<div class="scn-desk">{note}{mug}</div>'
        st.markdown(f'<div class="scn-stand"><i></i><b></b>{desk}</div>', unsafe_allow_html=True)


def why_box(key: str) -> None:
    """12/14: 소개는 따로 페이지(role_intro_page)로 나눴다. 체험 화면에서는 아무것도 그리지 않는다."""
    return None


RESET_LABELS = {"quick": "⚡ 빠른 코스", "advisor": "🧭 Advisor", "librarian": "📚 Librarian", "tutor": "💬 Tutor",
                "examiner": "📝 Examiner", "roommate": "🛋️ Roommate", "takehome": "📦 가져가기"}


def _reset_selected() -> None:
    picked = st.session_state.get("reset_pick") or []
    state.reset(picked)
    st.session_state.reset_pick = []
    st.session_state._reset_msg = "초기화했어요: " + ", ".join(RESET_LABELS[r] for r in picked)


def _reset_all() -> None:
    state.reset(None)
    st.session_state.reset_pick = []
    st.session_state._reset_msg = "전체를 초기화했어요. 다음 분이 처음부터 시작할 수 있어요."
    st.session_state._go_home = True


def _settings() -> None:
    with st.popover("", icon=MATERIAL["settings"], help="시연 설정 · 처음부터 다시"):
        if llm.is_available():
            st.caption("AI 연결: ✅ 사용 가능")
        else:
            st.caption("AI 연결: ⚠️ API 키 없음 → 준비된 대체 응답으로 동작")
        st.toggle("시연 모드 (리허설 응답 재생)", key="demo_mode", disabled=not replay.has_recording(),
                  help="data/demo/recording.json 에 저장된 실제 AI 응답을 재생해요. 녹화가 없으면 꺼져 있어요.")
        st.session_state.setdefault("input_lock", True)
        st.toggle("직접 입력 잠금 (시연용)", key="input_lock",
                  help="켜 두면 맞춤형 대학의 '다른 주제 직접 입력'을 쓸 수 없어요. 시연 중에는 준비된 주제로만 진행해요.")
        design_on()
        st.toggle("디자인 필요한 곳 표시", value=st.session_state.design_marks, key="_dz_toggle",
                  on_change=lambda: st.session_state.__setitem__("design_marks", st.session_state._dz_toggle),
                  help="디자인팀이 만들 그림·캐릭터·아이콘 자리에 분홍 점선과 <디자인> 꼬리표를 보여 줘요. 시연 전에는 꺼 두세요.")
        if st.session_state.get("llm_log"):
            st.download_button("이번 AI 응답 기록 내려받기", data=replay.export_json(), file_name="recording.json",
                               mime="application/json")
        st.divider()
        st.markdown("**🔄 처음부터 다시**")
        done = {k: (bool(st.session_state.get("qc_topic")) if k == "quick"
                    else bool(st.session_state.get("setting_cards")) if k == "takehome" else role_done(k))
                for k in RESET_LABELS}
        st.pills("초기화할 기능", list(RESET_LABELS), selection_mode="multi", key="reset_pick",
                 format_func=lambda k: RESET_LABELS[k] + (" ✓" if done[k] else ""), label_visibility="collapsed")
        st.button("고른 기능만 초기화", on_click=_reset_selected, use_container_width=True,
                  disabled=not st.session_state.get("reset_pick"))
        st.button("🧹 전체 초기화 · 다음 사람", type="primary", on_click=_reset_all, use_container_width=True,
                  help="모든 체험 기록과 가져가기를 지우고 체험관 첫 화면으로 가요. 시연 모드와 AI 응답 녹화는 남아요.")


def settings_button() -> None:
    """시연 설정(톱니바퀴) 버튼. 페이지가 직접 자리를 정할 때 쓴다."""
    _settings()


def setup(title: str, role: str | None = None, tools: str | None = None) -> None:
    """role: 역할 키(진행 표시줄 + 역할 머리) 또는 'hub'(진행 표시줄만).
    tools: 시연 설정 버튼 자리. 'top'(기본, 체험 화면) · 'footer'(홈·체험관 같은 사이트 화면) · 'none'(페이지가 직접)."""
    st.markdown(CSS, unsafe_allow_html=True)
    if "design" in st.query_params:   # 주소 끝에 ?design=1 / ?design=0 으로도 켜고 끔
        st.session_state.design_marks = st.query_params["design"].lower() not in ("0", "off", "false", "no")
    if st.session_state.pop("_go_home", False):
        st.switch_page("views/landing.py")
    if msg := st.session_state.pop("_reset_msg", None):
        st.toast(msg, icon="🔄")
    tools = tools or "top"
    st.session_state._tools_footer = tools == "footer"
    if tools == "top":
        # 한 줄: (체험 화면이면) 진행 표시줄 ········ ⚙
        with st.container(horizontal=True, key="clover_topbar", vertical_alignment="center", gap="small",
                          horizontal_alignment="distribute" if role else "right"):
            if role:
                steps(role)
            _settings()
    if role and role != "hub":
        role_header(role)
        if role in ROLES5 and role_view(role) == "intro":
            role_intro_page(role)
            footer()
            st.stop()


def footer() -> None:
    st.markdown('<div class="clover-footer">팀 네잎클로버 · 창의융합프로젝트 2026<br>'
                'AI 응답은 Google Gemini로 만들어요 · 이름·연락처 같은 개인정보는 넣지 마세요<br>'
                '금리 주제 자료 출처: 한국은행, KDI 경제교육·정보센터, 정책브리핑(공식 링크로 연결)</div>', unsafe_allow_html=True)
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        st.page_link("views/feedback.py", label="의견 보내기", icon=MATERIAL["feedback"])
        if st.session_state.get("_tools_footer"):
            _settings()
