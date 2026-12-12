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
.st-key-cat_switch [data-testid="stButtonGroup"] button {{ border-radius: 999px; }}
.xp {{ background:#fff; border:1px solid {T['border']}; border-radius:24px; padding:26px 28px; word-break: keep-all; }}
.xp .meta {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:.8rem; font-weight:700; color:{T['muted']}; }}
.xp .meta .on {{ background:{T['lime']}; color:{T['primary']}; border-radius:999px; padding:3px 10px; }}
.xp .t {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.45rem; font-weight:700; margin:12px 0 6px; color:{T['text']}; }}
.xp .d {{ color:#4B5650; line-height:1.65; }}
[class*="st-key-xp_"] {{ background:#fff; border:1px solid {T['border']}; border-radius:24px; padding:26px 28px !important; }}
.xpm {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:.8rem; font-weight:700; color:{T['muted']}; }}
.xpm .on {{ background:{T['lime']}; color:{T['primary']}; border-radius:999px; padding:3px 10px; }}
.xpt {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.55rem; font-weight:800; margin:12px 0 6px; color:{T['text']}; }}
.xpd {{ color:#4B5650; line-height:1.65; margin-bottom:16px; word-break: keep-all; }}
.xpn {{ font-size:.8rem; color:{T['muted']}; margin-top:2px; word-break: keep-all; }}
[class*="st-key-xpb_"] .stButton > button {{ min-height:58px !important; }}
[class*="st-key-xpb_"] .stButton > button p {{ font-size:1.1rem !important; font-weight:800 !important; }}
.xp-soon {{ border:1.5px dashed {T['border']}; border-radius:20px; padding:18px 20px; height:100%; word-break: keep-all; }}
.xp-soon b {{ display:flex; gap:7px; align-items:center; color:#4B5650; font-size:1rem; margin-bottom:6px; }}
.xp-soon div {{ font-size:.86rem; color:#9AA39D; line-height:1.5; }}
.xp-soon span {{ display:inline-block; margin-top:10px; font-size:.72rem; font-weight:800; color:{T['muted']}; background:{T['soft']};
  border-radius:999px; padding:2px 9px; }}
</style>
""", unsafe_allow_html=True)

blocks.crumb([("체험관", "views/home.py", None), (cat["name"], None, None)], "cat")
sub = f' <span style="font-size:1rem;color:{T["muted"]};font-weight:600">({cat["sub"]})</span>' if cat.get("sub") else ""
st.markdown(f'<div style="display:flex;gap:14px;align-items:center;margin-top:6px">'
            + ui.dz(f'<span style="width:54px;height:54px;border-radius:16px;background:{cat["color"]}17;display:flex;align-items:center;'
                    f'justify-content:center">{I(cat["icon"], 28, cat["color"])}</span>', "분야 아이콘",
                    "분야 카드와 같은 아이콘", inline=True) +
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

ready = [e for e in cat["experiences"] if e["status"] == "ready"]
soon = [e for e in cat["experiences"] if e["status"] != "ready"]

st.write("")
for e in ready:
    with st.container(key=f"xp_{e['key']}"):
        ui.dz_note("체험 대표 그림(썸네일)", "이 체험이 어떤 건지 한눈에 보이는 그림 · 지금은 없음 · 가로형 약 640×240")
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
