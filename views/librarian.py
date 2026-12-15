"""Librarian · 자료 큐레이터: ① 주제 고르기 → ② 소스와 만들 수 있는 학습자료 보기 → ③ 학습자료(팟캐스트 · 마인드맵 · 인포그래픽)
주제 하나 = Gemini Notebook 노트북 하나. 생성은 비용·대기 시간 때문에 팀이 미리 해 두고, 체험에서는 결과를 보여 준다(12/15).

학습물은 팀이 static/librarian/<묶음>/ 폴더에 올린다(README.md 참고). 없는 학습물은 '준비 중' 카드로 보인다.
"""
import html

import streamlit as st

from core import data, state, ui
from librarian import engine as lb
from librarian.player import podcast_player, stage_preview
from librarian.render import esc

ss = st.session_state
# 진행 표시줄·초기화 목록의 ✓가 한 박자 늦지 않게, 화면을 그리기 전에 체험 여부를 먼저 계산
if any(v for v in ss.get("lib_log", {}).values()) or any(r.get("results") for r in ss.get("lib_dom", {}).values()):
    ss.librarian_done = True
ui.setup("Librarian", role="librarian")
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
        f'<div class="clover-soon"><div style="font-weight:800;font-size:1.1rem">{title} &nbsp;'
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


def made(tool: str, ours: str, draft: str | None = None) -> None:
    """원래 도구(Gemini Notebook)의 기능과 네잎클로버가 더한 체험을 구분해서 보여 준다."""
    st.markdown('<div class="made">' + f'<span class="tool">🛠️ {esc(tool)}</span>'
                + f'<span class="ours">🍀 네잎클로버가 더한 것: {esc(ours)}</span>'
                + (f'<span class="draft">🧪 {esc(draft)}</span>' if draft else "") + "</div>",
                unsafe_allow_html=True)


bundles = _bundles(lb.signature())
weak = state.weak_concepts()

# 12/15: 소개 그림(긴 자료는 넣기만 하고…)은 소개 페이지에만 — 체험 화면은 바로 팟캐스트부터
if st.session_state.get("topic_key", "rates") != "rates":
    st.info("라이브러리언 학습물은 지금 ‘경제학: 금리와 주식’ 주제만 준비돼 있어요. 다른 주제도 같은 방법(공식 자료 → NotebookLM)으로 "
            "만들 수 있어요. 여기서는 금리 학습물로 이 활용법을 체험해 보세요.", icon=":material/info:")

# ------------------------------------------------------------------ 단계: ① 주제 → ② 소스 → ③ 학습자료 (12/15)
if not bundles:
    soon("📚", "학습물", "팀이 static/librarian/ 폴더에 첫 묶음을 올리면 여기에 나타나요.")
    ui.footer()
    st.stop()

