"""⚡ 빠른 코스 (2~3분): 주제 고르기 → 다섯 역할을 선택지로 → 가져가기.
미리 만들어 둔 결과(data/quick_course.json)를 쓰므로 실시간 AI 호출이 없다.
단계마다 '실제 체험에서는 어떻게 하는지'를 연한 글씨로 보여 줘서, 시연 담당자가 설명을 이어 갈 수 있다."""
import streamlit as st

from core import art, data, feedback, state, ui
from librarian.render import domino_stage, esc
from quick import engine as q

ui.setup("빠른 코스", tools="none")
ss = st.session_state
ss.setdefault("qc_step", 0)
roles = {r["key"]: r for r in data.roles()["roles"]}
QC_STATE = ["qc_goal", "qc_lib", "qc_lib_anim", "qc_lib_just", "qc_tut", "qc_graded", "qc_interest", "qc_cards"]

st.markdown("""<style>
.qc-top { display:flex; align-items:center; gap:14px; flex-wrap:wrap; margin: 0 0 14px; }
.qc-badge { display:inline-flex; align-items:center; gap:5px; background:#FFFBEB; color:#B45309; font-weight:800;
  border-radius:999px; padding:5px 12px 5px 9px; font-size:.82rem; white-space: nowrap; }
.qc-top .clover-step { gap:5px; }
.qc-top .clover-step.now svg { stroke:#fff; }
.qc-topic { display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.2rem; margin:6px 0 2px; }
.qc-topic .ico { width:38px; height:38px; border-radius:11px; background:#E6EFE8; display:flex; align-items:center; justify-content:center; }
.qc-week .m svg, .qc-week .c svg { margin-right:3px; }
.qc-head { display:flex; gap:14px; align-items:center; margin: 4px 0 12px; }
.qc-head .t { font-size:1.45rem; font-weight:800; line-height:1.2; }
.qc-head .d { color:#6B7280; margin-top:2px; }
.qc-week { background:#fff; border:1px solid #E5E7EB; border-radius:16px; padding:14px 16px; height:100%; word-break:keep-all; }
.qc-week .w { font-size:.78rem; font-weight:800; color:#133E2D; }
.qc-week .t { font-weight:800; font-size:1.02rem; margin:4px 0 8px; }
.qc-week .m { font-size:.85rem; color:#374151; margin-bottom:6px; }
.qc-week .c { font-size:.85rem; color:#6B7280; }
.qc-sheet { background:#FFFBEB; border:1px solid #FDE68A; border-radius:16px; padding:16px 20px; word-break:keep-all; }
.qc-sheet .h { font-weight:800; margin-bottom:6px; }
.qc-sheet ol { margin:0; padding-left:1.2rem; } .qc-sheet li { line-height:1.7; }
.qc-ana { background:#fff; border:1px solid #E5E7EB; border-radius:18px; padding:20px 24px; word-break:keep-all; }
.qc-ana .eb { font-size:.78rem; font-weight:800; color:#0284C7; }
.qc-ana .scene { font-weight:800; font-size:1.05rem; margin:2px 0 10px; }
.qc-ana .body { line-height:1.65; }
.qc-ana table { width:100%; border-collapse:collapse; margin:14px 0; font-size:.92rem; }
.qc-ana td { padding:8px 10px; border-top:1px solid #F3F4F6; }
.qc-ana td.arrow { color:#9CA3AF; width:30px; text-align:center; }
.qc-ana td.c { font-weight:700; color:#0B2A1E; }
.qc-ana .lim { background:#F9FAFB; border-radius:12px; padding:10px 14px; font-size:.9rem; color:#374151; }
.qc-ana .one { margin-top:12px; font-weight:800; font-size:1.05rem; color:#0B2A1E; }
.qc-sum { background:#fff; border:1px solid #E5E7EB; border-radius:16px; padding:14px 16px; height:100%; word-break:keep-all; }
.qc-sum .k { font-size:.8rem; font-weight:800; color:#6B7280; }
.qc-sum .v { font-weight:700; margin-top:4px; line-height:1.5; }
</style>""", unsafe_allow_html=True)


def go(step: int) -> None:
    ss.qc_step = step
    st.rerun()


def clear_topic_state() -> None:
    for k in [k for k in list(ss.keys()) if k in QC_STATE or k.startswith("qc_ex_")]:
        del ss[k]


def next_person() -> None:   # 버튼 콜백: 전체 초기화 후 빠른 코스 첫 화면
    state.reset(None)
    ss.qc_step = 0
    ss._reset_msg = "처음부터 다시 시작해요. 다음 분, 주제를 골라 주세요!"


