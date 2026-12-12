"""다른 주제(미분 · 영어 회화 · 일본어 · 직접 입력)로 체험할 때의 역할 화면.
각 역할 페이지 맨 위에서 `if (t := ge.active()): pages.<역할>(t); st.stop()` 처럼 부른다."""
from __future__ import annotations

import streamlit as st

from advisor import syllabus
from core import state, ui
from generic import engine as ge
from quick import engine as q

ss = st.session_state
T = ui.TOKENS



def _take(role: str, title: str, items: list[dict], rerun: bool = True) -> None:
    """가져가기에 프롬프트를 담고 안내 링크를 보인다. 처음 담을 때는 위쪽 '가져가기 n' 숫자가 바뀌게 한 번 다시 그린다."""
    ss = st.session_state
    new = not any(c["role"] == role for c in ss.get("setting_cards", []))
    state.add_setting_card(role, title, items)
    if new and rerun:
        st.rerun()
    st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기",
                 icon=ui.MATERIAL["takehome"])

def _topic_bar(t: dict, role: str) -> None:
    c1, c2 = st.columns([4, 1.2], vertical_alignment="center")
    c1.markdown(f'<div class="clover-muted">주제 · <b style="color:{T["text"]}">{t["title"]}</b> ({t["subject"]})</div>',
                unsafe_allow_html=True)
    if c2.button("주제 바꾸기", key=f"g_{role}_topic", type="tertiary", icon=":material/swap_horiz:"):
        st.switch_page("views/hub.py")


def _choice(key: str, labels: list[str]) -> int | None:
    with st.container(key=f"dmnopts_{key}"):
        for i, (col, lab) in enumerate(zip(st.columns(len(labels)), labels)):
            if col.button(lab, key=f"{key}_{i}", use_container_width=True):
                return i
    return None


# ------------------------------------------------------------------ Advisor
LEVELS = ["처음이에요", "기초는 알아요", "한 번 배웠는데 다시"]