C = ui.ROLE_COLORS["librarian"]
T = ui.TOKENS
LIB_CSS = f"""
<style>
.lb-steps {{ display:flex; gap:8px; align-items:center; margin:0 0 14px; font-size:.82rem; color:{T['muted']}; flex-wrap:wrap; }}
.lb-steps span {{ display:inline-flex; align-items:center; gap:6px; }}
.lb-steps i {{ font-style:normal; width:20px; height:20px; border-radius:50%; background:#E9E6F3; color:#6B6680; font-size:.72rem;
  font-weight:800; display:inline-flex; align-items:center; justify-content:center; }}
.lb-steps .on {{ color:{T['text']}; font-weight:800; }} .lb-steps .on i {{ background:{C}; color:#fff; }}
.lb-steps .done i {{ background:{C}22; color:{C}; }}
.lb-steps b {{ color:#C9C4D8; font-weight:400; }}
.lb-h {{ font-family:'Clover Display',Pretendard,sans-serif; font-size:1.45rem; font-weight:800; color:{T['text']}; margin:0 0 4px; word-break:keep-all; }}
.lb-k {{ font-size:.8rem; font-weight:800; color:{C}; }}
.lb-l {{ color:{T['muted']}; font-size:.93rem; margin:0 0 14px; word-break:keep-all; }}
/* 주제 카드 */
[class*="st-key-lbt_"] {{ border:1px solid {T['border']}; border-radius:12px; padding:16px 16px 14px !important; background:#fff; height:100%; }}
[class*="st-key-lbt_on_"] {{ border-color:{C}66; box-shadow:0 8px 22px -16px {C}AA; }}
.lbt-k {{ font-size:.74rem; font-weight:800; color:{C}; }}
.lbt-t {{ font-size:1.08rem; font-weight:800; color:{T['text']}; margin:3px 0 4px; line-height:1.35; word-break:keep-all; }}
.lbt-s {{ font-size:.84rem; color:{T['muted']}; line-height:1.5; min-height:2.6em; word-break:keep-all; }}
.lbt-chips {{ display:flex; flex-wrap:wrap; gap:5px; margin-top:10px; }}
.lbt-chips span {{ font-size:.72rem; font-weight:700; border-radius:5px; padding:2px 7px; background:{C}12; color:{C}; }}
.lbt-chips span.off {{ background:#F1F2F1; color:#8A938E; }}
/* 노트북 화면 */
.lbn {{ border:1px solid #E3E0EE; border-radius:12px; overflow:hidden; background:#fff; box-shadow:0 14px 30px -24px rgba(60,40,120,.45); }}
.lbn-top {{ display:flex; align-items:center; gap:6px; padding:9px 14px; background:#F7F6FB; border-bottom:1px solid #ECE9F4;
  font-size:.8rem; font-weight:700; color:#5F5A72; }}
.lbn-top i {{ width:9px; height:9px; border-radius:50%; background:#D8D4E4; display:inline-block; }}
.lbn-top span {{ margin-left:8px; }}
.lbn-body {{ display:grid; grid-template-columns: 1.1fr 1fr; }}
.lbn-col {{ padding:14px 16px 16px; }}
.lbn-col + .lbn-col {{ border-left:1px solid #ECE9F4; background:#FCFBFE; }}
.lbn-h {{ font-size:.8rem; font-weight:800; color:#4A4560; margin-bottom:8px; display:flex; justify-content:space-between; }}
.lbn-h small {{ font-weight:600; color:#9A95AA; }}
.lbn-src {{ display:flex; gap:10px; align-items:flex-start; padding:8px 0; border-top:1px solid #F0EEF6; }}
.lbn-src:first-of-type {{ border-top:none; }}
.lbn-src .ic {{ flex:0 0 auto; width:30px; height:30px; border-radius:7px; background:{C}12; display:flex; align-items:center; justify-content:center; }}
.lbn-src b {{ display:block; font-size:.88rem; color:{T['text']}; line-height:1.35; word-break:keep-all; }}
.lbn-src small {{ font-size:.74rem; color:#8A8599; }}
.lbn-src .ck {{ margin-left:auto; flex:0 0 auto; }}
.lbn-empty {{ font-size:.85rem; color:#8A8599; background:#F7F6FB; border-radius:8px; padding:12px; }}
.lbn-mat {{ display:flex; gap:10px; align-items:center; border:1px solid #E6E2F2; border-radius:9px; padding:9px 11px; background:#fff; margin-bottom:7px; }}
.lbn-mat .ic {{ flex:0 0 auto; width:32px; height:32px; border-radius:8px; background:{C}; display:flex; align-items:center; justify-content:center; }}
.lbn-mat b {{ display:block; font-size:.9rem; color:{T['text']}; }}
.lbn-mat small {{ font-size:.74rem; color:#8A8599; }}
.lbn-mat .ok {{ margin-left:auto; font-size:.7rem; font-weight:800; color:{C}; background:{C}12; border-radius:5px; padding:2px 7px; white-space:nowrap; }}
.lbn-more {{ font-size:.76rem; color:#9A95AA; margin-top:10px; line-height:1.55; }}
.lbn-more span {{ display:inline-block; border:1px dashed #D8D4E4; border-radius:5px; padding:1px 7px; margin:3px 4px 0 0; }}
.lbn-note {{ display:flex; gap:10px; align-items:flex-start; background:{T['soft']}; border-radius:10px; padding:12px 14px; margin:14px 0 4px;
  font-size:.88rem; color:#3A4540; line-height:1.6; word-break:keep-all; }}
.st-key-lib_eps {{ border:1px solid {T['border']}; border-radius:10px; padding:6px 8px 6px 14px !important; margin-bottom:4px; gap:6px; }}
.st-key-lib_eps [data-testid="stElementContainer"]:first-child {{ flex:1; min-width:0; }}
.lb-ep {{ display:flex; align-items:center; gap:10px; font-size:.9rem; min-width:0; }}
.lb-ep b {{ color:{C}; font-weight:800; white-space:nowrap; }}
.lb-ep span {{ color:{T['muted']}; font-size:.78rem; white-space:nowrap; }}
.lb-ep em {{ font-style:normal; font-weight:700; color:{T['text']}; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
@media (max-width: 900px) {{ .lbn-body {{ grid-template-columns: 1fr; }} .lbn-col + .lbn-col {{ border-left:none; border-top:1px solid #ECE9F4; }} }}
</style>
"""
st.markdown(LIB_CSS, unsafe_allow_html=True)
SRC_ICON = {"영상": "video-play", "유튜브": "video-play", "강의": "school", "책": "book", "PDF": "file-type-pdf",
            "교재": "file-type-pdf", "웹": "world", "기사": "news", "논문": "file-text", "보고서": "file-text"}
