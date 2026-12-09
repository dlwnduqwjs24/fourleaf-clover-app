"""Librarian · 자료 큐레이터: 주제 묶음(= Gemini Notebook 노트북 하나) → 팟캐스트 · 도미노 맵 · 인포그래픽

학습물은 팀이 static/librarian/<묶음>/ 폴더에 올린다(README.md 참고). 없는 학습물은 '준비 중' 카드로 보인다.
"""
import html

import streamlit as st

from core import data, state, ui
from librarian import engine as lb
from librarian.player import podcast_player

ui.setup("Librarian", role="librarian")
ss = st.session_state
ss.setdefault("lib_log", {})     # {묶음: {"podcast": answers, "podcast_started": bool, "domino": {...}, "infographic": bool}}
ss.setdefault("lib_dom", {})     # {"묶음|사슬": {"pos": 다음에 맞힐 번호, "results": {번호: True/False/None}, "last": 번호}}
cmap = data.concept_by_id()


@st.cache_data(show_spinner=False)
def _bundles(sig: tuple) -> list[dict]:
    return lb.load_bundles()


def names(cids) -> str:
    return ", ".join(cmap[c]["name"] for c in cids if c in cmap)


def soon(icon: str, title: str, how: str, preview_title: str = "", preview: list[str] | None = None) -> None:
    items = "".join(f"<li>{html.escape(p)}</li>" for p in (preview or []))
    st.markdown(
        f'<div class="clover-soon"><div style="font-weight:800;font-size:1.1rem">{icon} {title} &nbsp;'
        f'{ui.tag("준비 중", "gray")}</div><div class="clover-muted" style="margin-top:6px">{how}</div>'
        + (f'<div style="margin-top:12px;font-weight:700;font-size:.92rem">{preview_title}</div>'
           f'<ul style="margin:.3rem 0 0;font-size:.92rem">{items}</ul>' if items else "")
        + "</div>",
        unsafe_allow_html=True,
    )


def to_roles(cid: str, key: str) -> None:
    """헷갈린 개념을 Tutor·Roommate로 넘기는 버튼 한 줄"""
    st.caption(f"'{cmap[cid]['name']}'이(가) 헷갈렸다면 이어서 해 보세요")
    c1, c2, _ = st.columns([1, 1, 2])
    if c1.button("💬 Tutor와 문답하기", key=f"to_tutor_{key}", use_container_width=True):
        ss.tutor_prefill = cid
        st.switch_page("views/tutor.py")
    if c2.button("🛋️ Roommate에게 비유 부탁", key=f"to_rm_{key}", use_container_width=True):
        ss.roommate_prefill = cid
        st.switch_page("views/roommate.py")


bundles = _bundles(lb.signature())
weak = state.weak_concepts()

ui.why_box("librarian")

# ------------------------------------------------------------------ 주제 묶음 고르기
st.markdown("#### 📚 주제 묶음 고르기")
st.caption("묶음 하나 = Gemini Notebook(구 NotebookLM)의 노트북 하나예요. "
           "같은 자료(소스)로 만든 팟캐스트·도미노 맵·인포그래픽이 한곳에 모여 있어요.")

if not bundles:
    soon("📚", "주제 묶음", "팀이 static/librarian/ 폴더에 첫 묶음을 올리면 여기에 나타나요.")
    ui.footer()
    st.stop()

ready_ids = [b["id"] for b in bundles if lb.is_ready(b)]
if ss.get("lib_bundle") not in {b["id"] for b in bundles}:
    ss.lib_bundle = ready_ids[0] if ready_ids else bundles[0]["id"]