def advisor(t: dict) -> None:
    ss.setdefault("gadv_step", "intro")
    _topic_bar(t, "advisor")
    if ss.get("gadv_topic") != t["key"]:
        ss.gadv_step, ss.gadv_topic = "intro", t["key"]
    if ss.gadv_step == "intro":
        st.markdown("#### 좋은 지도교수는 가르치기 전에 먼저 묻는다")
        ui.why_box("advisor")
        if st.button("면담 시작하기", type="primary", key="gadv_start"):
            ss.gadv_step = "form"
            st.rerun()
        return
    if ss.gadv_step == "form":
        goals = [g["label"] for g in (t.get("advisor") or {}).get("goals", [])]
        with st.chat_message("assistant", avatar=":material/explore:"):
            st.markdown(f"**‘{t['title']}’, 왜 공부하고 싶어요?**")
            gp = st.pills("목적", goals, key="gadv_goal", label_visibility="collapsed") if goals else None
            gt = st.text_input("직접 입력", key="gadv_goal_t", placeholder="선택지에 없으면 직접 적어 주세요")
        with st.chat_message("assistant", avatar=":material/explore:"):
            st.markdown("**지금 어느 정도 알아요?**")
            lv = st.pills("수준", LEVELS, key="gadv_level", label_visibility="collapsed")
        with st.chat_message("assistant", avatar=":material/explore:"):
            st.markdown("**일주일에 얼마나 공부할 수 있어요?**")
            hours, sched = syllabus.time_picker("gadv", sched=ss.get("gadv_sched"))
        with st.chat_message("assistant", avatar=":material/explore:"):
            st.markdown("**몇 주 동안 할까요?**")
            weeks = syllabus.weeks_picker("gadv", 4)
        goal = (gt or "").strip() or gp
        if not (goal and lv):
            st.caption("목적과 지금 수준을 고르면 강의계획서를 만들 수 있어요.")
        if st.button("강의계획서 만들기", type="primary", disabled=not (goal and lv), key="gadv_make"):
            ss.gadv_profile = {"goal": goal, "level": lv, "weekly_hours": hours, "weeks": weeks, "schedule": sched}
            ss.gadv_sched = sched
            with st.status("강의계획서를 설계하는 중…", expanded=True) as s:
                st.write(f"목적 ‘{goal}’에 맞춰 주차 순서를 정하는 중…")
                st.write(f"일주일 {syllabus.fmt_min(int(hours * 60))} 안에 들어가게 자료·활동 시간을 더하는 중…")
                ss.gadv_result = ge.make_plan(t, ss.gadv_profile)
                s.update(label="설계 완료!", state="complete")
            ss.gadv_step = "result"
            st.rerun()
        return
    res, p = ss.gadv_result, ss.gadv_profile
    if res["source"] == "none":
        st.warning("직접 입력한 주제는 AI가 연결돼 있어야 강의계획서를 만들 수 있어요. 준비된 주제를 골라 주세요.")
        if st.button("면담 다시 하기", key="gadv_back0"):
            ss.gadv_step = "form"
            st.rerun()
        return
    st.markdown("#### 지도교수가 짜 준 강의계획서")
    if res["source"] == "ai":
        ui.ai_label()
    else:
        st.caption("AI를 쓸 수 없어서, 팀이 준비한 내용으로 같은 규칙(시간 예산·주차 수)에 맞춰 만들었어요.")
    ui.dz_note("강의계획서·시간표 꾸밈", "과하지 않게 · 내용은 AI가 채움 · 색·글꼴·종이 느낌 정도만 (advisor/syllabus.py)")
    syllabus.render({"plan": res["plan"]}, {**p, "known_terms": [p["level"]]}, t["key"], title=t["title"])
    st.markdown("#### 이번 주 시간표")
    wk = st.segmented_control("주차", [w["week"] for w in res["plan"]["weeks"]], default=1,
                              format_func=lambda x: f"{x}주차", key="gadv_tt", label_visibility="collapsed") or 1
    syllabus.timetable({"plan": res["plan"]}, p, wk)
    with st.expander("네잎클로버가 확인한 것 · 왜 이렇게 짰나요?"):
        for c in res["checks"]:
            st.markdown(f"{'✅' if c['ok'] else '❌'} {c['label']} <span class='clover-muted'>· {c['detail']}</span>",
                        unsafe_allow_html=True)
        for line in res["plan"].get("rationale", [])[:3]:
            st.markdown(f"- {line}")
    ss.curriculum_generic = res
    from advisor import takehome as adv_take
    _take("advisor", "🧭 Advisor · 지도교수", [
        {"label": "면담관 프롬프트 — 내 AI가 먼저 질문하게", "text": adv_take.interviewer_prompt(t["title"])}])
    c1, c2, c3 = st.columns(3)
    if c1.button("다시 만들기", use_container_width=True, icon=":material/refresh:", key="gadv_re"):
        ss.gadv_result = ge.make_plan(t, p)
        st.rerun()
    if c2.button("내 정보 고치기", use_container_width=True, icon=":material/edit:", key="gadv_edit"):
        ss.gadv_step = "form"
        st.rerun()
    if c3.button("다음: Tutor", type="primary", use_container_width=True, icon=":material/arrow_forward:", key="gadv_next"):
        st.switch_page("views/tutor.py")