MAT_ICON = {"podcast": "headphones", "mindmap": "sitemap", "infographic": "photo"}
# 팟캐스트 무대 사진(12/15, Gemini로 만든 이미지). 없으면 그림 무대
STAGE_PHOTO = f"{lb.URL_BASE}/stage.jpg" if (lb.ROOT / "static" / "librarian" / "stage.jpg").is_file() else ""


def steps_bar(now: int) -> None:
    names_ = ["주제 고르기", "소스 보기", "학습자료"]
    st.markdown('<div class="lb-steps">' + '<b>›</b>'.join(
        f'<span class="{"on" if i == now else ("done" if i < now else "")}"><i>{i}</i>{n}</span>'
        for i, n in enumerate(names_, 1)) + "</div>", unsafe_allow_html=True)


def go_step(step: str, bundle_id: str | None = None) -> None:
    if bundle_id:
        ss.lib_bundle = bundle_id
    ss.lib_step = step


ready_ids = [x["id"] for x in bundles if lb.is_ready(x)]
step = ss.get("lib_step") or "topic"
if step != "topic" and ss.get("lib_bundle") not in ready_ids:
    step = ss.lib_step = "topic"

# ---------- ① 주제 고르기
if step == "topic":
    steps_bar(1)
    st.markdown('<div class="lb-h">어떤 주제로 공부할까요?</div><p class="lb-l">주제마다 팀이 고른 소스(영상·강의·책·교재)와, '
                '그 소스로 미리 만들어 둔 학습자료가 있어요.</p>', unsafe_allow_html=True)
    for row in [bundles[i:i + 3] for i in range(0, len(bundles), 3)]:
        for col, x in zip(st.columns(3), row):
            ok = x["id"] in ready_ids
            with col, st.container(key=f"lbt_{'on_' if ok else ''}{x['id']}"):
                have_ = lb.available(x)
                chips = ([f"<span>소스 {len(x['sources'])}개</span>"] if x["sources"] else []) + [
                    f"<span>{nm}</span>" for k, _, nm, _ in lb.MATERIALS if k in have_ and k in MAT_ICON]
                if not ok:
                    chips = ['<span class="off">준비 중</span>']
                st.markdown(f'<div class="lbt-k">{esc(x.get("topic_label") or "주제")}</div><div class="lbt-t">{esc(x["title"])}</div>'
                            f'<div class="lbt-s">{esc(x["subtitle"])}</div><div class="lbt-chips">{"".join(chips)}</div>',
                            unsafe_allow_html=True)
                st.button("이 주제로 보기" if ok else "준비 중", key=f"lbtgo_{x['id']}", type="primary" if ok else "secondary",
                          disabled=not ok, use_container_width=True, on_click=go_step, args=("sources", x["id"]))
    ui.footer()
    st.stop()