STEP_ICON = {"topic": "target", **ui.ROLE_ICON}
TOPIC_ICON = {"rates": "chart-line", "derivative": "math-function", "english": "messages", "japanese": "language"}


def topic_icon(t: dict, size: int = 20) -> str:
    return ui.icon(TOPIC_ICON.get(t["key"], "notebook"), size, ui.TOKENS["primary"])


def stepper(cur: int) -> None:
    chips = "".join(
        f'<span class="clover-step {"now" if i == cur else ("done" if i < cur else "")}">'
        f'{ui.icon(STEP_ICON[k], 14)} {nm}{" ✓" if i < cur else ""}</span>'
        for i, (k, _, nm) in enumerate(q.STEPS))
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute", key="qc_topbar"):
        st.markdown(f'<div class="qc-top"><span class="qc-badge">{ui.icon("bolt", 14)} 빠른 코스 · 2~3분</span>'
                    f'<div class="clover-steps" style="margin:0">{chips}</div></div>', unsafe_allow_html=True)
        ui.settings_button()


def head(key: str, what: str) -> None:
    r = roles[key]
    face = (art.character(key, 56, mark=False) if art.has_character(key)
            else ui.dz(ui.role_badge(key, 52), "역할 캐릭터", "캐릭터 그림이 생기면 자동으로 바뀜", inline=True))
    st.markdown(f'<div class="qc-head">{face}'
                f'<div><div class="t">{r["name"]} · {r["ko"]}</div><div class="d">{what}</div></div></div>',
                unsafe_allow_html=True)


def real(key: str) -> None:
    st.markdown(f'<div class="clover-faint" style="margin-top:14px">{ui.icon("info-circle", 13)} {q.REAL[key]}</div>',
                unsafe_allow_html=True)


def nav(ready: bool) -> None:
    c1, c2, _ = st.columns([0.8, 1.3, 3])
    if c1.button("← 이전", key=f"qc_prev_{ss.qc_step}", type="tertiary"):
        go(ss.qc_step - 1)
    if c2.button("다음 →" if ready else "건너뛰기 →", key=f"qc_next_{ss.qc_step}",
                 type="primary" if ready else "secondary", use_container_width=True):
        go(ss.qc_step + 1)


def choice_cards(key: str, labels: list[str]) -> int | None:
    """한 번 누르면 바로 고르는 카드형 보기"""
    with st.container(key=f"dmnopts_{key}"):
        for i, (col, lab) in enumerate(zip(st.columns(len(labels)), labels)):
            if col.button(lab, key=f"{key}_{i}", use_container_width=True):
                return i
    return None


# 체험 소개(hub)에서 주제를 고르고 왔으면 주제 고르기를 건너뛴다
if jump := ss.pop("_qc_jump", None):
    clear_topic_state()
    ss.qc_topic = jump
    ss.qc_step = 1

step = ss.qc_step
stepper(step)

# ------------------------------------------------------------------ 0. 주제
if step == 0 or not ss.get("qc_topic"):
    st.markdown("## 어떤 주제로 해 볼까요?")
    st.markdown('<div class="clover-muted">주제 하나만 고르면, AI 교수진 다섯 명이 그 주제로 미리 준비해 둔 결과를 '
                '고르기만 하면서 빠르게 체험해요.</div>', unsafe_allow_html=True)
    st.write("")
    ts = q.topics()
    for row in range(0, len(ts), 2):
        for col, t in zip(st.columns(2), ts[row:row + 2]):
            with col, st.container(border=True):
                st.markdown(ui.tag(t["subject"], "gray"), unsafe_allow_html=True)
                st.markdown(f'<div class="qc-topic"><span class="ico">{ui.dz(topic_icon(t), "주제 아이콘", "맞춤형 대학의 주제 아이콘과 같은 것", inline=True)}</span>{esc(t["title"])}</div>',
                            unsafe_allow_html=True)
                st.markdown(f'<div class="clover-muted">{esc(t["one_line"])}</div>', unsafe_allow_html=True)
                if st.button("이 주제로 시작", key=f"qc_pick_{t['key']}", icon=":material/arrow_forward:",
                             use_container_width=True):
                    clear_topic_state()
                    ss.qc_topic = t["key"]
                    go(1)
    st.markdown(f'<div class="clover-faint" style="margin-top:14px">{ui.icon("info-circle", 13)} 빠른 코스는 미리 만들어 둔 예시로 진행해요. '
                '맞춤형 대학의 \'직접 해보기\'에서는 AI가 내 답을 읽고 그 자리에서 만들어요.</div>', unsafe_allow_html=True)
    ui.footer()
    st.stop()