cols = st.columns(min(3, len(bundles)))
for i, b in enumerate(bundles):
    with cols[i % len(cols)], st.container(border=True):
        have = lb.available(b)
        sel = b["id"] == ss.lib_bundle
        st.markdown(f"##### {b['title']}" + ("  " + ui.tag("보는 중") if sel else ""), unsafe_allow_html=True)
        st.caption(b["subtitle"])
        st.markdown("".join(ui.tag(f"{ic} {nm}", "" if k in have else "gray") for k, ic, nm, _ in lb.MATERIALS)
                    + (ui.tag("🔁 헷갈린 개념 포함", "amber") if set(b["concepts"]) & set(weak) else ""),
                    unsafe_allow_html=True)
        if lb.is_ready(b):
            if st.button("✓ 보는 중" if sel else "열기", key=f"lib_open_{b['id']}", type="secondary" if sel else "primary",
                         use_container_width=True, disabled=sel):
                ss.lib_bundle = b["id"]
                st.rerun()
        else:
            st.button("준비 중", key=f"lib_soon_{b['id']}", disabled=True, use_container_width=True)

b = next(x for x in bundles if x["id"] == ss.lib_bundle)
bid = b["id"]
log = ss.lib_log.setdefault(bid, {})

# ------------------------------------------------------------------ 선택한 묶음
st.markdown(f"### {b['title']}")
if b["subtitle"]:
    st.markdown(f'<div class="clover-why">{b["subtitle"]}</div>', unsafe_allow_html=True)

hits = [c for c in weak if c in b["concepts"]]
if hits:
    st.info(f"🔁 Examiner·Tutor에서 헷갈렸던 **{names(hits)}** 이(가) 이 묶음에 들어 있어요. "
            "해당 질문과 도미노에 🔁 표시를 해 두었어요.")
if ss.get("curriculum") and b["resource_ids"]:
    wk = [w["week"] for w in ss.curriculum["weeks"] if set(w.get("resource_ids", [])) & set(b["resource_ids"])]
    if wk:
        st.success(f"🧭 Advisor가 짠 내 커리큘럼 **{', '.join(map(str, wk))}주차**에 이 묶음의 학습물이 들어 있어요.")

c1, c2 = st.columns([3, 1])
with c1.expander(f"📎 이 묶음의 자료(소스) {len(b['sources'])}개"):
    if b["sources"]:
        for s in b["sources"]:
            kind = ui.tag(s.get("kind", "자료"), "gray")
            title = f"[{s['title']}]({s['url']})" if s.get("url") else s["title"]
            st.markdown(f"{kind} {title}", unsafe_allow_html=True)
        st.caption("이 자료들을 Gemini Notebook 노트북 하나에 넣고, 거기서 아래 학습물을 만들었어요.")
    else:
        st.caption("팀이 고른 책 PDF·영상 같은 소스가 여기에 표시돼요. (아직 등록 전)")
if b["notebook_url"]:
    c2.link_button("원본 노트북 열기 ↗", b["notebook_url"], use_container_width=True)

if b["errors"]:
    with st.expander("🛠️ 팀 확인 필요: 파일 형식 문제"):
        for e in b["errors"]:
            st.markdown(f"- {e}")

have = lb.available(b)
mats = [m for m in lb.MATERIALS] + ([("video", "🎬", "영상", "")] if b.get("video") else [])
label = {k: f"{ic} {nm}" + ("" if k in have else " · 준비 중") for k, ic, nm, _ in mats}
mat_key = f"lib_mat_{bid}"
if ss.get(mat_key) not in label:
    ss[mat_key] = have[0] if have else "podcast"
picked = st.segmented_control("학습물", list(label), format_func=label.get, key=mat_key,
                              label_visibility="collapsed")
if picked:
    ss[f"{mat_key}_last"] = picked
mat = picked or ss.get(f"{mat_key}_last") or (have[0] if have else "podcast")