b = next(x for x in bundles if x["id"] == ss.lib_bundle)
bid = b["id"]
log = ss.lib_log.setdefault(bid, {})
have = lb.available(b)

# ---------- ② 소스와 만들 수 있는 학습자료
if step == "sources":
    steps_bar(2)
    st.button("주제 다시 고르기", key="lb_back_topic", icon=":material/arrow_back:", type="tertiary",
              on_click=go_step, args=("topic",))
    st.markdown(f'<div class="lbt-k">{esc(b.get("topic_label") or "")}</div><div class="lb-h">{esc(b["title"])}</div>'
                f'<p class="lb-l">이 소스들을 Gemini Notebook 노트북 하나에 넣으면, 오른쪽 학습자료를 만들 수 있어요.</p>',
                unsafe_allow_html=True)
    if b["sources"]:
        srcs = "".join(
            f'<div class="lbn-src"><span class="ic">{ui.icon(SRC_ICON.get(sv.get("kind", ""), "file-text"), 16, C)}</span>'
            f'<div><b>{esc(sv["title"])}</b><small>{esc(" · ".join(x for x in [sv.get("kind", ""), sv.get("meta", "")] if x))}</small></div>'
            f'<span class="ck">{ui.icon("square-check", 16, C)}</span></div>' for sv in b["sources"])
    else:
        srcs = '<div class="lbn-empty">팀이 넣은 소스 목록을 곧 채워요.</div>'
    meta_of = {"podcast": b["podcast_meta"], "mindmap": b["mindmap_meta"], "infographic": b["infographic_meta"]}
    n_ep = len(b.get("episodes") or [])
    ep_note = {"podcast": f"{n_ep}편 · "} if n_ep > 1 else {}
    tool_name = {"podcast": "오디오 개요 → 팟캐스트", "mindmap": "마인드맵", "infographic": "인포그래픽"}
    mats_html = "".join(
        f'<div class="lbn-mat"><span class="ic">{ui.icon(MAT_ICON[k], 17, "#fff")}</span><div><b>{tool_name[k]}</b>'
        f'<small>{esc(ep_note.get(k, "") + (meta_of[k].get("title") or desc))}</small></div>'
        f'<span class="ok">{"미리 만들어 둠" if k in have else "준비 중"}</span></div>'
        for k, _, nm, desc in lb.MATERIALS if k in MAT_ICON)
    more = "".join(f"<span>{x}</span>" for x in ["동영상 개요", "슬라이드", "보고서", "플래시카드", "퀴즈"])
    st.markdown(
        f'<div class="lbn"><div class="lbn-top"><i></i><i></i><i></i><span>Gemini Notebook · {esc(b["title"])}</span></div>'
        f'<div class="lbn-body"><div class="lbn-col"><div class="lbn-h">소스<small>{len(b["sources"])}개</small></div>{srcs}</div>'
        f'<div class="lbn-col"><div class="lbn-h">이 소스로 만들 수 있는 학습자료<small>스튜디오</small></div>{mats_html}'
        f'<div class="lbn-more">같은 소스로 더 만들 수 있는 것<br>{more}</div></div></div></div>'
        f'<div class="lbn-note">{ui.icon("bulb", 18, C)}<span>실제로는 소스를 넣고 ‘만들기’를 누르면 몇 분 뒤에 결과가 나와요. '
        f'네잎클로버에서는 생성 비용과 기다리는 시간을 줄이려고, 팀이 <b>같은 소스로 미리 만들어 둔 결과</b>를 보여 드려요.</span></div>',
        unsafe_allow_html=True)
    with st.container(horizontal=True, horizontal_alignment="right"):
        st.button("이 소스로 만든 학습자료 보기", key="lb_go_mats", type="primary", icon=":material/arrow_forward:",
                  on_click=go_step, args=("materials",))
    ui.footer()
    st.stop()

# ---------- ③ 학습자료
steps_bar(3)
st.button("소스 다시 보기", key="lb_back_src", icon=":material/arrow_back:", type="tertiary", on_click=go_step, args=("sources",))

