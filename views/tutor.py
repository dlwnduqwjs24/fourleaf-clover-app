"""Tutor · 개인 튜터: 내 질문 → 예측 질문 → 되묻기 → 반전 → 이해도 진단"""
import streamlit as st

from generic import engine as ge
from generic import pages as gp
from core import data, state, ui
from tutor import engine as tu

ui.setup("Tutor", role="tutor")

# 금리 말고 다른 주제를 골랐으면, 그 주제용 화면으로 (generic/)
if (_gt := ge.active()):
    with ui.scene_open("tutor"):
        gp.tutor(_gt)
    ui.scene_close("tutor")
    ui.footer()
    st.stop()

ss = st.session_state
ss.setdefault("tut_sess", None)
ss.setdefault("tut_hints", [])
ss.setdefault("tutor_results", {})
role = next(r for r in data.roles()["roles"] if r["key"] == "tutor")
concepts = data.concept_by_id()



def reset() -> None:
    for k in list(ss.keys()):
        if k.startswith("tut_"):
            del ss[k]
    st.rerun()


def fill_from_suggestion() -> None:
    if ss.get("tut_suggest"):
        ss.tut_input = ss.tut_suggest


def begin(cid: str, question: str) -> None:
    ss.tut_sess = tu.start(cid, question)
    ss.tut_hints = []
    ss.tut_pick_needed = False
    st.rerun()


sess = ss.tut_sess

# Examiner '복습 순서'에서 넘어온 경우: 그 개념의 추천 질문을 입력칸에 채워 둔다
_pre = ss.pop("tutor_prefill", None)
if _pre and sess is None:
    ss.tut_input = tu.cmap(_pre)["suggested_questions"][0]

