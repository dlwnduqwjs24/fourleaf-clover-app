"""Examiner · 시험관: 범위 고르기 → 시험 → 채점(코드) → 오답 분석(AI) → 약점·오답노트·복습 순서"""
import streamlit as st

from core import data, state, ui
from examiner import engine as ex

ui.setup("Examiner", role="examiner")
ss = st.session_state
ss.setdefault("ex_step", "setup")
ss.setdefault("examiner_results", {})
cmap = data.concept_by_id()


def go(step: str) -> None:
    ss.ex_step = step
    st.rerun()


# ------------------------------------------------------------------ 범위 고르기
if ss.ex_step == "setup":
    ui.why_box("examiner")
    st.markdown("#### 어떤 범위로 시험을 볼까요?")
    tutor_weak = ex.weak_from_tutor()
    cur = ex.curriculum_concepts(ss.get("curriculum"))
    options = []
    if tutor_weak:
        options.append("🎯 Tutor에서 헷갈린 개념 위주")
    if cur:
        options.append("📅 내 커리큘럼 1~2주차")
    options.append("✋ 직접 고르기")
    scope = st.segmented_control("범위", options, default=options[0], key="ex_scope", label_visibility="collapsed")
    if scope and scope.startswith("🎯"):
        chosen = tutor_weak
        st.caption("Tutor 문답에서 헷갈렸던 개념: " + ", ".join(cmap[c]["name"] for c in chosen))
    elif scope and scope.startswith("📅"):
        chosen = cur
        st.caption("커리큘럼 1~2주차 개념: " + ", ".join(cmap[c]["name"] for c in chosen))
    else:
        names = {c["name"]: c["id"] for c in data.concepts()}
        picked = st.multiselect("개념 고르기 (1~3개 추천)", list(names), default=[cmap["C05"]["name"]],
                                key="ex_pick", placeholder="개념을 골라 주세요")
        chosen = [names[p] for p in picked]
    st.caption(f"{ex.N_QUESTIONS}문제 · 약 3분 · 다 풀면 틀린 이유로 약점을 분석해 드려요. 고른 개념의 문제가 부족하면 기초(선수) 개념 문제로 채워요.")
    if st.button("시험 시작", type="primary", disabled=not chosen):
        with st.spinner("고른 개념의 '흔한 오해'를 오답 보기로 넣어 문제를 만드는 중…"):
            res = ex.generate(chosen)
        ss.ex_questions = res["questions"]
        ss.ex_source = res["source"]
        ss.ex_scope_concepts = chosen
        go("exam")

# ------------------------------------------------------------------ 시험
elif ss.ex_step == "exam":
    qs = ss.ex_questions
    st.markdown(
        ui.tag("내 범위에 맞춰 AI가 만든 문제", "amber") if ss.ex_source == "ai" else ui.tag("준비된 문제", "gray"),
        unsafe_allow_html=True,
    )
    st.caption("정답은 다 풀고 나서 알려 드려요. 모르면 가장 그럴듯한 것을 골라 주세요. 그 선택도 분석 재료가 돼요.")
    answers = {}
    for i, q in enumerate(qs, 1):
        with st.container(border=True):
            st.markdown(ui.tag(cmap[q["concept"]]["name"], "gray"), unsafe_allow_html=True)
            st.markdown(f"**Q{i}. {q['stem']}**")
            pick = st.radio(f"Q{i}", q["options"], index=None, key=f"ex_ans_{q['id']}", label_visibility="collapsed")
            answers[q["id"]] = None if pick is None else q["options"].index(pick)
    left = sum(a is None for a in answers.values())
    c1, c2, _ = st.columns([1.3, 1, 2])
    if c1.button("제출하고 분석 받기", type="primary", use_container_width=True):
        if left:
            st.warning(f"아직 {left}문제를 안 풀었어요. 모르면 가장 그럴듯한 것을 골라 주세요.")
            st.stop()
        graded = ex.grade(qs, answers)
        with st.spinner("오답을 고른 이유를 묶어서 약점을 찾는 중…"):
            res = ex.analyze(graded, ex.weak_from_tutor())
        ss.ex_graded = graded
        ss.ex_analysis = res
        ss.examiner_results = {c: a for c, a in graded["accuracy"].items()}
        ss.examiner_weak = [w["concept_id"] for w in res["analysis"]["weaknesses"]]
        state.add_setting_card("examiner", "📝 Examiner · 시험관", [
            {"label": "시험관 프롬프트 — 내 범위가 채워진 버전",
             "text": ex.takehome_prompt([cmap[c]["name"] for c in ss.ex_scope_concepts])}])
        go("result")
    if c2.button("범위 다시 고르기", use_container_width=True):
        go("setup")