# ------------------------------------------------------------------ 🎧 팟캐스트
if mat == "podcast":
    p, cues = b["podcast"], b["cues"]
    if not p:
        soon("🎧", "팟캐스트",
             "팀이 Gemini Notebook의 오디오 개요(AI 진행자 두 명의 대화)로 만들어 올릴 예정이에요. "
             "듣다가 청취자 질문이 나오면 재생이 잠깐 멈추고, 진행자가 뭐라고 답할지 먼저 맞혀 본 뒤 이어 들어요.",
             "이런 청취자 질문이 들어갈 예정이에요", [q["listener"] for q in cues["planned"]])
    else:
        ui.why("Gemini Notebook의 '대화형 모드'(진행자에게 말로 질문하기)는 지금 영어로만 돼요. "
               "그래서 한국어 팟캐스트에 청취자 질문 지점을 미리 심어 두고, 그 순간 답을 먼저 예측해 보게 했어요.")
        popups = st.toggle("🙋 듣다가 질문 팝업 받기", value=True, key=f"lib_pop_{bid}")
        res = podcast_player(key=f"lib_player_{bid}", src=p["url"], title=b["podcast_meta"].get("title") or b["title"],
                             subtitle=b["podcast_meta"].get("made_with", ""), cues=cues["questions"],
                             popups=popups, answers=log.get("podcast"))
        if res["answers"]:
            log["podcast"] = res["answers"]
        if res["started"]:
            log["podcast_started"] = True
        if cues["missing_time"]:
            st.caption(f"🛠️ 팝업 시각(at)이 비어 있는 질문 {cues['missing_time']}개는 아직 뜨지 않아요 "
                       f"→ static/librarian/{bid}/podcast_cues.json")
        if p["mb"] > 40:
            st.caption(f"🛠️ 음원이 {p['mb']}MB예요. 시연 전에 mp3로 줄이면 더 빨리 열려요.")

        summ = lb.podcast_summary(log.get("podcast"), cues["questions"])
        if log.get("podcast"):
            st.markdown(f"**🙋 청취자 질문 {summ['total']}개** — 맞힘 {len(summ['right'])} · "
                        f"아쉬움 {len(summ['wrong'])} · 건너뜀 {len(summ['skipped'])}")
            for q in summ["wrong"]:
                with st.container(border=True):
                    st.markdown(f"🤔 “{q['listener']}”" + (" " + ui.tag("🔁", "amber") if q["concept"] in weak else ""),
                                unsafe_allow_html=True)
                    st.markdown(f"**정답:** {q['options'][q['answer']]}")
                    if q["concept"] in cmap:
                        to_roles(q["concept"], f"pod_{bid}_{q['id']}")

