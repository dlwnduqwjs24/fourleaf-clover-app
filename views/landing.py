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

/* 문제 → 해결 */
.ld-ps {{ display:grid; grid-template-columns: 1fr 56px 1fr; align-items:stretch; }}
.ld-p, .ld-s {{ border-radius:24px; padding:28px 30px; word-break: keep-all; }}
.ld-p {{ background:#fff; border:1px solid {T['border']}; }}
.ld-s {{ background:{T['primary']}; color:#E8F0EA; }}
.ld-tag {{ display:inline-block; font-size:.75rem; font-weight:800; letter-spacing:.04em; border-radius:999px; padding:3px 11px; }}
.ld-p .ld-tag {{ background:#F6E7E4; color:#B4412F; }}
.ld-s .ld-tag {{ background:{T['lime']}; color:{T['primary']}; }}
.ld-ps h3 {{ font-size:1.35rem; margin:12px 0 16px; line-height:1.4; padding:0; }}
.ld-s h3 {{ color:#fff !important; }}
.ld-chain {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; }}
.ld-chain span {{ display:inline-flex; align-items:center; gap:5px; font-size:.84rem; font-weight:600; border-radius:10px; padding:6px 10px; }}
.ld-p .ld-chain span {{ background:{T['soft']}; color:#3F4A44; }}
.ld-p .ld-chain span.q {{ background:#fff; border:1.5px dashed #D9483B; color:#B4412F; }}
.ld-s .ld-chain span {{ background:rgba(255,255,255,.10); color:#fff; }}
.ld-s .ld-chain span.ok {{ background:{T['lime']}; color:{T['primary']}; }}
.ld-chain i {{ color:#B7BDB9; font-style:normal; }}
.ld-s .ld-chain i {{ color:#7FA08D; }}
.ld-fact {{ margin-top:18px; font-size:.88rem; line-height:1.6; color:#55605A; }}
.ld-fact b {{ color:{T['text']}; }}
.ld-s .ld-fact {{ color:#B9CFC1; }}
.ld-s .ld-fact b {{ color:#fff; }}
.ld-src {{ display:block; margin-top:6px; font-size:.74rem; color:#9AA39D; }}
.ld-ps .mid {{ display:flex; align-items:center; justify-content:center; color:{T['primary']}; }}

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
  .ld-ps {{ grid-template-columns: 1fr; gap:12px; }} .ld-ps .mid {{ transform: rotate(90deg); }}
  .ld-steps {{ grid-template-columns: 1fr; }}
}}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ 히어로
left, right = st.columns([1.02, 1], gap="large", vertical_alignment="center")
with left:
    st.markdown(
        '<div class="ld-eb">네잎클로버</div>'
        '<div class="ld-h1">대학생을 위한<br>AI 활용 <span class="hand">체험</span> 플랫폼</div>'
        '<p class="ld-sub">공부·시험·일정·팀플에 쓸모 있는 AI 활용법을 설정 없이 먼저 써 보고, '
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
    st.markdown(art.claw_scene(), unsafe_allow_html=True)

# ------------------------------------------------------------------ 문제 → 해결
arrow = '<i>›</i>'
pain = arrow.join(f'<span>{t}</span>' for t in ["AI 가입", "도구 연결", "권한 설정", "자료 올리기", "프롬프트 5개 쓰기"])
pain += arrow + '<span class="q">효과는…?</span>'
fix = arrow.join(f'<span>{t}</span>' for t in ["써 보고 효과 확인", "마음에 든 것만 고르기"]) + arrow + '<span class="ok">내 AI로 가져가기</span>'
st.markdown(
    '<div class="ld-kicker">왜 네잎클로버인가요</div>'
    '<div class="ld-h2">좋다는 AI 활용법, 왜 따라 하다 멈출까요?</div>'
    '<p class="ld-lead">효과를 보기도 전에 준비할 게 너무 많아서예요. 네잎클로버는 그 순서를 뒤집었어요.</p>'
    '<div class="ld-ps">'
    f'<div class="ld-p"><span class="ld-tag">혼자 따라 할 때</span><h3>설정부터 하다가, 써 보기도 전에 지쳐요</h3>'
    f'<div class="ld-chain">{pain}</div>'
    '<div class="ld-fact">대학생 <b>95.9%</b>가 생성형 AI를 써 봤지만, 가장 많이 쓰는 곳은 '
    '<b>개념 이해·문제 풀이(75.9%)</b>. 결국 답을 얻는 데 그쳐요.'
    '<span class="ld-src">출처: 충북대 교육혁신본부 AI 교육·활용 인식조사(2026.5, 학부생 1,351명)</span></div></div>'
    f'<div class="mid">{I("arrow-right", 30, T["primary"], 2)}</div>'
    f'<div class="ld-s"><span class="ld-tag">네잎클로버에서는</span><h3>준비는 미리, 나는 써 보기만</h3>'
    f'<div class="ld-chain">{fix}</div>'
    '<div class="ld-fact">프롬프트·자료·AI 규칙은 <b>네잎클로버가 미리</b> 준비해 둬요. '
    '나는 답하고 고르기만. 써 본 그대로 <b>프롬프트·규칙·체크리스트</b>를 받아 가요.</div></div>'
    '</div>', unsafe_allow_html=True)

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
                f'<div class="ld-step"><div class="top"><span class="ic">{I(ic, 22, T["primary"])}</span>'
                f'<span class="n">0{i}</span></div><div class="t">{t}</div><div class="d">{d}</div></div>'
                for i, (ic, t, d) in enumerate(steps, 1)) + '</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ 라임 띠
with st.container(key="ld_band"):
    st.markdown(f'<span class="ld-leaf" style="left:-56px;top:-60px">{I("clover", 160, T["primary"], 1.2)}</span>'
                f'<span class="ld-leaf" style="right:-24px;bottom:-40px">{I("clover", 180, T["primary"], 1.2)}</span>'
                '<div class="bt">2~3분이면 충분해요</div>'
                '<div class="bd">주제 하나만 고르면, 다섯 가지 AI 활용법을 기다림 없이 바로 둘러봐요.</div>',
                unsafe_allow_html=True)
    with st.container(horizontal=True, horizontal_alignment="center"):
        if st.button("빠른 코스 시작", key="ld_quick2", type="primary", icon=ui.MATERIAL["quick"]):
            st.switch_page("views/quick.py")

ui.footer()