with ui.scene_open("tutor"):
    # ------------------------------------------------------------------ 질문 가져오기
    if sess is None:
        with st.chat_message("assistant", avatar=ui.MATERIAL["tutor"]):
            st.markdown("**무엇이 막혔어요?** 바로 답을 주는 대신, 쉬운 상황부터 질문을 점점 깊게 해서 "
                        "어디서 막히는지 같이 찾아갈게요. *(소크라테스 문답법)*")
        sugg = tu.suggested_questions(ss.get("curriculum"))
        st.markdown(
            '<div class="clover-muted" style="margin-top:0.2rem">이런 걸 물어봐도 좋아요'
            + (" · 내 커리큘럼에서 골랐어요" if ss.get("curriculum") else "") + "</div>",
            unsafe_allow_html=True,
        )
        st.pills("추천 질문", [q for q, _ in sugg], key="tut_suggest", on_change=fill_from_suggestion,
                 label_visibility="collapsed")
        qc, bc = st.columns([5, 1.1], vertical_alignment="bottom")
        q = qc.text_input("무엇이 궁금해요?", key="tut_input", label_visibility="collapsed",
                          placeholder="튜터에게 물어볼 것을 적어 주세요 · 예: 금리를 올렸는데 주가가 오른 건 왜예요?")
        if bc.button("튜터에게 묻기", type="primary", icon=":material/send:", use_container_width=True):
            if not q.strip():
                st.warning("궁금한 것을 적거나 위의 추천 질문을 눌러 주세요.")
                st.stop()
            with st.spinner("질문이 어떤 개념에 가까운지 찾는 중…"):
                cid, _src = tu.match_concept(q)
            if cid:
                begin(cid, q.strip())
            ss.tut_pick_needed = True
            ss.tut_pending_q = q.strip()
            st.rerun()

        if ss.get("tut_pick_needed"):
            st.info("이 질문은 준비된 개념과 바로 연결되지 않았어요. 어떤 개념에 가까운가요?")
            names = {c["name"]: c["id"] for c in data.concepts()}
            pick = st.pills("개념 고르기", list(names), key="tut_concept_pick", label_visibility="collapsed")
            if pick:
                begin(names[pick], ss.tut_pending_q)

    # ------------------------------------------------------------------ 문답
    elif not sess["done"]:
        c = concepts[sess["cid"]]
        with st.container(border=True):
            st.markdown(f"**내 질문 ·** {sess['user_question']}")
            st.markdown(ui.tag(c["name"], "gray"), unsafe_allow_html=True)
        n = len(sess["turns"]) + 1
        st.markdown(f'<div class="clover-progress">문답 {n} / {tu.max_rounds()}</div>', unsafe_allow_html=True)
        st.progress(min(n / tu.max_rounds(), 1.0))

        for t in sess["turns"]:
            with st.chat_message("assistant", avatar=ui.MATERIAL["tutor"]):
                if t["ack"]:
                    st.write(t["ack"])
                st.write(t["question"])
            with st.chat_message("user", avatar=":material/person:"):
                st.write(t["choice"] + (f" — {t['reason']}" if t["reason"] else ""))

        cur = sess["current"]
        with st.chat_message("assistant", avatar=ui.MATERIAL["tutor"]):
            if not sess["turns"]:
                st.write("좋은 질문이에요! 바로 답하기 전에, 먼저 예측해 볼까요?")
                ui.why("틀려도 괜찮아요. 어디서 막히는지 찾는 게 목적이에요.")
            elif cur["ack"]:
                st.write(cur["ack"])
            if cur["source"] == "ai":
                st.markdown(ui.tag("내 답을 보고 AI가 만든 질문", "amber"), unsafe_allow_html=True)
            st.markdown(f"**{cur['question']}**")
            for h in ss.tut_hints:
                st.info(f"💡 {h}")
            choice = st.pills("선택지", cur["options"], key=f"tut_pick_{n}", label_visibility="collapsed")
            reason = st.text_input("이유를 한 줄로 (선택)", key=f"tut_reason_{n}",
                                   placeholder="왜 그렇게 생각했는지 적으면 튜터가 더 정확히 짚어 줘요")
            c1, c2, c3 = st.columns([1, 1, 1.4])
            go = c1.button("답하기", type="primary", key=f"tut_go_{n}", use_container_width=True)
            hint = c2.button("💡 힌트", key=f"tut_hint_{n}", use_container_width=True,
                             disabled=sess["hints_used"] >= len(tu.cmap(sess["cid"])["hints"]))
            quit_ = c3.button("정답 보고 끝내기", key=f"tut_quit_{n}", use_container_width=True)

        for note in sess["notices"][-1:]:
            st.caption(f"⚠️ {note}")

        if hint:
            h = tu.next_hint(sess)
            if h:
                ss.tut_hints.append(h)
            st.rerun()
        if quit_:
            tu.give_up(sess)
            st.rerun()
        if go:
            if not choice and not reason.strip():
                st.warning("선택지를 고르거나 이유를 적어 주세요.")
                st.stop()
            with st.spinner("튜터가 답을 읽고, 다음에 물어볼 것을 고르는 중…"):
                tu.answer(sess, choice, reason)
            ss.tut_hints = []
            st.rerun()

    # ------------------------------------------------------------------ 결과
    else:
        r = tu.result(sess)
        ss.tutor_results[sess["cid"]] = r["statuses"]
        state.add_setting_card("tutor", "💬 Tutor · 개인 튜터",
                               [{"label": "소크라테스식 튜터 프롬프트 — 내 질문이 채워진 버전",
                                 "text": tu.takehome_prompt(sess)}])

        st.markdown(f"#### 🔍 이해도 진단 · {r['concept']['name']}")
        st.caption(f"내 질문 · {sess['user_question']}")
        if sess.get("final_ack"):
            with st.chat_message("assistant", avatar=ui.MATERIAL["tutor"]):
                st.write(sess["final_ack"])

        with st.container(border=True):
            for row in r["rows"]:
                st.markdown(f"{row['status_label']} &nbsp; {row['label']}", unsafe_allow_html=True)
            if sess["ended_by"] == "give_up":
                st.caption("문답을 중간에 끝내서, 확인하지 못한 부분이 있어요.")

        if r["corrected"]:
            st.markdown("##### 🔄 스스로 고친 지점")
            st.caption("정답을 듣지 않고, 질문에 답하면서 스스로 생각을 바꾼 곳이에요. 이렇게 고친 이해가 가장 오래 남아요.")
            for cf in r["corrected"]:
                with st.container(border=True):
                    st.markdown(f"**{cf['checkpoint']}**")
                    if cf["evidence"]:
                        st.markdown(f"> 처음 내 답: “{cf['evidence']}”")
                    if cf["after"]:
                        st.markdown(f"> 나중 내 답: “{cf['after']}”")

        if r["confused"]:
            st.markdown("##### 🧩 내가 헷갈린 지점")
            for cf in r["confused"]:
                with st.container(border=True):
                    st.markdown(f"**{cf['checkpoint']}**")
                    if cf["evidence"]:
                        st.markdown(f"> 내 답: “{cf['evidence']}”")
                    if cf["belief"]:
                        st.caption(f"많이 하는 오해: {cf['belief']}")

        st.markdown("##### 📖 이제 정리해 볼게요")
        with st.container(border=True):
            st.write(r["summary"])

        st.markdown("##### 👉 다음에 할 일")
        if r["confused"]:
            st.markdown("- 📝 **Examiner**에서 이 개념 문제를 풀어 보면, 헷갈린 부분을 다시 확인할 수 있어요. (준비 중)")
            st.markdown("- 🛋️ **Roommate**에게 내 관심사로 비유해 달라고 하면 오래 기억에 남아요. (준비 중)")
        if r["resource"]:
            res = r["resource"]
            st.markdown(f"- 📚 공식 자료로 다시 보기: [{res['title']}]({res['url']}) "
                        f"<span class='clover-muted'>· {res['org']}</span>", unsafe_allow_html=True)

        st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기", icon=ui.MATERIAL["takehome"])

        c1, c2, _ = st.columns([1, 1, 2])
        if c1.button("다른 질문하기", type="primary", use_container_width=True):
            reset()
        if c2.button("교수진으로", use_container_width=True):
            st.switch_page("views/hub.py")
ui.scene_close("tutor")

ui.footer()