t = q.topic(ss.qc_topic)
tl, tr = st.columns([5, 1], vertical_alignment="center")
tl.markdown(f'<div class="clover-muted">주제 · <b style="color:#111827">{topic_icon(t, 16)} {esc(t["title"])}</b> '
            f'({esc(t["subject"])})</div>', unsafe_allow_html=True)
if tr.button("주제 바꾸기", type="tertiary", key="qc_change"):
    go(0)

# ------------------------------------------------------------------ 1. Advisor
if step == 1:
    head("advisor", "질문에 답하면, 나에게 맞춘 커리큘럼이 나와요")
    adv = t["advisor"]
    g = ss.get("qc_goal")
    if g is None:
        st.markdown(f'<div class="dmn-ask"><span class="eb">지도교수의 질문</span>{esc(adv["question"])}</div>',
                    unsafe_allow_html=True)
        i = choice_cards("qc_goalpick", [x["label"] for x in adv["goals"]])
        if i is not None:
            ss.qc_goal = i
            st.rerun()
    else:
        goal = adv["goals"][g]
        c1, c2 = st.columns([5, 1], vertical_alignment="center")
        c1.markdown(f'<div class="made" style="margin:0"><span class="ours">✓ 내 답: {esc(goal["label"])}</span>'
                    f'<span class="tool">💡 {esc(goal["focus"])}</span></div>', unsafe_allow_html=True)
        if c2.button("다시 고르기", type="tertiary", key="qc_regoal"):
            del ss["qc_goal"]
            st.rerun()
        st.markdown("#### 나만의 4주 커리큘럼 " + ui.tag("빠른 코스용 예시", "gray"), unsafe_allow_html=True)
        for i, (col, w) in enumerate(zip(st.columns(4), adv["weeks"])):
            col.markdown(f'<div class="qc-week"><div class="w">{i + 1}주차</div><div class="t">{esc(w["title"])}</div>'
                         f'<div class="m">{ui.icon("file-text", 14)}{esc(w["material"])}</div>'
                         f'<div class="c">{ui.icon("target", 14)}{esc(w["check"])}</div></div>',
                         unsafe_allow_html=True)
    real("advisor")
    nav(g is not None)

# ------------------------------------------------------------------ 2. Librarian
elif step == 2:
    head("librarian", "자료를 듣고·따라가고·보는 학습물로 바꿔 줘요. 오늘은 도미노 맵!")
    ch = q.chain(t)
    k, n = t["librarian"]["guess_at"], len(ch["steps"])
    pick = ss.get("qc_lib")
    if pick is None:
        just = None if ss.get("qc_lib_anim") else list(range(k))
        ss.qc_lib_anim = True
        st.markdown(domino_stage(ch, k, {}, just, given=k), unsafe_allow_html=True)
        st.markdown(f'<div class="dmn-ask"><span class="eb">{k + 1}번 도미노 예측</span>'
                    f'“{esc(ch["steps"][k - 1]["text"])}” 다음에 쓰러질 도미노는?</div>', unsafe_allow_html=True)
        opts = q.guess_options(t)
        i = choice_cards("qc_libpick", [f"**{'ABCD'[j]}** · {o['text']}" for j, o in enumerate(opts)])
        if i is not None:
            ss.qc_lib = {"ok": opts[i]["correct"], "text": opts[i]["text"]}
            ss.qc_lib_just = True
            st.rerun()
    else:
        just = list(range(k, n)) if ss.pop("qc_lib_just", False) else None
        st.markdown(domino_stage(ch, n, {k: pick["ok"]}, just, given=k), unsafe_allow_html=True)
        s = ch["steps"][k]
        box = (f'<div class="dmn-fb {"right" if pick["ok"] else "wrong"}"><div class="h">'
               f'{"✅ 맞혔어요!" if pick["ok"] else "🤔 아쉬워요"}<span>{k + 1}번 도미노</span></div>')
        if not pick["ok"]:
            box += f'<div class="mine">내 예측: <s>{esc(pick["text"])}</s></div>'
        box += f'<div class="ans">{esc(s["text"])}</div><div class="why"><b>왜?</b>{esc(s["why"])}</div></div>'
        st.markdown(box, unsafe_allow_html=True)
    real("librarian")
    nav(pick is not None)

