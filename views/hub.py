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
TOPIC_ICON = {"rates": "chart-line", "derivative": "math-function", "english": "messages", "japanese": "language",
              "newton": "apple", "python-loop": "brand-python"}

st.markdown(f"""
<style>
/* 공부 한 바퀴 흐름 */
.flow {{ display:flex; align-items:stretch; gap:0; background:#fff; border:1px solid {T['border']}; border-radius:12px;
  padding:22px 18px; overflow-x:auto; }}
.flow .st {{ flex:1; min-width:120px; text-align:center; word-break: keep-all; }}
.flow .st .b {{ width:56px; height:56px; margin:0 auto 10px; border-radius:12px; display:flex; align-items:center; justify-content:center; }}
.flow .st .k {{ font-size:.75rem; font-weight:800; letter-spacing:.03em; }}
.flow .st .n {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.02rem; margin:2px 0; color:{T['text']}; }}
.flow .st .d {{ font-size:.8rem; color:{T['muted']}; line-height:1.45; padding:0 6px; }}
.flow .ar {{ display:flex; align-items:center; color:#C9CEC9; padding-top:0; }}
.flow-cap {{ font-size:.86rem; color:{T['muted']}; margin:10px 2px 0; word-break: keep-all; }}
.good {{ display:grid; grid-template-columns: repeat(3,1fr); gap:14px; margin-top:18px; }}
.good > div {{ background:{T['soft']}; border-radius:12px; padding:20px 22px; word-break: keep-all; }}
.good .from {{ font-size:.82rem; color:#9AA39D; text-decoration: line-through; text-decoration-color:#D9483B88; }}
.good .to {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.12rem; color:{T['primary']}; margin:4px 0 6px; }}
.good .d {{ font-size:.88rem; color:#4B5650; line-height:1.55; }}
/* 주제 카드: 카드 전체가 버튼 */
.tpc {{ background:#fff; border:1.5px solid {T['border']}; border-radius:12px; padding:18px 18px 16px; height:100%;
  transition: border-color .12s, box-shadow .12s, transform .12s; word-break: keep-all; position:relative; }}
.tpc .ic {{ width:42px; height:42px; border-radius:10px; background:{T['soft']}; display:flex; align-items:center; justify-content:center; }}
.tpc .s {{ font-size:.75rem; font-weight:700; color:{T['muted']}; margin-top:12px; }}
.tpc .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.12rem; color:{T['text']}; margin:2px 0 4px; }}
.tpc .d {{ font-size:.84rem; color:#4B5650; line-height:1.45; }}
.tpc .ck {{ position:absolute; top:14px; right:14px; width:26px; height:26px; border-radius:50%; border:1.5px solid {T['border']};
  display:flex; align-items:center; justify-content:center; }}
.tpc.on {{ border-color:{T['primary']}; box-shadow: 0 0 0 3px {T['primary']}22; }}
.tpc.on .ic {{ background:{T['lime']}; }}
.tpc.on .ck {{ background:{T['primary']}; border-color:{T['primary']}; }}
[class*="st-key-tpc_"] {{ position:relative; }}
[class*="st-key-tpc_"]:hover .tpc {{ transform:none; border-color:{T['primary']}88; }}
[class*="st-key-tpc_"] .stButton {{ position:static !important; }}
[class*="st-key-tpc_"] .stButton > button {{ position:absolute !important; inset:0; opacity:0; z-index:2; height:100%; }}
[class*="st-key-tpc_"] [data-testid="stElementContainer"]:has(.stButton) {{ position:static !important; height:0; margin:0; }}
/* 시작: 큰 버튼 하나 */
.st-key-hub_start {{ background:{T['primary']}; border-radius:12px; padding:30px 34px 28px !important; margin-top:40px; }}
.st-key-hub_start .go-k {{ font-size:.8rem; font-weight:800; color:{T['lime']}; letter-spacing:.04em; }}
.st-key-hub_start .go-t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.6rem; color:#fff; margin:6px 0 6px; word-break: keep-all; }}
.st-key-hub_start .go-d {{ color:#B9CFC1; margin-bottom:14px; word-break: keep-all; }}
.st-key-hub_start .stButton > button {{ background:{T['lime']} !important; color:{T['primary']} !important; border:none !important;
  min-height:60px; font-size:1.15rem !important; font-weight:800 !important; }}
.st-key-hub_start .stButton > button p {{ font-size:1.15rem !important; font-weight:800 !important; }}
/* 교수진 카드: 다섯 장이 한 줄로 이어져 '공부 한 바퀴'가 된다 */
.st-key-profs_all [data-testid="stHorizontalBlock"] {{ gap: 0 !important; }}
.pc {{ background:#fff; border:1px solid {T['border']}; border-left:none; height:100%; word-break: keep-all; padding:0 0 16px;
  display:flex; flex-direction:column; }}
.pc.first {{ border-left:1px solid {T['border']}; border-radius:12px 0 0 12px; }}
.pc.last {{ border-radius:0 12px 12px 0; }}
.pc .trk {{ position:relative; height:44px; }}
.pc .trk .ln {{ position:absolute; left:0; right:0; top:22px; height:2px; background:#DDE3E0; }}
.pc.first .trk .ln {{ left:50%; }}
.pc.last .trk .ln {{ right:50%; }}
.pc .trk .nd {{ position:absolute; left:50%; top:22px; transform:translate(-50%,-50%); width:26px; height:26px; border-radius:50%;
  color:#fff; font-size:.78rem; font-weight:800; display:flex; align-items:center; justify-content:center; box-shadow:0 0 0 4px #fff; }}
.pc .stg {{ text-align:center; font-size:.74rem; font-weight:800; letter-spacing:.02em; margin-top:-2px; }}
.pc .face {{ display:flex; justify-content:center; margin:12px 0 10px; }}
.pc .fc {{ width:64px; height:64px; border-radius:16px; display:flex; align-items:center; justify-content:center; }}
.pc .body {{ padding:0 14px; text-align:center; display:flex; flex-direction:column; flex:1; }}
.pc .nm {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.08rem; color:{T['text']}; }}
.pc .ko {{ font-size:.78rem; color:{T['muted']}; margin-top:1px; }}
.pc .ko .dn {{ margin-left:6px; color:{T['primary']}; font-weight:700; }}
.pc .nk {{ font-size:.8rem; font-weight:700; margin:8px 0 8px; }}
.pc .qt {{ background:{T['soft']}; border-radius:8px; padding:8px 10px; font-size:.78rem; color:#33403A; line-height:1.45; flex:1; }}
.pc .go {{ font-size:.78rem; font-weight:700; margin-top:10px; opacity:.0; transition:opacity .15s; }}
[class*="st-key-pc_"]:hover .go {{ opacity:1; }}
[class*="st-key-pc_"]:hover .pc {{ background:#FBFCFB; }}
.loop {{ position:relative; margin-top:4px; }}
.loop svg {{ display:block; width:100%; height:34px; }}
.loop .ah {{ position:absolute; left:calc(10% - 5px); top:-3px; border-left:5px solid transparent; border-right:5px solid transparent;
  border-bottom:8px solid #9AA6A0; }}
.loop .lt {{ text-align:center; font-size:.86rem; color:{T['muted']}; margin-top:6px; }}
.loop .lt b {{ color:{T['text']}; }}
.st-key-hub_takebar {{ margin-top:22px; border:1px solid {T['border']}; border-radius:10px; padding:14px 18px; background:{T['soft']};
  justify-content:space-between; }}
.tk {{ display:flex; gap:12px; align-items:center; }}
.tk b {{ display:block; font-size:.98rem; }}
.tk span {{ font-size:.86rem; color:{T['muted']}; }}
@media (max-width: 900px) {{ .pc, .pc.first, .pc.last {{ border:1px solid {T['border']}; border-radius:10px; margin-bottom:8px; }}
  .pc .trk .ln {{ display:none; }} .loop {{ display:none; }} }}
[class*="st-key-pc_"] {{ position:relative; }}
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
            '<p class="pg-lead">AI 하나에 대학의 다섯 역할을 맡겨서, 혼자서도 대학처럼 배우는 활용법이에요. '
            '아래에서 어떻게 쓰는지 보고, 주제를 골라 바로 시작해요.</p>',
            unsafe_allow_html=True)

# ------------------------------------------------------------------ 이렇게 써요
flow = []
for r in roles:
    c = C[r["key"]]
    face = (art.character(r["key"], 56, mark=False) if art.has_character(r["key"])
            else f'<div class="b" style="background:{c}17">{I(ui.ROLE_ICON[r["key"]], 28, c)}</div>')
    flow.append(f'<div class="st">{face}'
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
with st.container(key="hub_start"):
    st.markdown(f'<div class="go-k">2. 체험 시작</div><div class="go-t">‘{cur_title}’로 지도교수부터 만나 볼게요</div>'
                '<div class="go-d">질문에 답하면 AI가 그 자리에서 커리큘럼·질문·시험·비유를 만들어요. 역할마다 3~5분이에요.</div>',
                unsafe_allow_html=True)
    if st.button("체험 시작하기", key="hub_full", type="primary", icon=":material/arrow_forward:", use_container_width=True):
        st.switch_page("views/advisor.py")

# ------------------------------------------------------------------ 교수진
st.markdown('<div class="sec-k">교수진 소개</div><div class="sec-h">나만의 교수진 다섯 명</div>'
            '<p class="sec-lead">차례대로 만나도 되고, 카드를 눌러 한 명만 먼저 만나도 돼요.</p>',
            unsafe_allow_html=True)
ui.dz_note("교수진 카드 다섯 장 (1차 완성)",
           "다섯 카드가 한 줄로 이어져 ‘공부 한 바퀴’가 되는 구성 · 더 다듬을 때도 이어지는 느낌 유지")
if ui.design_on():
    st.markdown('<style>.st-key-profs_all { outline: 2px dashed #E5007E; outline-offset: 8px; border-radius: 10px; }</style>',
                unsafe_allow_html=True)
with st.container(key="profs_all"):
    cols = st.columns(5, gap="small")
    for col, (i, r) in zip(cols, enumerate(roles, 1)):
        c = C[r["key"]]
        done = '<span class="dn">써 봤어요</span>' if ui.role_done(r["key"]) else ""
        pos = "first" if i == 1 else ("last" if i == len(roles) else "")
        face = (art.character(r["key"], 64) if art.has_character(r["key"])
                else f'<span class="fc" style="background:{c}12;color:{c}">{I(ui.ROLE_ICON[r["key"]], 30, c, 1.7)}</span>')
        with col, st.container(key=f"pc_{r['key']}"):
            st.markdown(
                f'<div class="pc {pos}"><div class="trk"><span class="ln"></span>'
                f'<span class="nd" style="background:{c}">{i}</span></div>'
                f'<div class="stg" style="color:{c}">{r["stage"]}</div>'
                f'<div class="face">{face}</div>'
                f'<div class="body"><div class="nm">{r["name"]}</div><div class="ko">{r["ko"]}{done}</div>'
                f'<div class="nk" style="color:{c}">{r["nick"]}</div><div class="qt">“{r["quote"]}”</div>'
                f'<div class="go" style="color:{c}">써 보기 →</div></div></div>',
                unsafe_allow_html=True)
            st.page_link(ui.ROLE_PAGES[r["key"]], label=f"{r['name']} 써 보기")
    st.markdown(
        '<div class="loop"><svg viewBox="0 0 1000 34" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M900 0 V18 Q900 28 890 28 H110 Q100 28 100 18 V6" fill="none" stroke="#9AA6A0" stroke-width="1.5" '
        'stroke-dasharray="5 5" vector-effect="non-scaling-stroke"/></svg><span class="ah"></span>'
        '<div class="lt">기억한 것으로 다음 계획을 다시 세우면, <b>다섯이 모여 공부 한 바퀴</b>가 돼요.</div></div>',
        unsafe_allow_html=True)

with st.container(key="hub_takebar", horizontal=True, vertical_alignment="center"):
    st.markdown(f'<div class="tk">{I("package", 22, T["primary"])}<div><b>다 써 봤다면</b>'
                f'<span>써 본 역할의 프롬프트·규칙·순서를 모아 내 AI로 가져가요.</span></div></div>',
                unsafe_allow_html=True)
    if st.button("가져가기", key="hub_take", icon=ui.MATERIAL["takehome"]):
        st.switch_page("views/takehome.py")

ui.footer()
