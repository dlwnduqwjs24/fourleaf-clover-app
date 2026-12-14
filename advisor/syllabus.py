"""Advisor 결과를 강의계획서·시간표 모양으로 보여 주는 화면 조각 + 공부 시간 고르기 위젯."""
from __future__ import annotations

import math
import re

import streamlit as st

from core import data, ui
from advisor import planner

T, I = ui.TOKENS, ui.icon
C = ui.ROLE_COLORS["advisor"]
DAYS = "월화수목금토일"
DAY_SETS = {1: [2], 2: [1, 3], 3: [0, 2, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5], 7: list(range(7))}
MIN_OPTS = [20, 30, 40, 60, 90, 120, 180]
HOUR_OPTS = [1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15]
WEEK_OPTS = [2, 3, 4, 5, 6, 7, 8]
MODES = ["주 며칠 × 하루 몇 시간", "일주일 총 시간"]
COURSE = {"rates": ("ECON 101", "경제"), "derivative": ("MATH 110", "미적분학"), "english": ("ENGL 120", "영어"),
          "japanese": ("JPN 101", "일본어")}


def fmt_min(m: int) -> str:
    h, r = divmod(int(m), 60)
    return (f"{h}시간" if h else "") + (f" {r}분" if r and h else f"{r}분" if r else "")


def time_picker(prefix: str, default_hours: float = 2.0, sched: dict | None = None) -> tuple[float, dict]:
    """공부 시간: '주 며칠 × 하루 몇 시간' 또는 '일주일 총 시간' 중 골라서 드롭다운으로. 반환 (주당 시간, 일정)"""
    sched = sched or {}
    mode = st.segmented_control("공부 시간 형식", MODES, default=MODES[1] if sched.get("mode") == "total" else MODES[0],
                                key=f"{prefix}_tmode", label_visibility="collapsed") or MODES[0]
    if mode == MODES[0]:
        c1, c2, c3 = st.columns([1, 1, 1.3], vertical_alignment="bottom")
        d = c1.selectbox("일주일에", list(range(1, 8)), index=(sched.get("days", 3) - 1), format_func=lambda x: f"{x}일",
                         key=f"{prefix}_days")
        m0 = sched.get("mins", 40)
        m = c2.selectbox("하루에", MIN_OPTS, index=MIN_OPTS.index(m0) if m0 in MIN_OPTS else 2, format_func=fmt_min,
                         key=f"{prefix}_mins")
        hours = round(d * m / 60, 2)
        c3.markdown(f'<div class="clover-muted" style="padding-bottom:10px">= 일주일에 <b>{fmt_min(d * m)}</b></div>',
                    unsafe_allow_html=True)
        return hours, {"mode": "days", "days": d, "mins": m}
    c1, c2 = st.columns([1, 2.3], vertical_alignment="bottom")
    h0 = float(sched.get("total", default_hours))
    h = c1.selectbox("일주일에 총", HOUR_OPTS, index=HOUR_OPTS.index(h0) if h0 in HOUR_OPTS else 2,
                     format_func=lambda x: f"{x:g}시간", key=f"{prefix}_total")
    days = 2 if h <= 1.5 else 3 if h <= 4 else 5
    c2.markdown(f'<div class="clover-muted" style="padding-bottom:10px">시간표는 주 {days}일로 나눠 보여 줄게요.</div>',
                unsafe_allow_html=True)
    return float(h), {"mode": "total", "total": h, "days": days, "mins": int(round(h * 60 / days))}


def weeks_picker(prefix: str, default: int = 4) -> int:
    return st.selectbox("공부 기간", WEEK_OPTS, index=WEEK_OPTS.index(default) if default in WEEK_OPTS else 2,
                        format_func=lambda x: f"{x}주", key=f"{prefix}_weeks")


def sched_of(profile: dict) -> dict:
    s = profile.get("schedule")
    if s:
        return s
    h = float(profile.get("weekly_hours", 2))
    days = 2 if h <= 1.5 else 3 if h <= 4 else 5
    return {"mode": "total", "total": h, "days": days, "mins": int(round(h * 60 / days))}