# ------------------------------------------------------------------ 3. Tutor
elif step == 3:
    head("tutor", "답을 바로 주는 대신 질문으로, 내가 어디서 헷갈리는지 찾아 줘요")
    rounds = t["tutor"]["rounds"]
    tut = ss.setdefault("qc_tut", {r: [] for r in range(len(rounds))})

    def finished(r: int) -> bool:
        p, opts = tut[r], q.tutor_options(t, r)
        return bool(p) and (opts[p[-1]]["ok"] or len(p) >= 2)

    cur = next((r for r in range(len(rounds)) if not finished(r)), None)
    last = len(rounds) - 1 if cur is None else cur
    for r in range(last + 1):
        opts = q.tutor_options(t, r)
        with st.chat_message("assistant", avatar=":material/forum:"):
            st.markdown(f'<span class="clover-tag">{r + 1}단계 · {esc(rounds[r].get("level", ""))}</span>',
                        unsafe_allow_html=True)
            st.markdown(rounds[r]["question"])
        for nth, p in enumerate(tut[r]):
            with st.chat_message("user", avatar=":material/person:"):
                st.markdown(opts[p]["text"])
            with st.chat_message("assistant", avatar=":material/forum:"):
                st.markdown(opts[p]["reply"])
                if opts[p]["ok"] and r < len(rounds) - 1:
                    st.markdown("**좋아요, 조금 더 어려운 상황으로 가 볼게요.**")
                if not opts[p]["ok"] and nth == 1:
                    right = next(o for o in opts if o["ok"])
                    st.markdown(f"**정답은 “{right['text']}”예요.**")
        if r == cur:
            remain = [j for j in range(len(opts)) if j not in tut[r]]
            if tut[r]:
                st.caption("다시 골라 볼까요?")
            i = choice_cards(f"qc_tut{r}_{len(tut[r])}", [opts[j]["text"] for j in remain])
            if i is not None:
                tut[r].append(remain[i])
                st.rerun()
    if cur is None:
        rows = "".join(
            f'<div style="margin:4px 0"><b>{esc(rounds[r]["concept"])}</b> — '
            f'{q.STATUS_LABEL[q.tutor_status(tut[r], q.tutor_options(t, r))]}</div>' for r in range(len(rounds)))
        st.markdown(f'<div class="qc-sheet"><div class="h">튜터의 이해도 진단</div>{rows}</div>', unsafe_allow_html=True)
    real("tutor")
    nav(cur is None)

# ------------------------------------------------------------------ 4. Examiner
elif step == 4:
    head("examiner", "시험을 보면, 틀린 것과 핵심을 정리지로 만들어 줘요")
    qs = t["examiner"]["questions"]
    graded = ss.get("qc_graded")
    if not graded:
        for i, qq in enumerate(qs):
            st.radio(f"**{i + 1}. {qq['q']}**", qq["options"], index=None, key=f"qc_ex_{i}")
        answered = sum(ss.get(f"qc_ex_{i}") is not None for i in range(len(qs)))
        if st.button(f"채점하기 ({answered}/{len(qs)})", type="primary", disabled=answered == 0, key="qc_grade"):
            ans = {i: (qs[i]["options"].index(ss[f"qc_ex_{i}"]) if ss.get(f"qc_ex_{i}") is not None else None)
                   for i in range(len(qs))}
            ss.qc_graded = q.grade(t, ans)
            st.rerun()
    else:
        st.markdown(f"#### {graded['total']}문제 중 {graded['score']}개 맞혔어요")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**✏️ 오답 노트**")
            wrong = [r for r in graded["rows"] if not r["ok"]]
            if not wrong:
                st.success("모두 맞혔어요! 오답 노트가 비었어요.")
            for r in wrong:
                mine = r["options"][r["chosen"]] if r["chosen"] is not None else "고르지 않음"
                st.markdown(f'<div class="dmn-fb wrong" style="margin:0 0 8px"><div class="h">{r["no"]}번<span>{esc(r["q"])}</span></div>'
                            f'<div class="mine">내 답: <s>{esc(mine)}</s></div><div class="ans">{esc(r["options"][r["answer"]])}</div>'
                            f'<div class="why"><b>왜?</b>{esc(r["why"])}</div></div>', unsafe_allow_html=True)
        with c2:
            items = "".join(f"<li>{esc(p)}</li>" for p in t["examiner"]["summary"])
            st.markdown(f'<div class="qc-sheet"><div class="h">🗒️ 정리지 · {esc(t["title"])}</div><ol>{items}</ol></div>',
                        unsafe_allow_html=True)
    real("examiner")
    nav(graded is not None)