# ------------------------------------------------------------------ 결과
else:
    g, res = ss.ex_graded, ss.ex_analysis
    a = res["analysis"]
    if res["source"] == "ai":
        ui.ai_label()
    with st.container(border=True):
        c1, c2 = st.columns([1, 3])
        c1.metric("점수", f"{g['score']} / {g['total']}")
        c2.markdown(f"#### {a['headline']}")

    st.markdown("##### 개념별 정답률")
    for c, acc in sorted(g["accuracy"].items(), key=lambda x: x[1]):
        right, n = g["counts"][c]
        st.markdown(f"{cmap[c]['name']} <span class='clover-muted'>· {right}/{n}</span>", unsafe_allow_html=True)
        st.progress(acc)

    if a["weaknesses"]:
        st.markdown("##### 🎯 약점 진단")
        for w in a["weaknesses"]:
            with st.container(border=True):
                st.markdown(f"**{cmap[w['concept_id']]['name']}**")
                st.write(w["diagnosis"])

    wrong = [r for r in g["rows"] if not r["correct"]]
    if wrong:
        st.markdown("##### 📓 오답노트")
        notes = {n["qid"]: n for n in a["wrong_notes"]}
        for r in wrong:
            q = r["q"]
            n = notes.get(q["id"], {})
            with st.expander(f"❌ {q['stem']}"):
                st.markdown(f"- 내 답: {q['options'][r['chosen']] if r['chosen'] is not None else '(없음)'}")
                st.markdown(f"- 정답: ✅ {q['options'][q['answer']]}")
                if n.get("why_wrong"):
                    st.markdown(f"- **왜 그 답을 골랐을까:** {n['why_wrong']}")
                st.markdown(f"- **기억할 한 줄:** {n.get('key_point') or q['explain']}")

    if a["review_order"]:
        st.markdown("##### 👉 복습 순서")
        for i, item in enumerate(a["review_order"], 1):
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"**{i}. {cmap[item['concept_id']]['name']}**  \n{item['action']}")
                target = item.get("role")
                if target in ("tutor", "roommate"):
                    if c2.button("바로 가기", key=f"ex_go_{i}", use_container_width=True):
                        ss[f"{target}_prefill"] = item["concept_id"]
                        st.switch_page(ui.ROLE_PAGES[target])
    if res.get("error") and res["source"] == "rule" and wrong:
        st.caption("⚠️ AI 분석 대신 문제마다 준비된 '오답별 오해 설명'으로 분석했어요.")

    with st.expander("📦 이 체험에 쓰인 설정 (가져가기에 저장됨)"):
        st.code(ex.takehome_prompt([cmap[c]["name"] for c in ss.ex_scope_concepts]), language=None)

    c1, c2, _ = st.columns([1, 1, 2])
    if c1.button("다시 시험 보기", type="primary", use_container_width=True):
        for k in [k for k in ss.keys() if k.startswith("ex_")]:
            del ss[k]
        st.rerun()
    if c2.button("교수진으로", use_container_width=True):
        st.switch_page("views/hub.py")

ui.footer()
