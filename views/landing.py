"""홈(웹사이트 첫 화면): 네잎클로버가 '어떤 문제'를 '어떻게 해결'하는지 + 분야 카드 + 이용 방법."""
import streamlit as st

from core import art, blocks, ui

ui.setup("홈", tools="footer")
I = ui.icon
T = ui.TOKENS

st.markdown(f"""
<style>
.ld-eb {{ display:flex; align-items:center; gap:9px; font-size:.86rem; font-weight:700; color:{T['primary']}; }}
.ld-eb::before {{ content:""; width:22px; height:2px; background:{T['primary']}; }}
.ld-h1 {{ font-family:"Clover Display", Pretendard, sans-serif; font-size: 3.4rem; font-weight: 800; line-height: 1.18;
  letter-spacing: -0.03em; color:{T['primary']}; margin: 16px 0 18px; word-break: keep-all; }}
.ld-sub {{ font-size: 1.06rem; color:#3F4A44; line-height:1.75; margin:0 0 24px; word-break: keep-all; max-width: 30em; }}
.ld-note {{ font-size:.82rem; color:{T['muted']}; margin-top:4px; display:flex; gap:14px; flex-wrap:wrap; }}
.ld-note span {{ display:inline-flex; align-items:center; gap:4px; }}

.ld-kicker {{ display:flex; align-items:center; gap:9px; font-size:.8rem; font-weight:800; color:{T['primary']};
  letter-spacing:.04em; margin:72px 0 8px; }}
.ld-kicker::before {{ content:""; width:18px; height:2px; background:{T['primary']}; }}
.ld-h2 {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.95rem; font-weight:700; letter-spacing:-0.02em;
  line-height:1.35; margin:0 0 8px; color:{T['text']}; word-break: keep-all; }}
.ld-lead {{ color:{T['muted']}; margin:0 0 26px; word-break: keep-all; }}

/* 왜 네잎클로버: 이런 적 있죠? → 여기서는 (열마다 짝) */
.why {{ display:grid; grid-template-columns: repeat(3, 1fr); gap:16px; }}
.why-col {{ display:flex; flex-direction:column; border-radius:26px; overflow:hidden; border:1px solid {T['border']}; background:#fff; }}
.why-pain {{ padding:22px 22px 20px; word-break: keep-all; }}
.why-pain .k {{ font-size:.74rem; font-weight:800; color:#A3AAA5; letter-spacing:.03em; }}
.why-pain .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.18rem; color:#4B5650; margin:6px 0 14px; line-height:1.4; }}
.why-mini {{ background:{T['soft']}; border-radius:16px; padding:12px 14px; height:124px; overflow:hidden; font-size:.78rem; color:#55605A; }}
.why-fix {{ background:{T['primary']}; color:#D8E6DC; padding:20px 22px 22px; flex:1; word-break: keep-all; position:relative; }}
.why-fix::before {{ content:""; position:absolute; top:-9px; left:28px; width:18px; height:18px; background:{T['primary']}; transform:rotate(45deg); }}
.why-fix .k {{ font-size:.74rem; font-weight:800; color:{T['lime']}; letter-spacing:.03em; }}
.why-fix .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.2rem; color:#fff; margin:6px 0 6px; line-height:1.4; }}
.why-fix .d {{ font-size:.9rem; line-height:1.6; }}
.vrow {{ display:flex; align-items:center; gap:8px; padding:5px 0; border-bottom:1px dashed #E2DFD5; }}
.vrow:last-child {{ border-bottom:none; }}
.vthumb {{ width:44px; height:26px; border-radius:5px; background:#D9D6CC; position:relative; flex:0 0 auto; }}
.vthumb::after {{ content:""; position:absolute; left:18px; top:8px; border-left:9px solid #fff; border-top:5px solid transparent; border-bottom:5px solid transparent; }}
.vrow s {{ color:#9AA39D; }}
.cb {{ border-radius:4px 12px 12px 12px; background:#fff; padding:6px 9px; margin-bottom:6px; width:fit-content; max-width:92%; line-height:1.4; }}
.cb.me {{ margin-left:auto; border-radius:12px 4px 12px 12px; background:#C9D3CC; color:#33403A; }}
.bar {{ height:7px; border-radius:4px; background:#E2DFD5; margin:5px 0; }}
.prm {{ font-family: ui-monospace, Menlo, monospace; font-size:.72rem; line-height:1.55; background:#fff; border-radius:10px; padding:8px 10px; }}
.prm mark {{ background:#F6E7E4; color:#B4412F; border-radius:4px; padding:0 3px; }}
.why-end {{ display:flex; align-items:center; gap:16px; margin-top:18px; background:{T['lime']}; border-radius:22px; padding:18px 24px;
  word-break: keep-all; }}
.why-end .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.12rem; color:{T['primary']}; line-height:1.5; }}
.why-end .t small {{ display:block; font-family:Pretendard, sans-serif; font-weight:600; font-size:.86rem; color:#2F4A3B; margin-top:2px; }}

/* 이용 방법 */
.ld-steps {{ display:grid; grid-template-columns: repeat(3, 1fr); gap:18px; }}
.ld-step {{ background:{T['soft']}; border-radius:22px; padding:24px 24px 22px; word-break: keep-all; }}
.ld-step .top {{ display:flex; justify-content:space-between; align-items:center; }}
.ld-step .n {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.6rem; font-weight:700; color:{T['primary']}; opacity:.35; }}
.ld-step .ic {{ width:42px; height:42px; border-radius:12px; background:#fff; display:flex; align-items:center; justify-content:center; }}
.ld-step .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.15rem; font-weight:700; margin:14px 0 6px; }}
.ld-step .d {{ color:#55605A; font-size:.92rem; line-height:1.6; }}

/* 라임 띠 */
.st-key-ld_band {{ background:{T['lime']}; border-radius:28px; padding:40px 30px 34px !important; margin-top:64px; text-align:center;
  position:relative; overflow:hidden; }}
.st-key-ld_band .bt {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.8rem; font-weight:700; color:{T['primary']}; }}
.st-key-ld_band .bd {{ color:#2F4A3B; margin:6px 0 4px; }}
.st-key-ld_band .bt, .st-key-ld_band .bd {{ text-align:center; position:relative; z-index:1; }}
.ld-leaf {{ position:absolute; opacity:.16; }}

@media (max-width: 900px) {{
  .ld-h1 {{ font-size: 2.3rem; }}
  .why {{ grid-template-columns: 1fr; }}
  .ld-steps {{ grid-template-columns: 1fr; }}
}}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ 히어로
left, right = st.columns([1.02, 1], gap="large", vertical_alignment="center")
with left:
    st.markdown(
        ui.dz('<div class="ld-eb">네잎클로버</div>', "로고·브랜드 마크",
              "상단 왼쪽 로고와 탭 아이콘(파비콘) · assets/logo.svg 를 바꾸면 전체에 반영", inline=True)
        + ui.dz('<div class="ld-h1">대학생을 위한<br>AI 활용 <span class="hand">체험</span> 플랫폼</div>',
                "제목 글꼴·강조 표시", "지금은 원티드 산스 + ‘체험’ 라임 형광펜 · 글꼴·강조 방식 정해 주기")
        + '<p class="ld-sub">공부·시험·일정·팀플에 쓸모 있는 AI 활용법을 설정 없이 먼저 써 보고, '
        '마음에 들면 내 AI로 그대로 가져가세요.</p>',
        unsafe_allow_html=True)
    with st.container(horizontal=True, gap="small", key="ld_cta"):
        if st.button("2분 빠른 체험 시작", key="ld_quick", type="primary", icon=ui.MATERIAL["quick"]):
            st.switch_page("views/quick.py")
        if st.button("체험관 둘러보기", key="ld_browse", icon=ui.MATERIAL["experiences"]):
            st.switch_page("views/home.py")
    st.markdown(f'<div class="ld-note"><span>{I("lock", 14)} 회원가입 없이</span><span>{I("circle-check", 14)} 무료</span>'
                f'<span>{I("hand-click", 14)} 고르고 답하기만</span></div>', unsafe_allow_html=True)
with right:
    st.markdown(ui.dz(art.claw_scene(), "히어로 움직이는 그림",
                      "사람이 체험관에서 체험을 낚아 내 노트북으로 넘기는 장면(시안 있음) · 약 560×420 · SVG/Lottie/GIF"),
                unsafe_allow_html=True)

# ------------------------------------------------------------------ 왜 네잎클로버: 이런 적 있죠? → 여기서는
videos = "".join(f'<div class="vrow"><span class="vthumb"></span><span>{t}</span></div>' for t in
                 ["AI로 공부 계획 짜는 법 5가지", "시험 기간 AI 200% 활용", "<span style='color:#9AA39D'>나중에 볼 동영상 · 14개째</span>"])
chat = ('<div class="cb me">이 문제 답 알려 줘</div><div class="cb"><div class="bar" style="width:150px"></div>'
        '<div class="bar" style="width:110px;margin-bottom:0"></div></div>'
        '<div class="cb me">고마워! …근데 나 뭘 알게 된 거지?</div>')
prompt = ('<div class="prm">너는 <mark>[과목]</mark> 전문 튜터야.<br><mark>[내 수준]</mark>에 맞춰 <mark>[기간]</mark> 동안<br>'
          '<mark>[목표]</mark>를 위한 계획을 짜 줘.<br>형식: <mark>[?]</mark></div>')
cols = [
    ("‘AI로 공부하는 법’ 영상, 저장만 하고 끝", videos,
     "보지 말고, 바로 써 봐요", "가입·설정·프롬프트 없이, 고르고 답하기만 하면 그 활용법의 결과가 눈앞에 나와요."),
    ("물어보면 답은 나오는데, 남는 게 없어요", chat,
     "답 말고, 공부가 남게", "계획을 짜게 하고, 질문으로 빈틈을 찾게 하고, 시험으로 확인하는 ‘쓰는 법’ 자체를 체험해요."),
    ("좋다는 프롬프트, 내 상황엔 안 맞아요", prompt,
     "내 과목·내 시간으로", "빈칸은 내 답으로 채워져요. 마음에 들면 그 프롬프트를 그대로 내 AI로 가져가요."),
]
st.markdown(
    '<div class="ld-kicker">왜 네잎클로버인가요</div>'
    '<div class="ld-h2">AI는 매일 쓰는데, 쓰는 법은 늘 그대로라면</div>'
    '<p class="ld-lead">좋은 활용법이 없어서가 아니라, 내 공부에 직접 써 볼 기회가 없었던 거예요.</p>'
    '<div class="why">' + "".join(
        f'<div class="why-col"><div class="why-pain"><div class="k">이런 적 있죠?</div><div class="t">{pt}</div>'
        + ui.dz(f'<div class="why-mini">{mini}</div>', f"‘이런 적 있죠?’ 그림 {i}",
                "지금은 임시 화면 모형 · 가로 약 300×120 일러스트") + '</div>'
        f'<div class="why-fix"><div class="k">네잎클로버에서는</div><div class="t">{ft}</div><div class="d">{fd}</div></div></div>'
        for i, (pt, mini, ft, fd) in enumerate(cols, 1)) + '</div>'
    f'<div class="why-end">{ui.dz(I("clover", 40, T["primary"], 1.6), "네잎클로버 그림", "마무리 문구 옆 상징 그림", inline=True)}<div class="t">세잎클로버 사이에서 네잎클로버를 찾듯,<br>'
    '수많은 AI 활용법 중에서 나한테 맞는 하나를 찾게 도와요.'
    '<small>써 보고 맞으면 가져가고, 안 맞으면 다른 걸 써 보면 돼요. 그게 네잎클로버예요.</small></div></div>',
    unsafe_allow_html=True)

# ------------------------------------------------------------------ 분야 카드
st.markdown('<div class="ld-kicker">체험관</div><div class="ld-h2">어떤 일에 AI를 써 볼까요?</div>'
            '<p class="ld-lead">분야마다 AI 활용법을 체험으로 모아 두고 있어요. 지금은 개인 학습 체험이 열려 있어요.</p>',
            unsafe_allow_html=True)
blocks.category_cards("ld")

# ------------------------------------------------------------------ 이용 방법
steps = [("layout-grid", "분야와 체험 고르기", "공부·시험·일정·팀플·공모전 중 지금 필요한 일을 고르면, 그 일에 맞는 AI 활용법이 나와요."),
         ("hand-click", "설정 없이 써 보기", "프롬프트와 자료는 미리 준비돼 있어요. 질문에 답하고 고르기만 하면 AI가 움직여요."),
         ("package", "내 AI로 가져가기", "써 본 그대로 프롬프트·AI 규칙·설정 순서를 받아, 내가 쓰는 AI에서 이어 가요.")]
st.markdown('<div class="ld-kicker">이용 방법</div><div class="ld-h2">고르고, 써 보고, 가져가요</div>'
            '<p class="ld-lead">어떤 체험이든 같은 세 단계로 진행돼요.</p><div class="ld-steps">' + "".join(
                f'<div class="ld-step"><div class="top"><span class="ic">'
                f'{ui.dz(I(ic, 22, T["primary"]), f"단계 아이콘 {i}", "지금은 선 아이콘 · 작은 일러스트로 바꿔도 됨", inline=True)}</span>'
                f'<span class="n">0{i}</span></div><div class="t">{t}</div><div class="d">{d}</div></div>'
                for i, (ic, t, d) in enumerate(steps, 1)) + '</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ 라임 띠
with st.container(key="ld_band"):
    st.markdown(f'<span class="ld-leaf" style="left:-56px;top:-60px">{I("clover", 160, T["primary"], 1.2)}</span>'
                f'<span class="ld-leaf" style="right:-24px;bottom:-40px">{I("clover", 180, T["primary"], 1.2)}</span>'
                + ui.dz('<div class="bt">2~3분이면 충분해요</div>', "띠 장식",
                        "라임 띠 양옆 네잎클로버 잎 장식 · 지금은 선 아이콘을 크게 키운 것", inline=True)
                + '<div class="bd">주제 하나만 고르면, 다섯 가지 AI 활용법을 기다림 없이 바로 둘러봐요.</div>',
                unsafe_allow_html=True)
    with st.container(horizontal=True, horizontal_alignment="center"):
        if st.button("빠른 코스 시작", key="ld_quick2", type="primary", icon=ui.MATERIAL["quick"]):
            st.switch_page("views/quick.py")

ui.footer()