# ------------------------------------------------------------------ Tutor (준비된 3단계 질문)
def tutor(t: dict) -> None:
    _topic_bar(t, "tutor")
    rounds = (t.get("tutor") or {}).get("rounds", [])
    if not rounds:
        ui.why_box("tutor")
        st.info("직접 입력한 주제는 튜터 질문이 준비돼 있지 않아요. 준비된 주제를 골라 주세요.")
        return
    if not ss.get("gtut_started"):
        st.markdown("#### 좋은 튜터는 답 대신 질문을 한다")
        ui.why_box("tutor")
        if st.button("튜터와 시작하기", type="primary", key="gtut_start"):
            ss.gtut_started, ss.gtut = True, {r: [] for r in range(len(rounds))}
            st.rerun()
        return
    tut = ss.setdefault("gtut", {r: [] for r in range(len(rounds))})

    def finished(r: int) -> bool:
        p, opts = tut[r], q.tutor_options(t, r)
        return bool(p) and (opts[p[-1]]["ok"] or len(p) >= 2)

    st.markdown(f"#### ‘{t['concept']}’, 질문으로 확인해 볼게요")
    cur = next((r for r in range(len(rounds)) if not finished(r)), None)
    last = len(rounds) - 1 if cur is None else cur
    for r in range(last + 1):
        opts = q.tutor_options(t, r)
        with st.chat_message("assistant", avatar=":material/forum:"):
            st.markdown(f'<span class="clover-tag">{r + 1}단계 · {rounds[r].get("level", "")}</span>', unsafe_allow_html=True)
            st.markdown(rounds[r]["question"])
        for nth, p in enumerate(tut[r]):
            with st.chat_message("user", avatar=":material/person:"):
                st.markdown(opts[p]["text"])
            with st.chat_message("assistant", avatar=":material/forum:"):
                st.markdown(opts[p]["reply"])
                if opts[p]["ok"] and r < len(rounds) - 1:
                    st.markdown("**좋아요, 조금 더 어려운 상황으로 가 볼게요.**")
                if not opts[p]["ok"] and nth == 1:
                    st.markdown(f"**정답은 “{next(o for o in opts if o['ok'])['text']}”예요.**")
        if r == cur:
            remain = [j for j in range(len(opts)) if j not in tut[r]]
            if tut[r]:
                st.caption("다시 골라 볼까요?")
            i = _choice(f"gtut{r}_{len(tut[r])}", [opts[j]["text"] for j in remain])
            if i is not None:
                tut[r].append(remain[i])
                st.rerun()
    if cur is None:
        rows = "".join(f'<div style="margin:4px 0"><b>{rounds[r]["concept"]}</b> — '
                       f'{q.STATUS_LABEL[q.tutor_status(tut[r], q.tutor_options(t, r))]}</div>' for r in range(len(rounds)))
        st.markdown(f'<div class="clover-callout"><div class="eyebrow">튜터의 이해도 진단</div>{rows}</div>',
                    unsafe_allow_html=True)
        from tutor import engine as tu
        _take("tutor", "💬 Tutor · 개인 튜터", [
            {"label": "소크라테스식 튜터 프롬프트", "text": tu.takehome_text(t["concept"], rounds[0]["question"])}])
        ss.gtut_done = True
        c1, c2, _ = st.columns([1, 1, 2])
        if c1.button("처음부터 다시", key="gtut_re", use_container_width=True):
            ss.gtut = {r: [] for r in range(len(rounds))}
            st.rerun()
        if c2.button("다음: Examiner", type="primary", key="gtut_next", use_container_width=True,
                     icon=":material/arrow_forward:"):
            st.switch_page("views/examiner.py")
    st.caption("이 주제는 팀이 준비한 3단계 질문으로 진행돼요. 금리 주제에서는 내 질문을 가져와 AI 튜터와 대화할 수 있어요.")


