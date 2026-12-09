"""Examiner · 시험관: 주차 고르기 → 20문항 시험(헷갈림 표시·메모) → 채점(코드) → 오답 및 정리 노트(틀)"""
import streamlit as st

from core import data, state, ui
from examiner import engine as ex

ui.setup("Examiner", role="examiner")
ss = st.session_state
ss.setdefault("ex_step", "pick")
ss.setdefault("examiner_results", {})
ss.setdefault("examiner_notes", {})
cmap = data.concept_by_id()


def go(step: str) -> None:
    ss.ex_step = step
    st.rerun()


def clear_exam() -> None:
    for k in [k for k in ss.keys() if k.startswith(("ex_ans_", "ex_flag_", "ex_note_"))] + ["ex_memo"]:
        ss.pop(k, None)


# ------------------------------------------------------------------ 주차 고르기
if ss.ex_step == "pick":
    ui.why_box("examiner")
    wk, is_default = ex.weeks(ss.get("curriculum"))
    st.markdown("#### 몇 주차 시험을 볼까요?")
    if is_default:
        st.caption("Advisor 커리큘럼이 아직 없어서 기본 4주 커리큘럼으로 보여줘요. "
                   "Advisor에서 나만의 커리큘럼을 만들면 그 주차로 바뀌어요.")
    for row_start in range(0, len(wk), 4):
        cols = st.columns(4)
        for col, w in zip(cols, wk[row_start:row_start + 4]):
            with col, st.container(border=True):
                done = ss.examiner_notes.get(w["week"])
                st.markdown(f"##### {w['week']}주차" + (" &nbsp;" + ui.tag("✓ 응시함") if done else ""),
                            unsafe_allow_html=True)
                st.markdown("".join(ui.tag(cmap[c]["name"], "gray") for c in w["concept_ids"]),
                            unsafe_allow_html=True)
                if done:
                    st.caption(f"지난 점수 {done['score']}/{done['total']}")
                if st.button("시험 보기" if not done else "다시 보기", key=f"ex_week_{w['week']}",
                             type="primary" if not done else "secondary", use_container_width=True):
                    clear_exam()
                    with st.spinner(f"{w['week']}주차 개념의 '흔한 오해'를 오답 보기로 넣어 {ex.N_QUESTIONS}문항을 만드는 중…"):
                        res = ex.generate(w["concept_ids"])
                    ss.ex_week = w
                    ss.ex_questions = res["questions"]
                    ss.ex_source = res["source"]
                    go("exam")
    st.caption(f"주차마다 {ex.N_QUESTIONS}문항(객관식 위주 + OX) · 약 15분 · 헷갈린 문제는 표시하고 메모를 남길 수 있어요.")

