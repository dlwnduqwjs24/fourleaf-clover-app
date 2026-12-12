"""체험 소개: AI로 나만의 맞춤형 대학 만들기.
어떻게 쓰는 방식인지 → 좋은 점 → 주제 고르기 → 시작(빠른 코스 / 직접 해보기) → 교수진 카드."""
import streamlit as st

from core import art, blocks, data, ui
from quick import engine as q

ui.setup("맞춤형 대학", role="hub")
blocks.css()
T, I, C = ui.TOKENS, ui.icon, ui.ROLE_COLORS
ss = st.session_state
roles = data.roles()["roles"]
topics = q.topics()
ss.setdefault("topic_key", topics[0]["key"])
TOPIC_ICON = {"rates": "chart-line", "derivative": "math-function", "english": "language", "japanese": "language",
              "newton": "apple", "python-loop": "brand-python"}

st.markdown(f"""
<style>
/* 공부 한 바퀴 흐름 */
.flow {{ display:flex; align-items:stretch; gap:0; background:#fff; border:1px solid {T['border']}; border-radius:24px;
  padding:22px 18px; overflow-x:auto; }}
.flow .st {{ flex:1; min-width:120px; text-align:center; word-break: keep-all; }}
.flow .st .b {{ width:56px; height:56px; margin:0 auto 10px; border-radius:18px; display:flex; align-items:center; justify-content:center; }}
.flow .st .k {{ font-size:.75rem; font-weight:800; letter-spacing:.03em; }}
.flow .st .n {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.02rem; margin:2px 0; color:{T['text']}; }}
.flow .st .d {{ font-size:.8rem; color:{T['muted']}; line-height:1.45; padding:0 6px; }}
.flow .ar {{ display:flex; align-items:center; color:#C9CEC9; padding-top:0; }}
.flow-cap {{ font-size:.86rem; color:{T['muted']}; margin:10px 2px 0; word-break: keep-all; }}
.good {{ display:grid; grid-template-columns: repeat(3,1fr); gap:14px; margin-top:18px; }}
.good > div {{ background:{T['soft']}; border-radius:20px; padding:20px 22px; word-break: keep-all; }}
.good .from {{ font-size:.82rem; color:#9AA39D; text-decoration: line-through; text-decoration-color:#D9483B88; }}
.good .to {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.12rem; color:{T['primary']}; margin:4px 0 6px; }}
.good .d {{ font-size:.88rem; color:#4B5650; line-height:1.55; }}
/* 주제 카드: 카드 전체가 버튼 */
.tpc {{ background:#fff; border:1.5px solid {T['border']}; border-radius:20px; padding:18px 18px 16px; height:100%;
  transition: border-color .12s, box-shadow .12s, transform .12s; word-break: keep-all; position:relative; }}
.tpc .ic {{ width:42px; height:42px; border-radius:13px; background:{T['soft']}; display:flex; align-items:center; justify-content:center; }}
.tpc .s {{ font-size:.75rem; font-weight:700; color:{T['muted']}; margin-top:12px; }}
.tpc .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.12rem; color:{T['text']}; margin:2px 0 4px; }}
.tpc .d {{ font-size:.84rem; color:#4B5650; line-height:1.45; }}
.tpc .ck {{ position:absolute; top:14px; right:14px; width:26px; height:26px; border-radius:50%; border:1.5px solid {T['border']};
  display:flex; align-items:center; justify-content:center; }}
.tpc.on {{ border-color:{T['primary']}; box-shadow: 0 0 0 3px {T['primary']}22; }}
.tpc.on .ic {{ background:{T['lime']}; }}
.tpc.on .ck {{ background:{T['primary']}; border-color:{T['primary']}; }}
[class*="st-key-tpc_"] {{ position:relative; }}
[class*="st-key-tpc_"]:hover .tpc {{ transform: translateY(-2px); border-color:{T['primary']}88; }}
[class*="st-key-tpc_"] .stButton {{ position:static !important; }}
[class*="st-key-tpc_"] .stButton > button {{ position:absolute !important; inset:0; opacity:0; z-index:2; height:100%; }}
[class*="st-key-tpc_"] [data-testid="stElementContainer"]:has(.stButton) {{ position:static !important; height:0; margin:0; }}
/* 시작 방법 */
.st-key-hub_go_quick_box, .st-key-hub_go_full {{ border-radius:24px; padding:24px 26px 22px !important; height:100%; }}
.st-key-hub_go_quick_box {{ background:{T['lime']}; }}
.st-key-hub_go_full {{ background:{T['primary']}; }}
.go {{ word-break: keep-all; }}
.go.f {{ color:#E3EEE6; }}
.go .k {{ font-size:.78rem; font-weight:800; letter-spacing:.03em; }}
.go .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.4rem; margin:6px 0 6px; }}
.go.q .t {{ color:{T['primary']}; }} .go.f .t {{ color:#fff; }}
.go .d {{ font-size:.92rem; line-height:1.6; }}
.go.q .d {{ color:#2F4A3B; }}
.go ul {{ margin:12px 0 0; padding-left:1.1rem; font-size:.86rem; line-height:1.7; }}
.st-key-hub_go_full .stButton > button {{ background:#fff !important; color:{T['primary']} !important; border-color:#fff !important; }}
/* 교수진 카드 (MBTI 결과 카드 느낌) */
.pc {{ background:#fff; border:1px solid {T['border']}; border-radius:24px; overflow:hidden; height:100%; word-break: keep-all; }}
.pc .top {{ position:relative; height:170px; display:flex; align-items:flex-end; justify-content:center; }}
.pc .mb {{ position:absolute; top:14px; left:16px; font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.5rem;
  letter-spacing:.04em; }}
.pc .stg {{ position:absolute; top:18px; right:14px; font-size:.72rem; font-weight:800; background:#fff; border-radius:999px; padding:2px 9px; }}
.pc .body {{ padding:16px 18px 18px; }}
.pc .nm {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.15rem; color:{T['text']}; }}
.pc .nm small {{ font-family:Pretendard, sans-serif; font-weight:600; font-size:.8rem; color:{T['muted']}; margin-left:4px; }}
.pc .nk {{ font-size:.86rem; font-weight:700; margin:2px 0 10px; }}
.pc .qt {{ background:{T['soft']}; border-radius:4px 14px 14px 14px; padding:9px 12px; font-size:.84rem; color:#33403A; line-height:1.45; }}
.pc .pp {{ font-size:.84rem; color:#4B5650; line-height:1.5; margin:10px 0 8px; }}
.pc .tg span {{ display:inline-block; font-size:.74rem; font-weight:700; color:{T['muted']}; margin-right:8px; }}
[class*="st-key-pc_"] {{ position:relative; }}
[class*="st-key-pc_"]:hover .pc {{ box-shadow: 0 16px 30px -20px rgba(19,62,45,.5); transform: translateY(-3px); }}
.pc {{ transition: transform .15s, box-shadow .15s; }}
[class*="st-key-pc_"] [data-testid="stPageLink"] {{ position: static !important; }}
[class*="st-key-pc_"] [data-testid="stPageLink"] a {{ position: absolute !important; inset: 0; opacity: 0; z-index: 2; }}
[class*="st-key-pc_"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {{ position: static !important; height:0; margin:0; }}
@media (max-width: 900px) {{ .good {{ grid-template-columns: 1fr; }} }}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ 머리
blocks.crumb([("체험관", "views/home.py", None), ("개인 학습", "views/category.py", {"c": "study"}),
              ("AI로 나만의 맞춤형 대학 만들기", None, None)], "hub")
st.markdown('<div class="pg-h1">AI로 나만의 <span class="hand">맞춤형 대학</span> 만들기</div>'
            '<p class="pg-lead">AI 하나에 대학의 다섯 역할을 맡겨서, 혼자서도 대학처럼 배우는 활용법이에요.</p>',
            unsafe_allow_html=True)

# ------------------------------------------------------------------ 이렇게 써요
flow = []
for r in roles:
    c = C[r["key"]]
    flow.append(f'<div class="st"><div class="b" style="background:{c}17">{I(ui.ROLE_ICON[r["key"]], 28, c)}</div>'
                f'<div class="k" style="color:{c}">{r["stage"]}</div><div class="n">{r["name"]}</div>'
                f'<div class="d">{r["one_line"]}</div></div>')
arrow = f'<div class="ar">{I("chevron-right", 20)}</div>'
st.markdown('<div class="sec-k" style="margin-top:28px">이 체험은 AI를 이렇게 써요</div>'
            '<div class="sec-h">질문 하나로 끝내지 않고, 공부 한 바퀴를 같이 돌아요</div>'
            f'<div class="flow">{arrow.join(flow)}</div>'
            '<div class="flow-cap">앞 역할이 만든 결과(커리큘럼, 헷갈린 개념)를 다음 역할이 이어받아요. '
            '그래서 매번 처음부터 설명하지 않아도 돼요.</div>'
            '<div class="good">'
            '<div><div class="from">답 하나 받고 끝</div><div class="to">계획부터 복습까지</div>'
            '<div class="d">무엇을, 어떤 순서로, 얼마나 할지까지 AI가 같이 정해요.</div></div>'
            '<div><div class="from">누구에게나 같은 설명</div><div class="to">내 목표·시간에 맞춰</div>'
            '<div class="d">목표, 아는 정도, 공부할 수 있는 시간을 먼저 묻고 그만큼만 담아요.</div></div>'
            '<div><div class="from">프롬프트 직접 쓰기</div><div class="to">써 보고 그대로 가져가기</div>'
            '<div class="d">여기서 써 본 역할의 프롬프트와 규칙을 내 AI에 붙여 넣기만 하면 돼요.</div></div>'
            '</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ 주제 고르기
st.markdown('<div class="sec-k">1. 주제 고르기</div><div class="sec-h">무엇을 배워 볼까요?</div>'
            '<p class="sec-lead">고른 주제로 다섯 역할이 모두 진행돼요.</p>', unsafe_allow_html=True)


def _pick(k: str) -> None:
    ss.topic_key = k


for col, t in zip(st.columns(len(topics), gap="small"), topics):
    on = ss.topic_key == t["key"]
    with col, st.container(key=f"tpc_{t['key']}"):
        st.markdown(f'<div class="tpc{" on" if on else ""}"><span class="ck">{I("check", 15, "#fff", 2.6) if on else ""}</span>'
                    f'<div class="ic">{I(TOPIC_ICON.get(t["key"], "notebook"), 22, T["primary"])}</div>'
                    f'<div class="s">{t["subject"]}</div><div class="t">{t["title"]}</div>'
                    f'<div class="d">{t["one_line"]}</div></div>', unsafe_allow_html=True)
        st.button(f"{t['title']} 고르기", key=f"tpcb_{t['key']}", on_click=_pick, args=(t["key"],))

lock = ss.get("input_lock", True)
ci, cn = st.columns([3, 2], vertical_alignment="bottom")
custom = ci.text_input("다른 주제 직접 입력", key="topic_custom", disabled=lock,
                       placeholder="예: 선형대수의 고유값, 토익 리스닝 Part 3",
                       help="시연 중에는 잠겨 있어요. 설정(톱니바퀴)에서 잠금을 풀 수 있어요." if lock else None)
cn.markdown(f'<div class="clover-muted" style="padding-bottom:10px">'
            f'{I("lock", 14) + " 시연 중에는 준비된 주제로만 진행해요." if lock else "직접 입력한 주제는 직접 해보기(AI)로만 진행돼요."}</div>',
            unsafe_allow_html=True)
if custom and not lock:
    ss.topic_key = "custom"
cur = next((t for t in topics if t["key"] == ss.topic_key), None)
cur_title = cur["title"] if cur else (custom or "직접 입력한 주제")

# ------------------------------------------------------------------ 시작
st.markdown(f'<div class="sec-k">2. 시작하기</div><div class="sec-h">‘{cur_title}’로 어떻게 시작할까요?</div>',
            unsafe_allow_html=True)
a, b = st.columns(2, gap="medium")
with a, st.container(key="hub_go_quick_box"):
    st.markdown('<div class="go q"><div class="k">빠른 코스 · 2~3분</div><div class="t">고르기만 하며 다섯 역할 둘러보기</div>'
                '<div class="d">AI가 미리 만들어 둔 결과를 보면서, 선택지를 눌러 한 바퀴를 빠르게 돌아요.</div>'
                '<ul><li>기다림 없음 · 처음이라면 추천</li><li>끝에서 내 AI용 프롬프트를 받아 가요</li></ul></div>',
                unsafe_allow_html=True)
    if st.button("빠른 코스 시작", key="hub_quick", type="primary", icon=ui.MATERIAL["quick"], disabled=cur is None,
                 use_container_width=True):
        ss._qc_jump = cur["key"]
        st.switch_page("views/quick.py")
with b, st.container(key="hub_go_full"):
    st.markdown('<div class="go f"><div class="k">직접 해보기</div><div class="t">AI가 그 자리에서 만들어 주기</div>'
                '<div class="d">내 답을 AI가 읽고 커리큘럼·질문·시험·비유를 새로 만들어요. 지도교수부터 차례로 진행해요.</div>'
                '<ul><li>역할마다 3~5분</li><li>원하는 역할만 골라 써도 돼요</li></ul></div>', unsafe_allow_html=True)
    if st.button("지도교수부터 시작", key="hub_full", icon=ui.MATERIAL["advisor"], use_container_width=True):
        st.switch_page("views/advisor.py")

# ------------------------------------------------------------------ 교수진
st.markdown('<div class="sec-k">교수진 소개</div><div class="sec-h">나만의 교수진 다섯 명</div>'
            '<p class="sec-lead">성격으로 치면 이런 사람들이에요. 카드를 누르면 그 역할만 바로 써 볼 수 있어요.</p>',
            unsafe_allow_html=True)
for row in (roles[:3], roles[3:]):
    cols = st.columns(3, gap="small")
    for col, r in zip(cols, row):
        c = C[r["key"]]
        done = ' · ✓ 써 봤어요' if ui.role_done(r["key"]) else ""
        with col, st.container(key=f"pc_{r['key']}"):
            st.markdown(
                f'<div class="pc"><div class="top" style="background:linear-gradient(180deg,{c}14,{c}2E)">'
                f'<span class="mb" style="color:{c}">{r["mbti"]}</span><span class="stg" style="color:{c}">{r["stage"]}{done}</span>'
                f'<div style="margin-bottom:-2px">{art.character(r["key"], 140)}</div></div>'
                f'<div class="body"><div class="nm">{r["name"]}<small>{r["ko"]}</small></div>'
                f'<div class="nk" style="color:{c}">{r["nick"]}</div><div class="qt">“{r["quote"]}”</div>'
                f'<div class="pp">{r["one_line"]}</div>'
                f'<div class="tg">{"".join(f"<span>#{x}</span>" for x in r["tags"])}</div></div></div>',
                unsafe_allow_html=True)
            st.page_link(ui.ROLE_PAGES[r["key"]], label=f"{r['name']} 써 보기")
    if len(row) < 3:
        with cols[2]:
            st.markdown(f'<div class="pc" style="display:flex;flex-direction:column;justify-content:center;padding:26px;'
                        f'background:{T["soft"]};border-style:dashed">'
                        f'<div>{I("package", 30, T["primary"])}</div><div class="nm" style="margin-top:10px">다 써 봤다면</div>'
                        f'<div class="pp">써 본 역할의 프롬프트·규칙·순서를 모아 내 AI로 가져가요.</div></div>',
                        unsafe_allow_html=True)
            if st.button("가져가기", key="hub_take", icon=ui.MATERIAL["takehome"]):
                st.switch_page("views/takehome.py")

ui.footer()
