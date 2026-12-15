"""Examiner · 시험관: 주차·길이 고르기 → 5문항(부스용)/20문항 시험(문제마다 '긴가민가' 표시·메모) → 채점(코드) → 오답 및 정리 노트"""
import streamlit as st

from core import data, state, ui
from examiner import engine as ex
from generic import engine as ge
from generic import pages as gp
from examiner import pdf as expdf

ui.setup("Examiner", role="examiner")
T, C = ui.TOKENS, ui.ROLE_COLORS["examiner"]
st.markdown(f"""<style>
.st-key-exchat {{ background:#fff; border:1px solid {T['border']}; border-radius:12px; padding:0 22px 18px !important; }}
.exc-top {{ display:flex; align-items:center; gap:10px; padding:14px 2px 12px; border-bottom:1px solid {T['border']};
  margin:0 0 10px; }}
.exc-top b {{ font-size:.98rem; }} .exc-top span {{ font-size:.8rem; color:{T['muted']}; }}
.exc-top .live {{ margin-left:auto; font-size:.72rem; font-weight:800; color:{C}; background:{C}12; border-radius:6px; padding:3px 10px; }}
.st-key-exchat [data-testid="stChatMessage"] {{ background:transparent; border:none; padding:.35rem 0; }}
.st-key-exchat [data-testid="stChatMessageContent"] {{ background:{T['soft']}; border-radius:6px 16px 16px 16px; padding:10px 14px; }}
.st-key-exchat [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {{
  background:{T['primary']}; color:#fff; border-radius:10px 6px 16px 16px; }}
.st-key-exchat [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p {{ color:#fff; }}
.exfile {{ display:flex; gap:14px; align-items:center; background:#fff; border:1px solid {T['border']}; border-radius:10px;
  padding:14px 16px; }}
.exfile .n {{ font-weight:800; }} .exfile .m {{ font-size:.8rem; color:{T['muted']}; }}
.st-key-exdoc {{ background:#fff; border:1px solid {T['border']}; border-radius:6px; padding:30px 36px !important;
  box-shadow: 0 6px 16px -10px rgba(16,24,40,.18); }}
[class*="st-key-ex_flag_"] label, [class*="st-key-gex_f_"] label {{ border:1px dashed #E3A59B; border-radius:6px;
  padding:3px 10px 3px 6px; background:#fff; width:fit-content; margin-top:2px; }}
[class*="st-key-ex_flag_"]:has(input:checked) label, [class*="st-key-gex_f_"]:has(input:checked) label {{ background:#FDEDEA;
  border-style:solid; border-color:#E3A59B; }}
[class*="st-key-ex_flag_"] label p, [class*="st-key-gex_f_"] label p {{ font-size:.85rem; font-weight:700; color:#B4412F; }}
.cf {{ border-radius:8px; padding:10px 14px; margin:6px 0; background:{T['soft']}; word-break: keep-all; line-height:1.6; }}
.cf b {{ display:block; font-size:.76rem; color:{T['muted']}; margin-bottom:2px; }}
</style>""", unsafe_allow_html=True)

# 금리 말고 다른 주제를 골랐으면, 그 주제용 화면으로 (generic/)
if (_gt := ge.active()):
    with ui.scene_open("examiner"):
        gp.examiner(_gt)
    ui.scene_close("examiner")
    ui.footer()
    st.stop()

ss = st.session_state
ss.setdefault("ex_step", "pick")
ss.setdefault("examiner_results", {})
ss.setdefault("examiner_notes", {})
cmap = data.concept_by_id()


def go(step: str) -> None:
    ss.ex_step = step
    st.rerun()


def clear_exam() -> None:
    for k in [k for k in ss.keys() if k.startswith(("ex_ans_", "ex_flag_", "ex_note_"))] + ["ex_memo", "ex_pdf", "ex_open"]:
        ss.pop(k, None)