# ------------------------------------------------------------------ 선택한 묶음
st.markdown(f'<div style="margin:2px 0 10px;word-break:keep-all"><div style="font-size:.8rem;font-weight:800;color:{ui.ROLE_COLORS["librarian"]}">'
            f'{esc(b.get("topic_label") or "직접 들어 보기")}</div><div style="font-family:\'Clover Display\',Pretendard,sans-serif;font-size:1.45rem;font-weight:800;'
            f'color:{T["text"]};margin:2px 0 2px">{b["title"]}</div>'
            + (f'<div style="color:{T["muted"]};font-size:.92rem">{b["subtitle"]}</div>' if b["subtitle"] else "")
            + '</div>', unsafe_allow_html=True)

def _cur_weeks() -> list[dict]:
    """Advisor 커리큘럼의 주차 목록. 저장 모양이 {"plan": {"weeks": …}} 이라 바로 ["weeks"]로 꺼내면 KeyError(12/15)."""
    cur = ss.get("curriculum") or {}
    return (cur.get("plan") or cur).get("weeks", []) or []


hits = [c for c in weak if c in b["concepts"]]
if hits:
    st.info(f"Examiner·Tutor에서 헷갈렸던 **{names(hits)}** 이(가) 이 묶음에 들어 있어요. "
            "팟캐스트와 마인드맵에서 그 부분을 눈여겨봐 주세요.", icon=":material/replay:")
if _cur_weeks() and b["resource_ids"]:
    wk = [w["week"] for w in _cur_weeks() if set(w.get("resource_ids", [])) & set(b["resource_ids"])]
    if wk:
        st.success(f"Advisor가 짠 내 커리큘럼 **{', '.join(map(str, wk))}주차**에 이 묶음의 학습물이 들어 있어요.",
                   icon=ui.MATERIAL["advisor"])

if b["errors"]:
    with st.expander("팀 확인 필요: 파일 형식 문제", icon=":material/build:"):
        for e in b["errors"]:
            st.markdown(f"- {e}")

mats = [m for m in lb.MATERIALS if m[0] in MAT_ICON] + ([("video", ":material/movie:", "영상", "")] if b.get("video") else [])
label = {k: f"{ic} {nm}" + ("" if k in have else " · 준비 중") for k, ic, nm, _ in mats}
mat_key = f"lib_mat_{bid}"
if ss.get(mat_key) not in label:
    ss[mat_key] = ss.get(f"{mat_key}_last") or "podcast"   # 처음엔 팟캐스트, 다녀오면 보던 학습물
picked = st.segmented_control("학습물", list(label), format_func=label.get, key=mat_key,
                              label_visibility="collapsed")
if picked:
    ss[f"{mat_key}_last"] = picked
mat = picked or ss.get(f"{mat_key}_last") or (have[0] if have else "podcast")