# ------------------------------------------------------------------ 🧩 도미노 맵
elif mat == "domino":
    d = b["domino"]
    if not d:
        soon("🧩", "도미노 맵",
             "AI가 소스를 읽고 원인→결과 사슬의 초안을 만들면, 팀이 근거를 확인해 올릴 예정이에요. "
             "도미노가 하나씩 쓰러질 때마다 다음에 쓰러질 도미노를 맞혀 봐요.")
    else:
        ui.why("Gemini Notebook의 마인드맵은 주제를 가지처럼 나눠 보여 줘요. 도미노 맵은 원인에서 결과로 이어지는 "
               "순서를 따라가며, 다음에 무슨 일이 일어날지 직접 예측하게 해요.")
        if d["draft"]:
            st.markdown(ui.tag("🧪 AI 초안 · 팀 검토 전", "amber")
                        + '<span class="clover-muted">근거(자료 위치)가 채워지면 도미노마다 출처가 함께 보여요.</span>',
                        unsafe_allow_html=True)
        chains = d["chains"]
        clabel = {c["name"]: ("🔁 " if {s["concept"] for s in c["steps"]} & set(weak) else "") + c["name"]
                  for c in chains}
        ck = f"lib_chain_{bid}"
        if ss.get(ck) not in clabel:
            ss[ck] = chains[0]["name"]
        cname = st.pills("사슬 고르기", list(clabel), format_func=clabel.get, key=ck) or chains[0]["name"]
        chain = next(c for c in chains if c["name"] == cname)
        steps, n = chain["steps"], len(chain["steps"])
        dk = f"{bid}|{cname}"
        dom = ss.lib_dom.setdefault(dk, {"pos": 1, "results": {}, "last": None})
        pos, results = dom["pos"], dom["results"]

        # 사슬 그림
        cards = []
        for i, s in enumerate(steps):
            if i == 0:
                cls, body = "start", f"📰 {html.escape(s['text'])}"
            elif i < pos:
                cls = {True: "right", False: "wrong", None: "seen"}[results.get(i)]
                mark = {True: " ✅", False: " ❌", None: ""}[results.get(i)]
                body = html.escape(s["text"]) + mark
            elif i == pos:
                cls, body = "next", "?"
            else:
                cls, body = "hidden", "?"
            cards.append(f'<div class="clover-dom {cls}"><div class="no">{i + 1}</div>{body}</div>')
        st.markdown('<div class="clover-chain">' + '<span class="clover-arrow">→</span>'.join(cards) + "</div>",
                    unsafe_allow_html=True)

        # 방금 맞힌(또는 본) 도미노의 해설
        last = dom.get("last")
        if last is not None:
            s = steps[last]
            ok = results.get(last)
            head = {True: "✅ 맞혔어요!", False: "🤔 아쉬워요.", None: "👀 정답을 바로 봤어요."}[ok]
            with st.container(border=True):
                st.markdown(f"**{head}** {last + 1}번 도미노: **{s['text']}**")
                st.markdown(f"**왜 이어지나:** {s['why']}")
                meta = ui.tag(cmap[s["concept"]]["name"], "gray") if s["concept"] in cmap else ""
                if s["where"]:
                    meta += f'<span class="clover-muted">📎 근거: {html.escape(s["where"])}</span>'
                if meta:
                    st.markdown(meta, unsafe_allow_html=True)

        if pos < n:
            prev = steps[pos - 1]["text"]
            st.markdown(f"#### '{prev}' 다음에 쓰러질 도미노는?")
            opts = lb.options_for(chain, pos)
            qk = f"lib_q_{bid}_{cname}_{pos}"
            if len(opts) > 1:
                choice = st.radio("보기", [o["text"] for o in opts], index=None, key=qk, label_visibility="collapsed")
            else:
                choice = None
            c1, c2, c3 = st.columns([1, 1, 1.4])
            if len(opts) > 1 and c1.button("이걸로!", type="primary", disabled=choice is None,
                                           key=f"go_{qk}", use_container_width=True):
                results[pos] = next(o["correct"] for o in opts if o["text"] == choice)
                dom.update(pos=pos + 1, last=pos)
                st.rerun()
            if c2.button("정답 바로 보기" if len(opts) > 1 else "다음 도미노 보기", key=f"see_{qk}",
                         use_container_width=True):
                results[pos] = None
                dom.update(pos=pos + 1, last=pos)
                st.rerun()
            if c3.button("⏩ 사슬 전체 한 번에 보기", key=f"all_{qk}", use_container_width=True):
                for i in range(pos, n):
                    results.setdefault(i, None)
                dom.update(pos=n, last=None)
                st.rerun()
        else:
            summ = lb.domino_summary(chain, results)
            log.setdefault("domino", {})[cname] = {"right": summ["right"], "guessed": summ["guessed"],
                                                    "total": summ["total"]}
            with st.container(border=True):
                if summ["guessed"]:
                    st.markdown(f"#### 🎯 {summ['guessed']}번 예측해서 {summ['right']}번 맞혔어요")
                else:
                    st.markdown("#### 🧩 사슬을 끝까지 봤어요")
                st.markdown(f"**결국:** {steps[0]['text']} → … → **{steps[-1]['text']}**")
                if summ["wrong_steps"]:
                    st.markdown("**틀린 고리** — 여기서 생각이 다른 길로 갔어요")
                    for s in summ["wrong_steps"]:
                        st.markdown(f"- {s['text']} — {s['why']}")
                    cid = next((s["concept"] for s in summ["wrong_steps"] if s["concept"] in cmap), None)
                    if cid:
                        to_roles(cid, f"dom_{bid}_{cname}")
            c1, c2 = st.columns([1, 3])
            if c1.button("🔁 이 사슬 다시", key=f"re_{dk}", use_container_width=True):
                ss.lib_dom[dk] = {"pos": 1, "results": {}, "last": None}
                for k in [k for k in ss.keys() if k.startswith(f"lib_q_{bid}_{cname}_")]:
                    del ss[k]
                st.rerun()
            others = [c["name"] for c in chains if c["name"] != cname]
            if others:
                c2.caption("다른 사슬도 골라 보세요: " + " · ".join(others))