with ui.scene_open("examiner"):
    # ------------------------------------------------------------------ 주차 고르기
    if ss.ex_step == "pick":
        ui.why_box("examiner")
        wk, is_default = ex.weeks(ss.get("curriculum"))
        st.markdown("#### 몇 주차 시험을 볼까요?")
        length = st.segmented_control(
            "시험 길이", list(ex.LENGTHS), default="short", key="ex_len", label_visibility="collapsed",
            format_func=lambda k: f"{ex.LENGTHS[k]['label']} ({ex.LENGTHS[k]['time']})") or "short"
        L = ex.LENGTHS[length]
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
                        with st.spinner(f"{w['week']}주차 개념의 '흔한 오해'를 오답 보기로 넣어 {L['n']}문항을 만드는 중…"):
                            res = ex.generate(w["concept_ids"], n=L["n"], n_ox=L["ox"])
                        ss.ex_n = L["n"]
                        ss.ex_week = w
                        ss.ex_questions = res["questions"]
                        ss.ex_source = res["source"]
                        go("exam")
        st.caption(f"{L['n']}문항(객관식 위주 + OX) · {L['time']} · 확실하지 않은 문제는 ‘긴가민가’를 누르고 그 자리에 헷갈리는 점을 적을 수 있어요. "
                   "내 AI로 가져가는 프롬프트는 20문항 기준이에요.")

    # ------------------------------------------------------------------ 시험 (AI 채팅 안에서 보는 시험)
    elif ss.ex_step == "exam":
        w, qs = ss.ex_week, ss.ex_questions
        n_mcq = sum(q.get("type", "mcq") == "mcq" for q in qs)
        names = ", ".join(cmap[c]["name"] for c in w["concept_ids"])
        answered = sum(ss.get(f"ex_ans_{q['id']}") is not None for q in qs)
        if len(qs) < ss.get("ex_n", ex.N_QUESTIONS):
            st.caption(f"이번 주차는 준비된 문제가 {len(qs)}문항이에요. AI가 연결되면 {ss.get('ex_n', ex.N_QUESTIONS)}문항으로 출제돼요.")
        answers, confusions = {}, {}
        with st.container(key="exchat"):
            src = {"ai": "AI가 이번 주 범위로 출제", "ai+bank": "AI 출제 + 준비된 문제", "bank": "준비된 문제"}[ss.ex_source]
            st.markdown(f'<div class="exc-top">{ui.role_badge("examiner", 36)}<div><b>시험관 AI</b><br>'
                        f'<span>{w["week"]}주차 · {src} · 객관식 {n_mcq} · OX {len(qs) - n_mcq}</span></div>'
                        f'<span class="live">답한 문제 {answered} / {len(qs)}</span></div>', unsafe_allow_html=True)
            with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                st.markdown(f"{w['week']}주차 시험을 시작할게요. 범위는 **{names}**예요. 정답은 다 풀고 나서 알려 드려요. "
                            "답이 확실하지 않으면 문제 아래 **긴가민가**를 누르고 헷갈리는 점을 적어 두세요. 맞혀도 노트에 남겨서 다시 보게 해 드려요. "
                            "다 풀면 오답·정리 노트를 **파일로** 드릴게요.")
            for i, q in enumerate(qs, 1):
                with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                    st.markdown(ui.tag(cmap[q["concept"]]["name"], "gray") + (ui.tag("선수 개념 복습", "amber") if q.get("review") else "")
                                + (ui.tag("OX", "gray") if q.get("type") == "ox" else ""), unsafe_allow_html=True)
                    st.markdown(f"**Q{i}. {q['stem']}**")
                    pick = st.radio(f"Q{i}", q["options"], index=None, key=f"ex_ans_{q['id']}",
                                    horizontal=q.get("type") == "ox", label_visibility="collapsed")
                    flag = st.checkbox("긴가민가", key=f"ex_flag_{q['id']}", help="누르면 헷갈리는 점을 바로 적을 수 있어요. 맞혀도 노트에 남겨요")
                    note = ""
                    if flag:   # 12/15: 누르면 이 문제 칸 안에서 바로 적기
                        note = st.text_input("어디가 긴가민가해요?", key=f"ex_note_{q['id']}", label_visibility="collapsed",
                                             placeholder="어디가 헷갈리는지 적어 두세요 · 예: 보기 2번과 3번이 둘 다 맞는 것 같아요")
                answers[q["id"]] = None if pick is None else q["options"].index(pick)
                if pick is not None:
                    with st.chat_message("user", avatar=":material/person:"):
                        st.markdown(pick + ("&nbsp; " + ui.tag("긴가민가", "red") if flag else ""), unsafe_allow_html=True)
                confusions[q["id"]] = {"flag": flag, "note": (note or "").strip()}
            with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                st.markdown("다 풀었으면, 헷갈렸던 것이나 더 알고 싶은 걸 적어 주세요. 노트에 답을 달아 드릴게요. (선택)")
            memo = st.text_area("자유 메모", key="ex_memo", label_visibility="collapsed", height=90,
                                placeholder="예: 실질금리가 마이너스면 왜 예금이 손해인지 아직 헷갈려요")
            c1, c2, _ = st.columns([1.4, 1, 2])
            submit = c1.button(f"제출하고 노트 파일 받기 ({answered}/{len(qs)})", type="primary", use_container_width=True)
            back = c2.button("주차 다시 고르기", use_container_width=True)
        if back:
            go("pick")
        if submit:
            left = [i for i, q in enumerate(qs, 1) if answers[q["id"]] is None]
            if left:
                st.warning("아직 안 푼 문제가 있어요: " + ", ".join(f"Q{i}" for i in left)
                           + ". 모르면 가장 그럴듯한 것을 고르고 '긴가민가'를 눌러 주세요.")
                st.stop()
            graded = ex.grade(qs, answers)
            with st.spinner("틀린 이유와 헷갈린 지점을 묶어서 오답·정리 노트 파일을 만드는 중…"):
                res = ex.make_note(graded, confusions, memo)
                ss.ex_pdf = expdf.build(w["week"], w["concept_ids"], graded, res["note"], confusions, memo)
            ss.ex_graded, ss.ex_note, ss.ex_confusions, ss.ex_memo_saved = graded, res, confusions, memo
            ss.examiner_results = {**ss.examiner_results, **graded["accuracy"]}
            ss.examiner_weak = [x["concept_id"] for x in res["note"]["weaknesses"]]
            ss.examiner_notes = {**ss.examiner_notes, w["week"]: {"score": graded["score"], "total": graded["total"]}}
            state.add_setting_card("examiner", "📝 Examiner · 시험관", [
                {"label": "주차 시험관 프롬프트 — 이번 주 범위가 채워진 버전",
                 "text": ex.takehome_prompt(w["week"], [cmap[c]["name"] for c in w["concept_ids"]])}])
            go("note")

    # ------------------------------------------------------------------ 오답 및 정리 노트 (파일 + 열어 보기)
    else:
        w, g, res = ss.ex_week, ss.ex_graded, ss.ex_note
        note, rows = res["note"], {r["q"]["id"]: r for r in ss.ex_graded["rows"]}
        fname = f"{w['week']}주차_오답정리노트.pdf"
        if not ss.get("ex_pdf"):
            ss.ex_pdf = expdf.build(w["week"], w["concept_ids"], g, note, ss.ex_confusions, ss.ex_memo_saved)
        with st.container(key="exchat"):
            st.markdown(f'<div class="exc-top">{ui.role_badge("examiner", 36)}<div><b>시험관 AI</b><br>'
                        f'<span>{w["week"]}주차 시험 채점 완료</span></div><span class="live">{g["score"]} / {g["total"]}</span></div>',
                        unsafe_allow_html=True)
            with st.chat_message("assistant", avatar=":material/assignment_turned_in:"):
                st.markdown(f"채점했어요. **{note['headline']}** 틀린 문제와 ‘긴가민가’ 표시를 묶어 노트 파일로 정리했어요.")
                ui.dz_note("오답·정리 노트 PDF 디자인", "1차 완성: 진초록 머리띠·숫자 세 칸·구역 제목 (examiner/pdf.py)")
                st.markdown(f'<div class="exfile">{ui.icon("file-type-pdf", 34, C)}<div><div class="n">{fname}</div>'
                            f'<div class="m">PDF · {max(1, len(ss.ex_pdf) // 1024)}KB · 오답 노트 · 긴가민가했던 문제 · 개념 정리</div></div></div>',
                            unsafe_allow_html=True)
                f1, f2, _ = st.columns([1, 1, 2])
                opened = f1.toggle("열어 보기", key="ex_open", value=False)
                f2.download_button("내려받기", data=ss.ex_pdf, file_name=fname, mime="application/pdf", icon=":material/download:",
                                   use_container_width=True)
        if res["source"] == "ai":
            ui.ai_label()
        if not opened:
            st.caption("‘열어 보기’를 켜면 파일 내용을 여기서 바로 볼 수 있어요.")
            c1, c2, _ = st.columns([1, 1, 2])
            if c1.button("다른 주차 시험", type="primary", use_container_width=True):
                go("pick")
            if c2.button("다음: Roommate", use_container_width=True, icon=":material/arrow_forward:"):
                st.switch_page("views/roommate.py")
            ui.footer()
            st.stop()
        _doc = st.container(key="exdoc")
        _doc.__enter__()
        st.markdown(f"#### {w['week']}주차 오답·정리 노트")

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

        # ③ 긴가민가했던 문제
        st.markdown("##### ③ 긴가민가했던 문제")
        if not note["confusion_notes"]:
            st.caption("헷갈렸다고 표시한 문제나 메모가 없어요.")
        for c in note["confusion_notes"]:
            with st.container(border=True):
                if c["about"] == "memo":
                    st.markdown("**내 메모**")
                    st.markdown(f"> {ss.ex_memo_saved.strip()}")
                else:
                    r = rows.get(c["about"])
                    if not r:
                        continue
                    mark = "✅ 맞혔지만 긴가민가" if r["correct"] else "❌ 틀렸고 긴가민가"
                    st.markdown(f"**Q{r['no']}. {r['q']['stem']}** &nbsp; {ui.tag(mark, 'amber')}", unsafe_allow_html=True)
                    memo_q = ss.ex_confusions.get(c["about"], {}).get("note")
                    if memo_q:
                        st.markdown(f"> {memo_q}")
                st.markdown("".join(f'<div class="cf"><b>{lab}</b>{txt}</div>' for lab, txt in
                                    (("개념 설명", c.get("explain") or c.get("answer", "")), ("이런 상황이에요", c.get("example", "")),
                                     ("한 줄 정리", c.get("summary", ""))) if txt), unsafe_allow_html=True)

        # ④ 개념 정리 노트
        st.markdown("##### ④ 개념 정리 노트")
        if not note["summary_notes"]:
            st.caption("이번 주 개념을 잘 이해하고 있어요.")
        for s in note["summary_notes"]:
            with st.container(border=True):
                st.markdown(f"**{cmap[s['concept_id']]['name']}**")
                for p in s["points"]:
                    st.markdown(f"- {p}")

        _doc.__exit__(None, None, None)
        st.page_link("views/takehome.py", label="이 체험의 프롬프트가 가져가기에 담겼어요 → 내 AI로 옮기기", icon=ui.MATERIAL["takehome"])

        c1, c2, _ = st.columns([1, 1, 2])
        if c1.button("다른 주차 시험", type="primary", use_container_width=True):
            go("pick")
        if c2.button("다음: Roommate", use_container_width=True, icon=":material/arrow_forward:"):
            st.switch_page("views/roommate.py")
ui.scene_close("examiner")

ui.footer()