# ------------------------------------------------------------------ 5. Roommate
elif step == 5:
    head("roommate", "어려운 개념을 내 관심사 속 장면으로 바꿔 설명해 줘요")
    st.markdown(f'<div class="dmn-ask"><span class="eb">오늘의 개념</span>{esc(t["concept"])}, 무엇으로 설명해 볼까요?</div>',
                unsafe_allow_html=True)
    icons = dict(q.interests())
    pick = st.pills("관심사", list(icons), format_func=lambda x: f"{icons[x]} {x}", key="qc_interest",
                    label_visibility="collapsed")
    if pick:
        a = q.analogy(t, pick)
        rows = "".join(f'<tr><td>{esc(x)}</td><td class="arrow">↔</td><td class="c">{esc(y)}</td></tr>'
                       for x, y in a["mapping"])
        lims = " ".join(esc(x) for x in a["limits"])
        st.markdown(f'<div class="qc-ana"><div class="eb">{icons[pick]} {esc(pick)}로 보는 장면</div>'
                    f'<div class="scene">{esc(a["scene"])}</div><div class="body">{esc(a["analogy"])}</div>'
                    f'<table>{rows}</table><div class="lim">⚠️ <b>비유가 안 맞는 곳</b> · {lims}</div>'
                    f'<div class="one">“{esc(a["one_liner"])}”</div></div>', unsafe_allow_html=True)
    real("roommate")
    nav(bool(pick))

# ------------------------------------------------------------------ 6. 가져가기
else:
    st.markdown("## 🎉 AI 교수진 다섯 명을 모두 만나 봤어요")
    adv, tut, graded = t["advisor"], ss.get("qc_tut", {}), ss.get("qc_graded")
    lib, interest = ss.get("qc_lib"), ss.get("qc_interest")
    tut_txt = " · ".join(q.STATUS_LABEL[q.tutor_status(tut.get(r, []), q.tutor_options(t, r))].split(" ", 1)[1]
                         for r in range(len(t["tutor"]["rounds"]))) if tut else "건너뜀"
    summary = [
        ("🧭 커리큘럼", f"{adv['goals'][ss['qc_goal']]['label']} → 4주" if ss.get("qc_goal") is not None else "건너뜀"),
        ("📚 도미노 예측", ("맞혔어요" if lib["ok"] else "빗나갔어요") if lib else "건너뜀"),
        ("💬 튜터 진단", tut_txt),
        ("📝 시험", f"{graded['total']}문제 중 {graded['score']}개" if graded else "건너뜀"),
        ("🛋️ 비유", f"“{q.analogy(t, interest)['one_liner']}”" if interest else "건너뜀"),
    ]
    for col, (k, v) in zip(st.columns(5), summary):
        col.markdown(f'<div class="qc-sum"><div class="k">{k}</div><div class="v">{esc(v)}</div></div>',
                     unsafe_allow_html=True)

    cards = q.takehome_cards(t, interest)
    if not ss.get("qc_cards"):
        for role, title, items in cards:
            state.add_setting_card(role, title, items)
        ss.qc_cards = True
    st.markdown("#### 내 AI에서 똑같이 쓰기")
    st.markdown(f'<div class="clover-muted">\'{esc(t["title"])}\'이(가) 채워진 프롬프트예요. 복사해서 ChatGPT·Gemini·Claude나 '
                'Gemini Notebook에 붙여 넣으면 같은 방식으로 이어서 쓸 수 있어요.</div>', unsafe_allow_html=True)
    for tab, (_, title, items) in zip(st.tabs([title for _, title, _ in cards]), cards):
        with tab:
            for it in items:
                st.markdown(f"**{it['label']}**")
                if it.get("where"):
                    st.caption(f"📍 {it['where']}")
                st.code(it["text"], language=None, wrap_lines=True)

    c1, c2, c3 = st.columns(3)
    if c1.button("🏫 직접 해보기 (AI가 내 답으로)", use_container_width=True, type="primary", key="qc_go_full"):
        st.switch_page("views/hub.py")
    if c2.button("📦 가져가기에서 골라 받기", use_container_width=True, key="qc_go_take"):
        st.switch_page("views/takehome.py")
    c3.button("🔁 다음 사람 · 처음부터", use_container_width=True, on_click=next_person, key="qc_next_person")
    st.write("")
    feedback.form("빠른 코스")
    c1, _ = st.columns([1, 4])
    if c1.button("← 이전", type="tertiary", key="qc_prev_6"):
        go(5)

ui.footer()
