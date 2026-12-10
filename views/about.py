"""소개: 왜 만들었는지(데이터 → 문제 정의 → 해결) + 이용 방법 + AI·데이터 안내.
수치와 출처는 중간 발표(네잎클로버 중간 발표2) 기준."""
import streamlit as st

from core import data, ui

ui.setup("소개")
site = data.site()

st.markdown("""
<style>
.ab-sec { font-size: .8rem; font-weight: 800; color: #059669; letter-spacing: .06em; margin: 34px 0 4px; }
.ab-h { font-size: 1.55rem; font-weight: 800; line-height: 1.35; margin: 0 0 14px; word-break: keep-all; }
.ab-stat { background:#fff; border:1px solid #E5E7EB; border-radius:16px; padding:18px 20px; height:100%; }
.ab-stat .n { font-size: 2.2rem; font-weight: 900; color:#065F46; line-height:1.1; }
.ab-stat .l { color:#374151; margin-top:6px; font-size:.95rem; word-break: keep-all; }
.ab-bars { background:#fff; border:1px solid #E5E7EB; border-radius:16px; padding:18px 22px; }
.ab-bar { margin: 10px 0; }
.ab-bar .t { display:flex; justify-content:space-between; font-size:.92rem; font-weight:600; margin-bottom:5px; }
.ab-bar .track { height:12px; border-radius:999px; background:#F3F4F6; overflow:hidden; }
.ab-bar .fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#34D399,#059669); }
.ab-src { font-size:.76rem; color:#9CA3AF; margin-top:8px; }
.ab-flow { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.ab-flow .s { padding:8px 14px; border-radius:12px; font-weight:700; font-size:.92rem; }
.ab-flow .a { color:#9CA3AF; font-weight:800; }
.ab-flow.old .s { background:#F3F4F6; color:#6B7280; }
.ab-flow.new .s { background:#ECFDF5; color:#065F46; }
.ab-quote { border-left:4px solid #059669; background:#fff; border-radius:0 14px 14px 0; padding:16px 20px;
  font-size:1.08rem; font-weight:700; line-height:1.6; word-break: keep-all; }
.ab-num { width:30px; height:30px; border-radius:50%; background:#111827; color:#fff; display:flex; align-items:center;
  justify-content:center; font-weight:800; margin-bottom:8px; }
</style>
""", unsafe_allow_html=True)