CSS = f"""
<style>
.sy {{ background:#fff; border:1px solid {T['border']}; border-radius:12px; overflow:hidden; margin: 6px 0 16px; }}
.sy-top {{ padding:24px 28px 20px; border-bottom:1px solid {T['border']}; display:flex; gap:18px; align-items:flex-start; }}
.sy-code {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; color:{C}; background:#fff; border:1.5px solid {C};
  border-radius:6px; padding:6px 10px; font-size:.95rem; white-space:nowrap; letter-spacing:.02em; }}
.sy-k {{ font-size:.75rem; font-weight:800; color:{C}; letter-spacing:.05em; }}
.sy-t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.6rem; line-height:1.3; color:{T['text']}; margin:2px 0 10px; word-break: keep-all; }}
.sy-meta {{ display:grid; grid-template-columns: repeat(4, auto); gap:6px 26px; font-size:.86rem; }}
.sy-meta div span {{ display:block; font-size:.72rem; color:{T['muted']}; font-weight:700; }}
.sy-meta div b {{ font-weight:700; color:{T['text']}; word-break: keep-all; }}
.sy-path {{ display:flex; padding:20px 28px 16px; gap:0; background:#FAFBFA; border-bottom:1px solid {T['border']}; overflow-x:auto; }}
.sy-path .wk {{ flex:1; min-width:140px; position:relative; padding-right:10px; word-break: keep-all; }}
.sy-path .dot {{ width:30px; height:30px; border-radius:50%; background:{C}; color:#fff; font-weight:800; font-size:.85rem;
  display:flex; align-items:center; justify-content:center; position:relative; z-index:1; }}
.sy-path .wk::before {{ content:""; position:absolute; left:30px; right:0; top:14px; height:2px; background:{C}44; }}
.sy-path .wk:last-child::before {{ display:none; }}
.sy-path .wt {{ font-weight:800; font-size:.9rem; margin:8px 0 4px; color:{T['text']}; }}
.sy-path .ms {{ display:flex; gap:4px; font-size:.75rem; color:#4B5650; line-height:1.4; }}
.sy-path .ms svg {{ margin-top:2px; }}
.sy-week {{ display:grid; grid-template-columns: 90px 1fr 250px; gap:20px; padding:20px 28px; border-top:1px solid {T['border']}; word-break: keep-all; }}
.sy-week .no {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.1rem; color:{C}; }}
.sy-week .no small {{ display:block; font-family:Pretendard; font-size:.74rem; color:{T['muted']}; font-weight:600; margin-top:2px; }}
.sy-week .tt {{ font-weight:800; font-size:1.05rem; margin-bottom:6px; }}
.sy-week .tags span {{ display:inline-block; font-size:.72rem; font-weight:700; background:{C}12; color:{C}; border-radius:6px;
  padding:2px 8px; margin:0 4px 6px 0; }}
.sy-week .it {{ display:flex; gap:8px; align-items:baseline; font-size:.88rem; padding:3px 0; color:#33403A; }}
.sy-week .it a {{ color:#1F4FB0; text-decoration:none; }}
.sy-week .it small {{ color:{T['muted']}; font-size:.76rem; white-space:nowrap; }}
.sy-week .goal {{ background:#FAFBFA; border:1px solid {T['border']}; border-radius:8px; padding:12px 14px; font-size:.86rem; line-height:1.5; }}
.sy-week .goal b {{ display:flex; gap:5px; align-items:center; font-size:.74rem; color:{C}; margin-bottom:4px; }}
.tt-grid {{ display:grid; grid-template-columns: repeat(7, 1fr); gap:8px; }}
.tt-day {{ background:#fff; border:1px solid {T['border']}; border-radius:10px; min-height:120px; padding:10px; }}
.tt-day.off {{ background:transparent; border-style:dashed; }}
.tt-day .d {{ font-weight:800; font-size:.86rem; margin-bottom:6px; display:flex; justify-content:space-between; }}
.tt-day .d small {{ color:{T['muted']}; font-weight:600; font-size:.72rem; }}
.tt-blk {{ background:{C}0F; border-left:3px solid {C}; border-radius:0; padding:5px 7px; font-size:.74rem; line-height:1.35;
  margin-bottom:5px; word-break: keep-all; }}
.tt-blk small {{ display:block; color:{T['muted']}; }}
@media (max-width: 900px) {{ .sy-week {{ grid-template-columns: 1fr; }} .sy-meta {{ grid-template-columns: 1fr 1fr; }}
  .tt-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
</style>
"""