# ------------------------------------------------------------------ Examiner (채팅 시험 + PDF 노트)
def examiner(t: dict) -> None:
    _topic_bar(t, "examiner")
    step = ss.setdefault("gex_step", "intro")
    if step == "intro":
        st.markdown("#### 좋은 시험관은 헷갈린 것까지 남긴다")
        ui.why_box("examiner")
        if st.button("시험 보기", type="primary", key="gex_start"):
            with st.spinner("흔한 오해를 오답 보기로 넣어 문제를 만드는 중…"):
                ss.gex_qs, ss.gex_src = ge.exam_questions(t)
            for k in [k for k in ss.keys() if k.startswith(("gex_a_", "gex_f_", "gex_n_"))] + ["gex_memo", "gex_open"]:
                ss.pop(k, None)
            ss.gex_step = "exam" if ss.gex_qs else "none"
            st.rerun()
        return
    if step == "none":
        st.info("직접 입력한 주제는 AI가 연결돼 있어야 문제를 낼 수 있어요.")
        return
    qs = ss.gex_qs
    if step == "exam":
        answered = sum(ss.get(f"gex_a_{i}") is not None for i in range(len(qs)))
        answers, flags = {}, {}
        with st.container(key="exchat"):
            src = "AI가 이 주제로 출제" if ss.gex_src == "ai" else "준비된 문제"
            st.markdown(f'<div class="exc-top">{ui.role_badge("examiner", 36)}<div><b>시험관 AI</b><br>'
                        f'<span>{t["title"]} · {src} · {len(qs)}문항</span></div>'
                        f'<span class="live">답한 문제 {answered} / {len(qs)}</span></div>', unsafe_allow_html=True)
            with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                st.markdown(f"‘{t['title']}’ 시험을 시작할게요. 모르면 가장 그럴듯한 걸 고르고 **헷갈림**을 켜 주세요. "
                            "다 풀면 오답·정리 노트를 **파일로** 드릴게요.")
            for i, x in enumerate(qs):
                with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                    st.markdown(f"**Q{i + 1}. {x['q']}**")
                    pick = st.radio(f"Q{i + 1}", x["options"], index=None, key=f"gex_a_{i}", label_visibility="collapsed")
                answers[i] = None if pick is None else x["options"].index(pick)
                f, n = bool(ss.get(f"gex_f_{i}")), ""
                if pick is not None:
                    with st.chat_message("user", avatar=":material/person:"):
                        st.markdown(pick)
                        f = st.toggle("헷갈렸어요", key=f"gex_f_{i}")
                        if f:
                            n = st.text_input("어디가 헷갈렸나요? (선택)", key=f"gex_n_{i}")
                flags[i] = {"flag": f, "note": (n or "").strip()}
            memo = st.text_area("자유 메모", key="gex_memo", label_visibility="collapsed", height=80,
                                placeholder="헷갈렸던 것, 더 알고 싶은 것 (선택)")
            go = st.button(f"제출하고 노트 파일 받기 ({answered}/{len(qs)})", type="primary", key="gex_submit")
        if go:
            if answered < len(qs):
                st.warning("아직 안 푼 문제가 있어요. 모르면 가장 그럴듯한 것을 고르고 '헷갈렸어요'를 켜 주세요.")
                st.stop()
            ss.gex_note = ge.exam_note(t, qs, answers, flags, memo)
            ss.gex_pdf = ge.note_pdf(t, ss.gex_note)
            ss.gex_step = "note"
            ss.gex_done = True
            from examiner import engine as ex
            state.add_setting_card("examiner", "📝 Examiner · 시험관", [
                {"label": "시험관 프롬프트 — 이 주제가 채워진 버전", "text": ex.takehome_prompt(1, [t["title"]])}])
            st.rerun()
        return
    note = ss.gex_note
    fname = f"{t['title'].split(':')[0]}_오답정리노트.pdf".replace(" ", "_")
    with st.container(key="exchat"):
        st.markdown(f'<div class="exc-top">{ui.role_badge("examiner", 36)}<div><b>시험관 AI</b><br><span>채점 완료</span></div>'
                    f'<span class="live">{note["score"]} / {note["total"]}</span></div>', unsafe_allow_html=True)
        with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
            st.markdown(f"채점했어요. **{note['headline']}**")
            st.markdown(f'<div class="exfile">{ui.icon("file-type-pdf", 34, ui.ROLE_COLORS["examiner"])}<div>'
                        f'<div class="n">{fname}</div><div class="m">PDF · {max(1, len(ss.gex_pdf) // 1024)}KB</div></div></div>',
                        unsafe_allow_html=True)
            f1, f2, _ = st.columns([1, 1, 2])
            opened = f1.toggle("열어 보기", key="gex_open")
            f2.download_button("내려받기", data=ss.gex_pdf, file_name=fname, mime="application/pdf",
                               icon=":material/download:", use_container_width=True)
    if opened:
        with st.container(key="exdoc"):
            st.markdown(f"#### {t['title']} 오답·정리 노트")
            if note["wrong"]:
                st.markdown("##### ① 오답 노트")
                for w in note["wrong"]:
                    st.markdown(f"**Q{w['no']}. {w['q']}**  \n내 답: {w['mine']} → 정답: **{w['right']}**  \n{w['why']}")
            if note["confusions"]:
                st.markdown("##### ② 헷갈림 노트")
                for c in note["confusions"]:
                    st.markdown(f"**{('Q' + str(c['no']) + '. ') if c['no'] else ''}{c['q']}**")
                    st.markdown("".join(f'<div class="cf"><b>{lab}</b>{txt}</div>' for lab, txt in
                                        (("개념 설명", c["explain"]), ("이런 상황이에요", c["example"]),
                                         ("한 줄 정리", c["summary"])) if txt), unsafe_allow_html=True)
            st.markdown("##### ③ 핵심 정리")
            for s in note["summary"]:
                st.markdown(f"- {s}")
    st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기",
                 icon=ui.MATERIAL["takehome"])
    c1, c2, _ = st.columns([1, 1, 2])
    if c1.button("다시 시험 보기", key="gex_again", use_container_width=True):
        ss.gex_step = "intro"
        st.rerun()
    if c2.button("다음: Roommate", type="primary", key="gex_next", use_container_width=True, icon=":material/arrow_forward:"):
        st.switch_page("views/roommate.py")