# ------------------------------------------------------------------ 시험
elif ss.ex_step == "exam":
    w, qs = ss.ex_week, ss.ex_questions
    n_mcq = sum(q.get("type", "mcq") == "mcq" for q in qs)
    st.markdown(f"#### 📝 {w['week']}주차 시험 · {', '.join(cmap[c]['name'] for c in w['concept_ids'])}")
    tag = {"ai": ui.tag("이번 주 범위로 AI가 만든 문제", "amber"),
           "ai+bank": ui.tag("AI가 만든 문제 + 준비된 문제", "amber"),
           "bank": ui.tag("준비된 문제", "gray")}[ss.ex_source]
    st.markdown(tag + ui.tag(f"객관식 {n_mcq} · OX {len(qs) - n_mcq}", "gray"), unsafe_allow_html=True)
    if len(qs) < ex.N_QUESTIONS:
        st.caption(f"이번 주차는 준비된 문제가 {len(qs)}문항이에요. AI가 연결되면 {ex.N_QUESTIONS}문항으로 출제돼요.")
    answered = sum(ss.get(f"ex_ans_{q['id']}") is not None for q in qs)
    st.markdown(f'<div class="clover-progress">답한 문제 {answered} / {len(qs)}</div>', unsafe_allow_html=True)
    st.progress(answered / len(qs))
    st.caption("정답은 다 풀고 나서 알려 드려요. 모르면 가장 그럴듯한 것을 고르고 '🤔 헷갈렸어요'를 눌러 두세요. "
               "그 표시가 정리 노트의 재료가 돼요.")

    answers, confusions = {}, {}
    for i, q in enumerate(qs, 1):
        if i == 1 and n_mcq:
            st.markdown("##### Part 1. 객관식")
        if i == n_mcq + 1 and n_mcq < len(qs):
            st.markdown("##### Part 2. OX")
        with st.container(border=True):
            st.markdown(ui.tag(cmap[q["concept"]]["name"], "gray")
                        + (ui.tag("선수 개념 복습", "amber") if q.get("review") else ""), unsafe_allow_html=True)
            st.markdown(f"**Q{i}. {q['stem']}**")
            pick = st.radio(f"Q{i}", q["options"], index=None, key=f"ex_ans_{q['id']}",
                            horizontal=q.get("type") == "ox", label_visibility="collapsed")
            answers[q["id"]] = None if pick is None else q["options"].index(pick)
            flag = st.checkbox("🤔 헷갈렸어요", key=f"ex_flag_{q['id']}")
            note = st.text_input("어디가 헷갈렸나요? (선택)", key=f"ex_note_{q['id']}",
                                 placeholder="예: 보기 2번과 3번이 둘 다 맞는 것 같았어요") if flag else ""
            confusions[q["id"]] = {"flag": flag, "note": note.strip()}

    st.markdown("##### 📝 헷갈렸던 것 · 더 알고 싶은 것")
    memo = st.text_area("자유 메모", key="ex_memo", label_visibility="collapsed", height=110,
                        placeholder="시험 보면서 헷갈렸던 개념, 더 알고 싶은 것을 자유롭게 적어 주세요. 정리 노트에 답을 달아 드려요.")

    c1, c2, _ = st.columns([1.4, 1, 2])
    if c1.button("제출하고 노트 받기", type="primary", use_container_width=True):
        left = [i for i, q in enumerate(qs, 1) if answers[q["id"]] is None]
        if left:
            st.warning("아직 안 푼 문제가 있어요: " + ", ".join(f"Q{i}" for i in left)
                       + ". 모르면 가장 그럴듯한 것을 고르고 '헷갈렸어요'를 눌러 주세요.")
            st.stop()
        graded = ex.grade(qs, answers)
        with st.spinner("틀린 이유와 헷갈린 지점을 묶어서 오답·정리 노트를 만드는 중…"):
            res = ex.make_note(graded, confusions, memo)
        ss.ex_graded, ss.ex_note, ss.ex_confusions, ss.ex_memo_saved = graded, res, confusions, memo
        ss.examiner_results = {**ss.examiner_results, **graded["accuracy"]}
        ss.examiner_weak = [x["concept_id"] for x in res["note"]["weaknesses"]]
        ss.examiner_notes = {**ss.examiner_notes, w["week"]: {"score": graded["score"], "total": graded["total"]}}
        state.add_setting_card("examiner", "📝 Examiner · 시험관", [
            {"label": "주차 시험관 프롬프트 — 이번 주 범위가 채워진 버전",
             "text": ex.takehome_prompt(w["week"], [cmap[c]["name"] for c in w["concept_ids"]])}])
        go("note")
    if c2.button("주차 다시 고르기", use_container_width=True):
        go("pick")