def _week_items(w: dict) -> list[dict]:
    if "items" in w:   # 다른 주제(직접 만든 강의계획서): 자료·활동이 바로 들어 있음
        return [{"t": f'{it["kind"]} · {it["text"]}' if it.get("kind") else it["text"], "m": int(it.get("minutes", 0)),
                 "url": None, "src": "", "kind": it.get("kind", "")} for it in w["items"]]
    res = data.all_resources_by_id()
    items = []
    for rid in w.get("resource_ids", []):
        r = res.get(rid)
        if r:
            items.append({"t": r["title"], "m": int(r["minutes"]), "url": r.get("url"), "src": r.get("org", "네잎클로버"),
                          "kind": r.get("type", "")})
    names = {"librarian": "Librarian", "tutor": "Tutor", "examiner": "Examiner", "roommate": "Roommate"}
    for a in w.get("activities", []):
        items.append({"t": f'{names.get(a["role"], a["role"])} · {a["text"]}', "m": int(a.get("minutes", 0)), "url": None,
                      "src": "네잎클로버", "kind": "활동"})
    return items


def _short(text: str, n: int = 28) -> str:
    text = (text or "").strip()
    return text if len(text) <= n else text[:n].rstrip() + "…"


def week_total(w: dict) -> int:
    return sum(it["m"] for it in _week_items(w))


def render(result: dict, profile: dict, topic_key: str = "rates", title: str | None = None) -> None:
    plan = result["plan"]
    weeks = plan["weeks"]
    con = data.concept_by_id()
    sched = sched_of(profile)
    code, subj = COURSE.get(topic_key, ("STUDY 101", "자율"))
    title = title or data.topic()["title"]
    when = (f'주 {sched["days"]}일 × {fmt_min(sched["mins"])}' if sched.get("mode") == "days"
            else f'주 {float(profile["weekly_hours"]):g}시간')
    known = ", ".join(profile.get("known_terms", [])) or "처음부터"
    path = "".join(
        f'<div class="wk"><div class="dot">{w["week"]}</div><div class="wt">{w["title"]}</div>'
        f'<div class="ms">{I("flag", 12, C)}<span>{w["milestone"]}</span></div></div>' for w in weeks)
    rows = ""
    for w in weeks:
        tags = "".join(f'<span>{con[c]["name"]}</span>' for c in w.get("concept_ids", []) if c in con)
        its = ""
        for it in _week_items(w):
            name = f'<a href="{it["url"]}" target="_blank">{it["t"]}</a>' if it["url"] else it["t"]
            its += f'<div class="it">{I("circle-dot", 12, C)}<span>{name}</span><small>{it["kind"]} {it["m"]}분</small></div>'
        rows += (f'<div class="sy-week"><div class="no">{w["week"]}주차<small>{week_total(w)}분</small></div>'
                 f'<div><div class="tt">{w["title"]}</div><div class="tags">{tags}</div>{its}</div>'
                 f'<div class="goal"><b>{I("flag", 13, C)} 달성 기준</b>{w["milestone"]}</div></div>')
    html = (CSS + f'<div class="sy"><div class="sy-top"><div class="sy-code">{code}</div><div style="flex:1">'
            f'<div class="sy-k">강의계획서 · {subj}</div><div class="sy-t">{title}</div><div class="sy-meta">'
            f'<div><span>기간</span><b>{profile["weeks"]}주</b></div><div><span>공부 시간</span><b>{when}</b></div>'
            f'<div><span>목표</span><b>{_short(profile.get("goal", ""))}</b></div><div><span>출발점</span><b>{known}</b></div>'
            f'</div></div></div><div class="sy-path">{path}</div>{rows}</div>')
    st.markdown(re.sub(r"\n\s*", " ", html), unsafe_allow_html=True)


