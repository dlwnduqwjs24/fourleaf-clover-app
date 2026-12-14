"""소개: 처음 온 사람이 '여기가 뭐 하는 곳인지' 알 수 있게 하는 웹사이트 소개 페이지."""
import streamlit as st

from core import art, data, ui

ui.setup("소개", tools="footer")
site = data.site()

st.markdown("""
<style>
.ab-sec { font-size: .8rem; font-weight: 800; color: #133E2D; letter-spacing: .06em; margin: 36px 0 4px; }
.ab-h { font-size: 1.5rem; font-weight: 800; line-height: 1.35; margin: 0 0 14px; word-break: keep-all; }
.ab-card { background:#fff; border:1px solid #E5E7EB; border-radius:10px; padding:18px 20px; height:100%; word-break: keep-all; }
.ab-card .i { display:flex; }
.ab-card .t { font-weight: 800; font-size: 1.05rem; margin: 6px 0 4px; }
.ab-card .d { color:#6B7280; font-size: .93rem; line-height: 1.55; }
.ab-num { width:30px; height:30px; border-radius:50%; background:#E6EFE8; color:#133E2D; display:flex; align-items:center;
  justify-content:center; font-weight:800; margin-bottom:8px; }
.ab-role { display:flex; gap:12px; align-items:flex-start; padding: 12px 0; border-top: 1px solid #F3F4F6; word-break: keep-all; }
.ab-role:first-child { border-top: none; padding-top: 0; }
.ab-role .n { font-weight: 800; }
.ab-role .o { color:#374151; font-size:.93rem; }
.ab-role .g { color:#6B7280; font-size:.85rem; margin-top:2px; }
</style>
""", unsafe_allow_html=True)

st.markdown(
    """<div class="clover-hero">
      <div class="eyebrow">네잎클로버 소개</div>
      <h1>좋은 AI 활용법을<br>먼저 써 보는 곳</h1>
      <p>네잎클로버는 좋은 AI 활용법을 <b>설정 없이 먼저 써 보고</b>,<br>
      마음에 들면 <b>내 AI로 그대로 가져가게</b> 도와주는 체험 플랫폼이에요.</p>
    </div>""",
    unsafe_allow_html=True,
)


def cards(items: list[tuple[str, str, str]]) -> None:
    for col, (i, t, d) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="ab-card"><div class="i">{ui.role_badge(i, 38) if i in ui.ROLE_ICON else ui.icon(i, 26, ui.TOKENS["primary"])}</div><div class="t">{t}</div><div class="d">{d}</div></div>',
                     unsafe_allow_html=True)


# ------------------------------------------------------------------ 이런 분께
st.markdown('<div class="ab-sec">이런 분께 좋아요</div><div class="ab-h">AI는 매일 쓰는데, 늘 답만 받고 끝난다면</div>',
            unsafe_allow_html=True)
cards([
    ("message-circle", "답만 받고 끝나는 분", "과제·문제 풀이에 AI를 쓰지만, 정작 공부에 도움이 되는지는 잘 모르겠는 분"),
    ("player-play", "영상은 봤는데 막힌 분", "AI 활용법 영상을 보고 따라 하려다 가입·설정·프롬프트에서 멈춘 분"),
    ("target", "제대로 써 보고 싶은 분", "내 공부 방식에 맞는 AI 활용법을 찾아, 꾸준히 쓰고 싶은 분"),
])

# ------------------------------------------------------------------ 할 수 있는 것
st.markdown('<div class="ab-sec">할 수 있는 것</div><div class="ab-h">써 보고, 고르고, 가져가요</div>', unsafe_allow_html=True)
cards([
    ("layout-grid", "체험관에서 써 보기", "프롬프트와 설정은 네잎클로버가 미리 해 두었어요. 고르고 답하기만 하면 돼요."),
    ("bolt", "빠른 코스 또는 직접 해보기", "2~3분 빠른 코스로 둘러보거나, AI가 내 답을 읽고 그 자리에서 만들어 주는 직접 해보기로 깊게 써 봐요."),
    ("package", "내 환경으로 가져가기", "필요한 활용법만 골라, 내 AI에 붙여 넣을 프롬프트와 순서를 받아 가요."),
])

# ------------------------------------------------------------------ 열린 체험
st.markdown('<div class="ab-sec">지금 열린 체험</div><div class="ab-h">AI로 나만의 맞춤형 대학 만들기</div>',
            unsafe_allow_html=True)
left, right = st.columns([1.5, 1], gap="large")
with left:
    rows = "".join(
        f'<div class="ab-role">{art.character(r["key"], 44, mark=False) if art.has_character(r["key"]) else ui.role_badge(r["key"], 40)}'
        f'<div><div class="n">{r["name"]} · {r["ko"]}</div><div class="o">{r["one_line"]}</div>'
        f'<div class="g">이렇게 써요 · {r["use_cases"][0]["when"]}: “{r["use_cases"][0]["say"]}”</div></div></div>'
        for r in data.roles()["roles"])
    st.markdown(f'<div class="ab-card">{rows}</div>', unsafe_allow_html=True)
