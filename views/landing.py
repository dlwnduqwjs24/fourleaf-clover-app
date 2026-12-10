"""홈(웹사이트 첫 화면): 여기가 뭐 하는 곳인지 + 바로 써 보기.
미리보기 카드의 내용은 빠른 코스의 실제 내용(data/quick_course.json)에서 가져온다."""
import streamlit as st

from core import data, ui
from quick import engine

ui.setup("홈", tools="footer")
I = ui.icon
C = ui.ROLE_COLORS
t = engine.topic("rates")

st.markdown(f"""
<style>
.ld-hero h1 {{ font-size: 2.6rem; font-weight: 800; line-height: 1.2; letter-spacing: -0.035em; margin: 14px 0 16px;
  padding: 0; color: #111827; word-break: keep-all; }}
.ld-hero h1 span {{ white-space: nowrap; }}
.ld-hero h1 em {{ font-style: normal; color: {ui.TOKENS['primary']}; }}
.ld-eyebrow {{ display:inline-flex; align-items:center; gap:7px; font-size:.85rem; font-weight:700; color:{ui.TOKENS['primary']};
  background:{ui.TOKENS['primary_soft']}; padding:5px 12px 5px 9px; border-radius:999px; }}
.ld-sub {{ font-size: 1.08rem; color:#4B5563; line-height:1.7; margin:0 0 22px; word-break: keep-all; max-width: 30em; }}
.ld-note {{ font-size:.82rem; color:#9CA3AF; margin-top:2px; display:flex; gap:14px; }}
.ld-note span {{ display:inline-flex; align-items:center; gap:4px; }}

/* 오른쪽: 실제 결과 미리보기 */
.ld-win {{ border:1px solid #E5E7EB; border-radius:18px; background:#fff; overflow:hidden;
  box-shadow: 0 24px 48px -24px rgba(16,24,40,.18); }}
.ld-bar {{ display:flex; align-items:center; gap:6px; padding:10px 14px; border-bottom:1px solid #F1F2F4; background:#FAFAFB; }}
.ld-bar i {{ width:9px; height:9px; border-radius:50%; background:#E5E7EB; display:inline-block; }}
.ld-bar b {{ margin-left:8px; font-size:.78rem; color:#6B7280; font-weight:600; }}
.ld-sec {{ padding:14px 18px; border-bottom:1px solid #F1F2F4; }}
.ld-sec:last-child {{ border-bottom:none; }}
.ld-lab {{ display:flex; align-items:center; gap:8px; font-size:.78rem; font-weight:700; color:#6B7280; margin-bottom:9px; }}
.ld-lab .clover-badge {{ border-radius:8px; }}
.ld-weeks {{ display:grid; grid-template-columns: repeat(4, 1fr); gap:6px; }}
.ld-week {{ background:#F6F7F9; border-radius:10px; padding:8px 10px; font-size:.8rem; font-weight:600; color:#111827;
  line-height:1.35; word-break: keep-all; }}
.ld-week small {{ display:block; color:#9CA3AF; font-weight:700; font-size:.7rem; margin-bottom:2px; }}
.ld-q {{ background:#F6F7F9; border-radius:4px 14px 14px 14px; padding:10px 13px; font-size:.86rem; line-height:1.5;
  color:#111827; word-break: keep-all; max-width: 92%; }}
.ld-a {{ margin:7px 0 0 auto; width:fit-content; max-width:80%; background:{C['tutor']}; color:#fff; border-radius:14px 4px 14px 14px;
  padding:8px 13px; font-size:.84rem; font-weight:600; word-break: keep-all; }}
.ld-chain {{ display:flex; align-items:stretch; gap:6px; }}
.ld-tile {{ flex:1; border:1px solid #E5E7EB; border-radius:10px; padding:8px 9px; font-size:.76rem; font-weight:600;
  line-height:1.35; color:#111827; word-break: keep-all; background:#fff; }}
.ld-tile.q {{ border-style:dashed; border-color:{C['librarian']}; color:{C['librarian']}; display:flex; align-items:center;
  justify-content:center; font-size:1.1rem; font-weight:800; background:{C['librarian']}0D; }}
.ld-arrow {{ display:flex; align-items:center; color:#D1D5DB; }}

/* 섹션 공통 */
.ld-kicker {{ font-size:.8rem; font-weight:800; color:{ui.TOKENS['primary']}; letter-spacing:.04em; margin:64px 0 6px; }}
.ld-h2 {{ font-size:1.75rem; font-weight:800; letter-spacing:-0.02em; line-height:1.35; margin:0 0 6px; word-break: keep-all; }}
.ld-lead {{ color:#6B7280; margin:0 0 22px; word-break: keep-all; }}

/* 보통은 → 이렇게 쓰면 */
.ld-row {{ display:grid; grid-template-columns: 190px 1fr 28px 1.25fr; gap:16px; align-items:center; padding:16px 4px;
  border-top:1px solid #F1F2F4; word-break: keep-all; }}
.ld-row:last-child {{ border-bottom:1px solid #F1F2F4; }}
.ld-row.head {{ padding:0 4px 8px; border-top:none; font-size:.76rem; font-weight:700; color:#9CA3AF; }}
.ld-who {{ display:flex; align-items:center; gap:11px; }}
.ld-who b {{ display:block; font-size:1rem; }}
.ld-who span {{ display:block; font-size:.8rem; color:#9CA3AF; }}
.ld-usual {{ color:#9CA3AF; font-size:.93rem; }}
.ld-ours {{ color:#111827; font-size:.98rem; font-weight:600; }}

/* 3단계 */
.ld-steps {{ display:grid; grid-template-columns: repeat(3, 1fr); gap:28px; }}
.ld-step .n {{ font-size:.8rem; font-weight:800; color:{ui.TOKENS['primary']}; }}
.ld-step .t {{ font-size:1.15rem; font-weight:800; margin:4px 0 4px; }}
.ld-step .d {{ color:#6B7280; font-size:.93rem; line-height:1.6; word-break: keep-all; }}
.ld-step .bar {{ height:3px; background:#F1F2F4; border-radius:3px; margin-bottom:14px; position:relative; }}
.ld-step .bar::after {{ content:""; position:absolute; left:0; top:0; bottom:0; width:36px; background:{ui.TOKENS['primary']}; border-radius:3px; }}

/* 지금 열린 체험 */
.st-key-ld_open {{ background:#0F172A; border-radius:22px; padding:30px 34px !important; margin-top:8px; }}
.st-key-ld_open p, .st-key-ld_open div {{ color:#E5E7EB; }}
.ld-open-t {{ font-size:1.45rem; font-weight:800; color:#fff !important; margin:6px 0 6px; word-break: keep-all; }}
.ld-open-d {{ color:#94A3B8 !important; font-size:.95rem; line-height:1.6; word-break: keep-all; }}
.ld-open-roles {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; }}
.ld-open-roles span {{ display:inline-flex; align-items:center; gap:6px; font-size:.8rem; font-weight:600; color:#CBD5E1;
  border:1px solid #334155; border-radius:999px; padding:4px 11px 4px 8px; }}
.ld-pill {{ display:inline-block; font-size:.75rem; font-weight:700; color:#6EE7B7 !important; border:1px solid #065F46;
  border-radius:999px; padding:2px 10px; }}
.st-key-ld_open [data-testid="stBaseButton-secondary"] {{ background:transparent; color:#E5E7EB; border-color:#334155; }}
.st-key-ld_open [data-testid="stBaseButton-secondary"]:hover {{ border-color:#94A3B8; color:#fff; }}
.ld-soon {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:14px; }}
.ld-soon span {{ display:inline-flex; align-items:center; gap:6px; font-size:.82rem; color:#9CA3AF; border:1px dashed #E5E7EB;
  border-radius:999px; padding:5px 12px; }}

@media (max-width: 900px) {{
  .ld-hero h1 {{ font-size: 2.1rem; }}
  .ld-hero h1 span {{ white-space: normal; }}
  .ld-row {{ grid-template-columns: 1fr; gap:6px; }}
  .ld-row .ld-arrow, .ld-row.head {{ display:none; }}
  .ld-steps {{ grid-template-columns: 1fr; }}
  .ld-weeks {{ grid-template-columns: repeat(2, 1fr); }}
}}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ 히어로
left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
with left:
    st.markdown(
        f'<div class="ld-hero"><span class="ld-eyebrow">{I("clover", 16)} AI 활용법, 보지 말고 써보세요</span>'
        f'<h1><span>커리큘럼부터 시험까지,</span><br><em>AI를 이렇게 쓰면</em><br>공부가 달라져요</h1>'
        f'<p class="ld-sub">AI에게 답만 받고 끝내지 마세요. 커리큘럼을 짜게 하고, 질문으로 빈틈을 찾게 하고, '
        f'시험과 비유로 다지는 법을 설정 없이 바로 써 봐요. 마음에 들면 내 AI로 그대로 가져가요.</p></div>',
        unsafe_allow_html=True)
    with st.container(horizontal=True, gap="small", key="ld_cta"):
        if st.button("2분 빠른 체험 시작", key="ld_quick", type="primary", icon=ui.MATERIAL["quick"]):
            st.switch_page("views/quick.py")
        if st.button("체험관 둘러보기", key="ld_browse", icon=ui.MATERIAL["experiences"]):
            st.switch_page("views/home.py")
    st.markdown(
        f'<div class="ld-note"><span>{I("lock", 14)} 회원가입 없이</span><span>{I("circle-check", 14)} 무료</span>'
        f'<span>{I("hand-click", 14)} 고르기만 하면 끝</span></div>', unsafe_allow_html=True)

with right:
    adv, lib, tut = t["advisor"], t["librarian"], t["tutor"]["rounds"][0]
    weeks = "".join(f'<div class="ld-week"><small>{i}주차</small>{w["title"]}</div>'
                    for i, w in enumerate(adv["weeks"], 1))
    ok = next(o for o in tut["options"] if o["ok"])
    steps_ = lib["steps"]
    g = lib["guess_at"]          # 빠른 코스에서 맞히는 칸
    chain_items = [steps_[g - 2]["text"], steps_[g - 1]["text"], None]
    arrow = f'<span class="ld-arrow">{I("chevron-right", 16)}</span>'
    chain = arrow.join(f'<div class="ld-tile q">?</div>' if x is None else f'<div class="ld-tile">{x}</div>'
                       for x in chain_items)
    st.markdown(
        f'<div class="ld-win"><div class="ld-bar"><i></i><i></i><i></i><b>빠른 코스 · {t["title"]}</b></div>'
        f'<div class="ld-sec"><div class="ld-lab">{ui.role_badge("advisor", 24)} Advisor가 짠 4주 커리큘럼</div>'
        f'<div class="ld-weeks">{weeks}</div></div>'
        f'<div class="ld-sec"><div class="ld-lab">{ui.role_badge("tutor", 24)} Tutor는 답 대신 질문해요</div>'
        f'<div class="ld-q">{tut["question"]}</div><div class="ld-a">{ok["text"]}</div></div>'
        f'<div class="ld-sec"><div class="ld-lab">{ui.role_badge("librarian", 24)} Librarian 도미노 · 다음 칸을 맞혀 봐요</div>'
        f'<div class="ld-chain">{chain}</div></div></div>',
        unsafe_allow_html=True)

# ------------------------------------------------------------------ 보통은 → 이렇게 쓰면
ROWS = [
    ("advisor", "“금리 공부법 알려줘” → 누구에게나 같은 일반론",
     "AI가 먼저 목표와 수준을 묻고, 나에게 맞는 4주 커리큘럼을 짜요"),
    ("librarian", "출처를 알 수 없는 설명을 그대로 믿기",
     "공식 자료만 넣어서, 듣고·따라가고·한눈에 보는 학습물로 바꿔요"),
    ("tutor", "모르는 문제의 답을 바로 받기",
     "답 대신 질문을 받으며, 내가 어디서 막히는지 스스로 찾아요"),
    ("examiner", "문제 풀고 채점하면 끝",
     "틀린 것과 헷갈린 것으로 오답노트와 정리지를 만들어요"),
    ("roommate", "교과서 같은 설명을 한 번 더 듣기",
     "내 관심사로 비유하고, 비유가 안 맞는 곳까지 짚어요"),
]
names = {r["key"]: r for r in data.roles()["roles"]}
rows = "".join(
    f'<div class="ld-row"><div class="ld-who">{ui.role_badge(k, 40)}<div><b>{names[k]["name"]}</b>'
    f'<span>{names[k]["ko"]}</span></div></div><div class="ld-usual">{usual}</div>'
    f'<span class="ld-arrow">{I("arrow-right", 18)}</span><div class="ld-ours">{ours}</div></div>'
    for k, usual, ours in ROWS)
st.markdown(
    '<div class="ld-kicker">다섯 가지 AI 활용법</div>'
    '<div class="ld-h2">같은 AI, 쓰는 법만 바꿨어요</div>'
    '<p class="ld-lead">AI에게 다섯 가지 역할을 맡기면, 답만 받던 AI가 공부 전 과정을 함께하는 교수진이 돼요.</p>'
    '<div class="ld-row head"><div>역할</div><div>보통은</div><div></div><div>네잎클로버에서는</div></div>'
    + rows, unsafe_allow_html=True)

# ------------------------------------------------------------------ 이용 방법
st.markdown(
    '<div class="ld-kicker">이용 방법</div><div class="ld-h2">고르고, 써 보고, 가져가요</div>'
    '<p class="ld-lead">프롬프트와 설정은 네잎클로버가 미리 해 두었어요.</p>'
    '<div class="ld-steps">'
    '<div class="ld-step"><div class="bar"></div><div class="n">01</div><div class="t">고르기</div>'
    '<div class="d">공부할 주제와 써 볼 AI 활용법을 골라요. 처음이라면 2~3분 빠른 코스로 다섯 가지를 한 번에 둘러봐요.</div></div>'
    '<div class="ld-step"><div class="bar"></div><div class="n">02</div><div class="t">써 보기</div>'
    '<div class="d">직접 해보기에서는 AI가 내 답을 읽고 그 자리에서 커리큘럼·질문·시험·비유를 만들어요.</div></div>'
    '<div class="ld-step"><div class="bar"></div><div class="n">03</div><div class="t">가져가기</div>'
    '<div class="d">마음에 든 활용법만 골라, 내 AI에 붙여 넣을 프롬프트와 이어 쓰는 순서를 받아 가요.</div></div>'
    '</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ 지금 열린 체험
exp = next(e for e in data.experiences() if e["status"] == "ready")
soon = [e for e in data.experiences() if e["status"] != "ready"]
st.markdown('<div class="ld-kicker">지금 열린 체험</div>', unsafe_allow_html=True)
with st.container(key="ld_open"):
    a, b = st.columns([2.2, 1], gap="large", vertical_alignment="center")
    with a:
        chips = "".join(f'<span>{I(ui.ROLE_ICON[r["key"]], 15, C[r["key"]])} {r["name"]} · {r["ko"]}</span>'
                        for r in data.roles()["roles"])
        st.markdown(
            f'<span class="ld-pill">{exp["minutes"]}</span>'
            f'<div class="ld-open-t">{exp["title"]}</div><div class="ld-open-d">{exp["one_line"]}</div>'
            f'<div class="ld-open-roles">{chips}</div>', unsafe_allow_html=True)
    with b:
        if st.button("빠른 코스 시작", key="ld_quick2", type="primary", icon=ui.MATERIAL["quick"],
                     use_container_width=True):
            st.switch_page("views/quick.py")
        if st.button("직접 해보기", key="ld_full", icon=ui.MATERIAL["hub"], use_container_width=True):
            st.switch_page("views/hub.py")
if soon:
    st.markdown('<div class="ld-soon">' + "".join(
        f'<span>{I("lock", 14)} {e["title"]} · 준비 중</span>' for e in soon) + '</div>', unsafe_allow_html=True)

ui.footer()