def timetable(result: dict, profile: dict, week_no: int = 1) -> None:
    """요일별 시간표: 그 주 할 일을 공부하는 요일에 시간 순서대로 나눠 담는다."""
    sched = sched_of(profile)
    w = next((x for x in result["plan"]["weeks"] if x["week"] == week_no), result["plan"]["weeks"][0])
    days = DAY_SETS[min(max(int(sched["days"]), 1), 7)]
    items = _week_items(w)
    target = sum(it["m"] for it in items) / len(days)   # 요일마다 고르게 (자료 하나는 쪼개지 않는다)
    slots = {d: [] for d in days}
    used = {d: 0 for d in days}
    i = 0
    for it in items:
        d = days[i]
        if used[d] > 0 and used[d] + it["m"] > target * 1.15 and i < len(days) - 1:
            i += 1
            d = days[i]
        slots[d].append(it)
        used[d] += it["m"]
    cells = ""
    for k in range(7):
        if k in slots:
            blks = "".join(f'<div class="tt-blk">{b["t"][:38]}{"…" if len(b["t"]) > 38 else ""}<small>{b["m"]}분</small></div>'
                           for b in slots[k])
            cells += f'<div class="tt-day"><div class="d">{DAYS[k]}<small>{used[k]}분</small></div>{blks or "<div class=clover-muted style=font-size:.72rem>복습·여유</div>"}</div>'
        else:
            cells += f'<div class="tt-day off"><div class="d" style="color:#B7BDB9">{DAYS[k]}<small>쉬는 날</small></div></div>'
    st.markdown(CSS + f'<div class="tt-grid">{cells}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- 한눈에 보기 (12/14): 작은 강의계획서 버튼 → 가운데 한 장
GL_CSS = f"""
<style>
.st-key-glance_btn {{ position: relative; }}
.st-key-glance_btn .stButton {{ position: static !important; }}
.st-key-glance_btn .stButton > button {{ position: absolute !important; inset: 0; opacity: 0; z-index: 2; height: 100%; }}
.st-key-glance_btn [data-testid="stElementContainer"]:has(.stButton) {{ position: static !important; height: 0; margin: 0; }}
.gl-mini {{ display:flex; gap:12px; align-items:center; border:1px solid {T['border']}; border-radius:10px; padding:10px 12px;
  background:#fff; cursor:pointer; transition:border-color .15s, box-shadow .15s; }}
.st-key-glance_btn:hover .gl-mini {{ border-color:{C}; box-shadow:0 6px 16px -10px rgba(16,24,40,.25); }}
.gl-paper {{ width:46px; height:60px; border-radius:3px; border:1px solid #D5DAD7; background:#fff; padding:5px 5px; flex:0 0 auto;
  box-shadow: 2px 2px 0 #EEF0EF; }}
.gl-paper b {{ display:block; height:5px; width:60%; background:{C}; border-radius:1px; margin-bottom:4px; }}
.gl-paper i {{ display:block; height:3px; background:#E1E6E3; border-radius:1px; margin-bottom:3px; }}
.gl-mini .t {{ font-weight:700; font-size:.92rem; color:{T['text']}; display:flex; align-items:center; gap:6px; }}
.gl-mini .s {{ font-size:.74rem; color:{T['muted']}; }}
/* 한 장짜리 강의계획서 */
.gl-sheet {{ background:#fff; border:1px solid #DADFDC; border-radius:6px; padding:28px 32px 24px; box-shadow:0 18px 40px -24px rgba(16,24,40,.35);
  word-break: keep-all; }}
.gl-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:16px; border-bottom:2px solid {T['text']}; padding-bottom:12px; }}
.gl-top .k {{ font-size:.72rem; font-weight:800; color:{C}; letter-spacing:.08em; }}
.gl-top .tt {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.55rem; font-weight:800; line-height:1.25; margin-top:2px; color:{T['text']}; }}
.gl-top .code {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; color:{C}; border:1.5px solid {C}; border-radius:5px; padding:4px 9px; white-space:nowrap; }}
.gl-meta {{ display:grid; grid-template-columns: repeat(4, 1fr); border-bottom:1px solid {T['border']}; }}
.gl-meta div {{ padding:9px 10px 9px 0; font-size:.86rem; }}
.gl-meta span {{ display:block; font-size:.68rem; color:{T['muted']}; font-weight:700; }}
.gl-h {{ font-size:.74rem; font-weight:800; color:{T['muted']}; letter-spacing:.05em; margin:14px 0 6px; }}
.gl-wk {{ display:grid; grid-template-columns: 54px 1fr 1.05fr 56px; gap:10px; align-items:start; padding:9px 0; border-top:1px solid #EEF0EF; font-size:.86rem; }}
.gl-wk:first-of-type {{ border-top:none; }}
.gl-wk .n {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; color:{C}; }}
.gl-wk .ti {{ font-weight:700; color:{T['text']}; }}
.gl-wk .ti small {{ display:block; font-weight:500; color:{T['muted']}; font-size:.74rem; margin-top:2px; }}
.gl-wk .ms {{ color:#33403A; font-size:.8rem; line-height:1.45; }}
.gl-wk .mn {{ text-align:right; color:{T['muted']}; font-size:.78rem; font-variant-numeric: tabular-nums; }}
.gl-days {{ display:grid; grid-template-columns: repeat(7, 1fr); gap:6px; }}
.gl-days div {{ border:1px solid {T['border']}; border-radius:5px; text-align:center; padding:6px 0; font-size:.78rem; }}
.gl-days div b {{ display:block; font-size:.8rem; }}
.gl-days div span {{ font-size:.7rem; color:{T['muted']}; }}
.gl-days div.on {{ background:{C}10; border-color:{C}55; }}
.gl-days div.on span {{ color:{C}; font-weight:700; }}
.gl-foot {{ display:flex; justify-content:space-between; margin-top:16px; padding-top:10px; border-top:1px solid {T['border']};
  font-size:.72rem; color:{T['muted']}; }}
</style>
"""


def glance_button(n_weeks: int) -> bool:
    """강의계획서 옆 '작은 강의계획서' 모양 버튼. 눌리면 True"""
    st.markdown(GL_CSS, unsafe_allow_html=True)
    with st.container(key="glance_btn"):
        paper = '<span class="gl-paper"><b></b>' + "<i></i>" * 6 + "</span>"
        st.markdown(f'<div class="gl-mini">{paper}<div><div class="t">{I("eye", 16, C)}한눈에 보기</div>'
                    f'<div class="s">{n_weeks}주 계획을 한 장으로</div></div></div>', unsafe_allow_html=True)
        return st.button("한눈에 보기", key="glance_open")


def one_page_html(result: dict, profile: dict, topic_key: str = "rates", title: str | None = None) -> str:
    plan = result["plan"]
    con = data.concept_by_id()
    sched = sched_of(profile)
    code, subj = COURSE.get(topic_key, ("STUDY 101", "자율"))
    title = title or data.topic()["title"]
    when = (f'주 {sched["days"]}일 × {fmt_min(sched["mins"])}' if sched.get("mode") == "days"
            else f'주 {float(profile["weekly_hours"]):g}시간')
    weeks = "".join(
        f'<div class="gl-wk"><div class="n">{w["week"]}주차</div>'
        f'<div class="ti">{w["title"]}<small>{" · ".join(con[c]["name"] for c in w.get("concept_ids", []) if c in con)}</small></div>'
        f'<div class="ms">{I("flag", 12, C)} {w["milestone"]}</div><div class="mn">{week_total(w)}분</div></div>'
        for w in plan["weeks"])
    on = set(DAY_SETS[min(max(int(sched["days"]), 1), 7)])
    per_day = int(sched.get("mins") or round(float(profile.get("weekly_hours", 2)) * 60 / max(len(on), 1)))   # 내가 고른 하루 시간
    days = "".join(f'<div class="{"on" if k in on else ""}"><b>{DAYS[k]}</b><span>{fmt_min(per_day) if k in on else "쉼"}</span></div>'
                   for k in range(7))
    html = (f'<div class="gl-sheet"><div class="gl-top"><div><div class="k">강의계획서 · {subj}</div><div class="tt">{title}</div></div>'
            f'<div class="code">{code}</div></div>'
            f'<div class="gl-meta"><div><span>기간</span>{profile["weeks"]}주</div><div><span>공부 시간</span>{when}</div>'
            f'<div><span>목표</span>{_short(profile.get("goal", ""), 22)}</div>'
            f'<div><span>출발점</span>{", ".join(profile.get("known_terms", [])) or "처음부터"}</div></div>'
            f'<div class="gl-h">주차별 계획 · 달성 기준</div>{weeks}'
            f'<div class="gl-h">한 주 공부 리듬</div><div class="gl-days">{days}</div>'
            f'<div class="gl-foot"><span>네잎클로버 · Advisor 지도교수가 면담 후 설계</span><span>{len(plan["weeks"])}주 · 주차마다 달성 기준 확인</span></div></div>')
    return GL_CSS + re.sub(r"\n\s*", " ", html)


@st.dialog("한눈에 보는 강의계획서", width="large")
def glance_dialog(result: dict, profile: dict, topic_key: str = "rates", title: str | None = None) -> None:
    st.markdown(one_page_html(result, profile, topic_key, title), unsafe_allow_html=True)
    st.caption("화면을 캡처해 두면 한 장짜리 공부 계획표로 쓸 수 있어요.")