with right:
    st.markdown('<div class="ab-card"><div class="t">AI 다섯 명이 나만의 교수진이 돼요</div>'
                '<div class="d">지도교수가 짜 준 커리큘럼을 바탕으로, 자료 큐레이터·튜터·시험관·룸메이트가 '
                '서로의 결과를 이어받아 공부를 도와요. 예를 들어 시험에서 헷갈린 개념은 '
                '룸메이트의 비유와 자료 큐레이터의 학습물에 먼저 표시돼요.</div></div>', unsafe_allow_html=True)
    st.write("")
    if st.button("빠른 코스 · 2~3분", type="primary", use_container_width=True, key="ab_quick", icon=ui.MATERIAL["quick"]):
        st.switch_page("views/quick.py")
    if st.button("직접 해보기", use_container_width=True, key="ab_full", icon=ui.MATERIAL["hub"]):
        st.switch_page("views/hub.py")

# ------------------------------------------------------------------ 이용 방법
st.markdown('<div class="ab-sec">이용 방법</div><div class="ab-h">네 단계면 충분해요</div>', unsafe_allow_html=True)
how = [
    ("체험 고르기", "체험관에서 체험을 열어요. 처음이라면 빠른 코스를 추천해요."),
    ("교수진 만나기", "Advisor부터 추천해요. 그 뒤로는 순서 상관없이, 위쪽 진행 표시줄을 눌러 오가면 돼요."),
    ("가져갈 것 고르기", "가져가기에서 필요한 활용법만 체크해요. 체험한 건 내 답이 채워진 버전이 나와요."),
    ("내 AI에 붙여 넣기", "ChatGPT·Gemini·Claude나 Gemini Notebook에 붙여 넣으면 같은 방식으로 이어서 써요."),
]
for i, (col, (t, d)) in enumerate(zip(st.columns(4), how), 1):
    col.markdown(f'<div class="ab-card"><div class="ab-num">{i}</div><div class="t">{t}</div><div class="d">{d}</div></div>',
                 unsafe_allow_html=True)

# ------------------------------------------------------------------ 자주 묻는 질문
st.markdown('<div class="ab-sec">자주 묻는 질문</div><div class="ab-h">궁금한 점</div>', unsafe_allow_html=True)
faq = [
    ("회원가입이 필요한가요?", "아니요. 로그인 없이 바로 쓸 수 있어요."),
    ("빠른 코스와 직접 해보기는 뭐가 달라요?",
     "빠른 코스는 주제 하나를 고르면 미리 만들어 둔 결과를 고르기만 하며 2~3분에 둘러봐요. "
     "직접 해보기는 AI가 내 답을 읽고 커리큘럼·질문·시험·비유를 그 자리에서 새로 만들어요."),
    ("어떤 AI를 쓰나요?", "Google Gemini를 써요. AI가 만든 결과에는 '🤖 AI가 만든 결과' 같은 표시가 붙어요."),
    ("내 기록은 저장되나요?",
     "체험 기록은 지금 쓰는 브라우저 창에만 남아요. 창을 닫거나 톱니바퀴(설정) 버튼의 '전체 초기화'를 누르면 지워져요."),
    ("입력한 내용은 어디로 가나요?",
     "답을 만들기 위해 Google Gemini로 보내져요. 지금 버전은 Gemini 무료 등급을 써서 입력이 Google 서비스 개선에 쓰일 수 "
     "있으니, 이름·연락처 같은 개인정보는 넣지 마세요."),
    ("AI가 틀리면 어떡하나요?",
     "AI는 틀릴 수 있어요. 그래서 자료는 공식 기관 목록 안에서만 고르게 하고, AI 답이 규칙에 어긋나면 다시 요청하거나 "
     "미리 준비한 답으로 바꿔요."),
    ("가져간 프롬프트는 어디에 쓰나요?",
     "평소 쓰는 AI 채팅(ChatGPT·Gemini·Claude)이나 Gemini Notebook에 붙여 넣으면 돼요. "
     "Gemini의 Gem, ChatGPT·Claude의 프로젝트에 지침으로 저장해 두면 매번 붙여 넣지 않아도 돼요."),
]
for qtext, a in faq:
    with st.expander(qtext):
        st.write(a)

st.write("")
with st.container(border=True):
    a, b = st.columns([3, 1], vertical_alignment="center")
    a.markdown("**써 보니 어땠나요?** 불편했던 점이나 있었으면 하는 기능을 알려 주세요.")
    if b.button("의견 보내기", use_container_width=True, key="ab_fb", icon=ui.MATERIAL["feedback"]):
        st.switch_page("views/feedback.py")

team = site.get("team", {})
if team.get("members"):   # 팀원 이름은 data/site.json에 넣으면 표시
    st.markdown(f'<div class="clover-muted" style="margin-top:20px;font-size:.8rem">팀 {team.get("name", "네잎클로버")} · '
                f'{" · ".join(team["members"])}</div>', unsafe_allow_html=True)
ui.footer()