# ------------------------------------------------------------------ 🎧 팟캐스트
if mat == "podcast":
    p, cues = b["podcast"], b["cues"]
    use_popups = b["podcast_meta"].get("popups", True) is not False   # bundle.json에서 끌 수 있음(12/14 주엽: 듣기만)
    if use_popups:
        made("Gemini Notebook 오디오 개요 · 한국어로 만들 수 있어요", "듣다가 끼어드는 청취자 질문 팝업")
        st.markdown('<div class="clover-faint">※ Gemini Notebook의 대화형 모드(듣다가 진행자에게 말로 질문하기)는 '
                    '현재 영어만 지원돼요. 그래서 질문 지점을 미리 심어 팝업으로 바꿨어요.</div>', unsafe_allow_html=True)
    if not p:
        stage_preview(b["podcast_meta"].get("title") or b["title"], "음원을 올리면 여기서 바로 재생돼요", STAGE_PHOTO)
        soon("🎧", "팟캐스트",
             "팀이 Gemini Notebook의 오디오 개요(AI 진행자 두 명의 대화)로 만들어 올릴 예정이에요. "
             "듣다가 청취자 질문이 나오면 재생이 잠깐 멈추고, 진행자가 뭐라고 답할지 먼저 맞혀 본 뒤 이어 들어요.",
             "이런 청취자 질문이 들어갈 예정이에요", [q["listener"] for q in cues["planned"]])
    else:
        if use_popups:
            ui.why("그냥 틀어 두면 흘려듣기 쉬워요. 청취자 질문이 나오는 순간 잠깐 멈추고, "
                   "진행자가 뭐라고 답할지 먼저 예측한 뒤 이어 들으면 훨씬 오래 남아요.")
            popups = st.toggle("듣다가 질문 팝업 받기", value=True, key=f"lib_pop_{bid}")
        else:
            popups = False
        # 여러 편이면 ‹ › 로 넘기기 (12/15)
        eps = b.get("episodes") or [{**p, "title": b["podcast_meta"].get("title") or b["title"], "speakers": b.get("speakers"),
                                     "ep": "EP. 01"}]
        ek = f"lib_ep_{bid}"
        ei = min(int(ss.get(ek, 0)), len(eps) - 1)

        def _ep(d: int) -> None:
            ss[ek] = max(0, min(len(eps) - 1, ei + d))

        ep = eps[ei]
        if len(eps) > 1:
            with st.container(horizontal=True, vertical_alignment="center", key="lib_eps"):
                st.markdown(f'<div class="lb-ep"><b>{esc(ep["ep"])}</b><span>{ei + 1} / {len(eps)}</span>'
                            f'<em>{esc(ep["title"])}</em></div>', unsafe_allow_html=True)
                st.button("이전 편", key="lib_ep_prev", icon=":material/chevron_left:", disabled=ei == 0,
                          on_click=_ep, args=(-1,))
                st.button("다음 편", key="lib_ep_next", icon=":material/chevron_right:", disabled=ei >= len(eps) - 1,
                          on_click=_ep, args=(1,))
        res = podcast_player(key=f"lib_player_{bid}_{ei}", src=ep["url"], title=ep["title"],
                             subtitle=ep.get("made_with", ""), cues=cues["questions"] if (use_popups and ei == 0) else [],
                             popups=popups and ei == 0, answers=log.get("podcast"), speakers=ep.get("speakers"),
                             ep=ep.get("ep", "EP. 01"), neon=ep.get("neon", ""), photo=STAGE_PHOTO)
        if res["answers"]:
            log["podcast"] = res["answers"]
        if res["started"]:
            log["podcast_started"] = True
        if not use_popups:   # 듣기만 모드: 설명은 플레이어 아래에
            made("Gemini Notebook 오디오 개요", "비디오 팟캐스트처럼 보는 무대 · 말하는 진행자 표시 · 여러 편 넘겨 듣기")
            ui.why("같은 소스로 길이와 관점이 다른 편을 여러 개 만들 수 있어요. 출퇴근길엔 긴 편, 쉬는 시간엔 짧은 편을 들어요.")
        if use_popups and cues["missing_time"]:
            st.caption(f"🛠️ 팝업 시각(at)이 비어 있는 질문 {cues['missing_time']}개는 아직 뜨지 않아요 "
                       f"→ static/librarian/{bid}/podcast_cues.json")
        if ep.get("mb", 0) > 40:
            st.caption(f"🛠️ 음원이 {ep['mb']}MB예요. 시연 전에 mp3로 줄이면 더 빨리 열려요.")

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

# ------------------------------------------------------------------ 마인드맵
elif mat == "mindmap":
    g = b["mindmap"]
    made("Gemini Notebook 마인드맵", "팟캐스트로 들은 뒤 바로 펼쳐 보는 순서")
    if not g:
        soon("🧠", "마인드맵",
             "팀이 Gemini Notebook의 마인드맵으로 개념 지도를 만들어 올릴 예정이에요. "
             "가운데 주제에서 가지를 따라가며, 어떤 개념이 어디에 이어지는지 한눈에 봐요.",
             "이런 가지가 들어갈 예정이에요", ["기준금리 → 예금·대출 금리", "금리 → 기업 이익·주가", "금리 차이 → 환율"])
    else:
        log["mindmap"] = True
        ui.why("소리로 들은 내용을 지도처럼 펼쳐 보면, 빠진 연결이 어디인지 보여요.")
        st.image(g["path"], width="stretch")
        with open(g["path"], "rb") as f:
            st.download_button("이미지 저장", f.read(), file_name=f"{b['title']}_마인드맵.{g['file'].rsplit('.', 1)[-1]}")