# ------------------------------------------------------------------ 🖼️ 인포그래픽
elif mat == "infographic":
    g = b["infographic"]
    look = b["infographic_meta"].get("look_for") or []
    if not g:
        soon("🖼️", "인포그래픽",
             "팀이 Gemini Notebook 스튜디오의 인포그래픽으로 한 장 요약을 만들어 올릴 예정이에요. "
             "팟캐스트로 듣고 도미노로 따라간 흐름을 한 장으로 다시 보며 정리해요.",
             "보면서 찾아볼 것", look)
    else:
        log["infographic"] = True
        ui.why("들은 것과 따라간 것을 한 장으로 다시 보면, 어디가 연결되고 어디가 예외인지 한눈에 보여요.")
        c1, c2 = st.columns([3, 1.3])
        with c1:
            st.image(g["path"], width="stretch")
        with c2:
            if look:
                st.markdown("**👀 보면서 찾아보기**")
                for i, item in enumerate(look):
                    st.checkbox(item, key=f"lib_look_{bid}_{i}", width="stretch", wrap=True)
            with open(g["path"], "rb") as f:
                st.download_button("이미지 저장", f.read(), file_name=f"{b['title']}.{g['file'].rsplit('.', 1)[-1]}",
                                   use_container_width=True)
            if g.get("made_with"):
                st.caption(f"🛠️ {g['made_with']}")

# ------------------------------------------------------------------ 🎬 영상 (선택)
elif mat == "video":
    v = b["video"]
    st.video(v["path"] or v["url"])
    log["video"] = True

# ------------------------------------------------------------------ 체험 기록 → 가져가기
experienced = bool(log.get("podcast") or log.get("podcast_started") or log.get("infographic") or log.get("video")
                   or any(r for k, r in ss.lib_dom.items() if k.startswith(bid + "|") and r["results"]))
if experienced:
    ss.librarian_done = True
    misses = [q["concept"] for q in lb.podcast_summary(log.get("podcast"), b["cues"]["questions"])["wrong"]]
    for k, r in ss.lib_dom.items():
        if k.startswith(bid + "|"):
            ch = next((c for c in (b["domino"] or {}).get("chains", []) if c["name"] == k.split("|", 1)[1]), None)
            if ch:
                misses += [ch["steps"][i]["concept"] for i, v in r["results"].items() if v is False]
    focus = [c for c in dict.fromkeys(misses + weak) if c in cmap]
    tm = data.tutor_maps()["concepts"]
    questions = [tm[c]["suggested_questions"][0] for c in focus][:3]
    questions += [q["listener"] for q in b["cues"]["planned"]
                  if q["concept"] not in focus[:3]][:3 - len(questions)]   # 같은 개념 질문은 한 번만
    sources = [s["title"] + (f" {s['url']}" if s.get("url") else "") for s in b["sources"]]
    if ss.get("curriculum"):
        rmap = data.all_resources_by_id()
        rids = dict.fromkeys(r for w in ss.curriculum["weeks"] for r in w.get("resource_ids", []))
        sources += [f"{rmap[r]['title']} ({rmap[r]['org']}) {rmap[r]['url']}" for r in rids
                    if r in rmap and rmap[r].get("url")]
    start = (b["domino"]["chains"][0]["steps"][0]["text"] if b["domino"] else None)
    state.add_setting_card("librarian", "📚 Librarian · 자료 큐레이터",
                           lb.takehome_items(topic=b["title"], start_event=start, questions=questions or None,
                                             sources=sources or None))
    st.page_link("views/takehome.py", label="📦 이 묶음으로 만든 Gemini Notebook 따라 하기가 가져가기에 담겼어요 →")

ui.footer()