# ------------------------------------------------------------------ 오답 및 정리 노트 (틀)
else:
    # 노트의 최종 모습은 추후 확정. 지금은 섹션 구조(요약 → 약점 → 오답 → 헷갈림 → 개념 정리)만 잡아 둔다.
    w, g, res = ss.ex_week, ss.ex_graded, ss.ex_note
    note, rows = res["note"], {r["q"]["id"]: r for r in ss.ex_graded["rows"]}
    st.markdown(f"#### 📒 {w['week']}주차 오답 및 정리 노트")
    if res["source"] == "ai":
        ui.ai_label()

    # 요약
    with st.container(border=True):
        c1, c2 = st.columns([1, 3])
        c1.metric("점수", f"{g['score']} / {g['total']}")
        c2.markdown(f"**{note['headline']}**")
        flagged_n = sum(1 for v in ss.ex_confusions.values() if v["flag"])
        c2.caption(f"헷갈렸다고 표시한 문제 {flagged_n}개"
                   + (" · 자유 메모 있음" if ss.ex_memo_saved.strip() else ""))
        for c, acc in sorted(g["accuracy"].items(), key=lambda x: x[1]):
            right, n = g["counts"][c]
            st.markdown(f"{cmap[c]['name']} <span class='clover-muted'>· {right}/{n}</span>", unsafe_allow_html=True)
            st.progress(acc)

    # ① 약점
    st.markdown("##### ① 약점 개념")
    if note["weaknesses"]:
        for x in note["weaknesses"]:
            with st.container(border=True):
                st.markdown(f"**{cmap[x['concept_id']]['name']}**")
                st.write(x["diagnosis"])
    else:
        st.caption("틀린 개념이 없어요.")

    # ② 오답 노트
    st.markdown("##### ② 오답 노트")
    wrong = [r for r in g["rows"] if not r["correct"]]
    notes = {n["qid"]: n for n in note["wrong_notes"]}
    if not wrong:
        st.caption("틀린 문제가 없어요.")
    for r in wrong:
        q, n = r["q"], notes.get(r["q"]["id"], {})
        with st.expander(f"❌ Q{r['no']}. {q['stem']}"):
            st.markdown(f"- 내 답: {q['options'][r['chosen']]}")
            st.markdown(f"- 정답: ✅ {q['options'][q['answer']]}")
            st.markdown(f"- **왜 그 답을 골랐을까:** {n.get('why_wrong') or ex._wrong_reason(q, r['chosen'])}")
            st.markdown(f"- **기억할 한 줄:** {n.get('key_point') or q['explain']}")

    # ③ 헷갈림 노트
    st.markdown("##### ③ 헷갈림 노트")
    if not note["confusion_notes"]:
        st.caption("헷갈렸다고 표시한 문제나 메모가 없어요.")
    for c in note["confusion_notes"]:
        with st.container(border=True):
            if c["about"] == "memo":
                st.markdown("**📝 내 메모**")
                st.markdown(f"> {ss.ex_memo_saved.strip()}")
            else:
                r = rows.get(c["about"])
                if not r:
                    continue
                mark = "✅ 맞혔지만 헷갈림" if r["correct"] else "❌ 틀렸고 헷갈림"
                st.markdown(f"**Q{r['no']}. {r['q']['stem']}** &nbsp; {ui.tag(mark, 'amber')}", unsafe_allow_html=True)
                memo_q = ss.ex_confusions.get(c["about"], {}).get("note")
                if memo_q:
                    st.markdown(f"> {memo_q}")
            st.write(c["answer"])

    # ④ 개념 정리 노트
    st.markdown("##### ④ 개념 정리 노트")
    if not note["summary_notes"]:
        st.caption("이번 주 개념을 잘 이해하고 있어요.")
    for s in note["summary_notes"]:
        with st.container(border=True):
            st.markdown(f"**{cmap[s['concept_id']]['name']}**")
            for p in s["points"]:
                st.markdown(f"- {p}")

    with st.expander("📦 이 체험에 쓰인 설정 (가져가기에 저장됨)"):
        st.code(ex.takehome_prompt(w["week"], [cmap[c]["name"] for c in w["concept_ids"]]), language=None)

    c1, c2, _ = st.columns([1, 1, 2])
    if c1.button("다른 주차 시험", type="primary", use_container_width=True):
        go("pick")
    if c2.button("교수진으로", use_container_width=True):
        st.switch_page("views/hub.py")

ui.footer()