# ------------------------------------------------------------------ 🖼️ 인포그래픽
elif mat == "infographic":
    g = b["infographic"]
    look = b["infographic_meta"].get("look_for") or []
    made("Gemini Notebook 스튜디오 · 인포그래픽", "보면서 찾아보기 체크리스트")
    if not g:
        soon("🖼️", "인포그래픽",
             "팀이 Gemini Notebook 스튜디오의 인포그래픽으로 한 장 요약을 만들어 올릴 예정이에요. "
             "팟캐스트로 듣고 도미노로 따라간 흐름을 한 장으로 다시 보며 정리해요.",
             "보면서 찾아볼 것", look)
    else:
        log["infographic"] = True
        ui.why("들은 것과 따라간 것을 한 장으로 다시 보면, 어디가 연결되고 어디가 예외인지 한눈에 보여요.")
        st.image(g["path"], width="stretch")   # 가로로 넓은 그림이라 한 줄 전체로 (12/15)
        c1, c2 = st.columns([3, 1], vertical_alignment="top")
        with c1:
            if look:
                st.markdown("**보면서 찾아보기**")
                for i, item in enumerate(look):
                    st.checkbox(item, key=f"lib_look_{bid}_{i}", width="stretch", wrap=True)
        with c2:
            with open(g["path"], "rb") as f:
                st.download_button("이미지 저장", f.read(), file_name=f"{b['title']}.{g['file'].rsplit('.', 1)[-1]}",
                                   use_container_width=True, icon=":material/download:")

# ------------------------------------------------------------------ 🎬 영상 (선택)
elif mat == "video":
    v = b["video"]
    st.video(v["path"] or v["url"])
    log["video"] = True

# ------------------------------------------------------------------ 이 학습물을 만든 자료 (아래로 옮김 12/15)
c1, c2 = st.columns([3, 1])
if b["sources"]:
    with c1.expander(f"이 학습물을 만든 자료(소스) {len(b['sources'])}개", icon=":material/attach_file:"):
        for s in b["sources"]:
            kind = ui.tag(s.get("kind", "자료"), "gray")
            title = f"[{s['title']}]({s['url']})" if s.get("url") else s["title"]
            st.markdown(f"{kind} {title}", unsafe_allow_html=True)
        st.caption("이 자료들을 Gemini Notebook 노트북 하나에 넣고, 거기서 위 학습물을 만들었어요.")
if b["notebook_url"]:
    c2.link_button("원본 노트북 열기 ↗", b["notebook_url"], use_container_width=True)

# ------------------------------------------------------------------ 체험 기록 → 가져가기
experienced = bool(log.get("podcast") or log.get("podcast_started") or log.get("infographic") or log.get("mindmap") or log.get("video"))
if experienced:
    ss.librarian_done = True
    misses = [q["concept"] for q in lb.podcast_summary(log.get("podcast"), b["cues"]["questions"])["wrong"]]
    focus = [c for c in dict.fromkeys(misses + weak) if c in cmap]
    tm = data.tutor_maps()["concepts"]
    questions = [tm[c]["suggested_questions"][0] for c in focus][:3]
    questions += [q["listener"] for q in b["cues"]["planned"]
                  if q["concept"] not in focus[:3]][:3 - len(questions)]   # 같은 개념 질문은 한 번만
    sources = [s["title"] + (f" {s['url']}" if s.get("url") else "") for s in b["sources"]]
    if ss.get("curriculum"):
        rmap = data.all_resources_by_id()
        rids = dict.fromkeys(r for w in _cur_weeks() for r in w.get("resource_ids", []))
        sources += [f"{rmap[r]['title']} ({rmap[r]['org']}) {rmap[r]['url']}" for r in rids
                    if r in rmap and rmap[r].get("url")]
    start = None
    state.add_setting_card("librarian", "📚 Librarian · 자료 큐레이터",
                           lb.takehome_items(topic=b["title"], start_event=start, questions=questions or None,
                                             sources=sources or None))
    st.page_link("views/takehome.py", label="📦 이 주제로 Gemini Notebook 따라 하기가 가져가기에 담겼어요 →")

ui.footer()
