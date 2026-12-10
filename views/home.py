"""체험관: 체험 목록(data/experiences.json). 플랫폼 소개는 홈(landing)에서 한다."""
import streamlit as st

from core import data, ui

ui.setup("체험관", tools="footer")
I = ui.icon

st.markdown("""
<style>
.ex-h1 { font-size: 2rem; font-weight: 800; letter-spacing: -0.025em; margin: 6px 0 4px; padding: 0; }
.ex-lead { color: #6B7280; margin: 0 0 26px; word-break: keep-all; }
.st-key-ex_ready { border: 1px solid #E5E7EB; border-radius: 20px; padding: 26px 28px !important; }
.ex-meta { display:flex; gap:8px; flex-wrap:wrap; align-items:center; font-size:.8rem; font-weight:700; color:#6B7280; }
.ex-meta .on { color:#059669; background:#ECFDF5; border-radius:999px; padding:3px 10px; }
.ex-meta .dot { color:#D1D5DB; }
.ex-t { font-size: 1.5rem; font-weight: 800; letter-spacing: -0.02em; margin: 10px 0 6px; word-break: keep-all; }
.ex-d { color: #4B5563; line-height: 1.65; word-break: keep-all; margin-bottom: 16px; }
.ex-roles { display:grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
.ex-role { display:flex; flex-direction:column; gap:8px; padding: 12px; border-radius: 14px; background: #F6F7F9; word-break: keep-all; }
.ex-role b { font-size: .9rem; }
.ex-role span { display:block; margin-top:3px; font-size: .78rem; color: #6B7280; line-height: 1.5; }
.ex-way { font-size: .82rem; color: #6B7280; margin-top: 6px; line-height: 1.5; word-break: keep-all; }
.ex-soon-h { font-size: .8rem; font-weight: 800; color: #9CA3AF; letter-spacing: .04em; margin: 40px 0 10px; }
.ex-soon { border: 1px dashed #E5E7EB; border-radius: 16px; padding: 18px 20px; color: #9CA3AF; height: 100%; }
.ex-soon b { display:flex; align-items:center; gap:7px; color: #6B7280; font-size: 1rem; margin-bottom: 4px; }
.ex-soon div { font-size: .85rem; }
@media (max-width: 900px) { .ex-roles { grid-template-columns: repeat(2, 1fr); } }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="ex-h1">어떤 AI 활용법을 써 볼까요?</div>'
            '<p class="ex-lead">체험마다 ‘직접 써 보기 → 내 AI로 가져가기’ 순서로 진행돼요.</p>',
            unsafe_allow_html=True)

exps = data.experiences()
ready = [e for e in exps if e["status"] == "ready"]
soon = [e for e in exps if e["status"] != "ready"]
roles = data.roles()["roles"]

for e in ready:
    with st.container(key="ex_ready" if e["key"] == "ai-university" else f"ex_{e['key']}_box"):
        left, right = st.columns([2.6, 1], gap="large", vertical_alignment="center")
        with left:
            meta = '<span class="on">지금 체험 가능</span>' + "".join(
                f'<span class="dot">·</span><span>{x}</span>' for x in [e.get("minutes", "")] + e.get("tags", []) if x)
            st.markdown(f'<div class="ex-meta">{meta}</div><div class="ex-t">{e["title"]}</div>'
                        f'<div class="ex-d">{e["one_line"]}</div>', unsafe_allow_html=True)
        with right:
            if e["key"] == "ai-university":
                if st.button("빠른 코스 · 2~3분", key="exp_quick", type="primary", icon=ui.MATERIAL["quick"],
                             use_container_width=True):
                    st.switch_page("views/quick.py")
                if st.button("직접 해보기", key=f"exp_{e['key']}", icon=ui.MATERIAL["hub"], use_container_width=True):
                    st.switch_page(e["page"])
                st.markdown('<div class="ex-way">빠른 코스는 주제를 고르고 선택지만 눌러요. '
                            '직접 해보기는 AI가 내 답을 읽고 그 자리에서 만들어요.</div>', unsafe_allow_html=True)
            elif st.button("체험 시작하기", key=f"exp_{e['key']}", type="primary", use_container_width=True):
                st.switch_page(e["page"])
        if e["key"] == "ai-university":
            st.markdown('<div class="ex-roles">' + "".join(
                f'<div class="ex-role">{ui.role_badge(r["key"], 32)}<div><b>{r["name"]} · {r["ko"]}</b>'
                f'<span>{r["one_line"]}</span></div></div>' for r in roles) + '</div>', unsafe_allow_html=True)

if soon:
    st.markdown('<div class="ex-soon-h">곧 열릴 체험</div>', unsafe_allow_html=True)
    for col, e in zip(st.columns(len(soon)), soon):
        col.markdown(f'<div class="ex-soon"><b>{I("lock", 16)} {e["title"]}</b><div>{e["one_line"]}</div></div>',
                     unsafe_allow_html=True)

ui.footer()
