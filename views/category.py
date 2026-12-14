"""분야별 체험 목록: ?c=study 처럼 분야 키를 받는다."""
import streamlit as st

from core import blocks, data, ui

ui.setup("분야", tools="footer")
blocks.css()
T, I = ui.TOKENS, ui.icon

cats = data.categories()
key = st.query_params.get("c") or st.session_state.get("_last_cat") or cats[0]["key"]
cat = data.category(key) or cats[0]
st.session_state._last_cat = cat["key"]

st.markdown(f"""
<style>
.st-key-cat_switch [data-testid="stButtonGroup"] button {{ border-radius: 6px; }}
.xp {{ background:#fff; border:1px solid {T['border']}; border-radius:12px; padding:26px 28px; word-break: keep-all; }}
.xp .meta {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:.8rem; font-weight:700; color:{T['muted']}; }}
.xp .meta .on {{ background:{T['lime']}; color:{T['primary']}; border-radius:6px; padding:3px 10px; }}
.xp .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.45rem; font-weight:700; margin:12px 0 6px; color:{T['text']}; }}
.xp .d {{ color:#4B5650; line-height:1.65; }}
[class*="st-key-xp_"] {{ background:#fff; border:1px solid {T['border']}; border-radius:12px; padding:26px 28px !important; }}
.xpm {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:.8rem; font-weight:700; color:{T['muted']}; }}
.xpm .on {{ background:{T['lime']}; color:{T['primary']}; border-radius:6px; padding:3px 10px; }}
.xpt {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.55rem; font-weight:800; margin:12px 0 6px; color:{T['text']}; }}
.xpd {{ color:#4B5650; line-height:1.65; margin-bottom:16px; word-break: keep-all; }}
.xpn {{ font-size:.8rem; color:{T['muted']}; margin-top:2px; word-break: keep-all; }}
[class*="st-key-xpb_"] .stButton > button {{ min-height:52px !important; }}
/* 체험 대표 그림: 실제 화면 조각 */
.xth {{ border:1px solid #DADFDC; border-radius:10px; overflow:hidden; background:#fff; font-size:.72rem; }}
.xth .bar {{ display:flex; align-items:center; gap:5px; height:26px; padding:0 10px; background:#F4F6F5; border-bottom:1px solid #E4E7E5; color:#8A938E; }}
.xth .bar i {{ width:7px; height:7px; border-radius:50%; background:#D5DAD7; }}
.xth .bar span {{ margin-left:8px; background:#fff; border:1px solid #E4E7E5; border-radius:5px; padding:0 8px; font-size:.62rem; }}
.xth .tabs {{ display:flex; gap:4px; padding:8px 10px 0; }}
.xth .tabs span {{ font-size:.6rem; font-weight:700; padding:3px 7px; border-radius:5px; border:1px solid #E4E7E5; color:#6B756F; }}
.xth .tabs span.on {{ background:{T['primary']}; border-color:{T['primary']}; color:#fff; }}
.xth .doc {{ margin:10px; border:1px solid #E4E7E5; border-radius:8px; padding:10px 12px; }}
.xth .cd {{ font-size:.58rem; font-weight:800; color:{T['primary']}; letter-spacing:.06em; }}
.xth .tt {{ font-weight:800; font-size:.82rem; color:#1F2723; margin:2px 0 8px; }}
.xth .wk {{ display:flex; gap:8px; align-items:center; padding:5px 0; border-top:1px solid #F0F2F1; color:#33403A; }}
.xth .wk b {{ width:18px; height:18px; border-radius:5px; background:#EEF4F0; color:{T['primary']}; font-size:.6rem;
  display:inline-flex; align-items:center; justify-content:center; }}
.xth .wk em {{ margin-left:auto; font-style:normal; font-size:.58rem; color:#2F6BD8; font-weight:700; }}
.xth .tm {{ display:grid; grid-template-columns:repeat(7,1fr); gap:3px; margin-top:8px; }}
.xth .tm span {{ height:16px; border-radius:3px; background:#F1F3F2; font-size:.52rem; color:#8A938E; text-align:center; line-height:16px; }}
.xth .tm span.f {{ background:#DCE8E0; color:{T['primary']}; font-weight:700; }}
[class*="st-key-xpb_"] .stButton > button p {{ font-size:1.1rem !important; font-weight:800 !important; }}
.xp-soon {{ border:1.5px dashed {T['border']}; border-radius:12px; padding:18px 20px; height:100%; word-break: keep-all; }}
.xp-soon b {{ display:flex; gap:7px; align-items:center; color:#4B5650; font-size:1rem; margin-bottom:6px; }}
.xp-soon div {{ font-size:.86rem; color:#9AA39D; line-height:1.5; }}
.xp-soon span {{ display:inline-block; margin-top:10px; font-size:.72rem; font-weight:800; color:{T['muted']}; background:{T['soft']};
  border-radius:6px; padding:2px 9px; }}
</style>
""", unsafe_allow_html=True)