st.markdown(
    """<div class="clover-hero">
      <div class="eyebrow">서비스 소개 · 네잎클로버</div>
      <h1>활용법을 '본' 사람에서,<br>첫날부터 '쓰는' 사람으로</h1>
      <p>AI 활용법은 넘쳐나는데, 따라 하려면 설정부터 막혀요.<br>
      네잎클로버는 순서를 뒤집었어요. 먼저 써 보고, 좋으면 내 환경으로 가져가요.</p>
    </div>""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ 1. 문제 발견
st.markdown('<div class="ab-sec">01 · 문제 발견</div><div class="ab-h">대학생 대부분이 AI를 쓰지만, 답을 얻는 데 그쳐요</div>',
            unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
for col, (n, label) in zip((c1, c2, c3), [("95.9%", "생성형 AI를 써 본 학생"),
                                         ("68.1%", "매일 또는 이틀에 한 번 이상 쓰는 학생"),
                                         ("49.7%", "가장 필요한 교육 1순위로 'AI 활용능력 강화'를 꼽음")]):
    col.markdown(f'<div class="ab-stat"><div class="n">{n}</div><div class="l">{label}</div></div>',
                 unsafe_allow_html=True)

bars = [("개념 이해 및 문제 풀이", 75.9), ("학습 보조 및 요약", 73.2), ("과제 및 리포트 기획", 61.8)]
st.markdown(
    '<div class="ab-bars" style="margin-top:14px"><b>주로 어디에 쓰나요?</b> <span class="clover-muted">(복수 응답 · 상위 3개)</span>'
    + "".join(f'<div class="ab-bar"><div class="t"><span>{t}</span><span>{v}%</span></div>'
              f'<div class="track"><div class="fill" style="width:{v}%"></div></div></div>' for t, v in bars)
    + '<div class="clover-muted" style="margin-top:8px">OECD도 대학생의 생성형 AI 활용이 요약·번역 위주이고, '
      '심층 학습·문제 해결에는 덜 쓰인다고 짚었어요.</div>'
    + '<div class="ab-src">출처: 충북대 교육혁신본부 AI 교육·활용 인식조사(2026.5, 학부생 1,351명) · '
      'OECD Education Spotlights 23호</div></div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ 2. 원인
st.markdown('<div class="ab-sec">02 · 왜 그럴까</div><div class="ab-h">효과를 확인하기도 전에, 설정 비용부터 치러야 해요</div>',
            unsafe_allow_html=True)
l, r = st.columns([1.1, 1])
with l:
    st.markdown("유튜브에서 본 'AI로 나만의 대학 만들기'를 그대로 따라 하려면 이만큼 준비해야 했어요.")
    s1, s2, s3 = st.columns(3)
    for col, (n, label) in zip((s1, s2, s3), [("5", "도구"), ("3", "계정"), ("5", "직접 쓸 프롬프트")]):
        col.markdown(f'<div class="ab-stat" style="text-align:center"><div class="n">{n}</div>'
                     f'<div class="l">{label}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="ab-src">영상 대본 기준 · Sandeep Swadia, “How To Become Dangerously Self-Educated '
                'With AI (for free)”</div>', unsafe_allow_html=True)
with r:
    st.markdown('<div class="ab-quote">AI를 더 잘 활용하고 싶은 대학생은 활용법을 접하면서도 자기 목적에 맞게 '
                '적용하지 못해, 문제 풀이와 과제의 답을 얻는 단순 활용에 머문다.</div>', unsafe_allow_html=True)
    st.caption("우리 팀의 문제 정의")

# ------------------------------------------------------------------ 3. 해결
st.markdown('<div class="ab-sec">03 · 해결</div><div class="ab-h">순서를 뒤집었어요</div>', unsafe_allow_html=True)
with st.container(border=True):
    st.markdown("**혼자 할 때**")
    st.markdown('<div class="ab-flow old"><span class="s">영상 보기</span><span class="a">→</span>'
                '<span class="s">도구 5개 설정</span><span class="a">→</span><span class="s">프롬프트 5개 작성</span>'
                '<span class="a">→</span><span class="s">효과 확인?</span></div>', unsafe_allow_html=True)
    st.markdown("**네잎클로버와 함께**")
    st.markdown('<div class="ab-flow new"><span class="s">🍀 설정 없이 체험으로 효과 확인</span><span class="a">→</span>'
                '<span class="s">📦 내 환경으로 가져가기</span><span class="a">→</span><span class="s">✨ 바로 활용</span></div>',
                unsafe_allow_html=True)

roles = data.roles()["roles"]
st.markdown("다섯 역할은 따로 노는 게 아니라 **앞 역할의 결과를 이어받아요.**")
rc = st.columns(5)
passes = {
    "advisor": "커리큘럼 → Examiner 주차 시험 · Tutor 추천 질문",
    "librarian": "틀린 도미노·질문 → Tutor·Roommate로",
    "tutor": "헷갈린 개념 → Librarian·Roommate에 🔁",
    "examiner": "약점 → Librarian·Roommate에 🔁",
    "roommate": "끝까지 헷갈린 개념을 내 관심사로",
}
for col, rr in zip(rc, roles):
    with col, st.container(border=True):
        st.markdown(f"**{rr['icon']} {rr['name']}**<br><span class='clover-muted'>{rr['ko']}</span>",
                    unsafe_allow_html=True)
        st.caption(passes.get(rr["key"], ""))

# ------------------------------------------------------------------ 4. 이용 방법
st.markdown('<div class="ab-sec">04 · 이용 방법</div><div class="ab-h">네 단계면 충분해요</div>', unsafe_allow_html=True)
how = [
    ("체험 고르기", "체험관에서 'AI로 나만의 맞춤형 대학 만들기'를 열어요."),
    ("교수진 만나기", "Advisor부터 추천해요. 그 뒤로는 순서 상관없이, 위쪽 진행 표시줄을 눌러 오가면 돼요."),
    ("가져갈 것 고르기", "가져가기에서 필요한 활용법만 체크해요. 체험한 건 내 답이 채워진 버전이 나와요."),
    ("내 AI에 붙여 넣기", "ChatGPT·Gemini·Claude나 Gemini Notebook에 붙여 넣으면 같은 방식으로 이어서 써요."),
]
hc = st.columns(4)
for i, (col, (t, d)) in enumerate(zip(hc, how), 1):
    with col, st.container(border=True):
        st.markdown(f'<div class="ab-num">{i}</div><b>{t}</b>', unsafe_allow_html=True)
        st.markdown(f'<div class="clover-muted" style="margin-top:4px">{d}</div>', unsafe_allow_html=True)

b1, b2, _ = st.columns([1, 1, 2])
if b1.button("체험 시작하기 →", type="primary", use_container_width=True):
    st.switch_page("views/hub.py")
if b2.button("체험관 둘러보기", use_container_width=True):
    st.switch_page("views/home.py")

# ------------------------------------------------------------------ 5. AI·데이터 (가볍게)
with st.expander("🔒 AI와 데이터는 이렇게 써요"):
    st.markdown(
        "- 답한 내용은 응답을 만들기 위해 **Google Gemini**로 보내져요.\n"
        "- 로그인이 없고, 체험 기록은 **이 브라우저 창에만** 남아요. 창을 닫거나 '처음부터 다시'를 누르면 지워져요.\n"
        "- 시연 버전은 Gemini 무료 등급을 써서 입력이 Google 서비스 개선에 쓰일 수 있어요. "
        "**이름·연락처 같은 개인정보는 넣지 마세요.**\n"
        "- AI는 틀릴 수 있어요. 그래서 자료는 공식 기관 목록 안에서만 고르고, AI 답이 규칙에 어긋나면 "
        "다시 요청하거나 미리 준비한 답으로 바꿔요."
    )

team = site.get("team", {})
if team.get("members"):   # 팀원 이름은 data/site.json에 넣으면 표시
    st.markdown(f'<div class="ab-src" style="margin-top:20px">팀 {team.get("name", "네잎클로버")} · '
                f'{" · ".join(team["members"])}</div>', unsafe_allow_html=True)
ui.footer()
