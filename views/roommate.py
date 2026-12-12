"""Roommate · 룸메이트: 개념 + 내 관심사 → 비유 → 연결표 → 비유의 한계 → 한 줄 요약"""
import streamlit as st

from generic import engine as ge
from generic import pages as gp
from core import data, state, ui
from roommate import engine as rm

ui.setup("Roommate", role="roommate")
ss = st.session_state
ss.setdefault("rm_result", None)

# 금리 말고 다른 주제를 골랐으면, 그 주제용 화면으로 (generic/)
if (_gt := ge.active()):
    gp.roommate(_gt)
    ui.footer()
    st.stop()

cmap = data.concept_by_id()

ui.why_box("roommate")

# ------------------------------------------------------------------ 입력
weak = state.weak_concepts()
prefill = ss.pop("roommate_prefill", None)
if prefill:
    ss.rm_concept = cmap[prefill]["name"]

order = weak + [c["id"] for c in data.concepts() if c["id"] not in weak]
labels = [("🔁 " if c in weak else "") + cmap[c]["name"] for c in order]
label_to_id = dict(zip(labels, order))
if ss.get("rm_concept") and ss.rm_concept not in labels:  # 이름만 넘어온 경우 표시용 라벨로 맞춤
    ss.rm_concept = next((l for l in labels if l.endswith(ss.rm_concept)), labels[0])
ss.setdefault("rm_concept", next((l for l in labels if l.endswith(cmap["C05"]["name"])), labels[0]))

st.markdown("#### 1. 어떤 개념을 비유해 볼까요?")
if weak:
    st.caption("🔁 표시는 Tutor나 Examiner에서 헷갈렸던 개념이에요.")
concept_label = st.pills("개념", labels, key="rm_concept", label_visibility="collapsed")

st.markdown("#### 2. 내 관심사는?")
interest_pick = st.pills("관심사", rm.interests(), key="rm_interest_pick", label_visibility="collapsed")
interest_typed = st.text_input("직접 입력", key="rm_interest_typed", placeholder="예: 롤, 베이킹, 러닝, 뮤지컬…")
question = st.text_input("이 개념에서 특히 궁금한 것 (선택)", key="rm_question",
                         placeholder="예: 금리를 올렸는데 주가가 오른 건 왜예요?")

interest = interest_typed.strip() or interest_pick
cid = label_to_id.get(concept_label) if concept_label else None
if st.button("룸메이트에게 비유 부탁하기", type="primary", disabled=not (cid and interest)):
    with st.spinner(f"'{interest}' 속 장면에서 '{cmap[cid]['name']}'과 닮은 구석을 찾는 중…"):
        ss.rm_result = {**rm.explain(cid, interest, question), "cid": cid, "interest": interest}
    st.rerun()

# ------------------------------------------------------------------ 결과
res = ss.rm_result
if res:
    c = cmap[res["cid"]]
    if res["source"] == "none":
        st.info(f"'{res['interest']}'(으)로 만든 비유는 AI 연결이 있어야 만들 수 있어요. 미리 준비된 조합으로 볼까요?")
        cols = st.columns(len(res["suggest"][:3]) or 1)
        for col, (scid, sint) in zip(cols, res["suggest"][:3]):
            if col.button(f"{cmap[scid]['name']} × {sint}", use_container_width=True):
                ss.rm_result = {**rm.explain(scid, sint), "cid": scid, "interest": sint}
                st.rerun()
    else:
        r = res["result"]
        ss.roommate_done = True
        ui.dz_note("비유 결과 카드 그림", "관심사 장면을 보여 주는 작은 그림 자리 · 지금은 글만 (관심사가 매번 달라서 공통 틀 그림 추천)")
        state.add_setting_card("roommate", "🛋️ Roommate · 룸메이트", [
            {"label": "룸메이트 비유 프롬프트 — 내 개념·관심사가 채워진 버전",
             "text": rm.takehome_prompt(c["name"], res["interest"])}])
        st.markdown(f"#### {res['interest']}(으)로 풀어 본 '{c['name']}'")
        if res["source"] == "ai":
            ui.ai_label()
        else:
            st.caption("팀이 미리 준비한 비유예요. AI가 연결되면 어떤 관심사든 그 자리에서 만들어요.")
        with st.chat_message("assistant", avatar=":material/weekend:"):
            st.caption(f"장면: {r['scene']}")
            st.write(r["analogy"])

        st.markdown("##### 비유와 개념 연결")
        rows = "\n".join(f"| {a} | {b} |" for a, b in r["mapping"])
        st.markdown(f"| 비유 속에서는 | 실제 개념에서는 |\n|---|---|\n{rows}")

        st.markdown("##### 이 비유가 안 맞는 곳")
        with st.container(border=True):
            for lim in r["limits"]:
                st.markdown(f"- {lim}")
            st.caption("비유는 이해를 돕는 다리일 뿐이에요. 안 맞는 곳까지 알아야 잘못 기억하지 않아요.")

        st.markdown(
            f'<div class="clover-callout"><div class="eyebrow">한 줄 요약</div>'
            f'<div style="font-size:1.35rem;font-weight:800;margin-top:6px">{r["one_liner"]}</div></div>',
            unsafe_allow_html=True,
        )

        st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기", icon=ui.MATERIAL["takehome"])
        c1, c2, _ = st.columns([1.2, 1, 2])
        if c1.button("다른 관심사로 다시", use_container_width=True):
            ss.rm_result = None
            st.rerun()
        if c2.button("다음: 가져가기", use_container_width=True, icon=":material/arrow_forward:"):
            st.switch_page("views/takehome.py")

ui.footer()