blocks.crumb([("체험관", "views/home.py", None), (cat["name"], None, None)], "cat")
sub = f' <span style="font-size:1rem;color:{T["muted"]};font-weight:600">({cat["sub"]})</span>' if cat.get("sub") else ""
st.markdown(f'<div style="display:flex;gap:14px;align-items:center;margin-top:6px">'
            f'<span style="width:54px;height:54px;border-radius:10px;background:{cat["color"]}17;display:flex;align-items:center;'
            f'justify-content:center">{I(cat["icon"], 28, cat["color"])}</span>'
            f'<div><div class="pg-h1" style="margin:0">{cat["name"]}{sub}</div>'
            f'<div style="color:{T["muted"]}">{cat["one_line"]}</div></div></div>', unsafe_allow_html=True)

# 다른 분야로 바로 바꾸기
names = {c["key"]: c["name"] for c in cats}
with st.container(key="cat_switch"):
    pick = st.segmented_control("분야", list(names), format_func=names.get, default=cat["key"], key=f"cat_pick_{cat['key']}",
                                label_visibility="collapsed")
if pick and pick != cat["key"]:
    st.query_params["c"] = pick
    st.rerun()

THUMB = ('<div class="xth"><div class="bar"><i></i><i></i><i></i><span>네잎클로버 · 맞춤형 대학</span></div>'
         '<div class="tabs"><span class="on">Advisor</span><span>Librarian</span><span>Tutor</span><span>Examiner</span>'
         '<span>Roommate</span></div><div class="doc"><div class="cd">ECON 101 · 강의계획서</div>'
         '<div class="tt">거시경제 입문: 금리·물가·환율</div>'
         + "".join(f'<div class="wk"><b>{i}</b>{t}<em>달성 기준</em></div>'
                   for i, t in enumerate(["기준금리가 뭐길래", "금리와 주가의 시소", "물가와 실질금리"], 1))
         + '<div class="tm">' + "".join(f'<span class="{"f" if d in "월수금" else ""}">{d}</span>' for d in "월화수목금토일")
         + '</div></div></div>')

ready = [e for e in cat["experiences"] if e["status"] == "ready"]
soon = [e for e in cat["experiences"] if e["status"] != "ready"]

st.write("")
for e in ready:
    with st.container(key=f"xp_{e['key']}"):
        tcol, pcol = st.columns([1.12, 1], gap="large", vertical_alignment="center")
        with pcol:
            st.markdown(ui.dz(THUMB, "체험 대표 그림(썸네일)", "실제 화면 조각으로 1차 완성"), unsafe_allow_html=True)
        with tcol:
            meta = '<span class="on">지금 체험 가능</span>' + "".join(f'<span>· {x}</span>' for x in [e.get("minutes")] + e.get("tags", []) if x)
            st.markdown(f'<div class="meta xpm">{meta}</div><div class="t xpt">{e["title"]}</div>'
                        f'<div class="d xpd">{e["one_line"]}</div>', unsafe_allow_html=True)
            with st.container(horizontal=True, gap="small", key=f"xpb_{e['key']}"):
                if st.button("체험하기", key=f"go_{e['key']}", type="primary", icon=":material/arrow_forward:", width="stretch"):
                    st.switch_page(e["page"])
                if e["key"] == "ai-university" and st.button("빠른 코스 · 2~3분", key="go_quick", icon=ui.MATERIAL["quick"],
                                                              width="stretch"):
                    st.switch_page("views/quick.py")
            if e["key"] == "ai-university":
                st.markdown('<div class="xpn">체험하기: 활용 방식 소개 → 주제 고르기 → 역할별로 AI가 그 자리에서 만들어요 · '
                            '빠른 코스: 미리 만든 결과를 고르기만 하며 2~3분 만에 둘러봐요</div>', unsafe_allow_html=True)

if soon:
    st.markdown('<div class="sec-k">준비 중인 체험</div>', unsafe_allow_html=True)
    for col, e in zip(st.columns(3), soon):
        col.markdown(f'<div class="xp-soon"><b>{I("lock", 16)} {e["title"]}</b><div>{e["one_line"]}</div>'
                     f'<span>준비 중</span></div>', unsafe_allow_html=True)
if not ready:
    st.markdown(f'<div style="margin-top:18px;color:{T["muted"]}">이 분야는 아직 열린 체험이 없어요. '
                '지금은 <b>개인 학습</b>의 ‘AI로 나만의 맞춤형 대학 만들기’를 써 볼 수 있어요.</div>', unsafe_allow_html=True)
    if st.button("개인 학습 체험 보러 가기", key="cat_to_study", icon=":material/arrow_forward:"):
        st.query_params["c"] = "study"
        st.rerun()

ui.footer()
