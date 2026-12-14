"""Advisor · 지도교수: 소개 → 면담 → 'AI가 파악한 나' → 설계 → 결과"""
import streamlit as st

from advisor import interviewer as iv
from advisor import planner, syllabus, takehome
from generic import engine as ge
from generic import pages as gp
from core import data, state, ui

ui.setup("Advisor", role="advisor")
ss = st.session_state
ss.setdefault("adv_step", "intro")

# 금리 말고 다른 주제를 골랐으면, 그 주제용 화면으로 (generic/)
if (_gt := ge.active()):
    with ui.scene_open("advisor"):
        gp.advisor(_gt)
    ui.scene_close("advisor")
    ui.footer()
    st.stop()


role = next(r for r in data.roles()["roles"] if r["key"] == "advisor")
ROLE_ICON = {"librarian": "📚", "tutor": "💬", "examiner": "📝", "roommate": "🛋️"}
ROLE_NAME = {"librarian": "Librarian", "tutor": "Tutor", "examiner": "Examiner", "roommate": "Roommate"}



def go(step: str) -> None:
    ss.adv_step = step
    st.rerun()


with ui.scene_open("advisor"):
    # ------------------------------------------------------------------ 소개
    if ss.adv_step == "intro":   # 12/14: 소개는 따로 페이지 → 체험 화면에 들어오면 바로 면담 시작
        ss.adv_history = []
        ss.adv_profile = {}
        ss.adv_q = iv.first_question()
        ss.adv_notice = None
        go("interview")

    # ------------------------------------------------------------------ 면담
    elif ss.adv_step == "interview":
        history = ss.adv_history
        q = ss.adv_q
        n = len(history) + 1
        st.markdown(
            f'<div class="clover-progress">질문 {n} / 최대 {iv.max_questions()}</div>', unsafe_allow_html=True
        )
        st.progress(min(n / iv.max_questions(), 1.0))

        for h in history:
            with st.chat_message("assistant", avatar=":material/explore:"):
                st.write(h["question"])
            with st.chat_message("user"):
                st.write(", ".join(h["answer"]) if isinstance(h["answer"], list) else h["answer"])

        with st.chat_message("assistant", avatar=":material/explore:"):
            if q.get("source") == "ai":
                st.markdown(ui.tag("앞 답변을 보고 AI가 만든 꼬리 질문", "amber"), unsafe_allow_html=True)
            st.markdown(f"**{q['question']}**")
            ui.why(q["why"])

            slot = q.get("target_slot")
            timed = slot in ("weekly_hours", "weeks")
            if slot == "weekly_hours":
                hours, sched = syllabus.time_picker(f"adv_t{n}", sched=ss.get("adv_sched"))
                sel, typed = f"주 {hours:g}시간", ""
            elif slot == "weeks":
                sel, typed = f"{syllabus.weeks_picker(f'adv_w{n}')}주", ""
            else:
                sel = st.pills(
                    "선택지",
                    q["options"],
                    selection_mode="multi" if q.get("multi") else "single",
                    key=f"adv_pick_{n}",
                    label_visibility="collapsed",
                )
                typed = st.text_input("직접 입력", key=f"adv_text_{n}", placeholder="선택지에 없으면 직접 적어 주세요")
            c1, c2, _ = st.columns([1, 1, 3])
            submit = c1.button("다음", type="primary", key=f"adv_next_{n}", use_container_width=True)
            dont = c2.button(iv.DONT_KNOW, key=f"adv_dk_{n}", use_container_width=True)
            if submit and slot == "weekly_hours":
                ss.adv_sched = sched

        if ss.get("adv_notice"):
            st.caption(ss.adv_notice)

        if submit or dont:
            if dont:
                answer = iv.DONT_KNOW
            elif typed.strip():
                answer = typed.strip() if not sel else (list(sel) + [typed.strip()] if q.get("multi") else typed.strip())
            else:
                answer = list(sel) if q.get("multi") else sel
            if not answer:
                st.warning("선택지를 고르거나 직접 입력해 주세요.")
                st.stop()
            history.append({**q, "answer": answer})
            with st.spinner("답변을 정리하고, 다음에 물어볼 것을 고르는 중…"):
                res = iv.next_step(ss.adv_profile, history, q, answer)
            ss.adv_profile = res["profile"]
            ss.adv_notice = (
                "⚠️ AI 연결이 안 돼서 기본 질문으로 이어가요." if res["ai_error"] and not res["ai_used"] else None
            )
            if res["next"] is None:
                go("review")
            ss.adv_q = res["next"]
            st.rerun()

        if st.button("처음부터 다시", key="adv_restart_iv"):
            state.reset_advisor()
            st.rerun()

    # ------------------------------------------------------------------ AI가 파악한 나
    elif ss.adv_step == "review":
        prof, defaulted = iv.finalize(ss.adv_profile)
        st.markdown("#### AI가 파악한 나")
        st.caption("면담 내용을 이렇게 정리했어요. 커리큘럼을 만들기 전에 틀린 곳이 있으면 고쳐 주세요.")
        if defaulted:
            labels = {s["key"]: s["label"] for s in iv.slot_defs()}
            st.info("답이 없었던 칸은 기본값으로 채웠어요: " + ", ".join(labels[k] for k in defaulted))

        terms = [c["term"] for c in data.concepts()]
        style_opts = ["듣기 (팟캐스트)", "보기 (영상·그림)", "읽기 (글)", "풀기 (문제)"]
        avoid_opts = ["수식", "그래프 해석", "긴 글"]

        def _keep(values, options):
            return [v for v in (values or []) if v in options]

        with st.container(border=True):
            goal = st.text_input("목적", value=prof.get("goal", ""))
            known = st.multiselect(
                "친구에게 설명할 수 있는 용어",
                terms + [k for k in prof.get("known_terms", []) if k not in terms],
                default=prof.get("known_terms", []),
                placeholder="없으면 비워 두세요",
            )
            st.markdown("**공부 시간**")
            hours, sched = syllabus.time_picker("adv_rv", float(prof.get("weekly_hours", 2)),
                                                ss.get("adv_sched") or {"mode": "total", "total": float(prof.get("weekly_hours", 2))})
            weeks = syllabus.weeks_picker("adv_rv", int(prof.get("weeks", 4)))
            style = st.multiselect("선호 방식", style_opts + [s for s in prof.get("style", []) if s not in style_opts],
                                   default=prof.get("style", []), placeholder="선택하세요")
            focus = st.text_input("특히 궁금한 것", value=prof.get("focus", ""))
            avoid = st.multiselect("피하고 싶은 것", avoid_opts + [a for a in prof.get("avoid", []) if a not in avoid_opts],
                                   default=prof.get("avoid", []), placeholder="없으면 비워 두세요")

        c1, c2, _ = st.columns([1.4, 1, 2])
        if c1.button("이대로 커리큘럼 만들기", type="primary", use_container_width=True):
            p = {"goal": goal, "known_terms": known, "weekly_hours": hours, "weeks": weeks,
                 "style": style or ["보기 (영상·그림)"], "schedule": sched}
            if focus.strip():
                p["focus"] = focus.strip()
            if avoid:
                p["avoid"] = avoid
            ss.profile = p
            go("planning")
        if c2.button("면담 다시 하기", use_container_width=True):
            state.reset_advisor()
            st.rerun()

    # ------------------------------------------------------------------ 설계 (기다리는 동안 '내 답이 쓰이는 중'을 보여줌)
    elif ss.adv_step == "planning":
        p = ss.profile
        budget = planner.budget_minutes(p)
        with st.status("나만의 커리큘럼을 설계하는 중…", expanded=True) as s:
            st.write(f"🎯 목적 '{p['goal']}'에 맞춰 개념 순서를 정하는 중…")
            st.write(f"⏱️ 주 {p['weekly_hours']:g}시간 = {budget}분 안에 들어가도록 실제 자료 길이로 계산하는 중…")
            st.write(f"🎧 선호 방식 '{', '.join(x.split(' (')[0] for x in p['style'])}'에 맞는 자료를 먼저 고르는 중…")
            if p.get("known_terms"):
                st.write(f"✅ 이미 설명할 수 있는 '{', '.join(p['known_terms'])}'은(는) 복습으로 돌리는 중…")
            if p.get("focus"):
                st.write(f"🔎 '{p['focus']}'와 관련된 개념을 앞쪽 주차로 당기는 중…")
            result = planner.generate(p)
            s.update(label="설계 완료!", state="complete")
        ss.curriculum = result
        state.add_setting_card("advisor", "🧭 Advisor · 지도교수", takehome.card_items(p))
        go("result")

    # ------------------------------------------------------------------ 결과
    elif ss.adv_step == "result":
        result = ss.curriculum
        plan, p = result["plan"], ss.profile
        budget = planner.budget_minutes(p)
        res_by_id = data.all_resources_by_id()
        con_by_id = data.concept_by_id()

        hc, gc = st.columns([3, 1.15], vertical_alignment="center")
        with hc:
            st.markdown("#### 지도교수가 짜 준 강의계획서")
            if result["source"] == "rule":
                st.caption("지금 AI가 응답하지 않아서, 같은 규칙(자료 목록·시간 예산)으로 만든 기본 커리큘럼이에요.")
            else:
                ui.ai_label()
        with gc:
            if syllabus.glance_button(len(plan["weeks"])):
                syllabus.glance_dialog(result, p, ss.get("topic_key", "rates"))
        ui.dz_note("강의계획서·시간표 꾸밈", "1차 완성: 문서처럼 얇은 선·흰 바탕 · 더 다듬을 때도 과하지 않게 (advisor/syllabus.py)")
        syllabus.render(result, p, ss.get("topic_key", "rates"))

        st.markdown("#### 이번 주 시간표")
        wk = st.segmented_control("주차", [w["week"] for w in plan["weeks"]], default=1, format_func=lambda x: f"{x}주차",
                                  key="adv_tt_week", label_visibility="collapsed") or 1
        syllabus.timetable(result, p, wk)
        st.caption("공부하는 요일마다, 그 주 자료와 활동을 순서대로 고르게 나눠 담았어요.")

        with st.expander("네잎클로버가 확인한 것 · 왜 이렇게 짰나요?"):
            for c in result["checks"]:
                st.markdown(f"{'✅' if c['ok'] else '❌'} {c['label']} <span class='clover-muted'>· {c['detail']}</span>",
                            unsafe_allow_html=True)
            for line in plan.get("rationale", [])[:3]:
                st.markdown(f"- {line}")

        st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기", icon=ui.MATERIAL["takehome"])

        c1, c2, c3 = st.columns(3)
        if c1.button("다시 만들기", use_container_width=True, icon=":material/refresh:"):
            go("planning")
        if c2.button("내 정보 고치기", use_container_width=True, icon=":material/edit:"):
            ss.adv_profile = dict(ss.profile)
            go("review")
        if c3.button("다음: Librarian", type="primary", use_container_width=True, icon=":material/arrow_forward:"):
            st.switch_page("views/librarian.py")
ui.scene_close("advisor")

ui.footer()