# ------------------------------------------------------------------ Roommate
def roommate(t: dict) -> None:
    from roommate import engine as rm
    _topic_bar(t, "roommate")
    ui.why_box("roommate")
    st.markdown(f"#### ‘{t['concept']}’를 내 관심사로 비유해 볼게요")
    names = [n for n, _ in q.interests()]
    pick = st.pills("관심사", names, key="grm_pick", label_visibility="collapsed")
    typed = st.text_input("직접 입력", key="grm_typed", placeholder="예: 롤, 베이킹, 러닝, 뮤지컬…")
    interest = (typed or "").strip() or pick
    if st.button("룸메이트에게 비유 부탁하기", type="primary", disabled=not interest, key="grm_go"):
        with st.spinner(f"‘{interest}’ 속 장면에서 닮은 구석을 찾는 중…"):
            ss.grm_res = {**ge.analogy(t, interest), "interest": interest}
        st.rerun()
    res = ss.get("grm_res")
    if not res:
        return
    if res["source"] == "none" or not res["result"]:
        st.info(f"‘{res['interest']}’ 비유는 AI가 연결돼 있어야 만들 수 있어요. 지금은 {', '.join(names)} 중에서 골라 주세요.")
        return
    r = res["result"]
    ss.grm_done = True
    _take("roommate", "🛋️ Roommate · 룸메이트", [
        {"label": "룸메이트 비유 프롬프트 — 내 개념·관심사가 채워진 버전", "text": rm.takehome_prompt(t["concept"], res["interest"])}])
    st.markdown(f"#### {res['interest']}(으)로 풀어 본 ‘{t['concept']}’")
    if res["source"] == "ai":
        ui.ai_label()
    else:
        st.caption("팀이 미리 준비한 비유예요. AI가 연결되면 어떤 관심사든 그 자리에서 만들어요.")
    with st.chat_message("assistant", avatar=":material/weekend:"):
        st.caption(f"장면: {r['scene']}")
        st.write(r["analogy"])
    st.markdown("##### 비유와 개념 연결")
    st.markdown("| 비유 속에서는 | 실제 개념에서는 |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in r["mapping"]))
    st.markdown("##### 이 비유가 안 맞는 곳")
    for lim in r["limits"]:
        st.markdown(f"- {lim}")
    st.markdown(f'<div class="clover-callout"><div class="eyebrow">한 줄 요약</div>'
                f'<div style="font-size:1.3rem;font-weight:800;margin-top:6px">{r["one_liner"]}</div></div>',
                unsafe_allow_html=True)
    if st.button("다음: 가져가기", type="primary", key="grm_next", icon=":material/arrow_forward:"):
        st.switch_page("views/takehome.py")
